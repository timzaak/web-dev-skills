# 游戏项目工作流接入（Workflow Onboarding）

在游戏项目中运行 `t-init`、更新其验证入口，或回答“这个游戏项目怎样使用 t-tools”时读取。**工作流接入（Workflow Onboarding）**：把 t-tools 工作流安装进目标项目并建立读取映射的过程。本指南只写游戏项目与通用接入的差异：通用接入卫生见 ${CLAUDE_PLUGIN_ROOT}/guides/core/environment-and-testing-guide.md，映射配置的结构、写入步骤与校验命令见 ${CLAUDE_PLUGIN_ROOT}/skills/t-init/references/project-config-template.md 与 ${CLAUDE_PLUGIN_ROOT}/protocols/project-routing-contract.md。

## 1. 项目事实收集（Fact Gathering）

先读取目标项目 AGENTS.md、依赖清单与锁文件、构建配置、真实脚本和 CI，记录：

- 引擎与锁定版本：依赖清单中的 `phaser`。本模板面向 **Phaser 4 + Vite + TypeScript**（工程基线见 ${CLAUDE_PLUGIN_ROOT}/guides/game/tech-stack.md）；项目锁定 Phaser 3 或其他引擎（`pixi.js`、`three`、自研 Canvas/WebGL）时照常接入，但须在收尾报告中说明模板的 v4 条目需按锁定版本文档核对后采用。版本写入 `scripts/index.md` 的前置条件。
- 构建与真实入口：Vite 配置（`vite.config.ts`）、启动/构建/预览命令、游戏页面地址、存档位置（所用存储与键名）、已有测试命令。缺失的记为缺口，不生成虚构命令。
- 交付面：浏览器游戏前端通常声明 `supported_phases: ["implementation"]`；需要用可玩故事做演示验收时带 `--game-demo`，并在末尾追加 `"game-demo"`。存在独立游戏服务端时按实际交付面另列阶段（后端形态未定时先不拆）。

## 2. 映射写入（Mapping Injection）

`t-init` 按映射表的 `game` 域适用条件写入 `domains`、`guides.game` 与 `protocols.game`。团队手工维护时在 `guides` 下写入同样的分组：

```json
"game": [
  { "path": "source:guides/game/initialization.md", "when": "接入游戏项目或更新其验证入口时" },
  { "path": "source:guides/game/tech-stack.md", "when": "搭建、评审或改造游戏前端工程前" },
  { "path": "source:guides/game/prd.md", "when": "写游戏功能的 PRD 或用户故事前" },
  { "path": "source:guides/game/design.md", "when": "设计或实现游戏功能前" },
  { "path": "source:guides/game/testing.md", "when": "规划游戏测试、组织玩家试玩或运行 Demo 前" },
  { "path": "source:guides/game/pixel-art-assets.md", "when": "制作、导入或审查像素素材前" },
  { "path": "source:guides/game/audio-assets.md", "when": "生成、接入或审查游戏音频前" },
  { "path": "source:guides/game/methodology/numerical-design.md", "when": "做数值、经济、成长曲线或付费留存结构设计前" }
]
```

`protocols` 下同名的 `game` 分组写入 `source:protocols/game-acceptance-contract.md`（执行游戏功能或游戏 Demo 的独立验收前）。写入后运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-project-config.py --project . --check`，要求 `status: "ok"`。

制作或审查素材前按需读取[像素素材指南](pixel-art-assets.md)与[音频指南](audio-assets.md)。`${CLAUDE_PLUGIN_ROOT}/guides/game/tech-stack.md` 负责工程基线（引擎版本、目录、场景与构建），`${CLAUDE_PLUGIN_ROOT}/guides/game/prd.md` 负责游戏 PRD 与用户故事，`${CLAUDE_PLUGIN_ROOT}/guides/game/design.md` 负责设计中的可验证性约束，`${CLAUDE_PLUGIN_ROOT}/guides/game/testing.md` 负责测试与 Demo 的写法，`${CLAUDE_PLUGIN_ROOT}/guides/game/methodology/` 是设计方法论的专门目录（数值、经济等理论工具，条目见其 index.md）；本指南只负责接入。

## 3. 指引可发现性（Discoverability）

通用角色（`project-dev`、`project-test`、`project-accept`、`game-demo-*`）不会自动加载本模板的指南：它们通过目标项目的 AGENTS.md、映射配置、任务与设计文档获得项目规则。接入时在根 AGENTS.md 的 t-tools 工作流入口下增补一行，让映射里的 `game` 分组在游戏功能的相关步骤前被读取：

```markdown
- 游戏功能：写 PRD、设计、实现、测试或验收前，先读 `.agents/t-tools.json` 中 `game` 分组的指南与协议
```

通用入口已经指向 `.agents/t-tools.json`；这一行保证 `game` 分组在其他域的条目中仍被注意到。已有等价指引时保留原文，不重复追加。

## 4. 接入 Game Demo（Demo Onboarding）

需要用可玩故事验收时执行 `/t-tools:t-init --game-demo`。测试包、runner、日志 fixture 与环境 hooks 和通用 Game Demo 相同（见 ${CLAUDE_PLUGIN_ROOT}/guides/game-demo/e2e-testing.md），游戏只有两处差异：画布内没有 DOM 可选，观察通道是游戏暴露的状态接口；输入用真实的键盘、指针或触摸事件。菜单、HUD 等 DOM 界面仍按通用选择器策略。

- 接入后核对 `demo/playwright.config.ts` 含名为 `demo-fast` 的 project：runner 固定按它发现用例（详见 demo-template 的说明）；缺失时补上再跑 smoke。
- `game-demo-accept` 验收游戏 Demo 时，按目标项目 `.agents/t-tools.json` 的 `protocols.game` 映射读取 ${CLAUDE_PLUGIN_ROOT}/protocols/game-acceptance-contract.md；映射缺失时在验收报告中标出，不静默降级为通用门禁。

- `scripts/demo-start.py` 启动本轮要验证的构建；`demo-health.py` 确认服务可用（页面与关键资源可达，而不只是端口可连）；`demo-stop.py` 停止并清理。退出码 0 为成功。游戏是否完成初始化由 Demo 的状态断言确认。
- Demo 使用独立的存档命名空间，或每次运行前清理存档；不读写玩家的真实存档。
- 状态接口尚不存在时不虚构：在收尾报告里列为设计阶段的待办，要求见 ${CLAUDE_PLUGIN_ROOT}/guides/game/design.md。

## 5. 收尾报告

在 `t-init` 常规报告之外单列：引擎与锁定版本（v4 或其他）、构建工具、`supported_phases`、已写入的 `game` 条目、AGENTS.md 指引是否已增补、状态接口是否存在、未取得的验证入口。

玩法创意、**游戏手感（Game Feel，操作反馈的即时性与表现力）**与关卡布局等一次性的设计决策不在本模板范围；跨项目复用的设计方法论集中在 `${CLAUDE_PLUGIN_ROOT}/guides/game/methodology/`。项目选用外部 skill 合集时，其内容属于项目资产，经用户确认后才成为执行约束。
