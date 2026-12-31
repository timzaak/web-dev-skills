# 产品需求文档（PRD）编写规范

约束 `.ai/prd/**/*.md`（草稿）与 `docs/prd/**/*.md`（正式）的统一内容边界：聚焦产品语义（做什么/为什么做），与技术实现解耦。需求来源边界见 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`；决策转写、追踪及旧决策迁移遵循 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（`Artifact Trace`）。

## 契约分层与语义原则

| 文档载体 | 唯一职责边界 |
|---|---|
| 用户故事 | 用户角色、行为动作与业务价值 |
| PRD | 范围、业务规则、现态约束与验收目标（仅保留当前有效语义；不写过去时/历史迁移；不记实现进度、完成比例或已完成/未完成清单） |
| HTML Preview | PRD 派生的低保真可视化审阅视图（独立工具按需生成，不替代 Markdown PRD，不引入新需求） |
| 技术设计 / 接口文档 | 通过 `/t-design` 独立产出实现架构与接口明细 |

- **语义覆写原则**：正式 PRD 为项目长期记忆，发布更新采用语义覆写而非历史追加——以当前产品语义重写过期段、删除失效段，不因历史存在而保留。
- **一致性检查边界**：PRD 一致性检查仅核验业务规则、访问控制语义、能力边界与验收目标，不要求 PRD 承载接口明细。

## 明确禁止项

草稿与正式 PRD 一律禁止写入：

- 具体接口端点明细（如 `GET /api/...`、`POST /api/...`）
- 请求参数表、响应字段表、HTTP 状态码矩阵
- 数据库建表、迁移脚本、DDL、索引设计
- 数据库表名、字段名、代码常量名、错误码枚举、webhook/事件类型完整清单（归设计/接口文档）
- 实现语言结构体、接口或代码片段（仅允许 `mermaid` 图表围栏）
- 足以替代技术设计或源码的底层实现细节
- 具体代码文件路径列表或索引（**例外**：`${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md` 定义的 `t-anchor` 注释属不渲染的机器验证元数据，草稿默认不带，发布后治理按需回填）
- 正式 PRD 内的 `.ai/` 临时路径，以及当前任务完成状态、实现进度、已完成/未完成清单、历史改造流水账

**确定性门禁**：`${T_TOOLS_ROOT}/scripts/check-prd-boundary.py` 机械扫描硬违规（端点、DDL、代码块、`.ai/` 路径）与复核项（进度词、历史词、行长软限）；`/t-prd-publish` 写入正式 PRD 后必须运行并通过。

## 章节允许与禁止边界

| 章节 | 允许内容 | 禁止内容 |
|---|---|---|
| API 相关 | 接口能力范围（查询/写入/回调）、需求明确涉及的访问控制/数据边界原则、版本与兼容性原则、设计/接口文档引用 | 具体端点（`GET /api/...`）、请求/响应字段表、逐条 HTTP 状态码、可替代接口文档的 schema 明细 |
| 前端/交互 | 页面入口、关键用户路径、体验约束（维度与基准见 `${T_TOOLS_ROOT}/guides/product/ux.md`）、权限可见性、影响业务语义的展示约束 | 组件拆分方案、视觉/布局/动效、具体框架/库/Hook/表单 schema、API 调用代码或数据映射策略 |

## HTML Preview 联动与流转

- **路径映射**：PRD 草稿 `.ai/prd/<domain>/<feature>.md` / 正式 PRD `docs/prd/<domain>/<feature>.md` → Preview `.ai/preview/<domain>/<feature>.html`（不入版本库，由独立预览工具按需生成）。
- **视图与技术契约**：遵循 `${T_TOOLS_ROOT}/protocols/prd-preview-contract.md` 与 `${T_TOOLS_ROOT}/protocols/html-show-contract.md`——前端入口聚焦 PRD 目标体验与关键状态，禁复刻代码库已有 UI（已有 UI 仅作入口/约束说明）；纯后端/无 UI 功能用流程图、状态图、调用场景或能力/验收矩阵表达，禁造伪 UI；允许外部样式/脚本/第三方图库，但须在可见区声明依赖来源、用途与打开/运行方式，辅助资源仅落 `.ai/preview/` 禁入目标源码；需用户裁决的产品问题须在生成 Preview 前收敛，可视化假设不得改写产品语义。
- **同步与发布流转**：
  1. `/t-prd` 生成/更新草稿 Preview 后立即打开供人类审阅，后续沟通围绕 Preview 展开；审阅中调整意图、流程、状态或验收目标时，必须同步更新 Markdown PRD 草稿、draft user story 与 HTML Preview。
  2. 草稿收敛后进入 `/t-design`。
  3. 实现、测试与 Demo 验收完成后，由 `/t-prd-publish` 综合草稿、既有正式 PRD/用户故事与实现后证据，语义覆写 `docs/prd` 与 `docs/user-stories`（修补缺失/过期/冲突）并通过 `check-prd-boundary.py` 门禁，随后删除对应 `.ai/prd` 与 `.ai/user-stories` 草稿。

## 最低结构要求

- **草稿 PRD**：生成或核查草稿时按 `${T_TOOLS_ROOT}/skills/t-prd/template.md` 检查章节，有用户可见面时含体验小节与体验成功信号。
- **正式 PRD**：发布或治理时按 `${T_TOOLS_ROOT}/protocols/prd-publish-contract.md`组织正文。
- **HTML Preview**：`Overview`、`Scope`、`Flow`、`States`、`Rules`、`Acceptance`、`Assumptions`。
