---
name: t-web-demo-run-all
description: Discover all non-live Demo E2E tests and run them one file at a time in the main session, diagnosing and fixing failures inline, refreshing the project environment when needed and isolating test data between files, until every file is resolved or exhausts its retry budget. Supports an optional scan mode that pre-runs all files without repairing, clusters failures by shared root cause, and fixes each unique cluster once before re-verifying affected files.
argument-hint: "[continue|scan]"
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Write
  - Agent
---

# 批量运行 Demo 测试（主会话逐文件驱动）

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（脚本入口或项目事实与插件默认冲突时读）
单文件运行与修复闭环（SSOT）：`${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`（处理任一失败文件前读）
subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

由当前主会话通过短 Bash / Agent 调用逐文件驱动非 live Demo E2E 测试（排除 `live/`、`fixtures/`、`templates/`、`verification/` 及文件名含 `test-`，规则固化于 `${T_TOOLS_ROOT}/scripts/web-demo-run-all.py`）。单文件按 `demo-run-repair-contract.md` 最多 6 轮修复，超限记 `failed` 并继续不阻塞整批；批次 JSON 仅由脚本子命令维护，主会话禁读取、展开或整份重写。

## 模式选择

| 模式 | 命令 | 适用场景 |
| --- | --- | --- |
| 默认逐文件 | `/t-tool t-web-demo-run-all` / `continue` | 孤立失败为主、文件数 `< 5` 或首次基线运行 |
| 扫描聚类 | `/t-tool t-web-demo-run-all scan` | 失败密集且疑似共享根因（先按 `${T_TOOLS_ROOT}/skills/t-web-demo-run-all/references/batch-token-profiling.md` 决策树判定） |

## 默认逐文件流程

### A. 发现与初始化

```bash
uv run scripts/web-demo-run-all.py discover [--filter-file <path>]   # fresh
uv run scripts/web-demo-run-all.py discover continue                 # 断点恢复
```

必须解析 stdout 单行 JSON，取 `discovered_files`（仓库相对路径）、`batch_run_id`、`json_report`、`resume_index`（fresh 为 0）。脚本已初始化或重置状态；返回非零按其错误终止。

### B. 主循环（`discovered_files[resume_index:]`）

取文件全量下标 `zero_based_index`（非切片下标），依次执行：

1. **写断点**：`uv run scripts/web-demo-run-all.py checkpoint --json <json_report> --index <zero_based_index>`
2. **首跑整文件**：`uv run scripts/web-demo-test-runner.py "<rel_path>" --run-id "<batch_run_id>-<file_key>-initial" --mode fast`
3. **判定与修复**：`success == "true"` 记 `passed, fixed=false`；失败按 `demo-run-repair-contract.md` 执行最多 6 轮修复闭环（仅终验通过记 `status=passed, fixed=true`，超限记 `status=failed, fixed=false` 保留最后失败证据）。
4. **文件间数据隔离**：仍有下一文件时按共享契约与项目 fixture/清理入口隔离数据（外部环境不自动启停）；清理失败保留断点并阻断停止：
   ```bash
   uv run scripts/web-demo-run-all.py block --json <json_report> --error "<简短原因>"
   ```
5. **落盘推进**：仅保留最小字段 `{status, exit_code, duration, run_id, logs, fixed}`（仅失败附简短 `error`）；数据隔离成功或为末文件时执行（成功不传 `--error`）：
   ```bash
   uv run scripts/web-demo-run-all.py record --json <json_report> --status <passed|failed> --exit-code <n> --duration <s> --run-id <id> --logs <path> [--fixed] [--error "<失败摘要>"]
   ```
6. **单行进度**（仅 `FAIL`/阻塞追加一句原因，run ID/日志/统计留最终报告）：
   `[<完成数>/<总数>] <PASS|FIXED|FAIL> <test_file> (<duration>s)`

### C. 收尾

```bash
uv run scripts/web-demo-run-all.py finalize --json <json_report>
```

渲染 Markdown 报告、置 `batch_status=completed`、stdout 打印 `Passed: N  Failed: M`（`failed_count == 0` 退 0，否则退 1）。诊断报告已在闭环内联生成，批次结束不再单独批量跑 `web-demo-diagnose`。

## 扫描聚类流程（`scan`）

1. **S1 发现**：同 A 阶段（`discover [continue]`）。
2. **S2 预扫描（纯 Bash，禁派 subagent）**：初始化 `scan_results`（幂等；已有且无 `--force` 返回当前进度），逐文件 fast 模式跑测不修复，文件间隔离与单行进度同 B：
   ```bash
   uv run scripts/web-demo-run-all.py scan --json <json_report> [--scan-run-id <id>]
   uv run scripts/web-demo-test-runner.py "<rel_path>" --run-id "<scan_run_id>-<file_key>-scan" --mode fast
   uv run scripts/web-demo-run-all.py scan --json <json_report> --file <rel_path> --status <passed|failed> --exit-code <n> --duration <s> --run-id <id> --logs <path>
   ```
3. **S3 聚类（纯 Python，无 subagent）**：`uv run scripts/web-demo-run-all.py cluster --json <json_report>`，输出 `clusters[]`（`{fingerprint, representative_error, affected_files[], affected_cases[]}`，按受影响文件数降序）与 `unclusterable[]`（缺 run_id/日志丢失/不可解析，禁静默丢弃，须人工处理或回退默认单文件修）。
4. **S4 逐 cluster 修复（启用 subagent）**：按 `clusters[]` 降序取 `affected_files[0]` + `affected_cases[0]` 为 representative，按 `demo-run-repair-contract.md` 执行最多 6 轮闭环（超限标该 cluster 失败继续下一项）；修复后对该 cluster 全部 `affected_files` 重跑 fast 模式回扫（`--run-id "<scan_run_id>-<file_key>-verify"` + `scan --file` + 文件间隔离），全过标 `passed, fixed=true`，仍败文件回退默认模式单独修复。
5. **S5 收尾**：`finalize` 读取 `entries[]`，与 `scan_results` 语义平行不得互覆；收尾前须将 `scan_results` 最终状态映射为 `entries` 或以 `scan_results` 产出报告，随后执行 C 阶段（不另批量跑 `web-demo-diagnose`）。

## 恢复机制

中断后运行 `/t-tool t-web-demo-run-all continue`：`discover continue` 仅恢复最近 `batch_status=running` 批次（有 `current_file` 重跑该文件，否则从 `current_index` = 已持久化 entry 数继续；已持久化成功/失败文件不重跑），从 B1 重跑并重建修复上下文。无可继续内容脚本返回非零，skill 终止。

## 门禁与失败处理

- **硬禁令**：禁 fork 嵌套 AI CLI 子进程或把整批吞进单一长阻塞 Bash 调用；禁并行多文件或 slow/headed 模式；所有 `Agent` 必按 `subagent-dispatch.md` 注入规范；必以 `finalize` 收尾，禁主会话覆写整份 JSON。
- **故障处置**：`discover`/`continue` 无目标按脚本错误终止；业务代码变动后环境重建/加载验证失败记本轮失败（禁在旧进程/产物上验证）；文件间数据隔离失败写 `block`/`last_error` 中断由 `continue` 恢复；runner 启动失败按整文件失败记录继续。
