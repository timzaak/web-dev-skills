---
name: t-push
description: Clean up comments in changed files, summarize the cleaned git diff into a Conventional Commits message, run affected-area local CI through the push script, then commit and push the target branch. Use when the user asks to commit or push changes with local CI first. Correctness review belongs to t-review, quality cleanup to t-simplify, and version release to t-release.
allowed-tools:
  - Bash
---

# 推送前检查（Pre-push Check）

**推送前检查（Pre-push Check）**：推送前在本地对受影响区域运行的 CI。本入口依次完成注释清理、提交信息生成、本地 CI 与提交推送。

运行时边界统一参考：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`；确定性操作由 `push.py` 执行，脚本入口按该协议的 Script Entry Rules 解析。

## 固定流程（Fixed Procedure）

先读取 `git status --short` 和必要的 `git diff`，识别本次变更涉及的源码文件。

生成提交信息并调用脚本前，必须清理本次变更源码文件中的注释。先运行预筛脚本取得候选清单：

```bash
uv run ${T_TOOLS_ROOT}/scripts/comment-audit.py
```

预筛脚本只读不改，按本次未提交变更输出 JSON 候选：

- `remove-candidate`：命中禁止条款（含变更文件内 diff 未触及的存量违规，`scope=existing`），默认删除，除非能指认「必须保留」类别。
- `likely-keep`：license、lint 指令等硬保留标记，只确认标记属实。
- `review-candidate`：其余全部新增注释（含文档注释与超长、重复注释），逐条指认「必须保留」类别**和它阻止的具体错误修改**；指认不出的删除。「合理」「有信息量」不构成保留理由；多行注释先压缩再判定；同一约束的多处重复只保留一处。

判定标准以 `${T_TOOLS_ROOT}/protocols/code-comment-contract.md` 为准；清理范围只限本次变更文件，不做全仓历史清理。

清理后重跑预筛脚本（`uv run ${T_TOOLS_ROOT}/scripts/comment-audit.py --categories remove-candidate --summary`），`summary` 的 `remove_candidates` 与 `existing_violations` 必须归零；再重新查看必要的 `git diff`，逐条确认剩余的 diff 新增注释都能指认所属保留类别与具体错误修改（含未被脚本列出的新增注释）。然后总结本次变更并生成简洁提交信息：提交信息必须来自对清理后实际变更的总结，不得由脚本按目录名自动生成。

随后为本次 `/t-push` 执行生成一个新的 session id（例如 `YYYYMMDD-HHMMSS` 或短 UUID），并按 Script Entry Rules 选择脚本入口调用：

```bash
# 项目根存在 scripts/push.py 时用项目入口（同 CLI 契约：-m/--message、--ci-session、--force-checks、--verbose）：
uv run scripts/push.py --ci-session "<本次 t-push session id>" --message "<AI 生成的 commit message>"

