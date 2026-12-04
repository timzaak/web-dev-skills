# PRD-Code Consistency Contract

PRD、用户故事和 Demo 描述声明与实现事实的一致性检查规则。供跨 skill 派发的只读一致性 subagent 和主线程验证使用。

消费者与读取边界：
- `t-dream`：描述来源限已发布事实（`docs/`、代码、测试、Demo），不读取 `.ai/`（边界见 `${CLAUDE_PLUGIN_ROOT}/protocols/dream-report-contract.md` 的 Input Boundary）。
- `t-prd-publish`：描述来源是待发布草稿（`.ai/prd`、`.ai/user-stories`）与现有正式文档，实现事实是本轮已交付代码与测试 / Demo 断言。

## 描述声明提取

从 PRD、用户故事和 Demo 测试中提取可核验声明，只记录可被文件证据验证的：

- 能力边界：功能做什么、不做什么、角色能执行哪些操作。
- 数据与状态：关键实体、状态、字段约束、唯一性和生命周期。
- 验证规则：必填、长度、格式、边界条件和失败条件。
- 权限与租户边界：角色、权限、realm / tenant 隔离、跨租户访问限制。
- 业务流程：核心步骤、状态流转、错误处理和关键分支。
- 验收描述：用户故事 GWT、Demo 测试映射、关键断言和验收标准。

## 实现事实定位

按目标项目真实结构定位实现，不假定固定目录。按交付端组织检查对象与证据定位：

| 交付端 | 一致性对象 | 证据定位 |
| --- | --- | --- |
| backend | PRD 能力边界、数据模型、验证规则、权限、业务逻辑 | 后端领域 / HTTP / 基础设施目录 |
| frontend | 页面、组件、交互、权限可见性与 PRD / 用户故事 | frontend 页面、组件、路由、查询/变更 |
| extension | 入口、消息、存储、权限与 PRD / 用户故事 | WXT / Chrome MV3 入口、消息、存储和 manifest 权限 |
| miniapp | 页面、平台能力与 PRD / 用户故事 | 小程序页面和平台能力调用 |
| flutter | View、状态、数据层与 PRD / 用户故事 | Flutter View、Riverpod 状态、数据层 |
| shopify-app | 数据模型、admin 嵌入页、app proxy、internal API 与 PRD / 用户故事 | Shopify App 本体工程（`shopify.app.toml` 所在工程的数据模型、路由、admin 嵌入页、app proxy / internal 路由） |
| shopify-extension | theme app extension / customer account UI extension 能力与 PRD / 用户故事 | `extensions/` 目录（liquid、blocks、UI extension 代码） |
| web-demo / extension-demo / flutter-demo | 用户故事、场景映射、断言与实际覆盖事实 | `demo/e2e/**/*.e2e.ts`、`demo/e2e/extension/**/*.e2e.ts` 或 `patrol_test/**/*_test.dart` 中的场景、注释、断言和日志 |

若目标项目采用常见 Rust + Axum 布局，后端可优先检查：

- Domain：`backend/**/src/**/[module]*/`、实体、服务、策略和领域规则。
- HTTP/API：路由注册、handler、DTO、validator、OpenAPI 注解。
- Infrastructure：repository、外部集成、持久化约束和事务边界。

## 差异分级

逐项判断每个描述声明是否准确：

- PRD 声明的能力边界、权限规则或业务规则在代码中缺失 → P0。
- PRD 与代码在关键校验、权限、租户隔离或业务流程上冲突 → P0。
- PRD / 用户故事 / Demo 描述承诺了尚未实现或测试未覆盖的行为 → P0 或 P1，按影响定级。
- 代码已扩展新能力但 PRD 未更新语义说明 → P1。
- 用户故事或 Demo 描述与 PRD 不一致，但未发现实现冲突 → P1。
- 接口说明、路由名、字段名、示例数据或非关键说明失真 → P2；作为描述准确性问题单独记录。

每条差异必须判断优先修正文档还是实现：

- 文档错：实现事实合理，但 PRD / 故事 / Demo 描述失真。
- 实现错：PRD 描述合理且处于有效需求范围，但代码未实现或实现冲突。
- 需确认：缺少证据或存在产品决策空白。

## 候选问题输出

一致性检查返回的每个问题必须使用以下字段：

```text
候选问题:
  - 标题:
    严重级别: P0|P1|P2|P3
    置信度: 0-100
    描述位置:
    实现证据:
    判断依据:
    修复方向: 修正文档|修正实现|产品确认
    可能误报原因:
```

调用方可在本契约之上增加字段或扩展修复方向枚举（如 `t-dream` 的整理文档结构、调整代码结构、调整测试结构），但不得省略上述字段；置信度阈值与验证要求由各调用方的契约定义。
