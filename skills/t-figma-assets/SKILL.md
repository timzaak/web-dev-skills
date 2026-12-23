---
name: t-figma-assets
description: Prepare Figma bitmaps, SVGs, and videos for human-guided UI implementation; identify assets, validate their types, collect bitmap evidence, convert or optimize, and write a verified manifest. Does not implement UI.
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
  - mcp__figma__get_metadata
  - mcp__figma__get_screenshot
  - mcp__figma__download_assets
---

# Figma 素材准备

下载 Figma 位图/矢量/视频，经脚本转换为 WebP / 优化 SVG / MP4 并落位，写入经复验的 `assets-manifest.json`；不实现 UI、不生成规格。AI 仅收集同节点导出与隔离证据，透明度与底色修复由脚本判定，不逐张目测评估。

- 执行指南：`${T_TOOLS_ROOT}/guides/figma/assets.md`（下载与转换前读）
- Plan 与 Manifest 契约：`${T_TOOLS_ROOT}/protocols/figma-workflow-contract.md`（写 plan 前读）

## 执行流程

1. **目录定位**：从 URL 解析 `fileKey`/`nodeId`，工作目录为 `.ai/figma/<fileKey>-<nodeId>/`；探测目标项目正式资产目录与引用方式，存在多个同等合理目录时询问。
2. **范围与候选筛选**：锁定本轮人确认范围，按 `assets.md`「素材识别与类型校验」筛选候选；metadata 不足以定型时保留待确认，匹配不唯一列证据询问，禁扩至未确认设计。
3. **含文字营销图**：按节点层级导出最小共同父节点并标 `flattened: true`；文字疑似交互、动态数据或本地化语义时先询问。
4. **下载与证据采集**：调用 `download_assets` 落至 `raw/`，区分返回条目并核验真实格式后再定 plan `kind` 与输出扩展名；每个 `image` 节点调用 `get_screenshot(contentsOnly: true)` 持久化隔离 PNG；`video` 须具 `--video-source` 或 MCP URL。遇类型冲突、关联不明或来源缺失交人工处理，禁伪造就绪条目（`impl` 可留空续做）。
5. **转换、复验与收尾**：写 `assets-plan.json` 运行 `batch`（脚本校验类型/扩展名、依隔离 PNG 判透明并修复 alpha/可识别烘焙底色）；按 `assets.md` 执行 `verify`、重跑与清理，报告脚本汇总、manifest 路径及待人工处理项。

## 门禁

- `batch` 与 `verify` 均成功方可宣称完成；证据缺失、不匹配或去底不确定时保留现场并转述脚本错误，禁手写 manifest 或篡改透明声明绕过。
