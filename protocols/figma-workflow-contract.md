# Figma UI 工程工作流契约

`t-figma-assets`、`t-figma-impl` 与 `figma-impl` agent 的共享契约：命令签名、工作目录、资产 plan/manifest 与验收门禁。

## 协作范围

面向 UI 稿约 30% 即并行编码的场景（30% 非评分或前置门禁）。本轮范围以人类已确认区域为准；未定设计与素材缺口交人裁决，AI 不补全未确认设计。布局可先行、素材可延后，交付结论仅覆盖本轮确认范围；后续迭代由人发起下轮。

## 命令

```text
/t-tool t-figma-assets <figma-url> <target-file> [--asset-url <figma-node-url> ...] [--video-source <node-id>=<url-or-local-path> ...]
/t-tool t-figma-impl <figma-url> <target-file> <preview-url>
```

- `target-file`：须已存在、位于目标项目内且不含 `..`。
- `preview-url`：可选，仅在交付报告回显；页面验收归开发者，入口禁止启动或探测 dev server。
- `figma-url`：须可解析 `fileKey` 与 `nodeId`，指向整页或主 frame。

## 工作目录

两入口共享 `.ai/figma/<fileKey>-<nodeId>/`（同主稿 URL 同目录，由首个入口创建，无注册表、无状态文件）：

```text
.ai/figma/<fileKey>-<nodeId>/
├── source/baseline[-<block>].png   # 主稿与分块基准截图（分块、实现、人工验收比对）
├── source/asset-<node-id>.png      # image 独立隔离证据（持久化供 verify 消费）
├── context.md                       # 本轮派发输入（每轮重写，不跨轮）
├── assets-plan.json                 # 转换输入（image 必填 referencePng；batch/verify 消费）
└── assets-manifest.json             # 资产唯一映射（无素材时为 []）
```

- **职责正交**：`t-figma-assets` 负责位图/SVG/视频的发现、下载、转换、优化与 manifest 写入；`t-figma-impl` 负责 baseline 截图采集（仅比对，非素材准备）、布局/组件实现与已就绪素材绑定。
- **素材延后语义**：impl 可先于 assets 或在素材部分就绪时运行。manifest 缺失、条目缺失或产物未就绪时仅跳过对应素材，保留布局空间并留空继续他块；禁止生成空值/假路径 `src`/`url()`、替代图、占位视频或临摹/内联重画缺失 SVG。缺项不写 manifest，交付时按本轮节点树与 manifest 现查；manifest 存在或 `[]` 不代表素材齐全。
- **交付闭合**：交付前须完成 assets，重跑 impl 读取 manifest 绑定真实 `kind`/`outputPath`/`publicUrl`/`aspectRatio`，并重跑栈验证与素材 verify。重跑以目标代码现状为准，不重做已实现布局，未就绪素材续留空；存在留空禁止宣称整页完成。分块或数值误解按「布局决策」修正本轮 context 后再修实现。

## 还原原则

- **事实源边界**：目标项目代码、配置与 `AGENTS.md` 为工程约束；`baseline` 供比对、`asset-<node-id>.png` 经 SHA-256 绑定供 verify，均不得替代生产素材；MCP 节点树非 DOM。
- **结构与数值分工**：截图定视觉边界与 stacking（记录绝对定位、裁切、重叠、合成素材，不照搬 frame/group 层次）；节点树补精确数值、Auto Layout、约束、文本缩放与组件属性，禁以目测替代。
- **项目映射与保真**：优先映射项目现有组件、token、动效与响应式模式。测量宽高不足以证布局意图：保留与视觉一致的显式布局规则，缺失时按 `${T_TOOLS_ROOT}/guides/figma/reconstruction.md`「尺寸语义」重建并将依据写入 context 供交付引用；颜色、变量、字号、字重与文本内容保持精确事实。
- **分块推进**：单次 dispatch 承担 1 个视觉块或少量相邻小块，全块完成后交付人工验收。

## 布局决策

`context.md` 由 skill 分块后写入、每轮重写不跨轮，仅承载实现必需信息（不复述节点树）：

- **块清单**：块名、baseline 文件、节点 id、资产节点 id（资产以节点 id 直接对应 manifest `id`，不在 context 重复映射）。
- **观测数值**：截图不可读的精确尺寸/间距、显式布局属性与对应 viewport（缺失记未知，禁补造）。
- **共享规则**：本轮 token/组件映射、用户已答复裁决，以及主稿 viewport、适用断点、目标栈验证命令。

**裁决边界**：有据的技术布局与等效 CSS 自主决策；当项目约束、已确认设计与视觉/节点证据冲突，或不同解释改变视觉层级、内容展示或产品行为时，agent 仅返回问题与影响范围，由 skill 汇总问用户并将答复写入本轮 context（候选不得作已采用规则）。等待期间可实现无依赖部分，受影响部分保持未完成，禁止猜测、假值或反复重试替代裁决。

### 实现 agent 输出

沿用 `${T_TOOLS_ROOT}/protocols/agent-task-output-contract.md` 的 `task_completion` 信封，并在对象内扩展：

