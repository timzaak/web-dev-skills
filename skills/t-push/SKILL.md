---
name: t-push
description: 由 AI 基于 git diff 总结提交内容，使用脚本运行受影响区域 CI，通过后 git commit && git push；若以 PR 形式提交且启动了 GitHub Actions CI，确认通过后自动合并 PR、切回 main 并删除旧分支。
allowed-tools:
  - Bash
---

# Push with Local CI

运行时边界与脚本入口回退规则以 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（Script Entry Rules）为准；注释裁决标准以 `${T_TOOLS_ROOT}/protocols/code-comment-contract.md` 为准；确定性 CI、提交与推送由 `push.py` 执行。

## 执行流程

1. **变更识别**：执行 `git status --short` 与必要 `git diff`，定位本次变更的源码文件。
2. **变更文件注释清理**（生成 commit message 与调用脚本前必做，仅限本次变更文件，不做全仓历史清理）：
   - 运行只读预筛：`uv run ${T_TOOLS_ROOT}/scripts/comment-audit.py`。
   - 依 `code-comment-contract.md` 裁决输出候选：`remove-candidate`（含变更文件内 diff 未触及存量违规 `scope=existing`）默认删除，除非命中必须保留类；`likely-keep` 核实硬保留标记属实；`review-candidate` 与其余全部新增注释须逐条指认必须保留类**及其阻止的具体错误修改**，指不出即删（多行先压缩再判，同约束重复只留一处）。
   - 复筛门禁：`uv run ${T_TOOLS_ROOT}/scripts/comment-audit.py --categories remove-candidate --summary` 的 `remove_candidates` 与 `existing_violations` 必须归零；复查必要 `git diff`，确认剩余新增注释（含未被脚本列出项）均满足保留条件。
3. **生成 Commit Message**：基于清理后的实际 diff 总结，严禁由脚本按目录名猜测。
4. **分配 Session ID 并调用推送脚本**：为本次 `/t-push` 生成新 session id（如 `YYYYMMDD-HHMMSS` 或短 UUID）；同一次 `/t-push` 内（含 CI 失败修复重跑与中断恢复）复用同一 session id，新 `/t-push` 必须换新 id，`--force-checks` 忽略本 session 缓存。按 Script Entry Rules 调用：
   ```bash
   # 项目存在 scripts/push.py（同 CLI 契约：-m/--message、--ci-session、--force-checks、--verbose）：
   uv run scripts/push.py --ci-session "<session-id>" --message "<commit-message>"
   # 仅项目未提供 scripts/push.py 时回退套件脚本：
   uv run ${T_TOOLS_ROOT}/scripts/push.py --ci-session "<session-id>" --message "<commit-message>"
   ```
   脚本前台运行即可：并发执行受影响区域 CI，按仓库+session 在系统临时目录缓存已通过区域的 diff 指纹（不写 `.git/` 或工作区），日志落盘 `t-tools-push-ci/<repo>-<session>.logs/`；控制台每步单行状态并在失败时直接打印尾部日志与路径（`--verbose` 输出全量）。全通过后执行 `git add -A`、`git commit` 与推送（无 diff 时仍核对并补推现有 commit；有未提交变更必传 `--message`）。
5. **PR CI 确认与自动合并收口**（仅以 PR 形式提交时执行）：推送确认后，按下方「PR GitHub Actions CI 确认与合并」等待并确认 CI 结果；PR OK 后自动合并、切回 `main` 并删除旧分支。

## Commit Message 规范

- 格式：Conventional Commits `<type>(<scope>): <description>`，`<type>` 取 `feat | fix | docs | style | refactor | perf | test | chore`，`<scope>` 可省。
- Subject：祈使句陈述生效结果（补全 `"If applied, this commit will …"` 成句），≤72 字符，无句尾句号；超长收窄表述而非放宽限长。
- Body：默认不写；仅当 diff 无法自证动机、破坏性影响或调用方必做动作时补写，仅写 why 与外部影响（禁写 how、禁列文件或逐条明细），空行分隔，每行 ≤72 字符。
- 正例：`feat(figma-assets): derive transparency from reference PNGs`；反例：`feat: update asset pipeline` + 复述改动文件列表。

## 区域 CI 规则

- **项目自带 `scripts/push.py`**：受影响区域与区域 CI 以该脚本内置定义为准（清单见项目 `scripts/index.md`），不要求提供 `scripts/ci.py`。
- **套件脚本回退路径**：`demo/`、`.ai/` 以外变更调用目标项目 `scripts/ci.py`（缺失或失败即停，不静默跳过）；`demo/` 变更（或存在 Demo 且共享输入变化）在 `demo/` 运行 `npm run lint` 与 `npm run type-check`；仅 `.ai/` 变更可跳过 CI；缓存指纹覆盖源码、配置与 CI 入口，同 session 输入变化即失效。

