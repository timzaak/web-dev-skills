# HTML Preview 通用契约

PRD 专用规则见 `${T_TOOLS_ROOT}/protocols/prd-preview-contract.md`。

## File Location

Preview 属临时审阅产物，落盘 `.ai/preview/`（不入版控，每次运行重写）：

| 源文档类型 | 源路径 | Preview 路径 |
| --- | --- | --- |
| PRD 草稿 | `.ai/prd/<domain>/<feature>.md` | `.ai/preview/<domain>/<feature>.html`（发布后删） |
| 正式 PRD | `docs/prd/<domain>/<feature>.md` | `.ai/preview/<domain>/<feature>.html` |
| Decision Brief | `.ai/decision/<feature>.md` | `.ai/preview/decision/<feature>.html` |
| Tech Research | `.ai/tech-research/<feature>.md` | `.ai/preview/tech-research/<feature>.html` |
| Design | `.ai/design/<feature>.md` | `.ai/preview/design/<feature>.html` |
| Task | `.ai/task/<feature>/.../<name>.md` | `.ai/preview/task/<feature>/.../<name>.html` |
| 其他文档 | `<path>/<name>.md` | `.ai/preview/<name>.html` |

## Source of Truth

- Markdown 源文档是唯一真相源（SSOT）；HTML Preview 仅为其派生审阅视图，禁止引入源文档未声明的需求、规则或约束。
- 演示用示例数据必须显式标注“示例数据，不是接口契约”。
- 仅允许不改变来源语义的可视化假设且须显式标注；需用户裁决的问题禁止由 Preview 静默承载。

## Technology Constraints

不强制单文件/内联/零外部依赖，允许为提升可读性引入外部样式、脚本、图形库或构建工具，但须遵守：

- 主入口写 `.ai/preview/`；辅助文件写 `.ai/preview/` 下同名或同目录资源目录，禁止写入目标项目源码。
- 引入外部资源、npm 包、CDN、第三方图形库或构建工具时，必须在页面可见区域声明依赖来源、用途与打开/运行方式；需本地服务或构建时报告可复现命令。
- 禁止引用目标项目源码的应用组件作运行依赖（已有 UI 仅可作入口或约束说明，非复刻主体）。

### Visualization Dependencies

- 流程/状态/时序/简单 DAG 默认用 Mermaid（必须附 `.mermaid-fallback`）；数据图表用 ECharts；复杂交互网络图用 Cytoscape.js；仅三者不足时用 D3。
- 第三方图形须具可见依赖声明与 fallback。

## Review Workflow

`/t-html-show` 生成或更新 Preview 后默认不自动打开（规则见下 `Opening the Preview`）。闭环：生成/更新 Preview → 报告路径与打开命令 → 接收审阅反馈 → 同步更新 Preview 与源文档，直至确认。

## Opening the Preview

默认不自动打开，仅报告 `preview_path`、当前平台打开命令及必要依赖/构建/启动命令。仅当用户在对话中明确要求打开（如“打开预览”/“open it”）时执行（不解析额外 flag），并按「送达验证分级」报告 `open_result`；证据不足禁止宣称“已打开”。

### 送达验证分级

| `verification` | 适用条件 | 强制证据 | 允许宣称 |
| --- | --- | --- | --- |
| `verified-render` | 当前角色可调用 `chrome-devtools` 浏览器工具 | `new_page` 打开 `file://` 成功 + 截图 + console 无资源加载失败 | 已打开并确认渲染 |
| `verified-tab` | macOS 且无 MCP | `open-preview.py` 返回 `verification=verified-tab`（Chrome 激活且活动 tab URL 匹配 `file://`） | 已打开且 tab 置前 |
| `verified-command` | 其他环境兜底 | 打开命令退出码 `0` | 仅可称“已执行打开命令，可见性未确认” |

- `open_result`：`{status: opened | open-command-executed | failed, verification, command, evidence}`；`status=opened` 当且仅当 `verification` 为 `verified-tab` 或 `verified-render`。
- 执行前须核对当前角色实际可用工具（主会话 MCP 不代表 subagent 可用）；缺失时降级脚本并在 `evidence` 注明，禁止 Bash 伪装浏览器验证。
- `verified-render` 的 console 检查兼作最小渲染自检：Mermaid/CDN 加载失败须如实报告降级为 fallback，且打开的页面留给用户不得关闭。
- 打开失败保留已生成 Preview，如实报告命令与错误。子代理同受本节约束。

### 执行打开

1. **优先 `verified-render`**：具 `chrome-devtools` 工具时依次 `new_page`（`file://<绝对路径>`）、`take_screenshot`、`list_console_messages`。
2. **脚本兜底**：运行 `python ${T_TOOLS_ROOT}/scripts/open-preview.py <preview-path> --json`（收编三平台；macOS 读回 tab URL 失败自动降级 `verified-command`）。
3. **需服务/构建的 Preview**：按声明命令启动并确认 HTTP 状态码 `< 400` 后再宣称“已启动”并打开。

