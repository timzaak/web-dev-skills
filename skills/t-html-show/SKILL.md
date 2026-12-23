---
name: t-html-show
description: Generate or update an HTML Preview for a Markdown document.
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

将单个 Markdown 文档委派给 `html-show` subagent，在 `.ai/preview/` 生成或更新可视化审阅页。本 skill 仅负责入口校验、委派与结果收口，不修改源文档、不复述契约细节。

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`
- 通用 Preview 契约（路径、内容、检查与打开分级）：`${T_TOOLS_ROOT}/protocols/html-show-contract.md`
- PRD 附加规则：`${T_TOOLS_ROOT}/protocols/prd-preview-contract.md`
- 委派协议与角色：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`、`${T_TOOLS_ROOT}/agents/html-show.md`

## 入口与参数门禁

```bash
/t-html-show <path-to-markdown>
```

- `$ARGUMENTS` 必须为已存在的 Markdown 文件路径；拒绝空参数、非文件路径及含 `..` 的路径。
- 边界消歧：创建/更新 PRD 用 `/t-prd`，PRD 质量检查用 `/t-prd-check`；改变文档语义时先改源文档再重生成 Preview。

## 执行流程

1. 读取上述运行时边界、通用契约、委派协议与 `html-show` 角色定义；输入为 PRD 时追加读取 `prd-preview-contract.md`。
2. 校验 `$ARGUMENTS` 合法且源 Markdown 文件存在。
3. 按 `subagent-dispatch.md` 委派 `html-show`：注入完整角色定义，仅附最小委派上下文：
   ```text
   使用 html-show 生成或更新 HTML Preview。
   源文档: <document-path>
   ```
4. 核验返回的 `status`、`preview_path` 与 `check_result`；任一失败原样报告问题，禁止宣称完成。
5. 默认不自动打开，仅报告路径与当前平台打开命令。仅当用户明确要求打开时，按 `html-show-contract.md`「送达验证分级」执行并报告 `open_result`：当前会话具备 `chrome-devtools` 工具时走 `verified-render`（`new_page` 打开 `file://`、截图留证、检查 console 加载失败）；否则执行 `python ${T_TOOLS_ROOT}/scripts/open-preview.py <preview-path> --json` 按返回分级报告。证据不足禁止宣称“已打开”。

## 输出与失败处理

- **完成输出**：首行给一句话结论，末行给唯一后续动作（如“打开 Preview，重点审阅 `<区域>`”）；正文明列 `preview_path`、`doc_type`、`mode`（`create | update`）、`visualization_type`、`check_result`、`open_result`（仅执行打开时）、打开命令及外部依赖安装/构建/启动命令（如有）。若返回 `required_doc_updates`，须声明 Preview 不能替代源文档承载语义变更。
- **失败条件**：参数非法/缺省/含 `..`/源文件不存在；agent 未注册或委派失败；Preview 写入或机械检查失败；打开请求失败（非零退出或 `open_result.status=failed`）；源文档、契约或用户最新意图冲突。
- **失败处置**：保留已生成文件，报告原因与路径，禁止绕过契约或伪报成功。
