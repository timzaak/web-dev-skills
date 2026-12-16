# Template Harvest Contract

真实项目中验证过的领域改进可以回灌到可选领域模板。本协议定义证据来源、候选结构、判定规则、确认状态和验证要求；采集与写入的先后顺序由 `t-harvest` 编排。

## 方向与写入范围

- 方向单一：来源项目只读，写入只落在 t-tools 源码工作树的 `templates/project-profiles/<id>/files/` 及同目录的 `template.json`、`index.md`。
- 不改 `upstream_revision`，不改通用主目录的 `agents/`、`protocols/`、`guides/`、`skills/`，不写来源项目。
- 可写类别：`agents`（subagent）、`guides`、`protocols`、`skills`。`scripts` 默认只进报告；用户显式选中后才移植，并必须直接运行。
- 发现没有对应模板的领域资产时只报告，不为它新建模板。

## 证据来源

只采集与模板领域对应的模块和痕迹，按下表由强到弱取证：

| 类别 | 位置（相对来源项目） | 信号 |
| --- | --- | --- |
| 已确认项目规则 | `AGENTS.md`、`CLAUDE.md`（含嵌套）、`.agents/**`、`.claude/{rules,commands}/**`、`docs/` 工程文档、`scripts/index.md` 或 `scripts/README.md` | `confirmed-rule` |
| 用户决策 | `.ai/decision-log/<feature>.md` | `confirmed-rule` |
| 项目自建或改写的角色、协议、skill | `.claude/{agents,protocols,skills}/**`、`.agents/skills/**` | `local-asset` |
| 本地脚本分叉 | 项目 `scripts/` 中与模板 `files/scripts/` 同名的脚本，比较能力差异 | `local-adaptation` |
| 交付痕迹 | `.ai/quality/*-accept-*.md` 的 `REJECTED` 根因与修复建议、同一 feature 的多轮验收；`.ai/quality/{review,simplify,prd-check,design-check,task-check,dream-check}-*`；`.ai/task/<feature>/.state.json` 与 `.ai/super-run/<feature>/` 的重试、阻塞 | `repeated-failure` |
| 规则来历 | 上述文件的 `git log` | 解释规则为何加入 |

`confirmed-rule`、`local-asset`、`local-adaptation` 只证明来源项目这样做了，不证明可移植；可移植性按判定规则另行判断。

模板一侧的事实同样要核实：描述固定提交脚本的行为时，读取脚本本体及其调用链，不以关键字检索的命中与否下结论，也不拿来源项目的同名脚本作推断。

## 候选记录

每条发现写成一条候选，字段齐全才进入评审：

| 字段 | 内容 |
| --- | --- |
| `id` | `H-<序号>`，提案内唯一 |
| `kind` | `agents` / `guides` / `protocols` / `skills` / `scripts` |
| `target` | 模板内的 `files/` 相对路径；新文件注明 new |
| `signal` | 上表信号之一；`repeated-failure` 附出现次数与互相独立的轮次 |
| `evidence` | 来源项目、文件路径（相对路径）、观察到的内容摘要 |
| `ownership` | `template` / `general` / `project-only` 及判定理由 |
| `rule` | 可移植化后的规则文本、适用条件、反例或不适用范围 |
| `change` | 相对当前模板文件的拟写入差异 |
| `risk` | 兼容性影响与需要的验证 |
| `status` | 见「确认与状态」 |

## 判定规则

**归属**：用替换检验判断——把项目替换成数据管道、CLI 或其它交付形态：规则仍成立通常属于结构流程，必须随语言、框架或团队偏好变化则属于领域知识。

- 仍然成立属于结构流程，记 `general`：不写模板，单列为通用主链路候选。
- 随语言、框架或团队偏好变化的属于领域知识；脱离来源项目仍能说清适用条件的记 `template`，否则记 `project-only`，只列不采。

**信号与允许的动作**：