人类手动打开命令：macOS `open "<path>"`；Windows（Git Bash）`cmd.exe //c start "" "<path>"`；Linux `xdg-open "<path>"`。

## Content Model

Preview 为面向快速决策的解释视图，非 Markdown 原文复写；首屏须即刻回答“是什么、核心结论/变化/阻塞是什么、优先审阅哪里”。

**三层信息架构**：
- **Overview first**：首屏含一句话结论、来源路径、文档类型、主视觉与 ≤4 个注意项。
- **Zoom/filter**：主体按文档类型外化关系、变化、依赖、风险或状态，禁止按原文标题流水账搬运。
- **Details on demand**：长表、步骤、证据、文件清单与细则折叠进 `<details>` 或次级区。

**按审阅任务分治首屏**：
- **Decision / Tech Research**：结论先行（结论、置信度、致命假设、风险）。
- **Task**：首屏三段态势锚点（Current Progress 当前 phase/slot 进度 + Blocking 阻塞门禁 + Next Action 下一步命令）。
- **PRD**：禁止结论先行加折叠细节；强视觉层级显式展开，边界态、异常态、权限覆盖上提至注意项且禁折叠。
- **Design / Generic**：首屏给主变化或核心答案，细节折叠。

**必填元素**：文档标题与来源路径、一句话结论/目标、主视觉区（`data-doc-section="PrimaryVisual"`，承载关系/流转/比较/进度/结构，`insight`/`signal`/`card`/普通段落不计主视觉）、注意项区（`data-doc-section="Attention"`，无则写“无”）、外部依赖与运行声明（如有）、示例数据声明（如有）、可视化假设/验证风险（如有，禁含待用户回答项）。

### 首屏一眼可读（status at a glance）

首屏不滚动即抓取最高优事实：
- **结论先行型**（`decision`/`tech-research`/`design`/`generic`）：hero 结论标题须为单从句（建议 ≤40 汉字 / 80 字符），`check_hero_brevity` 校验 `.insight` 首个标题长度。
- **执行/恢复型**（`task`）：首屏以三锚点替代单一结论——`data-sa="current"`（当前 phase/slot 进度）、`data-sa="blocking"`（阻塞门禁）、`data-sa="next"`（下一步命令）；`check_task_situational_awareness` 校验三锚点齐备且不在 `<details>` 内。

### 决策关键内容必须可见

kill criteria、阻塞门禁、边界态等决定结论的要素禁止仅折叠于 `<details>` 内。`check_critical_content_visible` 按 `doc type` 校验：PRD（异常/空态/权限）、Decision（杀死/致命/不可逆）、Task（阻塞/门禁）；仅全文只存在于 `<details>` 内判违规（有可见副本放行）。禁止流水账、连续卡片或无主视觉的表格堆叠。

## Expression Library

`.card` 仅用于无法归类的局部说明；连续 3 个以上 card 判不合格。主视觉按语义选型：

| 表达形态 | 适用语义 | 推荐结构 |
| --- | --- | --- |
| Flow graph | 步骤、调用链、审批链、数据流 | `.flow-graph` + `.flow-node` + `.flow-edge` |
| State graph | 状态、触发条件、合法/非法迁移 | `.state-graph` + `.state-node` + `.transition` |
| Execution sequence / Pipeline | task item 顺序、阶段推进、阻塞关系 | `.pipeline` + `.node-row` 或 `.sequence-grid` |
| Inline SVG graph | 复杂连线、分支、汇聚、环路 | `<svg class="svg-graph">` + `<g>` + `<path>` + `<text>` |
| Mermaid graph | 流程、状态、时序、类图等标准图 | Mermaid fenced source 或 runtime |
| D3 / ECharts graph | 复杂关系、布局、数据驱动图 | 外部脚本/本地依赖（须声明依赖与运行方式） |
| Timeline | 决策过程、版本演进、交付节奏 | `.timeline` + `.timeline-item` |
| Swimlane | 角色协作、系统边界、跨端流程 | `.swimlane` + `.lane-track` |
| Matrix | 能力边界、验收覆盖、方案比较 | `<table class="matrix">` |
| Heatmap | 风险、影响范围、覆盖强弱 | `.heatmap`（按位置与等级排序） |
| Funnel / Pipeline | 转化、处理阶段、排队与释放 | `.pipeline` + `.pipeline-stage` |
| Radial / Hub map | 中心能力与周边调用方/约束 | `.hub-map` + `.hub` + `.spoke` |
| Interactive preview | 有用户入口的前端目标体验 | 原生 HTML 控件 + `[data-panel]` |

- **选型优先级**：有向关系 → flow/state/DAG/swimlane/pipeline（连线复杂用 inline SVG/Mermaid/D3/ECharts）；集合比较 → matrix/heatmap/option comparison；时序 → timeline；中心辐射 → hub map。节点须带内联标签/状态/简短解释，禁止仅靠色块、连线或图例表义。
- **最低门槛**：Decision / Tech Research / Design / Task / Generic 至少包含一个 graph、matrix、timeline、swimlane、pipeline、hub map、heatmap、inline SVG 或等价第三方图。

