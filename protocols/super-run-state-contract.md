# t-run State And Execution Contract

`dev`/`test` 由主会话按角色规范执行，`accept` 派发只读 subagent，以 `.state.json` 为恢复 SSOT。

## Runtime Artifacts

```text
.ai/super-run/<feature>/
├── .state.json   # 状态唯一事实源
└── <phase>.md    # 目标级阶段计划
```

仅创建本次显式请求且适用 phase 对应的 `<phase>.md`。

## Supported Phases And Tasks

- 解析/校验 phase 时读 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 `Phases`（取 `supported_phases`、阶段分类与 `active_phases` 启用规则）；规划 task 时读其 `Slot Order`、`Design Inputs`、`Role Mapping`。共用设计或角色的 phase 仍各自维护独立计划与状态。
- **Test 任务判定**：按 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 判断是否需测试角色编写测试用例、fixture/helper 或专项验证脚本。仅运行现有测试/编译/类型检查/构建时，计划与 state 均不含 `test` task（计划记录原因、dev 至少一项可执行验证及待承接场景）；dev 发现确需测试编写时在 accept 前更新计划和 state 插入 `test`。accept 按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 独立复核有效证据与行为承接；阶段结束报告未完成业务验收，最终承接阶段核对全部必要场景。
- **单次单阶段约束**：`--phase` 必填，单次调用仅执行请求的单个 phase；`phases` 仅含已规划 active phase，不预生成其他阶段。`current_phase` 指向本次请求 phase，聚合为 `completed | skipped` 后置 `null`，不自动推进下一阶段：
  1. 首次规划从设计与需求来源识别 `active_phases`；请求 phase 不在其中则终止，严禁编造交付范围。
  2. 请求 phase 已为 `completed | skipped` 时，先按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 核对证据适用性；有效则报告结果与待承接验证（不重跑、不切其他 phase）；输入变化时仅重开受影响 task 及其验收。
  3. 请求 phase 完成后停止调用并报告剩余未完成 phase，由用户再次显式 `--phase` 启动。

## State Shape

```json
{
  "feature": "sample-feature",
  "current_phase": "implementation",
  "active_phases": ["implementation", "ux-walkthrough", "web-demo"],
  "phases": {
    "implementation": {
      "status": "pending",
      "plan": ".ai/super-run/sample-feature/implementation.md",
      "validation_revision": 0,
      "tasks": {
        "dev": {
          "status": "completed",
          "agent_spec": "${T_TOOLS_ROOT}/agents/project-dev.md",
          "references": [
            "${T_TOOLS_ROOT}/guides/core/quality.md",
            "${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md"
          ],
          "evidence": ["src/..."]
        },
        "accept": {
          "status": "pending",
          "agent_spec": "${T_TOOLS_ROOT}/agents/project-accept.md",
          "references": [],
          "evidence": []
        }
      }
    }
  },
  "sources": {
    "design": {
      "main": ".ai/design/sample-feature.md",
      "documents": [
        ".ai/design/sample-feature.md",
        ".ai/design/sample-feature/processor.md",
        ".ai/design/sample-feature/adapter.md"
      ]
    },
    "requirements": [],
    "decisions": [],
    "research": []
  }
}
```

| 字段 | 约束与不变量 |
| --- | --- |
| `feature` | 必填非空字符串，必须与请求目录一致 |
| `current_phase` | 请求中的 active phase 或 `null`（聚合为 `completed`/`skipped` 后置 `null`） |
| `active_phases` | 非空无重复的 supported phase 字符串列表 |
| `phases.<phase>` | 仅含 `active_phases` 已规划成员；含非空 `plan`、合法 `status`、`tasks`（必含 `dev`/`accept`，仅实现阶段可含 `test`）、`validation_revision`（初始缺省 `0`，非负整数，禁布尔） |
| `tasks.<task>` | 必填 `status`、非空字符串 `agent_spec`、字符串列表 `references`/`evidence`；失败/阻塞增 `last_error`；`failures_without_progress`（初始缺省 `0`，非负整数禁布尔）及失败签名/证据持久化于当前 task，仅实质进展后清零 |
| `sources` | `sources.design` 必含 `main` 与非空 `documents` 列表；`requirements`/`decisions`/`research` 为列表 |

