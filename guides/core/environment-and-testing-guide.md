# 环境与验证入口

执行前读取目标项目 `AGENTS.md`、`scripts/index.md`（存在时）、构建/测试配置和 CI，取得真实命令、工作目录、依赖、健康检查、证据位置与清理边界。项目已有入口失败时报告并修复，不用插件默认技术栈绕过。

## 通用实机验证卫生

适用于所有交付面（Web、CLI/TUI、API、桌面端、库等），证据标准与跨阶段承接按 `${CLAUDE_PLUGIN_ROOT}/protocols/verification-evidence-contract.md`：

- **最小可靠范围**：按受影响行为选择最小可靠验证；仅当范围不足或门禁要求时升级全量并说明原因。静态检查与运行验证分开记录。
- **Launch & Doctor**：启动须到达可用状态（非仅进程存活或端口可连）；驱动长驻实例前及单次失败后先执行只读健康检查（进程、版本/构建、端口归属、鉴权），异常时重置或重启，不带病继续驱动。
- **Evidence & Cleanup**：证据落盘路径与清理目录分离；清理只回收本轮启动的实例与临时数据，不删除日志、截图或报告，清理后确认证据可读。首次接入或更新验证入口后应至少自证跑通一次，未跑通标 `unverified`。
- **防漂移**：发现 `scripts/index.md`、环境 hooks 或测试 harness 过期时，与产品回归严格区分——仅修正验证入口或如实上报产品缺陷，不借改文档/脚本掩盖产品问题。

## Web Demo 特例

Web Demo 的资产、选择器与运行细则按 `${CLAUDE_PLUGIN_ROOT}/guides/web-demo/e2e-testing.md`。环境由目标项目本地 `scripts/demo-start.py`、`demo-health.py`、`demo-stop.py`（退出码 0 为成功）或 fixture 管理；fixture 或外部环境使用 `--no-auto-env`。插件不提供数据库、服务端或应用启动默认方案。
