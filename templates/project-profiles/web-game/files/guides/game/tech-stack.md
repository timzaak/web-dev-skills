# Phaser 4 前端技术栈规范

在游戏项目中搭建、评审或改造前端工程（脚手架、构建、场景结构、状态组织、资源加载）前读取。本指南规定本模板的引擎与**工程基线（Engineering Baseline）**：引擎版本、目录、场景分层与构建约定。引擎 API 细节以项目锁定版本的官方文档为准（Phaser 4：docs.phaser.io），不凭记忆假设，v3 示例不得直接沿用。

## 工程基线（Engineering Baseline）

- **Phaser 4 + Vite + TypeScript**。新项目使用官方 CLI `npm create @phaserjs/game@latest`（选择 Web Bundler → Vite → TypeScript）；已有项目按其现状接入，缺口记入报告，不强制重写。
- `package.json` 锁定 `phaser` 主版本（v4）；升级主版本视为影响面变更，走正常设计/验收流程。
- 不在 Phaser 外再包一层 UI 框架（React/Vue 包裹 canvas）。确需 DOM 界面（菜单、设置、富文本）时用轻量 DOM overlay 与游戏通信，交互热区留在画布内。

## Phaser 4 关键事实

- **WebGL 优先**：Canvas 渲染器已弃用，仅作降级回退；新特性与性能均依赖 WebGL。若使用 Filter/Lighting/Shader 等特性，启动路径须检测 WebGL 可用性，失败时呈现可见错误提示，不允许白屏。
- 渲染器为 v4 全新实现，与 v3 在配置项与部分 API 上有差异；项目锁定 v3 时，本模板按 v4 编写的条目须以 v3 文档核对后采用。

## API 事实源与版本陷阱

- **以安装版本的类型定义为准**：写引擎调用前核对 `node_modules/phaser/types`（或包内 `.d.ts`）实际导出的签名，不凭训练记忆或旧版教程编写；文档与类型冲突时以类型为准，必要时经 Context7（`/phaserjs/phaser`）查当前版本文档佐证。
- **依赖只装正式包**：`phaser`，不装 `phaser@beta`/canary；主版本升级视为影响面变更。
- **v3 残留 API 高频陷阱**（评审时主动排查）：
  - `Math.PI2` 已移除、`TAU` 改为 `2π`（原 v3 的 `TAU` 改 `PI_OVER_2`）；`Geom.Point` 改 `Math.Vector2`。
  - Filters 取代 `preFX`/`postFX`/`BitmapMask`；光照用 `setLighting(true)` 取代 `Light2D` pipeline。
  - 自定义 WebGL pipeline 改 Render Node；禁止直调 `gl.*`（需原生 WebGL 时用 `Extern`）。
  - `Scale`、渲染配置等字段有增删；v4.3 起 Matter 默认 `restingThresh` 与 Camera Follow Lerp 行为有变。
- **运行态冒烟（Runtime Smoke Test）优先于类型检查**：tsc 通过不代表游戏可玩。接入后先执行一条无头启动冒烟（页面加载 → 状态接口出现“进入游玩”前阶段，无未捕获异常），可检出类型检查无法发现的黑屏与资源 404（dev server 会掩盖 404，冒烟须校验关键资源响应）。

## 目录与场景结构

```text
src/
  main.ts        # Phaser.Game 配置与启动，必要时检测 WebGL
  scenes/        # Boot -> Preloader -> Game（+ GameOver）；HUD/菜单用平行 UI Scene
  systems/       # 规则核心：胜负、计分、进度、经济、抽取；不 import phaser
  events/        # EventBus 的事件名与载荷类型定义
  assets/        # 静态资源，走 Vite 资产管线
```

- **场景分层（Scene Layering）**：`Boot` 做游戏配置与最小资源；`Preloader` 统一加载全部资源并呈现进度；`Game` 只做玩法表现与输入转发。HUD、菜单等界面用与 `Game` 平行启动的 UI Scene 或 DOM overlay，UI 只读状态并 dispatch 动作，不直接驱动规则核心。
- **跨模块通信**用 EventBus（`Phaser.Events.EventEmitter` 实例，事件名集中在 `events/` 定义）或 `game.registry`；不使用模块级全局变量跨文件传递可变状态。
- **运行与资源**：资源用纹理图集并经压缩，加载统一走 `Preloader`；高频创建销毁的对象（子弹、敌人、粒子）用**对象池（Object Pool）**复用实例；适配多分辨率用 `Phaser.Scale` 并保留 HUD 安全区；像素风开启 `pixelArt`/`roundPixels`（像素素材制作与导出规范见 [pixel-art-assets.md](pixel-art-assets.md)）。

## 规则核心边界（Rules Core Boundary）

**规则核心（Rules Core）**：承载玩法规则、不依赖渲染与 DOM 的模块（`systems/`）。规则核心不得 import phaser 或访问 DOM，可在 Node 单测中直接实例化并按**固定时间步（Fixed Timestep）**推进；**表现层（Presentation Layer）**订阅规则核心的输出并呈现。可测试性约束详见 [design.md](design.md)。

## 后端边界

本模板只覆盖前端。存档默认本地（localStorage/IndexedDB，带版本号，契约见 design.md）。账号、排行榜、云存档等服务端能力属于游戏后端模板的范围；后端形态未定前，相关需求在 PRD 中标注「待定」，不为演示目的引入临时后端。
