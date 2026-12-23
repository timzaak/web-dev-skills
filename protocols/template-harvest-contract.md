# Template Harvest Contract

定义将真实项目中已验证领域改进回灌至可选领域模板的证据来源、候选契约、归属与兼容门禁、状态流转与验证标准；采集与写入编排由 `t-harvest` 负责。

## 方向与写入范围

- **单向只读边界**：来源项目严格只读；写入仅限 t-tools 源码工作树的 `templates/project-profiles/<id>/files/` 及同目录 `template.json`、`index.md`。
- **禁止变更**：不改 `upstream_revision`，不改通用主目录（`agents/`、`protocols/`、`guides/`、`skills/`），不写来源项目；无对应模板的领域资产仅报告，不新建模板。
- **可写类别**：`agents`（subagent）、`guides`、`protocols`、`skills`。`scripts` 默认仅入报告，用户显式选中后方可移植且必须直接运行验证。

## 证据来源

仅采集与目标模板领域对应的模块与痕迹，按信号强度由强到弱取证：

| 类别 | 位置（相对来源项目） | 信号 |
| --- | --- | --- |
| 已确认项目规则 | `AGENTS.md`、`CLAUDE.md`（含嵌套）、`.agents/**`、`.claude/{rules,commands}/**`、`docs/` 工程文档、`scripts/index.md` 或 `scripts/README.md` | `confirmed-rule` |
| 用户决策 | `.ai/decision-log/<feature>.md` | `confirmed-rule` |
| 本地自建/改写资产 | `.claude/{agents,protocols,skills}/**`、`.agents/skills/**` | `local-asset` |
| 本地脚本分叉 | 项目 `scripts/` 与模板 `files/scripts/` 同名脚本能力差异 | `local-adaptation` |
| 交付痕迹 | `.ai/quality/*-accept-*.md`（`REJECTED` 根因/修复、多轮验收）；`.ai/quality/{review,simplify,prd-check,design-check,task-check,dream-check}-*`；`.ai/task/<feature>/.state.json` 与 `.ai/super-run/<feature>/` 重试/阻塞 | `repeated-failure` |
| 规则来历 | 上述文件的 `git log` | 解释规则背景 |

- `confirmed-rule`、`local-asset`、`local-adaptation` 仅证明来源项目采用，不证明可移植（另按 `判定规则` 裁决）。
- 模板侧事实须核实：描述固定提交脚本行为必读脚本本体及调用链，禁止凭关键字检索或来源项目同名脚本推断。

## 候选记录

每条候选字段齐备方可进入评审：

| 字段 | 约束 |
| --- | --- |
| `id` | `H-<序号>`，提案内唯一 |
| `kind` | `agents \| guides \| protocols \| skills \| scripts` |
| `target` | 模板内 `files/` 相对路径；新文件注明 `new` |
| `signal` | 上表信号或 `single-observation`；`repeated-failure` 须附出现次数与独立轮次 |
| `evidence` | 来源项目、相对文件路径、观察摘要 |
| `ownership` | `template \| general \| project-only` 及判定理由 |
| `rule` | 可移植化规则文本、适用条件、反例/不适用范围 |
| `change` | 相对当前模板文件的拟写入差异 |
| `risk` | 兼容性影响与所需验证 |
| `status` | 见 `确认与状态` |

## 判定规则

- **归属（替换检验）**：将项目替换为数据管道、CLI 或其他交付形态——仍成立属结构流程记 `general`（不写模板，单列为通用主链路候选）；随语言/框架/团队变化属领域知识，脱离来源项目仍能明确适用条件记 `template`，否则记 `project-only`（只列不采）。
- **信号权限**：`confirmed-rule`、`repeated-failure`（计数前核实各轮独立，排除同一未修问题重复触发）、`local-adaptation` 可提规则或改既有内容；`single-observation` 仅作回归示例或注意事项并标待核实范围。多项目不同写法并列出处、选适用条件最清晰者（禁自行混合），冲突交用户裁决。
- **可移植化**：剔除业务标识、凭据、本机绝对路径、真实运行 ID 与日志原文，改用占位符；保留适用版本/前置条件、可观察验收证据与不适用范围（无适用条件不升级为规则）；模板内引用沿用 `${T_TOOLS_ROOT}`，仅引固定提交或本模板 `source_paths` 存在的文件。
- **SSOT 去重**：同规则模板内只存一份，优先并入既有文件小节，不建单处引用新文件；分散规则合入归属位并改引用；实证无效或过时内容同步删减收紧。
- **兼容门禁**：
  - 通用：引用命令/参数/路径须在导出运行时真实存在（固定提交或本模板 `files/`）；依赖缺失脚本能力的文本归入对应 `scripts` 候选附属项，不单独写入。
  - `protocols`：不得改名、删除或改变固定提交其他文件消费的字段、枚举、状态或阶段语义，仅在既有结构内补充约束/判定/示例；写入前须执行 `git grep -n <字段或文件名> <upstream_revision>` 核查消费者。
  - `agents`：frontmatter `name` 不变；`tools` 增删须说明用途；正文不重复 guides/protocols 已有规范。
  - `skills`：`name` 不变；`description` 变更须按 `guides/core/skill-authoring.md` 复核触发边界。

## 确认与状态

提案写入源码工作树的 `.ai/template-harvest/<profile>/proposal.md`（记录来源项目、`upstream_revision`、全部候选及 `general` / `project-only` 发现）。

- **状态机**：`proposed -> selected -> applied -> verified`；任一步可转 `rejected` 或 `deferred` 并附原因。
- **确认与指纹**：仅用户审阅 `rule` 与 `change` 后确认 `selected` 及之后的条目允许写入（同范围已确认不重复问）。`applied` 记录目标文件内容指纹（按 LF 归一化字节取 sha256 前 16 位十六进制）；全部验证满足后方标 `verified`。
- **幂等重跑与故障恢复**：重跑读取既有提案——`verified` 且指纹未变跳过；指纹已变（用户后续手改）仅报告不重写；其余从失败步续跑；证据文件变更或消失退回 `proposed` 并说明。写入或验证失败保留已写内容与提案状态，不回滚其他条目。

## 验证要求

按风险逐级执行，未执行或失败项须在报告明示：

1. **必跑**：`python scripts/template-drift.py <profile>`（仅条目目标为 `modified`/`added`，零 `unlisted`）；`git diff --check`；`python scripts/export-template.py export <profile> --output <仓库外新目录>` 后跑 `python scripts/check-markdown-links.py --root <导出目录>`（以死链与不可达计数为准）。
2. **结构/脚本触及加跑**：改动 `protocols`、`agents` 结构字段、`scripts` 或导出运行时测试读取文件时，运行导出目录 `scripts/tests`。
3. **反事实检验**：每条写入规则须能回答“来源项目交付时若模板已含此规则，所引失败能否避免或被发现”；答不上则不写入。

## 报告结构

收尾摘要必含：已写入条目及目标、仅入报告条目及原因（脚本未选中/证据不足/`general`/`project-only`）、各项验证实际结果（未执行严禁表述为通过）、提案路径。
