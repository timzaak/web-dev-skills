# T-Tools（游戏开发工作流）的结构

**T-Tools**：面向游戏开发项目的 AI 工程工作流集，采用**关注点分离（Separation of Concerns）**——工作流负责可靠推进，目标项目提供具体工程规则，浏览器游戏前端基线由 `templates/project-profiles/web-game/` 提供。

| 位置 | 职责 |
| --- | --- |
| skills/ | 阶段编排（Stage Orchestration）：前置校验、角色选择、状态推进、失败恢复与产物汇总 |
| agents/ | 单一角色的执行或独立只读评审（只读验收，Read-only Acceptance），不承担跨阶段编排 |
| protocols/ | 状态、输出、评分、调度与门禁的单一事实源（Single Source of Truth） |
| guides/ | 通用工程实践，以及保留的 Game Demo 专用指南 |
| scripts/ | 需要重复执行或必须确定性执行的工具 |
| templates/project-profiles/ | 显式拉取的领域源模板（Domain Template），导出时使用固定版本的配套运行时 |
| human/ | 结构解释与使用说明，不作为运行时状态源 |

## 主链路

**主链路（Main Workflow）**：立项后按主要未知项进入 PRD 或技术可行性调研（Technical Feasibility Study），在设计前收敛。只有不改变产品语义的纯技术工作，才可仅从调研进入设计。

**角色分工（Role Separation）**：设计基于真实模块，由通用 `project-design` 角色完成；`implementation` 阶段的 `project-dev` / `project-test` / `project-accept` 分别实现、测试与只读验收（职责分离，Separation of Duties）；Game Demo 保留独立角色。

**两种执行模式**：

- **Super Run（规划与执行合并，Plan-and-Execute）**：默认模式。主会话持续完成 dev/test，accept 独立派发；每次只执行显式 `phase`，状态落盘到 `.ai/super-run/<feature>/`，同一命令即可断点恢复（Resumable Execution）。
- **t-task -> t-run（先审阅计划再执行）**：按 `phase/slot/item` 三层工作分解结构（Work Breakdown Structure，WBS）串行执行，状态在 `.ai/task/<feature>/`。

两套状态互不迁移。

## 事实源与门禁

**事实源（Source of Truth）**：当前实现以目标项目代码和配置为准，工程约束来自 `AGENTS.md` 与已确认的项目文档。共享契约结构在 `protocols/`（由各 skill 按需引用），边界见 [runtime-boundaries.md](/protocols/runtime-boundaries.md)。项目命令必须真实存在，缺失或失败不得回退到其他技术栈。

**门禁（Gate）**：前置质量检查为可选；实现后的独立 accept（只读验收）必须产出可复核证据（Evidence）。后续修改使证据失效（Evidence Invalidation）时，重新打开受影响的工作与验收。质量收口遵循 `review --fix -> simplify -> push`，发布由 release 协议入口约束。

## 领域知识

工作流不内置生产领域 guides、专用实现角色或应用脚手架。项目内知识从实际实现与验证中产生；新的偏好需要人来选择，未经确认不得升级为正式规则。

skill 交付适用 [skill 创作指南](/guides/core/skill-authoring.md)，含测试与迭代。Game Demo 按其指南入口按需加载（渐进披露，Progressive Disclosure），不默认载入全部指南。
