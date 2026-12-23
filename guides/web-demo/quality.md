# Web Demo 验收依据

验收前必读 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md`（分级、结论、报告与结构化返回唯一契约源）；本指南仅界定 Web 页面 Demo 核查对象与门禁。

## 故事追踪与必要场景

- 依 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`（`Story Traceability`）核验故事真实来源、US ID、角色、动作与核心验收目标；发布前允许 draft，交付代码注释严禁写 `.ai/` 临时路径或虚构正式路径。
- 从故事验收目标、变更风险与上游验证责任表列出全部必要场景，逐项映射到测试、关键断言、实测结果与证据。批量验收按故事聚合覆盖（不以单文件局部覆盖误算整故事覆盖率）；文件外必要场景须具可复核证据或按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 明确承接。最终收口零未验证必要场景，禁以平均覆盖率或主观总分放行。

## 编译与整文件执行门禁

- 从目标项目 `demo/package.json` 与 `scripts/index.md` 识别真实入口：优先类型检查，仅存在且适用时执行 `build`，不强求不存在的脚本。
- 证据缺失或失效时补跑相关整文件（环境按 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md` 走本地 hooks，fixture/外部托管保留 `--no-auto-env`，无插件默认环境回退）：
  `uv run scripts/web-demo-test-runner.py "<test-file>" --mode fast --log-level mini`
- 核对退出码、实际用例、失败/超时/跳过数、日志与加载产物：必要场景跳过或零用例即失败；定向 grep 通过不可替代整文件终验；有效整文件证据直接复用，不重复启停环境。

## 隔离、日志、数据与断言核查

- **隔离与清理**：实证核查 `verifyTestEnvironment()` 与清理函数（或项目等价封装）真实生效，回收本轮新建数据与环境。
- **日志接入**：强制使用统一 `demoLogger` fixture，禁绕过 fixture 手工初始化/finalize；禁凭源码匹配 logger 字符串证明接入。
- **业务数据准备**：经项目确认入口与当前故事角色构造，禁直写库或走业务旁路；隔离与清理仅限本次可追踪测试数据。
- **断言与等待**：主断言落于持久业务/页面状态、URL、列表/详情或稳定错误区（toast/Snackbar 仅作辅助）；等待绑定可观察状态，排查固定延迟/超时掩盖竞态；网络等待先注册 Promise 再触发动作。
- **结构与复查**：定位器/POM 变更按 `${T_TOOLS_ROOT}/guides/web-demo/authoring.md` 审查；重复代码范围按验收协议判定。

上述故事映射、类型检查、整文件运行、隔离/清理、日志 fixture 与持久断言均为硬门禁，缺失或失败不可用代码质量分数抵消。
