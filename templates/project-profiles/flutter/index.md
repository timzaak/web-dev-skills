# Flutter 跨端应用模板

保留原 `v1` 的 Flutter 角色、开发/测试/Demo 验收指南、Patrol/Flutter Demo 运行脚本及 Demo skill；导出时自动裁剪 Rust/React、扩展、小程序、Shopify 等无关领域文件。

来源分支：`v1`；固定提交：`c7d023483403396e048411d747836d5d9004c115`。来源文件清单、裁剪规则与版本在 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export flutter --output <仓库外的新目录>`；可先加 `--dry-run`。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

## 领域资源导航

### agents

- [agents/flutter-accept.md](files/agents/flutter-accept.md)
- [agents/flutter-demo-accept.md](files/agents/flutter-demo-accept.md)
- [agents/flutter-demo-dev.md](files/agents/flutter-demo-dev.md)
- [agents/flutter-demo-diagnose.md](files/agents/flutter-demo-diagnose.md)
- [agents/flutter-design.md](files/agents/flutter-design.md)
- [agents/flutter-dev.md](files/agents/flutter-dev.md)
- [agents/flutter-test.md](files/agents/flutter-test.md)

### guides

- [guides/flutter/demo-testing.md](files/guides/flutter/demo-testing.md)
- [guides/flutter/development.md](files/guides/flutter/development.md)
- [guides/flutter/quality.md](files/guides/flutter/quality.md)
- [guides/flutter/testing.md](files/guides/flutter/testing.md)

### skills

- [skills/t-design/template-flutter.md](files/skills/t-design/template-flutter.md)
- [skills/t-flutter-demo-accept/SKILL.md](files/skills/t-flutter-demo-accept/SKILL.md)
- [skills/t-flutter-demo-run-all/SKILL.md](files/skills/t-flutter-demo-run-all/SKILL.md)
- [skills/t-flutter-demo-run/SKILL.md](files/skills/t-flutter-demo-run/SKILL.md)

## 脚本与其他资产

完整名单以 `template.json` 的 `source_paths` 为准；脚本原文件位于 `files/scripts/`，导出后在独立插件的 `scripts/` 使用。
