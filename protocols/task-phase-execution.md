# Task Phase Execution Contract

## Phases

阶段名称、启用条件与角色映射的 SSOT；解析参数、生成计划、恢复状态前必读。

- **`supported_phases`（无默认阶段集）**：必须读取目标项目 `.agents/t-tools.json` 的 `supported_phases`（契约见 `${T_TOOLS_ROOT}/protocols/project-routing-contract.md`），数组顺序即默认阶段顺序（如 `["implementation"]`、`["backend", "web-demo"]`、`["backend", "frontend", "web-demo"]`、`["extension", "web-demo"]`、`["backend", "flutter", "flutter-demo"]`、`["pi"]`）。文件或字段缺失时必须停止，提示运行 `t-init` 或显式声明。
- **阶段分类**：`web-demo` 及 `*-demo` 为 Demo 阶段，其余均为实现阶段。
- **`active_phases` 启用规则**（`supported_phases` 中本次设计实际要求的有序子集，不适用跳过）：
  - 分端实现项目（如含 `backend`/`frontend` 或自定义分端）涉及多交付面时，**必须**按交付面拆分为独立阶段（独立开发、测试、只读验收闭环），严禁合并进单一 `implementation`；未单设阶段的附属改动（SDK、文档等）按设计 §4.2 / §8 归属对应实现阶段（通常契约与 SDK 归服务提供方阶段或按依赖归属）。
  - 未分端项目（使用 `implementation`）且设计含实现或测试资产交付时，启用 `implementation`。
  - 设计 §6 明确要求演示且项目具备真实交付面时启用对应 Demo 阶段，无需 §8 列出 Demo 文件。普通测试不自动启用 Demo。
- **非法/不适用 `--phase`**：停止并列出项目 `supported_phases` 与当前 `active_phases`；属真实交付面但未登记时提示先更新 `.agents/t-tools.json`。旧状态不自动映射转换，保留原产物并按当前设计重规划与复核证据。业务验证责任与交付门禁见 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`。

**Demo 定稿门禁**（仅对已启用的 Demo 阶段生效）：

- 涉及用户交互时，相关实现通过阶段验收后提示用户体验。调整后复验受影响部分，用户明确确认当前交互定稿后才规划 Demo。仅指定阶段不算确认。无交互时跳过 UX 确认。
- 涉及交互时，规划、执行、恢复或复用前核对适用流程的确认依据，已有有效确认直接复用，缺失则保留进度并询问。确认后记入 Demo 阶段计划。流程变化仅使相关确认失效，重新确认后更新受影响计划，按验证证据协议重开失效任务及验收。
- 以用户故事和已确认规则确定断言，对照最终实现规划操作、选择器、数据及文件范围，写入上述计划并覆盖上游待验证场景。实现与预期冲突时保留预期并报告差异。

## Slot Order

| 阶段类型 | 默认顺序 | `test` slot 启用条件 |
| --- | --- | --- |
| 实现阶段 | `dev -> accept` | 仅当需测试角色新增/修改测试、fixture/helper 或专项验证脚本时用 `dev -> test -> accept`；仅跑现有测试或静态检查归 dev（至少一项真实可执行验证），不建 test slot |
| Demo 阶段 | 固定 `dev -> accept` | 不适用（测试资产与执行均归 dev） |

阶段计划记录测试选择理由与验证责任；dev 发现需测试编写时先更新计划与状态再插入 `test`。`accept` 独立核查证据，不由前置检查替代。

## Design Inputs

规划/恢复读取 `.ai/design/<feature>.md`，按主文档 §4.2 实际路径读取适用模块设计（禁按 phase 名猜测），跨模块依赖读 §4.3 唯一契约源。模块名与边界取自目标项目，不预置领域集合。

## Skill Deliverables

设计涉及项目级 skill 时归属最相关实现阶段（未分端归 `implementation`，分端按服务对象归对应实现阶段），不新增 phase 或 Demo。沿用项目选定 skill 根目录（标准目录下新 skill 目录随交付创建，自定义根目录先核对父目录）。dev 加载 `${T_TOOLS_ROOT}/guides/core/skill-authoring.md`；`Validation` 须含与风险相称的前向行为用例与触发边界检查，不得以编译/类型检查/lint 替代。

## Role Mapping

| phase 类别 | `dev` | `test`（按需） | `accept` |
| --- | --- | --- | --- |
| 实现阶段（`supported_phases` 中非 Demo 阶段） | `project-dev` | `project-test` | `project-accept` |
| `web-demo` | `web-demo-dev` | 不适用 | `web-demo-accept` |
| 其他自定义 Demo（`*-demo`） | Web/Playwright 用 `web-demo-dev`，其余 `project-dev` | 不适用 | Web/Playwright 用 `web-demo-accept`，其余 `project-accept` |

角色规范取 `${T_TOOLS_ROOT}/agents/` 下与 `Role Mapping` 同名的 `.md` 文件。项目工程规则取自目标项目 `AGENTS.md`、代码、配置与已确认文档；缺失且影响决策时暴露给用户，不回退预置技术栈。

## Refactor And Legacy Cleanup

大范围重构、旧架构替换、旧模块迁移或移除旧接口/状态/字段且无真实兼容约束时，必须按**“先删旧实现，再改写新结构”**规划：

- **真实兼容约束来源（仅限此六类）**：PRD、设计文档、外部 API 契约、数据保留、跨版本部署、用户显式要求。“先共存以后再删”不成立。
- **旧代码清理清单**（写入阶段计划）：覆盖待删旧代码/入口/配置/测试/文档引用/数据结构、删除边界（必删 vs 因真实兼容暂留）、先删后写顺序，以及用 `rg` 等工具核验旧路径/旧符号/旧接口/旧状态名的残留搜索方式。
- 无真实兼容约束时严禁新增 adapter、bridge、fallback、alias、deprecated wrapper、双路径分支或双写逻辑，亦禁只添新实现不删旧入口/旧测试/旧引用。
