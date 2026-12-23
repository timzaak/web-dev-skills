---
name: t-init
description: Onboard an existing game project onto the t-tools workflow by writing the minimal runbook index and project routing config, optionally adding Game Demo (automated integration and E2E testing) infrastructure. Use when the user asks to connect, set up, or update workflow integration in an existing project. Does not scaffold an application or choose its engine, language, or tech stack.
argument-hint: "[--game-demo]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
---

# 工作流接入（Workflow Onboarding）

**工作流接入（Workflow Onboarding）**：在已有项目中建立最小工作流入口与项目映射配置。
**项目映射配置（Project Routing Config）**：`.agents/t-tools.json` 与 `.agents/t-tools-source.json` 声明的项目交付阶段与 guides/protocols 映射；只落盘最小配置，不复制源仓库正文。

不生成应用骨架，不选择引擎、语言、架构或测试框架，不向项目写入 dispatcher 副本或 Markdown 指南索引。只接受空参数或 `--game-demo`；其他旧初始化参数给出新用法并停止。

1. 先读 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、目标项目 `AGENTS.md`、真实脚本、配置和 CI。没有项目实现或已选骨架时，说明应先确定项目方案；不自动创建模板工程。
2. 读取 `${T_TOOLS_ROOT}/skills/t-init/references/scripts-setup.md`，从真实入口生成或增量更新 `scripts/index.md`。写明命令、cwd、前置条件、健康检查（Health Check / Doctor：只读检查进程、端口、版本等可用性状态）、结果/证据位置与保留证据的清理边界；没有的入口标明缺口，不生成虚构命令。`t-push` 需要项目本地 `scripts/ci.py`；已有明确 CI 门禁时可生成调用这些真实命令的**薄路由入口（Thin Dispatcher）**（只负责把命令转发到真实实现的轻量入口），未确定时只报告缺口，不自行增加检查策略。
3. 建立项目映射配置：运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py` 验证**单一事实源（Single Source of Truth，SSOT）**（每条规则或数据只在一个权威位置维护；用户指定源码路径时作为参数传入）；失败时询问源码路径，未确认前跳过本步骤并报告缺口。验证成功后按 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 与 `${T_TOOLS_ROOT}/skills/t-init/references/project-config-template.md` 结合项目实际交付面确定 `supported_phases`（如 `client`、`server`、`game-demo`；结构有歧义或无法从代码事实判定时用 `AskUserQuestion` 确认），写入或增量合并 `.agents/t-tools.json`（提交进 Git，声明 `supported_phases`、映射适用的 `guides` 与 `protocols` 并保留已有 `supported_phases` 与 `custom` 节）、`.agents/t-tools-source.json`（本机 gitignore，保留外源键）和根 `.gitignore` 增补；正文不复制。
4. 根 `AGENTS.md` 仅增补读取 `scripts/index.md` 与 `.agents/t-tools.json` 的入口；已有约束、用户内容与忽略规则保留，不覆盖重写。只有用户已确认的项目实践可成为执行约束，候选知识保持草稿。
5. `--game-demo` 时读取 `${T_TOOLS_ROOT}/skills/t-init/references/demo-template.md`，建立独立 `demo/` 游戏自动化集成与端到端测试目录；若为 Web 游戏使用 Playwright + npm 包 `playwright-unified-logger` 作为 `web-playwright` 适配器，其他引擎按适配器约定声明入口命令。入口（URL / 可执行程序 / 场景）、身份或存档 fixture、启停与清理来自项目事实，无默认应用端口或数据库；模板只取适用部分。对登录/存档/数据准备缺口先询问，不生成虚构业务故事。
6. 按需复制 Game Demo runner、批次 runner 及其 `lib` 依赖到目标项目 `scripts/`。不复制任何预设应用或引擎启停实现。环境由项目本地 `demo-start.py`、`demo-health.py`、`demo-stop.py` 管理；已有环境或 fixture 管理时用 `--no-auto-env`。运行要求见 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`。
7. 核对索引与实际入口一致；重复执行时按 `${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md` 检查验证入口是否漂移（只修正索引或报告缺口，不改业务代码）。映射配置运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-project-config.py --project . --check`，确认返回 `status: "ok"` 且全部 `source:`/`local:` 路径真实存在、无协议覆写冲突。Game Demo 配置运行安装、lint、type-check 和独立 smoke（仅测试运行器/引擎/日志通路）；真实游戏故事的自动化测试另经 `game-demo` 阶段验收，不能以 smoke 代替。依赖工具缺失或执行失败明确标未验证，不能报告接入完全成功。

完成时报告变更、验证与缺口，单列源工作树路径与 revision、已确认 `supported_phases`、已启用域、`custom` 保留项与待确认域；重复执行只补缺失入口并复核已有配置。写入失败保留用户文件，报告失败位置并从同一命令恢复。
