# 项目映射配置模板与产物规则

`t-init` 建立或增量更新目标项目映射配置时读取。配置结构、路径前缀、源根解析顺序、协议保护边界与冲突门禁以 `${CLAUDE_PLUGIN_ROOT}/protocols/project-routing-contract.md` 为准；本文仅规定 `t-init` 生成产物、域适用性判定和幂等合并步骤。

## 产物

目标项目仅落盘以下极简配置，**不复制**插件正文，**不生成** `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md` 或 `.agents/guides/index.md`：

| 目标文件 | 处理方式 |
| --- | --- |
| `.agents/t-tools.json` | 按 `${CLAUDE_PLUGIN_ROOT}/protocols/project-routing-contract.md` 的 `$schema_version: 1` 与下文域规则生成，提交进 Git，不含本机绝对路径 |
| `.agents/t-tools-source.json` | `{"root": "<正斜杠绝对路径>", "revision": "<完整 commit>"}`，来自 `${CLAUDE_PLUGIN_ROOT}/scripts/resolve-ttools-source.py` 输出；本机文件，不提交，保留其他工具写入的外源键 |
| 根 `.gitignore` | 增补 `.agents/t-tools-source.json` 一行（确保 `.agents/t-tools.json` 不被忽略）；保留已有规则，无 `.gitignore` 时新建 |

## 域适用性与映射表

先用 `resolve-ttools-source.py` 取得已验证的源工作树，再结合目标项目事实选定 `domains` 与对应条目。未选中的域不写入；事实不足以判定某域是否适用时，不默认勾选也不静默省略，在收尾报告的「待确认域」中列出。源工作树中不存在的文件不得写入。

### Guides 映射（写入 `.agents/t-tools.json` 的 `guides`）

| 域 | 适用条件（项目事实） | 写入条目（`source:` 相对路径 + `when`） |
| --- | --- | --- |
| `core` | 恒选 | `source:guides/core/quality.md`（开发、测试与验收前读质量基线）、`source:guides/core/environment-and-testing-guide.md`（环境分层与测试策略确认前）；若项目存在 `.agents/skills/`、`.claude/skills/` 或 `.pi/skills/`，补充 `source:guides/core/skill-authoring.md`（新增或修改项目 skill 前） |
| `product` | 存在 `docs/prd/`、`docs/user-stories/` 或 `.ai/prd/` | `source:guides/product/prd.md`（写 PRD 前）、`source:guides/product/user-story.md`（写用户故事前）、`source:guides/product/prd-governance.md`（需求转正或治理前） |
| `pi` | 根 `package.json` 有对象型 `pi` 字段或 `keywords` 含 `pi-package`，或 `.pi/` 内存在 `extensions/`、`skills/`、`prompts/`、`themes/` 资源目录（仅含 `settings.json` 等本机工具配置不算） | `source:guides/pi/index.md`（pi 资源交付与门禁导航）、`source:guides/pi/development.md`（开发 extension/skill/package 前）、`source:guides/pi/testing.md`（规划或执行 pi 测试/冒烟前）、`source:guides/pi/validation.md`（执行 pi 验证门禁前）、`source:guides/pi/quality.md`（pi 验收与质量审查前） |
| `web-demo` | 存在 `demo/` 或 Playwright 配置/依赖，或本次带 `--web-demo` | `source:guides/web-demo/e2e-testing.md`（Demo 测试框架与运行前）、`source:guides/web-demo/authoring.md`（编写 Demo 故事前）、`source:guides/web-demo/quality.md`（Demo 验收前）、`source:guides/web-demo/maintenance.md`（维护已有 Demo 前）、`source:guides/web-demo/demo-debugging.md`（Demo 失败排查前） |
| `figma` | 存在 Figma 工作流痕迹或用户明确说明 | `source:guides/figma/assets.md`（下载或绑定 Figma 资产前）、`source:guides/figma/reconstruction.md`（Figma 还原与尺寸语义判定前）、`source:guides/figma/banner-adaptation.md`（Banner/Hero 整幅图块适配前） |

### Protocols 映射（写入 `.agents/t-tools.json` 的 `protocols`）