# 项目未提供 scripts/push.py 时才回退套件脚本：
uv run ${T_TOOLS_ROOT}/scripts/push.py --ci-session "<本次 t-push session id>" --message "<AI 生成的 commit message>"
```

项目自带 `push.py` 时，受影响区域与区域 CI 由该脚本内置定义（区域清单见项目 `scripts/index.md`），不要求项目提供 `scripts/ci.py`。

session id 规则：

- 同一次 `/t-push` 执行内（含 CI 失败后修复重跑与中断恢复）复用同一 session id。
- 新的 `/t-push` 执行必须生成新 session id，不复用上一次的区域通过缓存。
- `--force-checks` 忽略当前 session 的 CI 缓存。

脚本职责：

- 检测项目与 Demo 变更范围，为受影响区域并发运行本地 CI（区域 CI 内容见 CI 规则）。
- 按 session 记录每个区域通过 CI 时的 diff 指纹，形成**指纹缓存（Fingerprint Cache）**（以输入指纹判定已通过的检查可否跳过）：缓存写入系统临时目录并按仓库区分键，不写入 `.git/` 或工作区；重跑时已通过且 diff 未变的区域直接跳过。
- CI 全部通过后执行 `git add -A`、`git commit` 并推送目标分支；无 diff 时仍核对并补推现有 commit。
- 存在未提交变更时需要 `--message`。

CI 输出默认精简且具指引性：每步日志写入系统临时目录 `t-tools-push-ci/<repo>-<session>.logs/`，控制台每步只打一行状态（含日志路径）；失败时脚本直接打印失败步骤的日志尾部与路径，前台运行即可，无需后台化或手动 tail 日志（`--verbose` 输出全量）。

## 提交信息规范（Conventional Commits）

默认单行，格式为 Conventional Commits `<type>(<scope>): <description>`，type 取 `feat / fix / docs / style / refactor / perf / test / chore`，scope 可省略：

- description 用祈使句陈述应用该提交后的效果（补全 `"If applied, this commit will …"` 应当成句），整行不超过 72 字符，不以句号结尾；放不下时收窄描述，不放宽长度。
- 默认不写 body。仅当 diff 自身解释不了的动机、破坏性影响或使用方必须知道的后续动作存在时才补 body，且只写 why 和外部影响，不写 how；与 subject 空行分隔，每行不超过 72 字符。不复述文件清单或逐条改动明细。
- 示例：`feat(demo): rerun failed stories after fixture repair`。

## CI 规则（CI Rules）

- 项目变更（`demo/`、`.ai/` 以外），使用套件脚本回退路径时：运行目标项目 `scripts/ci.py`，脚本内部调用项目真实门禁；入口缺失或失败时停止，不静默跳过。项目自带 `scripts/push.py` 时，区域 CI 以该脚本的内置定义为准，本条不适用。
- `demo/` 变更：在 `demo/` 运行 `npm run lint` 与 `npm run type-check`；项目共享输入变化且存在 Demo 时同样重验 Demo。
- 只有 `.ai/` 工作流产物变化时可无 CI；无 diff 时仍按提交、推送与恢复契约核对并补推现有 commit。
- 缓存指纹覆盖项目源码、配置与 CI 入口；同一 session 输入变化使缓存失效。

## 提交、推送与恢复契约（Commit, Push and Recovery Contract）

t-push 不向 `.git/` 或工作区写入任何持久化状态文件；恢复动作全部由 git 状态推导。

- **工作区指纹**：SHA-256 覆盖 Git 管理及未忽略的未跟踪文件的路径、文件内容、符号链接目标和可执行位（删除文件不计入当前快照，不含 HEAD，排除 `.ai/`）。无法读取或确定文件类型时失败。指纹仅在进程内使用：commit 前取快照、commit hook 之后复核；hook 改变代码时保留本地 commit、停止 push，交回验证闭环。
- **提交与推送确认**：CI 通过后执行 `git add -A` 与 `git commit`，随后显式推送目标分支的 upstream remote/ref（不 force，不附带其他分支或发布动作），并以实际远端祖先关系确认目标分支包含该 commit，不依赖本地 upstream 缓存；无 upstream 或 detached HEAD 时停止，先由用户配置目标。
- **断点恢复（Resume from Checkpoint）**（无恢复文件）：中断后重跑脚本，按 git 状态唯一决定动作：
  - 工作区干净（commit 已创建、push 未完成或未确认）：核对推送目标后直接补推当前 HEAD，不产生重复提交；远端已包含该 commit 时只做确认。
  - 工作区有未提交变更（commit 未发生或又引入新变更）：重跑受影响区域 CI 后重新提交。
  - 推送被拒（non-fast-forward，远端被他人推进）：停止，先整合远端变更再重跑；不 force。

## 失败处理（Failure Handling）

- 任一 CI 步骤失败：脚本停止且不 commit/push，并输出失败区域和步骤；根据错误信息修复代码后，用同一 session id 重新运行脚本，直到通过。
- commit/push 失败：脚本停止并报告错误；重跑脚本按恢复契约处理——工作区干净时直接补推现有 commit（不产生重复提交），工作区有新变更时先重跑受影响区域 CI 再提交。
