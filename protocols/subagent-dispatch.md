# Sub-Agent Dispatch Contract

## Dispatch

调用 `Agent` 工具前执行固定注入序列：

1. 确定 `subagent_type`。
2. Read `${T_TOOLS_ROOT}/agents/` 下与 `subagent_type` 同名的 `.md` 文件全文。
3. 将全文置于 prompt 首段，标题为 `# Agent Role: <subagent_type>`。
4. 追加本次任务最小上下文后调用 `Agent`。

- **缺失门禁**：角色文件缺失时立即停止，返回 `agent "<subagent_type>" 未注册`。禁止仅传路径由子 agent 自行读取（非 Claude 运行时不保证源仓库可读）。
- **内置豁免**：无角色文件的内置通用 agent（如 `general-purpose`、`general_agent`）跳过注入。

## Reuse

同一次 skill 执行内，同一角色文件可仅 Read 一次，但每次 dispatch 仍必须完整注入全文。角色切换、skill 重入或会话切换后须重新 Read。

## Output

仅请求任务规划时返回调用方要求的计划结构，不执行验收命令或产出验收结论。实际执行遵循以下输出契约：

| 角色类别 | 输出协议 |
| --- | --- |
| 实现 / 修复 / 测试 agent | `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md` |
| 验收 agent | `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md` + `${T_TOOLS_ROOT}/protocols/acceptance-contract.md` 验收扩展（派发前须注入本轮范围、实际证据入口、验证责任表与上游承接场景） |
| `project-design` | `${T_TOOLS_ROOT}/protocols/design-contract.md` |
