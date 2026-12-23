# Demo Run Repair Contract

本协议是 `t-game-demo-run`、`t-game-demo-run-all` 共享的**引擎无关**游戏自动化集成与端到端测试（Game Demo）运行、诊断、修复、回归与机器可解析 Result 输出契约。批次发现、断点和汇总由批次 skill 自行编排。

具体引擎或运行时通过**适配器（adapter）**接入（例如 Web 浏览器游戏的 `web-playwright` 适配器）；协议本身不绑定 Playwright、端口、浏览器或特定游戏引擎。

## 1. 共享 Result 输出契约

任意游戏 Demo runner 以最后一行 `Result: {json}` 交付机器可解析结果。

- 必填字段：`success`, `fixed`, `logs`, `exitCode`, `testFile`, `runId`, `duration`, `error`。`success` 与 `fixed` 使用字符串 `"true" | "false"` 保持调用兼容；编排层统一映射 `exitCode/testFile/runId` 为 `exit_code/test_file/run_id`。
- 可选扩展字段：`adapter`（如 `web-playwright`、`godot-cli`、`unity-batch`、`headless`、`custom`）、`grep`、`mode`、`artifacts`。
- runner 返回的 `logs` 相对于 `demo/`，写入 skill 结果或批次 entry 前必须规范化为仓库相对路径 `demo/<logs>`。
- 若 runner 非零退出且没有合法的 `Result` 行，视为本次 Demo 验证失败，保留退出码和输出尾部作为 `error`。

## 2. 引擎无关适配器约定

目标项目在 `scripts/index.md` 与 `demo/` 中声明实际使用的适配器与入口命令：

| 职责 | 协议要求 | Web Playwright 参考实现 |
| --- | --- | --- |
| 场景发现 / 列表 | 支持按用例/场景列出可执行条目，且不覆盖失败证据 | `runner --list-tests` |
| 单场景运行 | 支持定向重跑单个失败场景/用例并输出唯一 `runId` | `runner <file> --grep <title>` |
| 整文件 / 整套回归 | 修复后必须重跑完整场景文件以防回归 | `runner <file> --mode fast` |
| 环境启停 / 健康检查 | 项目本地 `scripts/demo-start.py`、`demo-health.py`、`demo-stop.py` 或 `--no-auto-env` 外部管理 | 本地 dev server / 静态服 + Playwright |
| 证据采集 | 控制台/运行日志、引擎日志、断言输出；支持视觉或状态快照（截图、trace、存档快照等） | `playwright-output.log`、截图/trace、`playwright-unified-logger` |

## 3. 单文件执行顺序

首次执行与断点恢复（Resume from Checkpoint）先读 `scripts/index.md`、任务 Validation 和 fixture，确认目标入口（URL / 可执行程序 / 场景路径）、身份或存档前置条件、环境管理与清理方式。项目本地 hook 管理环境，或使用 `--no-auto-env` 由 fixture/外部环境管理；模式必须持久化，`scan/continue` 不得静默改用其他环境。

1. 以 `fast` 模式运行整个场景文件。
2. 整文件通过时直接返回，`fixed=false`。
3. 失败时从该 run 的 runner 日志中提取失败场景/用例标题；需要规范化完整标题时可执行 `--list-tests`。`--list-tests` 不得删除或覆盖失败 run 的日志。
4. 对失败用例串行执行诊断、修复、补充验证和定向 Demo 验证。
5. 定向失败全部消除后，必须再运行一次整个文件，防止修复导致其他用例回归。只有该次整文件通过才可返回 `status=passed, fixed=true`。

单文件最多进行 6 轮“诊断 -> 修复 -> 补充验证 -> 定向验证”。每轮只处理当前仍失败的用例，已通过用例不重复修复。全文件终验失败时，将新失败用例并入下一轮。

## 4. 诊断、修复与补充验证

- 诊断使用 `game-demo-diagnose`，输入 `testFile`、实际失败的 `runId`、`testCaseTitle` 以及 `adapter`。
- `recommended_agent` 为 `game-demo-dev`（自动化测试资产）、`project-dev`（游戏生产实现）或 `manual`（环境/构建/权限）。
- 所有 Agent 调用必须先按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 注入角色规范。
- 修复返回必须按 `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md` 解析 `task_completion.change_scope` 和 `tests_to_run`。
- 补充验证命令必须符合 `${T_TOOLS_ROOT}/protocols/tests-to-run-contract.md`，并按 `server -> client -> implementation -> demo` 串行。与当前定向 Demo 验证完全相同的命令去重，不重复执行。
- 缺少 `tests_to_run` 时记录 P1 契约缺失，并按实际 `change_scope` 执行至少一条最小补充验证。补充验证失败记录风险，但继续 Demo 验证和后续尝试。

## 5. 项目环境与数据隔离

- 自动环境模式只调用目标项目 `scripts/demo-health.py`、`demo-start.py`；退出码 0 为健康/成功。缺少 hook 时停止，不提供源仓库应用环境回退。启停和健康检查（Health Check）在项目根执行，hook 自行定义真实服务、引擎进程和依赖。
- fixture 或外部管理模式每次 runner 都保留 `--no-auto-env`；仍须按项目说明确认入口、身份/存档与运行环境就绪。缺失时报告受阻，不以 smoke 替代真实故事的端到端验证。
- 修复前后比较真实文件变化；按项目构建/刷新规则确认运行中的游戏构建或服务加载了新实现，必要时执行项目本地启停。不能只依赖 `change_scope` 或推荐角色判断刷新范围。
- 数据隔离由项目 fixture/清理入口负责，只清理本次可追踪的测试数据或临时存档。批次文件间核查清理；失败时 block 保留断点，恢复先处理遗留数据。不能通过删除全库、用户存档或未知进程重建隔离。
- 环境刷新不得删除 `demo/test-results/runs/<run-id>/` 历史证据；每次验证使用新的 run ID。

## 6. 日志、Run ID 与编排结果

- 每次执行必须使用唯一 run ID，至少包含批次 ID、文件全路径的稳定 slug 或短哈希、轮次和用例序号。不得只使用文件 `stem`。
- runner 只可覆盖当前同名 run ID 的目录，不得清空整个 `test-results/runs/`。
- 编排层始终向诊断 agent 传入实际产生失败的 run ID，不得传入后续 `--list-tests` 的 run ID。

单文件编排结果统一包含：

```text
Result: {"success":"true|false","fixed":"true|false","logs":"demo/test-results/runs/[RUN_ID]","exit_code":0,"test_file":"demo/e2e/...","run_id":"[RUN_ID]","adapter":"web-playwright","error":""}
```

`logs` 和 `run_id` 指向最终整文件验证；未进入全文件终验时，指向最后一次失败定向验证。
