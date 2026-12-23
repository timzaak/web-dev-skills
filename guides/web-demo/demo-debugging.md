# Web Demo 调试

适用于 `project-dev`、`web-demo-dev` 与诊断角色。执行前必读 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md` 及目标项目 `scripts/index.md`，确认实际 URL、环境入口、日志路径与测试命令。

- **证据复原**：依失败 run 的 `playwright-output.log`、截图、trace 与统一日志复原失败链路；API 故障同步关联请求与目标项目真实服务日志。
- **责任路由**：测试资产缺陷由 `web-demo-dev` 修复，生产实现缺陷交 `project-dev`；主分类与 `recommended_agent` 遵循 `${T_TOOLS_ROOT}/protocols/diagnostic-report-contract.md`。
- **修复与闭环门禁**：严禁通过忽略失败、放宽权限或弱化断言绕过。修复后依次执行：受影响项目定向验证 → 确认运行态已加载新实现 → 失败用例重跑 → 整文件终验。隔离与清理严格走项目声明入口，不预设数据库、目录或启动命令。
