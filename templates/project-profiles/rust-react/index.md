# Rust / React 全栈模板

保留原 `v1` 的 Rust 后端与 React 前端角色、开发/测试/验收指南、后端测试与 Docker/Demo 脚本及设计/初始化模板；导出时自动裁剪扩展、Flutter、小程序、Shopify 等无关领域文件。

来源分支：`v1`；固定提交：`c7d023483403396e048411d747836d5d9004c115`。来源文件清单、裁剪规则与版本在 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export rust-react --output <仓库外的新目录>`；可先加 `--dry-run`。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

在目标项目根目录运行全量测试用 `uv run scripts/backend-test.py`，定向测试用 `uv run scripts/backend-test.py -- <test_name>`。

## 领域资源导航

### agents

- [agents/backend-accept.md](files/agents/backend-accept.md)
- [agents/backend-consistency.md](files/agents/backend-consistency.md)
- [agents/backend-design.md](files/agents/backend-design.md)
- [agents/backend-dev.md](files/agents/backend-dev.md)
- [agents/backend-test.md](files/agents/backend-test.md)
- [agents/frontend-accept.md](files/agents/frontend-accept.md)
- [agents/frontend-design.md](files/agents/frontend-design.md)
- [agents/frontend-dev.md](files/agents/frontend-dev.md)
- [agents/frontend-test.md](files/agents/frontend-test.md)

### guides

- [guides/core/environment-and-testing-guide.md](files/guides/core/environment-and-testing-guide.md)
- [guides/backend/development.md](files/guides/backend/development.md)
- [guides/backend/quality.md](files/guides/backend/quality.md)
- [guides/backend/testing.md](files/guides/backend/testing.md)
- [guides/frontend/development.md](files/guides/frontend/development.md)
- [guides/frontend/quality.md](files/guides/frontend/quality.md)
- [guides/frontend/testid-standards.md](files/guides/frontend/testid-standards.md)
- [guides/frontend/testing.md](files/guides/frontend/testing.md)

### human

- [human/generalization.md](files/human/generalization.md)
- [human/generalization.en.md](files/human/generalization.en.md)

### protocols

- [protocols/tests-to-run-contract.md](files/protocols/tests-to-run-contract.md)
- [protocols/task-phase-execution.md](files/protocols/task-phase-execution.md)
- [protocols/task-check-rubric.md](files/protocols/task-check-rubric.md)
- [protocols/backend-test-execution.md](files/protocols/backend-test-execution.md)

### skills

- [skills/t-task/SKILL.md](files/skills/t-task/SKILL.md)
- [skills/t-task-check/SKILL.md](files/skills/t-task-check/SKILL.md)
- [skills/t-run/SKILL.md](files/skills/t-run/SKILL.md)
- [skills/t-design/template-backend.md](files/skills/t-design/template-backend.md)
- [skills/t-design/template-frontend.md](files/skills/t-design/template-frontend.md)
- [skills/t-init/references/backend-template.md](files/skills/t-init/references/backend-template.md)
- [skills/t-init/references/frontend-template.md](files/skills/t-init/references/frontend-template.md)

## 脚本与其他资产

完整名单以 `template.json` 的 `source_paths` 为准；脚本原文件位于 `files/scripts/`，导出后在独立插件的 `scripts/` 使用。
