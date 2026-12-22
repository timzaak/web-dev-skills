# Release Notes Contract

**发布说明（Release Notes）**：面向单个版本使用者的变更摘要，区别于覆盖全部历史的变更日志。t-release 在发布完成门禁通过后（GitHub Release 已创建）按本契约起草该版本的发布说明并更新其内容。语言固定英文。发布门槛（草稿经用户确认后才执行 `gh release edit`）由 t-release 收口流程负责，本契约不重复。

## Input

- 变更来源为上一个 release tag 到本次 tag 的 commit 区间；release commit 本身（`chore: bump version to <版本>`）不呈现。
- 无上一 tag（首次发布）时，区间覆盖全部 commit。
- GitHub 自动生成 notes 中的 Full Changelog 对比链接保留在草稿末行。

## Structure

按下列顺序组织，无内容的节整体省略，不留空标题：

1. 开头一段（无标题）1–3 句总结本版本主线，从用户视角说明本版本最重要的变化。
2. `## Breaking Changes`：仅当区间内存在破坏性变更；说明影响面和必做的迁移动作。
3. `## Features`：核心 feature 点。每条为加粗名称加 1–2 句用户视角收益，同主题 commit 合并为一条；主推 3–6 条。
4. `## Fixes & Improvements`：仅列用户可感的修复与改进，同样写收益不写实现。
5. 末行 `**Full Changelog**: <compare url>`。

## Filtering

- feat / perf 必须呈现；fix 选择性呈现，仅用户可感的进入；refactor / chore / docs / test / build / ci 不呈现，除非造成用户可感的行为变化。
- 不复述 commit 原文，不罗列文件名、模块名或内部实现细节；每条从使用者收益出发。

## Downstream

- 消费方式：t-release 将草稿写入 `log/release-notes-v<版本号>.md`，经用户确认后执行 `gh release edit v<版本号> --notes-file log/release-notes-v<版本号>.md` 更新 GitHub Release。
- 成功条件与覆盖更新行为以 t-release 收口流程为准；草稿文件保留供事后核对，不写入其他位置。
