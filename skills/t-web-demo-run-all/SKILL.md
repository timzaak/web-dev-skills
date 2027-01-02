---
name: t-web-demo-run-all
description: Discover all non-live Demo E2E tests and auto-advance them one file at a time via a fail-stop runner that records passes and stops at the first failure for inline repair takeover, resuming after each recorded outcome until the batch self-finalizes; supports isolating test data between files. Also offers a scan mode that pre-runs all files without repairing, clusters failures by shared root cause, and fixes each unique cluster once before re-verifying affected files.
argument-hint: "[continue|scan]"
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Write
  - Agent
---

# 批量运行 Demo 测试（自动推进 + 失败接管）

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（脚本入口或项目事实与插件默认冲突时读）
单文件运行与修复闭环（SSOT）：`${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`（处理任一失败文件前读）
subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

默认模式由 `run` 子命令自动推进非 live Demo E2E 批次（排除 `live/`、`fixtures/`、`templates/`、`verification/` 及文件名含 `test-`，规则固化于 `${T_TOOLS_ROOT}/scripts/web-demo-run-all.py`）：脚本逐文件「写断点 → fast 整文件运行 → 成功记 `passed` 前进」，失败即停保留断点，主会话按契约修复后 `record` 落盘并重跑 `run` 续跑，直至自动收尾。批次 JSON 仅由脚本子命令维护，主会话禁读取、展开或整份重写。

## 模式选择

| 模式 | 命令 | 适用场景 |
| --- | --- | --- |
| 自动推进（默认） | `/t-tool t-web-demo-run-all` / `continue` | 绝大多数批次；失败孤立或密集均可，修复始终逐文件接管 |
| 扫描聚类 | `/t-tool t-web-demo-run-all scan` | 失败密集且疑似共享根因（先按 `${T_TOOLS_ROOT}/skills/t-web-demo-run-all/references/batch-token-profiling.md` 决策树判定） |

## 自动推进流程

### A. 发现与前置判定

```bash
uv run scripts/web-demo-run-all.py discover [--filter-file <path>]   # fresh
uv run scripts/web-demo-run-all.py discover continue                 # 断点恢复
```

必须解析 stdout 单行 JSON，取 `discovered_files`、`batch_run_id`、`json_report`、`resume_index`（fresh 为 0）。脚本已初始化或重置状态；返回非零按其错误终止。

启动 `run` 前读项目 `scripts/index.md` 与持久化说明完成两项判定：

1. **环境模式**：自动环境模式直接运行；外部/fixture 环境给 `run` 传 `--runner-arg --no-auto-env`（每次运行强制保留，禁静默切换）。
2. **文件间数据隔离**：项目有确定性清理入口 → `--cleanup-hook <path>` 显式传入（退出码 0 为成功）；per-test fixture 自隔离 → 不传；存在共享可变数据且无确定性入口 → 先补清理入口或回退主会话逐文件手动驱动（逐文件 `checkpoint` → `web-demo-test-runner.py` fast → 判定后 `record`），禁按名猜测清理脚本。

### B. 自动推进

```bash
uv run scripts/web-demo-run-all.py run --json <json_report> [--cleanup-hook <path>] [--runner-arg <arg>]... [--verbose]
```

脚本自动逐文件推进并在末文件后自动 `finalize`。退出码决定下一步：

| 退出码 | 含义 | 动作 |
| --- | --- | --- |
| 0 | 全部通过并已收尾 | 汇报报告路径与统计，流程结束 |
| 1 | 已收尾但存在 `failed` 条目 | 按报告处置失败文件，流程结束 |
| 3 | 停在失败文件（stdout 末行 JSON：`test_file`/`run_id`/`logs`/`exit_code`/`error`） | 进入 C 失败接管 |
| 4 | 受阻：runner 无 `Result` 行或清理 hook 失败（已写 `last_error`） | 处置环境/入口问题后重跑 `run`（恢复先清遗留数据） |

大批次（数十文件以上）用后台任务或长超时 Bash 运行 `run`；每文件单行进度保证可观测。中断安全：断点逐文件落盘，重跑 `run` 从未完成文件继续（in-flight 文件重跑）。

### C. 失败接管（退出码 3）

