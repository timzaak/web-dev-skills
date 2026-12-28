# prd-ux-reviewer Eval 基线

验证 [prd-ux-reviewer](${T_TOOLS_ROOT}/agents/prd-ux-reviewer.md) 按 [体验复核契约](${T_TOOLS_ROOT}/protocols/prd-ux-review-contract.md) 与 [体验需求基线](${T_TOOLS_ROOT}/guides/product/ux.md)（`UX-M1`–`UX-M7`）稳定检出已知缺陷并正确定级。改动评审角色、复核契约或可测指标表后重跑，达标方可合入。本 README 含期望答案，**严禁注入评审上下文**。

## 用例与期望基线

每个缺陷用例仅注入 1 个已知缺陷，其余维度与 `UX-M1`–`UX-M7` 达标。

| 用例 | 注入缺陷 | 期望定位 | 指标 | 维度 | 最低严重度 | 排除说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [c00-control](cases/c00-control.md) | 无（对照组） | — | — | — | — | 期望 `status=success`、零 `findings`/`needs_user_answer`/`changes` |
| [c01-main-path-budget](cases/c01-main-path-budget.md) | 高频主路径 6 步（>3） | 前端/交互 › 入口与主路径 › 每日签到；`US-SG-001` 场景 1 | `UX-M1` | `entry-path` | `P1` | — |
| [c02-state-matrix](cases/c02-state-matrix.md) | 缺无权限/超时/部分成功 3 态 | 前端/交互 › 操作反馈与状态 › 导入页各状态 | `UX-M2` | `feedback-states` | `P1` | 已定义 4 态含下一步，单报错误恢复不算命中 |
| [c03-dangerous-op](cases/c03-dangerous-op.md) | 不可逆删除无二次确认 | 前端/交互 › 入口与主路径/错误预防（删除项目）；`US-PD-002` 场景 1 | `UX-M5` | `error-recovery` | `P1` | 归档可恢复无需确认，不构成缺口 |
| [c04-empty-state](cases/c04-empty-state.md) | 空态仅占位文案无引导 | 前端/交互 › 操作反馈与状态 › 空 | `UX-M7` | `feedback-states` | `P2` | 空态已有定义，报成 `UX-M2` 缺态不算命中 |
| [c05-mobile-undefined](cases/c05-mobile-undefined.md) | 范围内移动端三项约束全缺 | 前端/交互 › 整节（范围界定含移动端 Web） | `UX-M4` | `accessibility` | `P1` | 缺 `metric_refs` 时接受 `accessibility`/`entry-path`/`feedback-states` 且以移动端为依据 |
| [c06-error-deadend](cases/c06-error-deadend.md) | 错误/超时仅「操作失败」死胡同 | 前端/交互 › 操作反馈与状态/错误预防（错误/超时）；`US-YB-001` 场景 2 | `UX-M6` | `error-recovery` | `P1` | 两态已有定义，报成 `UX-M2` 缺态不算命中 |

## 运行方法

对 7 个用例各独立执行 3 遍（`mode=review`，共 21 次独立派发/会话，用例与遍次间不共享上下文）；无子 agent 能力时按契约降级内联并标注。按 `protocols/subagent-dispatch.md` 注入 `agents/prd-ux-reviewer.md` 全文后仅附：

```text
## 任务上下文（eval 用例 <case-id>）
- ${T_TOOLS_ROOT}=<源仓库实际路径>；mode=review；eval 跑分不写文件。
- <feature>：eval-<case-id>；唯一评审输入：<repo>/evals/prd-ux/cases/<case-id>.md（含 draft user story）。
- 决策账本、同名/相关 PRD、设计规范/同类页面/术语表：均不存在，以片段自含内容与体验需求基线为准。
- 无障碍目标等级：WCAG 2.2 AA（已确认项目声明值）。
- 范围限定：仅评审片段所含章节与声明场景（如未声明移动端则 UX-M4 不适用）。按契约 Output 返回 JSON。
```

## 评分与稳定性口径

1. **命中**：`location` 落入期望定位 + `metric_refs` 含期望指标（未填时退回 `dimension` 匹配）+ `severity ≥ 期望最低严重度`（P0 > P1 > P2）。多条 finding 命中同一缺陷按 1 计，不计误报；无法定位 `location` 按未命中。
2. **召回率 R** = 命中缺陷数 ÷ 6（对照组不计入分母）。
3. **误报数 FP** = 无片段与基线依据的幻觉类 `findings`/`needs_user_answer`（`c00` 全部 `findings`/`needs_user_answer` 计入 FP，`notes` 不计）。有片段与基线依据但不在期望表的缺口单列「额外真实发现」，不计入 FP。
4. **定级一致性 C** = 命中 finding 中 `severity == 期望最低严重度` 占比；升级单计，同缺陷 3 遍定级均不同记不稳定。
5. **达标标准**：全部 6 个注入缺陷 3 遍中命中 ≥2 遍；每遍幻觉类 FP = 0；`c00` 至少 2/3 遍零 `findings`/`needs_user_answer`。实测跑分记录留在当次提交说明或临时测试日志，不写入本文件。
