# PRD Check Rubric

## Evaluation Goals

校验 PRD 完整性与分层合规性、用户故事质量、PRD 与故事自洽性；核查 `.ai/prd` 与 `.ai/user-stories` 草稿相对 `docs/prd` 与 `docs/user-stories` 已发布基线是否存在未说明冲突；拦截实现细节混入（接口/建表/schema）、静默未决表达，并核验新增/变更产品选择（含确定句与遗漏项）的确认依据。

## Scoring

与 `${T_TOOLS_ROOT}/protocols/design-check-rubric.md`、`${T_TOOLS_ROOT}/protocols/task-check-rubric.md` 同口径：按制品拆分两份独立 **100 分**（`PRD Score`、`User Story Score`），维度分值之和恒为 `100`，维度内扣分下限 `0`（不计负）；一致性不计分，作独立 `pass / fail` 门禁；`needs_user_answer` 不参与扣分或 P0 计数，属评分前阻塞态。

| 分数 | 维度 | 分值 | 判定焦点 |
| --- | --- | ---: | --- |
| `PRD Score` | 基础章节 | 40 | 必需章节齐备且标题匹配规范 |
| `PRD Score` | 用户故事引用 | 20 | 链接有效、优先级完整、含汇总章节 |
| `PRD Score` | 分层与禁止内容 | 25 | 无实现细节、接口明细、建表、文件索引或过期实施状态 |
| `PRD Score` | 草稿与发布基线 | 15 | 发布目标明确、差异可解释、无未说明核心冲突 |
| `User Story Score` | 结构 | 30 | 三要素、GWT 验收标准、场景完整性 |
| `User Story Score` | INVEST | 40 | 六原则逐项判定 |
| `User Story Score` | 禁止内容与门禁 | 30 | 无技术实现/表格/代码/API/建表；新文档过 New-Document Gate |

### PRD Score — 基础章节（40）

| 检查项 | 匹配模式 | 分值 |
| --- | --- | ---: |
| 标题元数据 | `^\*\*创建时间\*\*\|^\*\*优先级\*\*` | 2 |
| 相关用户故事 | `^## 1\. 相关用户故事` | 4 |
| 范围界定 | `^## 2\. 范围界定` | 8 |
| 需求概述 | `^## 3\. 需求概述` | 4 |
| 业务规则与状态 | `^## 4\. 业务规则与状态` | 4 |
| 功能需求 | `^## 5\. 功能需求` | 4 |
| API 相关约束 | `^## [0-9]+\. API 相关约束` | 4 |
| 前端/交互约束 | `^## [0-9]+\. 前端/交互约束` | 4 |
| 参考资料 | `^## [0-9]+\. 参考资料` | 6 |

缺失扣对应分值；多余章节不额外扣分。

### PRD Score — 用户故事引用（20）

| 检查项 | 验证标准 | 分值 |
| --- | --- | ---: |
| 用户故事链接有效性 | 引用链接存在且可定位（允许 `docs/user-stories/...` 或 `.ai/user-stories/...`，后者报告须标 draft 来源属性） | 10 |
| 优先级标注 | 含 P0/P1/P2 标注 | 5 |
| 优先级汇总表 | 含优先级汇总章节 | 5 |

### PRD Score — 分层与禁止内容（25）

