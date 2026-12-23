# 接入 AI 编程工具（ZCode / Codex / Claude Code 等）

本文说明如何把面向游戏开发的 t-tools 工作流集接入支持 skill 目录的 AI 编程工具。

所有工具都从统一的 skill 目录 `~/.agents/skills/` 发现并加载 skill（这是 [open agent skills 生态](https://github.com/vercel-labs/skills) 的约定）。t-tools 不通过插件市场分发：接入方式是在 `~/.agents/skills/` 下放一个**薄路由入口（Thin Dispatcher Skill）**，把 `/t-tool <skill-name>` 路由到本仓库 `git clone` 后的 `skills/<skill-name>/SKILL.md`。

通用工作流与独立导出的 `web-game` 模板统一使用 `--game-demo` 初始化，交付阶段为 `game-demo`。

Game Demo 通过项目适配器执行自动化测试。涉及玩家体验的验收目标时，另行收集真人试玩反馈，保留构建版本与判断依据。

## 设计原理（Design Rationale）

- **单一事实源（Single Source of Truth）**：本仓库的 skill、agent、protocol、guide 只维护一份，通过 `git pull` 更新；`~/.agents/skills/t-tool/` 只是入口，几乎不需要改。
- **路径透传（Path Passthrough）**：dispatcher 把仓库根目录作为 `${T_TOOLS_ROOT}` 注入，skill 体内的 `agents/`、`protocols/`、`guides/`、`templates/`、`scripts/` 等同级资源继续按原本的语义路径解析，不依赖任何插件加载机制。
- **触发稳定（Stable Triggering）**：`description` 里写明 `/t-tool`，模型在用户输入斜杠命令时能稳定识别并调用。

## 前置条件（Prerequisites）

- 已 `git clone` 本仓库到某个固定路径，例如 `~/code/skills` 或 `C:/code/ai/skills`
- 目标 AI 工具支持从 `~/.agents/skills/` 加载 skill（ZCode、Codex、Cursor、Cline 等都支持）
- 已配置 Context7 MCP（见下文 [安装 Context7](#安装-context7)）

## 安装步骤

### 1. 克隆本仓库到固定路径

```bash
git clone <repo-url> ~/code/skills
```

后续所有 `${T_TOOLS_ROOT}` 引用都会指向这个路径，因此应选择一个不会经常移动的位置。下面用 `<CLONE_PATH>` 代指它。

### 2. 创建薄路由入口（Thin Dispatcher Skill）

新建 `~/.agents/skills/t-tool/SKILL.md`，内容如下。把 `<CLONE_PATH>` 替换成上一步的克隆路径（Windows 下用正斜杠 `/`，例如 `C:/code/ai/skills`）：

````markdown
---
name: t-tool
description: Dispatcher for the t-tools workflow suite. Use when the user types "/t-tool <skill-name>".
---

# t-tool — t-tools Dispatcher

Entry point for the **t-tools** workflow suite at `<CLONE_PATH>`. Its skills are not on the tool's load path, so this dispatcher loads and runs them.

## Invocation

```
/t-tool <skill-name> [args...]
```

No argument → run `ls <CLONE_PATH>/skills/` to list available sub-skills, then stop.

## Procedure

1. Read `<CLONE_PATH>/skills/<skill-name>/SKILL.md`. Missing → list the directory and stop.
2. Execute it as the active skill. Substitute `${T_TOOLS_ROOT}` with `<CLONE_PATH>`; sibling resources (`agents/`, `protocols/`, `guides/`, `templates/`, `scripts/`) resolve under the same root.
3. Complete its full flow; do not re-dispatch.
````

`description` 是触发描述（Trigger Description），保留 `/t-tool` 字样即可。

### 3. 配置 Context7 MCP

见下文 [安装 Context7](#安装-context7)。Context7 是必需依赖，未配置会导致 `t-design`、`t-super-run` 等阶段失败。

## 调用方式（Invocation）

所有工具统一用 `/t-tool <skill> [args...]` 触发，参数透传：

```text
/t-tool t-prd user-management
/t-tool t-prd-check user-management
/t-tool t-super-run user-management --phase implementation
```

不带参数运行 `/t-tool` 会列出本仓库 `skills/` 下所有可用子 skill。

## 项目级映射配置（Project-level Mapping Configuration）

在目标项目内运行 `/t-tool t-init` 只落盘两份极简配置文件，不向项目写入 `.agents/skills/t-tool/`、`.claude/skills/t-tool/` 副本或 `.agents/guides/index.md`：

- `.agents/t-tools.json`（提交进 Git，不含本机绝对路径）：按话题/阶段声明本项目应读取哪些 `guides/` 与 `protocols/`（使用 `source:` / `local:` 相对路径），并支持项目本地 `guides` 覆写与 `guides`/`protocols` 追加。
- `.agents/t-tools-source.json`（gitignore，按机器维护）：记录本机 `t-tools` 克隆路径与 `revision`。源根解析顺序为 `T_TOOLS_ROOT` 环境变量 → `.agents/t-tools-source.json`；dispatcher 注入的 `${T_TOOLS_ROOT}` 即克隆路径。

跨工具命令触发统一依赖上文全局 `~/.agents/skills/t-tool/SKILL.md`。配置 Schema、协议保护边界与校验脚本（`scripts/resolve-project-config.py`）见 [project-routing-contract.md](/protocols/project-routing-contract.md)。

## 工作目录约定（Working Directory Convention）

dispatcher skill 不改变工作流对目标项目的运行时约定。在**目标项目根目录**下启动 AI 编程工具，并确保以下目录存在：

- `docs/` — 正式产品文档
- `.ai/` — 工作流产物（PRD 草稿、设计、任务、预览等）

这些路径由 skill 体内的 protocol 约定，与具体 AI 工具无关。

## 子代理加载（Subagent Loading）

AI 编程工具通常不会自动注册源仓库的 `agents/*.md`。本工作流不要求用户额外配置 agent 注册；调用子代理的 skill 会按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 显式注入角色规范（角色注入，Role Injection）。

只要 dispatcher 注入的 `${T_TOOLS_ROOT}` 指向本仓库克隆位置，且仓库内 `agents/` 目录存在，支持 `~/.agents/skills/` 与子代理/任务委派能力的工具即可按同一规则运行。

## 安装 Context7

Context7 提供第三方库的最新版本文档，在 `t-design`、`t-super-run` 等阶段会被查询。它是基于 Streamable HTTP 的 MCP server，通用配置要素：

- Server URL：`https://mcp.context7.com/mcp`
- 鉴权：通过 HTTP header `CONTEXT7_API_KEY` 传入你在 [context7.com](https://context7.com) 申请的 API key

**OpenAI Codex**（CLI / App / VS Code 扩展共享一份配置）：

编辑 `~/.codex/config.toml`：

```toml
[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"
http_headers = { "CONTEXT7_API_KEY" = "ctx7sk-..." }
```

或在 Codex App 里 Settings → MCP Servers → + Add servers。

**其它客户端**（Cursor / Cline / Claude Code / Gemini CLI / ZCode 等）：

各客户端的 MCP 配置位置和写法不同，且会随版本变化。以 Context7 官方文档为准，不依赖本文档的示例：

- Context7 官方仓库：<https://github.com/upstash/context7>
- 各客户端配置索引：<https://context7.com/docs>（左侧 Clients 章节，按客户端查找最新写法）
- Codex 专页：<https://context7.com/docs/clients/codex>

配置后重启客户端，在会话里触发一次库文档查询验证连通性。

## 验证（Verification）

完成上面三步后，在任意目标项目目录下运行：

```
/t-tool
```

应列出 `skills/` 下所有 `t-*` skill。再运行一个轻量命令：

```
/t-tool t-decision demo-feature
```

如果能正常读取 `<CLONE_PATH>/skills/t-decision/SKILL.md` 并按其流程执行，说明 dispatcher、`${T_TOOLS_ROOT}` 替换和 Context7 都已就绪。

## 已验证可用的工具（Verified Tools）

- **ZCode** — 直接支持 `~/.agents/skills/` 加载 skill 和 MCP 配置。
- **OpenAI Codex**（CLI / App）— 支持 `~/.agents/skills/` 加载 skill，以及 `~/.codex/config.toml` 的 MCP 配置。

其它从 `~/.agents/skills/` 加载 skill 的工具（Cursor、Cline 等）原理相同，但未在本项目逐个验证。

## 维护与更新（Maintenance）

- **更新本仓库**：`cd <CLONE_PATH> && git pull`
- **dispatcher skill 几乎不需要改动**，除非本仓库 `skills/` 目录结构发生破坏性变更
- **Context7 连接失败**：先检查 `http_headers` 里的 API key 是否有效，再核对官方文档里该客户端的最新配置写法
