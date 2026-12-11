# Chrome 扩展模板

保留原 `v1` 的 Chrome 浏览器扩展角色、开发/测试/真机浏览器与 Demo 验收指南、扩展协议及 Demo skill；导出时自动裁剪 Rust/React、Flutter、小程序、Shopify 等无关领域文件。

来源分支：`v1`；固定提交：`c7d023483403396e048411d747836d5d9004c115`。来源文件清单、裁剪规则与版本在 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export chrome-extension --output <仓库外的新目录>`；可先加 `--dry-run`。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

## 领域资源导航

### agents

- [agents/extension-accept.md](files/agents/extension-accept.md)
- [agents/extension-demo-accept.md](files/agents/extension-demo-accept.md)
- [agents/extension-demo-dev.md](files/agents/extension-demo-dev.md)
- [agents/extension-demo-diagnose.md](files/agents/extension-demo-diagnose.md)
- [agents/extension-design.md](files/agents/extension-design.md)
- [agents/extension-dev.md](files/agents/extension-dev.md)
- [agents/extension-test.md](files/agents/extension-test.md)

### guides

- [guides/extension/development.md](files/guides/extension/development.md)
- [guides/extension/initialization.md](files/guides/extension/initialization.md)
- [guides/extension/live-browser.md](files/guides/extension/live-browser.md)
- [guides/extension/quality.md](files/guides/extension/quality.md)
- [guides/extension/testing.md](files/guides/extension/testing.md)

### protocols

- [protocols/extension-acceptance-contract.md](files/protocols/extension-acceptance-contract.md)

### skills

- [skills/t-design/template-extension.md](files/skills/t-design/template-extension.md)
- [skills/t-extension-demo-accept/SKILL.md](files/skills/t-extension-demo-accept/SKILL.md)
- [skills/t-extension-demo-run-all/SKILL.md](files/skills/t-extension-demo-run-all/SKILL.md)
- [skills/t-extension-demo-run/SKILL.md](files/skills/t-extension-demo-run/SKILL.md)
- [skills/t-init/references/extension-demo-init.md](files/skills/t-init/references/extension-demo-init.md)
- [skills/t-init/references/extension-demo-template.md](files/skills/t-init/references/extension-demo-template.md)