逐项核验，扣至 0 为止（部分项同时升级 P0，见 [Severity](#severity)，扣分与严重度独立记录）。前两项为“应有缺失”扣分，其余为“禁止出现”扣分：

| 检查项 | 判定条件 | 扣分 |
| --- | --- | ---: |
| 接口说明引用 | API 章节缺失相关接口说明或设计文档引用 | -2 |
| 能力边界 | API 章节缺失能力范围、访问控制、边界原则 | -3 |
| 端点明细 | 出现 `GET /api`、`POST /api`、`PUT /api`、`DELETE /api` | -5 |
| schema 表格 | 出现请求/响应字段表或参数表 | -3 |
| 数据库设计 | 出现 `CREATE TABLE`、`ALTER TABLE`、`migration`、`数据库表` | -3 |
| 代码类型示例 | 出现 `pub struct`、`interface Xxx`、技术代码块 | -3 |
| 技术设计承接 | 出现 `技术设计承接`、`.ai/design/`、`.ai/future/` | -3 |
| 过去时/历史内容 | 出现 `已废弃`、`旧系统`、`原有`、`重设计前`、`架构迁移说明` | -2 |
| 代码文件索引 | 出现 `相关文件索引` 章节或具体代码文件路径列表（`t-anchor` 注释豁免，见 `${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md`） | -3 |
| 实施进度状态 | 出现 `当前实现状态`、`已完成`、`未完成`、`已实现`、`未实现`、`完成比例`、`实现进度` 等易过期状态 | -3 |
| 决策内容内化 | 违反决策连续性协议 Artifact Trace 的 PRD 内容边界（含账本形式需求内容） | -3 |

### PRD Score — 草稿与发布基线（15）

仅 `.ai/prd/<domain>/<feature>.md` 存在时启用；草稿不存在时本维度计 0 且不视作扣分：

| 检查项 | 判定标准 | 分值 | 未通过严重度 |
| --- | --- | ---: | --- |
| 发布目标明确 | 可定位 `docs/prd/<domain>/<feature>.md` 作 create/update 目标 | 5 | P1 |
| 差异可解释 | 草稿相对正式 PRD 的目标、范围、规则、状态、验收目标变化可识别 | 5 | P1 |
| 无核心冲突 | 草稿与正式 PRD 在业务边界、权限规则、验收目标上无未说明冲突 | 5 | P0 |

### User Story Score — 结构（30）

| 检查项 | 判定标准 | 分值 |
| --- | --- | ---: |
| 用户故事格式 | 含“作为 / 我希望 / 从而”三要素 | 10 |
| GWT 验收标准 | 含 Given/When/Then 格式 | 15 |
| 场景完整性 | 至少 1 个成功场景 + 关键失败场景 | 5 |

### User Story Score — INVEST（40）

| 原则 | 判定标准 | 分值 |
| --- | --- | ---: |
| Independent | 故事间无强制交付顺序耦合 | 7 |
| Negotiable | 可协商，未锁死实现方案 | 6 |
| Valuable | 具清晰用户/业务价值 | 7 |
| Estimable | 范围清晰可粗估 | 7 |
| Small | 单迭代可交付 | 6 |
| Testable | 验收标准可测试覆盖 | 7 |

明显违反（如无法独立验收、价值不清或不可测）同时记 `P1`。

### User Story Score — 禁止内容与门禁（30）

扣至 0 为止，不计负：

| 检查项 | 检查模式 | 扣分 |
| --- | --- | ---: |
| 技术实现章节 | `【技术实现】` | -8 |
| 技术视角 | `系统支持\|后端需要\|使用 Redis\|数据库表` | -4 |
| 技术表格 | `Provider 表\|provider 表\|oauth_provider_config` | -4 |
| 实现细节 | `验证码 60 秒\|调用.*接口\|前端使用\|API 路径\|新增字段\|数据库迁移` | -4 |
| 代码示例 | ```(javascript\|typescript\|rust\|python\|go\|java)` | -4 |
| 无用户/价值 | `增加按钮\|实现导出\|优化流程` | -3 |
| 模糊表述 | `良好体验\|合理处理\|适当提示` | -3 |
| API 文档 | `GET /api\|POST /api\|HTTP 状态码` | -4 |
| 数据设计 | `CREATE TABLE\|ALTER TABLE\|索引\|建表` | -4 |

### New-Document Gate

创建时间 `< 7` 天的新文档须全量满足：无 `【技术实现】` 章节、无技术表格、无代码示例、无 API 文档、无建表/迁移/schema/类型定义等实现细节。违反任一项直接判 **P0**，不参与上述扣分计算。

## Consistency Gate

独立 `pass / fail` 门禁（不计分），任一项不通过即整体 `fail` 并列出阻塞项：

| 检查项 | 判定标准 | 通过条件 |
| --- | --- | --- |
| 用户故事链接 | PRD 引用链接可定位 | 全部有效 |
| 优先级一致 | PRD 与用户故事优先级一致 | 无冲突 |
| 角色引用 | 用户故事角色存在于 `docs/user-stories/_roles.md` | 全部存在 |

草稿与发布基线差异归 [PRD Score — 草稿与发布基线（15）](#prd-score--草稿与发布基线15)；本门禁仅检验 PRD 与 user story 间自洽性。

## UX Review Gate

独立于分数计算的门禁（不参与扣分），评分前核验目标制品的体验复核状态。体验维度不再是 `P2` 引用：复核未跑或 `P0`/`P1` 未清零时量表封顶。

**核验依据**（按优先级取最近一次）：`.ai/quality/prd-ux-review-<feature>-*.md` 复核记录（见 [体验复核契约复核记录](${T_TOOLS_ROOT}/protocols/prd-ux-review-contract.md)）；同会话内 `/t-prd` 收尾输出的体验复核结论。记录缺失或不可读时按「未跑」处理，禁止假设已复核。

**封顶规则**：出现任一情形，`PRD Score` 与 `User Story Score` 均封顶 `70`（打回档）：

- 体验复核未跑（记录缺失、`review_mode: unexecuted`）或功能有用户可见面而适用面声明缺失；
- 复核 `status=partial`（`needs_user_answer` 未收敛）；
- 最近一次复核仍存在未处置的 `P0`/`P1` findings（`completion` 改动已全部落笔并经 `verify` 收敛的除外）。

适用面 `not_applicable`（无用户可见面且附声明依据）时本门禁记 `not_applicable`，不封顶。报告须显式输出本门禁结论；封顶时标注原因（`未跑` / `未收敛` / `P0/P1 未清零`，并列明对应 findings 条目）。解除封顶须由 `/t-prd` 重跑体验复核至收敛，再重跑本检查。

## Final Score

- `PRD Score = 基础章节(40) + 用户故事引用(20) + 分层与禁止内容(25) + 草稿与发布基线(15)`（`0–100`）。
- `User Story Score = 结构(30) + INVEST(40) + 禁止内容与门禁(30)`（`0–100`）。
- 一致性门禁：`pass / fail`。无跨制品合并 `Total Score`，报告并列输出两份分数与一致性结论。
- UX Review Gate 触发封顶时，两份分数按封顶值 `70` 参与评级，并在报告中标注封顶原因；解除原因后按实际得分重评。

## Severity

### P0

- 缺失核心 PRD 章节；用户故事无验收标准；新文档含 `【技术实现】` 章节或违反 New-Document Gate 任一条款。
- PRD 含端点、schema、建表等实现细节；含技术设计承接、`.ai/` 路径引用或代码文件索引（`t-anchor` 注释豁免，见 `${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md`）；含易过期实施进度状态（完成/未完成/已实现/完成比例/实现进度等）。
- 草稿 PRD 或 draft user story 与已发布基线在核心业务边界、角色、权限规则或验收目标上存在未说明冲突。

`needs_user_answer` 不计入 P0/P1/P2，属评分前阻塞状态，须先完成用户裁决与源文档修正。

### P1

- PRD 缺必要接口说明引用；验收标准模糊；INVEST 明显违反；旧文档含技术表格。
- 草稿 PRD 或 draft user story 与已发布基线存在需发布确认的差异但未说明差异性质。

### P2

- 前端/交互约束不完整（有用户可见面时的完整性基准见 `${T_TOOLS_ROOT}/guides/product/ux.md`）；一般格式问题。

## Hard Gates

- `PRD Score` 与 `User Story Score` 各自维度分值之和必须等于 `100`；每项扣分须具文件定位。
- 存在 `confirmed P0` 时对应制品判不通过（PRD P0 → PRD 不通过；User Story P0 → User Story 不通过）；`disputed` 或 `assumption` 不计 P0。
- Consistency Gate `fail` 时无论分数高低整体判不通过。
- UX Review Gate 判定「未跑 / 未收敛 / P0/P1 未清零」时，无论原始得分高低，两份分数均以 `70` 为上限输出；不得以 P2「表达改进」名义规避封顶。
- 存在 `needs_user_answer` 时禁止给出通过结论，须先经 `AskUserQuestion` 解决。
- `P2` 不阻断结论，仅作修复建议。

## Grade Bands

| 分数 | 等级 | 建议 |
| --- | --- | --- |
| `90–100` | 优秀 | 可进入下游 |
| `75–89` | 良好 | 建议先修 P1 |
| `60–74` | 需改进 | 必须修 P0/P1 |
| `<60` | 不合格 | 建议重写关键章节 |

两份分数分别评级；一致性 `fail` 或存在 `confirmed P0` 时无论分数均判不通过。

## Decision Closure Gate

评分前按 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 执行：

1. 读取账本（如存在）与需求来源，按 PRD Clarification Gate 重建依赖与确认依据，复核已选分支的遗漏和已排除分支的残留要求（已发布正式基线不因账本已移除而重确认）。
2. 运行 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <prd-path>`。
3. 将缺口分类为 `fact_lookup` / `agent_decision` / `needs_user_answer` / `verification_action`。
4. `needs_user_answer > 0` 时按 Decision Interview 分轮澄清，回答前禁止评分或放行；答复入账后先由 `/t-prd` 更新 PRD，再重扫重检。

**完成态不变量**：`needs_user_answer=0`；PRD Clarification Gate 通过；有效决策已按 Artifact Trace 融入正文且追踪留账本（不要求 PRD 含决策章节或 DEC/Q ID）；账本存在时受影响 Active Decision 均映射于 `PRD Trace` 且正文不采 `Superseded` 决策（账本已移除时按正式产品语义核验）；不含“待确认”“需确认”“待定”“TBD”“需要用户决定”“后续确认”“暂定”等未决表达。

## Output Requirements

- **控制台摘要与报告必填**：`PRD Score` 与 `User Story Score`（总分、等级、分维得分）、一致性门禁结论（`pass`/`fail` 及阻塞项）、UX Review Gate 结论（`passed`/`not_applicable`/封顶及原因与条目）、P0/P1/P2 统计、质量门禁结果（New-Document Gate、Decision Closure Gate）、PRD 分层检查结果、前 3 个关键问题、报告路径、用户澄清状态（无阻塞澄清 / 已通过 `AskUserQuestion` 解决 / 等待用户回答）、Decision Log 路径与决策闭合扫描结果。
- **详细报告补充**：总体评估、质量门禁、PRD 分层检查、各功能按维度表逐项得分、P0/P1/P2 问题清单、优先修复建议。
