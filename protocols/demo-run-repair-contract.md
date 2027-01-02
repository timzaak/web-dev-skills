# Demo Run Repair Contract

`t-web-demo-run` 与 `t-web-demo-run-all` 共享的单文件 Playwright Demo E2E 运行、诊断、修复、回归与机器可解析 Result 契约。批次发现、断点持久化、自动推进与汇总由 `web-demo-run-all.py` 子命令与批次 skill 编排。

## 1. 共享 Result 输出契约

Web Demo runner 以末行 `Result: {json}` 输出机器可解析结果：

- **必填字段**：`success`, `fixed`, `logs`, `exitCode`, `testFile`, `runId`, `duration`, `error`。`success`/`fixed` 保留字符串 `"true" | "false"` 兼容契约；编排层映射 `exitCode/testFile/runId` → `exit_code/test_file/run_id`。
- **可选与规范化**：可附加 `grep`/`mode`。runner 返回 `logs` 相对于 `demo/`，写入 skill 结果或批次 entry 前须规范化为仓库相对路径 `demo/<logs>`。
- **异常退出**：非零退出且缺失合法 `Result` 行 → 判失败，保留退出码与输出尾部作为 `error`。

## 2. Playwright Demo（Web）

### 单文件执行顺序

首次执行与恢复均须先读取 `scripts/index.md`、任务 Validation 与 fixture，确认 URL、身份入口、环境管理模式与清理方式。项目本地 hook 模式与 `--no-auto-env`（fixture/外部环境管理）模式须持久化，`scan`/`continue` 禁止静默切换。

1. `fast` 模式运行整文件；通过则直接返回，`fixed=false`。
2. 失败时从该 run 的 `playwright-output.log` 提取失败用例标题；需规范完整标题时执行 `--list-tests`（禁止删除或覆盖失败 run 日志）。
3. 对失败用例串行执行“诊断 → 修复 → 补测 → 定向 Demo 验证”。
4. 定向失败归零后必须重跑整文件终验防回归；仅终验通过才返回 `status=passed, fixed=true`。

**熔断阈值**：单文件最多 6 轮“诊断 → 修复 → 补测 → 定向验证”；每轮仅处理当前仍失败用例（已通过不重复修复），整文件终验新败用例并入下轮。

### 诊断、修复与补测

- **诊断归因**：调用 `web-demo-diagnose`（输入 `testFile`、实际失败 `runId`、`testCaseTitle`），`recommended_agent` 路由至 `web-demo-dev`（测试资产）| `project-dev`（生产实现）| `manual`（环境/权限）。
- **派发与解析**：所有 agent 调用先按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 注入角色规范；修复输出按 `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md` 解析 `task_completion.change_scope` 与 `tests_to_run`。
- **补测规则**：命令遵循 `${T_TOOLS_ROOT}/protocols/tests-to-run-contract.md`，按 `implementation -> web-demo` 串行执行，与当前定向 Demo 验证完全相同的命令去重。缺失 `tests_to_run` 记 P1 契约缺失，并按实际 `change_scope` 执行至少一条最小补测；补测失败记录风险但不阻塞后续 Demo 验证与轮次。

### 项目环境与数据隔离

- **自动环境模式**：仅在项目根调用目标项目 `scripts/demo-health.py`、`demo-start.py`（退出码 `0` 为健康/成功），由 hook 定义真实服务与依赖；缺失 hook 立即停止，无源仓库应用环境回退。
- **外部/fixture 模式**：每次 runner 强制保留 `--no-auto-env`，仍须核验 URL、身份与服务就绪；缺失报受阻，禁止以 smoke 替代故事验证。
- **实现生效核验**：修复前后比对真实文件变化，按项目构建/刷新规则确认运行中服务已加载新实现（必要时执行本地启停），禁止仅凭 `change_scope` 或推荐角色判定刷新范围。
- **数据隔离与证据留存**：项目 fixture/清理入口仅清理本次可追踪测试数据；批次文件间清理仅经 `run --cleanup-hook <path>` 显式指向项目声明的确定性清理入口（退出码 0 为成功；禁止按名猜测清理脚本），失败时 block 保留断点，恢复先清遗留数据，禁止删全库或重建未知服务。文件间存在共享可变数据且无确定性清理入口时禁用自动推进（先补入口或回退主会话逐文件驱动）。环境刷新禁止删除 `demo/test-results/runs/<run-id>/` 历史证据，每次验证使用新 run ID。

### 日志、Run ID 与编排结果

- 每次执行须生成唯一 run ID（至少含批次 ID、文件全路径稳定 slug 或短哈希、轮次、用例序号，禁止仅用文件 `stem`）。
- runner 仅允许覆盖当前同名 run ID 目录，禁止清空整个 `test-results/runs/`；编排层向诊断 agent 传入实际失败 run ID，禁止传入 `--list-tests` 的 run ID。

单文件编排末行统一输出：

```text
Result: {"success":"true|false","fixed":"true|false","logs":"demo/test-results/runs/[RUN_ID]","exit_code":0,"test_file":"demo/e2e/...","run_id":"[RUN_ID]","error":""}
```

`logs` 与 `run_id` 指向最终整文件验证；未进入终验时指向最后一次失败定向验证。

### 批量自动推进与失败接管（`run`）

`t-web-demo-run-all` 默认模式由 `web-demo-run-all.py run` 驱动（非嵌套 AI CLI）：

- **自动推进**：逐文件「写断点 → fast 整文件首跑 → 成功记 `passed` 落盘并前进」，首跑 run ID 为 `<批次ID>-<文件全路径slug>-initial`；文件间按需执行显式传入的清理 hook（见上文数据隔离）。全部文件记录后脚本自动 `finalize`（全过退出 0，存在 `failed` 条目退出 1）。
- **失败即停**：整文件首跑失败不落 entry、保留断点，退出码 3，stdout 末行输出停止 JSON（`stopped/reason=test_failure/test_file/run_id/logs/exit_code/error`）；主会话接管，按上文单文件闭环修复（最多 6 轮、整文件终验）后以 `record --status passed --fixed`（超限 `--status failed --error`）落盘，再重跑 `run` 自下一文件续跑；已是末文件时重跑直接收尾。
- **受阻（退出码 4）**：runner 无合法 `Result` 行或清理 hook 失败时写 `last_error` 保留断点停止；runner 启动失败禁记为文件失败；处置后重跑 `run` 恢复（恢复先清遗留数据）。
- **单文件入口解析**：`run` 调用 `<项目>/scripts/web-demo-test-runner.py`，缺失回退源仓库同名脚本（项目本地脚本存在但失败时禁止回退）；项目特有参数经 `--runner-arg` 透传，外部/fixture 环境每次强制 `--no-auto-env`。停止 JSON 行独立于单文件编排的 `Result:` 末行契约。
