# Dream Report Contract

## Modes

| 模式 | 写入边界 | 覆盖范围 |
| --- | --- | --- |
| `audit` | 只写 `.ai/quality/dream-check-[YYYYMMDD-HHMMSS].md` | 上下文治理、结构组织、traceability、关键描述/实现一致性抽样、PRD 治理建议 |
| `deep` | 只写 dream 报告 | audit + 后端模块级深度一致性 |
| `phase` | 只写 dream 报告 | 指定阶段的 PRD / 用户故事与该阶段实现或 Demo 的一致性；不覆盖上下文治理、结构组织、其他阶段 |

所有模式均只读；`t-dream` 不修改目标项目文档或代码，PRD 治理内容只作为报告建议输出。

`--all` 默认先做索引级健康扫描；只有 `--all --deep` 或高风险模块才进入深挖。

## Input Boundary

`t-dream` 与它派发的所有 subagent 只读取已发布的长期事实：`docs/`、目标项目代码与配置、测试与 Demo、README、AGENTS/CLAUDE 类上下文入口、ADR 或架构说明。

目标项目 `.ai/` 是临时工作流目录，任何模式都不读取其内容：`.ai/prd`、`.ai/user-stories`、`.ai/design`、`.ai/task`、`.ai/decision-log` 等草稿与过程产物不作为审计对象，也不作为证据。唯一例外是按 Modes 写入报告。

- Glob、Grep 和 shell 检索一律排除 `.ai/`；结果中出现的 `.ai/` 路径直接忽略。
- 候选问题的描述位置、实现证据和修复方向不得指向 `.ai/`；验证时发现即剔除，或改用 `docs/` 已发布来源重新取证。
- 范围内 feature 在 `docs/` 中没有已发布 PRD 时，按“找不到 PRD”处理：记录 P1 并列出检索路径，不回退读取草稿。未发布需求不属于 `t-dream` 的审计对象。

## Phase Consistency

`--phase <phase>` 进入阶段一致性模式；解析时读取 `${CLAUDE_PLUGIN_ROOT}/protocols/task-phase-execution.md` 的 Phases 获取支持值，且阶段必须是目标项目真实存在的交付端，否则停止并按该节提示可选阶段。

阶段一致性模式只启动该阶段对应的一致性维度和"候选问题验证"。各交付端的一致性对象与证据定位按 `${CLAUDE_PLUGIN_ROOT}/protocols/prd-code-consistency.md` 的实现事实定位表执行；`backend` 阶段按模块调用 `backend-consistency` 深度检查。

补充规则：

- 阶段一致性模式对该阶段做全量核对，不采用 audit 的抽样策略。
- backend 之外的阶段没有专项深度 agent；`--deep` 不扩大其范围。
- 阶段范围仍由 `[feature]` 或 `--all` 确定，与阶段参数正交。

## Candidate Issue

所有参与评分的问题必须使用 `${CLAUDE_PLUGIN_ROOT}/protocols/prd-code-consistency.md` 的候选问题输出字段。在本契约基础上：

- 修复方向可扩展 `整理文档结构|调整代码结构|调整测试结构`。
- 专项 agent 可以增加 `权威上下文地图`、`结构地图`、`整理计划`、`模块评分` 等字段，但不得省略候选问题字段。

候选问题可增加可选字段 `验证方式: 脚本|LLM|人工`。脚本验证指经确定性脚本确认的问题，当前为 `t-anchor` 锚点校验的 `drifted` / `missing-file`（契约见 `${CLAUDE_PLUGIN_ROOT}/protocols/doc-anchor-contract.md`）；验证方式为脚本的问题视为已完成验证，置信度计 100，不再重复读取核验。

最终 P0/P1 必须经过验证，且置信度不低于 80。低于 80 的发现只能进入“未能确认 / 观察项”，除非主线程二次验证后提高置信度。

## 提取类别与差异分级

