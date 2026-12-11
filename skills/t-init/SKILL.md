---
name: t-init
description: Connect an existing project to generic workflow conventions, optionally adding Web Demo infrastructure, or set up pi coding agent extension/package development infrastructure; does not scaffold a general application or select its technology stack.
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

在当前已有项目中建立最小工作流入口和极简映射配置；不生成应用骨架，不选择语言、架构或测试框架，不复制插件正文，也不向项目写入 dispatcher 副本或 Markdown 指南索引。只接受空参数或 --web-demo，其他旧初始化参数给出新用法并停止。

pi 场景路由：用户请求初始化 pi extension/package 或 skill/prompt/theme 资源开发（提到 pi、extension 包、`.pi/` 资源），或工作区存在 pi 开发标记时，仅读取并执行 [pi 初始化流程](${CLAUDE_PLUGIN_ROOT}/skills/t-init/references/pi-init.md)，完成后返回，不执行下文接入步骤。pi 开发标记指根 `package.json` 有对象型 `pi` 字段或 `keywords` 含 `pi-package`，或 `.pi/` 内存在 `extensions/`、`skills/`、`prompts/`、`themes/` 资源目录（定义见 `${CLAUDE_PLUGIN_ROOT}/protocols/pi-project-contract.md`）；`.pi/` 仅含 `settings.json` 等本机工具配置（如指向外部包）不构成 pi 场景，按通用接入流程处理。pi 目标目录优先采用用户指明值，其次当前目录；场景不明确时用 AskUserQuestion 确认，不按猜测推进。


1. 先读 `${CLAUDE_PLUGIN_ROOT}/protocols/runtime-boundaries.md`、目标项目 AGENTS.md、真实脚本、配置和 CI。没有项目实现或已选骨架时，说明应先确定项目方案；不自动创建模板工程。
2. 读取 `${CLAUDE_PLUGIN_ROOT}/skills/t-init/references/scripts-setup.md`，从真实入口生成或增量更新 scripts/index.md。写明命令、cwd、前置条件、结果与清理位置；没有的入口标明缺口，不生成虚构命令。t-push 需要项目本地 scripts/ci.py；已有明确 CI 门禁时可生成调用这些真实命令的薄入口，未确定时只报告缺口，不自行增加检查策略。
3. 建立极简项目映射配置：运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-ttools-source.py` 验证单一事实源（用户指定源码路径时作为参数传入）；失败时询问源码路径，未确认前跳过本步骤并报告缺口。验证成功后按 `${CLAUDE_PLUGIN_ROOT}/protocols/project-routing-contract.md` 与 `${CLAUDE_PLUGIN_ROOT}/skills/t-init/references/project-config-template.md` 写入或增量合并 `.agents/t-tools.json`（提交进 Git，映射适用的 `guides` 与 `protocols` 并保留 `custom` 节）、`.agents/t-tools-source.json`（本机 gitignore，保留外源键）和根 `.gitignore` 增补；正文不复制，不写入 `.agents/skills/t-tool/`、`.claude/skills/t-tool/` 或 `.agents/guides/index.md`。
4. 根 AGENTS.md 仅增补读取 `scripts/index.md`、项目规范索引与 `.agents/t-tools.json` 的入口；已有约束、用户内容与忽略规则保留，不覆盖重写。只有用户已确认的项目实践可成为执行约束，候选知识保持草稿。
5. --web-demo 时读取 `${CLAUDE_PLUGIN_ROOT}/skills/t-init/references/demo-template.md`，建立独立 demo/ 测试包；日志依赖使用 npm 包 playwright-unified-logger。URL、身份 fixture、启停与清理来自项目事实，无默认应用端口或数据库；模板只取适用部分。对登录/数据准备缺口先询问，不生成假业务故事。
6. 按需复制 Web Demo runner、批次 runner 及其 lib 依赖到目标项目 scripts/。不复制任何预设应用启停实现。环境由项目本地 demo-start.py、demo-health.py、demo-stop.py 管理；已有环境或 fixture 管理时用 --no-auto-env。运行要求见 `${CLAUDE_PLUGIN_ROOT}/protocols/demo-run-repair-contract.md`。
7. 核对索引与实际入口一致；映射配置运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-project-config.py --project . --check`，确认返回 `status: "ok"` 且全部 `source:`/`local:` 路径真实存在、无协议覆写冲突。Web Demo 配置运行安装、lint、type-check 和独立 smoke（仅测试浏览器/日志通路）；真实故事另经 web-demo 阶段验收，不能以 smoke 代替。依赖工具缺失或执行失败明确标未验证，不能报告接入完全成功。

完成时报告变更、验证与缺口，单列源工作树路径与 revision、已启用域、`custom` 保留项、待确认域与旧路由层残留项（`legacy_artifacts` 非空时仅提示迁移与手动移除，不静默删除）；重复执行只补缺失入口并复核已有配置。写入失败保留用户文件，报告失败位置并从同一命令恢复。领域知识沉淀的后续设计见仓库 human/generalization-plan.md；该方案尚未作为新命令实现。
