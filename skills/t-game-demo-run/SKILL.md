---
name: t-game-demo-run
description: Run a single demo E2E playtest file; on failure run the diagnose-fix loop (diagnose, dispatch fixes to agents, re-verify) until the full file passes or the retry budget is exhausted. Use for one file; use t-game-demo-run-all for batches.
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

# 单文件 Demo 测试运行与诊断—修复循环（Diagnose–Fix Loop）

本入口运行单个 Demo 测试文件并修复失败。Demo 测试即端到端测试（End-to-End Test，E2E，沿真实用户路径验证整个系统的测试）承载的试玩测试（Playtest，以玩家视角验证游戏可玩性与体验的测试）。

运行时边界统一参考：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`
单文件运行与诊断—修复循环（整文件 → 拆用例 → 诊断 → 分发修复 → 补充验证 → 全文件终验，含环境重建、run ID 和结果字段规则）统一参考：`${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`

**诊断—修复循环（Diagnose–Fix Loop）**：对失败用例交替执行诊断与修复，直到定向验证全部通过。**重试预算（Retry Budget）**：允许的最大重试次数，防止重试掩盖真实失败。**全文件终验（Full-file Verification）**：定向失败消除后重跑整个测试文件，只有该次通过才判定修复成功。

## 使用方式

```bash
/t-tool t-game-demo-run demo/e2e/<role>/<scenario>.e2e.ts
```

## 执行流程

- 首次运行及恢复前读取共享修复协议，从项目持久化说明确认 URL、身份与环境模式。

- 校验参数：测试文件必须存在且扩展名为 `.e2e.ts`；单次执行只处理一个测试文件。
- 按 `demo-run-repair-contract.md` 的单文件执行顺序处理整文件运行、失败用例修复、补充验证和全文件终验。
- 用 Task 记录当前失败用例和尝试轮次，供中断后继续。
- 最后一行仅输出该协议定义的 `Result: {...}`。

## 断点恢复（Resume from Checkpoint）

当流程中断时：

- 读取 `TaskList`。
- 按任务列表顺序找到第一个 `pending` 或 `failed` 任务继续执行。

## 失败处理（Failure Handling）

- 环境启动失败：停止并记录错误。
- 无可用修复方案：标记该用例失败，继续下一个。
- 重试预算耗尽：标记失败并继续。
- 补充验证失败：记录失败与风险，不阻断本用例的诊断—修复循环，继续 Demo 重跑与后续尝试。
