---
name: t-game-demo-run-all
description: Discover all non-live Demo E2E playtest files and run them one file at a time in the main session, running the inline diagnose-fix loop on each failing file, refreshing the project environment when needed and isolating test data between files, until every file is resolved or exhausts its retry budget (max 6 attempts per file). An optional root-cause clustering mode (scan) pre-runs all files without repairing, clusters failures by normalized error fingerprint into shared root causes, fixes each unique cluster once through a representative file, then re-verifies all affected files.
argument-hint: "[continue|scan]"
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Write
  - Agent
---

# 批量 Demo 测试运行（Batch Run）

本入口批量运行 Demo 测试——端到端测试（End-to-End Test，E2E，沿真实用户路径验证整个系统的测试）承载的试玩测试（Playtest，以玩家视角验证游戏可玩性与体验的测试）——由主会话逐文件驱动执行与修复。

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（判断脚本入口或项目事实与插件默认冲突时读）
单文件运行与诊断—修复循环：`${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`（处理任一失败文件前读）

## 目标

- 自动发现除 `live/`、`fixtures/`、`templates/`、`verification/` 和文件名含 `test-` 之外的全部 Demo 测试（发现规则脚本内固化，不在 skill 层重写）。
- 由当前主会话逐个文件驱动，每一步都是可观察、可中断的短 Bash / Agent 调用。
- 单文件失败时按 `demo-run-repair-contract.md` 的诊断—修复循环（Diagnose–Fix Loop，对失败用例交替执行诊断与修复直到消除）处理；**重试预算（Retry Budget，允许的最大重试次数）为每文件最多 6 次尝试**。
- **测试隔离（Test Isolation）**：文件之间按共享协议的环境模式隔离数据，前一文件产生的业务数据不影响后续测试。
- 每文件达到重试预算上限仍失败则标记 `FAILED` 并继续下一个文件，不阻塞整批。
- 持续写盘批次状态，支持 `continue` 从未完成文件的检查点（Checkpoint，持久化的执行进度快照）断点恢复（Resume from Checkpoint）；产出 Markdown + JSON 汇总报告。

## 两种模式

默认逐文件模式（无参数 / `continue`）：发现 → 逐文件运行 → 失败即执行诊断—修复循环 → 文件间数据隔离 → 收尾。每个文件独立诊断修复，互不参照。

**根因聚类模式（Root-cause Clustering，按错误指纹把失败分组为共享根因并逐组修复）**（`scan`）：先纯 Bash 预跑全部文件、不修复，按错误指纹（Error Fingerprint，归一化后的错误特征，用于聚类与去重）把失败聚类为共享根因，再对每个 unique cluster 只修一次（用 representative 文件），最后回扫所有受影响文件。

**何时用根因聚类模式**：失败密集且疑似共享根因（如一批文件都挂在同一个失效 selector 或同一个后端接口变更上）。先用 `${T_TOOLS_ROOT}/skills/t-game-demo-run-all/references/batch-token-profiling.md` 的决策树判断；孤立失败为主或文件数少（< 5）时用默认模式，聚类开销不划算。不确定时先跑默认模式一次，再用该指南读画像决定。

## 执行流程（默认逐文件模式）

### A. 发现阶段（一次性，脚本辅助）

```bash
uv run scripts/game-demo-run-all.py discover [--filter-file <path>]   # fresh
uv run scripts/game-demo-run-all.py discover continue                 # 断点恢复
```

stdout 打印单行 JSON，**必须解析它**，后续循环使用其中的 `discovered_files`（仓库相对路径列表）、`batch_run_id`、`json_report`（批次产物路径）和 `resume_index`（fresh 为 0）等字段，字段语义以脚本输出为准。脚本同时已写好初始批次 JSON（fresh）或已截断/重置好状态（continue）。脚本返回非零时按其错误信息处理（如 `continue` 找不到可继续内容则终止）。

### B. 主循环：对 `discovered_files[resume_index:]` 逐个文件

对每个文件记其 `zero_based_index`（在 `discovered_files` 中的全量下标，不是切片下标），依次执行：

#### B1. 写检查点

