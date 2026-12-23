# Decision Brief Contract

## Files

- 立项产物：`.ai/decision/<feature>.md`
- 跨阶段决策账本：`.ai/decision-log/<feature>.md`

## Verdict

| Verdict | 语义 | 下游路由 |
| --- | --- | --- |
| `Proceed` | 产品方向明确，值得继续 | 按主要未知项选 `/t-prd` 或 `/t-tech-research` |
| `Research First` | 值得探索，但技术可行性/成本/依赖影响范围 | `/t-tech-research` |
| `Needs Clarification` | 关键产品判断缺失 | 补齐后重跑 `/t-decision` |
| `Park` | 暂存，不进入当前实现链路 | 记录重启条件 |
| `Reject` | 不建议做 | 停止 |

## Required Sections

按固定顺序包含：`## 1. Verdict`、`## 2. Problem`、`## 3. Target User`、`## 4. Evidence`、`## 5. Lethal Assumptions & Kill Criteria`、`## 6. Scope Direction`、`## 7. Options Considered`、`## 8. Product Decisions`、`## 9. Risks`、`## 10. Open Questions`、`## 11. Handoff`。

## 六问诘问 Spine

`/t-decision` 的强制前置主线：写入 Verdict 前须逐项给出结论或显式跳过理由；六问完成后才进入场景追问框架（Product / Internal / Engineering Enabler / Builder），框架仅补场景特有判断，不重复六问。

1. 谁在痛、痛到什么程度（强制量化）。
2. 这是问题还是方案（至少给出一个 reframe 替代定义）。
3. 用户当前如何绕行（现状替代方案与摩擦成本）。
4. 最小楔子是什么（wedge vs MVP）。
5. 哪个假设证伪即致命（最小证伪方式 + Kill Criteria）。
6. 是否存在更大、更易传达、更高杠杆的版本（10x 反转）。

## Scope Direction

受控枚举：`Expand | Selective Expand | Hold | Reduce | Explore`。下游 skill 禁止静默变更已确认 scope。

## Decision Levels

| Level | 范围 | 入账策略 |
| --- | --- | --- |
| `D0` | CEO/Product 决策：目标用户、商业承诺、优先级、合规/安全/权限、兼容性、显著成本、是否继续 | 必须确认并记录 |
| `D1` | 产品执行决策：默认流程、关键异常、可见性、验收优先级 | 影响 PRD 时记录 |
| `D2` | 工程决策：实现方式、测试组织、内部重构 | 不进入 Decision Brief |

`Product Decisions` 须分配 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 定义的稳定 `DEC` ID 并同步 Decision Log；`Open Questions` 须分配 `Q` ID，未确认问题禁止写入 Active Decisions。

## Downstream

- **无全局固定序**：`/t-prd` 与 `/t-tech-research` 按未知项主次排布——技术未知影响产品范围时先预研，产品边界决定技术选型时先出 PRD 草稿。
- `/t-tech-research`：承接技术未知项，禁止改写 Verdict；`Verdict=Research First` 且含致命假设时，可指派“最小证伪计划”为预研目标。
- `/t-prd`：承接目标用户、范围、成功标准与已确认 D0/D1，禁止将 Open Questions 写成已确认。PRD 草稿后预研若触发范围、业务规则、用户流程或验收目标变更，须回 `/t-prd` 更新草稿；进入 `/t-design` 前 PRD 与预研不得存在未解释冲突。
- `/t-prd-check`：校验 PRD 是否偏离 Decision Brief。
- `/t-design`：禁止以技术方案推翻 Decision Brief，冲突须回退 `/t-decision`。
- `Park` / `Reject`：必须引用 `§5` Kill Criteria 作为裁决依据。
