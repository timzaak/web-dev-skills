# 质量总规范（Quality Baseline）

本文件定义跨领域质量原则；验收前读取 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md`，公共分级、结论、报告、只读边界和结果消费仅由该协议维护。

## 设计与追踪（Design and Traceability）

- 需求来源、草稿与正式基线关系按 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`，不以已发布事实静默覆盖本轮候选变更。
- 主链入口已要求设计/任务时沿用门禁；独立验收既有实现可使用明确需求、任务说明和已有设计，不强制补工作流文件。
- 不按 bugfix/refactor 命名前缀豁免。缺失影响业务规则、公共契约或验收目标的决策时交回调用方。

## 门禁与证据（Quality Gate and Evidence）

工程门禁来自目标项目已确认规则与真实配置；Game Demo 细则见 `${T_TOOLS_ROOT}/guides/game-demo/quality.md`，不引入默认生产技术栈。

行为验证责任、后续承接、最终交付、假通过检测（False-pass Detection）与证据复用按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`。必要门禁未完成时不能用评分或维护性建议代替证据；accept 独立收口，不自行修复实现或降低标准。

## 专项核查（Specialized Verification）

- **性能基准核查（Performance Benchmark）**：宣称性能提升或回归检查时，须提供运行证据回答 6 项核查——① 限制瓶颈是什么；② 对比双方均按生产配置调优（发布构建、一致的缓存冷热与并发参数）；③ 错误计数与结果正确性无退化；④ 交替运行至少 5 次并报告中位数与波动范围；⑤ 说明在端到端用户路径中的实际占比；⑥ 确认工作确实发生在计时区间内（非惰性未求值、缓存命中或快速失败）。无法说明瓶颈、一方未调优或缺少错误/执行确认时，直接判 `unverified`。
- **高风险并发、状态机与解析器**：涉及并发竞态、分布式锁、重试幂等、复杂状态机或解析器的变更，除常规示例测试外，优先采用属性测试（Property-Based Testing，如 `fast-check`、`Hypothesis`）、状态穷举脚本或轻量模型检查作为必要行为证据，并在变更后通过故意注入破坏确认检查仍可触发失败。

## 执行边界（Execution Boundary）

共享执行/输出契约以 protocols 为准，工程实践以项目约束和已确认适用规则为准。未经授权不得修改与当前任务无关的文件。