| 字段 | 契约 |
| --- | --- |
| `blocks_implemented` | 本轮完全实现的块名数组（部分实现不计入） |
| `assets_referenced` | 实际引用的 manifest `id` 数组 |
| `layout_decisions` | 本轮新增/修正决定：`[{block, rule, evidence}]`（供写入 context 与交付报告） |
| `layout_questions` | 待裁决项：`[{block, question, options, impact}]`（`impact` 须指明受影响部分及依赖块；无则 `[]`） |

存在布局待裁决或范围部分实现 → `status=partial`（`summary`/`next_steps` 明示进度与未完成项）；执行或栈验证失败 → `failed`；仅素材待补可报块实现 `success`，但须在 `summary`/`next_steps` 列出留空位置、缺口与待绑定项，禁止宣称整页可交付。

## 素材类型保真

- **类型校验**：baseline 与隔离 PNG 仅为视觉证据，不代表素材类型或生产替代品。assets 关联节点与 MCP 素材条目，结合条目格式与下载文件真实类型核定 `kind`（metadata 仅用于筛选；整节点 PNG 导出不证内部 SVG 为位图，见素材指南「素材识别与类型校验」）。识别不明或证据冲突交人确认，禁止改扩展名或伪造类型。
- **就绪与未就绪**：已就绪素材以 manifest `kind` 与校验产物为准；impl 对未就绪素材仅记已知预期类型，未知留待 assets 确认，禁止默认归为 `image`。
- **SVG 保真**：矢量按 `kind: svg` 导出优化并保留 `.svg`；禁止因预览工具不支持转 PNG/WebP、改后缀伪装或送入位图压缩/透明修复流程（仅开发者明确要求栅格化时走 `image` 并记录原因）。impl 按项目惯例引用 SVG（`<img src="...">`、CSS URL 或已配置 SVG 组件导入，不强制改内联），禁止以 baseline、隔离 PNG 或 MCP 临时 URL 替换。
- **延后绑定与交付核对**：延后绑定须同时核验类型、路径与比例；预期 `svg` 而产物为 `image` 等冲突视作未就绪交 assets 修正（明确栅格化除外）。交付前核对目标代码实际引用与 manifest 一致且 SVG 未被位图/证据图替代（素材 verify 不检查目标代码，不可替代此核对）。

## 资产 plan

`assets-plan.json` 为 `figma-assets.py batch` 输入，结构 `{"entries": [...]}`（无素材为 `[]`）。每条目必填非空字符串 `id`、`name`、`kind`、`source`、`outputPath`（`id` 与 `outputPath` 各自唯一，未知字段报错）：

- `kind`：`image | svg | video`；`source` 为本地原始路径（相对路径按项目根解析）；`origin`：`download-assets | url | local-file`（默认 `download-assets`，写入 manifest `source`）；`publicUrl`（`video` 必填，其余可选）。
- 扩展名强绑定：`image -> .webp`、`svg -> .svg`、`video -> .mp4`（内容不符报 `TYPE_MISMATCH`，回 assets 修正来源/计划，禁改后缀掩盖）。SVG 来源与产物须为合法 `<svg>` 根 XML，尺寸取根属性或 `viewBox`。
- `image` 专属字段（禁用于 `svg`/`video`）：必填非空 `referencePng`（同节点 `get_screenshot(contentsOnly: true)` 独立隔离 PNG，含不透明素材）；可选 `flattened`/`lossless`（默认 `false`）、`quality`（`1–100`，默认 `80`）、`maxWidth`（非负整数，默认 `0` 不缩放）。已移除 `transparent`/`alphaMask`/`unbakeColor`（按未知字段报错，无 override）。

**batch 前置校验与 image 算法契约**（任何转换前校验全量来源与证据，禁输出覆盖输入，默认拒绝覆盖已有输出）：

1. **参考合法性**：缺隔离 PNG 报 `REFERENCE_REQUIRED`；置于 plan 同级可清理 `raw/` 报 `REFERENCE_NOT_PERSISTENT`；解码失败阻断；全透明报 `REFERENCE_EMPTY`；源与参考宽高比允许 ≤1px 取整误差，否则报 `REFERENCE_BOUNDS_MISMATCH`；独立参考禁与原导出同路径。
2. **透明度判定**：`transparent = (min(reference_alpha) < 255)`（RGB PNG 隐式 alpha=255）；即使源图自带 alpha 仍以完整参考 alpha 为准，不透明参考同样强制校验。
3. **RGB 校验与去底色**：比较最长边 ≤256（原图自带透明度且分辨率高于参考时，共同采样尺寸 ≤ 参考宽高一半以双端低通抗锯齿；其余不放大参考）。参考不透明像素逐通道 MAE `> 4` 报 `REFERENCE_RGB_MISMATCH`。半透明像素误差：原图自带透明度时按参考 alpha 加权直通 RGB 差（可见颜色贡献），全不透明原图不加权；误差 `<= 4` 保留原 RGB。否则在 `0 < alpha < 240` 上对 `source = alpha * reference + (1-alpha) * background` 最小二乘拟合恒定底色：底色各通道须落 `[-4, 259]`（取整裁至 `[0, 255]`），无加权拟合误差 `<= 4` 且较原无加权误差改善 `>= 2`，否则报 `RGB_REPAIR_UNCERTAIN` 并停止（禁猜常见底色）。修复公式 `true = (baked - (1-alpha) * background) / alpha`（alpha=0/255 单独处理）。
4. **Alpha 合并与终检**：参考 alpha 缩放后与高清 RGB 合并（原图 alpha=0 暴露位以参考色补齐防黑边）；TinyPNG 压缩后以 Pillow Lanczos 缩放参考 alpha 重合并；WebP 终检逐像素校验 alpha 完全一致，否则报 `ALPHA_MISMATCH`。

