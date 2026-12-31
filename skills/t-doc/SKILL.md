---
name: t-doc
description: Generate human-readable project documentation — tutorials, getting-started guides, architecture overviews, API references, deployment or onboarding docs — by scanning the codebase for real facts. Output prefers an existing docs-web site over docs/tutorials/. Use when the user asks to write project docs, tutorials, guides, onboarding material, or a module walkthrough. Not for PRDs, technical designs, or API schema generation.
argument-hint: "[项目或模块名]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
  - Agent
---

# 项目教程文档生成

基于代码库真实事实生成面向新人的工程教程（上手、架构、API、配置、部署）；不用于 PRD、技术设计、纯 API schema 生成或单段微改。

- 章节骨架：[references/doc-templates.md](${T_TOOLS_ROOT}/skills/t-doc/references/doc-templates.md)（起草前按章读取）
- 文风与自检：[references/humanizer.md](${T_TOOLS_ROOT}/skills/t-doc/references/humanizer.md)（上游 v5.0.2 逐字副本：模式清单、保留条件、编辑流程与覆盖范围报告）与 [references/writing-style.md](${T_TOOLS_ROOT}/skills/t-doc/references/writing-style.md)（中文清单、检测器残留信号、教程事实覆盖项与中文自检清单）
- AI 味验证门禁：[doc-ai-flavor-gate](${T_TOOLS_ROOT}/protocols/doc-ai-flavor-gate.md)（第 6 步读取）
- 分章派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

## 参数与目标位置

- 命令：`/t-doc [项目或模块名]`；名称必填，1–50 字符，仅允许 `[A-Za-z0-9_-]`；非法时终止并提示 `请提供合法的名称。例如：/t-doc my-project`。输出语言跟随用户输入，未指定默认中文。
- **目标位置判定**（后续扫描、查重、写入与验证统一采用同一目标）：
  1. 根目录存在 `docs-web/` → 优先集成进该站点，不写 `docs/tutorials/`。读取 `docs-web/README.md`、`package.json`、站点/内容源配置、路由与现有页面，确认真实内容目录、扩展名（`.md`/`.mdx`）、语言结构与导航（`meta.json`/sidebar/nav/索引页），禁止凭目录名硬编码。无法确认时列候选位置询问用户，禁静默回退 `docs/tutorials/`。
  2. 根目录不存在 `docs-web/` → 输出至 `docs/tutorials/`（默认 `index.md`、`getting-started.md`、`architecture.md`、`api-reference.md`、`configuration.md`、`deployment.md`，按项目实际裁剪，如无 API 层不写 `api-reference.md`，仅 `git push` 部署并入 `getting-started.md` 末尾）。
  3. `docs-web/` 下沿用站点层级、扩展名与元数据导航，不强制建 `tutorials/` 或 `index.md`；多语言站点仅生成用户指定语言，未指定时在大纲中明确拟生成语言。
- 写入时直接覆盖重写本次大纲对应的已有教程，缺失的页面新建。复用原路径和导航项，不重复添加，不删除大纲外的页面，不改动其他语言版本。

## 信息收集

| 来源 | 关注点 |
|---|---|
| `README.md` | 项目定位、技术栈、运行方式 |
| `package.json`、`Cargo.toml`、`pyproject.toml` | 依赖与版本 |
| `src/`、`app/`、`lib/` 入口 | 模块结构、路由、核心抽象 |
| `docs/`、`guides/`、`protocols/` | 现有文档与规范 |
| `docs-web/` 配置/内容/导航 | 内容源、格式、语言、路由、导航与验证命令 |
| `docker-compose.yml`、`Dockerfile` | 部署方式 |
| `.github/workflows/`、`.gitlab-ci.yml`、`Jenkinsfile` | CI/CD |
| `.env.example`、`config/` | 配置项 |
| 数据库 migration | 数据模型 |

- Glob 优先明确路径；使用 `**` 时用 `path` 限定范围，避开 `node_modules`、`vendor`、`.venv`。
- 扫描深度：`<30` 源文件全扫；`30–200` 先读入口与 README 建骨架再按模块深入；`>200` 按指定项目或模块从入口和关键依赖分模块扫描，仅在无法界定范围时询问。连入口文件都找不到时先询问再继续。

## 执行流程

1. **确定写入目标**：确定 `docs-web/` 实际内容源或 `docs/tutorials/`，定位对应的已有页面。
2. **扫描与摘要**：收集项目事实，向用户汇报一句话定位、关键模块与缺失信息。
3. **自动拟定大纲**：根据扫描结果确定章节、覆盖内容及目标语言，直接进入编写，无需等待用户确认。
4. **逐章编写**：推荐顺序 `index` → `getting-started` → `architecture` → `api-reference` → `configuration` → `deployment`（按大纲裁剪）。可按 `subagent-dispatch.md` 派发 subagent 分章编写，每个 subagent 必传：① 扫描所得项目上下文；② 本章目标、输出路径与待读源文件路径；③ `doc-templates.md` 对应骨架；④ `humanizer.md` 与 `writing-style.md` 风格与自检要求。
5. **文风修订与站点验证**：按 `humanizer.md` 编辑流程与 `writing-style.md` 自检清单修订，先清词汇句式，再处理其中「检测器残留信号」。修订仅动文风，禁增项目文件不存在的事实或删减仍成立主张；使用 `docs-web/` 时运行站点既有类型检查/构建命令，确认页面可生成且导航可达。
6. **AI 味双站验证**：按 `doc-ai-flavor-gate.md` 跑 `${T_TOOLS_ROOT}/scripts/detect-ai-flavor.py`（ZeroGPT + HF 中文检测器，双站免费免注册）。一致未过回第 5 步只改被标红句，两轮仍超标按契约报告并交付；分歧结果按契约提示不强制；站点不可达按契约降级并告知，禁静默跳过。朱雀为可选人工复核（`scripts/zhuque-detect.js`，需用户过验证码）。

## 写作约束

- 直接陈述，禁写“本文将”“让我们”、空洞总结、堆砌粗体标题/排比/口号/装饰 emoji。
- 命令、配置、请求/响应示例须取自实际代码或项目文件，可复制运行，禁伪代码与占位 API key。
- 架构说明须给出选型理由与取舍；仅在 Mermaid 明显降低理解成本时画图。
- 文件读取、修订边界与覆盖范围报告以 `humanizer.md` 为准；事实可验证边界以 `writing-style.md` 覆盖项加严；AI 味判定阈值与降级行为以 `doc-ai-flavor-gate.md` 为准。
