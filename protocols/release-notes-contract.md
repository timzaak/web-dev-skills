# Release Notes Contract

`t-release` 在发布完成门禁通过（GitHub Release 已创建）后按本契约起草英文 release notes。人工确认门槛（用户确认后方执行 `gh release edit`）由 `t-release` 收口流程负责。

## Input

- 变更区间：上一 release tag 至本次 tag 的 commit 集合；排除 release commit（`chore: bump version to <版本>`）。
- 首次发布（无上一 tag）：覆盖全部 commit。
- 末行保留 GitHub 自动生成 notes 中的 Full Changelog 对比链接。

## Structure

按固定顺序组织；无内容的节整节省略，禁止留空标题：

1. 无标题导语：1–3 句用户视角版本主线。
2. `## Breaking Changes`：仅存在破坏性变更时出现；写明影响面与必做迁移动作。
3. `## Features`：加粗名称 + 1–2 句用户收益，同主题 commit 合并；主推 3–6 条，不凑数稀释。
4. `## Fixes & Improvements`：仅列用户可感的修复与改进，陈述收益而非实现。
5. 末行：`**Full Changelog**: <compare url>`。

## Filtering

- `feat` / `perf` 必呈；`fix` 仅用户可感项进入；`refactor` / `chore` / `docs` / `test` / `build` / `ci` 默认不呈现，除非造成用户可感行为变化。
- 禁止复述 commit 原文或罗列文件名、模块名与内部实现细节；全部条目以用户获得的变化为视角。

## Downstream

- 草稿写入 `log/release-notes-v<版本号>.md`，经用户确认后执行 `gh release edit v<版本号> --notes-file log/release-notes-v<版本号>.md`。
- 成功判定与覆盖更新行为以 `t-release` 收口流程为准；草稿保留供事后核对，不写入其他路径。
