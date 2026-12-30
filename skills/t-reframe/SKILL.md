---
name: t-reframe
description: Reframe a vague problem or idea using precise engineering terminology and cross-domain analogies, then rewrite the description. Use when you know what you want to build or fix but lack the exact domain vocabulary; use t-sharpen instead when terminology is already clear and you want a deeper execution prompt, or t-prd / t-tech-research for formal artifacts.
argument-hint: "[问题或想法描述]"
disable-model-invocation: true
---

# 问题重构与术语映射（t-reframe）

源自 `pstack` 的 `reframe`：只读分析与重述，不写入目标项目文件，不替代 `/t-prd`、`/t-tech-research` 或 `/t-design`。输出语言跟随用户输入，专业术语保留英文原词。

## 执行流程

1. **回到原始材料**：若当前目录有相关代码、文件或既有描述，直接从这些原始材料出发，而非泛化的二手摘要。
2. **歧义拆分**：如果用户的描述可能指向多个不同的根因或技术问题，先明确拆分、逐一命名，并给出区分它们的关键信号。
3. **给出 8–12 个专家术语**：按“对最终实现形态的影响程度”从高到低排序，每个术语包含：
   - 通俗定义；
   - 与用户当前描述的具体映射；
   - 可查证的参考线索（真实项目、规范、论文或文档方向，禁止编造链接）；
   - 一条可直接发给 AI 的精确提问/检索词。
4. **跨领域借用（2–3 个相邻领域）**：找出在其他领域用不同名称解决过同构问题的概念，说明可迁移的部分、类比失效的边界，以及用户未提及但值得注意的隐含约束。
5. **用精确术语重写**：结合以上术语与用户确认的问题边界，重写一段更清晰、无歧义的需求或问题描述，便于直接交给 `/t-sharpen`、`/t-prd`、`/t-tech-research` 或直接执行。

## 输出与边界

- 若缺乏必要上下文导致术语映射纯属猜测，先列出关键分叉请用户确认再收敛重写。
- 不修改仓库文件，不展开具体实现代码或方案设计。
