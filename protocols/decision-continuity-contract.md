# Decision Continuity Contract

本协议定义 feature 在 Decision、PRD、Tech Research、Design、Task 之间的决策持久化、用户决策暴露和下游消费规则。

## Runtime Artifact

- **决策日志（Decision Log）**：以稳定 ID 逐条记录决策、依据与替代历史的日志，文件为 `.ai/decision-log/<feature>.md`。
- Decision Brief 仍负责立项、Scope Direction 和初始 D0/D1 决策。
- 决策日志以人的决策为主，只保存用户已确认决策、重要的跨阶段 AI 决策以及已解决或延期的问题。
- PRD、Tech Research、Design 和 Task 保留自身领域事实；决策日志只保存足以避免重复提问和追踪覆盖关系的决策摘要，不复制整份上游文档。

旧 feature 没有决策日志时，从已有产物中的用户已确认决策初始化。历史 AI 决策也必须符合下述入账条件；事实、Open Questions、假设和风险不得当作决策迁入。

决策日志是单轮流程产物，生命周期止于 `t-prd-publish`：发布时把仍然有效的 D0/D1 决策内化为正式 PRD 的产品语义，正式文档不携带 DEC/Q ID，D2 决策留在其所属产物；随后移除决策日志。同 feature 后续轮次按上文初始化规则从已发布产物重建。

## Entry Gate

- 用户确认的 D0/D1 决策必须入账；用户回答后同步更新对应 DEC/Q。
- AI 的 D2 决策默认留在所属产物。只有影响多个后续阶段、反转代价高或解决架构级分歧时才入账，并在 `Rationale` 和 `Affects` 中说明原因与影响。
- 如果决策改变产品语义、风险接受、显著成本或兼容承诺，必须由用户确认，不属于 AI 自主决策。
- 可查明的事实和命名、局部实现、一般测试组织等日常取舍不入账。

## Confirmation Evidence

**确认依据（Confirmation Evidence）**：产品选择的确认仅限三类来源——用户明确要求或接受、可追溯的有效用户决策、适用且本轮未改变的正式 PRD / user story 基线。引用具体来源，已有依据不重复问。

草稿和技术可行性调研中的产品结论须追溯上述依据；代码和外部资料只能证明事实。合理推断、惯例、AI 推荐或用户未反对均不算确认。缺少依据的当前产品选择归为 `needs_user_answer`；事实调查和 D2 工程取舍仍按原分类处理。

## Stable IDs

**稳定标识（Stable IDs）**：决策与问题分别使用固定格式的稳定 ID。

- 决策 ID：`DEC-<feature>-NNN`
- 问题 ID：`Q-<feature>-NNN`
- ID 一经被下游引用不得复用或改名。
- 已确认决策发生变化时创建新 DEC，并用 `Supersedes` 指向旧 DEC；旧记录保留并标记 `Superseded`。

## Required Structure

```markdown
# <feature> Decision Log

## Active Decisions

| ID | Level | Topic | Decision | Rationale | Decided By | Source | Affects | Reopen When | Supersedes |
|---|---|---|---|---|---|---|---|---|---|
| DEC-...-001 | D0/D1/D2 | stable.topic.key | ... | ... | user/agent | path#section | prd/design/task/test | ... / — | — |

## Resolved Questions

| ID | Topic | Resolution | Decision ID | Source |
|---|---|---|---|---|
| Q-...-001 | stable.topic.key | ... | DEC-...-001 | conversation / path#section |

## Deferred Questions

| ID | Topic | Why Non-blocking Now | Owner Stage | Must Resolve Before | User Informed |
|---|---|---|---|---|---|
| Q-...-002 | stable.topic.key | ... | t-design | t-super-run | yes |

## Superseded Decisions

| ID | Superseded By | Previous Decision | Source |
|---|---|---|---|
```

`Topic` 使用稳定、可检索的语义键，例如 `save.cloud-sync`、`scope.multiplayer`。同一语义问题即使措辞不同也复用同一 Topic。

## Decision Exposure Gate

**决策暴露（Decision Exposure）**：任何阶段在写入或交付产物前，必须先把不确定项分成以下四类：

| 类型 | 判定 | 必须动作 |
|---|---|---|
| `fact_lookup` | 可从仓库、既有文档或外部权威来源查明 | 先调查，不询问用户，不写成待确认 |
| `agent_decision` | D2 工程取舍，且不改变需由用户确认的边界 | agent 明确选择并记录在所属产物；符合 Entry Gate 时才回写决策日志 |
| `needs_user_answer` | 影响目标、范围、业务规则、权限/安全边界、显著成本、兼容性、用户流程、验收目标或风险接受 | 先查决策日志；未解决时立即使用 `AskUserQuestion`，回答前停止写入或交付 |
| `verification_action` | 当前方向已确定，只缺不需要用户选择的外部证据 | 记录验证对象、负责人、完成条件和失败影响，不写成待确认决策 |

完成态不变量：

- PRD、Tech Research、Design 和 Task 中 `needs_user_answer` 必须为 `0`。
- `Deferred Questions` 只允许保存确实不影响当前产物、已指定 owner stage 和最迟解决阶段的问题。
- 写入延期问题前必须在本轮响应中明确告知用户；`User Informed` 只能在告知后写 `yes`。
- 到达 `Must Resolve Before` 对应阶段时，延期问题自动变为 `needs_user_answer`。
- 不能因为文档状态是 `Draft` 就把用户决策静默写入正文。

