# 可选领域模板

模板由用户显式拉取、导出和选择。通用插件启动时不加载此目录中的角色、领域指南或应用脚本。按技术栈和项目形态分类如下：

| 分类 | 模板 | 内容 |
| --- | --- | --- |
| Web / 后端 | [rust-react](project-profiles/rust-react/index.md) | Rust 后端 + React 前端全栈角色、指南与测试/Demo 脚本 |
| Web / 后端 | [java-backend](project-profiles/java-backend/index.md) | Java / Spring Boot / Maven 后端角色、指南、脚本与初始化模板 |
| 客户端与小程序 | [flutter](project-profiles/flutter/index.md) | Flutter 跨端应用角色、指南与 Patrol/Demo 测试脚本 |
| 客户端与小程序 | [miniapp](project-profiles/miniapp/index.md) | 小程序角色与开发/质量/测试指南 |
| 浏览器扩展与电商 | [chrome-extension](project-profiles/chrome-extension/index.md) | Chrome 浏览器扩展角色、指南、协议与 Demo 验收 skill |
| 浏览器扩展与电商 | [shopify](project-profiles/shopify/index.md) | Shopify 角色、开发/质量指南与初始化/设计模板 |
| Agent 扩展 | [pi-agent](project-profiles/pi-agent/index.md) | pi extension、skill、prompt/theme、package 工作流模板 |
| 游戏 | [web-game](project-profiles/web-game/index.md) | 浏览器游戏在当前通用运行时上的 PRD、设计、测试指南，游戏专项验收协议与 `t-init` 的 `game` 域 |

导出工具：`${CLAUDE_PLUGIN_ROOT}/scripts/export-template.py`。从本仓库根目录运行：

```powershell
python scripts/export-template.py list
python scripts/export-template.py export <template> --output C:/code/ai/t-tools-<template>
```

输出目录须位于本仓库之外。脚本先在临时目录准备完整文件再交付；相同输出重复执行不重写，已修改或属于其他项目的非空目录拒绝覆盖。`--dry-run` 只检查与列出计划。

每份模板在 `template.json` 中记录 `category`、`upstream_revision`、`source_paths` 及可选 `exclude_paths`。`files/` 保存该领域的源文件，默认与来源提交一致；经 `t-harvest` 确认回灌的独立修订直接写入 `files/`，用 `python scripts/template-drift.py [<模板>]` 查看与来源提交的差异（`modified`、`added`，以及未登记到 `source_paths` 的 `unlisted`）。导出时从固定提交取出共享支撑运行时，按 `exclude_paths` 自动裁剪无关领域文件，再叠加 `files/`，生成完整且纯净的独立插件（不含 `.git`，也不会复制当前未提交改动）。

在目标项目中选择导出的插件：

```powershell
claude --plugin-dir C:/code/ai/t-tools-<template>
```

这些运行时仍使用 t-tools 名称；同一会话只选择通用插件或一份导出模板。模板保留来源版本的命令/phase/state 行为，不能与当前主分支的 implementation 状态混用。需要通用主链路时，将已选实践整理到目标项目文档并使用通用角色；项目级专用角色注册仍按后续方案实现。

本地 Git 历史缺少固定提交时脚本停止：来自 `v1` 的模板（`rust-react`、`flutter`、`miniapp`、`chrome-extension`、`shopify`）执行 `git fetch origin v1` 后重试；其他历史模板需要本地保留对应的固定提交。导出不访问网络，不直接修改目标业务项目；应用环境和工程参数由模板初始化流程结合项目适配。

以 `main` 为基线的模板（`web-game`）不来自历史分支：固定提交就是通用运行时，`files/` 是叠加其上的领域文件，与主分支的阶段和状态契约同源；其固定提交缺失时执行 `git fetch origin main` 后重试。

通用链接检查只检查此目录的说明和导航；files/ 中的 `${CLAUDE_PLUGIN_ROOT}` 指向导出后的独立插件根。必须导出后运行当前仓库的 check-markdown-links.py --root <导出目录>，并按模板相关脚本验证。

真实项目中验证过的领域改进由 `t-harvest` 回灌：只读采集项目证据，经用户逐条确认后写入 files/，再用同一套导出与链接检查验证。回灌不推进 upstream_revision；这些独立修订在下次推进来源基线时须人工保留。
