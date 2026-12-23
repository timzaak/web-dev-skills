# 可测试的游戏设计

用 `t-design` 设计游戏功能、系统或模块，以及实现这类设计前读取。设计文档的结构与状态契约不变（${CLAUDE_PLUGIN_ROOT}/skills/t-design/template.md 与 ${CLAUDE_PLUGIN_ROOT}/protocols/design-contract.md）；本指南规定游戏设计在既有章节中必须回答的可验证性问题，并给出其在 Phaser 4 工程中的集成点。**工程基线（Engineering Baseline）**：目录、场景分层与构建约定，见 [tech-stack.md](tech-stack.md)。

## 玩法验证

设计涉及玩法变化时，从 PRD 获取设计意图与玩法假设（见 [prd.md](prd.md)）。在现有模块设计与验证策略中说明哪些规则共同产生预期行为、如何观察、哪些替代解释需要排除。对尚未验证的关键取舍，优先用能重现决策情境的最小可玩原型进行试玩（见 [testing.md](testing.md)）。改变已确认的规则或目标前交用户裁决，更新需求依据后再调整设计。

## 可测试性约束（Testability Constraints）

1. **规则核心与表现层分离。** **规则核心（Rules Core）**：承载胜负、计分、碰撞判定、进度、随机抽取等玩法规则、不依赖渲染与 DOM 的模块（Phaser 工程：`src/systems/`，不 import phaser）；**表现层（Presentation Layer）**：Scene 等只读取状态并呈现的渲染与交互层。实时物理无法完全分离时，写明哪些规则可以脱离渲染验证、哪些只能在运行态验证；不得为满足测试另建一套与真实运行脱节的逻辑。
2. **确定性来源。** **确定性（Determinism）**：在相同规则版本与运行条件下，初始状态、随机流、时间步和每步输入顺序一致时产生相同状态轨迹。影响玩法的随机全部经过一个**可注入种子（Injectable Seed）**的来源，不用引擎的全局随机实例，避免其他模块消耗同一随机序列；规则核心按**固定时间步（Fixed Timestep）**推进，时间来自注入的步进计数或可注入时钟，不读墙钟、帧间隔或引擎补间。做不到的部分（例如物理引擎内部）列出并说明验证方式。
3. **状态接口。** **状态接口（State Interface）**：游戏为画布测试暴露的两个独立入口。状态快照（State Snapshot）只读，供断言观察；动作注入（Action Injection）通过正常动作处理路径驱动模拟。只暴露验证所需的最小字段（例如当前阶段、关键实体位置、分数或生命、最近事件），动作注入限于开始、暂停、重开和模拟输入；读取返回快照，不暴露可变的内部对象，不改变游戏行为。
4. **存档契约。** 涉及存档时，存档带版本号；结构变化写明迁移或丢弃策略及其验证方式。

## Phaser 集成点（Integration Points）

- **固定时间步与渲染解耦**：规则核心自带步进（`step(dt)`，固定 dt）；`Game` Scene 的 `update` 只做时间累积，累积满一个步长推送一次规则核心，渲染始终读取最新状态；帧率波动不影响规则推进次数。
- **状态接口挂载点**：以方法形式挂在 `Phaser.Game` 实例上（如 `game.snapshot()` / `game.dispatch(action)`），并暴露到 `window`（如 `window.__game`）供 Playwright 读取；快照为深拷贝或可序列化对象。
- **输入路径**：键盘、指针事件由 Scene 转译成动作送入规则核心；规则核心不感知输入来源，`dispatch` 注入与真实输入走同一条路径。
- **UI 边界**：HUD/菜单用平行 UI Scene 或 DOM overlay，只读状态并 dispatch 动作，不持有规则状态副本。
- **存档序列化**：只序列化规则核心的可序列化状态；纹理、场景位置等表现层数据不入档，重载时由状态重建。

## 设计文档章节映射（Section Mapping）

| 章节 | 补充内容 |
| --- | --- |
| 4.3 跨端契约 | 状态接口（挂载点、快照字段、动作集）、规则核心与表现层的接口、存档格式：各自的唯一来源与生产者、消费者 |
| 5 分模块设计摘要 | 规则核心的模块边界（`systems/` 内的划分），种子与时间步的注入点 |
| 6 测试与验收策略 | 把受影响行为映射到证据类型与真实入口，门禁见 ${CLAUDE_PLUGIN_ROOT}/protocols/game-acceptance-contract.md；可玩故事、画面表现和真实输入路径需要 Game Demo，纯规则改动不需要 |
| 7 风险与验证动作 | 分别列出目标设备上的客观测量与需要玩家判断的体验，注明验证方式和负责人 |
| 8 文件影响范围 | Demo 资产归 `game-demo`，其余沿用模板的归属规则 |

## 性能预算（Performance Budget）

**性能预算**：以帧时间、内存、首屏可玩时间等指标声明的产品性能约束，来自 PRD。写明目标设备类别、预算和测量方式（构建类型、场景、时长、统计口径）；没有测量方式的预算不作为验收目标。依赖 WebGL 特性时，目标设备类别须覆盖最低支持 WebGL 的环境。

## 数值与经济设计（Game Math and Economy Design）

涉及数值公式、成长曲线、经济或付费留存结构的设计，先读 ${CLAUDE_PLUGIN_ROOT}/guides/game/methodology/numerical-design.md（模型选择、临界点、策略模拟与回归依据）；理论工具目录见 ${CLAUDE_PLUGIN_ROOT}/guides/game/methodology/index.md。
