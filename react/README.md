# @lumen-frame/react · 0.5.0

Lumen Frame 的 React 绑定。**只输出 `lf-*` 结构与几何数值，不输出任何颜色**；视觉全部由主库的 `src/tokens.css` 与 5 个组件模块决定。因此 React 版、CSS 版、Web Components 版共用同一套设计 token，换主色不需要重建组件。

## 接入

主库保持零依赖；此子包仅要求宿主项目有 `react >= 18`。它尚不是独立发布的 npm 包（CSS 仍引用同仓库的 `src/`），推荐两种用法：

1. **同仓库引用**：把 `react/src/` 与仓库根目录的 `src/` 一起放进项目，用打包器 alias 指向 `react/src/index.js`，并引入 `src/tokens.css` + `src/components.css`（或按需模块）。
2. **monorepo workspace**：把本目录作为 workspace 包，`@lumen-frame/react` 通过 `exports` 暴露 `src/index.js`；CSS 仍从主库路径引入。

```jsx
import { LumenProvider, Panel, Meter, Chart, Kpi, Status } from "@lumen-frame/react";
import "lumen-frame/src/tokens.css";
import "lumen-frame/src/components.css";

export function Dashboard() {
  return (
    <LumenProvider primary="#8b7cff" glow={0.9} density={1.25}>
      <Panel title="SIGNAL" aside="01 / LIVE">
        <Meter label="THROUGHPUT" value={82} />
        <Chart values={[34, 58, 46, 78, 64, 92, 70]} />
        <Kpi label="LOAD" value="2,048" delta="+12.4%" />
        <Status state="alert" label="ALERT" />
      </Panel>
    </LumenProvider>
  );
}
```

`LumenProvider` 会在设置 `--lf-primary` 时自动推导并写入 `--lf-primary-rgb`，避免派生透明度失同步；`glow` 被钳制到 0~1.5，`density` 到 0.8~1.25，`motion={false}` 输出 `.lf-motion-off`。

## Components

`LumenProvider` · `Panel` · `Console` · `Frame` · `Eyebrow` · `Label` · `Title` · `Hint` · `Tag` · `Button` · `Swatch` · `Scan` · `DotGrid` · `Meter` · `Hud` · `Chart` · `Kpi` · `Status` · `Crystal`（19 个）。类型见 `src/index.d.ts`。

## Verify

```bash
cd react
npm install
npm test          # 真实 react-dom/server 渲染断言
npm run build:demo # 重新生成 react/demo.html
```

`npm test` 会验证组件导出、数据钳制、HUD 几何计算、token 同步，以及**每个 React 输出的 `lf-*` 类都真实存在于主库 CSS 模块中**——防止 React 版与 CSS 版悄悄分叉。`react/demo.html` 是 SSR 生成的静态页，可离线双击打开，并复用主库的参数控制台。

## License

MIT，与主库一致。