- **严格校验不变量**：不记录任何时间类元数据；仅接受上述 `phase -> tasks` 结构，遇旧版 item/slots 结构或损坏 JSON 立即停止并保留原目录（不自动转换，不凭旧状态推定已完成，恢复方案需用户确认）。`completed`/`skipped` 的 `evidence` 不可为空（分别指向完成或不适用依据），但非空不等于有效，执行时仍须按验证证据协议复核。`phase.status` 须与 task 聚合一致，`accept` 不可单独 `skipped`。任意非法字段返回具体错误，不得视作新 phase 或已完成。

## Design Source Gate

首次规划、恢复及每个 task 开始前运行：

```bash
python "${T_TOOLS_ROOT}/scripts/check-design.py" ".ai/design/<feature>.md" --require-complete --json
```

- 校验失败或设计未 `complete` -> 停止，不执行 task。首次规划将 `design_documents` 写入 `sources.design`。
- **来源漂移处理**：恢复/task 前核对 `design_documents` 与 `sources.design.documents` 一致（用户声明设计修改或计划与设计明显不符亦同）。集合变化时重读设计覆盖矩阵、Operation ID、文件影响与 Decision Trace，更新 phase 计划、重开受影响 task 后再写新列表；无法确定影响范围时停止请用户裁决。合法已删 `DELETE` 目标不阻塞恢复，已执行操作按工作区与有效证据核对。PRD/Decision/测试/配置/环境变化另按 `verification-evidence-contract` 判失效。

## Status Rules

- **状态枚举**：`pending`（未执行）、`in_progress`（已开始未获完成证据）、`failed`（可自动修复的尝试失败）、`blocked`（需用户决策/权限/外部条件）、`completed`（交付物与本 task 验证均完成）、`skipped`（有证据证明不适用）。
- **状态写入与持久化**：执行前先写 `in_progress`；成功后写 `completed`、清除旧 `last_error` 并追加证据；失败先写 `failed` + `last_error` 再决定修复或转 `blocked`。写入失败重试一次，仍败即停。
- **调度与聚合优先级**：按 `dev -> test（适用时）-> accept` 取首个未完成 task；前序 `blocked` 未解除则停止，不可越过。状态变更后立即聚合 phase：`blocked` > `failed` > `in_progress` > `pending` >（全部 `skipped` -> `skipped`）> `completed`。`accept` 不可单独 `skipped`，仅整 phase 具不适用依据且全 task `skipped` 时允许。
- **证据失效与单调递增版本号**：按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 发现证据缺失或失效时，将受影响 `completed` task、对应 `accept` 及失效下游验证重开为 `pending`，记录原因并重新聚合（无关 task 不变，不执行未请求 phase；`skipped` 复核不适用依据）。因输入变化、缺失/失效证据或验收拒绝重开已完成/跳过 task 时，同一次写入将对应 phase 的 `validation_revision` 加 1（同轮失效仅加一次；例行重试、`in_progress` 恢复或状态聚合不递增；修复重验后保留新值不归零）。
- **中断恢复**：恢复 `in_progress` task 时先核对工作区、已有交付物与证据，从未满足完成条件继续；严禁将中断视作成功或无条件重复有副作用动作。

## Phase Plan Contract

`<phase>.md` 仅包含：phase 目标/范围/完成条件与恢复进度（Demo 按阶段协议「AI UX 体验门禁（Demo 前置）」补充 `ux-walkthrough` 验收依据）；`Source Trace`（实际读取的设计、PRD、用户故事、Decision Brief/Log、技术预研与项目事实）；`Decision Trace`（影响本 phase 的 Active Decision 及落点）；task 表（`task | goal | agent spec | related documents | deliverable | validation`）；验证责任表及上游待验证场景（按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`，无行为验证时记适用性依据）；必要恢复说明与上游 handoff。

- Web Demo 在验证责任表下用 `### Expected Test Manifest` 列出测试文件、反引号标记的用例标题、故事与定向命令。可用 `uv run ${T_TOOLS_ROOT}/scripts/check-test-runner-coverage.py <feature>` 静态核对，不能替代执行。
- 每个 task 为单一目标级闭环；`related documents` 须写出具体路径（覆盖 `Design Inputs`、`Phase Resources` 命中项及 agent Read Order 实需文件），禁止写“按需阅读相关指南”。
- 采用 outcome-first 结构（层级、完成条件、约束、证据入口、停止规则），不预写可从仓库判断的逐步操作；例行调用不写长篇过程日志。
- 恢复时重读上游来源：影响未执行 task 则更新计划与状态；使已完成工作失效则重开受影响 task 及已规划下游 task 并记录原因。

## Phase Resources

规划时将命中资源写入 `related documents`，执行该 task 前读取（不跨阶段预载）。诊断规范用于将失败归因至测试资产或生产端，再由主会话切换对应 dev 规范修复（见 `Test And Acceptance Loop`）：

