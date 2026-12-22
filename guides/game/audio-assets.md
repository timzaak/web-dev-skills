# 游戏音频（音乐与音效）实践指南

为浏览器游戏或游戏 Demo 选型、生成、接入音频（音效/背景音乐/环境音，SFX / BGM / Ambience）时读取。整理自 2026 年 AI 音频工具生态、游戏 Agent Skills 社区与 vibe coding 开发实践；工具授权速查见文末。引擎接线基线以目标项目锁定的技术栈文档为准（如 Phaser 的 Sound Manager 即本规范 Web Audio 条目的引擎承接）。

## 0. 路径选型（Path Selection）

| 声音 | 做法 | 章节 |
| :--- | :--- | :--- |
| 街机/短促 SFX（跳跃、拾取、UI、射击） | 程序化合成（Procedural Synthesis），代码即资产 | §2 |
| BGM、氛围底噪 | AI 生成或 CC0 库，统一做无缝循环（Seamless Loop） | §3、§4 |
| 人声、对白 | 采样或 TTS，不做合成尝试 | — |

接入顺序：先按 §1 搭建音频骨架并接入一条占位 BGM，跑通手势解锁与音频总线并验收「能出声、接线正确」；正式资产随后按 §2–§4 逐个替换。资产打磨不作为早期接入的前置条件。

## 1. 音频总线（Audio Bus）与手势解锁（User-gesture Unlock）

`src/audio/audio.ts`（引擎项目写引擎等价物），一次搭好：

1. 模块顶层创建**唯一** `AudioContext`；
2. 两条独立总线 `sfxBus`、`bgmBus` 汇入压缩器再进 master：

```ts
const ctx = new AudioContext();
const comp = ctx.createDynamicsCompressor();
comp.threshold.value = -12;
comp.ratio.value = 12;
comp.attack.value = 0.003;
comp.release.value = 0.25;
const sfxBus = ctx.createGain();
const bgmBus = ctx.createGain();
sfxBus.connect(comp);
bgmBus.connect(comp);
comp.connect(ctx.destination);
```

3. 手势解锁：监听挂载一次，首次触发后即移除：

```ts
const unlock = () => {
  ctx.resume();
  removeEventListener('pointerdown', unlock);
  removeEventListener('keydown', unlock);
};
addEventListener('pointerdown', unlock);
addEventListener('keydown', unlock);
```

4. 生命周期与持久化：`visibilitychange` 隐藏时 `ctx.suspend()`、恢复时 `resume()` 并按暂停时长校正固定步长游戏时钟；music/sfx 音量分开存 `localStorage`，首次播放前应用并 clamp 非数值。iframe 内嵌等场景解锁后仍为 suspended 时，UI 显示 tap-to-play 遮罩，不静默保持无声。

Phaser 项目把以上约束映射为 `this.sound` 的音量分类与 SoundManager 生命周期；解锁、总线、循环语义不变，接线细节以锁定版本文档为准。

## 2. 程序化合成 SFX（Procedural SFX）

**调度规则**：起止时间全部对 `ctx.currentTime` 计算，不用 `setTimeout`；`exponentialRamp` 不接受 0，衰减目标写 `0.001`。

**跳跃音效参考实现**（square 上扫 + 指数衰减）：

```ts
function jump() {
  const t = ctx.currentTime;
  const osc = ctx.createOscillator();
  osc.type = 'square';
  osc.frequency.setValueAtTime(220, t);
  osc.frequency.exponentialRampToValueAtTime(660, t + 0.15);
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.4, t);
  g.gain.exponentialRampToValueAtTime(0.001, t + 0.25);
  osc.connect(g).connect(sfxBus);
  osc.start(t);
  osc.stop(t + 0.25);
}
```

其余配方同构：

| 音效 | 配方 |
| :--- | :--- |
| 金币 | triangle，`setValueAtTime` 880 → 1318.5Hz 两步琶音 + 指数衰减 |
| 激光 | sawtooth 1200 → 200Hz 下扫 + 衰减 |
| 爆炸/受击 | 启动时预生成一次 0.5s 白噪声 buffer（约 88KB 内存）复用；播放时 lowpass 800 → 100Hz 扫频 |
| 金属撞击 | 同噪声 buffer + bandpass（Q=4） |
| 盾反/偏转 | 同噪声 buffer + highpass |

**变奏（Variation）**：每次播放把起始频率乘 `0.95 + Math.random() * 0.1`，降低同一音效的重复感。同类配方超过 6 个时抽共享 helper，不复制粘贴。

