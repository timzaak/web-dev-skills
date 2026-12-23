# PRD 治理建议（`t-dream` 报告输出）

`t-dream` audit 产出 PRD 治理建议时读取。目标：使 `docs/prd/**` 收敛为当前权威需求源（合并重复文档、归档/删除过期迭代记录、修复索引与引用）。本指南仅用于生成报告建议，`t-dream` 零写入；建议结构与只读输入边界（仅读 `docs/` 已发布源，禁读 `.ai/` 草稿）遵循 `${T_TOOLS_ROOT}/protocols/dream-report-contract.md` 的 `PRD Governance Recommendations` 与 `Input Boundary`。

## 治理原则

- **全局先读**：通读目标目录全部 PRD、`docs/prd/00-index.md`、总览/领域模型、关联已发布用户故事及直接相关实现事实。
- **稳定能力命名**：合并按领域稳定能力命名（如 `document` → `lifecycle`/`ingestion`/`retrieval-and-citations`；`infrastructure` → `storage`/`model-providers`/`observability`/`auth`）。
- **现态规则提纯**：权威 PRD 仅留当前规则（用户价值、范围、业务规则、状态、用户可见 API 约束、验收目标、参考资料）；清除/压缩过程流水账（技术迁移、依赖升级、旧实现替换、已落地临时方案、代码文件清单、建表细节）。代码现状仅校事实，规则仍以产品语义表达。
- **冲突裁决与处置**：冲突按「更具体 / 更新 / 已实现 / 索引标权威」优先级裁决，新 PRD 仅留裁决结果。旧文档默认建议归档并标非权威；仅获用户显式授权时建议删除。同步维护 `00-index.md`、总览、领域模型、关联 PRD 及用户故事引用可达。

## 合并判定矩阵

| 建议合并 | 建议保留独立 |
|---|---|
| 同一对象多轮迭代 PRD（如 xlsx 导入、Markdown 上传、`page_id` 统一均归入文档摄入） | 独立安全边界且跨多类 API（如 API Token 鉴权） |
| 主体为“旧→新迁移”且当前代码已落地 | 独立对外集成契约（如嵌入式 Widget） |
| 重复定义状态机、ID 语义、metadata 字段、provider 配置或存储边界 | 独立用户可见体验域（如聊天 UI、多轮记忆） |
| 标题为一次性项目/方案名 | 尚未稳定的候选方案（应归 `.ai/future/**`，非正式 PRD） |

## 建议产出流程

1. **盘点范围**：列目标目录 PRD 文件、体积、标题与状态；grep 重复/过期信号（`row_index`、`indexed`、`仅支持 xlsx`、旧 provider/存储名、`当前`、`迁移`、`实现`、`替换`）；区分现态权威规则、历史背景与过程记录。
2. **设计合并映射**：每能力域收敛为 2–5 份权威 PRD，保留边界清晰的独立安全/集成 PRD；每份旧 PRD 映射到「新 PRD / 归档 / 授权删除」之一，输出映射表，未决产品冲突单列决策项。
3. **拟定权威 PRD 骨架**：标题/状态/创建时间/优先级/权威范围；相关用户故事表（仅 ID/标题/影响）；范围界定（In/Out）；现态业务规则与状态；API/前端用户可见约束；验收目标；参考资料（旧术语历史最多留一句非权威说明）。有实现支撑的关键规则建议在治理执行时按 `${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md` 回填 `t-anchor`（哈希由脚本 `print` 子命令生成），供 `t-dream` 机械检漂移。
4. **旧 PRD 处置**：默认移入 `docs/prd/archive/...` 且顶部标注“不再作为权威需求源”；仅获明确授权才建议删除；均须从正式索引移除旧入口。
5. **引用修正清单**：`docs/prd/00-index.md` 仅列正式权威 PRD（保留 archive 时分区标注非权威）；列举 `01-product-overview.md`、`02-domain-model.md`、关联 chat/integration/core PRD 及旧文件参考（如 `api-token-auth.md`）待改项；grep 确认无旧文件名/路径/术语以权威规则残留。
6. **执行后验证清单**：
   - 链接检查：`python scripts/check-markdown-links.py`
   - 索引覆盖：全部 `docs/prd/**/*.md` 入 `docs/prd/00-index.md`（索引策略排除的 archive 除外）
   - 残留检索：grep 确认旧路径、已删文件与过期规则零死引用
   - 锚点校验（回填时）：`python scripts/check-doc-anchors.py verify docs/prd/**/*.md --project-root .`，全部 `ok` 或 `moved` 通过
