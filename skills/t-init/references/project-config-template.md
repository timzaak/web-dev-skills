# 项目映射配置模板与产物规则

`t-init` 新建或增量合并目标项目映射配置时读取。Schema、路径前缀、源根解析、协议保护边界与冲突门禁以 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md` 为准；本文仅规定产物清单、阶段/域映射表与合并步骤。

## 目标产物

不复制插件正文，不生成 `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md` 或 `.agents/guides/index.md`：

| 目标文件 | 写入规则 |
| --- | --- |
| `.agents/t-tools.json` | `$schema_version: 1`，按本表写入阶段与域映射；Git 提交，禁含本机绝对路径 |
| `.agents/t-tools-source.json` | `{"root": "<正斜杠绝对路径>", "revision": "<完整 commit>"}`（取自 `${T_TOOLS_ROOT}/scripts/resolve-ttools-source.py`）；本机 gitignore，保留外源键 |
| 根 `.gitignore` | 增补 `.agents/t-tools-source.json`（确保 `.agents/t-tools.json` 不被忽略）；保留已有规则，缺失时新建 |

## `supported_phases` 判定

按真实交付面与目录事实确定（kebab-case、无重复、按默认执行顺序）；不套用固定枚举，不写入不存在的端。多子目录拆分或顺序有歧义时用 `AskUserQuestion` 确认，严禁静默猜写：

| 项目交付形态 | 推荐 `supported_phases` |
| --- | --- |
| 单一服务、CLI、库或不按分端拆分的仓库 | `["implementation"]` |
| 独立后端与 Web 前端交付面 | `["backend", "frontend"]`（仅单端时只写对应端） |
| 其他真实交付端（扩展、移动端、小程序、pi 包、独立 SDK/CLI 等） | 按实际交付端命名（如 `["extension"]`、`["backend", "flutter", "flutter-demo"]`、`["pi"]`、`["backend", "frontend", "sdk"]`） |
| 存在 `demo/` / Playwright Demo 或传入 `--web-demo` | 存在用户可见交互面时先追加 `"ux-walkthrough"`，再末尾追加 `"web-demo"` |

## 域适用性与映射表

先通过 `resolve-ttools-source.py` 取得已验证源工作树，再按项目事实选择 `domains` 与条目：未选域不写入；事实不足以判定时列入收尾报告「待确认域」；源工作树不存在的文件禁写。

### Guides 映射（`.agents/t-tools.json#guides`）

| 域 | 适用条件 | 写入条目（`source:` 相对路径 + `when`） |
| --- | --- | --- |
| `core` | 恒选 | `source:guides/core/quality.md`（开发、测试与验收前读质量基线）、`source:guides/core/environment-and-testing-guide.md`（环境分层与测试策略确认前）；存在 `.agents/skills/` 或 `.claude/skills/` 时补充 `source:guides/core/skill-authoring.md`（新增或修改项目 skill 前） |
| `product` | 存在 `docs/prd/`、`docs/user-stories/` 或 `.ai/prd/` | `source:guides/product/prd.md`（写 PRD 前）、`source:guides/product/user-story.md`（写用户故事前）、`source:guides/product/ux.md`（功能有用户可见面、写前端/交互约束或故事场景前）、`source:guides/product/prd-governance.md`（需求转正或治理前） |
| `web-demo` | 存在 `demo/` / Playwright 配置或依赖，或传入 `--web-demo` | `source:guides/web-demo/e2e-testing.md`（Demo 测试框架与运行前）、`source:guides/web-demo/authoring.md`（编写 Demo 故事前）、`source:guides/web-demo/quality.md`（Demo 验收前）、`source:guides/web-demo/maintenance.md`（维护已有 Demo 前）、`source:guides/web-demo/demo-debugging.md`（Demo 失败排查前） |
| `figma` | 存在 Figma 工作流痕迹或用户明确说明 | `source:guides/figma/assets.md`（下载或绑定 Figma 资产前）、`source:guides/figma/reconstruction.md`（Figma 还原与尺寸语义判定前）、`source:guides/figma/banner-adaptation.md`（Banner/Hero 整幅图块适配前） |