## Before Asking

环境无 `AskUserQuestion` 时，用可用提问工具或对话等待用户回答；空响应、超时和未回复均不算确认。

任何 `AskUserQuestion` 前必须：

1. 读取 `.ai/decision-log/<feature>.md`、相关 Decision Brief 和当前上游产物。
2. 按 Topic 检查 Active Decisions、Resolved Questions 和 Deferred Questions。
3. 已解决时直接采用，不重复询问。
4. 只有出现新冲突证据或满足原决定的重开条件时才重新提问；问题中必须引用旧 DEC、冲突证据和被阻塞动作。
5. 用户回答后，先写入或更新 Decision Log，再更新拥有该事实的 PRD、Tech Research 或 Design。

## PRD Clarification Gate

**澄清门禁（Clarification Gate）**：`/t-prd` 写入 PRD / draft user story 前、`/t-prd-check` 评分前执行的澄清检查：

- 按本轮变化检查：问题与角色价值、范围与优先级、主流程、业务规则与权限、关键异常、成功与验收目标。
- 临时 `PRD Grill Snapshot` 记录问题陈述、成功信号、事实，以及逐 Topic 的产品选择、结论、确认依据或缺口；不适用项注明理由。Snapshot 不持久化，检查阶段从源文档重建。
- 缺少产品裁决时主动提问，不等用户邀请；一次一个问题，给推荐答案。模糊回答继续追问，回答引入变化时重查相关项。
- 所有适用项有确认依据、主流程和关键异常可验收、`needs_user_answer=0` 才能写入；包含范围、排除范围（或明确暂无排除项）和至少一条成功信号均须有依据。非当前问题才可按前述规则延期。
- 首次提问或零提问写入前，简述依据和缺口。已明确的内容不重复问，不设最低提问数量；恢复时先读决策日志重建 Snapshot。

## Artifact Trace

### PRD 内容与追踪

PRD 草稿与正式 PRD 均须把当前有效的产品决策转写为对应章节中的需求内容：范围选择写入范围界定，权限、状态和异常规则写入业务规则，用户流程写入功能需求或交互约束，成功条件写入验收目标。带产品语义的 Resolved Question 同样处理；D2 工程取舍留在所属技术产物。

- PRD 应独立表达完整的当前产品要求，不能依赖读者查决策日志才能理解。不得以“已确认决策”或 Decision Log 章节、决策日志表格、问答记录、DEC/Q ID、替代历史或决策日志路径承载需求；必要的产品理由直接写在相关规则旁。
- 例如，“DEC-...：用户选择仅管理员可导出”应写成业务规则“仅管理员可导出数据”，并在验收目标中覆盖其他角色被拒绝的场景。
- PRD 的追踪关系保存在 Decision Log 的 `PRD Trace` 章节，使用下表逐项记录影响 PRD 的 Active Decision；`Artifact Location` 指向 PRD 文件及章节。PRD 更新或决策替代后同步更新映射，不在 PRD 中重复保存。
- 更新旧 PRD 时，先将仍有效的结论融入正文、将追踪关系迁回决策日志，再移除决策章节和记录元数据；不得只删除章节而丢失需求。决策日志缺失时按初始化规则重建；已发布 PRD 不因决策日志已移除而要求补写追踪表或 ID。
- 发布时先核对正文已覆盖所有有效产品结论，再按生命周期规则移除决策日志。下游阶段从决策日志读取 DEC ID，从 PRD 读取产品语义。

### 追踪表

Tech Research、Design 和 Task 在自身文档或现有决策章节中提供下表；PRD 使用上述决策日志中的 `PRD Trace`：

| Decision ID | Applied / Not Applicable / Superseded | Artifact Location | Notes |
|---|---|---|---|

- 所有对当前阶段有影响的 Active Decision 必须逐项标记。
- `Not Applicable` 必须说明原因。
- 不得引用 Superseded Decision 作为当前依据。
- 新增的 D0/D1 用户决策必须回写决策日志；D2 只有符合 Entry Gate 时才回写，其余留在所属产物。

## Closure Scan

**闭合扫描（Closure Scan）**：生成阶段在交付 PRD、Tech Research 或 Design 前对产物运行未决项扫描：

```bash
python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <artifact-path>
```

扫描结果只是候选未决表达，不代替语义分类：

- 命中用户决策 → 标记 `needs_user_answer`，提问并停止。
- 命中 agent 授权范围内的 D2 → 作出决定并记录在所属产物；通过 Entry Gate 时才同步至 Decision Log。
- 命中事实缺口 → 调查。
- 命中外部验证 → 改写为明确验证动作。
- 只有重新扫描通过后才可交付产物。
- 零命中不等于已确认；仍须核验新增或变更的产品选择的依据，包括直接写成确定句的结论。

## Agent Decision Gap

角色返回的 needs_user_answer 每项统一包含 question、evidence、decision_point、blocked_action。角色只报告缺口，由 skill 查决策日志、按 Decision Exposure Gate 分类并提问，不自行推进状态或选择未确认的项目规则。

字段位置由输出契约规定：执行结果位于 task_completion，设计结果位于 design_result；slot 规划结果使用顶层字段。非空时不能将依赖该答案的产物当作成功；无关工作可以继续收集事实。
