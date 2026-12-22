# Game Demo 验收依据（Acceptance）

验收前读取 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md`；公共分级、结论、报告和结构化返回以该协议为准。本页只定义目标项目 Web 页面 Demo 的检查对象。

## 故事与必要场景（Required Scenarios）

按 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md` 的 Story Traceability 确认故事真实来源和 US ID，核对角色、动作及关键验收目标；发布前允许 draft，交付代码注释不写临时路径或虚构正式路径。

从本轮故事验收目标、改动风险和上游验证责任表列出必要场景，逐项映射测试及关键断言、实际结果与证据。批量时汇总场景，不因单文件只覆盖故事的一部分误算整故事覆盖率；文件范围外的必要场景必须有有效证据或按验证证据协议明确承接。最终收口不能留有未验证必要场景，不用平均覆盖率或主观总分放行。

## 编译与整文件运行（Compilation and Full-file Run）

从目标项目 `demo/package.json` 和 `scripts/index.md` 确认真实入口；优先类型检查，只有存在 build 脚本且适用时才使用 build。不要求项目中不存在的固定脚本。

缺失或失效证据时，使用项目 runner 补跑相关整文件，例如：

```bash
uv run scripts/game-demo-test-runner.py "<test-file>" --mode fast --log-level mini
```

环境按 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md` 使用项目本地环境钩子（Environment Hooks）；fixture 或外部管理时保留 `--no-auto-env`，不回退到插件预设应用环境。

核对退出码、实际用例、失败/超时/跳过、日志与加载产物；必要场景跳过或零用例运行（Zero-test Run）不能算通过。定向 grep 通过不能替代全文件终验。有效整文件证据可复用，不重复启动环境。

## 隔离、数据与断言（Isolation, Data and Assertions）

- 核查 `verifyTestEnvironment()` 和清理（Teardown）函数或项目等价封装的实际效果；清理覆盖本轮创建的数据和环境。
- 使用统一 `demoLogger` 测试夹具（Test Fixture），测试不在 fixture 之外手工初始化或 finalize logger；不以文件中出现特定 logger 字符串证明接入。
- 业务数据准备遵循项目已确认入口与当前故事角色，以数据播种（Data Seeding）预置，不直接写库、不经业务路径之外的通道写入；数据隔离和清理只覆盖本次可追踪的测试数据。
- 主断言采用持久状态断言（Persistent-state Assertion）：验证持久业务/页面状态、URL、列表/详情数据或稳定错误区域。toast、Snackbar 等瞬时提示（Transient Notification）只能作辅助，不能作为唯一或主要结果。
- 等待条件必须对应可观察状态，检查固定延迟及超时是否掩盖竞态；网络等待先注册 Promise 再触发。
- 选择器和页面对象模型（Page Object Model，POM）变更按 `${T_TOOLS_ROOT}/guides/game-demo/authoring.md` 检查；重复代码按公共协议限定范围。

必要故事映射、类型检查、整文件执行、隔离/清理、日志和关键断言均为质量门禁（Quality Gate），缺失或失败不能以代码质量分数抵消。
