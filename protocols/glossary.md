# 术语表（Glossary）

全仓统一的术语与释义。描述性文字采用「术语 + 简短解释」写法时，术语以本表为准；「对应」列指向使用该术语的 skill、协议或产物。本表只定义词汇，不承载流程规则。

## 写法

- **术语化描述（Terminological Description）**：描述性内容写成 `**中文术语（English Term）**：一句解释。`；同一文件内术语首次出现给出英文与解释，之后只用中文术语。
- **规则与描述分离（Rules vs. Descriptions）**：约束单独写成可判定的规则；口号、劝诫、姿态描写与口语比喻不进入文档。
- **单一术语源（Single Vocabulary Source）**：表中没有的术语须是行业通用名词，并同样给出中文、英文与一句解释，不得自造。

## 1. 流程治理

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 立项决策（Go/No-Go Decision） | 进入下游阶段前，对「是否继续、以何范围继续」作出的正式裁决。 | `t-decision` |
| 阶段门（Stage Gate） | 阶段末尾的检查点，未通过不得进入下一阶段。 | 各入口的质量门禁 |
| 机会评估（Opportunity Assessment） | 围绕用户痛点、现有替代方案与价值，判断机会是否值得投入。 | `t-decision` 机会评估 |
| 问题陈述（Problem Statement） | 对「谁在何场景受何困扰、后果为何」的简明界定。 | Decision Brief |
| 问题重构（Problem Reframing） | 提出替代的问题定义以检验原表述，避免把方案当作问题。 | `t-decision` |
| 代理问题（XY Problem） | 陈述的是自拟方案而非真实问题的提问方式。 | `t-decision`、方案质询 |
| 根因分析（Root Cause Analysis，RCA） | 从症状追溯到根本原因的分析方法。 | `game-demo-diagnose` |
| 最高风险假设（Riskiest Assumption） | 一旦不成立即导致方向失败、且证据最弱的假设。 | Decision Brief |
| 风险假设检验（Riskiest Assumption Test，RAT） | 以最低成本证伪最高风险假设的实验。 | 最小证伪计划 |
| 终止标准（Kill Criteria） | 预先约定的、触发即停止投入的可观察条件。 | Decision Brief |
| 最小可行产品（Minimum Viable Product，MVP） | 以最小范围验证核心价值假设的可交付版本。 | `Minimal` 选项 |
| 最小切片（Thin Slice） | 端到端贯通、比 MVP 更窄、能最快产生真实学习的交付。 | `Wedge` 选项 |
| 范围方向（Scope Direction） | 对范围扩大、保持或收缩的裁决结果。 | `Expand` 等五值 |
| 范围蔓延（Scope Creep） | 未经裁决的范围扩张或收缩。 | 范围变更记录 |
| 证据强度（Evidence Strength） | 支持某结论的证据等级；行为、付费与业务阻塞强于主观意向。 | 机会评估 |
| 决策日志（Decision Log） | 以稳定 ID 逐条记录决策、依据与替代历史的日志。 | `.ai/decision-log/` |
| 架构决策记录（Architecture Decision Record，ADR） | 记录单条决策「背景—决策—后果」的轻量文档。 | DEC 记录 |
| 决策暴露（Decision Exposure） | 写入产物前把不确定项归类为事实调查、工程取舍、用户裁决或验证动作。 | Decision Exposure Gate |
| 人机协同（Human-in-the-Loop，HITL） | 关键裁决由人确认后才继续执行。 | `AskUserQuestion` |
| 职责分离（Separation of Duties） | 执行者与验收者由不同上下文担任，防止自证。 | dev 与 accept 分离 |
| 幂等（Idempotency） | 同一操作重复执行与执行一次的结果相同。 | 重复执行行为 |
| 可恢复执行（Resumable Execution） | 中断后从已持久化的检查点继续执行。 | 断点恢复 |
| 检查点（Checkpoint） | 持久化的执行进度快照。 | `.state.json` |
| 状态机（State Machine） | 以有限状态和合法转换描述的流程进度。 | `task-state-contract` |
| 交接（Handoff） | 上游移交给下游的最小必要上下文。 | `Handoff` 字段 |
| 可追溯性（Traceability） | 需求、设计、任务、代码与测试之间可双向定位的关系。 | Decision Trace、Story Traceability |
| 单一事实源（Single Source of Truth，SSOT） | 每条规则或数据只在一个权威位置维护。 | `protocols/` |
| 文档漂移（Documentation Drift） | 文档与代码或现状逐渐不一致。 | `t-dream` |
| 上下文健康（Context Health） | 供 AI 使用的工作上下文准确、收敛、可导航的程度。 | `t-dream` 评分 |
| 渐进披露（Progressive Disclosure） | 按需分层加载：元数据 → 正文 → 引用资源。 | skill 三级加载 |
| 上下文工程（Context Engineering） | 对进入模型上下文的信息做选择、压缩与隔离。 | 最小上下文 |
| 子代理（Subagent） | 由主会话派发、职责单一的从属代理。 | `agents/` |
| 编排者—执行者模式（Orchestrator–Worker） | 主会话负责调度与合并，子代理负责单维度执行。 | skill 编排 |
| 角色注入（Role Injection） | 把角色规范全文置于子代理 prompt 首段。 | `subagent-dispatch` |
| 薄路由入口（Thin Dispatcher） | 只负责把命令转发到真实实现的轻量入口。 | `~/.agents/skills/t-tool` |

