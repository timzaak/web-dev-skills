# Doc Anchor 契约

`t-anchor` 为已发布需求文档声明与目标代码区间之间的确定性可验证链接（代码位置 + 内容哈希），以脚本校验替代 LLM 复核，实现零误报漂移检出。

## 锚点语法

紧邻被锚定声明的单行 HTML 注释：

```html
<!-- t-anchor: id=<slug> | <repo相对路径>:<起行>-<止行> | sha256=<64位hex> -->
```

- `id`：单文档唯一，kebab-case。
- 目标路径：项目根内相对路径，`/` 分隔；拒绝绝对路径、反斜杠与 `..` 越界。
- 行范围：1-based 闭区间，`止行 >= 起行`。
- 分层豁免：属机器元数据不参与渲染，不触发“PRD 禁止代码文件路径”规则。

## 哈希规范化

1. 提取目标文件 `起行..止行`（含端点）。
2. `CRLF` 与孤立 `CR` 统一转 `LF`。
3. 剥离每行行尾空格与制表符。
4. `\n` 拼接后按 UTF-8 编码取 SHA-256 64 位小写 hex。

哈希一律由脚本 `print` 子命令生成，禁止手写或 LLM 计算。

## 校验状态

| 状态 | 语义 | 处置 |
| --- | --- | --- |
| `ok` | 范围内容哈希匹配 | 证据链成立，声明具实现支撑 |
| `moved` | 同文件异位命中相同内容（行号漂移） | 观察项，提示更新行号；不计漂移结论 |
| `drifted` | 目标文件存在但锚定内容消失 | 强漂移信号；修正文档/实现或产品确认归调用方 |
| `missing-file` | 目标文件缺失 | 强漂移信号；同上 |
| `invalid` | 语法错误、`id` 重复、路径越界或范围非法 | 修正锚点元数据 |

无锚点文档不构成问题，仅作治理建议中的回填推荐。

## 宿主与写入责任

- **合法宿主**：已发布需求文档（`docs/prd/**/*.md`、`docs/user-stories/**/*.md`）。
- **临时产物排除**：`.ai/**` 不承诺锚点存活，调用方不对 `.ai/` 锚点下治理结论；`.ai/prd` 草稿默认无锚点，回填属发布后治理。
- **只读边界**：`t-dream` 仅可在报告中输出脚本算好哈希的建议锚点行，写入须经用户确认后另行执行。

## 脚本契约

入口 `${T_TOOLS_ROOT}/scripts/check-doc-anchors.py`，遵循 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（目标项目 `scripts/check-doc-anchors.py` 优先，插件脚本回退）：

- `verify <docs...> --project-root <根> [--json]`：校验全部锚点。JSON 返回 `{status, anchor_count, moved_count, anchors:[{id, source, line, target, start, end, status}], finding_count, findings:[{code, source, message, line}]}`；`status="failed"` 当且仅当 `finding_count > 0`（退出码 `1`，否则 `0`）。`findings` 错误码枚举：`INVALID_ANCHOR_SYNTAX | DUPLICATE_ANCHOR_ID | INVALID_TARGET_PATH | INVALID_ANCHOR_RANGE | MISSING_TARGET_FILE | ANCHOR_DRIFTED | DOC_NOT_FOUND`；`moved` 仅计入 `anchors`/`moved_count`，不影响退出码。
- `print <path> <start> <end> --id <slug> --project-root <根>`：输出可粘贴锚点行；路径或范围非法时退出码 `1` 并向 stderr 输出 `ERROR:`。

## 调用方

- `t-dream`：对范围内已发布文档执行 `verify` 并注入共享上下文包；`drifted`/`missing-file` 以 `验证方式: 脚本` 进入候选问题（消费规则见 `${T_TOOLS_ROOT}/protocols/dream-report-contract.md`）。
- **PRD 分层例外**：豁免 `guides/product/prd.md` 禁止项“具体代码文件路径列表”，对应 `protocols/prd-check-rubric.md` 相应条款。
