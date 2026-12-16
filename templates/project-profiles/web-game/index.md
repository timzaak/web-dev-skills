# 浏览器游戏模板

把浏览器游戏（Canvas/WebGL，含 Phaser、PixiJS、three.js 或自研渲染）项目接到当前通用运行时上：在通用工作流之外补充游戏需求的 PRD 写法、可测试的游戏设计约束、游戏测试与 Demo 写法、游戏专项验收门禁，以及 `t-init` 映射表中的 `game` 域。不包含引擎 API 与玩法、手感、关卡等设计知识，不新增 agent、skill 或 phase。

来源分支：`main`；固定提交：`e384e5b0577a5a55ec24200c9da16429e25d025a`。导出结果是该提交的通用运行时加上 `files/` 叠加层，因此与当前主分支的 `implementation`、`web-demo` 阶段和状态契约同源。来源文件清单见 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export web-game --output <仓库外的新目录>`；可先加 `--dry-run`。随后在游戏项目中使用 `claude --plugin-dir <导出目录>` 并调用 `/t-tools:t-init`；项目存在游戏依赖或用户说明为游戏项目时，`t-init` 写入 `game` 域。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

## 与历史模板的差异

- `files/` 不来自 `v1` 或 `pi`：除 `project-config-template.md` 是在通用版本上增加 `game` 域之外，其余都是固定提交中不存在的新文件。`python scripts/template-drift.py web-game` 因此显示 5 个 `added`、1 个 `modified`；推进基线提交时只需人工保留该文件的差异。
- 未设置 `exclude_paths`：基线的 README（中英文）、`protocols/runtime-boundaries.md`、`skills/t-harvest` 与 `skills/t-how` 都链接到 `templates/`，裁掉会让导出目录出现死链。导出目录里的 `templates/` 是基线快照，不含 `.git`，不能从中再次导出。
- 通用主目录没有改动：主分支的 `protocols/`、`skills/`、`agents/` 不加载本模板的任何内容。

## 内容状态

专项规则整理自公开的游戏开发 skill 合集与实践（[OpenGame](https://github.com/nexu-io/opengame)、[Claude Code Game Studios](https://github.com/donchitos/claude-code-game-studios)、[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)），为改写而非原文摘录。这些规则尚未经真实游戏项目交付验证，属于待验证的候选；真实项目中确认有效的修订由 `t-harvest` 回灌，证据不足或不适用的规则应删除或收紧。

## 领域资源导航

### guides

- [guides/game/initialization.md](files/guides/game/initialization.md)
- [guides/game/prd.md](files/guides/game/prd.md)
- [guides/game/design.md](files/guides/game/design.md)
- [guides/game/testing.md](files/guides/game/testing.md)

### protocols

- [protocols/game-acceptance-contract.md](files/protocols/game-acceptance-contract.md)

### skills

- [skills/t-init/references/project-config-template.md](files/skills/t-init/references/project-config-template.md)（修改：增加 `game` 域）