## 2. 需求与产品

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 产品需求文档（Product Requirements Document，PRD） | 定义产品做什么、不做什么、业务规则与验收目标的文档。 | `t-prd` |
| 需求草稿与发布基线（Draft vs. Published Baseline） | 草稿是候选需求，发布基线是经确认的权威版本。 | `.ai/prd`、`docs/prd` |
| 需求基线化（Requirements Baseline） | 把已验收的草稿合并为正式基线并清理过程产物。 | `t-prd-publish` |
| 用户故事（User Story） | 以「作为…我希望…从而…」表达的用户价值单元。 | user-story 指南 |
| 验收标准（Acceptance Criteria，AC） | 故事被视为完成必须满足的可验证条件。 | 故事验收标准 |
| Given/When/Then（Gherkin） | 以「给定—当—则」书写验收场景的格式。 | GWT |
| INVEST | 评判用户故事质量的六项标准：独立、可协商、有价值、可估算、小、可测试。 | `t-prd-check` |
| 完成定义（Definition of Done，DoD） | 团队统一的「完成」标准；验收标准只针对单个故事。 | 质量门禁 |
| 准备就绪定义（Definition of Ready，DoR） | 工作项进入执行前必须满足的条件。 | 前置条件 |
| 角色（Persona） | 以目标和权限区分的用户类型。 | `_roles.md` |
| 主路径（Happy Path） | 无异常时用户完成任务的主要流程。 | 关键路径 |
| 异常态（Error / Empty / Loading States） | 失败、无数据、加载中等非主路径状态。 | 异常路径 |
| 低保真原型（Low-Fidelity Prototype） | 不追求视觉还原、用于快速评审与反馈的示意稿。 | HTML Preview |
| 技术可行性调研（Technical Feasibility Study） | 时间盒内评估技术可行性、依赖缺口与风险的调研。 | `t-tech-research` |
| 技术尖刺（Technical Spike） | 敏捷开发中为消除技术不确定性而做的时间盒探索。 | `t-tech-research` |
| 差距分析（Gap Analysis） | 现状能力与目标需求之间缺失项的清单。 | 技术可行性调研报告 |
| 影响分析（Impact Analysis） | 变更波及的文件、模块、契约与风险范围。 | 技术可行性调研、设计 |
| 风险矩阵（Risk Matrix） | 按严重度分级的风险清单。 | P0/P1/P2 |
| 风险分级（Severity Grading） | P0 阻断、P1 重要、P2 一般、P3 提示的问题等级。 | 全仓 |
| 方案质询（Solution Challenge） | 对给定的技术方案追问其根因、必要性与更简替代。 | `t-tech-research` |
| 第三方集成（Third-Party Integration） | 接入外部平台、服务或协议。 | 口述模板 |
| 依赖选型（Dependency Evaluation） | 评估并选择拟引入的第三方库。 | 口述模板 |

