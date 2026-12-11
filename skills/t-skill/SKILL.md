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

## 确认目标与写入边界

执行前先对当前工作目录运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-ttools-source.py .`（只校验 `.`，不回退环境变量），按当前目录自动识别模式：

| 模式 | 判定条件 | 落位与命名 | 规则归属 | 验证与同步 |
| --- | --- | --- | --- | --- |
| 默认：项目模式 | 当前目录不是 `t-tools` 源码工作树（且不含 `t-tools` 插件清单） | 当前执行目录下的 `.agents/skills/`（仅在用户显式指定其他目录时写入指定目录），沿用项目命名 | 遵守项目 AGENTS.md；无其他约定时收敛在 skill 目录内 | 核对引用文件存在，只写选定的 skill 根目录 |
| 插件模式 | `resolve-ttools-source.py .` 返回 `ok`（当前目录位于已核实的 `t-tools` Git 源码工作树内） | 该 `t-tools` 源码工作树根目录下的 `skills/`，名称加 `t-` 前缀 | 按源码工作树的 AGENTS.md 归位，检查消费者和相关索引 | 从源码工作树根目录运行 `uv run scripts/check-markdown-links.py`，命令入口变化时同步 t-how 和中英文 README |

- 项目模式默认写入 `<当前执行目录>/.agents/skills/<name>/`（目录不存在时按需创建）；仅当用户显式指定其他目录（如 `.claude/skills/`、`.pi/skills/` 或全局目录）时写入该指定目录。内部资源用相对路径，确需依赖插件时用 `${CLAUDE_PLUGIN_ROOT}` 并声明前提。项目与插件约束冲突时按 [运行时边界](${CLAUDE_PLUGIN_ROOT}/protocols/runtime-boundaries.md) 报告冲突。
- 插件模式只操作当前所在的已核实 `t-tools` 源码工作树，不跨目录改写其他路径的插件仓库。若当前目录存在 `.claude-plugin/plugin.json` 且 `name` 为 `t-tools`，但 `resolve-ttools-source.py .` 核实失败（例如处于安装缓存目录，非 Git 工作树或未跟踪），停止写入并提示切换到真实源码工作树或目标项目目录；安装缓存只用于读取插件资源。

已有 skill 名默认更新，其余按名称或能力描述新建。用对话和仓库事实确定能力、触发边界、成功条件及受影响的输入输出。微调只核对差异。新增或改变职责时搜索同类入口。明确要求新建但名称已存在，或存在职责重叠时，列出证据并请用户选择扩展或另建。

## 编写

修改前读取 [skill 写作准则](${CLAUDE_PLUGIN_ROOT}/guides/core/skill-authoring.md)，将可复用的判断写入 `<根目录>/<name>/SKILL.md` 或对应规则的维护位置，按需引用资源。插件模式从已核实的源码工作树读取写作和测试准则。影响用户意图或交付边界的未决事项先确认。

## 交付门禁

- 核对名称、触发边界、受影响的产物与状态契约、写入范围和资源引用。完成对应模式的检查与同步。
- 新建、结构性大改或修改触发描述时，按 [skill 测试与迭代](${CLAUDE_PLUGIN_ROOT}/guides/core/skill-authoring.md) 验证受影响行为。其余微调可直接自检和核对引用。新增或修改脚本时直接运行，覆盖受影响的错误路径。
- 验证失败时保留已完成产物，修复后从失败项重试。报告实际路径、变更、验证结果和未完成项，所有适用门禁通过后才能报告完成。
