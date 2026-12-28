# PRD UX Review Contract

定义 `/t-prd` 交付前只读体验复核的适用面、派发上下文、分类定级、输出结构与循环规则。维度与可测指标 SSOT 见 [体验需求基线](${T_TOOLS_ROOT}/guides/product/ux.md)，角色见 `${T_TOOLS_ROOT}/agents/prd-ux-reviewer.md`，派发见 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`，裁决见 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`。本复核只判断体验是否可验收，不做视觉/交互设计，不替代 `/t-prd-check`。

## 触发与适用面

- **触发**：`/t-prd` 每次写入/更新 PRD 草稿与 draft user story 后、人机迭代与收尾前；人机迭代改动「前端/交互约束」或故事场景后重跑。
- **适用面**：按 `ux.md` 适用面表初判。仅「前端/交互约束」标「不适用」且不改变任何人可见行为时跳过并记 `not_applicable`；其余均派发，复核方可依证据推翻适用面声明。

## 派发上下文

按 `subagent-dispatch.md` 注入角色全文后仅附：

1. `<feature>`、`<domain>`、PRD 草稿与 draft user story 路径；账本、同名正式 PRD/故事、相关 PRD 路径（存在时）。
2. 体验基准入口（设计规范/组件库文档/既有同类页面/术语表，未知时由复核方查证）及已确认的无障碍目标等级（如有）。
3. 本轮已确认的体验相关决策（`DEC` ID 与结论）及用户明确给出的体验要求；功能是否含 AI 生成/推断/自动决策。
4. `mode`：`review`（首轮）或 `verify`（裁决落地后复审，附本轮裁决与改动位置）。
5. `${T_TOOLS_ROOT}` 实际路径；子 agent 无法读源仓时，内联 `ux.md`「体验维度与落点」「可测指标」「用户故事场景的体验写法」及本契约 `Review Procedure`、`Classification`、`Output`。

## Review Procedure

`review` 做全量核查；`verify` 只核验裁决与 `completion` 改动落笔是否正确、是否引入新不一致或实现细节、首轮 `needs_user_answer` 是否闭合（非本次改动引入的新缺口记 `notes`，不再升级）。

1. 读派发文件与体验基准，核验适用面声明；结论依赖项目现状时先 Read/Grep 查证，无依据归 `needs_user_answer`。
2. 按 `ux.md` 逐维度与 `UX-M*` 核查 PRD 关键状态与异常、验收目标、前端/交互约束及故事场景，按 `Classification` 归类定级。
3. 改动自检：仅触及上述章节（术语/模糊表述修正可及他章不改语义）；沿用 `skills/t-prd/template.md` 小节编号与名称；保持故事 ID/标题/优先级/角色引用/GWT 结构不变，不增删重排故事（需新故事时用 `recommended_change` 交调用方）；无实现细节，不新增范围/规则/权限/状态。
4. 文本自检：`after` 与 `recommended_change` 须符合 Artifact Trace 正文独立性（无 `DEC`/`Q` ID、账本路径或决策过程表述），不含 `check-decision-closure.py` 命中的未决表达；裁决未落地项不出现在 `changes`。
5. 按 `Output` 返回；自检不通过的条目改记 `errors`，输入不可读或未完成置 `status=failed`。

## Classification

写不出具体用户场景（谁在哪一步遇到什么）的不算缺口，不报；视觉/布局/组件/动效/文案润色仅在有价值时记 `notes`。

| 类型 | 判定 | 处置 |
| --- | --- | --- |
| `completion` | 已确认来源（PRD/Active Decision/已发布基线/用户要求/已确认体验基准）已蕴含结论，仅表达缺失、模糊或 PRD 与故事不一致 | 返回可直接落笔的成稿改动（`before`/`after`），调用方核验依据后落笔 |
| `needs_user_answer` | 已确认来源无结论且存在范围/成本/流程/验收取舍，或与已确认来源冲突（拿不准时归此类） | 不给 `changes`，返回裁决项、推荐与成稿文本，交调用方按 Decision Interview 提问 |

