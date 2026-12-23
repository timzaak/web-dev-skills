---
name: t-dream
description: Organize and realign published PRDs, user stories, implementation facts, and project structure so the target project keeps a clean current context instead of accumulating stale or misleading information. Audits published docs and code only; never reads the temporary .ai/ workflow directory. Use when asked to audit documentation drift, structure drift, traceability gaps, whether PRD/code/test/demo directory organization and module boundaries are reasonable, or to get PRD governance recommendations (merge/archive/rewrite/reference fixes) as read-only report output. Use --phase <phase> to check published PRD/story versus implementation-or-demo consistency for one delivery phase at phase wrap-up.
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Task
  - Write
  - Agent
---

# 上下文整理与工程事实重组

只读审计已发布长期上下文（PRD、用户故事、代码/测试、Demo 与目录结构）的健康度、可追踪性与描述-实现一致性；采用「多维并行发现 → 统一取证验证 → 主线程裁决落盘」编排，不修改目标项目文档或代码，全模式禁读 `.ai/`。

- 运行与报告契约：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/dream-report-contract.md`（输入边界、模式语义、评分权重、报告与 PRD 治理建议结构）
- 一致性核验契约：`${T_TOOLS_ROOT}/protocols/prd-code-consistency.md`（声明提取、实现事实定位、差异分级与候选问题基础字段）
- 锚点、阶段、派发与治理指南：`${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md`、`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`、`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`、`${T_TOOLS_ROOT}/guides/product/prd-governance.md`

## 参数与模式边界

| 参数 | 语义 |
|---|---|
| `[feature]` | 可选；聚焦指定功能/模块/领域关键词 |
| `--all` | 扫描全部 `docs/prd/**/*.md`；默认先做索引级健康扫描，仅高风险模块深挖（全量深挖须显式 `--all --deep`） |
| `--deep` | 范围内所有真实模块执行深度一致性检查 |
| `--phase <phase>` | 仅执行指定真实交付端的阶段一致性检查（合法值见 `task-phase-execution.md`） |

- 未传 `[feature]` 或 `--all` 时，提示可用模块源 `docs/prd/**/*.md` 并请用户指定范围。
- 默认 `audit` 聚焦上下文健康（准确/收敛/可导航/可追踪/结构可持续）；措辞与格式仅在导致语义失真、高查找成本或误导 agent 时入列。
- 请求整理/合并/归档 PRD 时仍在只读 `audit` 内运行：按 `prd-governance.md` 产出治理建议写入报告，不执行文件写入。
- `--all` 高风险信号：索引缺失、同名/近义 PRD 重复、故事/Demo 指向旧 PRD、声明与代码关键词错位、权限/租户/状态冲突。

## 并行维度与派发规则

| 维度 | 角色与任务 |
|---|---|
| PRD 上下文治理 | `context-curator`：识别重复、过期、冲突、过程化与非权威 PRD，产出治理建议 |
| 结构组织评估 | `structure-review`：评估 PRD、代码、测试、Demo 与模块边界合理性 |
| PRD 描述准确性 | `general_agent`：提取关键声明并核对实现事实（默认 `audit` 高风险抽样） |
| 用户故事与验收描述 | `general_agent`：核对 GWT 与验收标准同 PRD/实现的一致性 |
| Demo 描述与覆盖事实 | `general_agent`：核对 `demo/e2e/**/*.e2e.ts` 注释、故事映射、断言与覆盖 |
| 项目实现一致性 | `general_agent`：按真实模块核对能力、约束、状态、权限与需求描述 |
| Traceability | `general_agent`：核对 PRD → 用户故事 → 代码 → 测试/Demo 断链、错链、重复链（缺故事/断链记 P1/P2，引用过期 PRD 记 P1） |
| 候选问题验证 | 主线程或 `general_agent`：复核证据、过滤误报、去重、定级与校准置信度 |

- 通过 `Task`/`Agent` 按 `subagent-dispatch.md` 派发（`general_agent` 为内置 agent 跳过注入）。各 subagent 严格只读，仅输出符合 `prd-code-consistency.md` + `dream-report-contract.md` 结构的候选问题，互不污染。
- `--phase` 仅派发该阶段对应一致性维度与「候选问题验证」（不输出上下文治理或结构结论）；`--deep` 对范围内每个真实模块派发只读 `general_agent`（不另写独立报告）。
- **共享上下文包必含**：检查模式/范围、PRD 与目标模块列表、相关用户故事/Demo/实现检索路径、README/AGENTS/CLAUDE/ADR 路径、目录结构摘要、锚点脚本校验结果、`.ai/` 排除边界、分级与报告契约引用及无法定位的输入说明。

## 执行流程

1. **范围与前置校验**：解析参数，建 `.ai/quality/`。若含 `--phase`，按 `task-phase-execution.md` 校验合法性并确认目标项目存在该交付端。`--all` 扫 `docs/prd/**/*.md` 抽模块并做索引级筛查；`[feature]` 先精确匹配文件名再按标题/路径/模块/故事/测试注释模糊定位。缺失 PRD 按失败处理终止。
2. **构建共享上下文包与锚点预检**：排除 `.ai/` 轻量扫描已发布事实源（`docs/prd/**/*.md` 排除模板/索引/说明、`docs/user-stories/**/*.md`、`demo/e2e/**/*.e2e.ts`、真实实现/测试及入口文档）。对范围内已发布文档执行锚点校验（目标项目 `scripts/check-doc-anchors.py` 优先，插件脚本回退），结果注入上下文包（脚本缺失/失败记因不阻塞）。
3. **并行发现**：按模式派发对应维度 subagent；声明提取、实现事实定位与差异分级（含“修正文档/修正实现/产品确认”归因）严格按 `prd-code-consistency.md` 执行。`--deep` 全模块深挖时缺输入或失败须明示未覆盖范围，禁将抽样宣称为全量通过。
4. **候选问题验证（必跑）**：
   - 脚本标 `drifted`/`missing-file` 的锚点直接入已验证问题（`验证方式: 脚本`，置信度 100）；`ok` 锚点支撑的声明免重复抽样。
   - 重读关键片段核实事实；剔除以 `.ai/` 为位置或证据的条目（可改从 `docs/` 重取证后再验）；滤除无定位、缺证或纯风格偏好项。
   - 合并重复项保留最具体定位，校准严重级别与置信度；最终 P0/P1 须经验证且置信度 ≥80，低置信观察项归入「未能确认」。
5. **合并裁决与落盘**：主线程复核冲突结论（无法裁决标“产品确认”）；检查每条 P0/P1/P2 三要素（文档位置/实现证据/修复方向）；记录漏跑、范围错位或输出不合格维度为 P1；按 `dream-report-contract.md` 权重复算总分（禁平均 subagent 分数）。落盘 `.ai/quality/dream-check-[YYYYMMDD-HHMMSS].md`，明示抽样与未覆盖范围。

## 失败处理

| 触发条件 | 处置 |
|---|---|
| 参数为空且无法定范围 | 提示使用 `/t-dream [feature]`、`/t-dream [feature] --phase <phase>` 或 `/t-dream --all` |
| `--phase` 非法或项目无该端 | 终止并列出支持值与可识别交付端，禁编造范围 |
| `[feature]` 找不到已发布 PRD | 记 P1、列检索路径与可用 PRD 源，禁回退 `.ai/`，终止并等用户确认范围 |
| 缺用户故事或 Demo 测试 | 记 P1，继续检查 PRD 与实现 |
| 找不到实现证据 | 记 P1 或 P2，说明检索路径与关键词 |
| 任一 subagent 失败 / 结构不合格 / 深度模块失败 | 对应维度或模块记 P1（结构不合格时主线程最小复核），记录摘要并继续合并其余维度 |
| 候选问题验证未执行 | 禁给 ACCEPTABLE/PASS 结论，仅输出阻塞报告 |
| 锚点脚本缺失或失败 | 不阻塞，报告注明“锚点校验未执行”及原因 |
| 报告写入失败 | 停止并提示检查 `.ai/quality/` 权限 |

## 质量门禁

- 严格只读（除写报告外不改目标项目）；全流程与报告零 `.ai/` 引用。
- 锚点状态仅取脚本输出，禁手工推断哈希/状态；每条差异可定位，每项统计有据，每参评维度有 subagent 输出或缺失原因。
- 最终 P0/P1 经验证且置信度 ≥80；评分可复算且分项和等于总分；报告必落盘；接口/路由失真单列为描述准确性问题。
