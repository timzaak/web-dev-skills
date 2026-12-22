# 像素游戏素材实践指南（Pixel Art Assets）

制作、生成、导入或审查像素风格游戏素材（角色、道具、Tileset、精灵表、动画），以及配置 Aseprite 导出管线与渲染采样参数前读取。本指南整理自 Derek Yu、Saint11（Pedro Medeiros）、Lospec 社区及 Aseprite 导出实践。引擎渲染基线以目标项目锁定的技术栈文档为准（如 Phaser 的 `pixelArt` / `roundPixels` 即本规范「整数缩放」「子像素闪烁」条目的引擎承接）。

## 前期规范（Pre-production Constraints）

开工前锁定以下参数，制作期间不再变更：

- **小画布（Small Canvas）**：角色与基础图块优先从 `16×16` 或 `32×32` 开始，确认可读性与制作成本后再评估更高分辨率（如 `96×96+`）。
- **像素密度（Texel-to-Pixel Ratio）**：全项目统一目标逻辑分辨率、摄像机缩放与格子大小；禁止混用不同颗粒度或被任意缩放的素材。
- **受限色板（Limited Palette）**：采用 **8–32 色** 受限色板（可从 Lospec 选用或自建），按关卡/生物群系切分色板，不整款游戏共用一个超大色板。

## 绘制与美术规范（Drawing Conventions）

- **色相偏移（Hue Shifting）**：阴影向冷色（蓝/紫）偏移，高光向暖色（黄/橙）偏移；不通过混黑降亮度或混白提亮实现明暗变化。
- **选择性描边（Selout）**：避免所有物体统一使用纯黑 `1px` 外框；用比相邻固有色略深的同类色描边，保留体积感。
- **抗锯齿（Anti-aliasing，AA）**：仅在弧线转折处少量使用；需要旋转或非整数缩放的资产应减少 AA，避免模糊。
- **视觉层级与可读性**：预留 2–3 个高饱和强调色专供可交互物、收集品与敌人；背景降低对比度与饱和度。
- **剪影（Silhouette）优先**：动画先用纯黑剪影验证待机、跳跃、攻击等状态在剪影状态下即可辨识，再细化五官与纹理。

## 常见缺陷排查清单（评审必查）

| 缺陷 | 识别特征 | 修正原则 |
| :--- | :--- | :--- |
| **Mixels（混杂像素尺寸）** | 同屏像素颗粒大小不一致 | 严格对齐统一网格与 texel-to-pixel 比例 |
| **Pillow Shading（枕头阴影）** | 高光堆正中、四周边缘一圈均匀变暗 | 设定唯一外部光源方向（如左上），按受光面分布明暗 |
| **Banding（色带/等高线）** | 多阶阴影平行贴着轮廓一圈圈排开 | 打破平行对齐，改变色块粗细，必要时少量抖动（Dithering） |
| **Jaggies（锯齿）** | 斜线/曲线阶梯步长忽大忽小（如 `4-1-3-1`） | 保持阶梯步长规律递增/递减（如 `1-2-3`） |
| **Doubles（双点）** | 线条拐角出现多余的 `2×2` 块 | 删掉多余拐角像素，保持 `1px` 单线流畅过渡 |
| **子像素闪烁（Shimmering）** | 移动时像素忽宽忽窄、边缘抖动 | 渲染位置对齐整数像素（Phaser 开启 `pixelArt` / `roundPixels`） |

## 场景与动画（Scenes and Animation）

- **模块化 Tilemap 与 Autotiling**：地形/墙面按网格制作无缝图块；4-bit（16 块）覆盖四向邻接，8-bit / Blob（47 块）覆盖斜角与圆润边缘。图块完成后**尽早放进引擎实测**，排查重复感过强、平铺痕迹明显的图块。
- **Tags 管理动作**：在 Aseprite 时间轴用 **Tags** 划分状态（`idle` / `walk` / `attack` 等），不拆散为多个独立文件导致基准线难以统一。
- **引擎内验收（In-engine Acceptance）**：以引擎内实际运行表现验收——可读性、动画节奏与游戏手感（Game Feel）达标即推进，不在单帧静图上过度打磨。

## Aseprite 导出与引擎采样（Export and Sampling）

- **整数缩放（Integer Scaling）**：只按 `1x / 2x / 4x` 等整数倍导出或渲染，禁止 `1.5x` 之类非整数缩放。
- **引擎采样设置**：纹理使用 **Nearest-Neighbor（Point）过滤**，并**关闭 Mipmaps**。
- **防渗色（Extrude / Padding）**：导出精灵表时帧间留 **1–2px Spacing（间距）**；存在缩放或子像素采样风险时开启 **Extrude（边缘外扩）**，避免采到相邻帧或透明边产生杂线/光晕。
- **Trim Cels 与 Pivot**：
  - 动画精灵表建议**不勾选 Trim Cels**，保持统一画布尺寸与固定基准线（如脚底对齐），防止帧间抖动。
  - UI 或打包图集若勾选 Trim Cels，必须同步导出 **JSON Data** 以保留偏移与 Pivot 元数据。
- **CLI 批处理（Batch Processing）**：重复的导出、打包、色板校验优先使用 Aseprite `--batch` CLI + Lua 脚本保持确定性，不依赖手工重复点选。

## 推荐参考（References）

- Derek Yu 像素画教程：https://derekyu.com/
- Saint11（Pedro Medeiros）像素画图文教程：https://saint11.art/
- Lospec 色板与社区教程：https://lospec.com/
