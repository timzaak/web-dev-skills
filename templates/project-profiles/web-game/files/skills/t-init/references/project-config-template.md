# 项目映射配置模板与产物规则

`t-init` 建立或增量更新目标项目映射配置时读取。配置结构、路径前缀、源根解析顺序、协议保护边界与冲突门禁以 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 为准；本文仅规定 `t-init` 生成产物、域适用性判定和幂等合并步骤。

## 产物

目标项目仅落盘以下最小配置，**不复制**插件正文：

| 目标文件 | 处理方式 |
| --- | --- |
| `.agents/t-tools.json` | 按 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 的 `$schema_version: 1` 与下文阶段/域规则生成，提交进 Git，不含本机绝对路径 |
| `.agents/t-tools-source.json` | `{"root": "<正斜杠绝对路径>", "revision": "<完整 commit>"}`，来自 `${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py` 输出；本机文件，不提交，保留其他工具写入的外源键 |
| 根 `.gitignore` | 增补 `.agents/t-tools-source.json` 一行（确保 `.agents/t-tools.json` 不被忽略）；保留已有规则，无 `.gitignore` 时新建 |

## 项目阶段判定（写入 `.agents/t-tools.json` 的 `supported_phases`）

按目标项目真实交付面与目录结构确定 `supported_phases`（kebab-case、无重复，数组顺序即默认执行顺序）；不套用固定枚举，也不写入项目不存在的交付端：

| 项目交付形态（基于代码、配置与 AGENTS.md 事实） | 推荐 `supported_phases` |
| --- | --- |
| 仅游戏客户端（无独立服务端） | `["client"]` |
| 独立游戏服务端 + 游戏客户端 | `["client", "server"]`（或按实际联调顺序 `["server", "client"]`） |
| 单体内核、CLI、仿真工具或编辑器工具 | `["implementation"]`（或 `["tools"]`） |
| 存在 `demo/` 自动化集成与端到端测试目录，或本次带 `--game-demo` | 在末尾追加 `"game-demo"` |

若项目包含多个子目录/工作区但无法确定哪些应拆分为独立交付阶段、或阶段顺序存在歧义，使用 `AskUserQuestion` 向用户确认后再写入，不得跳过确认直接写入。

## 域适用性与映射表

先用 `resolve-ttools-source.py` 取得已验证的导出根目录，再结合目标项目事实选定 `domains` 与对应条目。未选中的域不写入；事实不足以判定某域是否适用时，不默认启用也不静默省略，在收尾报告的「待确认域」中列出。导出目录中不存在的文件不得写入。

### Guides 映射（写入 `.agents/t-tools.json` 的 `guides`）

| 域 | 适用条件（项目事实） | 写入条目（`source:` 相对路径 + `when`） |
| --- | --- | --- |
| `core` | 恒选 | `source:guides/core/quality.md`（开发、测试与验收前读质量基线）、`source:guides/core/environment-and-testing-guide.md`（环境分层与测试策略确认前）；若项目存在 `.agents/skills/` 或 `.claude/skills/`，补充 `source:guides/core/skill-authoring.md`（新增或修改项目 skill 前） |
| `product` | 存在 `docs/prd/`、`docs/user-stories/` 或 `.ai/prd/` | `source:guides/product/prd.md`（写 PRD 前）、`source:guides/product/user-story.md`（写用户故事前）、`source:guides/product/prd-governance.md`（需求转正或治理前） |
| `game-demo` | 存在 `demo/`、游戏自动化集成与端到端测试配置，或本次带 `--game-demo` | `source:guides/game-demo/e2e-testing.md`（Game Demo 测试框架与运行前）、`source:guides/game-demo/authoring.md`（编写 Demo 故事测试前）、`source:guides/game-demo/quality.md`（Demo 验收前）、`source:guides/game-demo/maintenance.md`（维护已有 Demo 前）、`source:guides/game-demo/demo-debugging.md`（Demo 失败排查前） |
| `game` | 依赖含 `phaser`，或用户说明为浏览器游戏项目 | `source:guides/game/initialization.md`（接入游戏项目或更新验证入口时）、`source:guides/game/tech-stack.md`（搭建、评审或改造游戏前端工程前）、`source:guides/game/prd.md`（写游戏功能 PRD 或用户故事前）、`source:guides/game/design.md`（设计或实现游戏功能前）、`source:guides/game/testing.md`（规划游戏测试、组织玩家试玩或运行 Demo 前）、`source:guides/game/pixel-art-assets.md`（制作、导入、导出或审查像素素材前）、`source:guides/game/audio-assets.md`（生成、接入或审查游戏音频前）、`source:guides/game/methodology/numerical-design.md`（做数值、经济、成长曲线或付费留存结构设计前） |