## 3. 设计与计划

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 技术设计文档（Technical Design Document） | 描述实现方案、模块边界、契约与取舍的文档。 | `.ai/design/` |
| 高层设计 / 低层设计（High-Level / Low-Level Design） | 系统级架构划分与组件级实现细节。 | 主文档与模块设计 |
| 模块边界（Module Boundary） | 模块职责与对外契约的界线。 | `structure-review` |
| 契约（Contract） | 生产者与消费者之间稳定的接口与行为约定。 | 契约源 |
| 耦合与内聚（Coupling and Cohesion） | 模块间依赖强度与模块内职责集中度。 | `t-simplify` |
| 工作分解结构（Work Breakdown Structure，WBS） | 把交付范围逐层分解为可执行、可验收的工作单元。 | `phase → slot → item` |
| 工作单元（Work Item） | 工作分解结构的叶节点，可独立分派、执行与验收。 | item |
| 任务清单（Task Manifest） | 按执行顺序排列的任务导航表。 | slot manifest |
| 交付阶段（Delivery Phase） | 按交付面划分的工作流阶段。 | `--phase` |
| 责任闭环（Responsibility Closure） | 可独立交付、独立验证、失败可归因的最小工作范围。 | item 拆分 |
| 过度分解（Over-decomposition） | 把强耦合工作拆成无法独立验收的碎片。 | Slot Item Count Limits |
| 技术债务（Technical Debt） | 为短期交付承担的后续修正成本。 | `t-simplify` |
| 遗留清理（Legacy Cleanup） | 在重写前先移除被替代的旧实现、入口与引用。 | Refactor And Legacy Cleanup |
| 兼容性约束（Compatibility Constraint） | 由外部契约、数据保留或跨版本部署强制要求的保留项。 | 真实兼容约束 |

