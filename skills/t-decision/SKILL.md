---
name: t-decision
description: Go/No-Go decision gate for a feature before t-tech-research and t-prd. Runs the Opportunity Assessment, generates scope options, and records Verdict and Scope Direction. Use for product direction and scope trade-offs, not for technical design, PRD drafting, or work breakdown.
argument-hint: "[feature-name]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
  - WebSearch
  - mcp__context7__resolve-library-id
  - mcp__context7__query-docs
---

# 立项决策（Go/No-Go Decision）

契约：`${T_TOOLS_ROOT}/protocols/decision-brief-contract.md`（写 Decision Brief 前读）
跨阶段决策连续性：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（承接上游决策或分配 DEC/Q ID 时读）

`/t-decision` 位于 `/t-tech-research` 和 `/t-prd` 之前，裁决一个 feature 是否进入后续工程流程。本阶段只做产品立项与范围取舍，不写 PRD、不做技术设计、不做工作分解、不实现代码。

## 输出

- `.ai/decision/<feature>.md`
- `.ai/decision-log/<feature>.md`

Markdown 使用 [template.md](${T_TOOLS_ROOT}/skills/t-decision/template.md)。

## 参数

- `$ARGUMENTS` 必须是 feature 名称
- 允许中文、英文、数字、空格、下划线、连字符
- 缺失或非法时终止并提示：`/t-decision <feature>`
- `.ai/decision/<feature>.md` 已存在时，先询问覆盖、更新或终止
- 更新已有 Product Decision 不得复用原 DEC ID 改写历史结论；创建新 DEC、设置 `Supersedes`，并把旧记录移入 Decision Log 的 Superseded Decisions

## 读取上下文

按需读取，缺失则跳过：

- `docs/prd/00-index.md`
- `docs/user-stories/00-index.md`
- `.ai/user-stories/**/*.md`
- `.ai/decision/**/*.md`
- `.ai/decision-log/**/*.md`
- `.ai/prd/**/*.md`
- `docs/prd/**/*.md`
- `.ai/tech-research/<feature>.md`
- `.ai/design/<feature>.md`

可少量搜索代码，用于判断已有能力、替代方案和复用事实；不得展开技术方案。需要核实外部库能力、协议标准或行业参考时，可按需调用 Context7（优先）与 WebSearch 补充事实。

## 决策规则

- 先判断问题，再判断方案。
- **证据强度（Evidence Strength）**：支持结论的证据等级。真实行为、付费、业务阻塞、明确成本与替代方案成本高于主观意向（“感兴趣”“有人觉得有用”）；主观意向不得作为需求证据。
- 目标用户必须表述为角色 + 场景 + 后果，不得停留在“用户/企业/管理员”等泛称。
- 范围默认收缩：先确定最小可验证价值，再考虑扩展。
- 高影响、不可逆或会改变承诺的取舍必须交由用户裁决。
- 范围变化必须显式记录；未经裁决的范围扩大或缩小属于**范围蔓延（Scope Creep）**，禁止。

## 决策辅导（Decision Coaching）

**决策辅导（Decision Coaching）**：在收集信息与形成裁决的过程中，用可判定的追问规则帮助用户把模糊想法收敛为可决策问题；不替代用户作方向裁决。

规则：

- 对每个关键回答形成判断：支持继续、削弱继续或需要更多证据；无证据判断的认可不得写入简报。
- 用户以不可观察措辞（“体验更好”“更智能”“更完整”）表述价值或成功标准时，必须追问到具体场景、指标、行为或后果；未具体化前不得计入证据。
- 关键产品判断缺失时给 `Needs Clarification`，不得把裁决推迟到 PRD 阶段。
- 可以推荐选项；最终裁决权在用户。任何扩大、收缩、暂缓或拒绝须经用户确认后显式记录。

## 机会评估（Opportunity Assessment）

