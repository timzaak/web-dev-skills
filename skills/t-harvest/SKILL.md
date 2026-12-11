---
name: t-harvest
description: Harvest practices proven in real projects back into the matching optional domain template (templates/project-profiles/<id>/files, covering subagents, protocols and guides). Use when the user asks to feed project lessons into templates, sync what a project improved into classic-stack, java-backend or pi-agent, or turn project rules, local script forks, custom agents/skills or repeated accept failures into template improvements. Not for merging upstream branches into templates (human/merge-main.md), authoring one skill (t-skill), or onboarding a project (t-init).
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

`t-harvest → 只读采集真实项目 → 候选提案 → 用户确认 → 写入模板 files/ → 导出验证`

把真实项目中验证过的领域改进回灌到对应的可选领域模板。来源项目始终只读；未经用户逐条确认不写模板。

## 使用方式

```text
/t-tools:t-harvest <项目路径>[ <项目路径>...] [--template <id>] [--asset <kind>[,<kind>...]] [--dry-run]
```

| 参数 | 说明 |
| --- | --- |
| `<项目路径>` | 用过 t-tools 的真实项目根目录，可多个；省略时用 AskUserQuestion 索取路径或扫描根目录，列出有 t-tools 痕迹的候选供选择 |
| `--template <id>` | 回灌目标，取 `templates/index.md` 中的模板 ID；省略时按项目事实判定 |
| `--asset <kind>[,<kind>...]` | 限定类别，逗号分隔：`agents`、`guides`、`protocols`、`skills`、`scripts`；省略时采集全部类别，`scripts` 只进报告 |
| `--dry-run` | 只产出提案，不询问也不写入 |

候选结构、证据来源、判定规则、状态与验证要求统一参考 `${CLAUDE_PLUGIN_ROOT}/protocols/template-harvest-contract.md`。

## 流程

### 1. 定位写入边界

运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-ttools-source.py [用户指定路径]` 核实源码工作树；失败时询问源码路径，未确认前不写入。读取该工作树 `human/merge-main.md` 第 1、5、6 节和上述契约。写入只限该工作树的 `templates/project-profiles/<id>/`。

### 2. 校验来源项目

逐个确认目录存在且有 t-tools 使用痕迹（`.ai/` 下的工作流产物、`.agents/t-tools.json`、`.agents/t-tools-source.json`、AGENTS.md 或 CLAUDE.md 中的 `/t-` 入口或 `scripts/index.md` 引用）。没有痕迹的路径记 `NOT_A_TTOOLS_PROJECT` 并跳过。

### 3. 选定模板

`--template` 已给出则核对其 `template.json` 存在。否则读取 `${CLAUDE_PLUGIN_ROOT}/templates/index.md` 和各模板的 `template.json`，按项目的技术栈与模块匹配模板领域；无法唯一确定时用 AskUserQuestion 让用户选择。多个项目，或同一项目内的不同模块，分属不同模板领域时，按模板分别采集并产出提案，其余部分列入未采集范围。

### 4. 记录基线

对每个模板运行 `python <源码工作树>/scripts/template-drift.py <id>`。`modified`、`added` 是既有独立修订，写入时在其上合并；工作树 `templates/` 有未提交改动时先读懂再动，无法与既有修订调和时停止并询问。

### 5. 采集证据

按契约的证据来源表，只读与模板领域对应的模块和痕迹：项目规则与自建资产、与模板同名的本地脚本差异、`.ai/quality/` 的验收拒绝与多轮记录、任务状态中的重试和阻塞、决策账本、相关文件的 `git log`。项目多或痕迹量大时，可按项目并行派发只读子 agent（内置通用类型，无需注入角色）；子 agent 只回传候选记录和证据路径，主会话复核后才写入提案。

### 6. 提炼候选

先读每个拟改动目标的现有内容，再逐条按契约写出候选并判定归属：`template` 进入待确认清单，`general` 单列为通用主链路候选，`project-only` 只列不采。合并表达同一规则的候选，优先并入模板既有文件。把提案写入契约约定的位置。没有达到候选门槛的发现时以 `NO_CANDIDATES` 收尾，并说明已检查范围。

### 7. 确认

向用户展示每条 `template` 候选的 `rule`、`change`、信号和风险，用 AskUserQuestion（多选）确定写入范围；归属不明或证据冲突的条目单独列出请用户裁决，未获确认的不写。`--dry-run` 不询问选择，按契约的报告结构输出提案摘要后结束。

### 8. 写入

对每条 `selected` 候选：

1. 写入前按契约的兼容门禁核对固定提交内的消费者。
2. 修改 `files/<target>`，新文件用 Write；新文件写入后把它加入 `template.json` 的 `source_paths` 和该模板 `index.md` 对应类别的导航列表。
3. 规则文本按 `${CLAUDE_PLUGIN_ROOT}/guides/core/skill-authoring.md` 的「内容取舍」核对；目标是 `skills/` 时整份准则适用。
4. 在提案中更新状态与目标文件的内容指纹。

### 9. 验证

按契约的验证要求逐级执行：漂移与 `git diff --check`、导出到仓库外新目录后的链接检查、受影响时的导出运行时测试、逐条规则的行为核对。任何一项失败或未能执行都记入结果，不得写成通过。

### 10. 收尾

按契约的报告结构输出摘要。提交、推送与模板发布按用户授权另行执行。

## 重跑与恢复

同一命令重跑时读取既有提案：`verified` 且目标指纹未变的条目跳过，指纹已变的只报告，其余从失败步骤继续；证据变化的条目退回 `proposed`。

## 错误处理

| 错误码 | 触发条件 | 用户可见提示 | 恢复动作 |
|---|---|---|---|
| `SOURCE_UNRESOLVED` | 源码工作树无法核实 | 未找到 t-tools 源码工作树，未写入 | 提供源码路径后重跑 |
| `NOT_A_TTOOLS_PROJECT` | 路径缺少 t-tools 使用痕迹 | 该项目没有 t-tools 工作流痕迹，已跳过 | 核对路径，或换用有交付痕迹的项目 |
| `TEMPLATE_UNRESOLVED` | 无法唯一确定回灌目标 | 请选择回灌模板 | 用 `--template` 指定后重跑 |
| `BASELINE_UNAVAILABLE` | 模板固定提交不在本地 | 模板基线不可用，未写入 | 按 `template.json` 的 `upstream_branch` fetch 后重跑 |
| `NO_CANDIDATES` | 没有达到候选门槛的发现 | 本轮没有可回灌的改进 | 报告已检查范围后结束 |
| `VERIFY_FAILED` | 漂移、导出、链接检查或测试失败 | 回灌验证未通过 | 保留已写内容与提案，修复后重跑 |
| `AGENT_FAILED` | 子 agent 未返回可复核的证据 | 部分项目采集未完成 | 该项目改由主会话采集，不视作无发现 |

## Forbidden

- 修改来源项目、`upstream_revision` 或通用主目录。
- 未经用户确认写入模板，或把 `general`、`project-only` 的发现写进模板。
- 把业务标识、凭据、本机路径、真实运行 ID 或日志原文带入模板。
- 为通过验证而删除或改写既有独立修订。
- 未执行或失败的验证表述为通过。
