# Task State Contract

## Required Top-Level Shape

以下示例为通用实现阶段；仅包含当前设计启用的 phase 与已规划 slot：

```json
{
  "feature": "sample-feature",
  "phase": "implementation",
  "phases": {
    "implementation": {"status": "pending"}
  },
  "tasks": {
    "implementation": {
      "dev": {
        "status": "pending",
        "manifest": ".ai/task/sample-feature/implementation/dev.md",
        "items": {
          "IM-D01": {"status": "pending", "file": ".ai/task/sample-feature/implementation/dev/IM-D01-implement.md", "agent": "project-dev"}
        }
      },
      "accept": {
        "status": "pending",
        "manifest": ".ai/task/sample-feature/implementation/accept.md",
        "items": {
          "IM-A01": {"status": "pending", "file": ".ai/task/sample-feature/implementation/accept/IM-A01-review.md", "agent": "project-accept"}
        }
      }
    }
  },
  "metadata": {
    "design_document": ".ai/design/sample-feature.md"
  }
}
```

## Item Object

| 字段 | 约束 |
| --- | --- |
| `status` / `file` / `agent` | 必填 |
| `last_error` | 失败时补充 |

严禁写入任何时间类元数据（`generated_at`、`created_at`、`updated_at`、`started_at`、`completed_at`）；规划、失败与完成状态仅由 `status`、目录及 manifest/item 文件存在性表达。

## State Rules

- `phase` 按 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 `Phases` 校验，仅允许其中的 `supported_phases`；`phases` / `tasks` 仅须包含当前 `active_phases`，不强制未启用阶段。
- `status` 枚举：`pending | failed | completed | skipped | generated`（`skipped` = 不适用；`generated` = 已规划未入队）。
- `tasks[phase]` 的必需 slot 与 `test` 启用条件按 `task-phase-execution` 的 `Slot Order` 校验；每个已规划 slot 须有 manifest 及 >= 1 个 item，未规划 `test` slot 不得出现在 `tasks[phase]` 或阶段目录。

## Execution Entry Transition

`generated`（规划完成态）-> `pending`（执行队列态）。`/t-run` 完成目标 phase 的状态、目录、manifest/item 与顺序校验后，选首个 item 前必须执行一次启动归一化：

- 仅对本次目标 phase，将 `tasks[phase][slot].items[*].status == generated` 全量置为 `pending`；保留 `pending | failed | completed | skipped` 原状态，禁借此重置失败或已完成项。
- 按 `Aggregation Rules` 重算目标 phase 全部 slot 与 phase 状态，在启动任何 agent 前一次性持久化至 `.state.json`。
- 写回失败重试一次；仍败则终止且不启动 agent，下次 `/t-run` 从当前持久化状态重新归一化。
- 仅表入队，不表开始执行，不引入 `running` 状态。`/t-task-check` 只校验不迁移；`/t-task` 新建未入队 item 保持 `generated`。

阶段 `completed` 与业务交付之别见 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`；后续行为验证记于现有 index/Handoff，不增状态枚举。

## Evidence Invalidation

重入已执行阶段或交付收尾时按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 核对证据：

- 有效则保留 `completed` 不重跑；`skipped` 仅复核不适用依据，不索要执行日志。
- 证据缺失或输入变化时，将持有失效验证的已完成 item、依赖其结果的已完成下游 item 及对应 `accept` item 重置为 `pending` 并重算 slot/phase（不重置无关项或未执行的 `generated` 项）。
- 由后续 Demo 承接验证时，同步将验证表对应行标为未执行并重开已完成的承接验收；记录失效原因与恢复入口，不自动执行其他 phase。
- 需生产修复时由编排层重开对应 `dev` item，先持久化状态与 Handoff 再启 agent；状态写入失败立即停止，禁以旧 `completed` 返成功。

## Acceptance Result

- `/t-run` 按 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md` 校验返回与报告：仅有效通过结论写 `accept=completed`；有效拒绝保留 `accept=failed`、`last_error` 与 Handoff，按根因重开对应 `dev`/`test` 及失效下游 item 为 `pending`，聚合后停止（同命令重入先修复重测再独立验收）。
- 仅缺环境/设备/用户裁决时，不重开无缺陷 `dev`/`test`，记录解除条件后停止；无效输出记失败，不代出结论。
- `accept` 不可单独 `skipped` 绕过门禁，仅整 phase 具不适用依据且全 item `skipped` 时允许。

## Aggregation Rules

按自上而下优先级首命中聚合：

| 聚合层级 | 优先级规则 | 结果 |
| --- | --- | --- |
| `slot` | 任一 item `failed` | `failed` |
| `slot` | 全部 items `skipped` | `skipped` |
| `slot` | 全部 items 为 `completed`/`skipped` 且 >= 1 个 `completed` | `completed` |
| `slot` | 全部 items 为 `generated`/`skipped` 且 >= 1 个 `generated` | `generated` |
| `slot` | 其他 | `pending` |
| `phase` | 任一 slot `failed` | `failed` |
| `phase` | 全部 slots `skipped` | `skipped` |
| `phase` | 当前 active phase 全部 slots 为 `completed`/`skipped` 且 >= 1 个 `completed` | `completed` |
| `phase` | 全部 slots 为 `generated`/`skipped` 且 >= 1 个 `generated` | `generated` |
| `phase` | 其他 | `pending` |
