# Demo E2E 测试指南

适用于新增/修改 `demo/e2e/**/*.e2e.ts`、修复 Demo 测试资产及执行单文件/最小回归验证。

## 核心工程规则

- **路径与数据**：完整用户故事主路径优先经 Demo/E2E 覆盖；业务数据经 UI 流程或 Demo seed 准备，禁在测试内走业务旁路。
- **定位器**：优先 `data-testid`、可访问性语义 role 与稳定文本，禁脆弱 CSS（完整优先级与 POM 见 `${T_TOOLS_ROOT}/guides/web-demo/authoring.md`）。
- **状态收敛断言**：`sonner`/toast/Snackbar 仅作辅助反馈，严禁作主判断条件或唯一验收依据；主断言须验证可稳定观察的持久结果（业务状态、列表/详情数据、页面状态、URL、禁用态或常驻错误区）。
- **目录与清理**：目录结构遵循目标项目 `demo/e2e/{fixtures,helpers,pages,selectors.ts,*.e2e.ts}` 实际布局（不套用旧项目角色目录模板）；运行与清理统一调用项目脚本与 fixture。

## 标准执行入口

环境模式（项目本地 hook vs fixture/外部环境）遵循 `${T_TOOLS_ROOT}/protocols/demo-run-repair-contract.md`，后者追加 `--no-auto-env`；启停与清理仅调用项目声明的真实入口：

```powershell
uv run scripts/web-demo-test-runner.py demo/e2e/[test-file].e2e.ts
uv run scripts/web-demo-test-runner.py demo/e2e/[test-file].e2e.ts --log-level verbose
uv run scripts/web-demo-run-all.py discover   # 发现批次；批量编排入口为 /t-tool t-web-demo-run-all
uv run scripts/web-demo-run-all.py run --json <batch.json> [--cleanup-hook <path>] [--runner-arg <arg>]...   # 失败即停自动推进：过则记录前进，失败停在断点交主会话修复后续跑
```

## 交付自检与索引

- [ ] 覆盖真实用户路径，未残留历史模板旧路由
- [ ] 定位器可维护，主断言不依赖自动消失 toast/sonner
- [ ] 已完成最小回归验证并留存有效证据

参考：[`authoring.md`](${T_TOOLS_ROOT}/guides/web-demo/authoring.md) · [`maintenance.md`](${T_TOOLS_ROOT}/guides/web-demo/maintenance.md) · [`diagnose-guide.md`](${T_TOOLS_ROOT}/guides/web-demo/diagnose-guide.md) · [`quality.md`](${T_TOOLS_ROOT}/guides/web-demo/quality.md)
