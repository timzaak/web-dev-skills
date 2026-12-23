# Task Phase Execution Contract

## Phases

阶段名称、启用条件与角色映射的 SSOT；解析参数、生成计划、恢复状态前必读。

- **`supported_phases`（无默认阶段集）**：必须读取目标项目 `.agents/t-tools.json` 的 `supported_phases`（契约见 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md`），数组顺序即默认阶段顺序（如 `["implementation"]`、`["backend", "web-demo"]`、`["backend", "frontend", "web-demo"]`、`["extension", "web-demo"]`、`["backend", "flutter", "flutter-demo"]`、`["pi"]`）。文件或字段缺失时必须停止，提示运行 `t-init` 或显式声明。
- **阶段分类**：`web-demo` 及 `*-demo` 为 Demo 阶段，其余均为实现阶段。
- **`active_phases` 启用规则**（`supported_phases` 中本次设计实际要求的有序子集，不适用跳过）：
  - 分端实现项目（如含 `backend`/`frontend` 或自定义分端）涉及多交付面时，**必须**按交付面拆分为独立阶段（独立开发、测试、只读验收闭环），严禁合并进单一 `implementation`；未单设阶段的附属改动（SDK、文档等）按设计 §4.2 / §8 归属对应实现阶段（通常契约与 SDK 归服务提供方阶段或按依赖归属）。
  - 未分端项目（使用 `implementation`）且设计含实现或测试资产交付时，启用 `implementation`。
  - 明确要求 Demo 演示且项目具备真实交付面时启用对应 Demo 阶段；普通测试不自动启用 Demo。
- **非法/不适用 `--phase`**：停止并列出项目 `supported_phases` 与当前 `active_phases`；属真实交付面但未登记时提示先更新 `.agents/t-tools.json`。旧状态不自动映射转换，保留原产物并按当前设计重规划与复核证据。业务验证责任与交付门禁见 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`。

## Slot Order

| 阶段类型 | 默认顺序 | `test` slot 启用条件 |
| --- | --- | --- |
| 实现阶段 | `dev -> accept` | 仅当需测试角色新增/修改测试、fixture/helper 或专项验证脚本时用 `dev -> test -> accept`；仅跑现有测试或静态检查归 dev（至少一项真实可执行验证），不建 test slot |
| Demo 阶段 | 固定 `dev -> accept` | 不适用（测试资产与执行均归 dev） |

阶段计划记录测试选择理由与验证责任；dev 发现需测试编写时先更新计划与状态再插入 `test`。`accept` 独立核查证据，不由前置检查替代。

## Design Inputs

规划/恢复读取 `.ai/design/<feature>.md`，按主文档 §4.2 实际路径读取适用模块设计（禁按 phase 名猜测），跨模块依赖读 §4.3 唯一契约源。模块名与边界取自目标项目，不预置领域集合。

## Skill Deliverables

设计涉及项目级 skill 时归属最相关实现阶段（未分端归 `implementation`，分端按服务对象归对应实现阶段），不新增 phase 或 Demo。沿用项目选定 skill 根目录（标准目录下新 skill 目录随交付创建，自定义根目录先核对父目录）。dev 加载 `${T_TOOLS_ROOT}/guides/core/skill-authoring.md`；`Validation` 须含与风险相称的前向行为用例与触发边界检查，不得以编译/类型检查/lint 替代。

## Role Mapping

| phase 类别 | `dev` | `test`（按需） | `accept` |
| --- | --- | --- | --- |
| 实现阶段（`supported_phases` 中非 Demo 阶段） | `project-dev` | `project-test` | `project-accept` |
| `web-demo` | `web-demo-dev` | 不适用 | `web-demo-accept` |
| 其他自定义 Demo（`*-demo`） | Web/Playwright 用 `web-demo-dev`，其余 `project-dev` | 不适用 | Web/Playwright 用 `web-demo-accept`，其余 `project-accept` |

