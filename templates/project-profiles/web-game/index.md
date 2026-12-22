# Phaser 浏览器游戏前端模板

把 **Phaser 4 + Vite + TypeScript** 浏览器游戏前端接到当前通用运行时上：在通用工作流之外补充游戏项目的工程基线（引擎版本、目录、场景分层、资源加载）、游戏需求的 PRD 写法、可测试的游戏设计约束、游戏测试与 Demo 写法、分档的游戏验收门禁、游戏设计方法论专目录（数值、经济等理论工具），以及 `t-init` 映射表中的 `game` 域。不含玩法创意、手感与关卡布局等一次性设计决策，不新增 agent、skill 或 phase；引擎 API 以项目锁定版本的官方文档为准。

来源分支：`main`；固定提交记录在 [template.json](template.json) 的 `upstream_revision`（最近一次为游戏专用化转向完成后的运行时：含 game-demo 主干修复、Phaser 4 重构与 methodology 目录）。导出结果是该提交的通用运行时加上 `files/` 叠加层，因此与当前主分支的 `implementation`、`game-demo` 阶段和状态契约同源。来源文件清单见 [template.json](template.json)，原始内容在 `files/`。

从仓库根目录运行 `python scripts/export-template.py export web-game --output <仓库外的新目录>`；可先加 `--dry-run`。随后在游戏项目中使用 `claude --plugin-dir <导出目录>` 并调用 `/t-tools:t-init`；项目存在 `phaser` 依赖或用户说明为游戏项目时，`t-init` 写入 `game` 域。完整拉取、运行、兼容边界和重复执行规则见[模板入口](/templates/index.md)。

## 工程基线

- **Phaser 4**（WebGL 优先，Canvas 已弃用）+ **Vite** + **TypeScript**，新项目用官方 CLI `npm create @phaserjs/game@latest`。
- 场景分层 `Boot -> Preloader -> Game`，HUD/菜单用平行 UI Scene 或 DOM overlay；跨模块通信走 EventBus，不用模块级全局。
- 规则核心放 `src/systems/`（不 import phaser），固定时间步推进、可注入种子，可在 Node 单测直接验证；表现层只读状态。详见 `files/guides/game/tech-stack.md` 与 `files/guides/game/design.md`。
- 项目锁定 Phaser 3 或其他引擎时照常接入：v4 条目按锁定版本文档核对后采用，接入报告须注明差异。

## 游戏后端：形态待定

本模板只覆盖前端。账号、排行榜、云存档、多人同步等服务端能力待后端形态确定后另立兄弟模板（如 `game-backend`）。决策前的调研摘要：

| 方案 | 特点 | 适合 |
| --- | --- | --- |
| Colyseus | Node + TS，WebSocket，房间管理与状态同步 schema 内建，教程生态成熟 | 回合制、中低速模拟经营 |
| geckos.io | WebRTC UDP 数据通道，延迟低 | 快节奏实时对战；需自补大厅与插值 |
| 轻量 REST + WebSocket | Express/Fastify + 自定义 WS，只做存档与配置下发 | 无实时同步需求的单机为主项目 |

纯单机阶段存档默认本地（localStorage/IndexedDB，带版本号）；相关服务端需求在 PRD 标「待定」，不为演示引入临时后端。

## 与历史模板的差异

- `files/` 不来自 `v1` 或 `pi`：除 `project-config-template.md` 是在通用版本上增加 `game` 域之外，其余都是固定提交中不存在的新文件（含 `guides/game/` 五份指南与 `methodology/` 方法论目录）。`python scripts/template-drift.py web-game` 因此显示 `added`、`modified`（`project-config-template.md`）各若干；推进基线提交时只需人工保留该文件的差异。
- 未设置 `exclude_paths`：基线的 README（中英文）、`protocols/runtime-boundaries.md` 与 `skills/t-how` 都链接到 `templates/`，裁掉会让导出目录出现死链。导出目录里的 `templates/` 是基线快照，不含 `.git`，不能从中再次导出。
- 通用主目录没有改动：主分支的 `protocols/`、`skills/`、`agents/` 不加载本模板的任何内容。

## 内容状态

工程基线整理自 Phaser 官方 CLI 模板与文档（docs.phaser.io）及社区共识实践；AI 协作条款（API 类型事实源、v3 残留排查、运行态冒烟、偶发分诊、反馈固化回归）参考 [phaser4-gamedev](https://github.com/Yakoub-ai/phaser4-gamedev) 与 [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) 的公开实践改写；游戏可测试性规则（规则核心分离、种子、固定时间步、状态接口）沿袭自公开的游戏开发 skill 合集改写。尚未经真实游戏项目完整交付验证，属于待验证基线；真实项目中确认有效的修订由维护者直接整理进本模板 `files/`（用 `template-drift.py` 复核差异），证据不足或不适用的规则应删除或收紧。

## 领域资源导航

### guides

- [guides/game/initialization.md](files/guides/game/initialization.md)
- [guides/game/tech-stack.md](files/guides/game/tech-stack.md)
- [guides/game/prd.md](files/guides/game/prd.md)
- [guides/game/design.md](files/guides/game/design.md)
- [guides/game/testing.md](files/guides/game/testing.md)
- [guides/game/pixel-art-assets.md](files/guides/game/pixel-art-assets.md) — 像素游戏素材制作、缺陷排查与 Aseprite 导出最佳实践
- [guides/game/audio-assets.md](files/guides/game/audio-assets.md) — 游戏音频选型、生成、授权与 Web 接入最佳实践

### 设计方法论（guides/game/methodology/）

- [guides/game/methodology/index.md](files/guides/game/methodology/index.md)
- [guides/game/methodology/numerical-design.md](files/guides/game/methodology/numerical-design.md) — 数值设计理论工具箱（排队论 · 韦伯定律 · 心流锯齿 · 蒙特卡洛闭环）

### protocols

- [protocols/game-acceptance-contract.md](files/protocols/game-acceptance-contract.md)

### skills

- [skills/t-init/references/project-config-template.md](files/skills/t-init/references/project-config-template.md)（修改：增加 `game` 域与浏览器游戏交付面）
