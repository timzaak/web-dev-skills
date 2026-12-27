# PRD UX Review Contract

定义 `/t-prd` 交付前的体验复核：适用面、派发上下文、缺口分类与处置、输出结构与循环规则。复核角色只读：由其分类缺口并给出成稿改动，表达缺口经调用方核验依据后落笔，语义缺口交用户裁决，复核方不直接改写草稿。体验维度与写法基准见 [体验需求基线](${T_TOOLS_ROOT}/guides/product/ux.md)，角色见 `${T_TOOLS_ROOT}/agents/prd-ux-reviewer.md`，派发遵循 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`，用户裁决遵循 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`。本复核只判断体验是否已表达到可验收，不做视觉或交互设计，不替代 `/t-prd-check`。

## 触发与适用面

- **触发**：`/t-prd` 每次写入或更新 PRD 草稿与 draft user story 后、人机迭代与收尾前执行；人机迭代改动「前端/交互约束」或故事验收场景后重跑。
- **适用面**：调用方按体验需求基线的适用面表初判。PRD「前端/交互约束」标「不适用」且调用方确认本功能不新增、不改变任何人可见行为（页面内容与状态、CLI、通知/消息、面向用户的文案或产物）时跳过并记 `not_applicable`；其余情形均派发。复核方核验适用面声明，依证据推翻时写明理由。

## 派发上下文

调用方按 `subagent-dispatch.md` 注入角色全文后，仅附：

1. `<feature>`、`<domain>`、PRD 草稿与 draft user story 路径；账本、同名正式 PRD/故事、相关 PRD 路径（存在时）。
2. 体验基准入口：项目设计规范或组件库文档、既有同类页面、术语表（已知时给路径，未知时声明由复核方查证）；无障碍目标等级的已确认结论（如有）。
3. 本轮已确认的体验相关决策（`DEC` ID 与结论）及用户在对话中明确给出的体验要求。
4. 功能是否含模型生成、推断或自动决策能力。
5. 模式：`review`（首轮）或 `verify`（裁决落地后的复审，附本轮落笔的裁决与改动位置）。
6. `${T_TOOLS_ROOT}` 实际路径；运行时不保证子 agent 可读源仓库时，改为内联体验需求基线的「体验维度与落点」「可测指标」「用户故事场景的体验写法」及本契约的 `Review Procedure`、`Classification`、`Output` 全文。

## Review Procedure

`review` 模式做全量核查；`verify` 模式只核验落笔结果——裁决落地文本与 `completion` 改动是否正确落笔、是否引入新的不一致或实现细节、首轮 `needs_user_answer` 是否闭合。非本次改动引入的新缺口在 `verify` 中记入 `notes`，不再升级为裁决项，保证循环收敛。

1. 读取派发上下文所列文件与体验基准，核验适用面声明。
2. 按体验需求基线逐维度核查 PRD 的关键状态与异常、验收目标、前端/交互约束及故事场景。结论取决于项目现状（既有同类页面、设计规范、术语、无障碍等级）时先 Read/Grep 查证，不凭通用惯例臆断。
3. 逐缺口定级并按 `Classification` 归类；`completion` 类给出可直接落笔的成稿改动（原文与改后文本），`needs_user_answer` 类给出推荐与成稿文本。
4. 自检每条建议改动：仅触及 PRD 的关键状态与异常、验收目标、前端/交互约束及故事验收场景（术语与模糊表述的一致性修正可及 PRD 其他章节的措辞，不改变语义）；重构「前端/交互约束」时沿用 `${T_TOOLS_ROOT}/skills/t-prd/template.md` 的小节编号与名称；故事 ID、标题、优先级、角色引用与 GWT 结构不变，不新增、删除或重排故事（需要新故事时以 `recommended_change` 交调用方落笔）；无实现细节（端点、组件选型、样式、框架）；未新增范围、业务规则、权限或状态。
5. 自检建议文本本身：写入产物的 `after` 与 `recommended_change` 须符合 Artifact Trace 的正文独立性，不含 `DEC`/`Q` ID、账本路径或决策过程表述；不含 `check-decision-closure.py` 命中的未决表达，裁决未落地的内容不出现在 `changes`（对应小节留待 `recommended_change` 落笔时补齐）。
6. 按 `Output` 返回；自检不通过的条目不得作为建议返回，改记 `errors`；输入不可读或核查未完成置 `status=failed`。

## Classification

写不出具体用户场景（谁在哪一步遇到什么）的不算缺口，不报。

| 类型 | 判定 | 处置 |
| --- | --- | --- |
| `completion`（表达缺口） | 已确认语义已蕴含结论：PRD 正文、Active Decision、已发布基线或用户明确要求已规定，只是缺失、模糊或 PRD 与故事不一致；或用户已确认的体验基准（设计规范、既有同类页面）直接决定 | 返回成稿改动，调用方核验依据后落笔 |
| `needs_user_answer`（语义缺口） | 已确认来源对该体验点无结论，且各方案在范围、成本、用户流程或验收目标上存在取舍；或草稿体验语义与 Active Decision、已发布基线、用户明确要求冲突 | 不给成稿改动；返回裁决项并附推荐与成稿文本，由调用方按 Decision Interview 提问 |

体验基线与行业惯例只用于发现缺口和组织推荐，不构成产品选择的确认依据；拿不准结论是否已被确认时归 `needs_user_answer`。

**定级**：