角色规范取 `${T_TOOLS_ROOT}/agents/` 下与 `Role Mapping` 同名的 `.md` 文件。项目工程规则取自目标项目 `AGENTS.md`、代码、配置与已确认文档；缺失且影响决策时暴露给用户，不回退预置技术栈。

## Execution Unit

`/t-run` 仅执行 `<phase>/<slot>/*.md`（phase 按 `Phases` 校验，slot 按 `Slot Order` 已规划）；不直接执行 `index.md`、`dev.md`、`test.md`、`accept.md`。

## Item Selection

1. 选 item 前核对已有完成证据；输入变化或证据失效时，先按 `${T_TOOLS_ROOT}/protocols/task-state-contract.md` 的 `Evidence Invalidation` 重开受影响 item 及验收。
2. 首次选 item 前按 `${T_TOOLS_ROOT}/protocols/task-state-contract.md` 的 `Execution Entry Transition` 将目标 phase 的 `generated` item 归一化为 `pending` 并持久化；失败则不启动 agent。
3. 按 [Slot Order](#slot-order) 扫描目标 phase，同 slot 内严格按 manifest 表格自上而下执行；manifest 须精确覆盖 `.state.json` 中该 slot 全部 item 且无重复，否则终止。
4. 选首个 `pending` 或 `failed` item，后续 item 不得越过；`completed` / `skipped` 直接跳过；不存在的可选 `test` slot 不扫描。
5. 除上述启动归一化外，调度单 item 前不改状态；中断恢复重新选首个 `pending` 或 `failed` item。

## Agent Context

- **必注上下文**：agent 规范文件（按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`）、`feature`/`phase`/`slot`/`item_id`、当前 item 全文、当前阶段 `index.md`（含验证责任表、上游待验证场景及 `Decision ID | Status | Task/Item Location | Notes` 追踪表，按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`）、前序已完成 item 的状态/路径/必要 `Handoff`。受具体决策约束的 item 在 `Goal`/`Handoff` 引稳定 DEC ID，禁采 Superseded Decision。
- **`accept` 额外注入**：`${T_TOOLS_ROOT}/protocols/acceptance-contract.md`、原始证据入口、验证责任表与上游待验证场景（结论与报告按该协议，不在 item 另定义）。可选注入 slot manifest、设计摘要、最小状态切片、completion criteria/validation。

## Item Contract

每条 item 须支持 `/t-run` 独立恢复，头部含稳定 `id`（如 `IM-D01`、`IM-T01`、`IM-A01`、`WD-D01`、`PI-D01`）、`title`、`agent`，正文仅含五章：`## Goal`（交付目标、边界、失败归因）、`## Work`（执行动作）、`## Files`（新增/修改/重点检查路径）、`## Validation`（目标项目真实命令/脚本/验收证据）、`## Handoff`（交接信息，无则写 `None`）。

- **规划不变量**：单 item 承载一个可独立交付/验证的责任闭环，强耦合改动优先合并，不合弱相关或验证/归因互污染的主交付物；技术层/文件类型仅为辅助线索；不把跨模块大重构、多页面域或多完整用户故事塞入单 item；`Validation` 须取自目标项目真实脚本/包/配置。
- **测试规划**：先声明防回归的可观察行为与覆盖缺口，按项目策略选层次/框架/入口（缺失且影响规划交用户裁决）；并发竞态、重试幂等、锁、复杂状态机或解析器结合 `${T_TOOLS_ROOT}/guides/core/quality.md` 规划属性测试或状态穷举；不为覆盖率数字或重复路径生成测试，无增量价值不建 test slot。

## Refactor And Legacy Cleanup

大范围重构、旧架构替换、旧模块迁移或移除旧接口/状态/字段且无真实兼容约束时，必须按**“先删旧实现，再改写新结构”**规划：

- **真实兼容约束来源（仅限此六类）**：PRD、设计文档、外部 API 契约、数据保留、跨版本部署、用户显式要求。“先共存以后再删”不成立。
- **旧代码清理清单**（独立 item 或写入相关 item `## Handoff`）：覆盖待删旧代码/入口/配置/测试/文档引用/数据结构、删除边界（必删 vs 因真实兼容暂留）、先删后写顺序，以及用 `rg` 等工具核验旧路径/旧符号/旧接口/旧状态名的残留搜索方式。
- 无真实兼容约束时严禁新增 adapter、bridge、fallback、alias、deprecated wrapper、双路径分支或双写逻辑，亦禁只添新实现不删旧入口/旧测试/旧引用。

## Splitting Heuristics

按复杂度分层：简单任务单领域单交付物保持轻量合并；中等任务按责任闭环合并强耦合同验证动作；复杂任务（跨领域/跨用户故事/跨测试闭环/跨外部契约/难恢复）必须拆细。

### Slot Item Count Limits

| slot | 默认上限 | 超限门禁 |
| --- | ---: | --- |
| `dev` | 3 | slot agent 必返 `needs_user_answer`，由 `t-task` 调 `AskUserQuestion`（说明 slot、建议数、超限理由及合并风险），未答前禁写入该 slot；获批后在 manifest 或 `Handoff` 记录上限、实际数与授权理由，未批则合并至上限内；合并后单闭环清晰、验证定向、失败可定位不记 P1 |
| `test` | 2 | 同上 |
| `accept`（含 `web-demo`） | 2 | 同上 |

- **优先合并**：同资源/业务操作的 DTO/domain/repository/service/HTTP-OpenAPI 强耦合改动；同页面域 API/type/状态/主流程/错误态/权限态闭环；同测试场景 fixture/helper/mock/注册联动；失败均回同一 agent/文件集/验证命令的步骤。
- **强制拆分阈值（满足任一必拆）**：预计 > 2 天；改 > 10 核心文件；跨 > 3 领域模块/页面域；> 14 主要步骤；单 item 预计 > 30KB 且非验收清单；`Goal`/`Work` 含 >= 2 个弱相关可独立交付/验证主交付物；单 HTTP/API item 覆 > 10 endpoints 或混不同资源域/读写/状态/配置接口；单 `web-demo` item 混建复用 helper 与多完整用户故事/多业务状态流。

## Test Execution Consolidation

适用于全部含测试资产的阶段（含 `Demo/dev`）：

- **合并 item（默认小闭环）**：同角色、同场景、验证命令可收敛时，在单 item 内完成编写与定向执行（不增独立 runner、slot 或状态类型）。`Validation` 必含 `### Expected Test Manifest`（测试文件、用例标题、来源 item=自身、真实命令）；运行失败标 `failed`，恢复先核已有资产与证据再跑未过验证，不重写全部测试；生产缺陷交回编排层派 dev。
- **集中 runner**：多 authoring item 共用环境/验证范围，或编写与修复跨角色时使用；各 authoring item 不重复跑同套测试。runner 必须排在所覆全部 authoring item 之后，在 `Validation` 的 `### Expected Test Manifest` 列明测试文件、函数/用例标题、来源 authoring item 与预期命令。
- **定向与校验**：仅运行覆盖来源的最小可靠定向测试/类型检查/构建（全量仅在定向无法覆盖风险或发布/验收门禁要求时启用并写原因）；编译/启动等待须记实际命令与失败/耗时证据；按项目真实入口核对 manifest 与实际选中用例（零用例/漏选/不可解析不通过）。Web Demo 可用 `${T_TOOLS_ROOT}/scripts/check-test-runner-coverage.py <feature> --layer web-demo` 辅助静态检查（发现器不支持项目命令时加 `--runner-file <item>`），静态检查不替代运行证据。

## Failure Handling

| 故障 | 动作 |
| --- | --- |
| `.state.json` 缺失或损坏 | 终止并提示运行 `/t-task` |
| manifest 顺序无效、覆盖不全或 item 缺失 | 终止并提示运行 `/t-task-check` |
| item 执行失败 | 写回 `last_error` 并停止当前 phase；重入从该失败 item 恢复 |
