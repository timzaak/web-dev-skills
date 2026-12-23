# Runtime Boundaries

本协议定义目标项目运行时事实与源仓库资源的边界。skill 和 agent 在读取上下文、写入产物及选择脚本入口时必须遵循本协议。

## Ownership

| 位置 | 职责 |
| --- | --- |
| 目标项目代码与配置 | 当前实现事实 |
| 目标项目 `AGENTS.md` | 项目级执行约束 |
| 目标项目 `docs/` | 已发布的长期产品、设计和使用事实 |
| 目标项目 `.ai/` | 当前工作流的草稿、状态、质量报告、预览产物与原始证据 |
| 目标项目 `scripts/` | 环境、测试和 Demo 的本地执行入口 |
| 目标项目 skill 目录（`.claude/skills/`、`.agents/skills/` 等按项目运行时） | 项目级 AI 能力资产，由 `t-skill`（默认写入 `.agents/skills/`）或 skill 交付 task 写入 |
| 目标项目 `.agents/t-tools.json` | `t-init` 写入的极简项目映射配置（提交进 Git），声明项目实际交付阶段（`supported_phases`）、按话题/阶段映射 `guides` 与 `protocols` 及项目本地覆写/追加，只引用单一事实源（Source of Truth）不复制正文 |
| 目标项目 `.agents/t-tools-source.json` | 本机 t-tools 源路径记录，可同时承载其他工具的本机配置键；gitignore，不提交 |
| `${T_TOOLS_ROOT}/protocols/` | 跨 skill 和 agent 的共享契约 |
| `${T_TOOLS_ROOT}/guides/` | 通用工程指南，以及引擎无关的游戏 Demo（自动化集成与端到端测试）实践 |
| `${T_TOOLS_ROOT}/skills/` | 阶段入口和编排逻辑 |
| `${T_TOOLS_ROOT}/agents/` | subagent 角色边界和执行职责 |
| `${T_TOOLS_ROOT}/templates/project-profiles/` | 显式选择后导出的领域源模板，不自动加载到当前运行时 |

源仓库资源不是目标项目的业务事实源。目标项目可以在不破坏共享契约的前提下覆盖通用默认规范。

## Resolution Rules

- 当前实现行为以目标项目代码和配置为准。
- 项目执行约束以目标项目 `AGENTS.md` 为准。
- 长期项目事实从目标项目代码、配置和 `docs/` 读取；`.ai/` 中的内容视为当前流程产物，只有通过相应发布阶段写入 `docs/` 后才成为长期文档。
- 跨阶段的结构化字段、状态、报告格式、评分规则和命令契约以 `${T_TOOLS_ROOT}/protocols/` 为准。
- 项目工程规则来自目标项目已确认文档；源仓库仅提供通用流程与游戏 Demo 指南，不推断默认技术栈。
- 目标项目存在 `.agents/t-tools.json` 时，按 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 解析本项目声明的 `supported_phases` 及应读取的 `guides` 与 `protocols`（含本地覆写/追加）；不存在 `.agents/t-tools.json` 时，`guides`/`protocols` 回退到 `${T_TOOLS_ROOT}/...` 引用，但 `supported_phases` **不设默认值**，进入阶段规划或执行前必须通过 `t-init` 或 `.agents/t-tools.json` 显式声明。双文件边界、源解析顺序、协议保护边界与幂等冲突规则见该协议；源工作树验证由 `${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py` 提供，配置校验与解析由 `${T_TOOLS_ROOT}/scripts/resolve-project-config.py` 提供。
- 不同来源冲突时不得静默覆盖；应报告冲突、涉及的来源以及继续执行需要采用的规则。

PRD、用户故事和技术可行性调研的正式来源与候选来源边界见 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`。跨阶段已确认决策、已解决问题和延期问题写入目标项目 `.ai/decision-log/`，结构与门禁见 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`。

## Optional Template Runtime

需要现成领域资产时，读取 `${T_TOOLS_ROOT}/templates/index.md` 并显式选择模板。export-template.py 只导出到本仓库外的独立插件目录；files/ 的资源必须与 template.json 指定来源提交的共享运行时配套使用，不能覆盖通用主链路的 phase/state/output 契约。导出的 .t-tools-template.json 记录来源供维护，不是目标项目工作流状态。同一运行会话只加载通用主链路或一份导出模板。

模板原文中的 `${CLAUDE_PLUGIN_ROOT}` 在导出后指向独立插件根；通用链接检查不把未实例化的 files/ 当成当前运行时文件，导出后须用 check-markdown-links.py --root 验证实际引用。

导出物内无参数运行 `resolve-ttools-source.py` 时，校验 `T_TOOLS_ROOT` 指向当前导出根、来源记录中的基线提交格式与初始化入口。返回 `source: "template"`，`revision` 表示基线提交，`dirty: null` 表示无工作树信息。显式路径仍按 Git 工作树校验。

把真实项目中验证过的领域改进写入模板 files/ 属于源仓库维护动作：人工确认后直接修改，写入只落在 source_paths 已登记或同步登记的文件，不改动 upstream_revision 和固定提交的共享契约，用 template-drift.py 复核差异。

## Script Entry Rules

运行源仓库提供的测试和 Demo 工具时：

1. 目标项目存在 `scripts/<name>.py` 时，使用 `uv run scripts/<name>.py ...`。
2. 目标项目缺少该脚本时，才回退到 `uv run ${T_TOOLS_ROOT}/scripts/<name>.py ...`。
3. 目标项目脚本存在但执行失败时，不得用源仓库脚本绕过；应报告失败原因。

项目自有验证命令内部由项目维护。保留工具的主要 CLI、JSON 输出与日志契约保持稳定。应用环境 hook（scripts/demo-start.py、demo-health.py、demo-stop.py）与项目 CI（scripts/ci.py）只允许调用目标项目本地入口，不回退源仓库；环境由 fixture/外部管理时 runner 使用 --no-auto-env。

Node 等非 Python 入口按目标项目 `package.json` 与 `scripts/index.md` 执行，不套用 `uv run` 或 Python 脚本回退规则。

## Subagent Runtime

`t-super-run` 的目标级阶段计划、状态与证据入口位于目标项目 `.ai/super-run/<feature>/`，布局及主会话执行边界见 `${T_TOOLS_ROOT}/protocols/super-run-state-contract.md`。由该入口按需创建，不由 `t-init` 预生成，也不复用 `.ai/task/` 状态。

`${T_TOOLS_ROOT}/agents/*.md` 在非 Claude 运行时不保证自动加载。skill 调用子 agent 前，必须按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 显式注入角色规范。