fileKey/nodeId 一致性由 MCP 调用方保证；算法仅覆盖恒定底色烘焙（不保证渐变或复杂混合模式自动恢复），证据不确定须重导出不降级。全部转换复验成功后原子写 manifest，stdout 输出 `{manifestPath, total, warnings}`（`warnings` 当前为空数组，透明问题直接阻断）；失败不写半成功 manifest，旧 manifest 不代表本次成功。执行与恢复见 `${T_TOOLS_ROOT}/guides/figma/assets.md`。

## 资产 manifest

`assets-manifest.json` 是 impl 消费的唯一资产映射（batch 写入）；宽高与约分比例提取自最终产物，禁从 CSS 或 Figma 标注推算：

```json
[
  {
    "id": "1:5",
    "name": "hero",
    "kind": "image",
    "source": "download-assets",
    "flattened": true,
    "transparent": true,
    "alpha": {
      "referencePath": ".ai/figma/example-1-2/source/asset-1-5.png",
      "referenceSha256": "<script-generated SHA-256>",
      "mode": "unbake",
      "unbakeColor": "1e1e1e"
    },
    "sha256": "<script-generated SHA-256>",
    "planEntrySha256": "<script-generated SHA-256>",
    "outputPath": "public/assets/hero.webp",
    "publicUrl": "/assets/hero.webp",
    "width": 1920,
    "height": 1080,
    "aspectRatio": "16/9"
  }
]
```

- `kind`：`image | svg | gif | video`；`source`：`download-assets | url | local-file`；`flattened=true` 表示含文字合成图，impl 作单媒体元素引用，不再实现图内文字。
- `image.transparent` 为脚本计算值；`alpha` 记录参考路径、参考 SHA-256、`mode`（`reference-alpha | unbake`）与自动推导 `unbakeColor`（未去底为 `null`）。
- 全条目含最终产物 `sha256` 与 `planEntrySha256`（原 plan 条目按键排序、UTF-8、无多余空格 JSON 的 SHA-256，用于检出输入漂移），禁止手写或修补。
- `publicUrl` 供运行时使用（`video` 必填）；命名语义化并沿用项目风格（禁节点 id、hash 或 Figma 默认层名）；视频须具 MCP URL 或 `--video-source`，禁止以截图、GIF 或占位视频伪造。

## 验收

**素材确定性门禁**：项目根运行 `python ${T_TOOLS_ROOT}/scripts/figma-assets.py verify <plan>`（`--manifest` 可选）。校验 plan/manifest 逐项对齐、`planEntrySha256` 与输出文件 `sha256` 一致；复验每个 image 的真实 WebP、持久化参考 SHA-256、完整输出 alpha、透明结果与尺寸，及每个 SVG 的 XML 根、尺寸与比例。成功输出 `{"manifestPath": "...", "total": 1, "verified": true}`，失败非零退出。空 manifest 仅在 plan 为空时通过；旧 manifest、变更 plan 或替换文件一律拦截。verify 不读 `raw/` 且不重跑 RGB 拟合；旧 plan/manifest 须回 assets 重生。

**人工交付验收**（不派审计 agent）：本轮块完成、无未决待裁决项、栈验证与素材 verify 通过后交付人工，报告实现范围、布局调整与依据、`preview-url`（如有）及 baseline 位置。栈验证与 verify 不证明布局视觉正确，未比对页面不得宣称视觉通过。核查项：主稿 viewport 下块齐全且对齐/换行/裁切/重叠符基准、适用断点与内容增长无意外溢出/遮挡且保留明确截断规则、尺寸与 token 调整未破坏视觉层级、素材加载与视频可播（仅查本轮范围与既有适配规则，不凭静态稿新增产品行为）。缺陷回对应入口修复；数 px 间距/抗锯齿/字重微差由开发者裁量。

## 失败规则

- 缺失当前入口所需 MCP 核心能力或目标栈 → 给可操作提示并停止（素材处理依赖缺失归 assets，不阻断 impl 留空布局）。
- 必要素材无法下载、视频缺源或候选歧义 → assets 停止对应素材并暴露缺口；impl 留空续做布局，交付前返 assets 补齐。
- 布局待裁决 → skill 汇总问用户，答复写本轮 context 后继续，不视作执行失败重试。
- 存在未完成块、未解布局裁决、栈验证失败或素材门禁未通过 → 禁止宣称完成。