描述声明提取、实现事实定位和差异分级统一按 `${CLAUDE_PLUGIN_ROOT}/protocols/prd-code-consistency.md` 执行；该契约按交付端组织的一致性对象与证据定位即本文件各一致性维度的检查来源。

后端模块深度检查（`--deep` / `--phase backend` 调用 `backend-consistency`）的输入规则：

- 必须能在 `docs/prd/**/*.md` 中定位与 `[module]` 对应的 PRD。
- 目标仓库中与 `[module]` 对应的后端领域实现目录必须能被定位；若未采用固定布局，基于仓库真实结构搜索模块代码。
- HTTP/接口实现目录若不存在，记录为信息项，不直接判失败。

## Scoring

默认 `audit` 总分 100：

- 上下文治理健康度：25
- 结构组织合理性：20
- Traceability 完整性：20
- 关键描述与实现事实一致性：25
- 证据链完整性：10

`deep` 总分 100：

- 上下文治理健康度：20
- 结构组织合理性：15
- Traceability 完整性：15
- 基础描述与实现事实一致性：25
- 后端深度一致性：25

后端深度一致性内部权重：

- API 能力边界：30%
- 数据模型一致性：25%
- 验证规则一致性：20%
- 权限一致性：15%
- 业务逻辑一致性：10%

`phase` 模式总分 100，只计算指定阶段的一致性，并在报告中标注未覆盖阶段。backend 阶段的模块评分按"后端深度一致性"内部权重合并；其余阶段由该阶段维度验证后的问题分级推导，公式必须可复算并写入报告。

默认 audit 的实现一致性分只对已抽样核验的关键声明负责；报告必须列出抽样范围和未覆盖范围。

`t-anchor` 锚点校验结果（`${CLAUDE_PLUGIN_ROOT}/protocols/doc-anchor-contract.md`）不新增评分维度和权重，只作为 Traceability 完整性、证据链完整性和描述一致性的证据输入；`ok` 锚点支撑的声明可免于重复抽样核验。

## Report

`.ai/quality/dream-check-[YYYYMMDD-HHMMSS].md` 必须包含：

- 执行摘要、范围、模式和总分。
- 审计模式说明：`audit` / `phase`（含阶段名）/ `deep`，以及 `--all` 是否只做索引级扫描。
- 当前权威上下文地图。
- 上下文治理问题。
- PRD 治理建议（如存在）：结构遵循 PRD Governance Recommendations。
- 结构组织问题。
- Traceability 断链、错链、重复链和缺失证据。
- 锚点验证结果（范围内已发布文档存在锚点时）：ok / moved / drifted / missing-file 统计与逐条明细；未执行校验时注明"锚点校验未执行"及原因。
- 被核验的描述声明清单。
- 实现一致性抽样范围、未覆盖范围和高风险模块选择依据。
- 分项得分、扣分原因和可复算公式。
- P0 / P1 / P2 / P3 差异列表。
- 未能确认 / 低置信度观察项。
- 每条差异的文档位置、实现证据、判断依据、置信度和修复方向。
- 深度模式下的模块评分表。
- subagent 执行矩阵：维度、状态、范围、问题数量、是否参与总分。
- 下一步修复建议。

## PRD Governance Recommendations

audit 报告中的 PRD 治理建议（如存在）必须包含：

- 目标权威 PRD 列表，按稳定能力命名。
- 建议合并、归档、重写或修正引用的旧 PRD 清单和映射表。
- 主要规则收敛点和冲突裁决依据。
- 需要产品确认的问题。
- 建议锚点行（如适用）：权威 PRD 按实现事实可回填的 `t-anchor` 锚点行，哈希由脚本 `print` 子命令生成。
- 建议执行后应运行的验证清单（链接检查、索引覆盖、旧路径残留 grep、锚点校验）。

建议只是报告内容；`t-dream` 不执行任何 PRD 写入，归档、删除、合并、改引用由用户确认后另行执行。
