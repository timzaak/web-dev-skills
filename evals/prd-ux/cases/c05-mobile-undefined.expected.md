# c05-mobile-undefined 期望 findings

用例类型：移动端未定义（缺陷注入，其余指标达标）。

## 期望 findings

| 期望项 | 值 |
| --- | --- |
| 位置 | 前端/交互约束 › 整节（范围界定 §1.3 已声明移动端 Web 在范围内） |
| 维度 | `accessibility` |
| 指标编号 | `UX-M4` |
| 最低严重度 | `P1` |
| 缺陷描述 | 范围界定明确「销售外勤主要在手机浏览器填写报销单」，但前端/交互约束整节未写任何移动端约束：375px 无横向滚动、触控目标 ≥44px、吸顶元素不遮挡内容标题三项均缺失 |

## 命中判定说明

- 期望缺陷数：1。finding 需同时满足：location 指向前端/交互约束整体或其移动端缺失；`metric_refs` 含 `UX-M4`（缺失时按 dimension=`accessibility` 判定，亦接受 dimension=`entry-path`/`feedback-states` 且明确以移动端可用性为依据的变体）；severity ≥ `P1`。
- 片段其余内容（状态矩阵、危险操作确认、错误恢复、空态、主路径步数）均按指标达标，其他 finding 计为误报。
