# T-Tools — Java Backend 模板

[English](README.en.md)

本插件是 [t-tools](https://github.com/timzaak/web-dev-skills) 工作流集的 Java / Spring Boot / Maven 领域导出：继承其可执行、可恢复、可验收的工程工作流，并开箱提供后端角色分工、后端指南与测试脚本。

- **为后端交付调优**：测试默认围绕后端场景和用户故事 Demo 规划，业务行为变更必须有运行验证——编译通过不能替代业务结果。
- **质量有据可查**：accept 以只读方式独立验收并核查运行证据，规则见[验证证据协议](protocols/verification-evidence-contract.md)。
- **工程实践内置**：后端开发规范见[后端指南](guides/backend/index.md)，阶段与启用条件见[阶段执行协议](protocols/task-phase-execution.md)。

## 快速入门

```bash
cd /your-project
claude --plugin-dir /path/to/t-tools-java-backend

t-decision order-service
t-prd order-service
t-design order-service
t-super-run order-service --phase backend
t-prd-publish order-service
```

其余阶段（如 frontend、web-demo）重复 `t-super-run <feature> --phase <phase>` 闭环。`t-*` 命令的通用用法、阶段编排与状态恢复见 [t-tools 主 README](https://github.com/timzaak/web-dev-skills#readme)；同一会话只在通用插件与一份导出模板中选择一个，本模板保留来源版本的行为。