## 4. 执行、评审与验收

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 角色边界（Role Boundary） | 某角色被允许读取、写入与执行的范围。 | 权限边界 |
| 只读验收（Read-only Acceptance） | 验收者不修改实现，只基于证据给出裁决。 | accept 角色 |
| 独立验证（Independent Verification） | 由独立于实现者的上下文复核结果。 | accept、verifier |
| 验证与确认（Verification and Validation，V&V） | 验证回答「是否正确地构建」，确认回答「是否构建了正确的产品」。 | 验收 |
| 证据（Evidence） | 可复核的命令输出、日志、截图、退出码等运行事实。 | `verification-evidence-contract` |
| 版本指纹（Version Fingerprint） | 标识受测代码版本的提交号或内容哈希。 | 证据复用 |
| 证据失效（Evidence Invalidation） | 受测输入变化导致既有证据不再适用。 | `task-state-contract` |
| 假通过（False Pass） | 测试通过但未验证目标行为的状态。 | 假通过检测 |
| 先红后绿（Red-Green） | 缺陷修复须展示修复前失败、修复后通过的证据。 | 缺陷修复验证 |
| 回归测试（Regression Test） | 确认既有功能未被变更破坏的测试。 | 回归 |
| 冒烟测试（Smoke Test） | 验证关键路径基本可用的浅层快速测试。 | smoke |
| 定向验证（Targeted Verification） | 只覆盖受影响行为的最小验证范围。 | 最小可靠验证 |
| 静态检查（Static Checks） | 不运行代码的检查：编译、类型检查、lint。 | 静态检查 |
| 属性测试（Property-Based Testing） | 以随机生成输入验证不变量的测试方法。 | `fast-check`、`Hypothesis` |
| 代码评审（Code Review） | 由他人检查变更的正确性与规约符合性。 | `t-review` |
| 发现（Finding） | 单条问题记录：位置、严重度、触发场景与证据。 | candidate、finding |
| 严重度（Severity） | 发现的影响等级：`important`、`pre_existing`、`nit`。 | review |
| 置信度（Confidence） | 对发现成立与否的把握程度。 | 候选问题 |
| 误报（False Positive） | 被报告但不成立的发现。 | `REFUTED` |
| 漏报（False Negative） | 存在但未被报告的缺陷。 | Gap Sweep |
| 三态判定（Three-state Verdict） | 验证者对每条候选给出 `CONFIRMED`、`PLAUSIBLE` 或 `REFUTED`。 | Verify |
| 发现者—验证者分离（Finder–Verifier Separation） | 候选发现与真伪判定由不同上下文执行。 | finder、verifier |
| 透传（Pass-Through） | 发现者不自行过滤可命名触发场景的候选。 | `review-finder` |
| 去重（Deduplication） | 合并指向同一位置与同一机制的重复发现。 | Dedup |
| 查漏（Gap Sweep） | 首轮验证后针对遗漏缺陷的补充扫描。 | 高风险模式 |
| 内联降级（Inline Fallback） | 子代理不可用时由主会话单遍执行并在报告中声明。 | Inline 降级 |
| 行为保持清理（Behavior-preserving Cleanup） | 不改变外部行为的复用、简化、效率与抽象层级修复。 | `t-simplify` |
| 抽象层级（Altitude） | 逻辑所处的抽象层次，过高或过低都增加维护成本。 | simplify 角度 |
| DRY（Don't Repeat Yourself） | 同一知识只表达一次。 | Reuse 角度 |
| KISS / YAGNI | 保持简单；不预先实现当前不需要的能力。 | Simplification 角度 |
| 过早抽象（Premature Abstraction） | 在变化方向不明时合并重复导致的错误通用化。 | Skip Rules |
| 规约（Conventions） | 项目声明的编码与结构规则。 | Angle F |
| 提交信息规范（Conventional Commits） | `type(scope): description` 格式的提交信息约定。 | `t-push` |
| 持续集成（Continuous Integration，CI） | 自动构建与测试的流水线。 | CI Rules |
| 质量门禁（Quality Gate） | 阻止不达标变更进入下一环节的强制检查。 | 各入口 |
| 推送前检查（Pre-push Check） | 推送前运行的本地 CI。 | `t-push` |
| 变更影响选择（Change Impact Selection） | 仅对变更影响区域运行 CI。 | 受影响区域 |
| 指纹缓存（Fingerprint Cache） | 以输入指纹判定已通过的检查可否跳过。 | 区域 CI 缓存 |
| 快进推送（Fast-forward Push） | 远端被他人推进时被拒绝的非快进推送。 | push 恢复契约 |
| 语义化版本（Semantic Versioning，SemVer） | `MAJOR.MINOR.PATCH`，按兼容性递增。 | `t-release` |
| 发布说明（Release Notes） | 面向单个版本使用者的变更摘要；区别于覆盖全部历史的变更日志。 | `release-notes-contract` |
| 供应链安全（Supply Chain Security） | 第三方依赖引入风险的治理。 | `t-security-deps` |
| 软件成分分析（Software Composition Analysis，SCA） | 扫描依赖清单中的已知漏洞；区别于扫描源码的 SAST。 | Trivy 扫描 |
| 漏洞编号与评分（CVE / CVSS） | 公开漏洞的唯一编号及其严重度评分。 | 修复方案 |
| 软件物料清单（Software Bill of Materials，SBOM） | 依赖组件及其版本的完整清单。 | 扫描输出 |

