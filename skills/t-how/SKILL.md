---
name: t-how
description: Interactive usage guide for the t-tools workflow suite: maps the user's goal or question to the right /t-tool t-* entry command and shows preconditions and next steps. Use when the user types "/t-tool t-how" or asks how t-tools works, which command fits a goal, or how stages connect. Teaching only; never executes stages or writes target-project files.
argument-hint: "[主题或问题]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
---

# 使用向导（Interactive Usage Guide）

**使用向导（Interactive Usage Guide）**：识别用户目标，讲解对应工作流并给出应执行的入口命令。只讲解与指路：不执行任何 `t-*` 工作流，不读写目标项目文件，不代替用户做检查或初始化。

## 参数

```text
/t-how [主题或问题]
```

主题可省略。省略时先展示主链路和常见场景，用 AskUserQuestion 让用户选择（选项来自场景路由表），或自由描述目标。

输出语言跟随用户输入。

## 主链路

```text
t-decision -> t-prd / t-tech-research（无固定顺序，进设计前收敛）
-> t-design -> t-super-run
-> t-game-demo-* -> t-prd-publish -> t-push -> t-release
```

`t-prd-check`、`t-design-check`、`t-task-check` 是可选质量检查，不是主链路的强制前置。阶段启用与顺序从 task-phase-execution 协议读取。

## 场景路由

按用户目标匹配下表，讲解时给出命令、关键前置条件和下一步。匹配多个场景时全部列出，让用户确认顺序。

讲解 `--phase <phase>` 可选值或启用条件时，读取 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 Phases；只展示与用户场景相关的阶段，参数说明不展开完整枚举。

| 用户目标 | 入口命令 | 说明 / 下一步 |
|---|---|---|
| 从零做一个新功能 | `/t-tool t-decision <feature>` | 立项决策（Go/No-Go）阶段门；按主要未知项进入 PRD 或技术可行性调研 |
| 技术可行性、依赖、成本不明 | `/t-tool t-tech-research <feature>` | 结论改变产品语义时重跑 `t-prd` |
| 写 / 更新 PRD 草稿 | `/t-tool t-prd <feature>` | 只写 `.ai/prd` 候选草稿 |
| 把已验收需求转正 | `/t-tool t-prd-publish <feature>` | 需求基线化（Requirements Baseline）：已验收草稿合并为正式基线，长期事实回写 `docs/` |
| 技术设计 | `/t-tool t-design <feature>` | 主文档 + 真实模块设计，契约来源明确 |
| 实现 + 测试 | `/t-tool t-super-run <feature> --phase <phase>` | 工作分解与执行合并；`--phase` 必填，每次只执行一个 phase |
| Game Demo / E2E | `/t-tool t-game-demo-run <file>` 或 `/t-tool t-game-demo-run-all` | 之后 `/t-tool t-game-demo-accept <role>` |
| 提交推送 | `/t-tool t-review`、`/t-tool t-simplify`，再 `/t-tool t-push` | review 只报告不修复，发现缺陷先修复；push 运行受影响区域本地 CI |
| 扫描依赖 CVE | `/t-tool t-security-deps [<target>]` | 容器化 Trivy 扫描依赖清单已知 CVE 并出修复方案报告；只报告不升级，升级后重跑复核 |
| 发版 | `/t-tool t-release [版本号]` | 语义化版本号不带 `v`，git tag 带 `v` 前缀；发布完成后起草英文发布说明（Release Notes），先确认再更新 |
| 在当前项目内创建或更新 skill | `/t-tool t-skill [名称或能力描述]` | 默认落位当前目录 `.agents/skills/`（可显式指定其他目录）；feature 中已规划的 skill 交付物走 `t-super-run` 对应 phase |
| 给 t-tools 源仓库新增或修改 skill | `/t-tool t-skill [名称或能力描述]` | 在 `t-tools` 源码工作树内执行时自动按源仓库规范写入 `skills/` |
| 写项目教程 / 文档 | `/t-tool t-doc [名称]` | 不用于 PRD 和技术设计 |
| 审计上下文 / 结构漂移 | `/t-tool t-dream [feature]` | 只读；报告可含 PRD 治理建议，不执行写入 |
| 阶段收口一致性 | `/t-tool t-dream [feature] --phase <phase>` | 检查该交付阶段实现或 Demo 与 PRD / 用户故事的一致性；阶段取值见共享阶段执行协议 |
| 已有项目工作流接入 | `/t-tool t-init [--game-demo]` | 记录真实运行入口，写入最小**项目映射配置（Project Routing Config）**（`.agents/t-tools.json` 声明 `supported_phases`、映射 guides/protocols 与本地覆写/追加；`.agents/t-tools-source.json` 记录本机源路径；不复制正文、不写入项目级 dispatcher），可选建立 Game Demo |
| 拉取游戏领域模板 | `python scripts/export-template.py list`，再显式 export | 读取 `${T_TOOLS_ROOT}/templates/index.md`，区分通用主链路与固定版本的独立领域模板；本向导只讲解 |

表外还有 `t-html-show` 等辅助命令：用 Glob 列出 `${T_TOOLS_ROOT}/skills/`，读对应 `SKILL.md` 开头确认职责后再讲解。

## 讲解方式

**渐进披露（Progressive Disclosure）**：按需分层加载，不预先展开全部内容。

- 先给最短可用路径（1-3 条命令），再按需展开阶段细节。
- 涉及前置条件（`docs/`、`.ai/` 目录、context7 MCP 等）时随命令一起说明；不代替用户检查或创建。
- 用户想理解整体设计思路（skill、subagent、protocol 如何协同）时，读取 `${T_TOOLS_ROOT}/human/structure.md` 再讲解。
- 用户需要游戏领域模板（如 `web-game`）时读取 `${T_TOOLS_ROOT}/templates/index.md`；不把模板中的资源当作当前通用主链路已自动加载的能力。
- 用户要完整命令示例时，指向仓库 README 的「快速上手」章节。
- 用户问某个工具里怎么用时，说明所有工具统一以 `/t-tool <skill-name>` 触发，接入方式见 `${T_TOOLS_ROOT}/human/use-in-other-agents.md`。

## 失败处理（Failure Handling）

- 匹配不到场景：列出场景路由表的目标列让用户选择，或请用户换个说法描述目标。
- 用户问的命令不存在：用 Glob 列出实际可用的 skill，纠正命令名。
- 用户要求直接开工：说明本 skill 只负责讲解，给出应执行的命令，由用户显式触发。
