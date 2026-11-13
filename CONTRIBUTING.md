# Contributing

## 本地验证

```bash
python scripts/check_visual_system.py --strict   # 契约 + 契约级快照
python scripts/browser_smoke.py                 # 真实浏览器计算样式
python scripts/check_pixels.py --strict         # 像素级截图回归
node --check src/aurora.js && node --check src/elements.js && node --check src/cosmos.js && node --check src/globe/globe.js
cd react && npm test                            # React 真实 SSR 断言
```

任一失败即返回退出码 1。不接受「静态检查通过但浏览器实测失败」的提交：浏览器冒烟会验证计算样式、Shadow DOM 主色继承和动效开关；像素回归会抓住肉眼容易漏掉的一像素级漂移。

## 改动 CSS 或 token 后

任何 `src/*.css` 的字节变化都会让模块哈希与快照不一致，这是刻意设计：视觉变更必须被显式接受。

```bash
python scripts/check_visual_system.py --snapshot   # 确认视觉变化符合预期后重新生成
python scripts/check_visual_system.py --strict     # 再验证
```

提交时请同时提交 `tests/visual-contract.json`，并在 `CHANGELOG.md` 写明视觉变化。

## 新增组件

1. 放进对应模块（`surfaces` / `indicators` / `data`），不新建无归属的顶层 CSS。
2. 只用 `var(--lf-*)`，禁止出现预设主色 HEX；派生透明度一律走 `--lf-primary-rgb`。
3. 在 `index.html` 给出可运行示例，在 `DESIGN.md` 登记名称。
4. 循环动效必须能被 `.lf-motion-off` 与 `prefers-reduced-motion` 关闭。
5. 更新快照并跑通 `--strict`。

## 真实地图舞台与合规

1. `cosmos.html` 使用腾讯地图 GL JS 官方底图：代理配置必须在 SDK `<script>` 之前，SDK URL 不得带 `key`，`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 必须原样保留。`docs/map-compliant.html` 是最小接入模板。
2. 真实地理只允许通过官方图层类绘制（`TMap.MultiPolyline` / `MultiMarker` / `MultiLabel`），不得在官方 SDK 之外自行绘制国界、行政区轮廓或地名，也不得引用境外地图源。
3. 节点与链路是示意数据；改 `HUBS` / `LINKS` 时必须同步页面文案里的数量，校验器会检查一致性（12 个节点、16 条唯一航线、索引合法）。
4. 改 `src/cosmos.js` / `src/cosmos.css` / `cosmos.html` / `docs/map-compliant.html` 都会触发快照里的 `stage` 或 `realmap` 哈希变化，必须审阅后 `--snapshot`。
5. 允许的底图服务为腾讯地图、高德地图、百度地图、天地图。以海外区域为主的业务属于非默认场景，需自行申请 key 并用明确占位符替换；前端明文 key 需配置 Referer 白名单，商业用途应由后端代理鉴权。
6. 重新生成预览：`python scripts/make_preview.py --only cosmos`；在 WorkBuddy 运行时内可用 `--tmap-port` / `--tmap-secret` 生成含官方底图的预览，这两个值只写入临时页，绝不提交进仓库。

## 球形地球与搬运素材

1. `vendor/three-scope-map/` 内的贴图、几何缓存与授权文件**不要手改**；每份素材的 sha256 记在 `licenses/asset-manifest.json`，`--strict` 会逐项核对。
2. 改素材后必须重跑 `python scripts/build_geo_cache.py` 重新生成 `src/globe/geo-cache.js` 与 `src/globe/texture-cache.js`，再跑 `--check`；两份生成物不要手改，一改判 stale。
3. 上游署名必须保留：`宋夏天Dazzle`、`送你整个夏天`、`LicenseRef-Summer-Platform-Restriction-1.1` 同时存在于 vendor README、两份生成缓存与 `src/globe/globe.js` 的源码头，`--strict` 会逐文件检查。
4. 授权边界：上游禁止的是**对外收费提供**可复用地图能力。若本库将来转为收费产品/模板/平台组件，必须先取得作者书面许可。
5. `vendor/three-scope-map/geography/restricted/` 中的行政 GeoJSON 权利未确立，不要接进任何页面，也不要提交到版本库：`.gitignore` 已排除该目录，`--strict` 会检查这条规则仍在。公开仓库不含这些文件。
6. 重新生成球形地球预览：`python scripts/make_preview.py --only globe`（自动启用软件 WebGL）。

## 发版

1. 改 `VERSION` 一个文件，然后同步 `README.md`、`DESIGN.md`、`CITATION.cff`、`CHANGELOG.md`、`index.html`、`webcomponents.html`、`cosmos.html`、`src/tokens.json`、`react/package.json`、`react/package-lock.json`、`react/README.md`、`react/src/index.js`、`react/scripts/build-demo.mjs`（demo 文案）中出现的版本号；校验器会逐项核对。
2. 重新生成并全部提交：`python scripts/make_preview.py`、`cd react && npm run build:demo`。
3. 视觉有变化时审阅差异后 `--snapshot` 与 `check_pixels.py --update`，并写进 CHANGELOG。
4. 跑通五道门（`--strict`、`browser_smoke.py`、`check_pixels.py --strict`、`cd react && npm test`、`build_geo_cache.py --check`）后再打 tag。
