# Changelog

所有版本号以根目录 `VERSION` 为唯一来源，由 `check_visual_system.py --strict` 校验文档一致性。

## 0.5.0 — 2026-11-13

- **按「直接搬」整套搬运参考项目地球素材**：`vendor/three-scope-map/` 落地 7 张贴图、`world-outlines.f32.gz`（291,142 个 Float32 顶点 / 半径 2.012）、`hologram-mask.rgba.gz`（3072×1536 RGBA 四通道）、上游 `asset-sources.json` 逐文件溯源、完整 `LICENSE` / `NOTICE` / `THIRD_PARTY_NOTICES.md` 与第三方许可原文，共 26 个文件、23,153,738 字节，逐字节未改。
- **授权条款核准更正**：上游 `Summer Platform Restriction License 1.1` 第四条禁止的是**「对外收费提供」可复用地球/地图能力**，第二条明确允许免费分享修改版、普通商业项目、大屏及客户定制交付，第 34 条不限制思想、方法与数学概念。此前 0.3.0 / 0.4.0 文档称「禁止封装进组件库/模板库/资源包」漏掉了「收费」限定，属不准确表述，本版在 README / DESIGN / NOTICE / vendor README 中全部更正。本库 MIT 免费开源、不销售，不触发该条；转为收费产品前需按第八条取得书面许可。
- `globe.html` 新增**全屏真实球形地球**：three.js r176 官方卫星影像 + 法线/高光/夜灯 shader、大气 fresnel 辉光、云层、291,142 顶点球面轮廓、全息图集陆地发光、星空、三层轨道环与外圈刻度、12 个真实 GCJ-02 节点与 16 条 slerp 大圆航线（`TubeGeometry`）。可拖拽旋转、滚轮缩放、主色/发光实时联动、可关闭动效；点「下钻」进入 `cosmos.html` 腾讯地图官方底图。
- three.js r176 用 esbuild 打包为 692,693 字节 IIFE 随附在 `vendor/three/three-0.176.0/`，含 MIT 原文；核心组件库仍零依赖，仅该可选舞台使用 vendored 运行时。
- `scripts/build_geo_cache.py` 复刻上游「构建期预烘焙 + 哈希锁 + `--check` 判 stale」：把 gzip 几何转 base64、贴图转 data URI（规避 `file://` 下 WebGL 纹理跨域），生成 `src/globe/geo-cache.js`（2,556,958 字节）与 `texture-cache.js`（4,369,787 字节），并输出 16 项 `asset-manifest.json`。运行时 `DecompressionStream('gzip')` 解压，**双击即可离线运行**。
- 权利未确立素材显性隔离：阿里云 DataV `china.json`、geojson.cn `zhejiang.json`、含国界 `world.json`、南海语境数据移入 `geography/restricted/`，附 `RIGHTS-UNRESOLVED.md` 与删除指引，不参与任何渲染链路；`--strict` 会锁定隔离状态。
- 校验器新增 17 项球形地球门：脚本加载顺序、装饰轮廓与官方底图边界声明、上游 LICENSE/NOTICE/第三方声明随附、四个文件的作者署名保留、three.js MIT 原文、16 项素材哈希、gzip/解压哈希锁、官方 API 使用、动效与 token 路径、CSS 无硬编码主色、12/16/291142/3072×1536 数字一致性、受限数据隔离、预览资产真实性。快照新增 `globe` 组 7 个哈希。
- `scripts/make_preview.py` 新增 `--only globe` / `--globe-frames` / `--globe-step`，球形地球帧启用 `--use-angle=swiftshader` 软件 WebGL；`docs/globe.png` 与 12 帧 `docs/globe.gif` 均由本机 Chrome 真实渲染。
- 验证从「四道门」升级为**五道门**，新增 `build_geo_cache.py --check`。README / DESIGN / PRODUCT / NOTICE / CONTRIBUTING 全量同步素材来源、授权边界、离线机制与隔离规则；版本整体升至 0.5.0。

### 0.5.0 补丁（同日，版本号不变）

- **修复「动效都不见了」**：此前 6 张分组件 GIF 由 `docs/motion-stage.html` 逐帧注入相位重绘，总览页只有 4 个极弱的 CSS 动画，打开 `index.html` 看到的几乎全是静态组件。现把 11 处**真实运行时动效**补进 `src/motion.css`（限定 `.lf-grid`，避免干扰舞台的确定性逐帧渲染）：面板光晕呼吸、HUD 环进度、数据条波动、水晶浮动、图表柱起伏、KPI 发光、告警灯脉冲，并收紧 HUD 刻度旋转；扫描线、点阵扫光、状态脉冲保留。全部为纯 CSS，可被像素回归冻结在固定相位，并自动服从 `lf-motion-off` 与系统「减少动态效果」。
- 新增**第六道门** `scripts/check_live_motion.py`：真实 Chrome 打开 `index.html`，逐项读取 11 个组件的 computed `animation-name`，加上 `lf-motion-off` 后断言全部为 `none`，防止「预览动、页面静」再次退化。
- 重生成 `docs/preview.png` 与 12 帧 `docs/preview.gif`（帧间最大平均通道差 1.311），重接受 `tests/visual-contract.json` 与 `tests/pixel-baseline.png`。六道门全绿：静态契约 163/0、浏览器冒烟 10/0、像素回归 2/0、React SSR 12/0、素材哈希锁 OK、运行时动效 11/0。

