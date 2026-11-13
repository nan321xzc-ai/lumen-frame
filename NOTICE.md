# Notice

Lumen Frame is distributed under the MIT License (see `LICENSE`).

- 本仓库全部 CSS / JavaScript / 文档为原创代码，不含复制自其他项目的源码。
- 无第三方运行时依赖：主库及三个演示页不需要 npm 包、框架、字体文件或 CDN。字体仅引用操作系统已有字体族，不随本仓库分发字体文件。
- `react/` 是可选子包，以 `react >= 18` 为 peer dependency；其 `node_modules/` 仅用于本地 SSR 测试，不随分发（见 `.gitignore`）。`react/demo.html` 是静态 SSR 产物，浏览器端不需要 React。
- 预览资产与像素基线由本机 Chrome/Edge 与 Pillow 生成，脚本见 `scripts/`；这些工具是开发期依赖，不是运行时依赖。
- `PRODUCT.md` / `DESIGN.md` 中记录的设计方法参考了公开的组件系统设计实践；`three-scope-map` 仅作为**工程结构**的参考对象，未使用、未复制其任何代码、地理数据或纹理资产，因此不受其 license 用途限制约束。
- `cosmos.html` 与 `docs/map-compliant.html` 仅引用腾讯地图官方 GL JS CDN，按默认代理模式配置，不含任何有效 API key；`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 为 WorkBuddy 运行时占位符，原样保留。允许的底图服务为腾讯地图、高德地图、百度地图、天地图；不使用境外地图源。本仓库不分发任何地图服务的派生数据、瓦片或纹理。
- 底图的国界、行政区与地名表达一律以腾讯地图官方底图为准；`src/cosmos.js` 只用官方图层绘制示意节点与大圆航线，Canvas 层只画非地理装饰。节点与链路不用于定位、导航或行政归属认定。
- `vendor/three-scope-map/` **整套搬运**了 Three Scope Map 3.0.0 的地球贴图与几何缓存，逐字节未修改。上游作品：Copyright (c) 2026 宋夏天Dazzle；作者全平台ID：宋夏天Dazzle；公众号：送你整个夏天；License `LicenseRef-Summer-Platform-Restriction-1.1`；来源 https://github.com/songsummer920-dazzle/three-scope-map-skill 。完整条款、NOTICE、THIRD_PARTY_NOTICES 与逐文件溯源记录见 `vendor/three-scope-map/licenses/`，署名同时保留在 `vendor/three-scope-map/README.md` 与两份生成缓存的源码头。
- 授权边界（更正此前表述）：该许可第四条禁止的是**「对外收费提供」可复用地球/地图能力**；第二条明确允许免费分享本作品或修改版、普通商业项目、大屏及客户定制交付；第 34 条不限制思想、处理过程、操作方法与数学概念。本库 MIT 免费开源、不销售，不触发第四条。**若日后将本球形地球能力作为收费产品、付费模板或付费平台组件提供，必须先按第八条取得作者书面许可。**
- `vendor/three/three-0.176.0/` 随附 mrdoob/three.js r176 的 MIT 授权原文与 IIFE 构建。四张核心卫星贴图（day / normal / specular / lights）来自 three.js 官方示例，逐字节一致，适用 MIT。
- 中国/浙江行政 GeoJSON、含国界世界数据与南海语境，上游仅授权学习交流、商用再分发权利未确立（`reuse-rights-unresolved`）。本机学习副本隔离在 `vendor/three-scope-map/geography/restricted/`，**不被任何页面加载**，且已由 `.gitignore` 排除，**公开仓库不分发这些文件**；`--strict` 会校验排除规则仍在。确需行政边界时改向腾讯地图官方行政区划服务取数。
- `src/globe/globe.js` 是 Lumen Frame 自有实现，不含参考项目源码；只借鉴「构建期预烘焙 + 哈希锁 + `--check` 校验」这一工程方法，实现为 `scripts/build_geo_cache.py` 与 `tests/visual-contract.json`。
- 发布到代码托管平台前，请把 `CITATION.cff` 中的 `authors` 占位名与 `repository-code` 改为真实信息。
