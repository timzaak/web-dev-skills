---
name: t-init
description: Connect an existing project to generic workflow conventions and optionally add Web Demo infrastructure; does not scaffold a general application or select its technology stack.
argument-hint: "[--web-demo]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
---

# 项目工作流接入

为已有项目建立最小工作流入口与映射配置：不生成应用骨架、不选型技术栈或测试框架、不复制源仓库正文、不写本地 dispatcher 副本或 Markdown 指南索引。仅接受空参数或 `--web-demo`，其余旧参数提示新用法并停止。

## 执行流程

1. **基线探查**：读取 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md` 及项目 `AGENTS.md`、真实脚本、配置与 CI；缺实现或骨架时提示先确定方案，不建模板工程。
2. **运行入口索引**：按 `${T_TOOLS_ROOT}/skills/t-init/references/scripts-setup.md` 从真实入口新建/更新 `scripts/index.md`（缺口如实标注，禁造命令）。`t-push` 依赖本地 `scripts/ci.py`：有明确门禁时建薄入口调用真实命令，否则仅报缺口不自造策略。
3. **映射配置**：运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py`（用户指定路径时传参）校验单一事实源，失败则询问源码路径并在确认前跳过本步报缺口。通过后按 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 与 `${T_TOOLS_ROOT}/skills/t-init/references/project-config-template.md` 确定 `supported_phases`（歧义时 `AskUserQuestion`），幂等写入 `.agents/t-tools.json`（保留 `supported_phases` 与 `custom`）、`.agents/t-tools-source.json`（保留外源键）与根 `.gitignore`；禁写 `.agents/skills/t-tool/`、`.claude/skills/t-tool/`、`.agents/guides/index.md`。
4. **根 `AGENTS.md`**：仅增补 `scripts/index.md`、项目规范索引与 `.agents/t-tools.json` 指针，保留既有约束与忽略规则；仅用户已确认实践可作执行约束，候选知识留草稿。
5. **Web Demo（仅 `--web-demo`）**：按 `${T_TOOLS_ROOT}/skills/t-init/references/demo-template.md` 建独立 `demo/` 包（日志依赖 npm `playwright-unified-logger`），URL/身份/启停/清理由项目事实决定（无默认端口或 DB），登录/数据缺口先询问、不虚构故事。
6. **Demo Runner（按需）**：复制 runner、批次 runner 与 lib 依赖至项目 `scripts/`，不复制预设启停实现；环境由本地 `demo-start.py`/`demo-health.py`/`demo-stop.py` 管理（外部环境用 `--no-auto-env`），契约见 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`。
7. **校验门禁**：核对索引与真实入口一致，重跑按 `${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md` 查漂移（只修索引或报缺口，不改业务代码）；运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-project-config.py --project . --check` 确认 `status: "ok"` 且无路径缺失或协议覆写冲突；Web Demo 运行安装、lint、type-check 与独立 smoke（不替代 `web-demo` 阶段验收），工具缺失或失败须标未验证。

## 收尾与恢复

报告变更、验证与缺口，单列源工作树路径/revision、已确认 `supported_phases`、已启用域、`custom` 保留项、待确认域及 `legacy_artifacts`（非空仅提示迁移与手动删除，禁静默删）。重跑补缺并复核；写入失败保留用户文件、报错位置并可同命令恢复。