1. 读 `run` 停止 JSON，取 `test_file`、`run_id`、`logs`。
2. 按 `demo-run-repair-contract.md` 单文件闭环修复（最多 6 轮「诊断 → 修复 → 补测 → 定向验证」，终验须重跑整文件）。
3. 落盘（`run_id`/`logs`/`duration`/`exit-code` 取终验那次的实际值；`logs` 为仓库相对路径 `demo/...`）：
   ```bash
   uv run scripts/web-demo-run-all.py record --json <json_report> --status passed --exit-code 0 --duration <s> --run-id <id> --logs <path> --fixed
   # 6 轮超限：--status failed --error "<失败摘要>"（不传 --fixed）
   ```
4. 重跑 B。`run` 自动从下一文件继续；该文件已是末文件时 `run` 直接收尾。

### D. 收尾

`run` 退出 0/1 时已自动 `finalize`：渲染 Markdown 报告、置 `batch_status=completed`、stdout 打印报告路径与 `Passed: N  Failed: M`。诊断报告已在闭环内联生成，批次结束不再单独批量跑 `web-demo-diagnose`。

## 扫描聚类流程（`scan`）

1. **S1 发现**：同 A 阶段（`discover [continue]`），前置判定同 A。
2. **S2 预扫描（纯 Bash，禁派 subagent）**：初始化 `scan_results`（幂等；已有且无 `--force` 返回当前进度），逐文件 fast 模式跑测不修复（失败记录后继续），文件间隔离按 A 阶段前置判定执行：
   ```bash
   uv run scripts/web-demo-run-all.py scan --json <json_report> [--scan-run-id <id>]
   uv run scripts/web-demo-test-runner.py "<rel_path>" --run-id "<scan_run_id>-<file_key>-scan" --mode fast
   uv run scripts/web-demo-run-all.py scan --json <json_report> --file <rel_path> --status <passed|failed> --exit-code <n> --duration <s> --run-id <id> --logs <path>
   ```
3. **S3 聚类（纯 Python，无 subagent）**：`uv run scripts/web-demo-run-all.py cluster --json <json_report>`，输出 `clusters[]`（`{fingerprint, representative_error, affected_files[], affected_cases[]}`，按受影响文件数降序）与 `unclusterable[]`（缺 run_id/日志丢失/不可解析，禁静默丢弃，须人工处理或回退默认模式单独修复）。
4. **S4 逐 cluster 修复（启用 subagent）**：按 `clusters[]` 降序取 `affected_files[0]` + `affected_cases[0]` 为 representative，按 `demo-run-repair-contract.md` 执行最多 6 轮闭环（超限标该 cluster 失败继续下一项）；修复后对该 cluster 全部 `affected_files` 重跑 fast 模式回扫（`--run-id "<scan_run_id>-<file_key>-verify"` + `scan --file` + 文件间隔离），全过标 `passed, fixed=true`，仍败文件回退自动推进模式单独修复。
5. **S5 收尾**：`finalize` 读取 `entries[]`，与 `scan_results` 语义平行不得互覆；收尾前须将 `scan_results` 最终状态映射为 `entries` 或以 `scan_results` 产出报告，随后执行 D 阶段（不另批量跑 `web-demo-diagnose`）。

## 恢复机制

中断后运行 `/t-tool t-web-demo-run-all continue`：`discover continue` 仅恢复最近 `batch_status=running` 批次（有 `current_file` 重跑该文件，否则从 `current_index` = 已持久化 entry 数继续；已持久化成功/失败文件不重跑），随后回到自动推进流程 B；停在失败文件时优先走 C 接管。无可继续内容脚本返回非零，skill 终止。

## 门禁与失败处理

- **硬禁令**：禁 fork 嵌套 AI CLI 子进程；批量推进仅经 `run` 失败即停循环，禁任何在脚本内越过失败继续执行的推进方式（scan 预扫描按其自身流程记录失败后继续，除外）；禁并行多文件或 slow/headed 模式；所有 `Agent` 必按 `subagent-dispatch.md` 注入规范；批次必以 `finalize`（或 `run` 自动收尾）收口，禁主会话覆写整份 JSON。
- **故障处置**：`discover`/`continue` 无目标按脚本错误终止；`run` 退出 4 时处置环境/清理入口问题后重跑（恢复先清遗留数据，禁删 `demo/test-results/runs/` 历史证据）；runner 启动失败以受阻停止，禁记为文件失败；业务代码变动后环境重建/加载验证失败记本轮失败（禁在旧进程/产物上验证）。
