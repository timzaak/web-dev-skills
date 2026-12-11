# 小程序模板

保留原 `v1` 的小程序角色与开发/质量/测试指南；导出时自动裁剪 Rust/React、扩展、Flutter、Shopify 等无关领域文件。

来源分支：`v1`；固定提交：`c7d023483403396e048411d747836d5d9004c115`。来源文件清单、裁剪规则与版本在 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export miniapp --output <仓库外的新目录>`；可先加 `--dry-run`。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

## 领域资源导航

### agents

- [agents/miniapp-accept.md](files/agents/miniapp-accept.md)
- [agents/miniapp-dev.md](files/agents/miniapp-dev.md)
- [agents/miniapp-test.md](files/agents/miniapp-test.md)

### guides

- [guides/miniapp/constitution.md](files/guides/miniapp/constitution.md)
- [guides/miniapp/development.md](files/guides/miniapp/development.md)
- [guides/miniapp/quality.md](files/guides/miniapp/quality.md)
- [guides/miniapp/testing.md](files/guides/miniapp/testing.md)
