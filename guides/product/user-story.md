# 用户故事编写指南（User Story）

**角色定位（Role）**：资深产品经理，将需求转化为可验收的用户故事。

## 用户故事（User Story）

**用户故事（User Story）**：以「作为…我希望…从而…」表达的用户价值单元。标准范式：

> **作为**（用户角色）
> **我希望**（目标/行为）
> **从而**（价值）

写作原则：

- **用户视角（User Perspective）**：描述用户动作与可见结果，不描述系统内部实现。
- **价值明确（Value）**：每条故事说明用户为什么需要该能力。
- **可估算与可测试（Estimable and Testable）**：故事可评估工作量，结果可验证。

## 角色引用（Persona）

**角色（Persona）**：以目标和权限区分的用户类型。用户故事中的角色**必须**引用 [`docs/user-stories/_roles.md`](/docs/user-stories/_roles.md) 中的统一定义，不得在单个用户故事文件中重复定义。

引用写法：

```markdown
**作为**：主管理员（详见 [docs/user-stories/_roles.md](/docs/user-stories/_roles.md)）
```

新增角色或修改权限时，先更新 [`docs/user-stories/_roles.md`](/docs/user-stories/_roles.md) 中的角色定义，再在用户故事中引用新角色。

## 质量标准（INVEST）

**INVEST**：评判用户故事质量的六项标准。

| 原则 | 说明 |
|------|------|
| Independent | 独立，减少依赖 |
| Negotiable | 描述意图，不限方案 |
| Valuable | 明确价值 |
| Estimable | 可评估工作量 |
| Small | 足够小 |
| Testable | 可验收 |

原则冲突时，优先满足 Valuable，其次满足 Small（可拆分）。

## 验收标准（Acceptance Criteria）

**验收标准（Acceptance Criteria，AC）**：故事被视为完成必须满足的可验证条件，使用 **Given/When/Then（Gherkin）** 格式书写：

```text
场景 X：XXX
Given  XXX
When   XXX
Then   XXX
```

每条故事**必须**包含：

- ≥1 个成功场景
- 关键失败/异常路径（如：参数为空、权限不足、网络超时）

**禁止模糊词**：合理提示、适当处理、良好体验。

示例：

```text
场景 1：正常登录成功
Given 用户已注册账号 test@example.com，密码为 Test123
When 用户输入正确账号密码并点击登录
Then 系统跳转至首页，显示用户信息

场景 2：密码错误
Given 用户已注册账号 test@example.com
When 用户输入错误密码
Then 系统提示"密码错误"，停留在登录页
```

## 故事拆分（Story Splitting）

**故事拆分（Story Splitting）**：需求超出单故事规模时，按以下维度拆分为更小的完整故事：

- **用户角色**：普通用户 / 管理员
- **用户目标**：查看 / 创建 / 编辑 / 删除 / 搜索 / 审批
- **路径复杂度**：正常 / 异常 / 边界

拆分优先于扩大故事；拆分后的每个故事保持小而完整、可独立验收。

## B 端场景变体（B2B Variant）

B 端场景在标准范式上增加业务场景与业务目标两个要素：

> 作为【业务角色】
> 在【具体页面/场景】
> 我希望【完成业务动作】
> 以便【达成业务目标】

## 反模式（Anti-patterns）

**反模式（Anti-patterns）**：常见的用户故事写法错误。命中下表任一类别的条目不是合格的用户故事，按「谁 + 做什么 + 为什么」改写：

| 反模式 | 错误示例 |
|------|----------|
| 技术视角（Technical Perspective） | 系统支持、后端需要、使用 Redis |
| 实现细节（Implementation Detail） | 验证码 60 秒、调用 XX 接口、前端使用 XX 框架 |
| 无用户/价值（No User or Value） | 增加按钮、实现导出、优化流程 |
| 模糊表述（Vague Wording） | 良好体验、合理处理、尽量提升 |
| 任务伪装成故事（Task as Story） | 接入短信服务、新增字段、编写校验 |
| API 文档（API Documentation） | 在备注中列出 API 接口路径、参数说明 |
| 数据设计（Data Design） | 新增数据库表、增加字段、编写迁移 |

### 接口与数据细节边界

用户故事不包含技术接口文档，以下内容**不应出现**：

- API 路径（如 `GET /api/users`）
- 请求参数说明
- 响应格式定义
- HTTP 状态码
- 技术协议细节
- 数据库表名、字段、索引、建表语句
- 「调用某接口后写入某表」类内部实现步骤

接口细节由 `docs/` 目录或 OpenAPI 规范独立维护，API 变更不波及用户故事文档。用户故事描述用户行为与业务结果：

```gherkin
When 用户点击"保存"按钮
Then 系统提示"保存成功"
```

```gherkin
When 用户提交申请
Then 系统在当前页面显示审核状态为“待处理”
```

例外：验收标准**必须**引用特定 URL（如跳转路径）时，可包含用户可见的页面路径，如 `Then 页面导航到\`/manage\``；页面路径不属于内部 API。

## 判定规则（Validity Rules）

- 无用户角色 → 判定为非用户故事
- 无价值 → 故事不成立
- 无法测试 → 不能交付
- 表述不清 → 必须拆分
- 包含接口、建表、字段变更 → 判定为非用户故事

## 输出模板（Output Template）

```text
【用户故事】
作为：
我希望：
从而：

【验收标准】
场景 1：XXX
Given XXX
When XXX
Then XXX

场景 2：XXX（失败场景）
Given XXX
When XXX
Then XXX

【备注（可选）】
业务规则/边界说明
```