**8-bit/复古风走 jsfxr 路线**：音效表示为一条短字符串，运行时用 npm 包（`jsfxr`）渲染成 AudioBuffer，仓库不存任何 wav；字符串进常量文件随代码一起 review。

**并发自检**：连播 10 个金币音效用 `AnalyserNode` 查峰值无削波（Clipping）；削波时先降单音量，不动总线。

## 3. BGM 无缝循环（Seamless Loop）

1. **获取**：CC0 库（Kenney 音频包、Freesound 筛 CC0 条目）直接选曲；或走 §4 AI 流程生成（选器乐向工具，见文末速查）。
2. **裁循环点（Loop Points）**：找乐句/小节边界（乐句尾静音前一瞬），在该点裁剪；首尾各加 10–30ms Fade In/Out（Audacity 选区淡化或等价工具）。
3. **导出**：`ffmpeg -i bgm.wav -c:a libopus -b:a 32k bgm.opus`（60s 立体声约 240KB）；Safari 回退 AAC/MP3。
4. **播放**：`AudioBufferSourceNode` 设 `loop = true` 接 `bgmBus`，不用 `<audio>` 标签（循环有接缝、也不进总线图）。
5. **接缝自查**：循环点回放无咔哒/停顿；异常时回第 2 步更换裁剪点，不以 JS 侧处理掩盖循环缺陷。

## 4. AI 生成工作流（BGM 与复杂音效）

1. **列声音事件表**：从设计与故事出发，按 `事件 → 类别（sfx/bgm/ambient）→ 参数（音量范围、变奏、衰减、是否循环）` 列表；表即接线清单，代码按表挂触发。
2. **批量生成草稿**：同一情绪/事件标签生成 4–10 个候选。
3. **试听初筛（Audition Screening）**：每个只听前 10 秒，标 keep/change/drop；不精修未入选者。
4. **精修入选候选**：循环裁剪走 §3 第 2 步；响度（Loudness / True Peak）对齐项目目标，true-peak 不越限。
5. **登记**：写入 §5 资产清单后该资产才算完成。

**音效 prompt 公式**：`声源 → 接触面 → 动作 → 距离`。例：`heavy boots on wet gravel, walking slowly, close` 优于只写 `footsteps`。

**BGM prompt 要素**：`情绪 + 配器/风格 + BPM + instrumental loopable`；需要自适应音乐（Adaptive Music，战斗/探索层按拍交叉淡化）时，选择能导 stems 的工具，分层对齐同一 BPM。

## 5. 资产清单（Asset Manifest）与验收

**manifest**（`assets/audio/manifest.json` 或等价清单）每个正式资产一条：

```json
[
  { "file": "bgm_main.opus", "source": "suno", "plan": "pro", "date": "2026-12-01", "license": "Suno ToS at generation time" },
  { "file": "coin.opus", "source": "synth:web-audio", "license": "CC0" }
]
```

- `license` 查不清的文件不进正式资产；占位期例外须标 `placeholder`。
- **Agent 数值化验收**：Agent 无法执行听觉判断，按可测指标收口——文件可解码、时长符合事件表、响度峰低于 0dBFS、BGM 循环接缝首尾样本无削波突变；人耳试听为最终收口，两者在验收报告分开记录。

## 6. 授权速查（Licensing Quick Reference）

| 渠道 | 商用条件 |
| :--- | :--- |
| Suno / Udio / AIVA / ElevenLabs | 免费档仅个人非商用；商用须付费档订阅期内生成并下载，不追溯免费期作品 |
| Meta MusicGen | 代码 MIT、权重 CC-BY-NC，权重不可商用 |
| Stable Audio Open | 本地运行；年收入 <$1M 团队商用免费，附 "Built with Stable Audio" 署名 |
| CC0（Kenney、jsfxr/plinkfx 产物、Freesound CC0 条目） | 无限制；Freesound 非 CC0 条目逐条确认 |

免费档产物只当占位/demo 用；要发布的项目在上架平台（如 Steam）按平台要求披露 AI 生成内容。

## 7. 工具索引（Tool Index）

- jsfxr（sfxr.me，npm `jsfxr`）/ plinkfx：音效即代码，CC0
- Kenney.nl、Freesound.org：素材库
- Stable Audio Open：本地文生音频（huggingface.co/stabilityai/stable-audio-open-1.0）
- Suno（suno.com/mcp，可接 agent）/ Sonauto / AIVA / ElevenLabs Sound Effects：AI 生成，先过 §6
- MDN《Audio for Web Games》：https://developer.mozilla.org/en-US/docs/Games/Techniques/Audio_for_Web_Games