## 5. 测试与 Game Demo

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 端到端测试（End-to-End Test，E2E） | 沿真实用户路径验证整个系统的测试。 | `demo/e2e` |
| Game Demo | 通过项目适配器执行的自动化集成与端到端测试，验证用户故事中的可观察行为。 | `t-game-demo-run` |
| 玩家试玩（Playtesting） | 观察真人玩家的操作并收集反馈，检验设计意图与实际体验是否一致。 | 模板 testing 指南 |
| 自动化试玩（Automated Playtesting） | 用程序模拟玩家策略，探索可达状态或比较策略结果。 | 模板数值指南 |
| 测试夹具（Test Fixture） | 测试前固定搭建的状态、数据与环境。 | fixture |
| 数据播种（Data Seeding） | 预置测试所需的业务数据。 | Demo seed |
| 测试隔离（Test Isolation） | 测试之间不依赖彼此的状态与执行顺序。 | 文件间数据隔离 |
| 清理（Teardown） | 测试后回收本轮创建的数据与环境。 | 清理函数 |
| 不稳定测试（Flaky Test） | 相同输入下结果时过时不过的测试。 | 稳定性问题 |
| 重试预算（Retry Budget） | 允许的最大重试次数，防止重试掩盖真实失败。 | 尝试次数上限 |
| 错误指纹（Error Fingerprint） | 归一化后的错误特征，用于聚类与去重。 | 聚类 |
| 根因聚类（Root-cause Clustering） | 按错误指纹把失败分组为共享根因并逐组修复。 | 根因聚类模式 |
| 代表性用例（Representative Case） | 聚簇中用于修复与验证的样本。 | representative |
| 分诊（Triage） | 按问题类型与处理方对失败快速分类。 | 问题分流 |
| 页面对象模型（Page Object Model，POM） | 把页面选择器与操作封装为可复用对象。 | `demo/e2e/pages` |
| 选择器（Selector / Locator） | 定位页面元素的表达式，优先语义化定位。 | `selectors.ts` |
| 自动等待（Auto-waiting） | 断言自动轮询至条件成立，替代固定等待。 | web-first 断言 |
| 严格模式（Strict Mode） | 选择器匹配多个元素时抛错的行为。 | 稳定性问题 |
| 瞬时提示（Transient Notification） | 自动消失的 toast 类提示，不可作为主断言。 | sonner、toast |
| 持久状态断言（Persistent-state Assertion） | 以持久化业务结果作为验收断言。 | 主断言 |
| 预期测试清单（Expected Test Manifest） | 声明应被选中的测试文件与用例的清单。 | Test Execution Consolidation |
| 零用例运行（Zero-test Run） | 选中用例数为零的运行，不得视为通过。 | runner 核对 |
| 运行手册（Runbook） | 记录命令、前置条件与健康检查的操作说明。 | `scripts/index.md` |
| 健康检查（Health Check / Doctor） | 只读检查进程、端口、版本等可用性状态。 | `demo-health.py` |
| 环境钩子（Environment Hooks） | 启动、健康检查、停止运行环境的脚本入口。 | `demo-start.py` 等 |

## 6. 文档

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 文档即代码（Docs-as-Code） | 文档与代码同仓库、同评审、同流水线。 | 本仓库 |
| Diátaxis | 文档四分法：教程（学习）、操作指南（任务）、参考（信息）、解释（理解）。 | `t-doc` |
| 入门指南（Getting Started） | 帮助新用户首次成功的教程。 | `getting-started.md` |
| 架构概览（Architecture Overview） | 说明系统结构、模块关系与取舍的文档。 | `architecture.md` |
| API 参考（API Reference） | 按接口组织的查阅型文档。 | `api-reference.md` |
| 事实边界（Factual Grounding） | 文档主张必须以代码或项目文件为依据。 | `t-doc` 写作要求 |
| 锚点（Anchor） | 文档声明到代码位置的机器校验元数据。 | `t-anchor` |
| 单一来源（Single Sourcing） | 同一内容只维护一处、多处引用。 | 规则归属 |

## 7. 游戏开发

