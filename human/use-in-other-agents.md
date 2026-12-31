# 接入 AI 编程工具（ZCode / Codex / Claude Code 等）

本文说明如何把 t-tools 工作流集接入支持 skill 目录的 AI 编程工具。

所有工具都从统一的 skill 目录 `~/.agents/skills/` 发现并加载 skill（这是 [open agent skills 生态](https://github.com/vercel-labs/skills) 的约定）。t-tools 不通过插件市场分发：接入方式是在 `~/.agents/skills/` 下放一个**薄路由 skill**，把 `/t-tool <skill-name>` 路由到本仓库 `git clone` 后的 `skills/<skill-name>/SKILL.md`。

运行 `/t-tool t-pr` 可直接从未提交的变更开始。它先切到新功能分支或复用当前功能分支，再调用 `/t-tool t-push` 完成注释清理、本地 CI、提交和推送，确认成功后进入 PR 流程。只需提交推送时单独运行 `/t-tool t-push`。

例如，`/t-tool t-release 0.8.4-rc` 发布候选版，`/t-tool t-release 0.8.4` 发布正式版。

## 为什么这样设计

- **单一事实源**:本仓库的 skill、agent、protocol、guide 只维护一份,通过 `git pull` 更新。`~/.agents/skills/t-tool/` 只是入口,几乎不需要改。
- **路径透传**:dispatcher 把仓库根目录作为 `${T_TOOLS_ROOT}` 注入,skill 体内的 `agents/`、`protocols/`、`guides/`、`templates/`、`scripts/` 等同级资源继续按原本的语义路径解析,不依赖任何插件加载机制。
- **触发稳定**:`description` 里写明 `/t-tool`,模型在用户输入斜杠命令时能稳定识别并调用。

## 前置条件

- 已 `git clone` 本仓库到某个固定路径,例如 `~/code/skills` 或 `C:/code/ai/skills`
- 目标 AI 工具支持从 `~/.agents/skills/` 加载 skill(ZCode、Codex、Cursor、Cline 等都支持)
- 已配置 Context7 MCP(见下文 [安装 Context7](#安装-context7))

## 安装步骤

### 1. 克隆本仓库到固定路径

```bash
git clone <repo-url> ~/code/skills
```

后续所有 `${T_TOOLS_ROOT}` 引用都会指向这个路径，所以选一个不会经常移动的位置。下面用 `<CLONE_PATH>` 代指它。

### 2. 创建 dispatcher skill

新建 `~/.agents/skills/t-tool/SKILL.md`，内容如下。把 `<CLONE_PATH>` 替换成上一步的克隆路径(Windows 下用正斜杠 `/`，例如 `C:/code/ai/skills`):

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

`description` 是触发条件,保留 `/t-tool` 字样即可。

### 3. 配置 Context7 MCP

见下文 [安装 Context7](#安装-context7)。Context7 是必需依赖,不配会导致 `t-design`、`t-run` 等阶段失败。

## 调用方式

所有工具统一用 `/t-tool <skill> [args...]` 触发，参数透传：

```text
/t-tool t-prd user-management
/t-tool t-design user-management
/t-tool t-run user-management --phase implementation
```

从立项到设计，AI 先查事实，再按依赖分轮提问。可按编号回答或明确接受全部推荐。工具不支持多题时可拆批，没有提问工具时直接在对话中回答。

`/t-tool t-doc user-management` 自动拟定大纲并直接覆盖本次范围内的已有教程，无需确认，随后本地检查文风并按语言联网复核，支持仅离线检查。需要离线时在请求中注明“仅本地检查文风”。中文可按[朱雀接入说明](../protocols/doc-ai-flavor-gate.md)配置 kyz 代理，密钥由代理注入。

计划和执行统一使用 `t-run`，重跑可恢复。涉及交互时，先跑 `/t-tool t-run user-management --phase ux-walkthrough` 完成 AI 浏览器 UX 验收，再跑 `/t-tool t-run user-management --phase web-demo`。

不带参数运行 `/t-tool` 会列出本仓库 `skills/` 下所有可用子 skill。

## 项目级映射配置

在目标项目内运行 `/t-tool t-init` 只落盘两份极简配置文件，不再向项目写入 `.agents/skills/t-tool/`、`.claude/skills/t-tool/` 副本或 `.agents/guides/index.md`：

- `.agents/t-tools.json`（提交进 Git，不含本机绝对路径）：按话题/阶段声明本项目应读取哪些 `guides/` 与 `protocols/`（使用 `source:` / `local:` 相对路径），并支持项目本地 `guides` 覆写与 `guides`/`protocols` 追加。
- `.agents/t-tools-source.json`（gitignore，按机器维护）：记录本机 `t-tools` 克隆路径与 `revision`。源根解析顺序为 `T_TOOLS_ROOT` 环境变量 → `.agents/t-tools-source.json`；dispatcher 注入的 `${T_TOOLS_ROOT}` 即克隆路径。

跨工具命令触发统一依赖上文全局 `~/.agents/skills/t-tool/SKILL.md`。配置 Schema、协议保护边界与校验脚本（`scripts/resolve-project-config.py`）见 [project-routing-contract.md](/protocols/project-routing-contract.md)。

## 工作目录约定

dispatcher skill 不改变工作流对目标项目的运行时约定。在**目标项目根目录**下启动 AI 编程工具,确保以下目录存在:

- `docs/` — 正式产品文档
- `.ai/` — 工作流产物(PRD 草稿、设计、任务、预览等)

这些路径由 skill 体内的 protocol 约定,与具体 AI 工具无关。

## Sub-Agent 的加载

AI 编程工具通常不会自动注册源仓库的 `agents/*.md`。本工作流不要求用户额外配置 agent 注册；调用子 agent 的 skill 会按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 显式注入角色规范。

只要 dispatcher 注入的 `${T_TOOLS_ROOT}` 指向本仓库克隆位置，且仓库内 `agents/` 目录存在，支持 `~/.agents/skills/` 与子 agent/任务委派能力的工具即可按同一规则运行。

## 安装 Context7

Context7 提供第三方库的最新版本文档,在 `t-design`、`t-run` 等阶段会被查询。它是一个基于 Streamable HTTP 的 MCP server,通用配置要素:

- Server URL:`https://mcp.context7.com/mcp`
- 鉴权:通过 HTTP header `CONTEXT7_API_KEY` 传入你在 [context7.com](https://context7.com) 申请的 API key

**OpenAI Codex**(CLI / App / VS Code 扩展共享一份配置):

编辑 `~/.codex/config.toml`:

```toml
[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"
http_headers = { "CONTEXT7_API_KEY" = "ctx7sk-..." }
```

或在 Codex App 里 Settings → MCP Servers → + Add servers。

**其它客户端**(Cursor / Cline / Claude Code / Gemini CLI / ZCode 等):

各客户端的 MCP 配置位置和写法不同,且会随版本变化。请以 Context7 官方文档为准,而不是依赖本文档的示例:

- Context7 官方仓库:<https://github.com/upstash/context7>
- 各客户端配置索引:<https://context7.com/docs>(左侧 Clients 章节,按客户端查找最新写法)
- Codex 专页:<https://context7.com/docs/clients/codex>

配置后重启客户端,在会话里触发一次库文档查询验证连通性。

## 验证


完成上面三步后,在任意目标项目目录下运行:

```
/t-tool
```

输出应与 `<CLONE_PATH>/skills/` 下的 `t-*` 目录列表一致。

## 已验证可用的工具

- **ZCode** — 直接支持 `~/.agents/skills/` 加载 skill 和 MCP 配置。
- **OpenAI Codex**(CLI / App)— 支持 `~/.agents/skills/` 加载 skill,以及 `~/.codex/config.toml` 的 MCP 配置。

其它从 `~/.agents/skills/` 加载 skill 的工具(Cursor、Cline 等)原理相同,但未在本项目逐个验证。

## 维护与更新

- **更新本仓库**:`cd <CLONE_PATH> && git pull`
- **dispatcher skill 几乎不需要改动**,除非本仓库 `skills/` 目录结构发生破坏性变更
- **Context7 连接失败**:先检查 `http_headers` 里的 API key 是否有效,再核对官方文档里该客户端的最新配置写法

## 可选领域资源

从[模板目录](../templates/index.md)选择模块，在源码根运行 `python scripts/export-template.py export <id> --output <仓库外新目录>`。后端按技术栈选择 `rust-backend` 或 `java-backend`，Web 管理后台另选 `react-admin`。在所用工具中按导出目录的 README 选取任务需要的材料，导出不会改变工具配置。
