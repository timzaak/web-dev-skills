# T-Tools

[English](README.en.md)

面向实际项目的通用 AI 工程工作流集：可执行、可恢复、可验收。工作流保留阶段编排、决策追踪、质量门禁和状态恢复；生产技术栈、架构与测试实践来自目标项目，不再内置领域预设。Web Demo 与 Figma 能力继续提供。通过 `~/.agents/skills/` 下的薄路由 skill 接入 Claude Code、Codex、ZCode 等工具。

```text
PRD / 技术预研 -> 设计 -> 实现 / 测试 -> 独立验收 -> 发布
```

![T-Tools 工程工作流知识图谱](knowledge-graph.zh-CN.webp)

先读 [结构说明](human/structure.md)，需求表达参考 [口述模板](human/speech-template.md)。把真实项目经验回灌领域模板的入口是 `t-harvest`。

## 快速上手

命令均由用户显式触发；不知道入口时用 `/t-tool t-how`。在已有项目根目录执行：

```text
/t-tool t-init
/t-tool t-prd sample-feature
/t-tool t-design sample-feature
/t-tool t-run sample-feature --phase implementation
/t-tool t-prd-publish sample-feature
```

主要未知项是技术可行性、依赖或成本时先用 t-tech-research，与 PRD 在设计前收敛。只有不改变业务逻辑、产品规则、用户流程或验收目标的纯技术方案，才能从技术预研直接进入设计。

从立项到设计，AI 先查事实，再把互不依赖的决策合并到同一轮提问。你可以按编号回答，后续只追问仍适用的缺口。

`t-prd` 会把体验需求补到可验收粒度（基于 [体验需求基线](guides/product/ux.md) 可测指标），交付前由独立只读 sub-agent 复核体验缺口：表达缺失按建议补全，涉及范围或流程取舍的体验选择交你裁决。

`t-prd-check`、`t-design-check`、`t-task-check` 是按风险使用的可选检查（`t-prd-check` 与体验复核结果联动），不能替代实现后的 accept。实现后的验收对用户可见面含独立 UX 门禁，仅 e2e 断言通过不算 UX 通过。

## 阶段与项目约束

- **按阶段推进，随时断点续跑**：按项目实际交付面在 `.agents/t-tools.json` 中声明 `supported_phases`（无默认阶段集，细则见 [阶段执行协议](protocols/task-phase-execution.md)）。`t-run <feature> --phase <phase>` 每次只跑一个阶段并由独立只读 accept 收口；中断后重跑同一命令即可续跑。
- **尊重现有项目，轻量无侵入**：工程规则直接以项目的 `AGENTS.md`、代码、配置和文档为准。`t-init` 只补充运行说明与极简配置，不改写应用骨架，也不往项目复制规范正文。
- **推送前守住 CI 底线**：`t-push` 会执行项目本地 CI 检查，未通过时自动拦截。

## Web Demo

`t-design` 确定 UX 走查与演示目标。涉及交互时，先跑 `--phase ux-walkthrough` 由 AI 开浏览器完成 UX 验收，再跑 `--phase web-demo` 编写回归测试。

```text
/t-tool t-init --web-demo
/t-tool t-run sample-feature --phase ux-walkthrough
/t-tool t-run sample-feature --phase web-demo
/t-tool t-web-demo-run demo/e2e/<role>/<scenario>.e2e.ts
/t-tool t-web-demo-run-all
/t-tool t-web-demo-run-all continue
/t-tool t-web-demo-accept <role>
```

初始化仅建立独立 Playwright 与日志通路，smoke 不代表真实故事已验收。URL、身份、数据隔离和清理由项目定义；自动环境管理需要项目本地 `scripts/demo-start.py`、`demo-health.py`、`demo-stop.py`（退出码 0 为成功）。fixture/外部管理环境时 runner 使用 `--no-auto-env`，不存在源仓库应用环境回退。细则见 [Web Demo 指南](guides/web-demo/e2e-testing.md) 与 [修复契约](protocols/demo-run-repair-contract.md)。

## Figma

保留 `t-figma-assets`、`t-figma-impl`，面向目标项目现有文件完成素材处理与分块还原；不指定生产框架。素材可延后准备，但交付前须绑定真实资产，页面由开发者验收。见[还原指南](guides/figma/reconstruction.md)、[Banner/Hero 适配指南](guides/figma/banner-adaptation.md)、[素材指南](guides/figma/assets.md) 和 [共享契约](protocols/figma-workflow-contract.md)。

## 质量链与辅助入口

提交前按 `t-review --fix -> t-simplify -> t-push -> t-pr` 收口；修复使证据失效时补跑回归和独立验收。review 默认只报告，存在未修复正确性问题不得 push；`t-push` 负责注释清理、运行项目本地 CI 并推送（支持远端失败恢复），见 [t-push](skills/t-push/SKILL.md)；`t-pr` 负责创建/复用 PR、监听 CI、评估 Codex/CodeRabbit 等评审意见、合并 PR 并清理本地多余分支，见 [t-pr](skills/t-pr/SKILL.md)。发布由 `scripts/release.py` 和 t-release 约束，正式版和候选版（如 0.8.4-rc、0.8.4-rc.1）写入版本文件时不带 v，git tag 带 v；tag 推送后 t-release 监控发布完成，并按 [release notes 契约](protocols/release-notes-contract.md)起草英文 notes，经用户确认后更新 GitHub Release。

