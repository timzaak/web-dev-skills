# 环境与验证入口

执行前先读目标项目 `AGENTS.md`、`scripts/index.md`（若存在）、构建/测试配置与 CI，提取真实命令、工作目录、依赖、健康检查、证据路径与清理边界。既有入口失败时须报告并修复，严禁回退到通用默认技术栈绕过。

## 通用实机验证卫生

适用于全部交付面（Web/CLI/TUI/API/桌面端/库）；证据标准、版本指纹与跨阶段承接遵循 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`：

| 维度 | 强制规范 |
|---|---|
| 最小可靠范围 | 按受影响行为选取最小可靠验证；仅范围不足或门禁要求时升级全量并说明依据。静态检查与运行验证分列记录。 |
| Launch & Doctor | 启动须达可用态（非仅进程存活/端口开放）。驱动长驻实例前及单次失败后执行只读健康检查（进程、构建/版本、端口归属、鉴权）；异常即重置/重启，禁带病驱动。 |
| Evidence & Cleanup | 证据落盘路径与清理目录隔离；清理仅回收本轮实例与临时数据，禁删日志/截图/报告，清理后复核证据可读性。首次接入或更新入口须自证跑通一次，未跑通标 `unverified`。 |
| 防漂移 | 严格区分验证入口过期（`scripts/index.md`、env hooks、test harness）与产品回归：仅修正验证入口或如实报产品缺陷，禁借改文档/脚本掩盖产品问题。 |

## Web Demo 特例

资产、定位器与执行细则见 `${T_TOOLS_ROOT}/guides/web-demo/e2e-testing.md`。环境由目标项目本地 `scripts/demo-start.py`、`demo-health.py`、`demo-stop.py`（退出码 `0` 为成功）或 fixture 托管；fixture/外部环境加 `--no-auto-env`。本套件不提供默认数据库、服务端或应用启动方案。