**机会评估（Opportunity Assessment）**：围绕用户痛点、现有替代方案与价值，判断机会是否值得投入。本节是必跑主线：写 Verdict 前下列六问必须逐项有结论（或显式写跳过理由）；上下文已能回答的直接引用，不重复提问；一次只问一个问题，且只问会影响 Verdict、Scope 或成功标准的问题。

1. **痛点与强度（Pain and Intensity）** — 定位到角色 + 场景 + 可观察后果。强制量化：发生频率、占用时长、涉及人数、花费金钱或业务阻塞强度。给不出数字时，证据强度记 Weak，并把该项写入“待量化”。
2. **问题还是方案（Problem or Solution）** — 把“我要做 X”改写为“谁在 Y 场景下受困于 Z”；至少提出一个替代问题定义（reframe）交用户确认或否决。用户陈述若属**代理问题（XY Problem）**（陈述的是自拟方案而非真实问题），必须先改写为问题表述。
3. **现有替代方案（Workarounds）** — 识别现状替代方案及摩擦成本（时间/钱/风险/人工协调）。替代方案顺畅 → 削弱继续；替代方案痛苦 → 最强需求证据。
4. **最小切片（Thin Slice）** — 区分**最小可行产品（Minimum Viable Product，MVP）**与**最小切片（Thin Slice）**（端到端贯通、比 MVP 更窄、能最快产生真实学习的交付）；判断能否在一两天内交付一条窄路径并拿到真实反馈。
5. **最高风险假设（Riskiest Assumption）** — 列出 1-3 个核心假设，标出**最高风险假设（Riskiest Assumption）**（一旦不成立即导致方向失败、且证据最弱的假设）；给出**风险假设检验（Riskiest Assumption Test，RAT）**（以最低成本证伪该假设的实验）和**终止标准（Kill Criteria）**（触发即停止投入的可观察条件）。
6. **是否存在更大杠杆版本（10x Version）** — 检验当前陈述是否为更大问题的代理；是否存在一个更简单却更值得的 10x 版本，或据此判定当前范围太散。

范围方向收敛为 `Expand / Selective Expand / Hold / Reduce / Explore` 之一（见范围方向）。

用户要求跳过时：最多再问 1-2 个最高影响问题，然后继续写简报，并把证据弱点和未跑完的评估项写清楚。

## 追问框架（Inquiry Lenses）

四套框架（Product / Internal / Engineering Enabler / Builder）是机会评估已有结论后的**场景深化透镜**：只补充该场景特有的判断，不重复机会评估。按场景选择问题，不要求问完；上下文已能回答的直接引用。

问题与红旗清单见 [references/inquiry-lenses.md](${T_TOOLS_ROOT}/skills/t-decision/references/inquiry-lenses.md)（机会评估已有结论、需要按场景深化追问时读取对应一节）。

## 假设质疑（Assumption Challenge）

**假设质疑（Assumption Challenge）**：写 Verdict 前对问题前提的一次强制核查，逐项回答：

- 这是正确的问题吗，还是代理问题？
- 如果不做，是否真的有损失？
- 现有能力是否已经覆盖 50% 以上？
- 是否有更小、更直接、更高杠杆的切入点？
- 这个 feature 会不会制造长期路径依赖？

任一前提不成立时，不得为了推进流程而给 `Proceed`。

## 范围方向（Scope Direction）

**范围方向（Scope Direction）**：对范围扩大、保持或收缩的裁决结果，只允许五个取值：

- `Expand`：当前想法太小，扩大后价值显著更高。必须逐项让用户接受扩展。
- `Selective Expand`：主范围保持，列出候选增强项让用户逐项挑选。
- `Hold`：当前范围合理，后续阶段不得静默扩缩。
- `Reduce`：当前范围过大，先收缩到最小可验证价值。
- `Explore`：问题、用户或证据不足，先探索再裁决。

默认倾向：

- 新产品/新体验：`Selective Expand`
- bugfix/refactor/test/style 前缀：通常不需要 `/t-decision`；如用户坚持，默认 `Hold` 或 `Reduce`
- 触及 >15 个文件、多个系统或长期迁移：优先考虑 `Reduce`
- 技术可行性会影响产品范围：`Research First`