**定级**：
- `P0`：与 Active Decision、已发布基线或用户明确要求冲突；适用面声明与内容矛盾。
- `P1`：主路径动作无可见结果；失败场景缺恢复路径或数据去向；不可逆/高代价操作无防护；模糊表述不可验收；PRD 与故事体验语义不一致。
- `P2`：一致性、文案、默认值、可控性、效率类缺口；无障碍底线未声明。
- **指标定级**：违反 `ux.md` 可测指标（`UX-M*`）时须在 `metric_refs` 引用编号，severity 不低于指标默认严重度（触发 P0/P1 定性规则时上调），禁止凭感觉定级。

`completion` 全量返回；`needs_user_answer` 返回全部 `P0`/`P1`，`P2` 仅在影响验收目标/范围/成本时返回，其余记 `notes`。

## Output

```json
{
  "status": "success|partial|failed",
  "summary": "体验复核结论",
  "mode": "review|verify",
  "applicability": "applicable|not_applicable",
  "applicability_reason": "适用面判断依据",
  "dimensions_reviewed": ["<ux.md 维度 key>"],
  "findings": [
    {"id": "UX-001", "dimension": "<key>", "severity": "P0|P1|P2", "metric_refs": ["UX-M2"], "location": "<文件#章节 | 故事ID 场景N>", "evidence": "<原文与依据>", "problem": "谁在哪一步遇到什么", "basis": "<维度/指标/项目基准>", "classification": "completion|needs_user_answer"}
  ],
  "changes": [{"finding_id": "UX-001", "file": "...", "location": "...", "before": "...", "after": "..."}],
  "needs_user_answer": [{"question": "...", "evidence": "...", "decision_point": "ux.<semantic-key>", "blocked_action": "...", "recommendation": "方案、依据与代价", "recommended_change": "可直接落笔的成稿文本与位置"}],
  "notes": ["非阻塞观察或设计建议"],
  "errors": []
}
```

- **状态**：`success` = 完成且 `needs_user_answer` 为空（含 `not_applicable`）；`partial` = 存在 `needs_user_answer`；`failed` = 输入不可读或未完成（`errors` 列明）。
- **约束**：`metric_refs` 非指标缺口填 `[]`；`needs_user_answer` 前四字段沿用 `decision-continuity-contract.md` 的 Agent Decision Gap，`recommended_change` 只含需求正文；`changes` 与 `completion` finding 一一对应，`verify` 禁现无关新改动；草稿未变时重复派发须幂等。

## 调用方消费与循环

- **首轮（`review`）**：核验 `changes` 的 `evidence` 与上游已确认来源一致后落笔（不成立项跳过并说明，剔除残留 `DEC`/`Q` ID 或未决表达），重跑 `check-decision-closure.py`。
- **裁决（`partial`）**：按 Decision Interview 一轮提问，答复入账（`Topic` 以 `ux.` 开头）并刷新 `PRD Trace`；落笔后以 `verify` 模式重派一次。
- **停止**：`verify` 仍返回 `needs_user_answer` 则停止并报告剩余项；`verify` 的 `changes` 落笔后仅重跑闭合扫描，不再派发；禁自行折中写入。
- **复核记录**：收敛（`verify` 通过或 `not_applicable`）后落盘 `.ai/quality/prd-ux-review-<feature>-<YYYYMMDD-HHMMSS>.md`（含 `review_mode`、最终 `status`、逐条 findings 含 `metric_refs` 与处置、`needs_user_answer` 收敛结论），供 `/t-prd-check` UX Review Gate 与验收 UX 门禁核验；缺失按「未跑」处理。
- **`review_mode` 与降级**：`subagent` | `inline` | `skipped`（`not_applicable`）| `unexecuted`。无子 agent 能力或派发失败时降级 `inline`（须额外核对写作时自补的体验行为是否均有确认依据，无依据归 `needs_user_answer`）；无法完成则保留草稿并标 `unexecuted`。
- **门禁**：复核完成且 `needs_user_answer=0` 方可收尾；`notes` 仅转述，不写入产物。
