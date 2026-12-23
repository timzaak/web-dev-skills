# Dream Report Contract

## Modes

| 模式 | 写入边界 | 审计覆盖范围 |
| --- | --- | --- |
| `audit` | 仅写 `.ai/quality/dream-check-[YYYYMMDD-HHMMSS].md` | 上下文治理、结构组织、traceability、关键描述/实现一致性抽样、PRD 治理建议 |
| `deep` | 仅写 dream 报告 | `audit` + 项目模块级深度一致性 |
| `phase` | 仅写 dream 报告 | 指定阶段 PRD/用户故事与该阶段实现或 Demo 一致性；不覆盖上下文治理、结构组织及其他阶段 |

全模式严格只读：`t-dream` 禁止修改目标项目文档或代码，PRD 治理仅以报告建议输出。`--all` 默认执行索引级健康扫描，仅 `--all --deep` 或高风险模块进入深挖。

## Input Boundary

`t-dream` 及所有派发 subagent 仅读取已发布长期事实：`docs/`、目标项目代码与配置、测试与 Demo、README、AGENTS/CLAUDE 上下文入口、ADR 或架构说明。

目标项目 `.ai/` 为临时工作流目录，全模式禁止读取（`.ai/prd`、`.ai/user-stories`、`.ai/design`、`.ai/task`、`.ai/decision-log` 等草稿与过程产物不作审计对象或证据；唯一例外按 Modes 写入报告）：

- Glob、Grep 与 shell 检索一律排除 `.ai/`；命中 `.ai/` 路径直接丢弃。
- 候选问题的描述位置、实现证据与修复方向禁止指向 `.ai/`；验证期检出即剔除或改由 `docs/` 已发布源重新取证。
- 范围内 feature 在 `docs/` 缺失已发布 PRD 时，按“找不到 PRD”记 P1 并列出检索路径，禁止回退读取草稿。

## Phase Consistency

`--phase <phase>` 进入阶段一致性模式：依据 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 Phases 解析合法值，且须为目标项目真实交付端，否则停止并提示可选阶段。

仅启动该阶段对应一致性维度与“候选问题验证”，按 `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md` 的实现事实定位执行；对指定阶段全量核对，不扩至其他阶段，范围仍由 feature 或 `--all` 界定。

## Candidate Issue

参评问题沿用 `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md` 候选问题输出字段，在此基础上扩展：

- 修复方向可扩展：`整理文档结构|调整代码结构|调整测试结构`。
- 专项 agent 可增补 `权威上下文地图`、`结构地图`、`整理计划`、`模块评分` 等字段，禁止省略基础候选问题字段。
- 可选字段 `验证方式: 脚本|LLM|人工`：确定性脚本确认项（当前为 `${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md` `t-anchor` 的 `drifted`/`missing-file`）视为已完成验证且置信度计 `100`，免重复核验。
- **置信度门禁**：最终 `P0`/`P1` 必须经过验证且置信度 `>= 80`；`< 80` 仅归入“未能确认 / 观察项”，除非主线程二次验证后提升置信度。

## 提取类别与差异分级

描述声明提取、实现事实定位与差异分级统一遵循 `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md`。仅提取可被文件证据核验的声明；实现事实自项目 `AGENTS.md`、实际代码、配置、测试与运行日志定位，禁止按语言或固定目录猜测，各检查模块须回连本轮有效需求。

## Scoring

| 模式 | 总分 | 维度与权重 |
| --- | ---: | --- |
| `audit` | 100 | 上下文治理健康度 25 / 结构组织合理性 20 / Traceability 完整性 20 / 关键描述与实现事实一致性 25 / 证据链完整性 10 |
| `deep` | 100 | 上下文治理健康度 20 / 结构组织合理性 15 / Traceability 完整性 15 / 基础描述与实现事实一致性 25 / 模块深度一致性 25 |
| `phase` | 100 | 仅计指定阶段；按公共契约/能力 30%、状态/数据 25%、验证规则 20%、权限 15%、流程 10% 对适用维度归一化，输出实得与可复算公式 |

- **模块深度一致性内部权重**（`deep`）：公共契约与能力边界 30%、数据模型一致性 25%、验证规则一致性 20%、权限一致性 15%、业务逻辑一致性 10%。
- `audit` 实现一致性分仅对已抽样核验的关键声明负责，报告须明示抽样范围与未覆盖范围。
- `t-anchor` 校验结果（`${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md`）不新增评分维度与权重，仅作 Traceability、证据链与描述一致性的证据输入；`ok` 锚点支撑的声明免重复抽样核验。

## Report

`.ai/quality/dream-check-[YYYYMMDD-HHMMSS].md` 必填内容：

1. 执行摘要、范围、模式与总分；审计模式说明（`audit` / `phase` 含阶段名 / `deep`，及 `--all` 是否索引级扫描）。
2. 当前权威上下文地图、上下文治理问题、结构组织问题。
3. PRD 治理建议（如存在，遵循下节 PRD Governance Recommendations）。
4. Traceability 断链/错链/重复链/缺失证据；锚点验证结果（存在锚点时列 `ok`/`moved`/`drifted`/`missing-file` 统计与逐条明细；未执行须注“锚点校验未执行”及原因）。
5. 被核验的描述声明清单；实现一致性抽样范围、未覆盖范围与高风险模块选择依据。
6. 分项得分、扣分原因与可复算公式；深度模式下的模块评分表。
7. `P0`/`P1`/`P2`/`P3` 差异列表（含文档位置、实现证据、判断依据、置信度、修复方向）及未能确认/低置信度观察项。
8. subagent 执行矩阵（维度、状态、范围、问题数、是否参评）与下一步修复建议。

## PRD Governance Recommendations

`audit` 报告含 PRD 治理建议时必填：

- 目标权威 PRD 清单（按稳定能力命名）。
- 旧 PRD 合并、归档、重写或修正引用清单与映射表。
- 主要规则收敛点与冲突裁决依据；待产品确认问题。
- 建议锚点行（如适用）：权威 PRD 按实现事实可回填的 `t-anchor` 行（哈希由脚本 `print` 子命令生成）。
- 建议执行后验证清单（链接检查、索引覆盖、旧路径残留 grep、锚点校验）。

治理建议仅限只读报告输出；归档、删除、合并与改引须由用户确认后另行执行。
