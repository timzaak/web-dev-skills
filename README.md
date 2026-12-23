# T-Tools（游戏开发工作流）

[English](README.en.md)

**T-Tools**：面向游戏开发项目的 AI 工程工作流集，特征为可执行（Executable）、可恢复（Resumable）、可独立验收（Independently Acceptable）——每个阶段有显式入口命令，中断后可从检查点继续，交付由独立的只读验收收口。工作流保留阶段编排（Stage Orchestration）、决策连续性（Decision Continuity）、质量门禁（Quality Gate）与状态恢复（State Recovery）；`templates/project-profiles/web-game/` 提供 Phaser 4 浏览器游戏前端基线与玩法设计、数值设计与玩家试玩方法。Game Demo 自动验证用户故事，玩家试玩（Playtesting）用于检验体验假设。素材规范见[像素素材指南](guides/game/pixel-art-assets.md)与[音频指南](guides/game/audio-assets.md)。T-Tools 通过 `~/.agents/skills/` 下的薄路由入口（Thin Dispatcher）接入 Claude Code、Codex、ZCode 等工具。

```text
立项决策 -> PRD / 技术可行性调研 -> 技术设计 -> 实现 / 测试 -> 独立验收 -> 发布
```

结构说明见 [human/structure.md](human/structure.md)；需求口述模板见 [human/speech-template.md](human/speech-template.md)；统一术语见[术语表](protocols/glossary.md)。

## 为什么使用 T-Tools

- **单阶段单入口（One Entry per Stage）**：立项决策、需求、设计、实现、验收、发布各有显式入口；产物落盘，状态可检视。
- **断点恢复（Resumable Execution）**：任一阶段中断后重跑同一命令，从已持久化的检查点继续，不依赖会话记忆。
- **独立验收（Independent Acceptance）**：验收由只读子代理按[验收契约](protocols/acceptance-contract.md)执行；必要门禁必须通过，未解决的 P0/P1 阻断交付。
- **人机协同（Human-in-the-Loop）**：产品取舍由人确认；`t-prd` 在写入前主动澄清缺少确认依据的选择。AI 负责执行、测试与取证。
- **分项验证（Verification）**：规则测试验证计算与状态变化，模拟检验给定策略下的平衡目标，真人试玩提供体验证据。

## 快速上手

命令均由用户显式触发；不确定入口时使用 `/t-tool t-how`（使用向导，Interactive Guide）。在已有项目根目录执行：

```text
/t-tool t-init
/t-tool t-decision sample-feature
/t-tool t-prd sample-feature
/t-tool t-design sample-feature
/t-tool t-super-run sample-feature --phase implementation
/t-tool t-prd-publish sample-feature
```

主要未知项是技术可行性、依赖或成本时，先运行 `t-tech-research`（技术可行性调研，Technical Feasibility Study），并在设计前与 PRD 收敛。只有不改变业务逻辑、产品规则、用户流程或验收目标的纯技术方案，才可从技术可行性调研直接进入设计。

`t-prd-check`、`t-design-check`、`t-task-check` 是按风险选用的可选质量检查，不替代实现后的独立验收。

## 阶段与项目约束

- **交付阶段（Delivery Phase）**：项目按实际交付面在 `.agents/t-tools.json` 中声明 `supported_phases`（无默认阶段集；细则见[阶段执行协议](protocols/task-phase-execution.md)）。`t-super-run <feature> --phase <phase>` 每次只执行一个阶段，并以独立只读验收收口；中断后重跑同一命令即可断点恢复。需要先审阅任务清单时使用 `t-task -> t-run`。
- **非侵入接入（Non-invasive Onboarding）**：工程规则以项目的 `AGENTS.md`、代码、配置和文档为事实源（Source of Truth）。`t-init` 只补充运行入口（`scripts/index.md`）与极简映射配置（`.agents/t-tools.json`），不改写应用骨架，不复制规范正文。
- **推送前检查（Pre-push Check）**：`t-push` 运行项目本地 CI，未通过时阻断推送。

## Game Demo

通用工作流与独立导出的 `web-game` 模板统一使用 `--game-demo` 初始化，交付阶段为 `game-demo`。

```text
/t-tool t-init --game-demo
/t-tool t-super-run sample-feature --phase game-demo
/t-tool t-game-demo-run demo/e2e/<role>/<scenario>.e2e.ts
/t-tool t-game-demo-run-all
/t-tool t-game-demo-run-all continue
/t-tool t-game-demo-accept <role>
```