| 条件 | 必需资源 |
| --- | --- |
| `ux-walkthrough/dev` | `${T_TOOLS_ROOT}/guides/product/ux.md` |
| `web-demo/dev` | `${T_TOOLS_ROOT}/agents/web-demo-diagnose.md` |

浏览器现场工具用于 `ux-walkthrough` 真实交互走查与证据采集；刷新项目环境须由主会话在授权范围内按项目入口执行。

## Role Loading And Accept Dispatch

- **dev/test（主会话执行）**：不调用 `Agent` 等 subagent 工具，不适用 `subagent-dispatch.md` prompt 注入。每 task 开始前主会话必做：1. 读取 `agent_spec` 全文作当前角色边界；2. 按 Read Order 读取关联文档；3. 仅加载本 task 所需上下文；4. 完成后写入状态、证据、剩余风险与 handoff 再切换角色。
- **accept（独立只读 subagent）**：到达执行位时按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 串行派发（一次仅一个）：
  1. 读 `agent_spec` 全文注入为 `# Agent Role:`，追加最小上下文：设计主文档与分端设计、模块唯一契约源、改动范围与上游 handoff、dev/test 证据入口、验证责任表与上游待验证场景，以及 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md`。
  2. 先写 `in_progress` 再派发；subagent 遵循公共只读边界，不读写 `.state.json`。
  3. 主会话按 `acceptance-contract.md` 校验返回与本轮报告，不代出、改写或降级：两个通过结论 -> `completed` 并追加报告路径至 `evidence`；`REJECTED` -> 按证据重开 `dev` 或 `test` 且 `accept` 重置 `pending`，修复重测后重派。
  4. 缺环境/设备/用户裁决按 `Failure Rules` 记 `blocked` 与解除条件，不空转重派。派发失败或未产出有效报告/结论 -> `accept` 写 `failed` + `last_error` 后重派，连续 3 次无有效结论转 `blocked`。
  5. 恢复 `in_progress` 的 `accept` 时先确认旧 subagent 已结束（仍在运行则等待，禁止并发派第二个）；已中断且无有效结果则重派，禁视作通过。

## Test And Acceptance Loop

- 实现阶段 `test` 按 `project-test` 规范完成测试资产与定向执行（命令取自目标项目真实入口）。发现生产缺陷时，在当前 `test` task 记录失败证据，主会话切 dev 规范修复后再切回测试边界重跑受影响测试；测试角色不接管生产修复，严禁弱化断言、权限预期或业务规则。修复影响已有验证或其他 phase 时按证据失效规则重开并报告恢复入口，不自动跑其他 phase。
- `ux-walkthrough/dev` 承担 AI 浏览器走查与证据采集（无 `test` task，不改源码/E2E）；缺陷记 `failed` 交回实现阶段修复，语义缺口记 `blocked` + `needs_user_answer`。
- `web-demo/dev` 统一承担 Playwright 资产维护与定向执行（无独立 `test` task）；失败时读 `web-demo-diagnose` 归因，再切对应 dev 规范修复并补跑底层定向测试。
- `accept` 由只读 subagent 执行，允许写验收报告，禁止改生产代码或测试伪造通过；拒绝后重开 `dev` 或已规划 `test`、重置 `accept=pending`，循环至通过或 `blocked`。

## Failure Rules

| 条件 | 处置 |
| --- | --- |
| `--phase` 缺失 / 非法 / 不适用 | 终止并提示 `--phase <phase>` 用法或按 `task-phase-execution` 的 `Phases` 列出可选阶段 |
| 设计缺失 / 未完成 / `check-design.py` 失败 | 终止并提示运行或恢复 `/t-design <feature>` |
| `.state.json` 损坏或结构非法 | 停止并报告具体非法字段，禁止覆盖原文件 |
| 需求来源或 Active Decision 冲突 | 写 `blocked`，按 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md` 处理 |
| 验证命令不存在 | 从项目配置与脚本查明真实入口；无入口则写 `blocked`，禁止编造 |
| `accept` 缺环境/设备/账号/工具/用户裁决 | 保留拒绝报告与证据，`accept`/phase 写 `blocked` 并列解除条件；不重开无缺陷 `dev`/`test`，不以重派代解阻 |
| 自动修复连续 3 次相同失败且无新证据 | 保留失败证据转 `blocked`（熔断计数跨恢复保留；重派 `accept` 或切换角色不清零，无实际修复或新诊断证据不重置） |
