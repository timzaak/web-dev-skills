# Doc AI Flavor Gate

`t-doc` 第 6 步按大纲的正文语言分批运行。中文传 `--lang zh`，英文传 `--lang en`，省略时沿用中文。代码和英文术语不改变正文语言。中英对照稿按语言分开检查，无法分离或其他语言仅做人工文风自检并报告范围。

```bash
python "${T_TOOLS_ROOT}/scripts/detect-ai-flavor.py" <文件...> --lang zh --site auto --json
```

## 检查范围与路由

- 所有模式先在本地提取正文，跳过常见 Markdown 标题、元数据、代码、命令、目录树、表格和链接目标。复杂 MDX、嵌套标记和未标记命令可能漏过滤。需保密、用户要求离线或项目禁止外发时用 `--site local`，不向站点发送内容。
- 本地检查定位预告、填充语、模糊背书、聊天残留和聚集的营销词。按 `humanizer.md` 和 `writing-style.md` 复核上下文，保留真实引用和技术含义。命中是编辑建议，不投票，不按次数打分。
- 默认 `--site auto` 将提取后的正文发往对应站点。中文用 HF，检测到 kyz 朱雀代理规则时加朱雀，未配置无需注册。英文用 HF 和 ZeroGPT。单独指定 `hf`、`zerogpt`、`zhuque` 可复测，`both` 兼容原 ZeroGPT + HF 组合。朱雀仅用于中文。
- 各站检查同一份分块，按原文行、句末、空白依次选边界，无法切分才硬切。每块最多 420 字符，尽量留足 200 字符尾段。字符数是近似限制，[HF 模型](https://huggingface.co/spaces/yuchuantian/AIGC_text_detector/blob/main/app.py) 仍可能截断超过 512 token 的输入。分块只定位范围，不能当作逐句标红。

| 站点 | 脚本最低字符数 | 每块判据 |
|---|---:|---|
| HF | 50 | 中文 `predict_zh` 返回 `人类`、英文 `predict_en` 返回 `Human`，且概率 ≥ 0.85 才通过。标签错配为接口异常。 |
| ZeroGPT | 200 | 非官方接口。要求 `textWords` 为正整数，`isHuman ≥ 80` 且 `aiWords == 0` 才通过。中文可能返回 0/0，词数无效时只保留原始分数。 |
| [朱雀 Makers API](https://pages.edgeone.ai/zh/document/models-vendors-zhuque) | 50 | 分段标签 1 计未过，2 仅提示，全部为 0 才无提示。消耗 Makers 模型额度，API Key 仅由 kyz 注入。 |

## 可选的朱雀接入

只在首次启用或排查朱雀时执行。已有配置先核对，禁止覆盖其他代理规则或重复创建密钥。

1. 在 [Makers 控制台](https://console.cloud.tencent.com/edgeone/makers?tab=models&subTab=apikey) 创建或复用专用 API Key。用户在本机终端运行 `kyz vault unlock` 和 `kyz set --service zhuque api-key`，按隐藏提示输入原始 Key，不加 Bearer 前缀。不要在命令参数、对话、项目文件或环境变量里放密钥。
2. 用 `kyz config path` 定位配置，在文件末尾追加一次 [朱雀代理规则](${T_TOOLS_ROOT}/skills/t-doc/references/kyz-zhuque.toml)。只授权该主机、分类路径前缀和 POST 方法。监听地址用 `127.0.0.1`，建议启用 kyz 的 token 认证。
3. 运行 `kyz daemon start`（已运行则 `kyz daemon reload`），用 `kyz daemon status` 核对监听地址。传入至少 50 字的非敏感中文样文，用 `--lang zh --site zhuque --json` 检查是否取得 `segments`。高风险标签表示样文触发检测，接口仍已连通。
4. 已配置但代理未启动、凭据缺失、配额不足或接口异常时标为未完成。核对服务名、键名与规则后重跑。禁止回退到明文 Key 或绕过代理直连。

## 结果与修订

`--json` 的 stdout 为文件数组，状态摘要走 stderr。每篇含 `file/lang/sites/status`，可读时含 `chars/prose_chars/local`。本地命中给出原文行号 `line`、类别 `rule` 和片段 `match`。在线 `chunks` 按顺序记录块号 `number`、原文起止行 `start/end`、字符数、状态和各站结果或错误。单块时也保留顶层站点字段。朱雀位置相对提交的块，不能直接当原文件偏移。

按块判定，整篇和批次取最高优先级。仍逐块处理已完成的结果，禁止把不同块的失败合并成一致未过。

1. `incomplete`（exit 2）文件不可读、无正文、低于任一所选站点下限、接口异常或站点不可达。保留本地结果和其他站点证据，同篇故障站停止重试。修复后重跑原命令；单站补跑仅合并同版同块证据。仍有缺口时交付注明「AI 味外部验证未完成」及原因，禁止静默判通过。
2. `revise`（exit 1）同块所有选定站点均未过。显式单站仅代表该站，不能替代自动模式结论。回第 5 步只改有证据的问题及必要相邻句，保留命令、事实、引用和结论强度。每轮重跑，最多两轮。无可定位问题或仍未过时报告范围、实际分数和原因，交付当前版本。
3. `mixed`（exit 0）同块站点分歧，提示复核。自动模式只有 HF 或朱雀仅有疑似信号且无站点未过时记 `advisory`（exit 0），说明单站结果或疑似范围。两者均不强制回修。
4. `pass`（exit 0）所选站点通过。`local`（exit 0）仅完成本地检查，报告命中和未做外部验证。检测结果只在对话汇报，不写入目标项目。

中文需要人工复核时可用 `${T_TOOLS_ROOT}/scripts/zhuque-detect.js`，网页验证码由用户完成。
