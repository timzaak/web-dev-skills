---
name: t-how
description: Interactive guide that teaches how to use the t-tools workflow suite. Explains the PRD/Tech Research -> Design -> t-run -> Demo -> Release workflow, maps the user's goal or question to the right /t-tool t-* entry command, and shows preconditions and next steps. Use when the user types "/t-tool t-how" or asks how t-tools works, which command fits a goal, or how stages connect. Teaching only; never executes stages or writes target-project files.
argument-hint: "[主题或问题]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
---

# t-tools 使用向导

交互式讲解与命令路由；仅讲解和指路，禁执行任何 `t-*` 阶段、禁读写目标项目文件、禁代做检查或初始化。

- 命令：`/t-how [主题或问题]`；主题省略时展示主链路与常见场景，用 `AskUserQuestion` 供选（选项取自场景路由表）或接受自由描述。输出语言跟随用户输入。
- 阶段定义：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`（讲解 `--phase <phase>` 取值与启用条件时读 Phases 节，仅展示相关阶段）
- 架构、模板与多工具接入参考：`${T_TOOLS_ROOT}/human/structure.md`、`${T_TOOLS_ROOT}/templates/index.md`、`${T_TOOLS_ROOT}/human/use-in-other-agents.md`

## 主链路

```text
t-prd / t-tech-research（无固定顺序，进设计前收敛）
-> t-design -> t-run（实现）
-> 按需体验、调整并定稿 -> t-run（Demo，按需）-> t-web-demo-* -> t-prd-publish -> t-push -> t-pr -> t-release
```

`t-prd-check`、`t-design-check`、`t-task-check` 为可选质量检查，`t-task-check` 检查已有阶段计划；阶段启用与顺序以 `task-phase-execution.md` 为准。

## 场景路由

按目标匹配下表给出命令、关键前置与下一步；多场景命中时全列供用户确认顺序。

| 用户目标 | 入口命令 | 说明 / 下一步 |
|---|---|---|
| 需求模糊、缺专业术语 | `/t-tool t-reframe [描述]` | 映射到领域术语与相邻领域概念，重写清晰问题 |
| 任务执行前想做得更深 | `/t-tool t-sharpen [任务]` | 挖掘最原始材料、专家方法与独立验证，重写 prompt |
| 技术可行性/依赖/成本不明 | `/t-tool t-tech-research <feature>` | 改变产品语义时回 `t-prd` 更新 |
| 写/更新 PRD 草稿 | `/t-tool t-prd <feature>` | 仅写 `.ai/prd` 候选草稿；含体验需求补齐与独立体验复核 |
| 已验收需求转正 | `/t-tool t-prd-publish <feature>` | 长期事实合并回 `docs/` |
| 技术设计 | `/t-tool t-design <feature>` | 主文档 + 真实模块设计，契约源唯一 |
| 实现 + 测试 | `/t-tool t-run <feature> --phase <phase>` | 合并规划与执行；`--phase` 必填，单次一阶段 |
| Web Demo / E2E | `/t-tool t-web-demo-run <file>` 或 `/t-tool t-web-demo-run-all` | 后续 `/t-tool t-web-demo-accept <role>` |
| 提交推送 | `/t-tool t-review`、`/t-tool t-simplify` → `/t-tool t-push` | review 只报告，缺陷先修；清理多余注释并跑项目实际 CI 后推送 |
| 创建与合并 PR | `/t-tool t-pr [--base <branch>]` | 创建/复用 PR、监听 CI、评估 Codex/CodeRabbit 等意见、合并并切回 `main` 删旧分支 |
| 扫描依赖 CVE | `/t-tool t-security-deps [<target>]` | 容器化 Trivy 扫描并出修复方案；只报告不升级，升级后复跑 |
| 发版 | `/t-tool t-release [版本号]` | semver 不带 `v`，git tag 带 `v`；发布后起草英文 release notes，先确认再更新 |
| 当前项目建/改 skill | `/t-tool t-skill [名称或能力描述]` | 默认落位 `.agents/skills/`（可另指定）；已规划 skill 交付物走 `t-run` |
| t-tools 源仓库建/改 skill | `/t-tool t-skill [名称或能力描述]` | 源码工作树内自动按源规范写 `skills/` |
| 写项目教程/文档 | `/t-tool t-doc [名称]` | 不用于 PRD 与技术设计 |
| 审计上下文/结构漂移 | `/t-tool t-dream [feature]` | 只读；报告可含 PRD 治理建议，不执行写入 |
| 阶段收口一致性 | `/t-tool t-dream [feature] --phase <phase>` | 核对指定阶段实现/Demo 与 PRD/故事一致性 |
| Figma 还原 | `/t-tool t-figma-assets` → `/t-tool t-figma-impl` | 素材未就绪可先 impl，交付前补 assets 并绑定 |
| 已有项目接入 | `/t-tool t-init [--web-demo]` | 记真实运行入口，写 `.agents/t-tools.json`（声明 `supported_phases`、映射与覆写/追加）与 `.agents/t-tools-source.json`（不复制正文、不写项目级 dispatcher），可选建 Web Demo |
| 导出领域角色/工程模板 | `python scripts/export-template.py list` 后显式 export | 读 `templates/index.md` 区分通用主链路与独立领域模板；本向导只讲解 |
| 项目改进回灌领域模板 | `/t-tool t-harvest <项目路径>...` | 只读采证→提案→用户确认→写 `templates/project-profiles/<id>/files` 并导出验证 |

表外辅助命令（如 `t-html-show`）：用 Glob 列出 `${T_TOOLS_ROOT}/skills/`，读对应 `SKILL.md` 开头确认职责后讲解。

## 讲解与失败处理

- **讲解策略**：先给最短路径（1–3 条命令），按需展开细节；随命令说明前置条件（`docs/`、`.ai/`、context7/Figma MCP、`--device` 等）但不代查代建。架构协同读 `human/structure.md`；领域模板读 `templates/index.md`（按交付模块分别选用本地资源）；完整示例指向仓库 README「快速上手」；多工具统一以 `/t-tool <skill-name>` 触发，接入见 `human/use-in-other-agents.md`。
- **匹配失败**：列路由表目标列供选或请用户重述；命令不存在时 Glob 列出实际可用 skill 纠正；用户要求直接开工时重申只讲解并给出待执行命令由其触发。