## 选项生成

写简报前至少生成两个选项：

- `Wedge`：最小切片，比 `Minimal` 更窄、更快，用于快速验证最高风险假设。
- `Minimal`：最小可行产品范围，只含最小可验证价值。
- `Recommended`：当前证据下最合理的路径。
- `Ambitious`：更大或 10x 版本，仅在确有价值时列出。

每个选项说明：

- 解决什么问题
- 得到什么收益
- 成本/风险是什么
- 是否复用现有能力
- 是否改变 scope

如果推荐选项会扩大或收缩 scope，必须先问用户确认。

## Verdict

必须给出一个：

- `Proceed`：值得继续，产品方向足够明确。
- `Research First`：值得探索，但技术可行性、成本或依赖会影响范围。若存在最高风险假设，把风险假设检验（RAT）明确写入 Handoff 交给 `/t-tech-research`。
- `Needs Clarification`：关键产品判断缺失，继续写 PRD 会把缺口固化为未确认假设。
- `Park`：暂存，记录重启条件。
- `Reject`：不建议做。

`Needs Clarification`、`Park`、`Reject` 也要写简报。`Park` 和 `Reject` 必须引用已写明的 Kill Criteria 作为依据，不能只凭直觉暂缓或否决。

## AskUserQuestion 规则

使用 `AskUserQuestion` 时，每个问题是一个决策单元，而不是表单：

- 先用一句话说明正在决定什么、选错的代价。
- 给出 2-3 个选项，标出推荐项和理由；每个选项说明收益、代价和风险。
- 一次只问一个决策，不得合并多个无关问题。
- 若有多个 scope 项要用户选择，逐项问；用户未接受的项进入 `Possible Expansions` 或 `Not in Scope`。

如果 `AskUserQuestion` 不可用，用普通对话提出同样结构的问题，然后停止等待用户回答。

## 工作流程

1. 校验参数，确保 `.ai/decision/` 和 `.ai/decision-log/` 存在。
2. 读取上下文，识别已有 PRD、用户故事、决策、技术可行性调研报告和冲突。
3. 执行机会评估主线，只追问阻塞决策的问题。
4. 形成至少两个选项：`Minimal` 和 `Recommended`；机会评估识别出最高风险假设时，加 `Wedge`；确有价值时加 `Ambitious`。
5. 为 Product Decisions 分配稳定 DEC ID，为 Open Questions 分配稳定 Q ID。
6. 写入 `.ai/decision/<feature>.md`，并同步创建或更新 `.ai/decision-log/<feature>.md`。Open Questions 不得进入 Active Decisions。

## 收尾

说明：

- Decision Brief 路径
- Decision Log 路径和新建/复用的 DEC/Q ID
- Verdict、信心、Scope Direction
- 关键 D0 决策和阻塞问题
- 下一步命令：`/t-tech-research <feature>`、`/t-prd <feature>`、重跑 `/t-decision <feature>` 或停止

## 质量门禁（Quality Gate）

- Verdict 明确
- 机会评估已执行：逐项有结论，或显式写跳过理由
- 至少提出一个 reframe 替代问题定义，并记录用户确认的真问题
- 最高风险假设已识别，含风险假设检验路径和 Kill Criteria
- 痛点已量化（频率/时长/人数/金钱/阻塞），或显式标注“待量化”及原因
- 目标用户、现状替代方案、证据、范围方向齐全
- 至少完成一次假设质疑
- 至少包含 `Minimal` 和 `Recommended` 两个选项
- `Park` / `Reject` 引用了 Kill Criteria
- 未确认 D0 只进入 Open Questions，不写成已确认
- Product Decisions 的 DEC ID 与 Decision Log 一致，Open Questions 的 Q ID 可被下游检索
- 不包含接口、数据库、技术设计、工作分解或实现细节
