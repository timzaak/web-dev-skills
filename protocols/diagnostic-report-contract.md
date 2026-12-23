# Demo 失败诊断报告协议

## 输出路径

`.ai/diagnose/[测试文件简名]-[YYYY-MM-DD-HH-mm].md`

## 固定元字段

报告顶部强制输出以下 5 个受控字段：

| 字段 | 枚举 / 约束 | 语义 |
| --- | --- | --- |
| `runtime` | `web`（固定） | 运行时类型；`TEST`/`DATA` 路由 Web Demo 角色 |
| `problem_code` | `TEST \| IMPLEMENTATION \| ENV \| AUTH \| DATA` | 唯一主故障分类 |
| `severity` | `P0 \| P1 \| P2` | 修复优先级 |
| `recommended_agent` | `web-demo-dev \| project-dev \| manual` | 推荐修复责任方 |
| `confidence` | `high \| medium \| low` | 诊断结论置信度 |

## 标题规则

报告标题与章节标题须内嵌具体结论，禁止空泛容器名，禁止残留 `[]` 占位符。若无法填入具体事实，说明证据不足，须降低 `confidence`。

- **报告标题**：`# [problem_code/Px] [失败用例或测试文件] - [一句话根因]`
- **固定章节顺序**（第 6 节仅存在相关 API 失败证据时输出，其余 6 节必填）：
  1. `失败事实: [动作/页面/接口] -> [错误表现]`
  2. `归因结论: [problem_code] -> [recommended_agent]`
  3. `证据链: [最强证据文件或请求]`
  4. `修复入口: [最小修改点]`
  5. `影响文件: [测试/证据/候选修复文件数量或核心文件]`
  6. `API复现: [method path status/error]`（条件必填）
  7. `验证闭环: [最小重跑命令目的]`

## 各章节要求

| 章节 | 必填要素与约束 |
| --- | --- |
| 1. 失败事实 | 错误信息、发生位置、测试文件/用例、一段最关键日志；有直接关联请求时附失败请求摘要 |
| 2. 归因结论 | 明确 `problem_code`、`severity`、`recommended_agent`、`confidence`；仅允许单一主分类 |
| 3. 证据链 | 直接原因、间接原因、证据来源；证据优先级：`playwright-output.log` > 当次 run 失败截图/trace > unified logs > 测试/前端代码与后端日志 |
| 4. 修复入口 | 推荐修复方向与最小修改点；多方案上限 2 个并指明推荐项；禁止输出“成功率”“预计耗时”等无依据字段 |
| 5. 影响文件 | 失败测试文件、主要证据文件、候选修改文件，尽量附行号 |
| 6. API复现 | 仅 API 直接相关时输出；每条含 `requestId`（或 `N/A`）、`status/error`、`original_url`、`normalized_url` 及可执行 `curl` |
| 7. 验证闭环 | 优先仓库统一入口的失败用例/测试文件最小重跑命令；环境类问题补充健康检查命令 |

## 问题类型定义

| `problem_code` | 判定边界 | `recommended_agent` |
| --- | --- | --- |
| `TEST` | 测试、选择器、断言、等待或流程问题 | `web-demo-dev` |
| `DATA` | 测试数据、前置条件或初始化问题 | `web-demo-dev` |
| `IMPLEMENTATION` | 生产实现与已确认需求不符 | `project-dev` |
| `AUTH` | 登录、鉴权或权限实现问题 | `project-dev`；缺账号/授权时 `manual` |
| `ENV` | 环境、服务或基础设施不可用 | `manual` |

## 严重级别定义

| 级别 | 判定 |
| --- | --- |
| `P0` | 测试无法继续执行或核心功能阻塞 |
| `P1` | 功能路径受损，需尽快修复 |
| `P2` | 质量问题或次要缺陷，可延后处理 |

## 一致性要求

- `${T_TOOLS_ROOT}/agents/web-demo-diagnose.md` 必须引用本协议。
- `${T_TOOLS_ROOT}/guides/web-demo/diagnose-guide.md` 仅承载流程、证据优先级与产出时机。

## 报告骨架

```md
# [<PROBLEM_CODE>/<SEVERITY>] <TEST_NAME> - <一句话根因>

- `runtime`: `web`
- `problem_code`: `<PROBLEM_CODE>`
- `severity`: `<P0|P1|P2>`
- `recommended_agent`: `<AGENT>`
- `confidence`: `<high|medium|low>`

## 失败事实: <动作/页面/接口> -> <可见失败>
- 错误信息 / 发生位置（文件、行号、用例）/ 关键日志 / 失败请求摘要（如适用）

## 归因结论: <PROBLEM_CODE> -> <RECOMMENDED_AGENT>
- 主分类、严重级别、推荐处理方、结论强度与分类说明

## 证据链: <最强证据来源>
- 直接原因 / 间接原因 / 证据摘要与代码或日志片段

## 修复入口: <最小修改点>
- 推荐方案与最小修改步骤（最多 2 个方案并标明推荐）

## 影响文件: <核心文件摘要>
| 类型 | 文件路径 | 行号 | 角色 |
|---|---|---|---|

## API复现: <METHOD PATH STATUS/ERROR>  <!-- 仅 API 类问题保留，否则删除整节 -->
- `requestId` / `status/error` / `original_url` / `normalized_url` / 可执行 `curl`

## 验证闭环: 重跑 <TEST_CASE>
- 最小回归命令与环境健康检查命令（如适用）
```
