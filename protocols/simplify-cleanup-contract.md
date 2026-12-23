# Simplify Cleanup Contract

`t-simplify` 的审查角度、finding 结构、去重/跳过/修复边界与报告结构的 SSOT。

本契约仅做代码质量清理；正确性缺陷归 `t-review`（`${T_TOOLS_ROOT}/protocols/review-correctness-contract.md`）与各阶段 accept。范围收集前先读 `${T_TOOLS_ROOT}/protocols/review-scope-contract.md`。

## Review Angles

四个角度互不重叠，每个 reviewer subagent 仅负责注入的单一角度，并行独立产出：

| 角度 | 审查焦点与要求 |
| --- | --- |
| **Reuse（复用）** | 标记新代码重复实现代码库既有能力；用 Grep 检查共享/工具模块及相邻文件，点名应改用的既有 helper |
| **Simplification（简化）** | 标记 diff 新增的不必要复杂度：冗余/可推导状态、微调复制粘贴、深层嵌套、遗留死代码；给出等价更简形式 |
| **Efficiency（效率）** | 标记 diff 引入的浪费：冗余计算/重复 I/O、独立操作被串行、启动或热路径新增阻塞；同时标记由闭包/捕获环境构建的长生命周期对象（持大值作用域无法释放导致内存泄漏，应改为仅拷贝所需字段的 class/struct）；给出更省替代方案 |
| **Altitude（抽象层级）** | 核查修改是否在正确深度修复根因，而非在共享基础设施叠加特例修补症状；优先点名底层更简更通用的修改 |

## Finding Structure

```text
findings:
  - file:
    line:
    summary:          # 单行结论
    cost:             # 具体代价：什么被重复、浪费或更难维护
    fix_hint:         # 建议修法（可选）
```

- `file`/`line` 指向本次 diff 范围内位置（无法精确时给最近可定位位置）。
- `cost` 必须具体可评估，无具体代价不返回。
- reviewer 只读，不修改代码。

## Dedup

主流程聚合全部 findings 后：

- 指向同一行或同一机制的发现合并为一条，保留描述最具体者并合并角度标记。
- 仅描述风格差异、不构成独立代价的发现合并。

## Skip Rules

修复前逐条判定；命中以下任一条件即跳过并在报告记录原因，不与发现争论：

1. **行为变化**：修复会改变预期行为（对外语义、输出或错误路径）。
2. **超出范围**：修复明显超出本次 diff 范围。唯一例外：为消除重复新建共享 helper 文件并让 diff 内代码改用它，但禁止修改 diff 外已有文件的既有逻辑。
3. **误报**：核验后不成立。

## Report

- **完备性与失败恢复**：任一角度 reviewer 失败或缺失时仅重试失败项；未完成前禁止应用部分发现或输出“代码已干净”。重试仍败须报告缺失角度；工具不可用时由 skill 显式执行完整 inline 审查。修复或验证使既有阶段证据失效时，交回编排层补跑回归与独立 accept。

写入 `.ai/quality/simplify-[YYYYMMDD-HHMMSS].md`：

```text
# Simplify 报告 [YYYYMMDD-HHMMSS]

## 审查范围
- diff 来源: 默认范围 | 指定 target | 本会话已修改/用户指定文件
- 实际基准 / HEAD / 未提交变更 / 审查模式（按共享范围契约记录）
- 文件数 / 变更行数

## 修复的发现
- file:line | 角度 | summary | 修复说明

## 跳过的发现
- file:line | 角度 | summary | 跳过原因（行为变化 | 超出范围 | 误报）

## 结论
- 已修复 N 项，跳过 M 项；或代码已干净
```

inline 降级模式（Agent tool 不可用）必须在结论中声明：本报告为单主会话单遍审查，非 4-agent 并行审查，防止对审查强度产生误判。