**Game Demo（自动化集成与端到端测试）**：通过项目适配器验证用户故事，浏览器游戏使用 Playwright。`t-init --game-demo` 只建立独立的 Playwright 与日志通路；冒烟测试（Smoke Test）通过不代表真实故事已验收。URL、身份、测试隔离（Test Isolation）与清理（Teardown）由项目定义。自动环境管理依赖项目本地的环境钩子（Environment Hooks）`scripts/demo-start.py`、`demo-health.py`、`demo-stop.py`（退出码 0 为成功）；由测试夹具（Test Fixture）或外部管理环境时，runner 使用 `--no-auto-env`，不存在源仓库应用环境回退。细则见 [Game Demo 指南](guides/game-demo/e2e-testing.md)与[修复契约](protocols/demo-run-repair-contract.md)。

## 质量链与辅助入口

提交前按 `t-review --fix -> t-simplify -> t-push` 收口；修复使证据失效（Evidence Invalidation）时补跑回归与独立验收。`t-review` 为正确性代码评审（Correctness Code Review），默认只报告，存在未修复的正确性发现时不得 push；`t-push` 运行项目 CI 并支持远端失败恢复，见 [t-push](skills/t-push/SKILL.md)。发布由 `scripts/release.py` 与 `t-release` 约束：语义化版本（SemVer）不带 `v`，git tag 带 `v`；tag 推送后 `t-release` 监控发布完成，并按[发布说明契约](protocols/release-notes-contract.md)起草英文 release notes，经用户确认后更新 GitHub Release。

| 目标 | 入口 |
| --- | --- |
| 使用向导 | [t-how](skills/t-how/SKILL.md) |
| 立项决策与技术可行性调研 | [t-decision](skills/t-decision/SKILL.md)、[t-tech-research](skills/t-tech-research/SKILL.md) |
| 需求草稿与需求基线化 | [t-prd](skills/t-prd/SKILL.md)、[t-prd-publish](skills/t-prd-publish/SKILL.md) |
| 技术设计与可选检查 | [t-design](skills/t-design/SKILL.md)、[t-design-check](skills/t-design-check/SKILL.md)、[t-prd-check](skills/t-prd-check/SKILL.md) |
| 工作分解与执行 | [t-super-run](skills/t-super-run/SKILL.md)、[t-task](skills/t-task/SKILL.md)、[t-run](skills/t-run/SKILL.md)、[t-task-check](skills/t-task-check/SKILL.md) |
| 正确性评审、行为保持清理与推送 | [t-review](skills/t-review/SKILL.md)、[t-simplify](skills/t-simplify/SKILL.md)、[t-push](skills/t-push/SKILL.md) |
| 依赖漏洞扫描（SCA） | [t-security-deps](skills/t-security-deps/SKILL.md)，只读扫描并给出修复方案 |
| 文档漂移审计 | [t-dream](skills/t-dream/SKILL.md) |
| Skill 编写（Skill Authoring） | [t-skill](skills/t-skill/SKILL.md)，按当前目录自动识别（项目内默认写入 `.agents/skills/`，`t-tools` 源码仓内写入 `skills/`） |
| 项目文档与低保真原型 | [t-doc](skills/t-doc/SKILL.md)、[t-html-show](skills/t-html-show/SKILL.md) |
| 工作流接入与发版 | [t-init](skills/t-init/SKILL.md)、[t-release](skills/t-release/SKILL.md) |

## 可选领域模板

**领域模板（Domain Template）**：按需导出的独立插件，提供游戏领域的预置角色与实践；默认不启用，不影响通用主链路。从 [templates/](templates/index.md) 导出后通过 `claude --plugin-dir` 加载：

- **游戏**：[web-game](templates/project-profiles/web-game/index.md)，Phaser 4 + Vite + TypeScript 浏览器游戏前端模板——工程基线、PRD、设计、测试指南，数值设计方法论目录与分档验收协议（游戏后端模板待定）

```bash
python scripts/export-template.py list
python scripts/export-template.py export web-game --output /path/to/export-dir
T_TOOLS_ROOT=/path/to/export-dir claude --plugin-dir /path/to/export-dir
```

在真实项目中验证有效的改进，经人工确认后整理进模板 `files/`（独立修订，Independent Revision），用 `template-drift.py` 复核与基线提交的差异。

## 安装

```bash
git clone <repo-url> <固定路径>
```

按[跨工具使用说明](human/use-in-other-agents.md)在 `~/.agents/skills/t-tool/` 创建薄路由入口（Thin Dispatcher），把克隆路径注入为 `${T_TOOLS_ROOT}`。所有工具统一以 `/t-tool <skill-name>` 触发（Claude Code、Codex、ZCode 等）。

为需要依赖文档的入口配置 Context7 MCP。Game Demo 需要 Python/uv、Node 与 Playwright 浏览器；日志库 [`playwright-unified-logger`](https://github.com/timzaak/playwright-unified-logger) 由 `t-init --game-demo` 以 npm 包安装。工作流按需创建 `.ai/` 与 `docs/`，不要求预建空状态。

共享契约（Shared Contract）在 `protocols/`，由各 skill 按需引用；统一术语见[术语表](protocols/glossary.md)。
