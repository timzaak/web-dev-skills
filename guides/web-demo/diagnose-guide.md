# Web Demo 失败诊断

诊断前必读 `${T_TOOLS_ROOT}/protocols/diagnostic-report-contract.md`（主分类、严重级别与报告骨架唯一契约源）；本指南仅定流程、证据优先级与产出时机。

- **取证优先级**：真实失败 run 的 `playwright-output.log` → 同 run 失败截图/trace → 统一日志 → 失败用例与目标项目源码；服务日志路径从目标项目 `scripts/index.md` 获取。证据缺失时主动下调 `confidence`，严禁凭历史经验推定生产缺陷。
- **只读归因**：区分测试资产、项目实现、身份/数据与环境四类根因，明确失败事实、根因证据、最小修复入口与定向回归命令。严禁修改任何代码、自行推进流程或直接派发修复角色。
- **产出与交接**：报告落盘 `.ai/diagnose/`（骨架见 `${T_TOOLS_ROOT}/protocols/diagnostic-report-contract.md`）；由编排层按 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md` 调度修复与补测闭环。