## Visual Encoding Rules

- **位置与层级**：最高优信息置首屏顶部/左上；仅结论、阻塞、主变化允许放大；可折叠细节不挤占首屏。
- **唯一突出（Von Restorff）**：多状态信号并列时，有且仅有一个最高优信号标注 `data-rank="dominant"` 并放大；`check_attention_dominance` 校验 Attention 区 bad/warn `>= 2` 时存在且仅存在一个 `dominant`。
- **颜色语义与冗余（WCAG 1.4.1）**：颜色仅表达状态不做装饰（红=阻塞/高风险、黄=验证动作、绿=已满足、灰=背景）；状态色禁止作唯一编码，须在元素文本内联文字标签或图标（如 `✓`/`⚠`/`✗`），禁止仅靠 CSS `::before` 注入。
- **对比度（WCAG 1.4.3 AA）**：正文与背景对比度 `>= 4.5:1`，`check_contrast` 校验 `:root` 调色板正文/次要正文配对。
- **视觉编码通道与空间邻近**：量级判断（风险、优先级、进度）必须用位置或长度编码，色相与面积仅作状态/辅助语义；标签紧贴对象内联标注，避免分离图例；同 phase/slot/模块/风险/验收域归入共同视觉分组；连线仅表达依赖/迁移/调用/流转/handoff，不做装饰。

## Document Profiles

`skills/t-html-show/references/preview-template.html` 为「重点（PrimaryVisual）/ 结构（Map）/ 细节（Details）」3-block 组件库（PRD 走 `prd-preview-contract.md` 固定结构，不套用 3-block）。下表推荐 section 在结构区及下级以对应组件（`change-map`/`dag`/`lane`/`matrix`/`signal`/`details`）表达，不强求逐字标题；源文档缺失的占位 section 删除或写“无”，禁止编造：

| 文档类型 | 核心审阅问题 | 首屏主视觉 | 推荐内容块 |
| --- | --- | --- | --- |
| `prd` | 意图、范围、规则、验收是否正确 | 用户路径/业务状态 + 上提禁折叠完整性要点 | `Overview`、`Scope`、`Flow`、`States`、`Rules`、`Acceptance`、`Assumptions` |
| `decision` | 是否值得做、边界与杀死条件 | 决策地图 | `Decision`、`Confidence`、`Scope Direction`、`Kill Criteria`、`D0/D1 Decisions`、`Open Questions`、`Handoff` |
| `tech-research` | 路线可行性、差距与风险 | 可行性地图 | `Feasibility`、`Gap Matrix`、`Option Comparison`、`Risks`、`Handoff` |
| `design` | 结构变化、影响面与风险 | 结构变化地图 | `Intent`、`Traceability`、`Architecture Change`、`Interface & Data Impact`、`Module Impact`、`Risks`、`Test Strategy`、`File Impact`、`Handoff` |
| `task` | 执行、恢复与阻塞门禁 | 执行地图（Current + Blocking + Next） | `Execution Overview`、`Phase & Slot Map`、`Item Sequence`、`Blocking Gates`、`Validation Plan`、`Resume Points`、`Handoff` |
| `generic` | 核心内容与答案 | answer board 或文档导读 | 按 Markdown 大纲自适应 |

## Determinism Rules

- 页面 `<title>`：`[文档名称] Preview`；顶部 summary 展示元数据与一句话目标；样式保持中性、低保真、易读（不追求目标项目视觉还原）。
- `<html data-doc-type="prd|decision|design|tech-research|task|generic">`。
- **双命名空间隔离**：PRD 使用 `data-prd-source`/`data-prd-section`（见 `prd-preview-contract.md`）；其余类型使用 `data-doc-source`/`data-doc-section`，机械检查按各自 marker 校验。
- 语义锚点：task 三锚点 `data-sa="current|blocking|next"`；Attention 唯一主信号 `data-rank="dominant"`。

## Check Scope

确定性机械检查脚本：`${T_TOOLS_ROOT}/scripts/check-html-show.py`（PRD 专用项见 `${T_TOOLS_ROOT}/protocols/prd-preview-contract.md`）：

- Preview 文件与主入口存在性；外部资源/CDN/npm/构建依赖声明（来源、用途、打开/运行方式）完备性；来源文档路径存在性。
- 禁止内容：无接口端点清单、请求/响应 schema、数据库设计或代码类型定义。
- 视觉与可访问性门禁：颜色冗余（WCAG 1.4.1 内联文本/图标）、对比度（WCAG 1.4.3 AA `>= 4.5:1`）、首屏一眼可读（hero 标题长度 / task 三锚点齐备且未折叠）、主视觉非 card 化（非 PRD 具真实图形表达且无连续/主导 card）、孤立信号（Von Restorff 唯一 `dominant`）、决策关键内容未仅藏于 `<details>`。

**违规分级**：引入源文档未声明规则/约束 → `P1`；混入端点/schema/建表/迁移/类型定义 → `P0`；使用外部依赖未声明来源/用途/打开运行方式 → `P1`。
