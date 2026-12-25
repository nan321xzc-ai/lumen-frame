# Lumen Frame

**在线演示 Live demo**：[组件画廊 Gallery](https://nan321xzc-ai.github.io/lumen-frame/) · [全屏地球 Globe](https://nan321xzc-ai.github.io/lumen-frame/globe.html) · [Web Components](https://nan321xzc-ai.github.io/lumen-frame/webcomponents.html)

> A parameterized, machine-verifiable sci-fi UI component system with zero runtime dependencies. Change one CSS variable and glow, materials, charts and interaction states follow. CSS classes, Web Components and React outputs share one design-token set, including a real satellite globe stage.

参数化科技感视觉组件系统（v0.5.0）。改一个 CSS 变量，全站发光、材质、图表与交互状态跟着变；零依赖、可按需引入、可机器校验。

[![verify](https://github.com/nan321xzc-ai/lumen-frame/actions/workflows/verify.yml/badge.svg)](https://github.com/nan321xzc-ai/lumen-frame/actions/workflows/verify.yml) [![license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**仓库**：https://github.com/nan321xzc-ai/lumen-frame

```bash
git clone https://github.com/nan321xzc-ai/lumen-frame.git
cd lumen-frame
# 双击 index.html / globe.html，或 python -m http.server 8000
```

三个输出面共用同一套设计 token：

| 版本 | 入口 | 适用 |
|---|---|---|
| CSS 类 | `index.html` | 任意页面，10 类组件画廊 + 参数控制台 |
| Web Components | `webcomponents.html` | 原生自定义元素，6 个数据驱动组件 |
| React | `react/demo.html` | `react/` 子包，19 个组件 + 真实 SSR 产物 |

### 全屏真实球形地球

![Lumen Frame 真实球形地球](docs/globe.gif)

[globe.html](globe.html) 是**直接搬运参考项目地球素材**后的宏大舞台：three.js r176 官方真实卫星影像（day / normal / specular / lights，MIT）+ 291,142 个球面轮廓顶点 + 3072×1536 RGBA 全息图集 + 12 个真实经纬度节点与 16 条球面大圆航线，外加云层、大气 fresnel 辉光、星空、轨道环与外圈刻度。可拖拽旋转、滚轮缩放、主色实时联动、可关闭动效。[静态图](docs/globe.png)。

**离线可用**：贴图与 gzip 几何缓存由 `scripts/build_geo_cache.py` 构建期内联为 data URI / base64，`DecompressionStream('gzip')` 在浏览器解压，因此双击 `globe.html` 即可运行，无需网络、无需 npm、无需构建。核心组件库仍是零依赖；three.js 仅作为该可选舞台的随附运行时（693 KB IIFE）。预览 GIF 的每一帧都由本机 Chrome 以软件 WebGL 真实渲染。

### 全屏真实地图舞台

![Lumen Frame 全域态势真实地图](docs/cosmos.gif)

[cosmos.html](cosmos.html) 把同一套 token 铺满全屏：腾讯地图 GL JS **官方真实底图**（默认代理模式、零前端 key）+ 12 个真实经纬度节点 + 16 条官方 `enableGeodesic` 大圆航线 + 官方点标记/文字图层，外加非地理的星场、轨道环与外圈刻度。可拖拽、可 3D 俯仰、可关闭动效，改主色时官方图层通过 `setStyles` 同步。[静态图](docs/cosmos.png)。

**静态预览含真实底图**：`docs/cosmos.png` 与 12 帧 `docs/cosmos.gif` 由本机 Chrome 经运行时代理逐帧渲染腾讯地图官方瓦片，不是合成素材。直接打开 `cosmos.html` 请走 WorkBuddy 预览面板（运行时自动注入代理）；脱离运行时自行截图时，代理未注入会显示降级提示条，详见[地图合规边界](#地图合规边界)。

![Lumen Frame 组件画廊动效预览](docs/preview.gif)

总览由本机 Chrome 逐帧渲染（12 帧、动画相位可复现），不是手绘或后期合成素材。[静态图](docs/preview.png)。

**动效在页面里真实运行，不只是 GIF**：`src/motion.css` 的 `.lf-grid` 作用域内用纯 CSS 驱动面板光晕呼吸、HUD 环进度、数据条波动、水晶浮动、图表柱起伏、KPI 发光与状态灯脉冲，原有扫描线、点阵扫光与 HUD 刻度旋转照常运行。`scripts/check_live_motion.py` 会在真实浏览器里逐项读取 `animation-name`，并验证 `lf-motion-off` 能把它们全部关停。下面的 6 张是**单组件放大演示**，由 `docs/motion-stage.html` 逐帧注入相位重绘，用来展示细节，不替代页面本身的动效。

### 分组件放大演示（6 张，逐帧真实渲染）

| 01 扫描线 | 02 点阵扫光 | 03 HUD 环 |
|---|---|---|
| ![扫描线](docs/stages/scan.gif) | ![点阵扫光](docs/stages/sweep.gif) | ![HUD 环](docs/stages/hud.gif) |

| 04 状态脉冲 | 05 数据条 | 06 渐变图表 |
|---|---|---|
| ![状态脉冲](docs/stages/pulse.gif) | ![数据条](docs/stages/meter.gif) | ![渐变图表](docs/stages/chart.gif) |

## Quick start

直接双击 `index.html`、`webcomponents.html`、`globe.html` 或 `react/demo.html`；`cosmos.html` 走官方地图 SDK，需在 WorkBuddy 预览面板打开（运行时注入本地代理），或自行按非默认场景接入：

```bash
python -m http.server 8000
# http://localhost:8000 、 /webcomponents.html 、 /globe.html 、 /react/demo.html
# /cosmos.html 官方 SDK 不支持 file://，且需运行时代理或自有 key
```

组件画廊、Web Components、球形地球与 React demo 都无需 npm、无需构建、无需联网；`cosmos.html` 需要访问官方地图 CDN 与运行时代理。控制台可实时切换主色、发光强度、密度与动效开关，真实地图页的官方图层同步响应。仅 `react/` 子包的源码测试需要本地 React。

## 用法

**1. 全量引入（最省事）**

```html
<link rel="stylesheet" href="src/tokens.css">
<link rel="stylesheet" href="src/components.css">
```

**2. 按需引入模块（`tokens.css` 必须第一个）**

```html
<link rel="stylesheet" href="src/tokens.css">
<link rel="stylesheet" href="src/base.css">
<link rel="stylesheet" href="src/surfaces.css">
<link rel="stylesheet" href="src/motion.css">
```

| 模块 | 内容 |
|---|---|
| `base.css` | reset、页面背景网格、排版 |
| `surfaces.css` | 玻璃面板、发光角框、画廊网格、参数控制台 |
| `indicators.css` | 扫描线、点阵扫光、HUD 环、数据条、状态灯、水晶标记 |
| `data.css` | 按钮、渐变图表、标签、指标卡 |
| `motion.css` | 动效总开关与系统「减少动态效果」适配 |

**3. 数据驱动的自定义元素**

```html
<link rel="stylesheet" href="src/tokens.css">
<script src="src/elements.js" defer></script>

<lf-meter label="SIGNAL" value="82"></lf-meter>
<lf-hud value="71"></lf-hud>
<lf-chart values="34,58,46,78"></lf-chart>
<lf-kpi label="THROUGHPUT" value="2,048" delta="+12.4%"></lf-kpi>
<lf-status state="alert" label="ALERT"></lf-status>
<lf-crystal></lf-crystal>
```

**4. React**

```jsx
import { LumenProvider, Panel, Meter, Chart, Kpi } from "@lumen-frame/react";

<LumenProvider primary="#8b7cff" glow={0.9}>
  <Panel title="SIGNAL" aside="01 / LIVE">
    <Meter label="THROUGHPUT" value={82} />
    <Chart values={[34, 58, 46, 78, 64, 92, 70]} />
    <Kpi label="LOAD" value="2,048" delta="+12.4%" />
  </Panel>
</LumenProvider>
```

**5. 全屏真实地图舞台**

按 `docs/map-compliant.html` 的顺序引入：先设 `_TMapSecurityConfig`，再加载官方 SDK，最后引入本库脚本。

```html
<script>window._TMapSecurityConfig = { serviceHost: '运行时代理地址' };</script>
<script src="https://map.qq.com/api/gljs?v=1.exp"></script>
<link rel="stylesheet" href="src/tokens.css">
<!-- 再按需引入 base / surfaces / indicators / data / motion -->
<link rel="stylesheet" href="src/cosmos.css">

<div id="lf-geo-map"></div>
<canvas id="lf-cosmos"></canvas>
<script src="src/cosmos.js"></script>
<script src="src/aurora.js"></script>
```

`src/cosmos.js` 用 `TMap.MultiPolyline` / `MultiMarker` / `MultiLabel` 绘制真实 GCJ-02 节点与大圆航线；Canvas 层只画星场、轨道与刻度，不含任何地理坐标。渲染器从 `getComputedStyle` 读主色、发光与密度，改变量立即同步到官方图层。底图国界、行政区与地名一律以官方底图为准，本库不自行绘制任何边界。

**6. 真实球形地球舞台**

按 `globe.html` 的顺序引入：官方 three.js IIFE → 两份构建期缓存 → 渲染器 → 参数运行时。

```html
<script src="vendor/three/three-0.176.0/three.global.js"></script>
<script src="src/globe/geo-cache.js"></script>
<script src="src/globe/texture-cache.js"></script>
<script src="src/globe/globe.js"></script>
```

两份缓存是生成物，改素材后必须重跑 `python scripts/build_geo_cache.py`；`--check` 会锁定 gzip / 解压后 / 像素哈希，一改判 stale。渲染器代码是本库自有实现，素材授权见 [vendor/three-scope-map/README.md](vendor/three-scope-map/README.md)。

三种输出面都不写死主色：CSS 类读 `var(--lf-*)`，Shadow DOM 继承 `:root` token，React 只输出结构与几何数值。`LumenProvider` 设置主色时会自动同步 `--lf-primary-rgb`。详见 [react/README.md](react/README.md)。

## Verify

六道独立的门，任何一道失败都要停下：

```bash
# 1. 静态契约 + 视觉回归快照（无需浏览器）
python scripts/check_visual_system.py --strict

# 2. 真实浏览器计算样式、Shadow DOM、动效开关
python scripts/browser_smoke.py

# 3. 像素级截图回归（冻结动画 + 固定视口）
python scripts/check_pixels.py --strict

# 4. React 组件真实 SSR 断言
cd react && npm test

# 5. 搬运素材的构建期哈希锁
python scripts/build_geo_cache.py --check

# 6. 运行时动效确实生效（防止「只有 GIF 在动」）
python scripts/check_live_motion.py
```

`check_visual_system.py --strict` 覆盖 token 完整性、模块拆分与 `@import` 聚合、组件层是否绑定具体主色、每个组件/自定义元素是否有可运行示例、动效关闭路径、键盘焦点、正文对比度、色板导出一致性、版本号一致性、发布资产有效性、真实地图页的代理模式/零 key/官方图层/数字一致性/禁用地图源扫描、球形地球的上游授权文件与署名保留/16 项素材哈希/几何哈希锁/受限行政数据隔离，以及**契约级视觉回归快照**。任一失败退出码为 1。

改动 CSS 或 token 后，视觉变化必须被显式接受：

```bash
python scripts/check_visual_system.py --snapshot   # 重写 tests/visual-contract.json
python scripts/check_pixels.py --update            # 重写 tests/pixel-baseline.png
python scripts/make_preview.py                     # 重生成全部预览资产
python scripts/check_visual_system.py --strict
python scripts/check_pixels.py --strict
```

契约快照记录 token 全集、组件清单、各模块 SHA-256、主色预设、自定义元素清单与对比度；像素基线在 1280×800 固定视口、冻结动画后比对（阈值：平均通道差 ≤ 0.15、显著变化像素 ≤ 0.50%）。实测把面板圆角从 10px 改成 40px 会同时触发两层回归报错并退出 1，恢复后归零。

**边界**：像素基线绑定本机 Chrome 与字体环境，换平台需人工审阅差异后 `--update` 一次，因此 `.github/workflows/verify.yml` 在 CI 里不跑 `check_pixels.py`，只跑静态契约、素材哈希锁、运行时动效探针、浏览器冒烟与 React SSR。`CITATION.cff` 作者已按本机 git 身份填写，可自行替换。

## Preview assets

```bash
python scripts/make_preview.py              # 总览 + 6 张分组件 GIF + 球形地球 + 真实地图舞台
python scripts/make_preview.py --stages-only
python scripts/make_preview.py --only globe --globe-frames 12   # 软件 WebGL 逐帧渲染
python scripts/make_preview.py --only cosmos --cosmos-frames 12
# 在 WorkBuddy 运行时内可注入本地代理，生成含官方底图的预览：
python scripts/make_preview.py --only cosmos --tmap-port <端口> --tmap-secret <运行时值>
```

`docs/motion-stage.html` 是单组件动效舞台。脚本把页面复制成临时页、注入负 `animation-delay` 固定相位、由 `window.LF_STAGE` 指定组件与数据相位，再逐帧截图合成 GIF——每个像素都来自真实渲染且可复现。需要本机 Chrome/Edge 与 Pillow。球形地球帧额外启用 `--use-angle=swiftshader` 软件 WebGL，仍由真实浏览器渲染。`--tmap-*` 只作用于临时预览页，交付文件始终保留占位符，仓库内不含任何凭证。

## Structure

```
lumen-frame/
├── index.html                    组件画廊 + 参数控制台（CSS 类版）
├── webcomponents.html            自定义元素示例页
├── globe.html                    全屏真实球形地球舞台
├── cosmos.html                   全屏真实地图舞台（下钻目标）
├── VERSION                       版本唯一来源
├── src/
│   ├── tokens.css                唯一色值与参数来源
│   ├── tokens.json               色板 / 预设的机器可读导出
│   ├── base.css                  模块：reset + 排版
│   ├── surfaces.css              模块：面板 + 角框 + 控制台
│   ├── indicators.css            模块：扫描 / HUD / 数据条 / 状态
│   ├── data.css                  模块：按钮 / 图表 / 指标
│   ├── motion.css                模块：动效契约
│   ├── cosmos.css                可选模块：全屏舞台布局
│   ├── components.css            全量聚合入口（@import）
│   ├── aurora.js                 参数化运行时
│   ├── cosmos.js                 官方地图图层 + 非地理视觉层
│   ├── globe/                    可选球形地球舞台
│   │   ├── globe.js              自有 three.js 渲染器
│   │   ├── globe.css             全屏舞台布局
│   │   ├── geo-cache.js          生成物：gzip 几何缓存 base64
│   │   └── texture-cache.js      生成物：贴图 data URI
│   └── elements.js               6 个自定义元素
├── vendor/                       搬运素材与完整授权声明
│   ├── three/three-0.176.0/      three.js IIFE + MIT 原文
│   └── three-scope-map/          贴图 / 几何缓存 / 上游授权
├── react/                        React 子包（peer: react >= 18）
│   ├── src/index.js / index.d.ts 19 个组件 + TS 类型
│   ├── tests/ssr.test.mjs        真实 SSR 断言
│   ├── scripts/build-demo.mjs    生成 demo.html
│   └── demo.html                 SSR 产物，可离线打开
├── scripts/
│   ├── check_visual_system.py    契约校验 + 契约级快照 + 合规扫描
│   ├── build_geo_cache.py        构建期预烘焙 + 哈希锁 + --check
│   ├── browser_smoke.py          真实浏览器冒烟测试
│   ├── check_pixels.py           像素级回归
│   ├── check_live_motion.py      运行时动效探针（防止「只有 GIF 在动」）
│   └── make_preview.py           全部预览资产生成
├── tests/
│   ├── visual-contract.json      契约级视觉基线
│   ├── pixel-baseline.png        像素级视觉基线
│   └── browser-smoke.html        浏览器实测页面
├── docs/
│   ├── globe.png / globe.gif     真实球形地球预览（软件 WebGL，12 帧）
│   ├── cosmos.png / cosmos.gif   全屏真实地图舞台预览（真实底图，12 帧）
│   ├── map-compliant.html        合规地图模板（腾讯地图代理模式）
│   ├── preview.png / preview.gif 总览预览
│   ├── motion-stage.html         单组件动效舞台
│   └── stages/*.gif              6 张分组件动效
├── PRODUCT.md / DESIGN.md        定位、反例、设计系统
├── CHANGELOG.md / CONTRIBUTING.md
├── NOTICE.md / CITATION.cff
└── LICENSE                       MIT
```

## Runtime parameters

| Token | 范围 | 影响 |
|---|---|---|
| `--lf-primary` | HEX | 全站主色（需同步 `--lf-primary-rgb`） |
| `--lf-glow` | 0 ~ 1.5 | 光晕强度 |
| `--lf-density` | 0.8 / 1 / 1.25 | 间距密度 |
| `--lf-motion` | on / off | 循环动效 |

系统开启「减少动态效果」时自动关闭动效，自定义元素内部同样生效。若页面按钮显示「动效 关」或页脚 `--lf-motion` 为 `off`，是系统级「减少动画」被命中，需在系统辅助功能/浏览器设置里打开动画效果后刷新。

## Roadmap

- [x] 组件层拆成可单独引入的 CSS 模块
- [x] 主色预设与色板导出为 JSON
- [x] 契约级视觉回归快照比对
- [x] Web Components / React 双版本输出
- [x] 真实浏览器冒烟测试（计算样式 / Shadow DOM / 动效开关）
- [x] 总览 + 6 张分组件动效 GIF（逐帧真实渲染）
- [x] 像素级截图回归（与契约级双层）
- [x] 全屏真实地图舞台（腾讯地图官方底图）+ 合规地图模板
- [x] 全屏真实球形地球（整套搬运素材 + 构建期哈希锁 + 软件 WebGL 预览）
- [x] 运行时动效回归探针（防止「只有 GIF 在动」）
- [ ] 动效性能预算（帧率与合成层上限）
- [ ] React 子包独立发布 npm（需把 CSS 一并打包）
- [ ] 跨平台像素基线策略（目前绑定单机）

## 地图合规边界

`cosmos.html` 使用**真实地图**：底图由腾讯地图 GL JS 官方提供，国界、行政区与地名表达一律以官方底图为准，本库不自行绘制任何边界。节点与链路为示意数据，不用于定位、导航或行政归属认定。

- 默认场景：腾讯地图 GL JS + `_TMapSecurityConfig` 本地代理，SDK URL 不带 `key`，前端不内嵌任何有效 key；`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 由 WorkBuddy 运行时替换，仓库原样保留。
- 允许的底图服务为腾讯地图、高德地图、百度地图、天地图；不使用 Google Maps、Apple Maps、Bing 海外版、Mapbox、Leaflet + OSM 等境外地图源。
- 渲染海外地理区域属于非默认场景，需自行到对应开放平台申请 key 并用明确占位符替换；前端明文 key 需配置 Referer 白名单，商业用途应由后端代理鉴权。
- 涉及国家领土与行政区划的表达必须符合国家标准；不得标注军事禁区、涉密单位或未公开敏感坐标；批量点位数据需遵守个人信息保护法。
- **两层能力**：`globe.html` 是离线三维地球**可视化**，`cosmos.html` 是腾讯地图官方**真实底图**。腾讯地图 GL JS 提供 3D 俯仰的平面地图，不提供球形投影，所以两者互补而非替代；点 globe 页的「下钻」即进入官方底图。
- **球形地球的素材边界**：`vendor/three-scope-map/` 整套搬运了上游贴图、球面几何缓存与全息图集，并逐文件保留 sha256、上游 `asset-sources.json`、`LICENSE`、`NOTICE`、`THIRD_PARTY_NOTICES.md` 与作者署名。球面轮廓是连续装饰线条，不构成边界或行政归属认定；本页不提供国界、行政区、地名的标注与查询，也不提供定位与路径能力。
- **授权修正（重要）**：上游 `Summer Platform Restriction License 1.1` 第四条禁止的是**「对外收费提供」可复用地球/地图能力**；第二条明确允许免费分享修改版、普通商业项目、大屏与客户定制交付，第 34 条不限制思想、处理过程、操作方法与数学概念。本库 MIT 免费开源、不销售，不触发该条。**若日后把这个地球能力作为收费产品、付费模板或付费平台组件提供，必须先按第八条取得作者书面许可。**
- **权利未确立的部分**：阿里云 DataV / geojson.cn 的中国与浙江行政 GeoJSON、含国界世界数据与南海语境，上游仅授权学习交流，项目自标 `reuse-rights-unresolved`。本机学习副本隔离在 `vendor/three-scope-map/geography/restricted/`，**不参与任何渲染**，且已由 `.gitignore` 排除，**公开仓库不含该目录**；校验器同时接受「本地隔离态」与「发布态」。确需行政边界时改用腾讯地图官方行政区划服务。

脱离 WorkBuddy 运行时或代理未注入时，页面会显示明确的降级提示，只保留真实经纬度链路与非地理装饰层，**不是完整地图**。`check_visual_system.py --strict` 会锁定代理配置顺序、占位符、零 key、官方图层类名、节点/航线数量一致性，并扫描禁用地图源。最小接入模板见 `docs/map-compliant.html`。

## License

主库自有代码 MIT，见 [LICENSE](LICENSE)。`vendor/` 内的素材各自适用上游授权：three.js r176 为 MIT；`vendor/three-scope-map/` 的贴图、几何缓存与派生产物为 `LicenseRef-Summer-Platform-Restriction-1.1`（作者署名与完整条款随附）。详见 [NOTICE.md](NOTICE.md) 与 [vendor/three-scope-map/README.md](vendor/three-scope-map/README.md)。
