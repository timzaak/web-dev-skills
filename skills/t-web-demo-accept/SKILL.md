---
name: t-web-demo-accept
description: Independently accept Web page demos against user stories and execution evidence, then summarize reports. Use after demo development.
argument-hint: "[测试文件路径|角色名|all]"
allowed-tools: [Read, Glob, Grep, Bash, Write, Agent]
---

# Web Demo 验收

- **范围解析**：按文件路径、目标项目实际角色目录或 `all`（留空等同 `all`）解析 `demo/e2e/**/*.e2e.ts`。批量排除 fixture/helper/template 与 `verification/`（独立运行模式与目录边界以项目真实 fixture/任务为准，不按固定领域目录推断）；显式初始化 `verification/` 文件提示走初始化验证入口，不作故事验收；无匹配故事文件报无可验收目标，禁返回通过。
- **契约与故事追溯**：读 `${T_TOOLS_ROOT}/protocols/acceptance-contract.md` 取公共输入、报告、结构化输出与批量结论规则（含 UX 门禁）；按 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md` 的 `Story Traceability` 解析真实故事来源、US ID 与本轮必要场景（不要求先发布草稿）。
- **串行派发与只读核查**：按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 读并注入 `${T_TOOLS_ROOT}/agents/web-demo-accept.md` 全文，逐文件串行派发独立只读 accept subagent，仅传入当前文件相关的目标、feature/设计、故事映射、dev/test 原始证据入口、验证责任表与上游待验证场景。本轮变更含用户可见面时，一并注入对应 PRD 的 UX 子节（「前端/交互约束」体验小节与故事体验场景，`.ai/` 或 `docs/` 按 Story Traceability 取真实来源）与 `${T_TOOLS_ROOT}/guides/product/ux.md` 可测指标表，供 agent 按 `acceptance-contract.md` UX 门禁逐项核查出结论；无用户可见面时门禁标 `not_applicable` 并附范围依据。由 agent 按领域 guide 核查真实类型检查入口、整文件运行与门禁，复用有效证据并仅补缺失/失效验证（入口不另抄命令或清单）。
- **校验、恢复与输出**：按公共协议校验返回与报告；拒绝记责任与缺口，禁改源码或自动修复；中断先确认旧 agent 已结束并核对已落盘结果再重派。批量对有效拒绝继续后续文件并写汇总报告合并问题与待承接场景（派发失败或无效返回记验收未完成，批次不得通过）；单文件原样返回该 agent 的结构化结论与报告路径，禁改写。
