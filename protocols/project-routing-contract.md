# Project Routing Contract

本协议定义目标项目极简映射配置（`.agents/t-tools.json`）与本机源路径文件（`.agents/t-tools-source.json`）的双文件结构、路径解析顺序、本地覆写/追加语义、幂等合并和校验门禁。`t-init`、消费该配置的 skill/agent 以及 `${CLAUDE_PLUGIN_ROOT}/scripts/resolve-project-config.py` 必须遵循本协议。

## Dual-File Layout

| 文件 | Git 策略 | 职责 |
| --- | --- | --- |
| `.agents/t-tools.json` | 提交进 Git | 团队共享的项目工作流映射配置：声明项目实际交付阶段（`supported_phases`）以及按话题/阶段适用的 `guides`、`protocols` 源仓库文件与项目本地覆写/追加；禁止包含本机绝对路径 |
| `.agents/t-tools-source.json` | `.gitignore` 忽略，不提交 | 本机 t-tools 源工作树路径与 `revision` 记录（`{"root": "<正斜杠绝对路径>", "revision": "<完整 commit>"}`）；允许其他工具维护外源键，`t-init` 只更新 `root` 与 `revision` |

目标项目不再落盘 `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md` 和 `.agents/guides/index.md`；跨工具触发 `/t-tool <skill>` 依赖全局 dispatcher（`~/.agents/skills/t-tool/SKILL.md`）或 Claude Code 插件加载。

## Source Root Resolution

解析 `<SOURCE_ROOT>` 时按以下优先级取第一命中：

1. 显式 CLI 参数 `--source`（仅脚本调用）
2. `${CLAUDE_PLUGIN_ROOT}` 环境变量
3. `T_TOOLS_ROOT` 环境变量
4. 目标项目 `.agents/t-tools-source.json` 中的 `root` 字段

均未命中或解析出的目录不存在时，解析失败并停止，提示用户配置插件、设置 `T_TOOLS_ROOT` 或运行 `t-init` 写入 `.agents/t-tools-source.json`。

## Schema (`$schema_version: 1`)

```json
{
  "$schema_version": 1,
  "domains": ["core"],
  "supported_phases": ["implementation"],
  "guides": {
    "<topic>": [
      { "path": "source:guides/core/quality.md", "when": "<何时读取>" }
    ]
  },
  "protocols": {
    "<stage>": [
      { "path": "source:protocols/runtime-boundaries.md", "when": "<何时读取>" }
    ]
  },
  "custom": {
    "guides": {
      "overrides": {
        "source:guides/core/quality.md": "local:docs/engineering/quality.md"
      },
      "append": {
        "<topic>": [
          { "path": "local:docs/engineering/testing.md", "when": "<何时读取>" }
        ]
      }
    },
    "protocols": {
      "append": {
        "<stage>": [
          { "path": "local:docs/engineering/release-gate.md", "when": "<何时读取>" }
        ]
      }
    }
  }
}
```

字段约束：

- `$schema_version`：必填整数，当前仅支持 `1`。
- `domains`：必填非空字符串数组，列出已确认启用的指南/协议域（`core` 恒选；其余按项目事实选定，如 `product`、`web-demo`、`figma`）。
- `supported_phases`：必填非空字符串数组，按默认执行顺序列出本项目实际启用的交付阶段（如 `["backend", "frontend", "web-demo"]`、`["implementation"]`、`["extension", "web-demo"]`、`["pi"]` 等）；每个阶段名须为无重复的 kebab-case 字符串（`^[a-z][a-z0-9-]*$`）。插件不提供默认阶段集，缺失或非法时校验失败并阻断阶段执行。
- `guides` / `protocols`：对象，键为非空话题或阶段名，值为条目数组；每条必须是 `{"path": "<prefix>:<rel>", "when": "<非空字符串>"}`。标准映射节中 `path` 仅允许 `source:` 前缀。
- `custom`：可选对象，供项目团队维护本地定制，`t-init` 重跑时原样保留。
  - `custom.guides.overrides`：`{"source:<rel>": "local:<rel>"}`，用于将某条源仓库指南替换为项目本地指南。
  - `custom.guides.append`：`{"<topic>": [entry, ...]}`，在既有话题或项目专属话题下追加指南条目（允许 `local:` 或 `source:`）。
  - `custom.protocols.append`：`{"<stage>": [entry, ...]}`，在既有阶段或项目专属阶段下追加项目补充约束（允许 `local:` 或 `source:`）。

## Path Prefixes & Safety

- `source:<relative-path>`：解析为 `<SOURCE_ROOT>/<relative-path>`。
- `local:<relative-path>`：解析为 `<PROJECT_ROOT>/<relative-path>`。
- 所有相对路径统一使用正斜杠 `/`。
- 禁止无前缀路径、绝对路径（含 `/` 开头、Windows 盘符或 UNC 路径）以及包含 `..` 的路径穿越；校验器必须拒绝并返回错误。

## Resolution & Override Semantics

- **Guides 解析**：对指定话题，先按顺序读取 `guides.<topic>`；若条目 `path` 命中 `custom.guides.overrides` 的键，则替换为对应的 `local:` 路径（来源标记为 `override`），否则保留源路径（来源标记为 `source`）；随后追加 `custom.guides.append.<topic>`（来源标记为 `append`）。仅出现在 `custom.guides.append` 中的项目专属话题同样纳入解析输出。
- **Protocols 保护边界**：跨阶段的结构化字段、状态、报告格式、评分规则和命令契约以 `${CLAUDE_PLUGIN_ROOT}/protocols/` 为准（见 `${CLAUDE_PLUGIN_ROOT}/protocols/runtime-boundaries.md`）。因此 `protocols` **仅允许追加**（`custom.protocols.append`），**禁止覆写**。配置中出现 `custom.protocols.overrides` 时校验必须失败并报告契约冲突；追加的本地规则若与源 protocol 冲突，执行期须按运行时边界报告冲突，不得静默覆盖。
- **未初始化兼容**：目标项目不存在 `.agents/t-tools.json` 时，非阶段类 skill 与 agent 对 `guides`/`protocols` 回退到 `${CLAUDE_PLUGIN_ROOT}/...` 引用；但阶段规划与执行必须读取 `.agents/t-tools.json` 的 `supported_phases`，无插件默认阶段集，缺失时停止并提示先运行 `t-init` 或声明 `supported_phases`。

## Idempotency, Validation & Migration

- **幂等重跑**：`t-init` 重跑时仅更新 `domains`、`guides`、`protocols` 标准映射，**完整保留**已有的 `supported_phases`（仅在项目交付面发生变化并经用户确认，或显式传入 `--web-demo` 需增补 `web-demo` 时更新）与 `custom` 节；对 `.agents/t-tools-source.json` 仅更新 `root` 与 `revision`，保留文件内其他工具维护的外源键。
- **损坏与版本冲突**：现有 `.agents/t-tools.json` 为非法 JSON、根节点非对象或 `$schema_version` 不受支持时，停止写入并报告冲突，不得静默覆盖。
- **确定性校验**：写入或更新配置后必须运行 `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/resolve-project-config.py --check`。任意 schema 错误、路径非法、协议覆写冲突或目标文件缺失均返回非零退出码；`custom.guides.overrides` 中未命中任何 `guides` 条目的键作为告警（`warnings`）报告。
- **旧路由层迁移**：检测到旧版 `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md` 或 `.agents/guides/index.md` 时，`resolve-project-config.py` 在 `legacy_artifacts` 中列出路径，`t-init` 仅在报告中提示迁移自订条目并手动删除，不静默删除已有文件。
