# Demo 选择器与 Page Object 编写规范

Demo/E2E 定位器策略与 Page Object Model (POM) 唯一主规范，适用于 `web-demo-dev`、`project-dev` 及测试维护人员。

## 1. 复杂度分层决策（MANDATORY）

| 复杂度 | 规模参考 | 强制架构方案 |
|---|---|---|
| 简单 | `< 50` 行 | 直接编写测试 |
| 中等 | `50–200` 行 | `demo/e2e/selectors.ts` 集中托管定位器 |
| 复杂 | `> 200` 行或跨页面流程 | **MANDATORY**：启用 POM 分层隔离 |

触发 POM 的典型信号：定位器跨测试重复、同页面操作跨场景复用、单测试文件维护成本显著抬升。

## 2. 可访问性语义定位器策略（MANDATORY）

| 优先级 | 定位器类型 | 适用条件与约束 |
|---|---|---|
| 1 | `getByRole` | 具明确 ARIA 语义角色与可访问名称（首选） |
| 2 | `getByLabel` / `getByPlaceholder` | 表单可见标签/占位符可稳定定位（表单优先） |
| 3 | `getByTestId` | 语义不足的第三方/复杂自定义组件、易变或多语言文案（稳定后备） |
| 4 | `getByText` | 临时/低风险定位（须防范 i18n 变更与多匹配歧义） |
| 5 | `locator(css/xpath)` | 仅上述全不可用时兜底；必须限定作用域并在旁注释原因 |

- **禁止项（AVOID）**：样式类名（`.btn-primary`）、深层 DOM 路径（`div > div:nth-child(2)`）、全局无约束文本匹配，以及以瞬时自动消失提示（`sonner`/toast/Snackbar）作主断言或唯一验收依据。
- **`data-testid` 协同与回退链**：`data-testid` 非默认首选，但须为关键交互预留稳定后备；共享定位器集中于 `demo/e2e/selectors.ts`——主定位器须为当前最稳方案，后备最多 **1–2 层**，严禁堆叠深层回退链掩盖真实失效：

```ts
export const SELECTORS = {
  buttons: { addUser: ['role=button[name="Add User"]', '[data-testid="user-add-button"]'] },
} as const
```

## 3. POM 分层契约与最小签名

目录约定：`demo/e2e/pages/{base-page.ts,<entity>-page.ts}`、`demo/e2e/selectors.ts`、`demo/e2e/<role>/*.e2e.ts`。

| 层级 | 职责边界 |
|---|---|
| `BasePage` | 通用能力：路由导航（含 `domcontentloaded`）、通用就绪等待、通用语义断言（如标题校验） |
| `<Entity>Page` | 页面级高层业务操作与页面级断言；定位器私有化并消费 `selectors.ts`；禁暴露碎粒度 click/fill；复杂入参定义 TS 接口，更新操作字段可选（`?`） |
| `*.e2e.ts` | 编排用户故事流程与业务断言；禁硬编码 CSS 或依赖内部 DOM；前端结构变更优先修选择器/POM 层，不动业务断言 |

最小契约签名（路由与入参按目标项目实际定义）：

```ts
export interface UserData { email: string; password: string; nickname: string }
export interface UserUpdateData { nickname?: string; password?: string }

export class BasePage {
  constructor(protected page: Page) {}
  async goto(path: string): Promise<void> { /* page.goto + waitForLoadState('domcontentloaded') */ }
  async verifyHeading(text: string): Promise<void> { /* expect(getByRole('heading', { name: text })).toBeVisible() */ }
}

export class UsersPage extends BasePage {
  private addButton = () => this.page.locator(getSelector(SELECTORS.buttons.addUser))
  async gotoUsers(): Promise<void> { await this.goto('/users') }
  async createUser(data: Pick<UserData, 'email'>): Promise<void> { /* 封装完整表单提交流 */ }
  async verifyUserExists(email: string): Promise<void> { /* expect(getByRole('cell', { name: email })).toBeVisible() */ }
}
```

- **实现边界（AVOID）**：POM 禁含跨页面业务编排（归测试层）；禁将一次性断言/临时调试固化到公共页面类；测试层禁耦合页面内部 DOM；禁 `waitForTimeout` 替代 Playwright 异步状态收敛断言；禁瞬时 toast/sonner 作主断言。

## 4. 质量门禁清单

- [ ] 关键交互优先可访问性语义定位器，复杂组件配稳定 `data-testid` 后备且回退链 ≤ 2 层
- [ ] 共享定位器集中于 `selectors.ts`，零样式类名与深层 DOM 路径依赖
- [ ] 复杂流程已落地 POM：私有定位器 + 高层业务方法 + `BasePage` 复用
- [ ] 全程异步状态收敛断言（零固定 sleep），主断言落于持久业务/页面状态
