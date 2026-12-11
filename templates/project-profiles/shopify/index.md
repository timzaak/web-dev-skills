# Shopify 模板

保留原 `v1` 的 Shopify 角色、开发/质量指南、设计模板与初始化指南；导出时自动裁剪 Rust/React、扩展、Flutter、小程序等无关领域文件。

来源分支：`v1`；固定提交：`c7d023483403396e048411d747836d5d9004c115`。来源文件清单、裁剪规则与版本在 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export shopify --output <仓库外的新目录>`；可先加 `--dry-run`。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

## 领域资源导航

### agents

- [agents/shopify-accept.md](files/agents/shopify-accept.md)
- [agents/shopify-design.md](files/agents/shopify-design.md)
- [agents/shopify-dev.md](files/agents/shopify-dev.md)
- [agents/shopify-test.md](files/agents/shopify-test.md)

### guides

- [guides/shopify/development.md](files/guides/shopify/development.md)
- [guides/shopify/quality.md](files/guides/shopify/quality.md)

### skills

- [skills/t-design/template-shopify.md](files/skills/t-design/template-shopify.md)
- [skills/t-init/references/shopify-init.md](files/skills/t-init/references/shopify-init.md)
