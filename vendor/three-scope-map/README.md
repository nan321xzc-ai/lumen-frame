# Vendor / Three Scope Map 3.0.0 素材与授权

本目录是从参考项目整套复制过来的地球素材，**逐字节未修改**。渲染代码
（`src/globe/globe.js`）是 Lumen Frame 自行实现的，不包含参考项目的源码。

## 必须保留的署名（授权第三条）

- 作品：Three Scope Map 3.0.0
- Copyright (c) 2026 宋夏天Dazzle
- 作者全平台ID：宋夏天Dazzle；公众号：送你整个夏天
- License: `LicenseRef-Summer-Platform-Restriction-1.1`（中文正文为准）
- 原始来源：https://github.com/songsummer920-dazzle/three-scope-map-skill
- 本目录为**修改版素材集成**：磁带数据被重新编码为 base64 以便离线加载，
  解压后的几何字节与上游完全一致；未冒充原创或官方发布。

授权全文：[`licenses/Summer-Platform-Restriction-1.1.txt`](licenses/Summer-Platform-Restriction-1.1.txt)。
[`licenses/NOTICE.txt`](licenses/NOTICE.txt)、[`licenses/THIRD_PARTY_NOTICES.md`](licenses/THIRD_PARTY_NOTICES.md)
与 [`licenses/third-party/`](licenses/third-party/) 一并保留。

## 授权边界（核准后的准确表述）

第四条禁止的是**「对外收费提供」可复用地球/地图能力**，其列举的 SaaS、
Skill、组件、模板、资源包均以收费为前提。Lumen Frame 是 MIT 免费开源、
不销售、不提供付费访问，因此不触发该条；第二条明确允许「免费分享本作品
或修改版」以及「普通商业项目、大屏、客户定制开发」。第 34 条另明确本授权
不限制思想、处理过程、操作方法与数学概念，也不限制未使用其受保护内容的
独立实现。

**若日后把这个地球能力作为收费产品、付费模板或付费平台组件提供，必须先按
授权第八条取得作者书面许可。**

## 素材清单与各自授权

| 路径 | 内容 | 授权 |
|---|---|---|
| `textures/earth-day.jpg` | 白天卫星影像 | mrdoob/three.js r176 `examples/textures/planets/`，MIT |
| `textures/earth-normal.jpg` | 法线贴图 | 同上，MIT |
| `textures/earth-specular.jpg` | 高光/海陆遮罩 | 同上，MIT |
| `textures/earth-lights.png` | 夜间灯光 | 同上，MIT |
| `textures/earth-clouds.jpg` | 云层 | 参考项目附带，见 `licenses/asset-sources.json` |
| `textures/earth-china-*.png` | 中国内发光 / 玻璃边缘烘焙图 | 参考项目派生产物，`LicenseRef-Summer-Platform-Restriction-1.1` |
| `geography/world-outlines.f32.gz` | 291,142 个球面轮廓顶点（Float32 小端，半径 2.012） | 同上；源自 `world.earth-render.json` |
| `geography/hologram-mask.rgba.gz` | 3072×1536 RGBA 四通道全息图集 | 同上 |
| `geography/earth-geography-cache.json` | 烘焙哈希锁（源 sha256 / builder sha256 / 解压像素 sha256 / gzip sha256 / PNG 往返） | 同上 |
| `geography/world.earth-render.json` | 世界陆地轮廓 GeoJSON | 同上；**不参与运行时渲染** |
| `geography/restricted/`（仅本机，不随仓库分发） | 中国 / 浙江行政边界、含国界世界数据、南海语境 | **权利未确立，根目录 `.gitignore` 已排除** |
| `licenses/asset-sources.json` | 上游逐文件 sha256、字节数、git blob sha1 溯源 | 参考项目原始声明 |
| `licenses/asset-manifest.json` | 本库生成的 16 个随附素材哈希清单 | 本库，MIT |

`licenses/asset-sources.json` 记录了 four 张 three.js 贴图的
`verified-byte-provenance`：sha256、字节数、上游 git blob sha1 均已核验。
本库 `scripts/build_geo_cache.py --check` 复刻其「预烘焙 + 哈希锁 + `--check`
判 stale」方法，锁定 gzip 与解压后两份哈希。

## 合规边界

- 这些是**离线纹理与几何资产**，不是地图服务、瓦片服务或在线底图；球体不
  提供定位、导航、路径、行政区划查询能力，也不自行绘制国界。
- 涉及真实行政边界、地名、国界表达时，一律下钻到 [`../../docs/map-compliant.html`](../../docs/map-compliant.html)
  的腾讯地图 GL JS 官方底图（默认代理模式、零前端 key）。
- `geography/restricted/` 中的行政 GeoJSON **未被任何页面加载**，本机副本由
  根目录 `.gitignore` 排除，**公开仓库不分发这些文件**。
- 本库未引入 MapLibre / OpenFreeMap / OSM 等境外底图服务。
