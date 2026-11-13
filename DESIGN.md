---
name: Lumen Frame
version: "0.5.0"
description: 参数化、克制、可机器校验的科技感视觉组件系统
colors:
  background: "#050b14"
  surface: "rgba(12, 28, 46, 0.72)"
  text: "#e8f6ff"
  primary: "#2af7ff"
  accent-amber: "#f5a524"
  accent-violet: "#8b7cff"
  accent-teal: "#34d8b0"
runtime:
  primary: "#2af7ff"
  glow: 0.75
  density: 1
  motion: on
---

# Design System: Lumen Frame

## Overview

**视觉方向：精密仪器面板。** 低亮度深青蓝环境，主色只承担层次、选中与状态；控件退居边缘，信息是主角。精致来自连续的曲面感、清晰的层级和准确的交互，不来自效果堆叠。

## Colors

| 角色 | 值 | 用途 |
|---|---|---|
| 背景 | `#050b14` | 全局底色，保持中性，不随主色变化 |
| 面板 | `rgba(12, 28, 46, 0.72)` | 玻璃层，配 backdrop blur |
| 正文 | `#e8f6ff` | 主要文字，对比度 17.90:1（`check_visual_system.py` 实测） |
| 主色 | `#2af7ff` | 角框、扫描、仪表、图表、焦点 |
| 琥珀 / 紫 / 青玉 | `#f5a524` / `#8b7cff` / `#34d8b0` | 图表与强调，不作为第二主色 |

**规则：** 所有派生透明度一律走 `--lf-primary-rgb`，禁止在组件层写死 RGB。切换主色时 `--lf-primary` 与 `--lf-primary-rgb` 必须同步更新。

## Runtime parameters

| Token | 范围 | 影响 |
|---|---|---|
| `--lf-primary` | 任意 HEX | 全站发光、边框、材质、图表、交互状态 |
| `--lf-glow` | 0 ~ 1.5 | 所有光晕半径与强度 |
| `--lf-density` | 0.8 / 1 / 1.25 | 间距与留白 |
| `--lf-motion` | on / off | 通过 `.lf-motion-off` 关闭全部循环动效 |

## Geometry & Typography

- 圆角：控件 4px，面板 10px；角框线宽 1.5px、臂长 15px，由 8 层渐变生成。
- 字体：正文系统无衬线 13px，标签等宽 11px 并带 0.06em 字距，指标等宽 28px。
- 高度：不使用装饰性卡片阴影；层次来自发光、透明度与内描边。

## Components

`lf-frame` 发光角框 · `lf-panel` 玻璃面板 · `lf-scan` 扫描线 · `lf-dotgrid` 点阵扫光 · `lf-hud` 环形仪表 · `lf-meter` 数据条 · `lf-dot` 状态灯 · `lf-btn` 按钮 · `lf-crystal` 水晶标记 · `lf-chart` 渐变图表 · `lf-tag` 标签 · `lf-kpi` 指标卡。

## Modules

组件层按用途拆成 5 个互不依赖的模块，可单独引入；`components.css` 只是按固定顺序 `@import` 的聚合入口。`tokens.css` 必须最先加载。

| 模块 | 职责 |
|---|---|
| `base.css` | reset、页面背景网格、排版 |
| `surfaces.css` | 面板、角框、画廊、控制台、焦点样式 |
| `indicators.css` | 扫描、点阵、HUD、数据条、状态灯、水晶 |
| `data.css` | 按钮、图表、标签、指标 |
| `motion.css` | 动效总开关与系统偏好适配 |

模块之间不互相引用，也不得重新声明色值。新增组件必须归入其中一个模块，并同时补上可运行示例。

## Custom elements

`src/elements.js` 提供 `lf-meter` / `lf-hud` / `lf-chart` / `lf-kpi` / `lf-status` / `lf-crystal` 六个数据驱动元素。Shadow DOM 内的样式只允许出现 `var(--lf-*)`（中性白色除外），自定义属性从 `:root` 继承，因此换主色无需重建元素。循环动效通过 `data-lf-motion` 属性同步根节点的 `.lf-motion-off` 与系统偏好，保证 Shadow DOM 内同样可关闭。

## Real-map stage

`cosmos.html` 是可选的整屏舞台：复用同一套 token，只增加一个布局模块 `src/cosmos.css` 与 `src/cosmos.js`。

| 层 | 来源 | 作用 |
|---|---|---|
| 真实底图 | 腾讯地图 GL JS 官方 CDN + `_TMapSecurityConfig` 默认代理 | 国界、行政区、地名、路网一律由官方底图提供；本库不自行绘制任何边界 |
| 真实地理图层 | `src/cosmos.js` → `TMap.MultiPolyline` / `MultiMarker` / `MultiLabel` | 12 个 GCJ-02 城市节点、16 条 `enableGeodesic` 大圆航线、中文标签 |
| 非地理装饰 | `src/cosmos.js` Canvas 2D | 星场、外圈刻度、轨道弧、扫光；不含任何坐标 |
| 颜色 | `getComputedStyle(:root)` + `MutationObserver` | 改主色/发光时用官方 `setStyles` 同步图层样式 |

