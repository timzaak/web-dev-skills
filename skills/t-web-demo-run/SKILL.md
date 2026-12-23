---
name: t-web-demo-run
description: Run a single demo E2E test file, diagnose failures, dispatch fixes to agents, and re-run until pass.
argument-hint: "[测试文件路径]"
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Task
  - TaskCreate
  - TaskUpdate
  - TaskList
  - TaskGet
  - Agent
---

# 单文件 Demo 测试运行与修复

用法：`/t-tool t-web-demo-run demo/e2e/<role>/<scenario>.e2e.ts`

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`
- 单文件运行与修复闭环（整文件 -> 拆用例 -> 诊断 -> 修复 -> 补测 -> 整文件终验，含环境重建、run ID 与 `Result` 契约）：`${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`

## 执行与恢复

1. 首次运行及恢复前读 `demo-run-repair-contract.md`，从项目持久化说明确认 URL、身份与环境模式。
2. 校验参数：单次仅处理一个存在且扩展名为 `.e2e.ts` 的测试文件。
3. 按共享修复契约的单文件执行顺序完成整文件运行、失败用例修复、补测与整文件终验，并用 `Task` 持久化当前失败用例与尝试轮次。
4. 中断恢复：读 `TaskList`，按顺序从首个 `pending` 或 `failed` 任务继续。
5. 末行仅输出契约定义的 `Result: {...}`。

## 失败处理

| 条件 | 处置 |
| --- | --- |
| 环境启动失败 | 停止并记录错误 |
| 无可用修复方案 / 达到最大重试次数 | 标记该用例失败，继续下一个用例 |
| 补测失败 | 记录失败与风险，不阻断本用例修复循环，继续 Demo 重跑与后续尝试 |