### 0.5.0 发布准备（同日，开源到 GitHub）

- 仓库已上线：**https://github.com/nan321xzc-ai/lumen-frame**（Public / main / tag `v0.5.0`，87 个文件）。README 顶部加 CI 与 license badge、仓库地址与 clone 指引。
- **CI 跨平台修复**：`scripts/browser_smoke.py` 的 `find_chrome()` 原先只列 Windows 绝对路径，GitHub Actions 的 Ubuntu runner 会找不到 Chrome；新增 `shutil.which()` 兜底查 `google-chrome` / `chromium` / `microsoft-edge` 等 PATH 名，`check_live_motion.py` 复用同一函数，Windows 行为不变。

- **公开发布合规清理**：权利未确立的行政 GeoJSON 不再随仓库分发。本机学习副本保留在 `vendor/three-scope-map/geography/restricted/`（5 个文件、13,519,488 字节），由 `.gitignore` 排除；校验器改为「本地隔离态 / 发布态」双通过，并新增一项检查锁定 `.gitignore` 规则，防止误提交。`asset-manifest.json` 的 16 项哈希不含该目录，`build_geo_cache.py --check` 不受影响。
- `CITATION.cff` 作者从占位名改为本机 git 身份 `Dali`；README / NOTICE / DESIGN / PRODUCT / CONTRIBUTING / vendor README 同步为「公开仓库不含 restricted 目录」。
- 新增 `.github/workflows/verify.yml`：push / PR 自动跑静态契约、素材哈希锁、运行时动效探针、浏览器冒烟与 React SSR；像素回归因基线绑定单机字体与 Chrome，故意不在 CI 跑。
- 静态契约仍为 163 项：移除「本地隔离说明文件必须存在」一项，新增「`.gitignore` 必须排除 restricted 目录」一项，两项一进一出。

## 0.4.0 — 2026-11-13

- **主舞台改为真实地图**：`cosmos.html` 从抽象球面改为腾讯地图 GL JS 官方底图（默认代理模式、`_TMapSecurityConfig`、SDK URL 不带 key、占位符原样保留）。国界、行政区与地名一律由官方底图提供，本库不自行绘制任何边界。
- `src/cosmos.js` 重写：用官方 `TMap.MultiPolyline`（`enableGeodesic: true`）/ `MultiMarker` / `MultiLabel` 绘制 12 个真实 GCJ-02 城市节点与 16 条大圆航线；`MutationObserver` + `setStyles` 让主色/发光切换同步到官方图层；Canvas 层只画星场、外圈刻度、轨道弧与扫光，不含坐标。
- 移除抽象球面整套：`src/sphere-mask.js`、`scripts/build_sphere.py` 及其生成物，不再分发任何非地图的「假地球」。新增明确的降级状态条：代理或 SDK 未就绪时只显示非地理装饰层与提示，不冒充地图。
- 校验器合规门重写为 17 项：代理配置顺序、双占位符、零 key、官方图层类名、geodesic 选项、固定容器高度、动效与 token 路径、节点/航线数量一致性（12/16/索引合法）、合规模板、禁用地图源、无遗留派生地理数据集。快照组由 `cosmos` 改为 `realmap`，新增 `cosmos.css` 哈希。
- `scripts/make_preview.py` 新增 `--tmap-port` / `--tmap-secret`（仅对临时预览页注入本地代理，交付文件与脚本本身不含凭证）与 `--virtual-time-budget` 等待窗口；`docs/cosmos.png` 与 12 帧 `docs/cosmos.gif` 由本机 Chrome 经运行时代理渲染**真实官方底图**，非合成素材。
- 参考 `three-scope-map` 的数据链路完成复核：其地球使用 three.js r176 真实卫星贴图 + 阿里云 DataV / GeoJSON.CN 行政边界，构建期预烘焙为 `world-outlines.f32.gz` 与 3072×1536 全息图集并用哈希锁校验。当时按「不复制其代码/数据/纹理」处理；**该版本对上游授权条款的表述有误，已在 0.5.0 核准更正**。
- README / DESIGN / PRODUCT / NOTICE / CONTRIBUTING 全量同步真实地图边界、能力限制（官方 SDK 不提供球形投影）与离线降级说明；版本号整体升至 0.4.0。

