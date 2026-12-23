# 可选领域模板

**领域模板（Domain Template）**：由用户显式拉取、导出和选择的独立插件源。通用插件启动时不加载此目录中的角色、领域指南或应用脚本。当前仅保留游戏方向：

| 分类 | 模板 | 内容 |
| --- | --- | --- |
| 游戏 | [web-game](project-profiles/web-game/index.md) | Phaser 4 + Vite + TypeScript 浏览器游戏前端模板：工程基线、PRD、设计、测试指南，分档验收协议、数值设计方法论目录与 `t-init` 的 `game` 域 |

## 导出（Export）

导出工具：`${CLAUDE_PLUGIN_ROOT}/scripts/export-template.py`。从本仓库根目录运行：

```bash
python scripts/export-template.py list
python scripts/export-template.py export web-game --output <仓库外的新目录>
```

输出目录须位于本仓库之外。导出是原子交付：脚本先在临时目录准备完整文件再交付；相同输出重复执行不重写，已修改或属于其他项目的非空目录拒绝覆盖。`--dry-run` 只检查与列出计划。

## 基线与独立修订（Baseline and Independent Revisions）

每份模板在 `template.json` 中记录 `category`、`upstream_revision`（基线提交）、`source_paths` 及可选 `exclude_paths`。`files/` 保存该领域的源文件，默认与基线提交一致；独立修订直接写入 `files/`，用 `python scripts/template-drift.py [<模板>]` 查看与基线提交的差异（`modified`、`added`，以及未登记到 `source_paths` 的 `unlisted`）。

导出时从固定提交取出共享运行时（Shared Runtime），按 `exclude_paths` 自动裁剪无关领域文件，再叠加 `files/`，生成完整且纯净的独立插件（不含 `.git`，也不会复制当前未提交改动）。

## 加载（Loading）

在目标项目中将 `T_TOOLS_ROOT` 和插件路径指向同一导出目录。共享运行时通过该环境变量读取导出物，领域文件使用 `${CLAUDE_PLUGIN_ROOT}`。

```bash
T_TOOLS_ROOT=/path/to/export-dir claude --plugin-dir /path/to/export-dir
```

这些运行时仍使用 t-tools 名称；同一会话只选择通用插件或一份导出模板。模板保留基线版本的命令 / phase / state 行为，不能与当前主分支的 implementation 状态混用。需要通用主链路时，将已选实践整理到目标项目文档并使用通用角色。

`web-game` 以 `main` 为基线：固定提交就是通用运行时，`files/` 是叠加其上的领域文件，与主分支的阶段和状态契约同源；其固定提交缺失时执行 `git fetch origin main` 后重试。

## 链接检查（Link Checking）

通用链接检查只检查此目录的说明和导航；`files/` 中的 `${CLAUDE_PLUGIN_ROOT}` 指向导出后的独立插件根。必须导出后运行当前仓库的 `check-markdown-links.py --root <导出目录>`，并按模板相关脚本验证。

真实项目中验证过的领域改进直接整理进 `files/`（人工确认后修改，用 `template-drift.py` 复核差异），再以同一套导出与链接检查验证；不推进 `upstream_revision`，推进基线提交时人工保留这些独立修订。
