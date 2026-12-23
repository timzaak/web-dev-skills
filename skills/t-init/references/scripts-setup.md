# 项目运行手册模板（Runbook Template）

接入或更新项目运行入口时读取；按真实项目填写 `scripts/index.md`，不保留示例命令。**运行手册（Runbook）**：记录命令、前置条件与健康检查的操作说明。环境启动、健康检查（Doctor）、清理不删证据、首次自证与防漂移遵循 `${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md`。

| 用途 | 命令 | cwd | 前置条件 | 健康检查(Doctor) | 结果/证据位置 | 清理边界 |
| --- | --- | --- | --- | --- | --- | --- |

涵盖已存在的构建、静态检查、测试和必要环境入口；短生命周期命令的 `健康检查(Doctor)` 可标 `不适用`，未配置或未验证项如实标注。测试选取与执行记录按 `${T_TOOLS_ROOT}/protocols/tests-to-run-contract.md` 和 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`。

包含 Game Demo（自动化集成与端到端测试）时，额外写明适配器类型（如 `web-playwright`、`godot-cli`、`unity-batch`、`headless`、`custom`）、入口（URL / 可执行程序 / 场景）、身份或存档 fixture、环境管理方式、真实启停/健康检查、日志、run ID 和整文件回归命令；从 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md` 读取运行契约。

测试命令只在此处维护；`AGENTS.md` 提供读取入口，不复制命令表。重复执行保留用户说明，仅更新受影响行。
