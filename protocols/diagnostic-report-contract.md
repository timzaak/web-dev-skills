# Demo 失败诊断报告协议

面向**引擎无关**的游戏自动化集成与端到端测试（Game Demo）失败诊断报告格式。

## 输出路径

- 目录：`.ai/diagnose/`
- 文件名：`[测试文件简名]-[YYYY-MM-DD-HH-mm].md`

## 固定元字段

每份报告都必须在开头给出以下字段：

- `runtime`: `<web-playwright | godot | unity | unreal | headless | custom>`
- `problem_code`: `TEST | IMPLEMENTATION | ENV | AUTH | DATA`
- `severity`: `P0 | P1 | P2`
- `recommended_agent`: `game-demo-dev | project-dev | manual`
- `confidence`: `high | medium | low`

字段含义：
- `problem_code`: 当前失败的唯一主分类
- `runtime`: 本次 Demo 实际使用的引擎/测试适配器（如 Web 游戏为 `web-playwright`）；TEST/DATA 返回 Game Demo 角色
- `severity`: 严重度（Severity），对当前修复优先级的判断
- `recommended_agent`: `game-demo-dev | project-dev | manual`
- `confidence`: 置信度（Confidence），对当前诊断结论的把握程度

## 标题规则

报告标题和章节标题必须携带具体结论，不得只写空泛容器名。

报告标题格式：

```md
# [problem_code/Px] [失败用例或测试文件] - [一句话根因]
```

章节标题使用固定顺序，但标题中必须填入本次诊断的关键信息：

- `失败事实: [动作/场景/接口] -> [错误表现]`
- `归因结论: [problem_code] -> [recommended_agent]`
- `证据链: [最强证据文件或日志]`
- `修复入口: [最小修改点]`
- `影响文件: [测试/证据/候选修复文件数量或核心文件]`
- `API/协议复现: [method/event path status/error]`，可选
- `验证闭环: [最小重跑命令目的]`

说明：
- 第 6 节只在存在相关网络 API / 联机协议失败证据时输出
- 其余 6 节为必填
- `[]` 中必须替换为真实内容，不得保留占位符
- 标题不限定长度；无法写出具体内容时说明证据不足，应降低 `confidence`

## 各章节要求

### 1. 失败事实

至少包含：
- 错误信息
- 发生位置（场景、用例或文件行号）
- 测试文件 / 测试用例
- 一段最关键日志

如存在直接相关请求/消息，可附一条失败摘要。

### 2. 归因结论

必须明确写出：
- `problem_code`
- `severity`
- `recommended_agent`
- `confidence`

只能有一个主分类。

### 3. 证据链

**证据（Evidence）**：可复核的命令输出、日志、截图、退出码等运行事实。必须说明：

- 直接原因
- 间接原因
- 证据来源

证据优先级：
- 当前 run 的 runner 主日志（如 `playwright-output.log` 或引擎 stdout/stderr）
- 当次 run 目录中的视觉/状态快照（截图、trace、录像、存档快照等，如存在）
- 结构化运行日志（如 unified logs / 引擎事件日志）
- 测试代码 / 游戏客户端代码 / 服务端日志

### 4. 修复入口

只保留对修复者必要的内容：
- 推荐修复方向
- 最小修改点
- 如有多个方案，最多列 2 个，且给出推荐方案

不输出“成功率”“预计耗时”等无可靠依据的字段。

### 5. 影响文件

至少列出：
- 失败测试文件
- 主要证据文件
- 需要修改的候选文件

每项尽量带行号。

### 6. API/协议复现

仅在问题与 HTTP API 或联机消息直接相关时出现。

每条复现信息至少包含：
- `requestId` 或 `N/A`
- `status/error`
- `original_url`（或消息/事件名）
- `normalized_url`（如适用）
- 一条可执行的复现命令（如 `curl` 或最小客户端脚本）

### 7. 验证闭环

必须给出最小回归命令，优先使用仓库统一入口。

至少包含：
- 当前失败用例或测试文件的最小重跑命令
- 若为环境相关问题，可补充健康检查命令

## 问题类型定义

| problem_code | 说明 | 推荐处理方 |
|---|---|---|
| `TEST` | 自动化测试脚本、观察通道、断言、等待或流程问题 | game-demo-dev |
| `DATA` | 测试数据、存档/夹具、前置条件或初始化问题 | game-demo-dev |
| `IMPLEMENTATION` | 游戏生产实现与已确认设计/规则不符 | project-dev |
| `AUTH` | 登录、鉴权或权限实现问题 | project-dev；缺少账号/授权则 manual |
| `ENV` | 运行环境、引擎构建、服务或基础设施不可用 | manual |

## 严重级别定义

| 级别 | 说明 |
|---|---|
| `P0` | 当前测试无法继续执行或核心玩法循环被阻塞 |
| `P1` | 功能路径或关卡流程受影响，需要尽快修复 |
| `P2` | 存在质量问题或次要缺陷，可延后处理 |

## 一致性要求

- `${T_TOOLS_ROOT}/agents/game-demo-diagnose.md` 必须引用本协议
- `${T_TOOLS_ROOT}/guides/game-demo/diagnose-guide.md` 只描述流程、证据优先级和产出时机

## 报告骨架

```md
# [<PROBLEM_CODE>/<SEVERITY>] <TEST_NAME> - <一句话根因>

- `runtime`: `<web-playwright|godot|unity|unreal|headless|custom>`
- `problem_code`: `<PROBLEM_CODE>`
- `severity`: `<P0|P1|P2>`
- `recommended_agent`: `<AGENT>`
- `confidence`: `<high|medium|low>`

## 失败事实: <动作/场景/接口> -> <可见失败>
- 错误信息 / 发生位置（文件、行号、用例）/ 关键日志 / 失败请求或消息摘要（如适用）

## 归因结论: <PROBLEM_CODE> -> <RECOMMENDED_AGENT>
- 主分类、严重级别、推荐处理方、结论强度与分类说明

## 证据链: <最强证据来源>
- 直接原因 / 间接原因 / 证据摘要与代码或日志片段

## 修复入口: <最小修改点>
- 推荐方案与最小修改步骤（最多 2 个方案并标明推荐）

## 影响文件: <核心文件摘要>
| 类型 | 文件路径 | 行号 | 角色 |
|---|---|---|---|

## API/协议复现: <METHOD/EVENT PATH STATUS/ERROR>  <!-- 仅 API/协议类问题保留，否则删除整节 -->
- `requestId` / `status/error` / `original_url` / `normalized_url` / 可执行复现命令

## 验证闭环: 重跑 <TEST_CASE>
- 最小回归命令与环境健康检查命令（如适用）
```
