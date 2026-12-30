# Design Contract

`project-design` 结构化返回契约：

```json
{
  "task_completion": {
    "status": "success|partial|failed",
    "summary": "模块设计摘要",
    "files_created": [],
    "files_modified": [],
    "change_scope": {"implementation": true}
  },
  "design_result": {
    "doc_path": ".ai/design/<feature>/<module>.md",
    "decisions_applied": [],
    "needs_user_answer": [],
    "contract_summary": [],
    "contract_dependencies": [],
    "self_check": {"template_complete": true, "paths_verified": true, "unresolved_placeholders": 0}
  }
}
```

- **准入与状态**：`success` 须同时满足文档落盘、`needs_user_answer` 为空且 `self_check` 全通过；`partial`/`failed` 禁止进入合并；`failed` 补充 `task_completion.error`。`change_scope` 语义遵循 `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md`。
- **决策缺口**：`needs_user_answer` 条目结构与处理遵循 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 的 Agent Decision Gap。
- **跨模块契约**：`contract_summary`（生产者声明）与 `contract_dependencies`（消费者引用）每项含 `{id, source (项目内唯一契约路径与章节), description}`；消费者须匹配生产者 `id`/`source`。具体结构依项目规范确定（不预设 HTTP）。skill 汇总时校验唯一来源与消费一致性；无跨模块契约时两数组为空并明示不适用原因。

## Design Exploration

仅用于 `/t-design`，不改变独立复核的上下文隔离。

- **派发**：按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 的内置豁免，按当前运行时的能力说明选择子 agent。优先使用能只读检索仓库、追踪调用关系并返回证据的专用子 agent；没有专用类型或不支持指定类型时，派发通用子 agent，在任务中明确只读范围。默认一次调查，范围互不重叠时可拆分。没有可用子 agent 时报告阻塞并保留进度。
- **共享摘要**：主会话一次整理已核对的需求/故事 ID 与验收条件、范围与基线差异、有效 DEC 及约束、来源路径与章节。按子任务只传相关部分，附适用项目规则和协议要点。模块设计另附调查证据、上游契约 ID 与唯一来源锚点。重派前更新变化项，恢复时从当前来源重建，不沿用过期摘要。
- **探索任务**：派发时明确只读、不设计、不写文件。围绕 Design Challenge 核实相关入口、复用点、调用与契约边界、配置约束和真实验证命令。仅返回按职责归类的事实及证据（仓库路径 + 符号或行号）、可执行的验证命令、冲突与未查明项，不回传源码全文或原始命令输出。缺证据或调查失败只补派缺口，未核实前暂停依赖分支。
- **按需读取**：将本条随探索和模块任务传入。遵守项目必读要求；其余先用摘要与已有定位，缺失、冲突或需核对细节时只查相关段落。先定位符号或标题再按行读取，必要时扩展到调用方与失败路径。避免整批加载源码、公共协议、PRD、故事、决策日志和上游设计全文。

## Design Challenge

`/t-design` 划分模块前、`/t-design-check` 复核时，依据需求和实际实现主动检查以下适用项。用失败路径或边界反例验证隐含前提，结论落在对应设计章节，无需另写问答记录。

- 现有能力能否复用或简化方案？新增组件、模块职责和跨模块依赖是否必要？
- 领域术语、状态与权限是否和产品语义一致？公共契约由谁维护，旧消费者如何兼容，信任边界是否变化？
- 数据以谁为准？并发、重复请求、部分失败时如何保证一致性、恢复或回滚？
- 哪些测试能验证关键承诺与失败路径？有哪些风险必须由用户接受？

按 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 的 Decision Interview 处理缺口。产品语义缺失或改变时暂停受影响设计，交回 `/t-prd` 澄清并更新来源后恢复；普通实现取舍由设计方处理。

## UX 体验与 Demo 边界

主文档与模块设计只记录交互适用性、需 `ux-walkthrough` 与 Demo 承接的故事、入口、关键状态与预期结果；具体操作、选择器、数据与 Demo 文件留到阶段规划，`§8` 仅列实现及其测试文件。有交互时 `§6` 须承接 `ux-walkthrough`，不以用户手动定稿为前置。

## Design State（`.ai/design/<feature>/.state.json`）

```json
{
  "status": "in_progress|complete|failed",
  "applicable_stacks": ["processor", "adapter"],
  "completed_stacks": ["processor"],
  "failed_stack": null
}
```

- **命名与落盘**：保留 `stacks` 键名作为结构契约，取值为目标项目真实模块 ID，与主文档 `§4.2` 严格一致；须为稳定 kebab-case，拒绝路径分隔符、点路径与重复值。分模块路径于 `§4.2` 显式声明，小型项目允许主文档覆盖（路径记 `main`）；独立模块文档路径为 `.ai/design/<feature>/<module>.md`。
- **状态跃迁与不变量**：生成前写 `in_progress` → 单模块成功后追加 `completed_stacks` → 不可恢复时写 `failed` 与 `failed_stack` → 全部适用模块、主文档、决策闭合与结构校验均通过后方写 `complete`（不变量：`completed_stacks == applicable_stacks` 集合相等且 `failed_stack == null`）。
- **下游门禁与恢复**：下游遇缺失、损坏、非 `complete` 或集合不一致时必须停止并提示恢复 `/t-design <feature>`。恢复设计时先置 `in_progress`，从 `completed_stacks` 移除失效模块；若共享契约改变，连同受影响的消费者一起移除，先重做生产者。重跑幂等复用有效产物，仅重做受影响模块；旧领域状态不自动迁移，保留后重新规划。
