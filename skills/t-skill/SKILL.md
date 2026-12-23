---
name: t-skill
description: Create or update a skill in the current working directory — by default under `<cwd>/.agents/skills/` in a target project (unless another skill directory is explicitly specified), or automatically under `skills/` with a `t-` prefix when run inside the verified t-tools plugin source repository. Use when adding a new command/skill, turning a repeated workflow into a skill, or changing an existing skill's responsibility, structure, or trigger description. Not for regular target-project feature work; skills already planned as t-super-run/t-task deliverables follow the task's own agent context.
argument-hint: "[<skill-name> | 能力描述]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Edit
  - Bash
  - Agent
---

# Skill 创作

## 模式判定与写入边界

执行前对当前工作目录运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py .`（仅校验 `.`，不回退环境变量），自动识别模式：

| 模式 | 判定条件 | 落位与命名 | 规则归属 | 验证与同步 |
| --- | --- | --- | --- | --- |
| 项目模式（默认） | 当前目录非 `t-tools` 源码工作树 | `<cwd>/.agents/skills/<name>/`（仅用户显式指定如 `.claude/skills/` 或全局目录时写指定目录，目录按需创建），沿用项目命名 | 遵守项目 `AGENTS.md`；无约定时收敛于 skill 目录内 | 核对引用文件存在，只写目标 skill 根目录 |
| 源码模式 | `resolve-ttools-source.py .` 返回 `ok`（位于已核实 `t-tools` Git 源码工作树） | 该源码工作树根 `skills/t-<name>/` | 按源码工作树 `AGENTS.md` 归位，检查消费者与相关索引 | 源码根运行 `uv run scripts/check-markdown-links.py`；命令入口变化同步 `t-how` 与中英文 README |

- **项目模式**：内部资源用相对路径，确需依赖源仓库用 `${T_TOOLS_ROOT}` 并声明前提；项目与源仓库约束冲突按 [运行时边界](${T_TOOLS_ROOT}/protocols/runtime-boundaries.md) 报告。
- **源码模式**：仅操作当前已核实源码工作树，禁跨目录改写其他源码克隆；核实失败（如非 Git 工作树或关键文件未跟踪）停止写入并提示切换至真实源码工作树或目标项目目录。
- **新建与更新**：已有 skill 名默认更新，其余按名称/能力描述新建；微调仅核差异，新增或变更职责时搜索同类入口。明确要求新建但重名或职责重叠时，列证据请用户选择扩展或另建。

## 编写与交付门禁

1. 改前读 [skill 写作准则](${T_TOOLS_ROOT}/guides/core/skill-authoring.md)（源码模式读当前已核实源码树版本），将可复用判断写入 `<根目录>/<name>/SKILL.md` 或对应规则归属位，按需引用资源；影响用户意图或交付边界的未决项先确认。
2. 核对名称、触发边界、产物/状态契约、写入范围与资源引用，完成对应模式检查与同步。
3. 新建、结构性大改或改触发描述时，按 [skill 测试与迭代](${T_TOOLS_ROOT}/guides/core/skill-authoring.md) 验证受影响行为；其余微调自检并核对引用。增改脚本须直接运行并覆盖受影响错误路径。
4. 验证失败保留已完成产物，修复后从失败项重试；报告实际路径、变更、验证结果与未完成项，全部适用门禁通过方报告完成。
