# Demo E2E 测试指南（End-to-End Test）

用于 Demo 开发与功能验证的主入口。

## 适用范围（Scope）

- 新增或修改 `demo/e2e/**/*.e2e.ts`
- 修复 Demo 测试代码问题
- 运行单文件或最小回归验证

## 核心规则（Core Rules）

- 完整用户故事的主路径（Happy Path）优先用 Demo / E2E 覆盖。
- 业务数据优先通过 UI 创建或通过 Demo seed 数据播种（Data Seeding）预置，不在测试文件内走业务旁路。
- 选择器（Selector / Locator）优先 `data-testid`、语义 role、稳定文本，不依赖脆弱 CSS。
- `sonner`、toast、Snackbar 等瞬时提示（Transient Notification）只能作为辅助反馈断言，不得作为主判断条件或唯一验收依据。
- 关键验收断言必须落在可稳定观察的结果上，采用持久状态断言（Persistent-state Assertion）：持久业务状态、列表/详情数据、页面状态、URL、禁用态或不会自动消失的错误区域。
- 运行和清理（Teardown）优先使用项目脚本与统一测试夹具（Test Fixture）。

## 当前目录结构（Current Layout）

```text
demo/e2e/
├── fixtures/
├── helpers/
├── pages/
├── selectors.ts
└── *.e2e.ts
```

角色目录和文件组织以当前 `demo/e2e/` 实际结构为准，不把旧项目目录命名当默认模板。

## 标准命令（Standard Commands）

项目环境钩子（Environment Hooks）或外部/fixture 模式按共享修复契约；后者命令追加 `--no-auto-env`。启停与清理只调用项目声明的真实入口。

```powershell
uv run scripts/game-demo-test-runner.py demo/e2e/[test-file].e2e.ts
uv run scripts/game-demo-test-runner.py demo/e2e/[test-file].e2e.ts --log-level verbose
uv run scripts/game-demo-run-all.py discover   # 批量入口由 /t-tool t-game-demo-run-all 主会话驱动；脚本只辅助发现、进度写盘和汇总
```

## 自检（Checklist）

- [ ] 测试覆盖真实用户路径
- [ ] 未使用历史模板中的旧路由示例
- [ ] 选择器可维护
- [ ] 关键验收断言不依赖自动消失的 toast/sonner 提示
- [ ] 已完成最小验证运行

## 参考（References）

- 选择器与 POM：[`authoring.md`](${T_TOOLS_ROOT}/guides/game-demo/authoring.md)
- 维护与修复：[`maintenance.md`](${T_TOOLS_ROOT}/guides/game-demo/maintenance.md)
- 失败诊断：[`diagnose-guide.md`](${T_TOOLS_ROOT}/guides/game-demo/diagnose-guide.md)
- 验收门禁：[`quality.md`](${T_TOOLS_ROOT}/guides/game-demo/quality.md)
