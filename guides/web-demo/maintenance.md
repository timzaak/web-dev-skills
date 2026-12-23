# Demo 测试维护与修复指南

用于精准定位并最小化修复 Demo 失败与前端同步漂移。先抓取首条失败信息：

```bash
uv run scripts/web-demo-test-runner.py demo/e2e/<测试文件>.e2e.ts --log-level verbose
```

## 1. 故障分流与粒度控制

| 失败信号 | 分流处置 |
|---|---|
| `401/403`、角色不匹配 | 先查登录态与权限上下文，再决定是否转后端 |
| `404/500`、`ECONNREFUSED` | 沿服务日志判后端/环境问题，禁在测试维护侧硬绕 |
| 无服务异常的断言失败 | 按下方分排查定位器、POM、异步等待与数据隔离 |

- **最小改动不变量**：严禁同轮混改定位器、等待逻辑与业务断言三类代码。
- **变更分级**：小改（定位器/文案）≤ 5 min；中改（POM/表单流同步）≤ 15 min；大改须拆分为「前端变更 → Demo 修复 → 回归验证」三阶段。

## 2. 定位器与 POM 同步修复

- **定位器修复**（`selector not found` / `timeout waiting for selector` / `selectors.ts` 漂移）：
  1. 核查 `demo/e2e/selectors.ts` 并对照目标项目真实页面源码（优先级：`data-testid` / 语义 role & label / 稳定文本 / 表单属性）。
  2. 仅修正单一抽象层：共享失效改 `selectors.ts`，单页特例于 POM 局部适配；禁在测试文件硬编码 CSS 绕过 `selectors.ts`，禁以长链 CSS 或布局类名作主定位器。
  3. 最小回归：`uv run scripts/web-demo-test-runner.py demo/e2e/<测试文件>.e2e.ts --mode fast`。
- **POM 更新**（结构/路由/表单/弹窗变更或测试堆积重复 UI 操作）：定位 `demo/e2e/pages/` 对齐 `selectors.ts`（禁造第二套定位器）；严守分层边界（`goto()` 反映真实路由与 `waitForReady()` 归 POM，表单填录不吞断言，业务断言留测试层）；优先复用共享 helper。完成判据：测试重复操作下降、POM 零无关业务判断、`--mode fast` 通过。

## 3. 稳定性故障排查矩阵

先排除服务异常再处理稳定性问题：

| 现象 | 确定性修复策略 |
|---|---|
| `strict mode violation` | 缩小作用域并采用精确 role/文本/`data-testid`；仅语义唯一时用 `first()`/`nth()` |
| 元素不可交互 | 确认可见且无遮挡，按需 `scrollIntoViewIfNeeded()`；`force: true` 仅作最后兜底 |
| 测试超时 | 优先补业务断言或显式状态等待（禁盲目拉长超时掩盖竞态）；确属慢请求再调局部超时 |
| CI-only failure | 检查数据隔离与时间戳命名、本地状态/动画/时序耦合；将 `sonner`/toast/Snackbar 断言替换为持久业务结果 |

完成判据：等待条件可解释、零新增固定 sleep、主断言不依赖瞬时提示、本地通过后再进完整命令链。

## 4. 前端改动同步清单

适用变更：修改 `data-testid`、调整页面结构/路由/表单字段、新增页面。

- **改动前**：盘点关联 Demo 用例、POM 与共享交互模式，标记受影响 `demo/e2e/**/*.e2e.ts`。
- **改动时**：`data-testid` 同步 `demo/e2e/selectors.ts`；页面结构同步 `demo/e2e/pages/*.ts`；路由同步登录页、`goto()` 与 `waitForURL`。
- **改动后**：跑最小受影响 Demo；涉及通用导航/登录/会话变更时追加 1 条跨页回归；严控影响面，不顺手重写整套 Demo。
