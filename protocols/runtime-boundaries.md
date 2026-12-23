# Runtime Boundaries

定义目标项目运行时事实与源仓库资源的权属、解析优先级、模板隔离、脚本回退与子 agent 加载边界。

## Ownership

| 位置 | 职责 |
| --- | --- |
| 目标项目代码与配置 | 当前实现事实 |
| 目标项目 `AGENTS.md` | 项目级执行约束 |
| 目标项目 `docs/` | 已发布的长期产品、设计与使用事实 |
| 目标项目 `.ai/` | 当前工作流草稿、状态、质量报告、预览产物，以及 Figma 工作目录与原始证据 |
| 目标项目 `scripts/` | 环境、测试与 Demo 的本地执行入口 |
| 目标项目 skill 目录（`.claude/skills/`、`.agents/skills/` 等） | 项目级 AI 能力资产，由 `t-skill`（默认 `.agents/skills/`）或 skill 交付 task 写入 |
| 目标项目 `.agents/t-tools.json` | `t-init` 写入的共享映射配置（Git 提交），声明 `supported_phases`、按话题/阶段映射 `guides`/`protocols` 及本地覆写/追加；仅引用 SSOT，不复制正文 |
| 目标项目 `.agents/t-tools-source.json` | 本机源路径记录（`.gitignore` 不提交），允许共存其他工具本机键 |
| `${T_TOOLS_ROOT}/protocols/` | 跨 skill 与 agent 的共享契约（SSOT） |
| `${T_TOOLS_ROOT}/guides/` | 通用工程指南及 Web Demo / Figma 实践 |
| `${T_TOOLS_ROOT}/skills/` | 阶段入口与编排逻辑 |
| `${T_TOOLS_ROOT}/agents/` | subagent 角色边界与执行职责 |
| `${T_TOOLS_ROOT}/templates/project-profiles/` | 显式选择后导出的领域源模板，不自动加载至当前运行时 |

源仓库非目标项目业务事实源；目标项目可在不破坏共享契约前提下覆盖通用默认规范。

## Resolution Rules

- 实现行为以目标项目代码与配置为准；项目执行约束以目标项目 `AGENTS.md` 为准；长期事实取自代码、配置与 `docs/`（`.ai/` 产物须经发布阶段写入 `docs/` 才成长期文档）。
- 跨阶段结构化字段、状态、报告格式、评分规则与命令契约以 `${T_TOOLS_ROOT}/protocols/` 为 SSOT。
- 项目工程规则来自目标项目已确认文档；源仓库仅提供通用流程、Web Demo 与 Figma 指南，不推断默认技术栈。
- **路由配置解析**：存在 `.agents/t-tools.json` 时按 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 解析 `supported_phases` 与 `guides`/`protocols`（含本地覆写/追加）；缺失时 `guides`/`protocols` 回退 `${T_TOOLS_ROOT}/...`，但 `supported_phases` **无默认值**，阶段规划/执行前须经 `t-init` 或配置文件显式声明。源工作树验证由 `${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py` 提供，配置校验/解析由 `${T_TOOLS_ROOT}/scripts/resolve-project-config.py` 提供。
- **冲突处理**：来源冲突严禁静默覆盖，必须报告冲突内容、涉及来源及继续执行所采用的规则。
- 需求正式/候选边界见 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`；跨阶段决策账本（`.ai/decision-log/`）见 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`。

## Optional Template Runtime

- 选用领域模板时读 `${T_TOOLS_ROOT}/templates/index.md` 并显式选择。`export-template.py` 仅导出至本仓库外的独立插件目录；`files/` 须与 `template.json` 固定提交的共享运行时配套，禁止覆盖通用主链路 phase/state/output 契约。导出物 `.t-tools-template.json` 仅作来源追踪，非工作流状态。同一会话只加载通用主链路或单份导出模板。
- 模板内 `${CLAUDE_PLUGIN_ROOT}` 导出后指向独立插件根；通用链接检查忽略未实例化 `files/`，导出后须以 `check-markdown-links.py --root` 校验实际引用。
- 领域改进回灌模板 `files/` 由 `t-harvest` 执行（来源项目只读，契约见 `${T_TOOLS_ROOT}/protocols/template-harvest-contract.md`），仅写 `source_paths` 已登记或同步登记文件，不改 `upstream_revision` 及固定提交共享契约。

## Script Entry Rules

运行源仓库提供的 Python 测试/Demo 工具时：

1. 目标项目存在 `scripts/<name>.py` -> 执行 `uv run scripts/<name>.py ...`。
2. 目标项目缺失该脚本 -> 回退 `uv run ${T_TOOLS_ROOT}/scripts/<name>.py ...`。
3. 目标项目脚本存在但执行失败 -> 报告失败，**禁止**回退源仓库脚本绕过。

- 本地专属入口（`scripts/demo-start.py`、`demo-health.py`、`demo-stop.py`、`scripts/ci.py`）严禁回退源仓库；环境由 fixture/外部管理时 runner 传 `--no-auto-env`。保留工具的 CLI、JSON 输出与日志契约保持稳定。
- Node 等非 Python 入口按目标项目 `package.json` 与 `scripts/index.md` 执行，不套用 `uv run` 或 Python 回退规则。

## Subagent Runtime

- `t-super-run` 运行时目录为目标项目 `.ai/super-run/<feature>/`，按需创建，不由 `t-init` 预生成，不复用 `.ai/task/` 状态（契约见 `${T_TOOLS_ROOT}/protocols/super-run-state-contract.md`）。
- `${T_TOOLS_ROOT}/agents/*.md` 在非 Claude 运行时不保证自动加载；调用子 agent 前须按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 显式注入角色规范。
