# Doc AI Flavor Gate

`t-doc` 第 6 步的双站 AI 味验证契约。残留信号的写作规则在 `skills/t-doc/references/writing-style.md`。

## 站点与调用

两站均免费、免注册，由一个脚本跑完：

```
${T_TOOLS_ROOT}/scripts/detect-ai-flavor.py <文件...> [--site both|zerogpt|hf] [--json]
```

| 站点 | 引擎 | 下限 | 证据 |
|---|---|---|---|
| zerogpt | zerogpt.com 非官方 web API | 200 字 | isHuman、aiWords 词级命中 |
| hf | HuggingFace Space `yuchuantian/AIGC_text_detector`（ICLR'24 中文检测器，`predict_zh` 端点） | 50 字 | label + 概率 |

可选人工复核：朱雀 `matrix.tencent.com/ai-detect`（中文权威、句级标色，但每次检测需手动过验证码，网页额度约 20 次/天，`scripts/zhuque-detect.js` 半自动）。批量需求可接腾讯云 EdgeOne Makers 官方 API（`@makers/zhuque-text`，每月 50 万 token 免费，需注册腾讯云）。

## 通过标准

- zerogpt：`isHuman ≥ 80` 且 `aiWords == 0`。
- hf：`label == 人类` 且 `prob ≥ 0.85`。
- **一致未过**（全部启用站点未过）才强制回修，脚本 exit 1；**分歧**（部分未过）exit 0 并提示，可选修订不强制——学术检测器对高结构密度章节（目录树、名词密集段）偏低是已知体裁偏差。

## 修订回路

未达标只改被标红句及相邻段（按 `writing-style.md`「检测器残留信号」），不动已通过部分；最多 2 轮，每轮后重跑。两轮仍一致未过：停止修订，向用户呈现两站分数与被标句子，注明检测未通过并交付当前版本，无需等待用户裁决。

## 降级

站点不可达或接口变更：脚本 exit 2 并给出浏览器手动回退指引；跳过故障站继续（`--site` 单站），交付说明显式注明「AI 味外部验证未完成（原因）」，禁静默省略。检测结果仅对话汇报，不写入目标项目。
