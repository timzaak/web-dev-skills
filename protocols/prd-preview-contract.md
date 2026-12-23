# PRD HTML Preview Contract

通用规则见 `${T_TOOLS_ROOT}/protocols/html-show-contract.md`。本协议定义 PRD 可视化审阅视图的存储边界、SSOT 约束、信息架构与门禁分级。

## File Location

| 产物类型 | 路径模式 | 版本控制 |
| --- | --- | --- |
| PRD 草稿 | `.ai/prd/<domain>/<feature>.md` | 临时，不入库 |
| 正式 PRD | `docs/prd/<domain>/<feature>.md` | 正式入库 |
| HTML Preview | `.ai/preview/<domain>/<feature>.html` | 临时验证产物，不入库 |

## Source of Truth

- **SSOT 层级**：`.ai/prd` 为临时候选产品语义契约（供草稿审阅、设计、任务、实现、验收使用，同步至正式 PRD 后删除）；`docs/prd` 为已发布正式产品语义契约。
- **派生边界**：HTML Preview 为 Markdown PRD 派生的可视化审阅视图与人机协作界面，严禁引入 PRD 未声明的新需求、权限规则、业务规则或验收目标。
- **双向同步**：人类基于 Preview 提出的修改必须同步更新 HTML Preview 与 Markdown PRD，不得单侧漂移。
- **显式标注**：演示用示例数据必须显式标注“示例数据，不是接口契约”；不改变产品语义的交互可视化假设必须显式标注；需用户裁决的缺口须在生成前按 Decision Exposure Gate 闭合。

## Technology Constraints

不强制单文件、内联 CSS/JS 或无 npm/CDN/构建工具；允许为提升可审阅性引入外部样式、脚本、构建工具、npm 包、CDN 或第三方图形库，须满足以下边界：

- 主入口固定写入 `.ai/preview/<domain>/<feature>.html`。
- 引入外部依赖时，必须在 Preview 可见区域声明依赖来源、用途与打开/运行方式。
- 辅助产物仅允许写入 `.ai/preview/` 下与主 HTML 同名或同目录的资源目录，禁止写入目标项目源码。
- 禁止引用目标项目源码中的应用组件作为运行依赖；已有代码 UI 仅作入口或约束说明，不得作为主体复刻。

## Review Workflow

`/t-html-show` 对 PRD 源文档生成或更新 Preview，默认不自动打开；可选打开规则与命令见 `html-show-contract.md` 的 `Opening the Preview`，审阅流程遵循其 `Review Workflow`。

## Content Model

Preview 融合“可视化 PRD 阅读器”与“低保真交互原型”，服务**完整性审查**（核验产品意图、范围、规则、验收无遗漏，区别于 Decision/Research 判断类与 Task 执行类）：

- **信息架构不变量**：禁“结论先行”、禁折叠核对要素进 `<details>`；采用强视觉层级（layer-cake 扫描：各固定 section 独立标题区块，避免无标题长文诱发 F-pattern 漏读）。
- **关键态强制可见**：边界态、异常态、空态、错误态、权限可见性必须置于可见区且禁止折叠。`check_critical_content_visible`（doc type = `prd`）校验「异常/空态/错误/失败/权限/边界/禁用」关键词不得仅存在于 `<details>` 内（违反记 P1）。
- **必含要素**：功能名、优先级、来源 PRD 路径、一句话目标、需求背景/目标能力概述、In Scope / Out of Scope、关键业务规则、主要用户路径/业务流程、业务状态/异常/空态/权限可见性、验收目标摘要、示例数据声明（使用时）、可视化假设或验证风险（如有；不得含待用户回答问题）。
- **前端/交互形态**：须含页面入口、PRD 定义的关键页面/区域低保真示意、可点击/可切换核心交互状态，以及成功/失败/空态/加载态/禁用态中的关键状态；已有代码 UI 仅作入口或约束说明，不复刻主体。
- **纯后端/无 UI 形态**：禁止生成伪 UI 或无意义数据页；使用流程图、状态图、调用方场景、能力边界矩阵或验收矩阵表达（可用 HTML/CSS、内联 SVG、Mermaid、D3、ECharts 等，外部依赖须声明来源/用途/打开运行方式）。

## Determinism Rules

- 页面标题固定为 `<feature> PRD Preview`。
- 顶部 summary 区展示元数据与一句话目标。
- 主体固定七区块：`Overview`、`Scope`、`Flow`、`States`、`Rules`、`Acceptance`、`Assumptions`。
- 页面元素使用语义化 `data-prd-*` 属性标记来源（如 `data-prd-source`、`data-prd-section`）。
- 视觉保持中性、低保真、易读，不追求目标项目视觉还原。

## Check Scope

检查目标为**可审阅性与一致性**（非视觉美观）；机械校验入口：`${T_TOOLS_ROOT}/scripts/check-html-show.py --type prd`。

- **必检项**：路径为 `.ai/preview/<domain>/<feature>.html`；外部依赖已声明来源/用途/打开运行方式；含来源 PRD 路径与全部 7 个固定区域；边界态/异常态/权限未折叠进 `<details>`；出现示例数据时含声明；前端聚焦目标体验与关键状态而非复刻已有实现；无 PRD 未声明的新业务规则/权限规则/验收目标；与 Markdown PRD 的目标、范围、流程、业务状态、规则、验收目标一致；无接口端点清单、请求响应 schema、数据库设计或代码类型定义。

| 严重度 | 违规条件 |
| --- | --- |
| P0 | 混入接口端点、请求响应 schema、建表、迁移、代码类型定义等禁止内容 |
| P1 | 引入 PRD 未声明的新业务规则、权限规则或验收目标；使用外部依赖未声明来源、用途或打开/运行方式；边界态/异常态/权限等完整性要点被折叠进 `<details>`（`check_critical_content_visible`） |
| P2 | 缺少必要审阅区域或来源 PRD 路径 |
