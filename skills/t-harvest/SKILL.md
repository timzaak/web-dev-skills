---
name: t-harvest
description: Harvest practices proven in real projects back into the matching optional domain template (templates/project-profiles/<id>/files, covering subagents, protocols and guides). Use when the user asks to feed project lessons into templates, sync what a project improved into rust-react, java-backend, flutter, miniapp, chrome-extension, shopify or pi-agent, or turn project rules, local script forks, custom agents/skills or repeated accept failures into template improvements. Not for merging upstream branches into templates, authoring one skill (t-skill), or onboarding a project (t-init).
argument-hint: "[<项目路径>...] [--template <id>] [--asset <kind>[,<kind>...]] [--dry-run]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Edit
  - Bash
  - Agent
---

# 领域模板回灌

`只读采集来源项目 → 候选提案 → 用户逐条确认 → 写入模板 files/ → 导出验证`

将真实项目中验证过的领域实践回灌至匹配的可选领域模板；来源项目严格只读，未经确认不写模板。

- 回灌契约（证据来源、候选结构、归属/兼容门禁、状态机、验证与报告结构）：`${T_TOOLS_ROOT}/protocols/template-harvest-contract.md`（入口必读）
- 模板目录与写作准则：`${T_TOOLS_ROOT}/templates/index.md`、`${T_TOOLS_ROOT}/guides/core/skill-authoring.md`

## 参数

命令：`/t-tool t-harvest <项目路径>[ <项目路径>...] [--template <id>] [--asset <kind>[,<kind>...]] [--dry-run]`

| 参数 | 语义 |
|---|---|
| `<项目路径>` | 真实项目根目录（可多个）；省略时经 `AskUserQuestion` 索取或扫描候选目录供选 |
| `--template <id>` | 目标模板 ID（取自 `templates/index.md`）；省略时按项目技术栈与模块判定 |
| `--asset <kind>[,...]` | 限 `agents`/`guides`/`protocols`/`skills`/`scripts`；省略采全部（`scripts` 默认仅入报告） |
| `--dry-run` | 仅产提案并输出摘要，不询问也不写入 |

## 执行流程

1. **定位源码工作树**：运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py [用户指定路径]`；失败则询问源码路径，未确认禁写入。写入仅限该工作树的 `templates/project-profiles/<id>/`。
2. **校验来源项目**：逐项确认目录存在且具 t-tools 痕迹（`.ai/` 产物、`.agents/t-tools.json`、`.agents/t-tools-source.json`、AGENTS/CLAUDE 中 `/t-` 或 `scripts/index.md` 引用）；无痕迹记 `NOT_A_TTOOLS_PROJECT` 跳过。
3. **选定模板**：有 `--template` 则核对其 `template.json`；否则读 `templates/index.md` 与各 `template.json` 匹配领域（不唯一则 `AskUserQuestion` 选择）。跨多模板领域的项目/模块按模板分别采集与出提案，其余记入未采集范围。
4. **记录基线**：运行 `python <源码工作树>/scripts/template-drift.py <id>`。`modified`/`added` 属既有独立修订，写入须在其上合并；工作树 `templates/` 存在未提交改动时先读懂再动，无法调和则停止询问。
5. **只读采集**：按契约证据来源表采集对应领域模块与痕迹；多项目或大痕迹量可按项目并行派发内置通用只读子 agent（跳过角色注入），仅回传候选与证据路径，主会话复核后入提案。
6. **提炼候选**：先读拟改动目标现文，逐条按契约判定归属（`template` 入待确认，`general` 单列通用主链路候选，`project-only` 只列不采），合并同规则并优先并入既有文件，写入契约约定提案路径；无达标发现以 `NO_CANDIDATES` 收尾。
7. **用户确认**：展示每条 `template` 候选的 `rule`/`change`/信号/风险，用 `AskUserQuestion`（多选）确认写入范围；归属不明或证据冲突项单列裁决。`--dry-run` 跳过询问，按契约报告结构输出摘要后结束。
8. **写入模板**：对每条 `selected` 候选：① 按契约兼容门禁核查固定提交消费者；② 修改 `files/<target>`（新文件用 Write 并同步加入 `template.json` 的 `source_paths` 及模板 `index.md` 对应导航）；③ 按 `skill-authoring.md`「内容取舍」核对规则文本（目标为 `skills/` 时整份准则适用）；④ 更新提案状态与内容指纹。
9. **分级验证与收尾**：按契约验证要求逐级执行（漂移、`git diff --check`、仓外导出链接检查、受影响时导出运行时测试、反事实行为核对），失败或未执行项如实记录。按契约报告结构输出摘要；提交、推送与发布另经用户授权执行。

**重跑与恢复**：读取既有提案——`verified` 且指纹未变跳过，指纹已变仅报告，证据变更退回 `proposed`，其余从失败步续跑。

## 错误处理

| 错误码 | 触发条件 | 提示与恢复动作 |
|---|---|---|
| `SOURCE_UNRESOLVED` | 源码工作树无法核实 | 未找到 t-tools 源码工作树，未写入；提供源码路径后重跑 |
| `NOT_A_TTOOLS_PROJECT` | 路径缺 t-tools 使用痕迹 | 已跳过；核对路径或换用有交付痕迹的项目 |
| `TEMPLATE_UNRESOLVED` | 无法唯一确定回灌模板 | 用 `--template` 指定后重跑 |
| `BASELINE_UNAVAILABLE` | 固定提交不在本地 | 按 `template.json` 的 `upstream_branch` fetch 后重跑 |
| `NO_CANDIDATES` | 无达标候选 | 报告已检查范围后结束 |
| `VERIFY_FAILED` | 漂移/导出/链接/测试失败 | 保留已写内容与提案，修复后重跑 |
| `AGENT_FAILED` | 子 agent 未返回可复核证据 | 该项目改由主会话采集，不视作无发现 |

## Forbidden

- 修改来源项目、`upstream_revision` 或通用主目录；未经用户确认写入，或写入 `general`/`project-only` 发现。
- 带入业务标识、凭据、本机路径、真实运行 ID 或日志原文；为过检删改既有独立修订；将未执行或失败的验证报为通过。
