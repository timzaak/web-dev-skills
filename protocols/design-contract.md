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

## Design Challenge

`/t-design` 划分模块前、`/t-design-check` 复核时，依据需求和实际实现主动检查以下适用项。用失败路径或边界反例验证隐含前提，结论落在对应设计章节，无需另写问答记录。

- 现有能力能否复用或简化方案？新增组件、模块职责和跨模块依赖是否必要？
- 领域术语、状态与权限是否和产品语义一致？公共契约由谁维护，旧消费者如何兼容，信任边界是否变化？
- 数据以谁为准？并发、重复请求、部分失败时如何保证一致性、恢复或回滚？
- 哪些测试能验证关键承诺与失败路径？有哪些风险必须由用户接受？

按 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 的 Decision Interview 处理缺口。产品语义缺失或改变时暂停受影响设计，交回 `/t-prd` 澄清并更新来源后恢复；普通实现取舍由设计方处理。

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
