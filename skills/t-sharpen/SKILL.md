---
name: t-sharpen
description: Make a task deeper, not bigger, then rewrite the prompt. Use before executing an engineering task when terminology is clear and you want expert rigor, rawest sources, and independent verification; use t-reframe instead when you lack domain vocabulary, or t-prd / t-tech-research for formal workflow artifacts.
argument-hint: "[任务或 prompt]"
disable-model-invocation: true
---

# 任务锐化（t-sharpen）

源自 `pstack` 的 `sharpen`：只读分析与 prompt 重写，目标是让任务**更深而非更大**，不写入目标项目文件，不替代 `/t-prd`、`/t-tech-research` 或 `/t-design`。输出语言跟随用户输入。

## 执行流程

我想要这个任务的“更深版本”，而不是“更大版本”。在重写 prompt 之前，先完成四件事：

1. **专家深度**：指出该领域顶尖专家会做、但当前描述中没有要求的事。
2. **最原始材料**：指明专家会直接从哪些最原始的材料出发（源码、锁文件、协议规范、真实日志、基准数据等），而不是已经被消化过的摘要。
3. **具体方法与工具**：列出专家会使用的具体方法、诊断手段与工具。
4. **独立验证**：说明除“你我觉得不错”之外，什么客观证据能证明结果是对的。

随后基于这四点重写用户的 prompt，并遵守两条边界：

- **可实验验证的选择**：要求执行者先做最小原型或实验，依据实测结果给出推荐。
- **无法靠实验裁决的产品/偏好选择**：保留给用户决定，不要让执行者擅自拍板。

## 输出与边界

- 若用户输入为空或过度模糊，先基于当前对话上下文确认要锐化的目标任务。
- 不修改仓库文件，不直接开始执行被重写的任务。