## PR GitHub Actions CI 确认与合并

- **触发条件**：当前提交以 PR 形式提交（分支已关联 open PR，或本次推送后创建了 PR）。若 `origin` 非 GitHub、`gh` 不可用或未认证，说明原因并提示用户手动确认，不影响已完成的推送。
- **检测 CI 启动**：先用 `gh pr view --json number,url,state,isDraft,mergeable,mergeStateStatus,headRefName,baseRefName` 确认存在 open PR；无则跳过并正常结束。再检查对应当前 HEAD 的 CI（push 后可能有秒级注册延迟，未见 run/check 时每 15–30s 重试，最多 ~2 分钟）：
  ```bash
  gh pr checks --json name,state,bucket,workflow,link
  gh run list --branch <branch> --event pull_request --limit 10 --json databaseId,workflowName,status,conclusion,headSha,url
  ```
  核对 `headSha` 与当前 HEAD 一致；若等待窗口内仍无任何 GitHub Actions CI 启动，说明无 PR CI 后直接进入合并判定。
- **等待与结果确认**：有 CI 启动时等待全部结束（上限 60 分钟）：优先后台执行 `gh pr checks --watch --interval 30` 或 `gh run watch <run-id> --exit-status --interval 30`（或以 ≥60s 间隔轮询）。
  - 任一失败 / 取消：报告 PR URL、失败 check/run URL 及关键日志（`gh run view <run-id> --log-failed`），交回修复闭环；**不得合并**，也不得宣称提交已完成验收。
  - 需审批或超时：报告当前状态、PR URL 与手动命令（`gh pr checks --watch` / `gh run watch <run-id>`）交回用户；**不得合并**。
- **自动合并与本地收口**（仅在无失败 CI 且 PR 状态 OK 时执行）：
  1. 复核 `gh pr view <number> --json state,isDraft,mergeable,mergeStateStatus,headRefName,baseRefName`：非 draft、无冲突且未被分支保护阻塞（严禁 `--admin` 等绕过保护参数）；不满足则停止合并，报告原因与 PR URL 交回用户。
  2. 执行 `gh pr merge <number> --squash --delete-branch`（按仓库配置禁止 squash 或合并失败时停止并报告）。复核 `gh pr view <number> --json state` 为 `MERGED`。
  3. 确认工作区干净后执行 `git checkout main && git pull --ff-only`（快进失败或有未提交变更则停止并报告）。
  4. 删除 PR 旧分支（严禁删除 `main`）：优先 `git branch -d <pr-branch>`；squash 合并导致 `-d` 拒绝且已复核 PR 为 `MERGED` 时改用 `git branch -D <pr-branch>`。报告 PR URL、合并结果与当前 `main` 状态后收口。

## 提交、推送与恢复契约

不向 `.git/` 或工作区写任何持久化状态文件，所有恢复动作由 git 状态唯一推导：

- **工作区指纹**：进程内 SHA-256 覆盖受控及未忽略未跟踪文件的路径、内容、符号链接目标与可执行位（不含删除文件、HEAD 及 `.ai/`；不可读即失败）。commit 前取样、commit hook 后复核；hook 改写代码时保留本地 commit 并停止 push，交回验证闭环。
- **推送确认**：显式推送当前分支 upstream remote/ref（禁 `--force`，不捎带他分支/发布），以远端真实祖先关系确认包含该 commit；无 upstream 或 detached HEAD 即停并请用户配置。
- **中断与失败恢复**：

| 状态 / 失败场景 | 恢复动作 |
| --- | --- |
| CI 任一步骤失败 | 脚本停止且不 commit/push；AI 修复后复用**同一 session id** 重跑直至通过 |
| 工作区干净（commit 已建、push 未确认） | 重跑脚本核对目标后直接补推当前 HEAD，不重复提交；远端已包含则仅确认 |
| 工作区有未提交变更 | 重跑脚本重新执行受影响区域 CI 后再提交 |
| 推送被拒（non-fast-forward） | 停止，先整合远端变更再重跑；严禁 `--force` |
| PR GitHub Actions CI 失败 | 报告失败 run/check 与日志摘要，禁止合并；修复后重新执行提交推送并复验 CI |
| PR 不可合并（draft / 冲突 / 保护阻塞） | 停止合并，严禁 `--admin` 绕过；报告原因与 PR URL 交回用户 |
| PR 已合并但切回 `main` 或删旧分支失败 | 报告当前分支与远端合并状态，由用户处理工作区或同步冲突后手动切回 `main` 并清理旧分支 |
| PR CI 超时 / `gh` 不可用或未认证 | 保留已推送状态，报告 PR URL 与手动查看/等待命令交回用户 |
