# Design Check Rubric

设计可选质量检查的评分、硬门禁与输出契约源（SSOT）；仅按目标项目真实约束评分，禁止以审查者技术偏好扣分。

## Scoring

| 维度 | 分值 |
| --- | ---: |
| 需求追溯与覆盖 | 20 |
| 现有实现依据 | 15 |
| 模块方案与边界 | 25 |
| 公共契约与兼容性 | 15 |
| 测试与验收策略 | 15 |
| 决策闭合与汇总一致性 | 10 |

总分 100。

## Clarification Gate

按 `${T_TOOLS_ROOT}/protocols/design-contract.md` 的 Design Challenge 从实际文档反查隐含假设与遗漏分支。仍需用户裁决时由 skill 按 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 的 Decision Interview 澄清，回答前禁止降级为假设或风险继续推进。`needs_user_answer` 不计缺陷分，未归零禁止进入执行。

## Detailed Checks

- **需求基线**：按 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md` 核对草稿与发布基线；纯技术方案仅在不改变业务/产品/流程/验收目标时可只引用技术预研。
- **文档与模块**：主文档与实际模块设计齐备；模块源自真实项目，`§4.2` 路径显式声明。
- **路径真实性**：当前入口与 `MODIFY`/`DELETE` 路径真实存在，`CREATE` 具合法父目录与命名依据（新 skill 目录按结构检查例外处理）。
- **边界与契约**：关键模块具责任边界、实现入口、异常路径与兼容策略；公共契约唯一，生产/消费一致。
- **追溯与矩阵**：决策追踪覆盖全部 Active Decision；主文档覆盖矩阵关联需求、设计、测试与实现阶段文件影响。UX 体验走查与 Demo 按 `${T_TOOLS_ROOT}/protocols/design-contract.md` 的「UX 体验与 Demo 边界」检查。
- **验证策略**：实际命令与验收场景遵循 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`，静态检查不得替代必要行为验证。
- **确定性扫描**：全部实际文档通过 `check-decision-closure.py` 与 `check-design.py`，状态满足 `${T_TOOLS_ROOT}/protocols/design-contract.md`。

## Severity Rules

- `P0`（阻断）：关键需求冲突、必需文档缺失、公共契约矛盾、范围不可实施、覆盖矩阵或必要行为验证缺失。
- `P1`（实施前修正）：关键实现/失败/兼容路径不清、严重违背项目规则、文件影响未汇总、验证命令失实或决策追踪不完整；影响实施的 P1 须在执行前修正。
- `P2`（非阻塞）：可压缩重复、非关键表述或导航改进。

## Report Requirements

输出总分与分项得分、参与范围、P0/P1/P2（含每项文件证据与修复建议）、`needs_user_answer`、结构/决策扫描结果及是否准入执行。缺证据不得宣称通过；本检查属可选质量门禁，不替代实现后 accept。

## Pass Gate

- `PASS`：总分 ≥ 90，无 P0/P1，`needs_user_answer=0`，确定性扫描通过。
- `CONDITIONAL PASS`：总分 ≥ 75，无 P0 与阻塞实施的 P1，`needs_user_answer=0`，确定性扫描通过，并列出已知非阻塞改进。
- `FAIL`：其余情况。禁止以总分越过硬门禁；结论属可选前置检查，不替代后续 accept。
