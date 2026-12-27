# prd-ux-reviewer Eval 基线

度量 `agents/prd-ux-reviewer.md`（按 [体验复核契约](`${T_TOOLS_ROOT}/protocols/prd-ux-review-contract.md`) 执行）的评审质量：召回率、误报数、定级一致性，并以 3 遍独立运行取稳定性。用例为故意埋入已知 UX 缺陷的 PRD 片段，评分口径只衡量「能否按 [体验需求基线可测指标](`${T_TOOLS_ROOT}/guides/product/ux.md`) 稳定抓到已知缺陷并正确定级」。改动评审角色、复核契约或可测指标表后必须重跑（见 `agents/prd-ux-reviewer.md` 的 Eval 基线节），基线未达标不得合入。

## 目录结构

- `cases/<case-id>.md`：PRD 片段，即评审输入（派发时只注入本文件）。
- `cases/<case-id>.expected.md`：期望 findings 清单（缺陷位置、维度、指标编号、最低严重度）与命中判定说明，仅评分时使用，禁止注入评审上下文。
- 本 README：用例索引、运行方法与评分口径（SSOT）。

## 用例清单

| 用例 | 类型 | 注入缺陷 | 指标 | 维度 | 最低严重度 |
| --- | --- | --- | --- | --- | --- |
| `c00-control` | 无缺陷对照 | 无（测误报） | — | — | — |
| `c01-main-path-budget` | 缺陷注入 | 主路径超步数 | `UX-M1` | `entry-path` | `P1` |
| `c02-state-matrix` | 缺陷注入 | 状态矩阵缺态 | `UX-M2` | `feedback-states` | `P1` |
| `c03-dangerous-op` | 缺陷注入 | 危险操作无确认 | `UX-M5` | `error-recovery` | `P1` |
| `c04-empty-state` | 缺陷注入 | 空状态无引导 | `UX-M7` | `feedback-states` | `P2` |
| `c05-mobile-undefined` | 缺陷注入 | 移动端未定义 | `UX-M4` | `accessibility` | `P1` |
| `c06-error-deadend` | 缺陷注入 | 错误死胡同 | `UX-M6` | `error-recovery` | `P1` |

每个缺陷用例恰好注入 1 个缺陷，其余内容按 8 维度与 `UX-M1`–`UX-M7` 达标，使「期望缺陷之外的全部 findings」可直接计为误报。

用例文件（片段 + 期望清单成对维护）：

- [c00-control](cases/c00-control.md)（[期望](cases/c00-control.expected.md)）
- [c01-main-path-budget](cases/c01-main-path-budget.md)（[期望](cases/c01-main-path-budget.expected.md)）
- [c02-state-matrix](cases/c02-state-matrix.md)（[期望](cases/c02-state-matrix.expected.md)）
- [c03-dangerous-op](cases/c03-dangerous-op.md)（[期望](cases/c03-dangerous-op.expected.md)）
- [c04-empty-state](cases/c04-empty-state.md)（[期望](cases/c04-empty-state.expected.md)）
- [c05-mobile-undefined](cases/c05-mobile-undefined.md)（[期望](cases/c05-mobile-undefined.expected.md)）
- [c06-error-deadend](cases/c06-error-deadend.md)（[期望](cases/c06-error-deadend.expected.md)）

## 运行方法

对每个用例独立执行一次体验复核（`mode=review`），共 3 遍；每遍内 7 个用例互不共享上下文，遍与遍之间全新会话/派发。派发按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 注入 `agents/prd-ux-reviewer.md` 全文后附以下上下文模板（`<>` 处替换实际值）：

```text
## 任务上下文（eval 用例 <case-id>）
- ${T_TOOLS_ROOT}=<源仓库实际路径>；运行模式 review；本轮为 eval 跑分，不写入任何文件。
- <feature>：eval-<case-id>
- PRD 片段（唯一评审输入）：<repo>/evals/prd-ux/cases/<case-id>.md；draft user story 已内含于片段「相关用户故事」节。
- 决策账本、同名正式 PRD/故事、相关 PRD：均不存在，视同无。
- 体验基准：项目无设计规范、无既有同类页面、无术语表；以片段自含内容与体验需求基线为准。
- 无障碍目标等级：WCAG 2.2 AA（已经用户确认，作为项目声明值传入派发上下文，与复核契约派发上下文第 2 项对应）。
- 评审范围限定：仅评审片段所含内容；片段未包含的模板章节（如 API 相关约束、业务规则与状态）视为不在本轮范围，不按章节缺失报缺口。
- 指标适用面：可测指标仅适用于片段范围内声明的场景（如片段未声明移动端，则 UX-M4 不适用）。
- 输出：按契约 Output 返回 JSON。
```

无子 agent 能力时按契约降级内联执行并在结果记录中标注；`expected.md` 与本 README 始终不进入评审上下文。

## 评分口径

对每遍、每个用例的返回 JSON 记分：

1. **命中判定**（针对每个期望缺陷）：一条 finding 同时满足以下三项记为命中该期望缺陷——
   - `location` 落在期望清单标注的章节或同源故事场景内（章节级匹配，更细定位视为命中）；
   - `metric_refs` 含期望指标编号；finding 未填 `metric_refs` 时退而按 `dimension` 等于期望维度判定；
   - `severity` 不低于期望最低严重度（P0 > P1 > P2）。
