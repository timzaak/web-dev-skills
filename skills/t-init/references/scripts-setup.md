# 项目运行说明模板

接入或更新运行入口时读取；按真实项目填写 `scripts/index.md`，不保留示例命令。运行卫生（Doctor、清理不删证据、首次自证与防漂移）遵循 `${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md`。

| 用途 | 命令 | cwd | 前置条件 | 健康检查(Doctor) | 结果/证据位置 | 清理边界 |
| --- | --- | --- | --- | --- | --- | --- |

- 覆盖真实构建、静态检查、测试与环境入口；短生命周期命令 `健康检查(Doctor)` 标 `不适用`，未配置/未验证项如实标注。测试选取与证据契约见 `${T_TOOLS_ROOT}/protocols/tests-to-run-contract.md`、`${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`。
- 含 Web Demo 时须补充 URL、身份/数据 fixture、环境管理方式、启停/健康检查、日志、run ID 与整文件回归命令；运行契约见 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`。
- 测试命令仅在此处维护（`AGENTS.md` 仅放指针不复制表）；重跑保留用户说明，仅更新受影响行。
