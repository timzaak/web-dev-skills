---
name: t-decision
description: Decide whether a feature should enter the t-tools workflow before tech research or PRD.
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

# 产品立项决策

位于 `/t-tech-research` 与 `/t-prd` 之前，判断 feature 是否值得进入工程流程；仅做产品立项与范围取舍，禁止产出 PRD、技术设计、任务拆解或实现细节。

- 产物契约：`${T_TOOLS_ROOT}/protocols/decision-brief-contract.md`
- 跨阶段决策连续性：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 简报模板：[template.md](${T_TOOLS_ROOT}/skills/t-decision/template.md)
- 场景深化透镜：[references/inquiry-lenses.md](${T_TOOLS_ROOT}/skills/t-decision/references/inquiry-lenses.md)（六问已有结论后按场景按需读取）

## 输出与参数

- 输出：`.ai/decision/<feature>.md`、`.ai/decision-log/<feature>.md`。
- `$ARGUMENTS` 必填 feature 名称（允许中英文、数字、空格、`_`、`-`）；缺失或非法时终止并提示 `/t-decision <feature>`。
- 若 `.ai/decision/<feature>.md` 已存在，先询问覆盖、更新或终止。更新既有 Product Decision 禁止复用原 `DEC` ID 改写历史：新建 `DEC`、置 `Supersedes` 并移旧记录至 Decision Log 的 `Superseded Decisions`。

## 上下文读取

按需读取（缺失跳过）：`docs/prd/00-index.md`、`docs/user-stories/00-index.md`、`.ai/user-stories/**/*.md`、`.ai/decision/**/*.md`、`.ai/decision-log/**/*.md`、`.ai/prd/**/*.md`、`docs/prd/**/*.md`、`.ai/tech-research/<feature>.md`、`.ai/design/<feature>.md`。可少量检索代码核实已有能力、替代方案与复用事实，禁止展开技术方案；核实外部库能力、协议标准或行业参考时按需调用 Context7（优先）与 WebSearch。

## 决策与交互约束

- **问题优先与主动 Reframe**：先定问题再谈方案；锁定 problem statement 前至少提出 1 个替代问题定义交用户确认或否决。
- **证据与具体性**：真实行为、付费、业务阻塞与替代摩擦成本强于“感兴趣/有人觉得有用”；目标用户必须具体到「角色 + 场景 + 可观察后果」；遇“体验更好/更智能/更完整”等模糊词须追问至具体场景、指标或后果。
- **判断姿态与减法默认**：对每个关键回答明确表态（支持继续 / 削弱继续 / 需更多证据），先找最小可验证价值；禁止空洞附和（“听起来不错”“可以有很多方向”“建议考虑”“后面 PRD 再细化”）。
- **Scope 显式裁决**：可给推荐，最终 scope 由用户决定；任何扩/缩 scope、暂缓或拒绝须显式记录，禁止静默变更。高影响、不可逆或改变承诺的取舍必须问用户。
- **AskUserQuestion 规范**：单次仅问 1 个决策，按 brief 结构给出「决策目标 + 选错代价 + 2–3 选项（含收益/代价/风险）+ 推荐项与理由」。多项 scope 选择须逐项提问，未接受项记入 `Possible Expansions` 或 `Not in Scope`。无 `AskUserQuestion` 工具时以同等结构对话提问并停等回复。

## 六问诘问（必跑门禁）

写 Verdict 前六问逐项须有结论或显式跳过理由；上下文已覆盖项直接引用不复问；单次一问，仅追问影响 Verdict、Scope 或成功标准的问题。用户要求跳过时最多再问 1–2 个最高影响问题，简报须明示证据弱点与未完成项。