| 目标 | 入口 |
| --- | --- |
| 理解工作流 | [t-how](skills/t-how/SKILL.md) |
| 问题重构与任务锐化 | [t-reframe](skills/t-reframe/SKILL.md)、[t-sharpen](skills/t-sharpen/SKILL.md)（引入自 `pstack`） |
| 技术调研 | [t-tech-research](skills/t-tech-research/SKILL.md) |
| 需求与发布基线 | [t-prd](skills/t-prd/SKILL.md)、[t-prd-publish](skills/t-prd-publish/SKILL.md) |
| 设计与可选检查 | [t-design](skills/t-design/SKILL.md)、[t-design-check](skills/t-design-check/SKILL.md)、[t-prd-check](skills/t-prd-check/SKILL.md) |
| 计划与执行 | [t-run](skills/t-run/SKILL.md)、[t-task-check](skills/t-task-check/SKILL.md) |
| 正确性、清理、提交与 PR | [t-review](skills/t-review/SKILL.md)、[t-simplify](skills/t-simplify/SKILL.md)、[t-push](skills/t-push/SKILL.md)、[t-pr](skills/t-pr/SKILL.md) |
| 依赖 CVE 扫描 | [t-security-deps](skills/t-security-deps/SKILL.md)，只读扫描并给出修复方案 |
| 上下文与实现一致性 | [t-dream](skills/t-dream/SKILL.md) |
| skill 创作 | [t-skill](skills/t-skill/SKILL.md)，按当前目录自动识别（项目内默认写入 `.agents/skills/`，`t-tools` 源码仓内写入 `skills/`） |
| 文档与预览 | [t-doc](skills/t-doc/SKILL.md)、[t-html-show](skills/t-html-show/SKILL.md) |
| 接入与发版 | [t-init](skills/t-init/SKILL.md)、[t-release](skills/t-release/SKILL.md) |
| 领域模板回灌 | [t-harvest](skills/t-harvest/SKILL.md)，把真实项目中验证过的改进写回可选领域模板 |

## 可选领域模板

从[模板目录](templates/index.md)按模块导出本地资源，按导出目录的 README 选用角色、指南和样例。

- **后端** [rust-backend](templates/project-profiles/rust-backend/index.md), [java-backend](templates/project-profiles/java-backend/index.md)
- **Web 管理后台** [react-admin](templates/project-profiles/react-admin/index.md)
- **客户端与小程序**：[flutter](templates/project-profiles/flutter/index.md)、[miniapp](templates/project-profiles/miniapp/index.md)
- **浏览器扩展与电商**：[chrome-extension](templates/project-profiles/chrome-extension/index.md)、[shopify](templates/project-profiles/shopify/index.md)
- **Agent 扩展**：[pi-agent](templates/project-profiles/pi-agent/index.md)

```bash
python scripts/export-template.py list
python scripts/export-template.py export <template> --output /path/to/export-dir
```

真实项目中验证过的改进可通过 `t-harvest <项目路径>` 回灌到对应模板。若想体验一条命令串联全流程的自动化版本，可参考 [`pi-t-tools`](https://github.com/timzaak/pi-t-tools)（`/workflow <feature> <目标>`，仅在需要人工裁决时暂停）。

## 安装

```bash
git clone <repo-url> <固定路径>
```

按 [跨工具使用说明](human/use-in-other-agents.md) 在 `~/.agents/skills/t-tool/` 创建薄路由 skill，把克隆路径注入为 `${T_TOOLS_ROOT}`。所有工具统一以 `/t-tool <skill-name>` 触发（Claude Code、Codex、ZCode 等）。

配置 Context7 MCP 供需要依赖文档的入口使用；Figma 工作流需要官方 Figma MCP，素材转换需要 ffmpeg/ffprobe、svgo 与 kyz，具体读取 [素材指南](guides/figma/assets.md)。Web Demo 需要 Python/uv、Node 与 Playwright 浏览器，日志库 [`playwright-unified-logger`](https://github.com/timzaak/playwright-unified-logger) 由 `t-init --web-demo` 以 npm 包安装。工作流按需创建 .ai/ 与 docs/，不要求预建空状态。

共享契约在 `protocols/`，由各 skill 按需引用。

## 使用 t-tools 的项目

- [Herald](https://github.com/timzaak/herald) — 多租户认证与授权系统
- [RMQTT-Things](https://github.com/timzaak/rmqtt-things) — 物联网物模型管理平台
- [RWiki](https://github.com/timzaak/rwiki) — 基于 RAG 的知识库问答
- [OnceWise](https://github.com/timzaak/OnceWise) — 智能表单自动化助手

本项目迭代日志见 [linux.do](https://linux.do/t/topic/1988118/4)。
