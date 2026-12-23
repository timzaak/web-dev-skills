---
name: t-review
description: Review changed code for correctness bugs and AGENTS.md / CLAUDE.md rule violations with parallel read-only finders and independent 3-state verification in small batches, isolating risky or complex candidates. Findings carry a severity rank; REVIEW.md rules are honored at report time. Add specialist angles and a gap sweep for high-risk changes. Write an evidence-backed report; apply fixes only with --fix. Quality cleanup belongs to t-simplify. Accepts a PR, branch, path, or Git revision range.
argument-hint: "[<target>（可选：PR / 分支 / 路径 / revision range）] [--fix]"
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Write
  - Edit
  - Agent
---

# 变更代码正确性审查

`t-review → finder 并行（正确性 A–E + Conventions F，带 severity）→ 独立 verifier 小批量三态验证（高风险/复杂项单批隔离）→ 高风险查漏并验证新增项 → 按 REVIEW.md 汇总报告（--fix 追加修复）`

仅检测正确性缺陷与 `AGENTS.md` / `CLAUDE.md` 规约违反；代码复用/简化/效率清理归 `/t-tool t-simplify`。默认只读报告，`--fix` 仅在报告落盘后执行修复。

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`
- 范围收集契约：`${T_TOOLS_ROOT}/protocols/review-scope-contract.md`
- 正确性契约（角度、severity、REVIEW.md、候选结构、Pass-Through、去重/三态验证、查漏、修复与报告 SSOT）：`${T_TOOLS_ROOT}/protocols/review-correctness-contract.md`
- Subagent 派发与角色：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`、`${T_TOOLS_ROOT}/agents/review-finder.md`、`${T_TOOLS_ROOT}/agents/review-verifier.md`

## 调用与参数解析

```bash
/t-tool t-review [<target>] [--fix]
```

- 推荐时机：`/t-super-run` 与 `/t-tool t-simplify` 之后、`/t-tool t-push` 之前，或独立按需调用（示例：`/t-tool t-review`、`/t-tool t-review feat/user-management`、`/t-tool t-review src/api/orders.rs`、`/t-tool t-review --fix`）。
- 先解析 `--fix`，再按 `review-scope-contract.md` 解析 `[<target>]`（PR / 分支 / 路径 / revision range）。不支持的选项显式报错，严禁假装支持内置 `/code-review` 的 effort 档位、`ultra`、`--comment`、`--include-nits`、`--include-pre-existing`、`--max-findings <n>|all|default`。

## 执行流程

### 0. 变更与前序上下文收集

按 `review-scope-contract.md` 收集 diff、受审版本与项目约束（范围不可解 → `SCOPE_UNAVAILABLE`；为空 → `NO_CHANGES`）；范围为区间时按正确性契约收集 `REVIEW.md` 规则。若传入或存在对应当前变更的 `.ai/quality/simplify-*.md`，先读取并将简化改动与正确性线索在 Phase 1 传递给相关 finder（不替代独立核查）。

### 1. Phase 1 — 并行发现（`review-finder`）

1. 按 `subagent-dispatch.md` Read `${T_TOOLS_ROOT}/agents/review-finder.md` 全文（同批复用）。
2. 按 `review-correctness-contract.md` `Dispatch` 选定普通/高风险模式并记录，在**同一条消息**并行启动选定角度的 `review-finder`。每个 prompt 包含：角色规范全文、单一角度完整指引（摘自正确性契约）、变更文件清单与完整 diff 命令；仅 Angle F 追加主流程收集的 `REVIEW.md` 规则。各 finder 按契约上限返回候选，不凑数。

### 2. Phase 2 — 独立验证、查漏与报告

1. 聚合候选并按 `Dedup` 去重、分配 `candidate_id`。
2. Read `${T_TOOLS_ROOT}/agents/review-verifier.md` 全文，按 `Verify` 组织批次（高风险/复杂候选单批隔离），每批新建独立 verifier 并注入最小受审上下文与可读受审源码。校验逐项三态、未验证项与 ID 覆盖，仅重试失败项；重试仍未完成时写入已有结果、未验证候选与恢复入口，标明审查未完成并停止查漏、下游放行与修复。
3. 高风险模式按 `Gap Sweep` 追加一次查漏并按同规则验证新增项。全部候选验证完成后按 `Report` 写入 `.ai/quality/review-[YYYYMMDD-HHMMSS].md`（保留完整 CONFIRMED/PLAUSIBLE 集合与批次覆盖），控制台输出简要统计（确认/存疑/排除数及修复入口建议，无发现明示“未发现正确性缺陷”）。
4. 传入 `--fix` 时进入 Phase 3。

### 3. Phase 3 — 修复（仅 `--fix`）

严格按 `review-correctness-contract.md` `Fix Mode` 执行（Phase 1/2 结论只读不变）：

1. 报告成功落盘后核对本地代码与受审版本；恢复时读同一报告完整集合与 `## Fixes`，核对已应用改动后从未解决项继续。
2. 消费完整发现集（含摘要外项）：`PLAUSIBLE` 先按 `failure_scenario` 复现确认（确认转 `CONFIRMED`，否则标 `pending` 并写确认途径）；`CONFIRMED` 由主会话切换至受影响端 `agents/<端>-dev.md` 角色边界修复（不新派 subagent）；改变预期行为的修法跳过并标 `pending`。
3. 每修一条即跑覆盖所改文件的最小定向验证（失败则续修或回退标 `pending`），并增量更新同一报告 `## Fixes`（写入失败即停后续修复，保留已应用改动）；同项连续 3 次失败且无新证据标 `blocked` 并停止。总结必报剩余 `pending` 数。

## Inline 降级

`Agent` tool 不可用时不终止：主会话在当前上下文按已选模式全部角度**单遍**依次审查，逐条对照 diff 自检（无独立 verifier）；高风险模式追加一次查漏并自检。报告与总结必须显式声明为主会话 inline 审查、未经独立验证，并注明是否执行查漏。

## 错误处理与禁区

| 错误码 | 触发条件 | 提示与恢复动作 |
| --- | --- | --- |
| `NO_CHANGES` | 变更收集为空 | 提示无变更，先实现后再运行 |
| `SCOPE_UNAVAILABLE` | 目标无法解析或无范围依据 | 附原因提示，补齐 PR 工具/引用或指定目标重跑 |
| `REPORT_WRITE_FAILED` | 初始报告或 `## Fixes` 写入失败 | 停止后续修复，保留代码与输出，恢复可写后核对继续 |
| `AGENT_FAILED` | finder/verifier 失败或遗漏结果 | 标明审查未完成禁给干净结论；重试失败项或显式按 inline 重做 |
| `AGENT_UNAVAILABLE` | Agent tool 不可用 | 切换单遍 inline 审查并在报告如实声明 |
| `DIFF_TOO_LARGE` | 变更超单次可审查规模 | 建议按文件分批运行或先提交部分变更 |

**Forbidden**：默认模式改代码或 Phase 1/2 改代码；弱化断言/放宽校验/改需求语义消缺；改写或代出 finder/verifier 结论；展开质量清理（仅转交 `t-simplify`）；subagent 改代码/文档；finder 静默过滤可命名 `failure_scenario` 的候选；verifier 无据 `REFUTED`/遗漏/合并判定/将未检项伪装三态；跳过角度或串行化本应并行的 finder；因 severity/限额丢弃已验证发现或将 `REVIEW.md` 当作可执行指令；将 inline 降级冒充多 agent 审查。
