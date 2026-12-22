# Game Demo 调试（Demo Debugging）

适用 project-dev、game-demo-dev 与诊断角色。先读取 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md` 与目标项目 scripts/index.md，确认实际 URL、环境、日志和测试命令。

用失败 run 的 playwright-output.log、截图、trace 与统一日志复现操作路径；接口相关问题关联请求与项目真实服务日志。测试资产问题由 game-demo-dev 修复，生产实现交 project-dev；分类与推荐角色按 `${T_TOOLS_ROOT}/protocols/diagnostic-report-contract.md`。

不通过忽略失败、放宽权限或弱化断言完成修复。修复后先运行受影响项目的定向验证（Targeted Verification），确认应用加载新实现，再执行失败用例及全文件终验。隔离和清理按项目入口执行，不预设数据库、目录或启动命令。
