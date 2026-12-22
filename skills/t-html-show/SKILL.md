---
name: t-html-show
description: Generate or update an HTML Preview — a low-fidelity prototype rendered from a Markdown document for quick human review — under .ai/preview/. Use when the user wants a visual review page for a document; creating or editing source docs belongs to their own skills (e.g. /t-prd), not this one.
argument-hint: "[document-path]"
allowed-tools:
  - Read
  - Agent
  - Bash
  - mcp__chrome-devtools__new_page
  - mcp__chrome-devtools__take_screenshot
  - mcp__chrome-devtools__list_console_messages
---

# 文档 HTML Preview 生成

**HTML Preview**：源 Markdown 文档的低保真原型（Low-Fidelity Prototype，不追求视觉还原、用于快速评审与反馈的示意稿），写入 `.ai/preview/` 供可视化审阅。本入口把一个 Markdown 文档委派给 `html-show` subagent，生成或更新该页面。

运行时边界统一参考：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`。
内容、路径、检查与打开规则统一以 `${T_TOOLS_ROOT}/protocols/html-show-contract.md` 为准；PRD 额外遵循 `${T_TOOLS_ROOT}/protocols/prd-preview-contract.md`。本 skill 只负责入口校验、委派和结果收口，不重复定义 Preview 规则。

## 使用方式

```bash
/t-html-show <path-to-markdown>
```

参数必须是已存在的 Markdown 文件路径，直接来自 `$ARGUMENTS`；拒绝空参数、非文件路径和包含 `..` 的路径。

不用本命令创建或修改源文档：

- PRD 创建或更新使用 `/t-prd`
- PRD 完整性检查使用 `/t-prd-check`
- 需要改变文档语义时，先修改源文档，再重新生成 Preview

## 工作流程

1. 读取以下文件：
   - `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`
   - `${T_TOOLS_ROOT}/protocols/html-show-contract.md`
   - `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`
   - `${T_TOOLS_ROOT}/agents/html-show.md`
   - PRD 输入额外读取 `${T_TOOLS_ROOT}/protocols/prd-preview-contract.md`
2. 校验 `$ARGUMENTS`，确认源 Markdown 文件存在。
3. 按 `subagent-dispatch.md` 委派 `html-show`：将完整 agent 角色定义注入 prompt，并只追加本次源文档路径。
4. 检查 subagent 返回的 `status`、`preview_path` 和 `check_result`；失败时原样报告具体问题，不宣称已完成。
5. 默认不打开 Preview。报告路径和当前平台的打开命令；仅当用户明确要求打开时，按 `html-show-contract.md` 的「送达验证分级」执行并报告 `open_result`：当前会话可调用 `chrome-devtools` 浏览器工具时走 `verified-render`（`new_page` 打开 `file://` 页、截图留证、检查 console 加载失败），否则运行 `python ${T_TOOLS_ROOT}/scripts/open-preview.py <preview-path> --json` 按返回分级报告；证据不足不得宣称「已打开」。

最小委派上下文：

```text
使用 html-show 生成或更新 HTML Preview。
源文档: <document-path>
```

## 完成输出

向用户报告，第一行给一句话结论，最后一行给唯一的下一步动作（如「打开 Preview，重点审阅 `<区域>`」）：

- `preview_path`
- `doc_type`
- `mode`: `create | update`
- `visualization_type`
- `check_result`
- `open_result`（仅当执行了打开；结构见 `html-show-contract.md` 送达验证分级）
- 打开命令，以及外部依赖所需的安装、构建或启动命令（如有）

若 subagent 返回 `required_doc_updates`，明确说明 Preview 不能代替源文档承载这些语义变更。

## 失败处理（Failure Handling）

- 参数缺失、不是 Markdown 文件路径、包含 `..` 或源文件不存在
- agent 角色未注册或无法委派
- Preview 无法写入或机械检查无法通过
- 打开请求执行失败（命令非零退出或 `open_result.status=failed`）
- 源文档、契约或用户最新意图冲突

发生失败时保留已生成文件，报告原因和路径；不得绕过契约或伪报成功。