| 术语 | 解释 | 对应 |
| --- | --- | --- |
| 游戏设计文档（Game Design Document，GDD） | 描述玩法、系统、内容与美术方向的文档。 | 模板 design 指南 |
| 设计意图（Design Intent） | 机制要促成的玩家行为或体验。 | 模板 PRD 指南 |
| 玩法假设（Gameplay Hypothesis） | 对特定情境中机制如何影响玩家行为与体验的可检验预期。 | 模板 PRD 指南 |
| 核心玩法循环（Core Gameplay Loop） | 玩家反复执行的动作、结果反馈与下一次决策构成的循环。 | 模板 PRD 指南 |
| 数值设计（Game Math Design） | 设计属性、公式、概率、资源流与成长模型。 | `numerical-design` |
| 游戏平衡（Game Balance） | 机制、策略、资源与挑战之间符合设计目标的关系。 | `numerical-design` |
| 平衡性调整（Game Balancing） | 为达到平衡目标调整规则、内容或参数。 | `numerical-design` |
| 参数调优（Parameter Tuning） | 在既定模型下调整参数以达到目标。 | `numerical-design` |
| 数值临界点（Breakpoint） | 参数变化导致离散玩法结果改变的阈值。 | `numerical-design` |
| 游戏手感（Game Feel） | 输入响应、运动规律与视听反馈共同形成的操控体验。 | 模板 testing 指南 |
| 像素密度（Texel-to-Pixel Ratio） | 纹素与屏幕像素的映射比例，需全项目统一。 | `pixel-art-assets` |
| 受限色板（Limited Palette） | 限定数量的调色板，按关卡或群系划分。 | `pixel-art-assets` |
| 色相偏移（Hue Shifting） | 明暗变化时同时偏移色相而非只改明度。 | `pixel-art-assets` |
| 选择性描边（Selout） | 按受光方向对描边局部加深的画法。 | `pixel-art-assets` |
| 混杂像素（Mixels） | 同一画面出现不同尺寸像素的缺陷。 | `pixel-art-assets` |
| 枕头阴影（Pillow Shading） | 高光居中、四周均匀变暗的缺陷。 | `pixel-art-assets` |
| 色带（Banding） | 多阶阴影平行贴轮廓排布形成的等高线。 | `pixel-art-assets` |
| 锯齿（Jaggies） | 斜线或曲线阶梯步长不规律的缺陷。 | `pixel-art-assets` |
| 双点（Doubles） | 线条拐角出现的多余 `2×2` 像素块。 | `pixel-art-assets` |
| 抖动（Dithering） | 以交错像素模拟中间色调的技法。 | `pixel-art-assets` |
| 子像素闪烁（Shimmering） | 非整数位置渲染导致像素忽宽忽窄。 | `pixel-art-assets` |
| 图块地图与自动图块（Tilemap / Autotiling） | 以图块拼接地形并按邻接关系自动选块。 | `pixel-art-assets` |
| 精灵表（Sprite Sheet） | 把多帧动画打包进一张纹理的图集。 | `pixel-art-assets` |
| 基准点（Pivot） | 精灵定位与旋转的参考点。 | `pixel-art-assets` |
| 整数缩放（Integer Scaling） | 只按整数倍放大以保持像素对齐。 | `pixel-art-assets` |
| 最近邻过滤（Nearest-neighbor Filtering） | 取最近纹素颜色、不做插值的采样方式。 | `pixel-art-assets` |
| 防渗色（Extrude / Padding） | 帧间留边或边缘外扩，避免采样到相邻帧。 | `pixel-art-assets` |
| 音频总线（Audio Bus） | 多路音频汇入后统一处理的通道。 | `audio-assets` |
| 手势解锁（User-gesture Unlock） | 浏览器自动播放策略要求首次用户手势后才能出声。 | `audio-assets` |
| 音效 / 背景音乐 / 环境音（SFX / BGM / Ambience） | 事件驱动的短促声音、持续配乐与环境底噪。 | `audio-assets` |
| 无缝循环（Seamless Loop） | 首尾衔接无停顿或爆音的音频循环。 | `audio-assets` |
| 循环点（Loop Points） | 文件内标记重复区间的起止位置。 | `audio-assets` |
| 程序化合成（Procedural Synthesis） | 以代码生成音效，无需音频文件。 | `audio-assets` |
| 削波（Clipping） | 信号超过 `0 dBFS` 导致的失真。 | `audio-assets` |
| 响度（Loudness / True Peak） | 人耳感知的音量水平及其真峰值上限。 | `audio-assets` |
| 自适应音乐（Adaptive Music） | 按游戏状态切换或叠加分层的配乐。 | `audio-assets` |
| 资产清单（Asset Manifest） | 记录资产来源、许可与用途的清单。 | `audio-assets` |