**合规边界**：SDK URL 不带 `key`，`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 原样保留由运行时替换；不使用境外地图源；节点与链路是示意数据，不用于定位、导航或行政归属认定；以海外区域为主的业务属于非默认场景，需自行申请 key。代理未注入时显示明确的降级状态条，此时只剩真实经纬度链路与非地理装饰层，**不是地图**。这组约束由 `--strict` 锁定：代理配置顺序、占位符、零 key、官方图层类名、节点/航线数量一致性、禁用地图源。

`motionOff` 同时响应 `.lf-motion-off` 与 `prefers-reduced-motion`；`window.LUMEN_GEO_PHASE` 可固定动画相位以便截图复现。预览 GIF 的每一帧都来自真实 Chrome 渲染。腾讯地图 GL JS 提供 3D 俯仰的真实平面地图，不提供球形投影，因此球形地球走另一条独立链路（`globe.html`），两者互补而非替代。

## Real globe stage

`globe.html` 是可选的离线三维舞台，复用同一套 token，但把参考项目的**素材**整套搬到 `vendor/three-scope-map/`：

| 层 | 来源 | 作用 |
|---|---|---|
| 球面贴图 | three.js r176 `examples/textures/planets/`（MIT），逐字节一致 | day / normal / specular / lights 四张 + 云层、中国玻璃边缘烘焙图 |
| 球面轮廓 | `world-outlines.f32.gz`，291,142 个 Float32 顶点，半径 2.012 | `LineSegments` 连续装饰线条，不构成边界认定 |
| 全息图集 | `hologram-mask.rgba.gz`，3072×1536 RGBA 四通道 | `DataTexture`，控制陆地发光与 fresnel 边缘 |
| 真实经纬度链路 | `src/globe/globe.js` 自有实现 | 12 个 GCJ-02 节点、16 条 slerp 大圆航线（`TubeGeometry`） |
| 颜色 | `getComputedStyle(:root)` + `MutationObserver` | 主色/发光同步到 shader uniform、轮廓、弧线与节点材质 |

**离线机制**：`scripts/build_geo_cache.py` 把 gzip 几何转 base64、把贴图转 data URI，避免 `file://` 下 WebGL 纹理被判定跨域；运行时用 `DecompressionStream('gzip')` 解压。`--check` 复刻上游的「预烘焙 + 哈希锁 + stale 判定」，锁定 gzip、解压后字节与像素三份哈希，并生成 16 项 `asset-manifest.json`。

**授权边界**：上游 `LicenseRef-Summer-Platform-Restriction-1.1` 第四条限制的是**对外收费提供**可复用地图能力，第二条允许免费分享修改版与普通商业项目，第 34 条不限制思想与方法。署名、LICENSE、NOTICE 与第三方声明全部保留在 `vendor/`。权利未确立的中国/浙江行政 GeoJSON 本地隔离在 `geography/restricted/`，不参与渲染，且通过 `.gitignore` 排除，公开仓库不分发。

## Visual regression

视觉回归分两层，互不替代：

1. **契约级** — `tests/visual-contract.json` 记录 token 全集、组件类名清单、各模块 SHA-256、主色预设、自定义元素清单、正文对比度。任何 CSS 字节变化都会让 `--strict` 失败，必须用 `--snapshot` 显式接受并写进 CHANGELOG。
2. **像素级** — `scripts/check_pixels.py` 在固定 1280×800 视口、冻结动画（`animation-play-state: paused` + 固定负 delay）后截图，与 `tests/pixel-baseline.png` 比对；阈值为平均通道差 ≤ 0.15、显著变化像素 ≤ 0.50%。改 CSS 后需审阅差异并 `--update`。基线绑定本机 Chrome 与字体环境，换平台需重建一次。

浏览器层的补充验证由 `scripts/browser_smoke.py` 承担：在真实 Chrome/Edge 中检查计算样式、`@import` 是否生效、主色能否穿透 Shadow DOM、属性是否驱动几何、以及 `.lf-motion-off` 是否真的停止动画。静态契约、浏览器实测、像素回归是三道独立的门，都要过。

React 输出面另有一道：`react/tests/ssr.test.mjs` 用真实 `react-dom/server` 渲染，并检查**每个 React 输出的 `lf-*` 类都存在于 CSS 模块中**，防止三种输出面悄悄分叉。

## Do's and Don'ts

**Do** 用 token 派生所有颜色与发光；**Do** 给每个循环动效准备关闭路径；**Do** 让组件在页面上有可运行示例；**Do** 把视觉变化显式记录进快照。
**Don't** 用截图替代组件；**Don't** 把行政轮廓、噪声或尖刺当作材质细节；**Don't** 让「改主色」触发材质、动画或数据重建；**Don't** 在模块或 Shadow DOM 内写死主色 HEX；**Don't** 用抽象图形冒充真实地图，或在官方 SDK 之外自行绘制国界、行政区与地名；**Don't** 引入境外底图服务或前端可用的地图 key；**Don't** 把 `geography/restricted/` 里权利未确立的行政 GeoJSON 接进渲染链路；**Don't** 删除 `vendor/` 内的上游署名与授权文件。
