# T-Tools（游戏开发工作流）

[English](README.en.md)

面向游戏开发项目的 AI 工程工作流集：可执行、可恢复、可验收。工作流保留阶段编排、决策追踪、质量门禁和状态恢复，配合 `templates/project-profiles/web-game/` 提供 Phaser 4 浏览器游戏前端基线与数值设计方法论；Game Demo 能力继续提供；像素素材制作、生成与审查规范见 [游戏素材指南](guides/game/pixel-art-assets.md)，音频选型、生成与接入规范见 [游戏音频指南](guides/game/audio-assets.md)。通过 `~/.agents/skills/` 下的薄路由 skill 接入 Claude Code、Codex、ZCode 等工具。

```text
Decision -> PRD / 技术预研 -> 设计 -> 实现 / 测试 -> 独立验收 -> 发布
```

先读 [结构说明](human/structure.md)，需求表达参考 [口述模板](human/speech-template.md)。

## 快速上手

命令均由用户显式触发；不知道入口时用 `/t-tool t-how`。在已有项目根目录执行：

```text
/t-tool t-init
/t-tool t-decision sample-feature
/t-tool t-prd sample-feature
/t-tool t-design sample-feature
/t-tool t-super-run sample-feature --phase implementation
/t-tool t-prd-publish sample-feature
```

主要未知项是技术可行性、依赖或成本时先用 t-tech-research，与 PRD 在设计前收敛。只有不改变业务逻辑、产品规则、用户流程或验收目标的纯技术方案，才能从技术预研直接进入设计。

`t-prd-check`、`t-design-check`、`t-task-check` 是按风险使用的可选检查，不能替代实现后的 accept。

## 阶段与项目约束

- **按阶段推进，随时断点续跑**：按项目实际交付面在 `.agents/t-tools.json` 中声明 `supported_phases`（无默认阶段集，细则见 [阶段执行协议](protocols/task-phase-execution.md)）。`t-super-run <feature> --phase <phase>` 每次只跑一个阶段并由独立只读 accept 收口；中断后重跑同一命令即可续跑，想先审阅任务清单可用 `t-task -> t-run`。
- **尊重现有项目，轻量无侵入**：工程规则直接以项目的 `AGENTS.md`、代码、配置和文档为准。`t-init` 只补充运行说明与极简配置，不改写应用骨架，也不往项目复制规范正文。
- **推送前守住 CI 底线**：`t-push` 会执行项目本地 CI 检查，未通过时自动拦截。

## Game Demo

```text
/t-tool t-init --game-demo
/t-tool t-super-run sample-feature --phase game-demo
/t-tool t-game-demo-run demo/e2e/<role>/<scenario>.e2e.ts
/t-tool t-game-demo-run-all
/t-tool t-game-demo-run-all continue
/t-tool t-game-demo-accept <role>
```

初始化仅建立独立 Playwright 与日志通路，smoke 不代表真实故事已验收。URL、身份、数据隔离和清理由项目定义；自动环境管理需要项目本地 `scripts/demo-start.py`、`demo-health.py`、`demo-stop.py`（退出码 0 为成功）。fixture/外部管理环境时 runner 使用 `--no-auto-env`，不存在源仓库应用环境回退。细则见 [Game Demo 指南](guides/game-demo/e2e-testing.md) 与 [修复契约](protocols/demo-run-repair-contract.md)。

## 质量链与辅助入口

提交前按 `t-review --fix -> t-simplify -> t-push` 收口；修复使证据失效时补跑回归和独立验收。review 默认只报告，存在未修复正确性问题不得 push；push 运行项目 CI 并支持远端失败恢复，见 [t-push](skills/t-push/SKILL.md)。发布由 `scripts/release.py` 和 t-release 约束，语义版本不带 v，git tag 带 v；tag 推送后 t-release 监控发布完成，并按 [release notes 契约](protocols/release-notes-contract.md)起草英文 notes，经用户确认后更新 GitHub Release。

| 目标 | 入口 |
| --- | --- |
| 理解工作流 | [t-how](skills/t-how/SKILL.md) |
| 立项与技术调研 | [t-decision](skills/t-decision/SKILL.md)、[t-tech-research](skills/t-tech-research/SKILL.md) |
| 需求与发布基线 | [t-prd](skills/t-prd/SKILL.md)、[t-prd-publish](skills/t-prd-publish/SKILL.md) |
| 设计与可选检查 | [t-design](skills/t-design/SKILL.md)、[t-design-check](skills/t-design-check/SKILL.md)、[t-prd-check](skills/t-prd-check/SKILL.md) |
| 计划与执行 | [t-super-run](skills/t-super-run/SKILL.md)、[t-task](skills/t-task/SKILL.md)、[t-run](skills/t-run/SKILL.md)、[t-task-check](skills/t-task-check/SKILL.md) |
| 正确性、清理与提交 | [t-review](skills/t-review/SKILL.md)、[t-simplify](skills/t-simplify/SKILL.md)、[t-push](skills/t-push/SKILL.md) |
| 依赖 CVE 扫描 | [t-security-deps](skills/t-security-deps/SKILL.md)，只读扫描并给出修复方案 |
| 上下文与实现一致性 | [t-dream](skills/t-dream/SKILL.md) |
| skill 创作 | [t-skill](skills/t-skill/SKILL.md)，按当前目录自动识别（项目内默认写入 `.agents/skills/`，`t-tools` 源码仓内写入 `skills/`） |
| 文档与预览 | [t-doc](skills/t-doc/SKILL.md)、[t-html-show](skills/t-html-show/SKILL.md) |
| 接入与发版 | [t-init](skills/t-init/SKILL.md)、[t-release](skills/t-release/SKILL.md) |

## 可选领域模板

需要游戏领域的预置角色和实践时，可按需从 [templates/](templates/index.md) 导出为独立插件，再通过 `claude --plugin-dir` 加载（默认不启用，不影响通用主链路）：

- **游戏**：[web-game](templates/project-profiles/web-game/index.md)，Phaser 4 + Vite + TypeScript 浏览器游戏前端模板：工程基线、PRD、设计、测试指南、设计方法论目录与分档验收协议（游戏后端模板待定）

```bash
python scripts/export-template.py list
python scripts/export-template.py export web-game --output /path/to/export-dir
```

真实项目中验证过的改进直接整理进模板 `files/`（人工确认后修改，`template-drift.py` 复核差异）。

## 安装

```bash
git clone <repo-url> <固定路径>
```

按 [跨工具使用说明](human/use-in-other-agents.md) 在 `~/.agents/skills/t-tool/` 创建薄路由 skill，把克隆路径注入为 `${T_TOOLS_ROOT}`。所有工具统一以 `/t-tool <skill-name>` 触发（Claude Code、Codex、ZCode 等）。

配置 Context7 MCP 供需要依赖文档的入口使用。Game Demo 需要 Python/uv、Node 与 Playwright 浏览器，日志库 [`playwright-unified-logger`](https://github.com/timzaak/playwright-unified-logger) 由 `t-init --game-demo` 以 npm 包安装。工作流按需创建 .ai/ 与 docs/，不要求预建空状态。

共享契约在 `protocols/`，由各 skill 按需引用。