```bash
uv run scripts/game-demo-run-all.py checkpoint --json <json_report> --index <zero_based_index>
```

#### B2. 运行整个测试文件

```bash
uv run scripts/game-demo-test-runner.py "<rel_path>" --run-id "<batch_run_id>-<file_key>-initial" --mode fast
```

#### B3. 整文件通过

`success == "true"`：本文件标记 `passed`、`fixed=false`，跳到 B5。

#### B4. 整文件失败 → 执行诊断—修复循环

按 `demo-run-repair-contract.md` 的单文件执行顺序和修复行为处理当前失败用例，最多 6 轮。**全文件终验（Full-file Verification，重跑整个测试文件确认无回归的最终验证）通过才记 `status=passed, fixed=true`**；达到上限仍失败时记 `status=failed, fixed=false`，保留最后失败证据并继续批次。

#### B5. 持久化 + 文件间数据隔离

1. **保留最小结果**：只保留 `{status, exit_code, duration, run_id, logs, fixed}`；仅失败时再保留一句简短 `error`。文件名、下标、计数和总耗时由脚本推导。
2. **隔离文件间数据**：还有下一文件时，按共享修复契约及目标项目 fixture/清理入口隔离本次数据；外部环境不自动执行启停。清理失败时保留当前检查点并停止：
   ```bash
   uv run scripts/game-demo-run-all.py block --json <json_report> --error "<简短原因>"
   ```
3. **写结果并推进检查点**：数据隔离成功，或当前已是最后一个文件时，执行一条短命令。`record` 自动补齐 `test_file`，更新检查点、计数和总耗时；成功结果不传 `--error`：

   ```bash
   uv run scripts/game-demo-run-all.py record --json <json_report> --status <passed|failed> --exit-code <n> --duration <s> --run-id <id> --logs <path> [--fixed] [--error "<失败摘要>"]
   ```

#### B6. 进入下一个文件

主会话进度只输出一行，不复述诊断、命令或 JSON：

```text
[<完成数>/<总数>] <PASS|FIXED|FAIL> <test_file> (<duration>s)
```

仅在 `FAIL` 或批次阻塞时追加一句原因；run ID、日志路径和累计统计留在最终报告中。

### C. 收尾

所有文件处理完（或切片耗尽）后：

```bash
uv run scripts/game-demo-run-all.py finalize --json <json_report>
```

脚本渲染 Markdown 报告并置 `batch_status=completed`，在 stdout 打印 `Passed: N  Failed: M`；`failed_count == 0` 时返回 0，否则返回 1。失败文件的诊断报告已在 B4 内联生成，**批次结束后不再单独批量跑 `game-demo-diagnose`**。

## 断点恢复（Resume from Checkpoint）

中断（手动 Ctrl-C、会话结束、上下文压缩）后：

```bash
/t-tool t-game-demo-run-all continue
```

- `discover continue` 只恢复最近且 `batch_status=running` 的批次：存在 `current_file` 时从该文件重跑，否则从 `current_index`（必须等于已持久化 entry 数）继续。已持久化的成功或失败文件都不重跑。
- 无可继续内容时脚本返回非零并提示，skill 终止。
- 恢复点总是某个尚未写最终 entry 的文件；从 B1 重跑该文件并重建当次修复上下文。

## 批次状态契约

批次 JSON 由 `game-demo-run-all.py` 维护（`batch_status` / `discovered_files` / `entries[]` / `current_file` / `last_error` 等派生字段见脚本实现）。主会话不得读取、展开或整份重写 JSON，只通过 `discover` / `checkpoint` / `record` / `block` / `finalize` 子命令推进状态。

## 执行流程（根因聚类模式）

根因聚类模式先全量预跑收集失败，再按唯一根因分组修复，作为默认模式的前置阶段，复用同一份批次 JSON 的 `scan_results` 字段。`scan`/`cluster` 子命令在 `${T_TOOLS_ROOT}/scripts/game-demo-run-all.py` 中定义。

### S1. 发现阶段

同默认模式的 A 阶段（`discover [continue]`）。