- `P0`：草稿体验语义与 Active Decision、已发布基线或用户明确要求冲突；适用面声明与 PRD 内容矛盾。
- `P1`：主路径动作无可见结果；用户可触发的失败场景缺恢复路径或数据去向；不可逆或高代价操作无防护策略；模糊表述导致无法验收；PRD 与故事在体验语义上不一致。
- `P2`：一致性、文案、默认值、可控性、效率类缺口；无障碍底线未声明。
- **指标定级**：违反体验需求基线「可测指标」表（`UX-M*`）的缺口，severity 不得低于该指标「默认严重度」，触发上述 P0/P1 定性规则时上调；`metric_refs` 必须引用具体指标编号，禁止凭感觉定级。未违反指标的缺口沿用上述定性规则。

`completion` 类无论级别均返回改动；`needs_user_answer` 类中 `P0`/`P1` 全部返回，`P2` 仅在影响验收目标、范围或成本时返回，其余记入 `notes`。

视觉、布局、组件、动效与文案润色不属本层，不作为缺口；有价值时记入 `notes` 由调用方转述，不写入产物。

## Output

```json
{
  "status": "success|partial|failed",
  "summary": "体验复核结论",
  "mode": "review|verify",
  "applicability": "applicable|not_applicable",
  "applicability_reason": "适用面判断依据",
  "dimensions_reviewed": ["entry-path", "feedback-states", "error-recovery", "consistency-language", "control-defaults", "accessibility", "ai-interaction", "success-signals"],
  "findings": [
    {
      "id": "UX-001",
      "dimension": "feedback-states",
      "severity": "P0|P1|P2",
      "metric_refs": ["UX-M2"],
      "location": "<文件路径#章节 | 故事 ID 场景 N>",
      "evidence": "<草稿原文片段；已确认来源的路径与位置（如有）>",
      "problem": "谁在哪一步遇到什么",
      "basis": "<基线维度 + 标准条款 + 项目基准路径>",
      "classification": "completion|needs_user_answer"
    }
  ],
  "changes": [
    {"finding_id": "UX-001", "file": "...", "location": "...", "before": "...", "after": "..."}
  ],
  "needs_user_answer": [
    {
      "question": "...",
      "evidence": "...",
      "decision_point": "...",
      "blocked_action": "...",
      "recommendation": "推荐方案、依据与主要代价",
      "recommended_change": "采纳推荐时写入 PRD/故事的具体文本与位置"
    }
  ],
  "notes": ["非阻塞观察或设计阶段建议"],
  "errors": []
}
```

- **状态映射**：`success` = 复核完成且 `needs_user_answer` 为空（含 `not_applicable`）；`partial` = 复核完成但存在 `needs_user_answer`；`failed` = 输入不可读或核查未完成（`errors` 列明）。
- **`metric_refs`**：finding 违反体验需求基线「可测指标」表时引用对应指标编号（如 `UX-M2`）；非指标类缺口填 `[]`。
- **`needs_user_answer`**：前四字段沿用 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 的 Agent Decision Gap，`decision_point` 用以 `ux.` 开头的稳定语义键；`recommended_change` 须为可直接落笔的成稿文本（只含写入产物的需求文本，不含操作说明），使肯定回答即可落地。
- **`changes`**：与 `completion` 类 finding 一一对应，`before` 为草稿原文；`verify` 模式下不得出现与落笔裁决无关的新改动。
- **幂等**：草稿未变时重复派发应返回同一组缺口（相同位置与主题），不新增、不放大；已落笔的 `completion` 改动在 `verify` 中不再出现。

## 调用方消费与循环

- **首轮**（`review`）：逐条核对 `changes` 的 `evidence` 与 PRD Grill Snapshot、账本、已发布基线一致后落笔（`before` 与现文不符时按 `location` 定位改写，依据不成立的条目不落笔并说明，`after` 中残留的 `DEC`/`Q` ID 或未决表达先剔除）；随后重跑 `check-decision-closure.py`。
- **有裁决项**（`partial`）：按 Decision Interview 一轮提问（每题附 `recommendation`），答复入账（`Topic` 以 `ux.` 开头，如 `ux.export.failure-recovery`）并刷新 `PRD Trace`；按 `recommended_change` 或用户改写内容落笔后以 `verify` 模式重派一次。
- **停止条件**：`verify` 仍返回 `needs_user_answer` 时停止循环并报告剩余项与原因；`verify` 返回的 `changes` 落笔后仅重跑闭合扫描，不再派发；禁止调用方或复核方自行折中写入。
- **复核记录**：复核收敛（`verify` 通过或适用面 `not_applicable`）后，调用方将记录落盘 `.ai/quality/prd-ux-review-<feature>-<YYYYMMDD-HHMMSS>.md`：`review_mode`、最终 `status`、findings 逐条（位置、维度、severity、`metric_refs`、处置结果）、`needs_user_answer` 收敛结论。该记录是 `/t-prd-check` UX Review Gate（见 `${T_TOOLS_ROOT}/protocols/prd-check-rubric.md`）与验收侧 UX 门禁（见 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md`）的核验依据；记录缺失时下游按「体验复核未跑」处理。
- **`review_mode`**：`subagent`（派发成功）| `inline`（降级执行）| `skipped`（适用面 `not_applicable`）| `unexecuted`（未能完成），调用方在收尾如实标注。
- **降级**：运行时无子 agent 能力或派发失败时，主会话按同角色与本契约执行并在收尾注明 `review_mode: inline`；内联模式缺少独立上下文，须额外逐项核对写作时自行补入的体验行为（状态表现、默认值、防护方式、操作命名）是否均有确认依据，无依据者一律归 `needs_user_answer`。无法完成时保留草稿，以 `review_mode: unexecuted` 如实报告。
- **门禁**：复核完成且 `needs_user_answer=0` 方可收尾；`notes` 仅转述，不写入产物。
