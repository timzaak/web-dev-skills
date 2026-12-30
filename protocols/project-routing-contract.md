# Project Routing Contract

定义目标项目映射配置（`.agents/t-tools.json`）与本机源路径文件（`.agents/t-tools-source.json`）的双文件契约、源根解析优先级、本地覆写/追加语义、幂等合并与校验门禁。`t-init`、消费该配置的 skill/agent 及 `${T_TOOLS_ROOT}/scripts/resolve-project-config.py` 必须遵循本协议。

## Dual-File Layout

| 文件 | Git 策略 | 职责与副作用边界 |
| --- | --- | --- |
| `.agents/t-tools.json` | 提交进 Git | 团队共享映射配置：声明项目交付阶段（`supported_phases`）、按话题/阶段映射的 `guides`/`protocols` 及本地覆写/追加；禁止出现本机绝对路径 |
| `.agents/t-tools-source.json` | `.gitignore` 忽略，不提交 | 本机源工作树路径与版本记录（`{"root": "<正斜杠绝对路径>", "revision": "<完整 commit>"}`）；允许其他工具维护外源键，`t-init` 仅更新 `root` 与 `revision` |

目标项目不再落盘 `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md`、`.agents/guides/index.md`；跨工具触发 `/t-tool <skill>` 依赖全局 dispatcher（`~/.agents/skills/t-tool/SKILL.md`）。

## Source Root Resolution

解析 `<SOURCE_ROOT>` 按以下优先级取首个命中：

1. 显式 CLI 参数 `--source`（仅脚本调用）
2. `T_TOOLS_ROOT` 环境变量（dispatcher 注入的 `${T_TOOLS_ROOT}` 即本机克隆路径）
3. 目标项目 `.agents/t-tools-source.json` 的 `root` 字段

均未命中或解析目录不存在时，解析失败并停止，提示配置 dispatcher、设置 `T_TOOLS_ROOT` 或运行 `t-init` 写入 `.agents/t-tools-source.json`。

## Schema (`$schema_version: 1`)

```json
{
  "$schema_version": 1,
  "domains": ["core"],
  "supported_phases": ["implementation"],
  "guides": {
    "<topic>": [{ "path": "source:guides/core/quality.md", "when": "<何时读取>" }]
  },
  "protocols": {
    "<stage>": [{ "path": "source:protocols/runtime-boundaries.md", "when": "<何时读取>" }]
  },
  "custom": {
    "guides": {
      "overrides": { "source:guides/core/quality.md": "local:docs/engineering/quality.md" },
      "append": { "<topic>": [{ "path": "local:docs/engineering/testing.md", "when": "<何时读取>" }] }
    },
    "protocols": {
      "append": { "<stage>": [{ "path": "local:docs/engineering/release-gate.md", "when": "<何时读取>" }] }
    }
  }
}
```

| 字段 | 约束 |
| --- | --- |
| `$schema_version` | 必填整数，仅支持 `1` |
| `domains` | 必填非空字符串数组；`core` 恒选，其余按项目事实选定（如 `product`、`web-demo`、`figma`） |
| `supported_phases` | 必填非空无重复 kebab-case（`^[a-z][a-z0-9-]*$`）数组，按默认执行顺序声明实际交付阶段（如 `["backend", "frontend", "ux-walkthrough", "web-demo"]`、`["implementation"]`、`["extension", "ux-walkthrough", "web-demo"]`、`["pi"]`）；无默认阶段集，缺失或非法时校验失败并阻断阶段执行 |
| `guides` / `protocols` | 对象；非空话题/阶段键 -> 条目数组，每条为 `{"path": "<prefix>:<rel>", "when": "<非空字符串>"}`；标准映射节中 `path` 仅允许 `source:` 前缀 |
| `custom` | 可选对象，`t-init` 重跑原样保留：`custom.guides.overrides`（`{"source:<rel>": "local:<rel>"}` 替换源指南）、`custom.guides.append`（`{"<topic>": [entry, ...]}` 追加既有或专属话题，允 `local:`/`source:`）、`custom.protocols.append`（`{"<stage>": [entry, ...]}` 追加既有或专属阶段补充约束，允 `local:`/`source:`） |

## Path Prefixes & Safety

- `source:<relative-path>` 解析为 `<SOURCE_ROOT>/<relative-path>`；`local:<relative-path>` 解析为 `<PROJECT_ROOT>/<relative-path>`。
- 相对路径统一使用正斜杠 `/`。
- 禁止无前缀路径、绝对路径（`/` 开头、Windows 盘符、UNC 路径）及包含 `..` 的路径穿越；校验器必须拒绝并返回错误。

## Resolution & Override Semantics

- **Guides 解析**：对指定话题按序读取 `guides.<topic>`，命中 `custom.guides.overrides` 键则替换为对应 `local:` 路径（来源标记 `override`），否则保留源路径（`source`）；随后追加 `custom.guides.append.<topic>`（`append`）。仅存于 `custom.guides.append` 的项目专属话题同样纳入输出。
- **Protocols 保护边界**：跨阶段结构化字段、状态、报告格式、评分规则与命令契约以 `${T_TOOLS_ROOT}/protocols/` 为 SSOT（见 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`）。`protocols` **仅允许追加**（`custom.protocols.append`），**禁止覆写**；存在 `custom.protocols.overrides` 时校验失败并报契约冲突。追加规则与源 protocol 冲突时，执行期按运行时边界报告冲突，禁止静默覆盖。
- **未初始化兼容**：缺失 `.agents/t-tools.json` 时，非阶段类 skill/agent 对 `guides`/`protocols` 回退至 `${T_TOOLS_ROOT}/...`；阶段规划与执行必须读取 `supported_phases`，无插件默认阶段集，缺失时停止并提示运行 `t-init` 或显式声明。

## Idempotency, Validation & Migration

- **幂等重跑**：`t-init` 重跑仅更新 `domains`、`guides`、`protocols` 标准映射，完整保留已有 `supported_phases`（仅交付面变化且经用户确认，或显式传入 `--web-demo` 增补 `web-demo` 时更新）与 `custom` 节；对 `.agents/t-tools-source.json` 仅更新 `root` 与 `revision`，保留外源键。
- **损坏与版本冲突**：已有 `.agents/t-tools.json` 非法 JSON、根非对象或 `$schema_version` 不受支持时，停止写入并报冲突，禁止静默覆盖。
- **确定性校验**：写入或更新配置后必须运行 `uv run ${T_TOOLS_ROOT}/scripts/resolve-project-config.py --check`。任意 schema 错误、路径非法、协议覆写冲突或目标文件缺失均返回非零退出码；`custom.guides.overrides` 未命中任何 `guides` 条目的键作为 `warnings` 报告。
- **旧路由层迁移**：检测到 `.agents/skills/t-tool/SKILL.md`、`.claude/skills/t-tool/SKILL.md` 或 `.agents/guides/index.md` 时，`resolve-project-config.py` 在 `legacy_artifacts` 列出路径；`t-init` 仅在报告中提示迁移自订条目并手动删除，不静默删除。