选定 `game` 域时，接入步骤与各指南的读取时机以 `${CLAUDE_PLUGIN_ROOT}/guides/game/initialization.md` 为准。

### Protocols 映射（写入 `.agents/t-tools.json` 的 `protocols`）

| 归属域 | 写入分组键 | 写入条目（`source:` 相对路径 + `when`） |
| --- | --- | --- |
| `core`（恒选） | `core` | `source:protocols/runtime-boundaries.md`（读取上下文、判定来源冲突或选择脚本入口前）、`source:protocols/project-routing-contract.md`（解析本项目映射配置或本地覆写前）、`source:protocols/requirement-source-contract.md`（区分 PRD/用户故事/技术可行性调研来源前）、`source:protocols/decision-continuity-contract.md`（提问、复用 Active Decision 或校验决策闭合前）、`source:protocols/subagent-dispatch.md`（派发 subagent 前） |
| `core`（恒选） | `design` | `source:protocols/design-contract.md`（生成或校验技术设计前） |
| `core`（恒选） | `execution` | `source:protocols/task-phase-execution.md`（规划、恢复或调度交付阶段前）、`source:protocols/super-run-state-contract.md`（运行或恢复 t-super-run 前）、`source:protocols/agent-task-output-contract.md`（解析执行/测试 agent 输出前）、`source:protocols/verification-evidence-contract.md`（规划或核对测试与验收证据前）、`source:protocols/acceptance-contract.md`（执行独立只读验收前）、`source:protocols/tests-to-run-contract.md`（返回或执行补充验证清单前） |
| `core`（恒选） | `quality` | `source:protocols/review-scope-contract.md`（确定代码审查范围前）、`source:protocols/review-correctness-contract.md`（审查正确性缺陷前）、`source:protocols/simplify-cleanup-contract.md`（执行代码简化清理前）、`source:protocols/code-comment-contract.md`（审计或整理注释前） |
| `product` | `product` | `source:protocols/prd-code-consistency.md`（发布 PRD 前核对草稿与实现一致性）、`source:protocols/doc-anchor-contract.md`（校验文档锚点前） |
| `game-demo` | `game-demo` | `source:protocols/demo-run-repair-contract.md`（运行或修复 Game Demo 前）、`source:protocols/diagnostic-report-contract.md`（输出 Demo 诊断报告前） |
| `game` | `game` | `source:protocols/game-acceptance-contract.md`（执行游戏功能或游戏 Demo 的独立验收前） |

## 根 `AGENTS.md` 增补入口

在保留已有约束的前提下，仅增补最小读取指针（如已存在则核对并更新旧路径）：

```markdown
## t-tools 工作流入口

- 项目运行、测试与环境入口：`scripts/index.md`
- 项目适用的 guides 与 protocols 读取映射：`.agents/t-tools.json`（不复制源仓库正文；本机源路径在 `.agents/t-tools-source.json` 或环境变量中解析）
```

## 幂等合并与校验

**幂等（Idempotency）**：同一操作重复执行与执行一次的结果相同；本节规则保证重复运行只合并不覆盖既有定制。

- **新建**：写入 `.agents/t-tools.json`，带空 `custom` 骨架（`{"guides": {"overrides": {}, "append": {}}, "protocols": {"append": {}}}`）便于团队后续按需定制。
- **重跑合并**：
  1. 先读取现有 `.agents/t-tools.json`；若非合法 JSON、根节点非对象或 `$schema_version` 不为 `1`，停止写入并报告冲突，不覆盖。
  2. 仅更新 `domains`、`guides` 与 `protocols`；**完整保留**现有 `custom` 节与已确认的 `supported_phases`（若现有配置缺少 `supported_phases` 则按上节推断并确认后补写；若本次带 `--game-demo` 且未包含 `game-demo` 则在末尾增补；若项目交付面已明显变化则先向用户确认再更新，不静默覆盖）。
  3. 对 `.agents/t-tools-source.json` 仅更新 `root` 与 `revision`，原样保留其他工具写入的外源键。
- **校验门禁**：写入后运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-project-config.py --project . --check`，要求返回 `status: "ok"` 且退出码为 `0`。
