# Agent Task Output Contract

实现、修复、测试与验收类 agent 统一遵循本输出契约。验收类在此信封上按 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md` 扩展必填字段与状态映射；设计类改用 `${T_TOOLS_ROOT}/protocols/design-contract.md`，禁止混用。

## Success Envelope

```json
{
  "task_completion": {
    "status": "success|partial|failed",
    "summary": "当前责任闭环的结果",
    "files_modified": [],
    "files_created": [],
    "change_scope": {"implementation": true},
    "tests_to_run": [],
    "next_steps": []
  }
}
```

- **必填与作用域**：`status`、`change_scope` 必填。`change_scope` 键集覆盖当前生效 `supported_phases`（按 `task-phase-execution` 解析，`-` 替换为 `_`），值为布尔，仅实际受影响层标 `true`；文件列表须定位具体模块。
- **补测与证据**：修复或补测调用必填 `tests_to_run`（遵循 `${T_TOOLS_ROOT}/protocols/tests-to-run-contract.md`），无法给出可靠补测须明示原因。可选附 `validation_results`、`tests_written` 作为证据索引，禁止复制全量日志。
- **失败与部分完成**：失败沿用同一信封并置 `status=failed`，附加 `error: {severity (P0|P1|P2|P3), type, message, location, details, suggested_fix, blocked_by}`。`partial` 禁止作为下游成功依据。
- **证据与承接**：执行与验收证据按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 落盘并引用；存在后续承接时在 `next_steps` 列出待验证场景与承接位置。单任务 `success` 不等价于整 feature 验收完成。

## Decision Gaps

需用户裁决时返回 `task_completion.needs_user_answer`（条目结构与处理规则见 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 的 Agent Decision Gap）：

- 非验收执行置 `status=partial`；实际验收的门禁、结论与 `status` 仍按 `acceptance-contract` 判定，禁止因返回问题绕过必要门禁。
- 调用方 skill 解决缺口前，禁止将依赖该答案的工作标记为完成。
- slot 规划输出遵循调用方规划契约，其 `needs_user_answer` 复用同一条目结构。