## 0.3.0 — 2026-11-13

- 新增 `cosmos.html` 全屏球面舞台：Canvas 2D 球面投影、密度点阵、等值轮廓、22 条抽象链路弧线、轨道环、外圈刻度与深空辉光。零依赖，可拖拽旋转，颜色仍全部由 `--lf-*` token 驱动。
- 新增 `src/cosmos.css`（可选布局模块）、`src/cosmos.js`（渲染器）、`scripts/build_sphere.py` + `src/sphere-mask.js`（确定性程序化密度场）。球面图案是**抽象装饰**，不含任何坐标、海岸线、国界、地名或真实陆地轮廓。
- **地图合规边界**：移除前一版原型中基于 Natural Earth 1:110m 的陆地数据与其生成脚本；本库不提供地图渲染、定位、标注或路径能力。新增 `docs/map-compliant.html`，按默认场景使用腾讯地图 GL JS 代理模式（`_TMapSecurityConfig`，SDK URL 不带 key，占位符原样保留），供确实需要真实地图时接入。
- `src/tokens.css` 新增 `--lf-cosmos-deep` / `--lf-cosmos-mid` / `--lf-cosmos-veil`，`src/tokens.json` 同步导出；`cosmos.css` 不再出现硬编码背景色。
- 主校验器新增 12 项检查：非地图声明、程序化数据来源、无遗留地理数据集、22 条弧线的真实数量与唯一性、预览资产有效性、合规地图模板的代理模式与零 key、禁用境外地图源扫描。快照新增 `stage` 与 `cosmos` 两组哈希，球面代码或数据改动必须 `--snapshot` 显式接受。
- 新增 `docs/cosmos.png` / `docs/cosmos.gif`（12 帧，本机 Chrome 逐帧真实渲染）；`scripts/make_preview.py` 新增 `--only cosmos`、`--cosmos-frames`、`--cosmos-step`。
- 三个演示页与 React SSR 产物统一加入球面舞台入口；版本号整体升至 0.3.0。

## 0.2.0 — 2026-11-13

- 组件层拆为 5 个可单独引入的模块：`base` / `surfaces` / `indicators` / `data` / `motion`；`src/components.css` 保留为 `@import` 聚合入口，旧用法不变。
- 新增 `src/tokens.json`：色板与主色预设的机器可读导出；运行时仍以 `src/aurora.js` 为准，两者一致性由校验器锁定。
- 新增 `src/elements.js` 与 `webcomponents.html`：6 个数据驱动自定义元素（`lf-meter` / `lf-hud` / `lf-chart` / `lf-kpi` / `lf-status` / `lf-crystal`），Shadow DOM 内零硬编码色值。
- 新增契约级视觉回归快照：`--snapshot` 生成 `tests/visual-contract.json`，`--strict` 比对 token、组件清单、模块哈希、主色预设、自定义元素与对比度。
- 补齐分发层：`NOTICE.md`、`CITATION.cff`、`CONTRIBUTING.md`、`VERSION`。
- 新增 `scripts/browser_smoke.py` 与 `tests/browser-smoke.html`：在真实 headless Chrome/Edge 中验证计算样式、Shadow DOM 主色穿透与动效关闭，10 项全通过。
- 新增 `scripts/make_preview.py` 与真实渲染的 `docs/preview.png` / `docs/preview.gif`（12 帧、负 `animation-delay` 固定相位，非合成素材）。
- 新增 `react/` 子包：19 个 React 组件 + TypeScript 类型 + `react/tests/ssr.test.mjs`（真实 `react-dom/server` 渲染，12 项断言全过）+ 由 SSR 生成、可离线打开的 `react/demo.html`。主库零依赖不变，React 仅为 peer dependency。
- 动效预览扩为总览 PNG/GIF + **6 张分组件 GIF**（`docs/stages/*.gif`），由 `docs/motion-stage.html` 固定动画相位与数据相位逐帧真实渲染；每张 8 帧、560×320，实测帧间均有真实差异。
- 新增 `scripts/check_pixels.py` 与 `tests/pixel-baseline.png`：像素级回归（冻结动画 + 固定视口），与契约级快照形成双层。实测把面板圆角改为 40px 后正确报错并退出 1，恢复后归零。
- 主校验器新增检查：React 包版本与 peer、SSR 产物与测试、6 张动效资产、像素基线、三个输出面共用 token 的 palette 契约。
- 四道验证门全部实测通过：静态契约、浏览器冒烟 10 项、像素回归 2 项、React SSR 12 项。

## 0.1.0 — 2026-11-13

- 初版：`tokens.css` + `components.css` + `aurora.js` 三件套，10 类组件画廊与参数控制台。
- 建立 `PRODUCT.md` / `DESIGN.md` 与首个 `--strict` 视觉契约校验器。
