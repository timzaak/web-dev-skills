# Tests To Run Contract

修复角色返回的 `tests_to_run` 数组每项契约如下：

| 字段 | 约束 |
| --- | --- |
| `layer` | `backend \| frontend \| implementation \| web-demo` |
| `command` | 目标项目真实可执行命令 |
| `reason` | 覆盖的回归风险与选取范围 |
| `required` | 布尔值 |
| `cwd` | 可选，项目内相对工作目录（省略为项目根） |

- **命令来源**：`backend`/`frontend`/`implementation` 取自目标项目脚本、配置、CI 或已确认运行说明，不预置语言/包管理器/测试框架；入口不存在、无法运行或选中零用例时报告缺口，禁编造命令或回退他栈。
- **`web-demo` 入口**：调用 `uv run scripts/web-demo-test-runner.py "demo/e2e/<file>.e2e.ts" --run-id <唯一ID>`（脚本缺失按运行时边界回退源仓库 runner）；外部/fixture 管理环境时保留 `--no-auto-env`；失败用例重跑加精确 `--grep`，通过后须重跑整文件。
- **执行序与证据**：按 `backend -> frontend -> implementation -> web-demo` 串行补测（无对应改动层跳过），相同命令去重；仅覆盖实际受影响范围，全量升级须说明原因。编译、类型检查与构建属静态证据，不可替代行为验证；结果记录遵循 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`。
