# 可选领域模板

按交付模块选择模板。后端与管理后台分别导出，跨端协作以目标项目的 API 契约为准。

| 分类 | 模板 | 适用范围 |
| --- | --- | --- |
| 后端 | [rust-backend](project-profiles/rust-backend/index.md) | Cargo 工作区、API 与数据边界、nextest 定向测试 |
| 后端 | [java-backend](project-profiles/java-backend/index.md) | Spring Boot 服务、Maven 构建与集成测试 |
| Web 管理后台 | [react-admin](project-profiles/react-admin/index.md) | React 页面、表单与表格、权限、API 客户端和交互测试 |
| 客户端与小程序 | [flutter](project-profiles/flutter/index.md) | 跨端应用、Patrol 真机测试与 Demo 验收 |
| 客户端与小程序 | [miniapp](project-profiles/miniapp/index.md) | 小程序页面、组件、平台约束与回归测试 |
| 浏览器扩展与电商 | [chrome-extension](project-profiles/chrome-extension/index.md) | WXT 扩展、浏览器现场验证与 Demo 验收 |
| 浏览器扩展与电商 | [shopify](project-profiles/shopify/index.md) | 店铺应用、扩展与商家操作验证 |
| Agent 扩展 | [pi-agent](project-profiles/pi-agent/index.md) | pi extension、skill、prompt、theme 与 package 开发和验证 |

## 选择与导出

在源码仓库根目录运行。示例只导出 React 管理后台，其他模板使用表中的 ID。

```sh
python scripts/export-template.py list
python scripts/export-template.py export react-admin --output ../react-admin --dry-run
python scripts/export-template.py export react-admin --output ../react-admin
```

导出只读取本地清单列出的文件，包含工作树中已登记的修改。无需 Git 历史、网络或特定客户端。输出选用仓库外的新目录。预览不写文件，正式导出先在临时目录组装，重复执行会跳过相同内容，遇到冲突保留现有目录并提示换目录。

从导出目录的 README.md 进入，按任务选取角色、指南和样例。对照项目实际目录、依赖和命令适配，已有实现优先。脚本先在隔离环境验证，再决定是否接入项目。导出不会修改目标项目、注册角色或推进工作流状态。

## 维护与验证

每个模板的 `template.json` 用 `source_paths` 登记自身 `files/` 中的资源，`shared_paths` 登记共享资源。共享脚本库除模板专用的 paths.py 外取自仓库 scripts/lib，其余共享资源位于 templates/shared，角色交付遵循[领域任务契约](shared/protocols/domain.md)。新增资源同步更新清单和模板导航。

在源码工作树运行 `python scripts/template-drift.py <id> --diff`，按模板自身在 HEAD 中的内容检查修改、新增和未登记文件。未登记文件不会导出。通过 [t-harvest](/skills/t-harvest/SKILL.md) 回灌时先核对既有改动，逐项确认后再写入。

主仓库只检查模板导航。导出后运行 `python scripts/check-markdown-links.py --root <导出目录>`，核对死链、不可达文档及受影响的角色与脚本。
