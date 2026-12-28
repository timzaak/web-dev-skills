# Java 后端模板

后端 · Spring Boot 服务、Maven 构建与集成测试。

从[模板目录](../../index.md)查看导出与验证方法。模板 ID 为 `java-backend`，导出范围见[资源清单](template.json)。

## 角色

- [agents/backend-accept.md](files/agents/backend-accept.md)
- [agents/backend-consistency.md](files/agents/backend-consistency.md)
- [agents/backend-design.md](files/agents/backend-design.md)
- [agents/backend-dev.md](files/agents/backend-dev.md)
- [agents/backend-test.md](files/agents/backend-test.md)

## 工程指南

- [guides/backend/calibration-mode.md](files/guides/backend/calibration-mode.md)
- [guides/backend/development.md](files/guides/backend/development.md)
- [guides/backend/index.md](files/guides/backend/index.md)
- [guides/backend/quality.md](files/guides/backend/quality.md)
- [guides/backend/tdd-workflow.md](files/guides/backend/tdd-workflow.md)
- [guides/backend/testing.md](files/guides/backend/testing.md)
- [guides/backend/validation.md](files/guides/backend/validation.md)

## 领域契约

- [protocols/backend-test-execution.md](files/protocols/backend-test-execution.md)

## 脚本

backend-test.py 依赖目标项目提供测试环境启停脚本 test-start.py 和 test-stop.py。缺少时先配置环境，或按项目约定直接运行 Maven 测试。

- [scripts/accept-backend.py](files/scripts/accept-backend.py)
- [scripts/backend-test.py](files/scripts/backend-test.py)
- [scripts/check-test-runner-coverage.py](files/scripts/check-test-runner-coverage.py)
- [scripts/lib/java_backend.py](files/scripts/lib/java_backend.py)

## 设计、初始化与专项流程

- [skills/t-design/template-backend.md](files/skills/t-design/template-backend.md)
- [skills/t-init/references/backend-template.md](files/skills/t-init/references/backend-template.md)
