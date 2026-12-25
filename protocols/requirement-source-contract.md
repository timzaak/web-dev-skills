# Requirement Source Contract

定义 PRD、用户故事与技术预研的读写权限、冲突裁决与故事追溯边界。所有 pre-publish 阶段必须区分已发布基线与候选草稿，防止未发布草稿被误写成长期权威事实。

## Source Classes

### Published Sources

目标项目 `docs/` 下的长期权威产品事实，仅限明确负责发布或治理的阶段写入：

- `docs/prd/**/*.md`
- `docs/user-stories/**/*.md`

### Draft Sources

目标项目 `.ai/` 下的本轮候选需求、决策与技术事实（供设计、任务、实现、测试、Demo 追溯，非长期权威源）：

- `.ai/prd/**/*.md`
- `.ai/user-stories/**/*.md`
- `.ai/tech-research/**/*.md`
- `.ai/decision/**/*.md`
- `.ai/decision-log/**/*.md`（跨阶段决策连续性结构化账本，记录规则、稳定 ID 与决策暴露门禁见 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`；随 `/t-prd-publish` 内化进正式 PRD 后移除，后续轮次从已发布产物重建，不得因账本缺失停止）

## Read Rules

- `/t-prd` 启动顺序：按 feature 查找并读取 `.ai/decision/<feature>.md`、`.ai/decision-log/<feature>.md`、`.ai/tech-research/<feature>.md`（存在时），再检查 `docs/prd/` 与 `.ai/prd/`，必读同名 PRD 及与当前 feature 领域/流程/业务规则相关的已有 PRD（确定已发布基线、能力边界与候选变更关系）；缺少独立需求文档、PRD 或 user story 时不得要求用户补充文档或停止。
- Pre-publish 阶段必须同时读取相关 published sources 与 draft sources；提问或作新决策前必读 `.ai/decision-log/<feature>.md`，已解决问题禁止重复询问。
- 同一 feature 并存时：`.ai/prd` / `.ai/user-stories` 表示本轮候选变更意图，`docs/prd` / `docs/user-stories` 表示已发布基线。
- `/t-tech-research` 在 PRD 草稿后运行时，必读相关 `.ai/prd`、`.ai/user-stories` 与 published baseline 作为产品边界；技术结论不得静默改写产品语义。若预研结论改变范围、业务规则、用户流程或验收目标，必须先通过 `/t-prd` 更新候选 PRD / user story，进入 `/t-design` 前不得保留未解释冲突。
- 设计、任务、实现、测试、Demo 与检查阶段引用 draft user story 时必须保留原来源路径，不得改写为已发布事实。
- 预研中因缺必要事实尚未收敛的结论不得作为下游依据；依赖该结论的分支须等 `/t-tech-research` 补证并更新后再继续。
- 纯技术方案可仅引用 `.ai/tech-research/**/*.md`，但须声明不改变业务逻辑、产品规则、用户可见流程或验收目标。
- Draft 与 published 在目标、范围、角色、权限、业务状态或验收目标上存在未解释冲突时，停止并报告冲突，禁止自动合并或折中。

### 同一 feature 草稿与正式来源并存的裁决

适用于 `/t-design`、`/t-super-run`、检查类 skill（`t-dream` 除外）：

| 状态 | 裁决与动作 |
| --- | --- |
| 草稿与正式一致，或草稿显式声明增量/替换 | 基于草稿继续，产物中同时引用两者并给差异摘要（不得要求先发布至 `docs/`，保留 `.ai/...` 路径） |
| 核心业务边界、角色、权限、业务状态或验收目标冲突且无法确认覆盖关系 | 停止并提示先修正草稿；必要时运行 `/t-prd-check [feature]` 定位冲突 |
| 无草稿但存在正式来源 | 基于正式来源继续，产物中标记“未发现草稿” |

## Write Rules

| 入口 | 写入边界 |
| --- | --- |
| `/t-prd` | 仅写 `.ai/prd/**/*.md`、`.ai/user-stories/**/*.md` |
| `/t-prd-check` | 仅写质量报告，禁写 `docs/prd` 或 `docs/user-stories` |
| `/t-design`、`/t-super-run`、Demo 阶段 | 只读 draft sources，禁止将 draft user story 发布至 `docs/user-stories` |
| `/t-prd-publish` | 将仍成立的 PRD 草稿与 draft user stories 合并入 `docs/` 的标准发布入口 |
| `t-dream` | 只读审计 published sources，不读 draft sources 及 `.ai/` 下其他内容（见 `${T_TOOLS_ROOT}/protocols/dream-report-contract.md` 的 `Input Boundary`）；治理建议与已发布文档的建议 `t-anchor` 锚点行（见 `${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md`）仅写入质量报告，零写入副作用 |

## Reference Rules

代码注释仅保留稳定追溯信息，工作流文档保存本轮真实来源（详见下节）；其他工程注释遵循目标项目已确认规范。

## Story Traceability

实现、测试、Demo、accept 及发布处理故事映射时遵循以下不变量：

- **代码/测试注释**：统一使用稳定 US ID；已发布来源存在时可附真实且指向该 ID 的 `docs/user-stories/...` 路径；仅有草稿的新故事只写 US ID，禁止虚构正式路径或引用 `.ai/` 临时路径。
- **工作流映射表**：设计、任务、Handoff 或验收报告记录 `测试文件/US ID -> 真实故事来源路径、必要场景、关键断言`（发布前可指向 `.ai/user-stories/...`）。目标仅给测试文件而无映射时，可从当前 feature 相关来源解析 US ID，但必须唯一且匹配本轮意图；缺失或多义交回调用方补齐，禁止按名称猜测。
- **并存裁决**：草稿与正式并存时按 `Read Rules` 区分本轮候选变更与已发布基线；声明增量/替换可继续，不得以旧正式故事冒充本轮验收目标。
- **发布前验收**：核查真实 draft/published 来源、稳定 ID 与实际行为，不因正式路径未生成拒验，不要求先发布。无 US ID 的存量测试可通过其有效正式故事路径定位 ID，不为格式重写无关历史测试。
- **发布核查**：`/t-prd-publish` 在行为验收后执行，保留或显式映射测试引用的 US ID，验证本轮测试可从正式故事唯一定位（代码中含正式路径引用时同步核对路径与 ID），核查通过前禁止删除草稿；仅写 US ID 的测试无需为发布改源码。
- **重验边界**：仅来源路径发布迁移而验收语义与代码未变时，不要求重跑行为验证；故事角色、权限、动作、预期结果或必要场景变更时，须先按验证证据协议重验再发布。

`.ai/` 工作流文档可保留真实草稿路径与 ID，但不得表述为已发布事实；交付代码注释严禁引用将被清理的临时路径。
