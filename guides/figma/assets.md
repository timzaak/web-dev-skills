# Figma 素材处理

数据结构、错误码与校验契约以 `${T_TOOLS_ROOT}/protocols/figma-workflow-contract.md` 为唯一真相源；本指南仅定义执行规程。

## 发现零散素材

先提取主 frame，再拉取同文件 page 清单与稀疏 metadata，依据节点名、类型、宽高与层级筛选候选。严禁对整文件逐节点拉取 `design_context` 或逐张截图预览。开发者传入的 `--asset-url` 直接入候选集；匹配不唯一时列 metadata 证据交人裁决。

## 素材识别与类型校验

下载前后按契约「素材类型保真」核验，仅处理本轮人类确认范围内的素材：

1. **元数据仅作筛选**：不得将 `GROUP`/`FRAME` 径直归为位图，也不得凭 `icon`/`logo` 命名判定 SVG（导入 SVG 可能已转为矢量编组），须结合资源返回识别。
2. **资源字段逐项关联**：`download_assets` 响应中 `export` 为整节点渲染、`rawImages` 为内部原始位图、`svgAssets` 为可用矢量，存在 `format` 时一并记录。外层 `export` 为 PNG 不覆盖内部 `svgAssets` 类型；版本缺字段时仅依实际返回判定；遇截断提示缩小至候选子节点重查，不得以空数组/缺字段推定整页无 SVG。
3. **去重与效果保真**：仅落位设计所需资产，禁对同节点重复落位整图、内部位图与 SVG。原始位图叠加裁切/遮罩/效果时与成品不等价，须采用节点渲染导出以与隔离证据边界一致。
4. **下载后实质探测**：写 plan 前校验真实格式——SVG 解析 XML 根与尺寸，位图经解码器校验，视频经 `ffprobe` 校验媒体流（无扩展名临时 URL 不影响判定）。声明格式与实质不符、预期矢量仅得位图或归属设计位不明时，保留文件并列节点与双格式证据交人确认/重导，严禁自动降级或仅改后缀放行。
5. **契约执行**：按确认类型填扩展名并运行 `batch`；脚本报类型错须修正来源或 plan 后重跑，禁手写 manifest。未就绪项交 `impl` 留空，素材就绪不等价于整页可交付。

## 合成含文字图片

图片、装饰与文字构成不可拆营销素材时，定位覆盖全部元素的最小父节点整块导出。先核查节点是否含按钮、动态价格、本地化文案或 live UI，存在即先询问。成品在 manifest 标 `flattened: true`，页面严禁重复渲染同文案。

## 下载原始素材

确认节点后一律通过 Figma MCP `download_assets` 导出（`get_design_context` 内 URL 仅作识别参考，禁作下载源）：

- **倍图策略**：位图节点默认统一 3x 导出（含 banner/hero/主图/图标/装饰），仅用户显式指定倍数时覆盖，禁按尺寸自动降倍。调用 `download_assets` 须显式传 `defaultScale: 3`（或用户值），禁省略后继承 MCP 默认 1x 或节点旧配置。SVG 保持矢量不套倍图。
- **尺寸核对**：节点 `export` 解码宽高须匹配渲染边界 × 倍数（允许裁切/效果像素取整）；`rawImages` 为上传原图，不套 `× 3` 校验。若意外得 1x 图，核对工具入参与响应后重导；工具受限则报缺口，禁原样空转重试或本地插值放大。
- **格式与落盘**：位图导出 PNG/JPEG，矢量导出 SVG；临时 URL 立即下载至 `.ai/figma/<fileKey>-<nodeId>/raw/`，严禁写入生产代码；manifest 中 `source` 记 `download-assets`。

## 隔离证据与自动透明修复

全部 `image` 条目（含照片与视觉不透明图）须采集同节点独立隔离 PNG，禁由 AI 主观豁免。自动判定与错误码见契约「资产 plan」。

- **采集与绑定**：逐项调用 `get_screenshot(contentsOnly: true)` 落盘 `source/asset-<node-id>.png`（`:` 换 `-`）并填入 plan `referencePng`。须覆盖导出节点完整边界（禁整页截图、原始 image fill 或异节点替代）；按 metadata 长边设 `maxDimension` 防默认降采样。
- **只写不覆**：同稿隔离证据写入后复用；设计变更或重采须使用版本后缀新文件并更新 plan，不覆盖旧快照。截图失败或无 PNG 即停止。
- **自动修复与去人工覆写**：plan 禁用旧字段 `transparent`/`alphaMask`/`unbakeColor`。脚本自动以参考 alpha、RGB 一致性校验与恒定底色拟合完成无损/去底色修复，TinyPNG 后复原完整参考 alpha 并逐像素核验（仅显式 `maxWidth` 才缩放高清 RGB）。不确定时重采导出与隔离证据，禁猜底色或人工 override。AI 须保证两次 MCP 请求的 `fileKey`/`nodeId` 严格一致。

## 批量转换、SVG 优化与视频管线

1. **执行与依赖**：在目标项目根运行 `python ${T_TOOLS_ROOT}/scripts/figma-assets.py batch <plan>`（缺 Pillow 执行 `python -m pip install Pillow`）。单张临时转换用 `image <source> <output> --reference-png <isolated.png>` 或 `svg|video` 子命令（不可替代 `batch` manifest）。预处理、TinyPNG 与待验临时文件均落系统临时目录，校验通过后原子落位 `outputPath`，不在目标资产目录留 `.tmp*`。
2. **TinyPNG 代理**：PNG 压缩经 `kyz daemon` tinify 代理（默认 `127.0.0.1:8477`，`--tinypng-proxy` 覆盖，转发 `Host: api.tinify.com` 并自动取 token）。执行前查 `kyz daemon status` 确认 `proxy_listen` 就绪；遇代理/上游错误（401、429、body 超限）立即停止转述，禁回退本地有损压缩；单图超默认 10 MiB 先调大 `request_body_limit_bytes`。
3. **SVG 优化**：`kind: svg`、`outputPath: *.svg` 由 `batch` 经 SVGO（默认预设 + multipass）清理冗余并提取 `width`/`height` 或 `viewBox` 写入 manifest。缺 SVGO 运行 `npm install -g svgo` 后重跑，禁直接拷贝原文件。
4. **视频管线**：Figma MCP 无原视频时接收开发者 URL 或项目本地路径为 `source`；`batch` 转码为 H.264/AAC、`yuv420p`、`faststart` MP4 并校验 codec/尺寸/moov 顺序。HTTP Range 属部署能力，页面验收时另行请求验证。
5. **失败恢复与验收门禁**：失败时保留 plan 与 `raw/`，修复重跑；输出已存在默认阻断，`--overwrite-existing` 前须逐项确认属本轮失败残留或已获替换授权。`batch` 成功后于目标项目根运行 `python ${T_TOOLS_ROOT}/scripts/figma-assets.py verify <plan>`，通过后方删 `raw/`，保留 plan、manifest 与 `source/asset-*.png`，回报 stdout 汇总 JSON 与 manifest 路径（`verify` 无 `raw/` 依赖，`impl` 交付前可重跑）。含旧透明字段的 plan/旧 manifest 无复验依据，须补齐隔离 PNG、移除旧字段后重跑 `batch`；`verify` 失败回 `assets` 修复，禁人工签字绕过脚本门禁。
