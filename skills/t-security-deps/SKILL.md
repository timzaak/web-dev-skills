---
name: t-security-deps
description: Scan the target project's dependency manifests for known CVEs with containerized Trivy (Node/npm, Rust/cargo, Java/Maven/Gradle and other Trivy ecosystems), then write an evidence-backed report with a per-ecosystem upgrade plan. Use when the user asks about dependency vulnerabilities, CVEs, safe versions, or supply-chain risk of the current project, even without naming this command. Read-only scan plus plan; code-level security review belongs to t-review.
argument-hint: "[<target>（可选：项目路径，默认当前项目）]"
allowed-tools:
  - Read
  - Glob
  - Bash
  - Write
---

# 依赖 CVE 扫描与修复方案

`前置校验 -> security-deps-scan.py 容器化 Trivy 扫描 -> 只读修复方案报告`

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（脚本入口或项目事实与插件默认冲突时读）

## 范围、入口与扫描契约

- **范围与只读产物**：覆盖 Trivy 支持生态（npm/yarn/pnpm/bun、cargo、Maven/Gradle、go、pip 等），证据全取自扫描 JSON；全程不改清单、锁文件或项目文件（升级由用户确认后另行执行并重跑复核）。产物按时间戳写入 `.ai/quality/security-deps-[YYYYMMDD-HHMMSS].md` 与同目录 `security-deps-[同时间戳].json`（重复执行新建文件）。
- **脚本入口**：按 `runtime-boundaries.md` 的 `Script Entry Rules`，项目存在 `scripts/security-deps-scan.py` 时执行项目脚本，否则 `uv run ${T_TOOLS_ROOT}/scripts/security-deps-scan.py`；项目脚本失败直接报错，禁回退插件脚本绕过。
- **命令契约**（文件名、参数、JSON、退出码稳定；镜像与缓存目录可被项目覆盖）：
  ```bash
  uv run ${T_TOOLS_ROOT}/scripts/security-deps-scan.py scan <target> --json \
    [--severity HIGH,CRITICAL] [--image aquasec/trivy:0.68.1] [--cache-dir <dir>]
  ```
- **JSON 与退出码**：关键字段 `status`（`passed|failed|error`）、`manifests[].{path,ecosystem}`、`vulnerabilities[].{id,severity,package,installed,fixed,ecosystem,manifest,url}`、`by_severity`、`findings[].{code,message}`（`fixed=null` 表上游无修复版本）。退出码 `0` 通过、`2` 有漏洞（继续写报告）、`1` 执行失败（查 `findings`）。目标目录只读挂载不执行项目代码；首跑拉库较慢，缓存后秒级。

## 修复方案与报告模板

- **`fixed` 非空**：给最小安全版本及生态升级命令（npm 系 `npm|pnpm|yarn install <pkg>@<fixed>`；cargo `cargo update -p <pkg> --precise <fixed>`；Maven/Gradle 改版本属性/BOM）；传递依赖无法直指时给 lockfile override 并标注兜底。多分支 `fixed`（如 `2.8.11, 2.9.4`）取当前线最小安全版本，禁降级；当前线无修复时推荐最近修复线并按跨 major 标破坏性风险；约束式（如 `>=4.17.19`）取最小满足具体版本。
- **`fixed` 为 null**：标“暂无修复版本”，仅给缓解建议（评估暴露面、关注公告、必要时替换依赖），禁编造升级目标。
- **分组与风险**：跨 major 标破坏性变更风险；lockstep 对等依赖（如 `react`/`react-dom`、同 BOM 组件）成组升级。排序 `CRITICAL` > `HIGH` 再按生态分组；低于阈值项不逐条展开，报告注明阈值。
- **报告必填结构**（保持以下标题）：
  - `# 依赖 CVE 扫描报告`
  - `## 摘要`：target、镜像、severity 阈值、漏洞总数、各严重度计数、涉及生态
  - `## 风险概览`：严重度 × 生态汇总表
  - `## 发现明细`：逐条列 CVE / severity / 包 / 当前版本 → 修复版本 / 生态 / 清单 / 公告链接
  - `## 修复方案`：按生态分组给升级命令、成组升级项、major 风险与暂无修复版本缓解建议
  - `## 复核`：重跑本命令验证清零 + raw JSON 路径

## 错误处理与禁令

| 错误码 | 触发条件 | 用户可见提示 | 恢复动作 |
| --- | --- | --- | --- |
| `NO_DOCKER` | Docker 不可用 | 无法运行容器化扫描 | 启动 Docker 后重跑 |
| `NO_MANIFEST` | 目标内无可扫描依赖清单/锁文件 | 没有可扫描的依赖清单 | 确认路径或先生成锁文件 |
| `SCAN_FAILED` | Trivy 非零退出或输出不可解析 | 扫描执行失败（附 stderr 摘要） | 按 stderr 修复环境后重跑；禁换镜像版本静默重试 |
| `REPORT_WRITE_FAILED` | 报告写入失败 | 报告写入失败 | 保留扫描 JSON，恢复可写后从报告写入重试 |

**Forbidden**：禁修改依赖清单、锁文件或项目文件；禁在容器内执行项目代码或包管理器；禁把 `fixed=null` 写成“升级即可解决”或编造不存在 CVE；禁略过 JSON 中任一超阈值发现。
