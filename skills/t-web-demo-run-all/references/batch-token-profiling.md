# 批次 Token 去向诊断指南

`/t-tool t-web-demo-run-all` 单轮后的 token 归因与模式选型诊断方法（非跨 skill 契约）。

主要 token 消耗源：① 失败用例多次 dispatch 重复注入 agent 规范全文；② 共享根因被多文件重复诊断修复；③ 主会话上下文随文件数线性增长触发压缩。

## 三步测量

### 1. 读批次 JSON 失败分布

读取 `.ai/quality/web-demo-run-all-<ts>.json` 的 `entries[]`，统计：`total_files`、`failed_files`（含修后仍败）、`fixed == true` 计数、平均耗时（`total_duration / total_files`）。

### 2. 聚合失败指纹

读取各失败或修复文件的 `demo/test-results/runs/<run_id>/playwright-output.log`，提取失败用例标题（`✗` / `×` / `Error:` 行）与错误消息头，汇总：

- `failure_cases`：全部失败用例（含重复）
- `unique_failure_titles`：去重失败用例标题
- `unique_error_fingerprints`：归一化错误指纹（如 `selector not found: [data-testid="x"]`、`GET /api/foo → 404`、`timeout 30000ms exceeded`）

快速自动聚类直接运行：`uv run scripts/web-demo-run-all.py cluster --json <json_report>`。

### 3. 计算三项指标

| 指标 | 计算式 | 判读 |
| --- | --- | --- |
| 根因分散度 | `unique_error_fingerprints / failure_cases` | 趋近 1 -> 独立根因；趋近 0 -> 共享根因密集 |
| 修复 dispatch 密度 | `(诊断次数 + 修复次数) / unique_error_fingerprints` | 越高 -> 同根因重复注入开销越重 |
| 主会话压力 | `total_files × 平均每文件 dispatch 数` | 逼近上下文压缩阈值时需治理 |

## 决策树

```text
失败文件占比 < 20% 且 unique_error_fingerprints ≈ failure_cases
  -> 孤立失败为主 -> 第二档：优化 dispatch 注入（同批同角色 Read 一次、复用注入）

unique_error_fingerprints << failure_cases（如 3 个指纹对应 15 个失败用例）
  -> 共享根因密集 -> 第三档：预扫描聚类修复（/t-tool t-web-demo-run-all scan）

两者均不显著，或 total_files < 5
  -> 保持现状（改造成本高于收益）
```

## 第三档命令联动

```bash
uv run scripts/web-demo-run-all.py scan --json <json_report>      # 纯 Bash fast 预跑，不修复
uv run scripts/web-demo-run-all.py cluster --json <json_report>   # 失败日志按指纹聚类
```

`cluster` stdout 单行 JSON 含 `total_files`、`passed`、`failed`、`unique_clusters`、`clusters[]`（`fingerprint`、`representative_error`、`affected_files[]`、`affected_cases[]`）。`/t-tool t-web-demo-run-all scan` 消费该结果按 unique cluster 单次修复并回扫受影响文件。

## 判定禁区

- 禁仅凭失败文件数下结论：必须看指纹去重数区分 1 个共享根因 vs N 个独立根因。
- 禁以 `total_duration` 充当 token 代理：耗时主要由环境重建与 Playwright 执行构成，token 取决于 Agent dispatch 次数与规范注入体积。
- 禁为 `total_files < 5` 的小批次做流程改造。