| 归属域 | 写入分组键 | 写入条目（`source:` 相对路径 + `when`） |
| --- | --- | --- |
| `core`（恒选） | `core` | `source:protocols/runtime-boundaries.md`（读取上下文、判定来源冲突或选择脚本入口前）、`source:protocols/project-routing-contract.md`（解析本项目映射配置或本地覆写前）、`source:protocols/requirement-source-contract.md`（区分 PRD/用户故事/技术预研来源前）、`source:protocols/decision-continuity-contract.md`（提问、复用 Active Decision 或校验决策闭合前）、`source:protocols/subagent-dispatch.md`（派发 subagent 前） |
| `core`（恒选） | `design` | `source:protocols/design-contract.md`（生成或校验技术设计前） |
| `core`（恒选） | `execution` | `source:protocols/task-phase-execution.md`（规划、恢复或调度交付阶段前）、`source:protocols/super-run-state-contract.md`（运行或恢复 t-super-run 前）、`source:protocols/agent-task-output-contract.md`（解析执行/测试 agent 输出前）、`source:protocols/verification-evidence-contract.md`（规划或核对测试与验收证据前）、`source:protocols/acceptance-contract.md`（执行独立只读验收前）、`source:protocols/tests-to-run-contract.md`（返回或执行补测清单前） |
| `core`（恒选） | `quality` | `source:protocols/review-scope-contract.md`（确定代码审查范围前）、`source:protocols/review-correctness-contract.md`（审查正确性缺陷前）、`source:protocols/simplify-cleanup-contract.md`（执行代码简化清理前）、`source:protocols/code-comment-contract.md`（审计或整理注释前） |
| `product` | `product` | `source:protocols/prd-code-consistency.md`（发布 PRD 前核对草稿与实现一致性）、`source:protocols/doc-anchor-contract.md`（校验文档锚点前） |
| `pi` | `pi` | `source:protocols/pi-project-contract.md`（识别 pi 形态与交付门禁前） |
| `web-demo` | `web-demo` | `source:protocols/demo-run-repair-contract.md`（运行或修复 Web Demo 前）、`source:protocols/diagnostic-report-contract.md`（输出 Demo 诊断报告前） |
| `figma` | `figma` | `source:protocols/figma-workflow-contract.md`（执行 Figma 工作流与资产保真前） |

## 根 `AGENTS.md` 增补入口

在保留已有约束的前提下，仅增补最小读取指针（如已存在则核对并更新旧路径）：

```markdown
## t-tools 工作流入口

- 项目运行、测试与环境入口：`scripts/index.md`
- 项目适用的 guides 与 protocols 读取映射：`.agents/t-tools.json`（不复制插件正文；本机源路径在 `.agents/t-tools-source.json` 或环境变量中解析）
```

## 幂等合并、校验与旧文件迁移

- **新建**：写入 `.agents/t-tools.json`，带空 `custom` 骨架（`{"guides": {"overrides": {}, "append": {}}, "protocols": {"append": {}}}`）便于团队后续按需定制。
- **重跑合并**：
  1. 先读取现有 `.agents/t-tools.json`；若非合法 JSON、根节点非对象或 `$schema_version` 不为 `1`，停止写入并报告冲突，不覆盖。
  2. 仅更新 `source_revision`（源仓库 `HEAD` 前 12 位）、`domains`、`guides` 与 `protocols`；**完整保留**现有 `custom` 节。
  3. 对 `.agents/t-tools-source.json` 仅更新 `root` 与 `revision`，原样保留其他工具写入的外源键。
- **校验门禁**：写入后运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-project-config.py --project . --check`，要求返回 `status: "ok"` 且退出码为 `0`。
- **旧版路由层迁移提示**：若校验输出中 `legacy_artifacts` 非空（存在旧版 `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md` 或 `.agents/guides/index.md`），不静默删除，在收尾报告中列出可安全移除的路径；若旧 `.agents/guides/index.md` 含「项目自订条目」，提醒用户迁入 `.agents/t-tools.json` 的 `custom.guides.append` 后再删除。
