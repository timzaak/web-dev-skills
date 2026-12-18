# T-Tools — pi Agent 模板

[English](README.en.md)

本插件是 [t-tools](https://github.com/timzaak/web-dev-skills) 工作流集的 pi coding agent 领域导出：继承其可执行、可恢复、可验收的工程工作流，专门覆盖 pi 扩展、skill 与 package 的二次开发。

- **从建包到发布一条链**：新工程经 `t-init` 的 pi 开发设施场景建包，已有工程在对话中说明目标目录增量补齐；`t-design` 后 `--phase pi` 推进，支持标题交付、无清单约定目录包及项目级 `.pi/` 资源。
- **运行时证据说话**：实现阶段记录运行时冒烟证据；识别与提交/发布门槛见 [pi 项目协议](protocols/pi-project-contract.md)，测试实践见 [pi 测试指南](guides/pi/testing.md)。
- **发布边界清晰**：`t-release` 收口版本，`npm publish` / `pi install` 由用户手动执行。

## 快速入门

```bash
cd /your-project
claude --plugin-dir /path/to/t-tools-pi-agent

t-init                # 对话中说明 pi 开发设施场景与项目名
t-design my-extension
t-super-run my-extension --phase pi
t-release
```

`t-*` 命令的通用用法、阶段编排与状态恢复见 [t-tools 主 README](https://github.com/timzaak/web-dev-skills#readme)；开发规范见 [pi 开发规范](guides/pi/development.md)。同一会话只在通用插件与一份导出模板中选择一个，本模板保留来源版本的行为。
