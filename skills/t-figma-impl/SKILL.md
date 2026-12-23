---
name: t-figma-impl
description: Implement a Figma UI in an existing frontend file, block by block; leave pending assets empty, bind prepared assets, and hand over for manual acceptance. Does not prepare media assets.
argument-hint: "<figma-url> <target-file> <preview-url>"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Agent
  - Write
  - Bash
  - mcp__figma__get_metadata
  - mcp__figma__get_design_context
  - mcp__figma__get_screenshot
  - mcp__figma__get_variable_defs
---

# Figma 整页实现

按人确认的本轮范围分块重建 Figma UI 到既有前端文件；禁补全未确认设计，禁下载/转换素材。遵循 `${T_TOOLS_ROOT}/protocols/figma-workflow-contract.md`（协作范围/布局决策/素材类型保真/交付验收）、`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`、`${T_TOOLS_ROOT}/guides/figma/reconstruction.md`（分块前读）与 `${T_TOOLS_ROOT}/guides/figma/banner-adaptation.md`（分派 banner/hero 等整幅大图块前读）。

## 前置准备

- 校验 URL 与 `target-file`（`<preview-url>` 可选，仅交付回显）；工作目录 `.ai/figma/<fileKey>-<nodeId>/`。读取目标文件、邻近模块与项目 token/组件/动效模式（栈无法判定时询问），分块后写入本轮 `context.md`（每轮重写）。
- 按契约「工作目录」检查素材：已就绪项按节点 id 对照 manifest 依「素材类型保真」绑定；manifest/条目缺失或产物未就绪则跳过留空继续他块（位图/SVG/视频均归 `t-figma-assets`）。

## 还原与实现

1. **基线截图**：MCP 窗口内保存主节点与各视觉块 baseline 至 `source/`；metadata、design context、variables 仅窗口内消费不整页落盘。
2. **分块与上下文**：按 `reconstruction.md` 截图定结构、节点树补精确数值与显式布局属性，块清单与观测值写入 `context.md`；需裁决项按影响范围询问，禁将候选写入已采用规则。
3. **分块派发**：每次 1 块或少量相邻小块派发 `figma-impl` agent（传块 baseline 与 `context.md`），按契约消费输出；汇总 `layout_questions` 问用户，答复写入 `context.md` 后续跑受影响部分（无依赖块不停等）。执行失败先解因再重试；布局待裁决不走失败重试。

## 交付与门禁

4. **进度与留空收口**：核对块进度与待裁决项，未完成如实报告禁宣称完成。存在留空素材时对照本轮节点树与 manifest 输出留空清单，提示同主稿 URL 运行 `t-figma-assets`，以待绑定态结束。补齐后重跑 `impl`：重读 manifest 依「素材类型保真」绑定、核对目标代码实际引用并重跑栈验证（不重做已实现布局）。
5. **素材复验与人工交付**：项目根跑 `python ${T_TOOLS_ROOT}/scripts/figma-assets.py verify <工作目录>/assets-plan.json`；plan/manifest 缺失、缺验证证据或复验失败交回 `assets` 修复并保留布局。栈验证与素材门禁均通过后按契约「验收」交付范围、布局调整依据、preview URL（如有）、baseline 位置与人工检查项；未做页面比对禁报视觉验收通过。
