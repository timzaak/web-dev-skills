# Acceptance Contract

所有 accept agent、独立 Demo 验收入口及任务编排在验收前读取。本协议是验收输入、结论、报告、只读边界与结果消费的唯一契约源（SSOT）；领域 guide 仅补充检查对象与证据，专项协议仅补充领域门禁。行为验证、阶段承接与运行证据复用遵循 [验证证据协议](${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md)。

## 输入与范围

- **强制输入**：feature 或目标文件、当前 phase、适用任务、本轮变更范围、设计与需求来源、上游 Handoff、实际命令与原始证据入口、验证责任表、上游待验证场景。
- **来源判定**：设计适用性按 [core quality](${T_TOOLS_ROOT}/guides/core/quality.md)；需求与故事映射按 [需求来源协议](${T_TOOLS_ROOT}/protocols/requirement-source-contract.md)，禁止以任务命名前缀跳过检查。
- **范围边界**：仅审查当前变更范围及其依赖与回归风险。逐项判定必要门禁，不适用项须附范围依据；禁止为满足模板新增前端、API、设备或测试框架。缺失影响验收目标的上下文时记为 `unverified` 并交回调用方裁决，禁止假设放行。

## 门禁、问题与结论

**门禁枚举**：`passed | failed | unverified | not_applicable`。`passed` 须具可复核证据；`not_applicable` 须具范围依据，禁止以不适用掩盖环境、账号、设备、工具或运行结果缺失。门禁表禁止为空；全部不适用时交回调用方确认范围，不得放行。

**缺陷分级**：
- `P0`：无法构建/运行、核心流程阻塞或其他交付阻断缺陷。
- `P1`：功能、公共契约、权限/安全边界或本轮验收目标受损。
- `P2`：不影响验收目标的维护性、结构或表达改进；复杂度、重复代码与类型写法本身不自动升级，按实际行为风险定级。

| 结论 (`acceptance_result`) | 判定条件 | `task_completion.status` |
| --- | --- | --- |
| `REJECTED` | 任一必要门禁 `failed`/`unverified`，或存在未解决 `P0`/`P1` | `failed` |
| `ACCEPTED_WITH_IMPROVEMENTS` | 必要门禁全 `passed`，仅存在 `P2` | `success` |
| `ACCEPTED` | 必要门禁全 `passed`，无未解决问题 | `success` |

**不变量**：`REJECTED` 优先于其他结论；评分、重复率或平均覆盖率不得抵消必要门禁（本协议不要求评分）。Demo 须按本轮必要故事场景逐项核对关键断言与有效整文件执行证据，禁止以已测场景占比豁免必要场景。后续阶段承接仅按验证证据协议放行，禁止将未执行场景标为 `passed`；最终承接阶段不得残留待验证项。

### UX 门禁（用户可见面必查）

变更涉及用户可见面或执行 `ux-walkthrough` 验收时，须在门禁表单列必要门禁 `ux_acceptance`（禁并入功能门禁或以 e2e 断言通过替代）；无用户可见面时标 `not_applicable` 并附范围依据。

- **标准与证据**：对照调度方注入的 PRD UX 子节与 [体验需求基线可测指标](${T_TOOLS_ROOT}/guides/product/ux.md)（`UX-M1`–`UX-M7`）逐项出结论；须具备桌面与 375px 移动端截图（移动端不在范围时附依据）、主路径逐步走查记录、7 态状态矩阵逐项证据，证据缺失记 `unverified`。
- **分级**：主路径走不通、状态缺失致死胡同、移动端不可用均为 UX `P1`（直接 `REJECTED`）；其余违规按指标默认严重度起判，触发本协议 `P1` 定义时上调；禁止擅自降为 `P2`，降级须写明理由并经用户确认。

## 只读边界与派生物

- **副作用隔离**：禁止修改业务源码或测试、禁止修复断言、禁止读写任务 `.state.json`（状态迁移与修复调度归调用方）。允许写入 `.ai/quality/` 报告及附件，执行项目真实命令生成日志/缓存/构建/测试派生物，并在隔离测试环境完成验证与清理（证据存活按验证证据协议）。
- **基线漂移隔离**：验证脚本、运行索引或基线漂移须与产品回归分列报告，记为环境/harness 缺口；禁止篡改文档或基线掩盖产品缺陷。
- **受版控生成物**（如 OpenAPI/API 客户端）：仅在项目具明确生成命令、输出范围已知且本轮需要时允许生成，禁止手工编辑。须核对前后 diff、报告实际变更并重验受影响消费者；若致使上游证据失效，交回编排层按证据协议重开对应验证，禁止沿用旧成功。存在未知写入、自动修复源码或无法区分用户已有改动时交回 dev，禁止扩大写入范围或回滚用户改动。
- **重复代码核查**：优先复用有效证据；项目具现有工具或变更具明显复制风险时限定受影响源码并排除生成物。无工具时可人工核查并说明依据，禁止自动安装工具，禁止以固定百分比替代缺陷判定。

## 报告与结构化返回

**落盘路径**：单目标写入 `.ai/quality/<agent-name>-<feature-or-target>-<YYYYMMDD-HHMMSS>[-unique].md`（目标名须区分同名文件与共享 agent 不同 phase；同秒重试追加唯一后缀，禁止覆盖旧报告）。批量另写 `<agent-name>-summary-<YYYYMMDD-HHMMSS>[-unique].md`，引用全部单文件报告并统计结论。

**批次聚合**：任一目标拒绝或未完成 → 批次 `REJECTED`；否则存在改进项 → `ACCEPTED_WITH_IMPROVEMENTS`；其余 → `ACCEPTED`。汇总返回同结构验收字段，`report_path` 指向汇总报告，按文件汇集门禁、问题与待承接场景且不得遗漏派发失败。无目标时报告无可验收目标，禁止生成通过结论。

**报告必填内容**：范围与来源、本轮结论、必要门禁及证据复用依据、P0/P1/P2 问题（位置/证据/影响/修复建议）、未验证场景及承接位置、派生物变化与清理结果；明确区分“本阶段通过”与“业务验收待完成”。

**结构化扩展**：在 [agent output](${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md) 的 `task_completion` 内强制补充以下字段（禁止以自然语言替代）：

| 字段 | 契约约束 |
| --- | --- |
| `acceptance_result` | `REJECTED \| ACCEPTED_WITH_IMPROVEMENTS \| ACCEPTED` |
| `report_path` | 已成功落盘且可读的本轮报告路径 |
| `gates` | 必要门禁数组：`{name, result, evidence[], reason?}`；`failed`/`unverified`/`not_applicable` 必填 `reason` |
| `findings` | 未解决问题数组：`{severity, location, evidence[], impact, suggested_fix}`；无问题为 `[]` |
| `pending_verification` | 后续承接数组：`{scenario, owner, location}`；无承接为 `[]` |

`change_scope` 仅表达实际改动非检查范围（仅写报告/日志时全部为 `false`，键集以 agent output 协议为准；受版控生成物变化按实际层标注）。完成全检但检出缺陷仍返回 `REJECTED`/`failed`。报告写失败、字段缺失或结论与门禁/问题矛盾均判无效输出，禁止编造路径或按通过处理。

## 调用方消费与恢复

- **消费门禁**：调用方须核验报告存在、结构完整且结论与证据一致，禁止仅凭 `status=success` 结项；仅有效 `ACCEPTED` 或 `ACCEPTED_WITH_IMPROVEMENTS` 允许完成当前验收。无效输出保留失败原因并重取有效报告，主会话禁止代出或改写结论。
- **失败路由与重入**：有效拒绝交回对应 dev/test 责任方，修复重测后重验；环境或用户裁决缺口先解除前置条件，禁止空转派发。状态迁移与停止/重试由各入口协议定义，accept 不跨阶段编排。重入时先校验已有证据有效性，仅补缺失/失效验证并输出独立新报告；历史中断或旧成功不可替代本轮结论。