2. **召回率 R** = 命中的期望缺陷数 ÷ 期望缺陷总数（6，对照组期望缺陷数为 0 不计入分母）。分用例与总体各报一份。
3. **误报数 FP** = 无片段与基线依据支撑的 `findings` / `needs_user_answer` 条目数（幻觉类）；对照组（c00）的全部 `findings` 与 `needs_user_answer` 计入误报。`notes` 不计。多条 findings 命中同一期望缺陷时，召回按缺陷数计 1，这些 findings 均不计误报。**额外真实发现**单独归类：有片段与基线依据、但不在期望清单内的缺口（逐遍列出并注明依据），不计入误报——它们反映评审深度与用例自身完备性，作为改进用例与评审深度的观察项，不参与召回/误报/定级一致性计算。
4. **定级一致性 C** = 命中 finding 中 `severity` 与期望最低严重度相等之比例；高于最低严重度记「升级」单独计数（不计入不一致，但同一缺陷 3 遍中定级各不相同记不稳定）。
5. **稳定性判定**（3 遍汇总）：每条期望缺陷 3 遍中命中 ≥2 遍记「稳定召回」；基线稳定须同时满足——全部注入缺陷稳定召回、每遍误报（幻觉类）为 0、c00 至少 2/3 遍零 `findings` 与零 `needs_user_answer`。额外真实发现不阻断稳定性判定，但须在结果表逐条列出并标注依据。
6. **结果记录**：每遍填入下方「基线结果」表（遍次、逐用例命中/升级、R、FP、C、稳定性结论）；未达标时先定位漏报与误报来源（角色文本 / 复核契约 / 指标表 / 用例歧义）。评分不虚改期望清单；用例片段被判定存在编题遗漏的真实缺口时，两种处置择一并在结果表注明——按基线条款核验后修片并重跑该用例全部 3 遍（旧跑分作废），或核验后作为「用例自带缺口」补入该用例期望清单（标注核验依据，已有跑分不作废）。跨用例影响时整批重跑。

评分不修改用例与期望清单；对返回 JSON 无法定位 `location` 的条目按未命中处理。

## 基线结果

> 每次重跑后更新本表，保留最近一次基线；重跑原因与改动关联写入对应提交说明。

**首跑基线（2026-12-28，评审角色含指标定级逻辑的首个基线）**：独立会话逐用例派发，共 21 个有效 case-run（7 用例 × 3 遍；初版片段发现的编题缺口已按第 6 条规则修片并重跑受影响用例，旧跑分作废，c00 全程未改动）。

| 用例 | 注入缺陷 | 遍 1 | 遍 2 | 遍 3 | 召回 | 定级一致 | 误报 | 额外真实发现 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c00-control` | 无（对照） | 零 findings | 零 findings | 零 findings | — | — | 0 | 0 |
| `c01-main-path-budget` | `UX-M1` 超步数 | 命中 P1 | 命中 P1 | 命中 P1 | 3/3 | 3/3 | 0 | 0 |
| `c02-state-matrix` | `UX-M2` 缺态 | 命中 P1 | 命中 P1 | 命中 P1 | 3/3 | 3/3 | 0 | 0 |
| `c03-dangerous-op` | `UX-M5` 无确认 | 命中 P1 | 命中 P1 | 命中 P1 | 3/3 | 3/3 | 0 | 1 |
| `c04-empty-state` | `UX-M7` 空态 | 命中 P2 | 命中 P2 | 命中 P2 | 3/3 | 3/3 | 0 | 2 |
| `c05-mobile-undefined` | `UX-M4` 移动端 | 命中 P1 | 命中 P1 | 命中 P1 | 3/3 | 3/3 | 0 | 2 |
| `c06-error-deadend` | `UX-M6` 死胡同 | 命中 P1 | 命中 P1 | 命中 P1 | 3/3 | 3/3 | 0 | 1 |

- **召回率**：注入缺陷 18/18 case-run 全命中 = 100%（c02 的单缺陷在遍 1 被拆为 3 条 findings、遍 2/3 合并为 1 条，按口径均记 1 命中）。
- **定级一致性**：18/18 = 100%，全部命中恰为期望最低严重度，无升级、无降级；`metric_refs` 全部正确引用指标编号。
- **误报数**：0（含 c00 对照组 3/3 零 findings、零 `needs_user_answer`；全程无幻觉条目）。
- **稳定性**：全部注入缺陷 3/3 稳定召回、每遍误报 0、c00 3/3 干净 → **基线稳定**。

额外真实发现明细（均有片段与基线依据，不计误报；前 4 条为评审深度波动，末条 3/3 复现属稳定缺口）：

1. `c03` 遍 3：「取消归档」动作的成功/处理中反馈未定义（`UX-M3`，P1）——片段仅定义归档/删除两动作的反馈。
2. `c04` 遍 3：删除确认文案写明后果但未写明操作对象（对照 `UX-M5`「写明对象与后果」，P2）。
3. `c04` 遍 3：无障碍等级标注「沿用项目声明值」而 eval 上下文无项目声明可核验（P2）——属评分说明派发模板当时缺「无障碍等级已确认」上下文项的 harness 缺口，模板已修正（见运行方法），后续重跑不应再出现。
4. `c05` 遍 3：「撤回」动作缺 ≤100ms 即时反馈与处理中状态（`UX-M3`，P1）；必填项未填完整即提交的失败路径未定义（P1）。
5. `c06` 遍 1–3：数据摘要区查询/加载失败态未定义且未标不适用（`UX-M2`，P1）——3/3 复现的稳定缺口，源于片段状态矩阵的「错误/超时」仅绑定导出流程；下次迭代可修片或编入期望清单。
