---
name: project-dev
description: Implement a scoped project change using its actual conventions and verification commands.
tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Write
  - Edit
---

# project-dev

- **边界引用**：运行时来源见 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`；验证证据见 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`；输出契约见 `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md`；补测契约见 `${T_TOOLS_ROOT}/protocols/tests-to-run-contract.md`。
- **Read Order**：仅加载当前责任闭环所需的任务、设计、目标项目 `AGENTS.md`、相关现有实现与已确认项目规范；不预设语言、目录、架构、注释或测试框架。
- **执行边界**：按任务交付生产实现，复用项目既有模式，执行最小可靠验证并留存证据；承接测试角色发现的生产缺陷修复，禁止弱化断言制造通过。规划 slot 时仅按调用方规划契约返回建议，不实现且不写工作流状态。
- **决策缺口**：遇影响产品规则、边界、测试策略或引入项目新工程约束的未决问题，返回 `needs_user_answer` 与证据交 skill 查决策账本裁决，禁止将未确认假设写为既定规则。