### S2. 预扫描（纯 Bash 驱动，禁止 subagent）

```bash
uv run scripts/game-demo-run-all.py scan --json <json_report> [--scan-run-id <id>]
```

为每个 `discovered_files` 条目建一条 `pending` 记录（幂等：已存在 `scan_results` 且未 `--force` 时直接返回当前进度）。逐文件跑 fast 模式，**不进诊断—修复循环**（runner 调用与结果登记同默认模式 B2 的参数映射，run-id 用 `<scan_run_id>-<file_key>-scan`）：

```bash
uv run scripts/game-demo-test-runner.py "<rel_path>" --run-id "<scan_run_id>-<file_key>-scan" --mode fast
uv run scripts/game-demo-run-all.py scan --json <json_report> --file <rel_path> --status <passed|failed> --exit-code <n> --duration <s> --run-id <id> --logs <path>
```

约束：此阶段禁止 dispatch subagent；文件间数据隔离同默认模式 B5；每文件只输出一行进度。

### S3. 根因聚类（纯 Python，无 subagent）

```bash
uv run scripts/game-demo-run-all.py cluster --json <json_report>
```

读取 `scan_results` 里所有 `failed` 条目，从各自 `run_id` 指向的 `playwright-output.log` 提取失败用例，按错误指纹聚成 clusters。stdout 单行 JSON 含 `clusters[]`（每项 `{fingerprint, representative_error, affected_files[], affected_cases[]}`，按受影响文件数降序）和 `unclusterable[]`（缺 run_id / 日志丢失 / 无可解析失败的条目，**不得静默丢弃**，需逐条人工处理或回退默认模式单文件修）。

### S4. 逐 cluster 修复（此阶段才用 subagent）

对 `clusters[]` 按受影响文件数降序逐个处理：

1. **选 representative（代表性用例，Representative Case：聚簇中用于修复与验证的样本）**：取该 cluster 的 `affected_files[0]` 与 `affected_cases[0]`。
2. **诊断—修复循环**：按 `demo-run-repair-contract.md` 对 representative 执行完整单文件循环，最多 6 轮；超限标该 cluster 失败并继续下一个 cluster。
3. **回扫受影响文件**：representative 修复后，对该 cluster 所有 `affected_files` 重跑 fast 模式（复用 S2 的 runner + `scan --file` 登记，run_id 用 `<scan_run_id>-<file_key>-verify`）。全部通过则这些文件标 `passed, fixed=true`；仍有失败则该文件存在独立根因，回退默认模式对该文件单独走诊断—修复循环。回扫同样遵守文件间数据隔离。

### S5. 收尾

同默认模式的 C 阶段（`finalize`）。失败 cluster 的诊断报告已在 S4 内联生成，批次结束后不再单独批量跑 `game-demo-diagnose`。

> `finalize` 读取 `entries[]`；根因聚类模式逐文件结果落在 `scan_results`。收尾前需把 `scan_results` 的最终状态映射为 `entries`，或直接以 `scan_results` 为准产出报告。两字段语义平行，不得相互覆盖。

## 质量门禁（Quality Gate）

- **由主会话直接驱动循环；禁止 fork 嵌套 AI CLI 子进程，禁止把整批放进单个长阻塞 Bash 调用。**
- 不允许并行执行多个测试文件，不允许使用 slow/headed 模式。
- 所有 `Agent` 调用必须先按 `subagent-dispatch.md` 注入角色规范。
- 必须以 `finalize` 收尾产出报告；不得由主会话覆盖整份 JSON。
- 单文件诊断—修复循环以 `demo-run-repair-contract.md` 为唯一契约源，本 skill 只编排批次状态、文件间隔离和汇总。

## 失败处理（Failure Handling）

- `discover` 找不到文件或 `continue` 无可继续内容：终止并给出脚本返回的错误。
- 业务代码变动后，当前环境模式要求的重建或加载验证失败：记录本轮失败，不在旧进程/产物上验证。
- 文件间数据隔离失败：记入 `last_error` 并中断批次，由 `continue` 恢复。
- runner 启动失败：按整文件失败处理，记录错误并继续。
