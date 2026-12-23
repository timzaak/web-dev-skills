---
name: t-simplify
description: Review the changed code for reuse, simplification, efficiency, and altitude issues with 4 parallel read-only reviewers, then apply the fixes directly. The default scope is the upstream range plus uncommitted changes; a PR / branch / file target replaces it. Quality cleanup only, not bug hunting.
argument-hint: "[<target>（可选：PR / 分支 / 路径 / revision range）]"
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Edit
  - Write
  - Agent
---

# 变更代码清理

`变更收集 -> 4 个清理 reviewer 并行审查 -> 去重、直接修复、定向验证与报告`

仅做保持行为不变的质量清理；正确性缺陷归 `/t-tool t-review` 与各阶段 accept。推荐位于 `/t-run`（或 `/t-super-run`）后、`/t-push` 前。

## 共享契约与参数

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（脚本入口或项目事实与插件默认冲突时读）
- 审查角度、finding 结构、去重、跳过边界与报告格式：`${T_TOOLS_ROOT}/protocols/simplify-cleanup-contract.md`
- 范围收集与修复前版本核对：`${T_TOOLS_ROOT}/protocols/review-scope-contract.md`
- subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

用法：`/t-tool t-simplify [<target>]`。`[<target>]`（PR / 分支 / 路径 / Git revision range）按 `review-scope-contract.md` 解析并替换默认范围；范围不可确定返回 `SCOPE_UNAVAILABLE`，解析为空返回 `NO_CHANGES`。

## 执行流程

### Phase 1 — 并行审查（4 reviewer）

1. 按 `subagent-dispatch.md` Read `${T_TOOLS_ROOT}/agents/simplify-reviewer.md` 全文（同批复用一次 Read）。
2. 在**同一条消息**并行启动 4 个 `simplify-reviewer` subagent，每个 prompt 注入：
   - 角色规范全文（首段）
   - `${T_TOOLS_ROOT}/protocols/simplify-cleanup-contract.md` `## Review Angles` 表的对应单角度行（`Reuse（复用）`、`Simplification（简化）`、`Efficiency（效率）`、`Altitude（抽象层级）` 各一，不重不漏）
   - 变更文件清单与完整 diff 获取命令
3. 按 `Finding Structure` 收集 findings（`file`、`line`、`summary`、`cost`）。

### Phase 2 — 去重、修复与报告

1. 等待 4 个 agent 全数完成（任一失败按 `AGENT_FAILED` 仅重试失败项，未完备前禁应用修改），按 `Dedup` 合并去重。
2. 按 `review-scope-contract.md` 核对本地文件与受审版本；逐条按 `Skip Rules` 判定后直接修复剩余项。
3. 修复后运行覆盖改动文件的最小定向验证（编译/类型检查/相关测试）；失败则回退该条修复并记为跳过。
4. 按 `Report` 写入 `.ai/quality/simplify-[YYYYMMDD-HHMMSS].md` 并简报：修复项、跳过项（含原因）或确认代码已干净。

## Inline 降级

`Agent` tool 不可用时不终止：主会话按 `## Review Angles` 全部 4 角度**单遍**依次审查全部变更（不得跳过任一角度），Phase 2 与报告要求不变，但报告与总结须声明为单主会话单遍审查、非 4-agent 并行审查。

## 错误处理

| 错误码 | 触发条件 | 用户可见提示 | 恢复动作 |
| --- | --- | --- | --- |
| `NO_CHANGES` | 变更收集为空 | 没有可审查的变更 | 先实现变更后再运行 |
| `SCOPE_UNAVAILABLE` | 目标无法解析或无范围依据 | 无法确定审查范围（附原因） | 补齐 PR 工具/引用或明确指定目标后重跑 |
| `AGENT_FAILED` | reviewer 失败或角度结果缺失 | 清理审查未完成，尚未应用修改 | 按契约仅重试失败项，禁视作无发现 |
| `AGENT_UNAVAILABLE` | Agent tool 不可用 | 已切换为单遍 inline 审查 | 无需恢复；报告如实声明 |
| `DIFF_TOO_LARGE` | 变更规模超单次审查上限 | 变更过大，建议缩小范围 | 按文件分批运行或先提交部分变更 |

## Forbidden

- 找正确性 bug 或应用改变预期行为的修复。
- 修改明显超出本次 diff 范围的代码（契约 `Skip Rules` 共享 helper 例外）。
- reviewer subagent 修改代码或文档。
- 跳过任一角度，或串行分批启动本应并行的 4 个 reviewer。
- 将 inline 降级审查冒充 4-agent 并行审查写入报告。