| # | 诘问 | 判定与门禁要求 |
|---|---|---|
| 1 | 谁在痛、痛到什么程度 | 定位「角色 + 场景 + 可观察后果」；强制量化（频率/时长/人数/金钱/阻塞强度），无法量化则证据强度记 `Weak` 并写入“待量化” |
| 2 | 这是问题还是方案 | 将“做 X”转译为“谁在 Y 场景受困于 Z”；至少提 1 个 reframe 交用户确认/否决，方案包装须改写为问题 |
| 3 | 用户现在怎么绕 | 识别现状替代方案及摩擦成本（时间/钱/风险/人工协调）；绕法顺畅→削弱继续，绕法极痛→强需求证据 |
| 4 | 最小楔子是什么 | 区分 MVP 与 wedge（1–2 天可交付并产真实学习的窄切片） |
| 5 | 哪个假设错了会致命 | 列 1–3 核心假设并标致命项，给最小证伪路径与 `Kill Criteria` |
| 6 | 有无更高杠杆版本 | 判断当前是否为更大问题的代理，是否存在更简单/更值得的 10x 版本或反证范围过散 |

六问收敛后，按需读取 `references/inquiry-lenses.md` 对应一节（Product / Internal / Engineering Enabler / Builder）做场景深化，不重复六问。

## 前提挑战、Scope 模式与选项

- **前提挑战（写 Verdict 前必检）**：① 真问题还是代理问题？② 不做是否真有损失？③ 现有能力是否已覆盖 >50%？④ 有无更小更高杠杆切入点？⑤ 是否制造长期路径依赖？前提不成立禁止给 `Proceed`。
- **Scope 模式**（枚举与约束见 `decision-brief-contract.md`）：`Expand` 须逐项确认扩展，`Selective Expand` 列候选供 cherry-pick。默认倾向：

| 场景信号 | 默认倾向 |
|---|---|
| 新产品 / 新体验 | `Selective Expand` |
| `bugfix` / `refactor` / `test` / `style` 前缀 | 通常跳过；坚持进入则 `Hold` 或 `Reduce` |
| 触及 >15 文件、多系统或长期迁移 | `Reduce` |
| 技术可行性影响产品范围 | `Research First` |

- **选项生成**：写简报前至少生成 `Minimal` 与 `Recommended`；识别出致命假设时加 `Wedge`；确有价值时加 `Ambitious`。每项须说明：解决问题、收益、成本/风险、是否复用现有能力、是否改变 scope。推荐项改变 scope 须先经用户确认。
- **Verdict**：按 `decision-brief-contract.md` 给出唯一结论（`Proceed | Research First | Needs Clarification | Park | Reject`）。全部 Verdict（含 `Needs Clarification` / `Park` / `Reject`）均须落盘简报；`Park` / `Reject` 必须引用 §5 Kill Criteria；`Research First` 含致命假设时将“最小证伪计划”写入 Handoff 给 `/t-tech-research`。

## 执行流程

1. 校验参数，确保 `.ai/decision/` 与 `.ai/decision-log/` 存在；已有简报先确认处理方式。
2. 读取上下文，识别已有 PRD、用户故事、决策、技术预研与冲突。
3. 跑完六问主线，按需选用场景深化透镜，执行前提挑战。
4. 生成候选选项（含至少 `Minimal` + `Recommended`），确认 scope 变更与关键 D0 决策。
5. 为 Product Decisions 分配稳定 `DEC` ID、为 Open Questions 分配稳定 `Q` ID（遵循 `decision-continuity-contract.md`）。
6. 按模板写入 `.ai/decision/<feature>.md`，同步创建/更新 `.ai/decision-log/<feature>.md`（Open Questions 禁止进入 Active Decisions）。

## 收尾与质量门禁

收尾报告：Decision Brief 路径、Decision Log 路径及新建/复用 `DEC`/`Q` ID、Verdict/信心/Scope Direction、关键 D0 与阻塞项、推荐下一步（`/t-tech-research <feature>`、`/t-prd <feature>`、重跑 `/t-decision <feature>` 或停止）。

交付门禁（全满足方可落盘）：
- Verdict 明确；`Park` / `Reject` 引用 §5 Kill Criteria。
- 六问逐项有结论或显式跳过理由；至少 1 个 reframe 且记录用户确认的真问题；痛点已量化或标明“待量化”及原因。
- 致命假设含最小证伪路径与 Kill Criteria；目标用户、现状替代、证据、Scope Direction 齐全；完成前提挑战；至少含 `Minimal` 与 `Recommended` 选项。
- 未确认 D0 仅入 Open Questions；`DEC` ID 与 Decision Log 一致，`Q` ID 可检索；无接口、数据库、技术设计、任务拆解或实现细节。