### Protocols 映射（`.agents/t-tools.json#protocols`）

| 归属域 | 分组键 | 写入条目（`source:` 相对路径 + `when`） |
| --- | --- | --- |
| `core`（恒选） | `core` | `source:protocols/runtime-boundaries.md`（读取上下文、判定来源冲突或选择脚本入口前）、`source:protocols/project-routing-contract.md`（解析本项目映射配置或本地覆写前）、`source:protocols/requirement-source-contract.md`（区分 PRD/用户故事/技术预研来源前）、`source:protocols/decision-continuity-contract.md`（提问、复用 Active Decision 或校验决策闭合前）、`source:protocols/subagent-dispatch.md`（派发 subagent 前） |
| `core`（恒选） | `design` | `source:protocols/design-contract.md`（生成或校验技术设计前） |
| `core`（恒选） | `execution` | `source:protocols/task-phase-execution.md`（规划、恢复或调度交付阶段前）、`source:protocols/super-run-state-contract.md`（运行或恢复 t-run 前）、`source:protocols/agent-task-output-contract.md`（解析执行/测试 agent 输出前）、`source:protocols/verification-evidence-contract.md`（规划或核对测试与验收证据前）、`source:protocols/acceptance-contract.md`（执行独立只读验收前）、`source:protocols/tests-to-run-contract.md`（返回或执行补测清单前） |
| `core`（恒选） | `quality` | `source:protocols/review-scope-contract.md`（确定代码审查范围前）、`source:protocols/review-correctness-contract.md`（审查正确性缺陷前）、`source:protocols/simplify-cleanup-contract.md`（执行代码简化清理前）、`source:protocols/code-comment-contract.md`（审计或整理注释前） |
| `product` | `product` | `source:protocols/prd-ux-review-contract.md`（派发或执行 PRD 体验复核前）、`source:protocols/prd-code-consistency.md`（发布 PRD 前核对草稿与实现一致性）、`source:protocols/doc-anchor-contract.md`（校验文档锚点前） |
| `web-demo` | `web-demo` | `source:protocols/demo-run-repair-contract.md`（运行或修复 Web Demo 前）、`source:protocols/diagnostic-report-contract.md`（输出 Demo 诊断报告前） |
| `figma` | `figma` | `source:protocols/figma-workflow-contract.md`（执行 Figma 工作流与资产保真前） |

## 根 `AGENTS.md` 增补片段

保留既有约束，仅增补或刷新以下指针：

```markdown
## t-tools 工作流入口

- 项目运行、测试与环境入口：`scripts/index.md`
- 项目适用的 guides 与 protocols 读取映射：`.agents/t-tools.json`（不复制源仓库正文；本机源路径在 `.agents/t-tools-source.json` 或环境变量中解析）
```

## 合并、校验与迁移步骤

- **新建**：写入 `.agents/t-tools.json` 并附空 `custom` 骨架：`{"guides": {"overrides": {}, "append": {}}, "protocols": {"append": {}}}`。
- **重跑合并**（幂等规则与损坏阻断见 `project-routing-contract.md`）：仅刷新 `domains`/`guides`/`protocols` 并清理已废弃的 `source_revision` 键；完整保留 `custom` 与已确认 `supported_phases`（缺失时推断确认补写；`--web-demo` 未含 `web-demo` 时末尾追加；交付面变化须经用户确认）；`.agents/t-tools-source.json` 仅更新 `root`/`revision`。
- **校验门禁**：执行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-project-config.py --project . --check`，须返回 `status: "ok"` 且退出码 `0`。
- **旧路由迁移**：`legacy_artifacts` 非空时不静默删除，在报告列出可移除路径；若旧 `.agents/guides/index.md` 含项目自订条目，提示迁入 `custom.guides.append` 后手动删除。