- `confirmed-rule`、`repeated-failure`、`local-adaptation` 可以提出规则或修改现有内容。
- `single-observation` 只能作为回归示例或注意事项提出，并标注待核实适用范围。
- 同一失败重复出现可能只是同一未修复问题，计数前先确认各轮是否独立。
- 多个项目对同一规则给出不同写法时并列出处、取适用条件最清楚的写法，不自行混合；互相冲突时交用户裁决。

**可移植化**：

- 去掉业务标识、凭据、本机绝对路径、真实运行 ID 和日志原文，改用占位符。
- 保留适用版本或前置条件、可观察的验收证据和不适用范围；写不出适用条件的观察不升级为规则。
- 模板内引用沿用 `${CLAUDE_PLUGIN_ROOT}`，只引用固定提交或本模板 `source_paths` 中存在的文件。

**优化既有内容**：同一规则在模板内只维护一份。优先并入既有文件的小节，不新建只有一处引用的文件；同一规则分散在多处的合并到其归属位置，其余改为引用。证据表明无效或过时的内容一并删除或收紧。

**兼容门禁**：

- 通用：规则引用的命令、参数和路径必须在导出运行时真实存在（固定提交或本模板 `files/` 提供）。依赖尚不存在的脚本能力的文本，归入该 `scripts` 候选的附属项，不单独写入。
- `protocols`：模板协议与固定提交的共享协议配套。不得改名、删除或改变被固定提交其他文件消费的字段、枚举、状态或阶段语义，只允许在既有结构内补充约束、判定或示例。写入前用 `git grep -n <字段或文件名> <upstream_revision>` 核对固定提交内的消费者。
- `agents`：frontmatter `name` 不变（item 与 skill 按名引用）；`tools` 增删须说明用途；正文不重复定义 guides、protocols 已有的规范。
- `skills`：`name` 不变；`description` 变化按 `guides/core/skill-authoring.md` 复核触发边界。

## 确认与状态

提案写入源码工作树的 `.ai/template-harvest/<profile>/proposal.md`，记录来源项目、`upstream_revision`、全部候选（含未入选的）以及通用主链路候选和留在项目的发现。

`status` 流转：`proposed -> selected -> applied -> verified`；任一步可转为 `rejected` 或 `deferred` 并写明原因。

- 只有 `selected` 及之后的条目可以写入模板；选择由用户在看过 `rule` 与 `change` 后做出，同一范围已确认的不重复询问。
- `applied` 时记录目标文件的内容指纹（字节按 LF 归一化后取 sha256 前 16 位十六进制）；`verified` 只在验证要求全部满足后标记。
- 重跑同一命令时读取既有提案：`verified` 且目标指纹未变的条目跳过；指纹已变（用户后续编辑过）只报告，不重写；其余条目从失败步骤继续。
- 证据文件已变化或消失的条目退回 `proposed` 并说明。
- 写入或验证失败时保留已写内容与提案状态，不回滚其它条目。

## 验证要求

每次写入后按风险逐级执行，未执行或失败的项在报告中明确标出：

1. 始终执行：`python scripts/template-drift.py <profile>` 只有条目目标变为 `modified` 或 `added`，没有 `unlisted`；`git diff --check`；用 `python scripts/export-template.py export <profile> --output <仓库外新目录>` 导出模板并运行 `python scripts/check-markdown-links.py --root <导出目录>`，以报告中的死链和不可达数量为准。
2. 改到 `protocols`、`agents` 的结构字段、`scripts`，或导出运行时测试读取的文件时：再运行导出目录的 `scripts/tests`。
3. 每条写入的规则回答一次：来源项目交付时若模板已含此规则，引用的失败能否被避免或被发现。答不上来的不写入。

## 报告结构

收尾摘要必须包含：已写入条目及其目标、只进报告的条目及原因（脚本未选中、证据不足、归属为 `general` 或 `project-only`）、验证各项的实际结果、提案路径。未执行的验证不得表述为通过。
