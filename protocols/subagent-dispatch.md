# Sub-Agent Dispatch Contract

**子代理（Subagent）**：由主会话派发、职责单一的从属代理。本协议定义其派发流程、角色注入与输出契约。

## Dispatch

**角色注入（Role Injection）**：把角色规范全文置于子代理 prompt 首段。调用 `Agent` 前按以下步骤执行：

1. 确定 `subagent_type`。
2. Read `${T_TOOLS_ROOT}/agents/` 下与 `subagent_type` 同名的 `.md` 文件全文。
3. 把全文放在 prompt 首段，标记为 `# Agent Role: <subagent_type>`。
4. 追加本次任务的最小上下文，再调用 `Agent`。

角色文件缺失时停止，返回：`agent "<subagent_type>" 未注册`。不得只把角色文件路径交给子 agent；非 Claude 运行时不保证可读取源仓库文件。

`general-purpose`、`general_agent` 等没有角色文件的内置通用 agent 跳过注入。

## Reuse

同一次 skill 执行内，同一角色可只 Read 一次，但每次 dispatch 仍要注入全文。角色切换、skill 重入或会话切换后重新 Read。

## Output

仅请求任务规划时，返回调用方要求的计划结构，不执行验收命令或生成验收结论。实际执行按以下协议返回：

- 实现、修复、测试 agent：`${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md`
- 验收 agent：`${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md` 与 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md` 的验收扩展；派发前提供本轮范围、实际证据入口、验证责任表及上游承接场景。
- project-design：`${T_TOOLS_ROOT}/protocols/design-contract.md`
