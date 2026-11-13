/* SPDX-License-Identifier: MIT */
/* Lumen Frame / React bindings.
   Renders the same lf-* class names as the CSS layer. No color literals here:
   every visual value is a CSS custom property defined in src/tokens.css. */
import { createElement as h } from "react";

export const VERSION = "0.5.0";

/** Turn a 3- or 6-digit HEX into "r, g, b" so derived rgba() stays in sync. */
export function hexToRgbChannels(value) {
  const match = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(String(value).trim());
  if (!match) { return null; }
  let hex = match[1];
  if (hex.length === 3) { hex = hex.split("").map((c) => c + c).join(""); }
  const n = parseInt(hex, 16);
  return `${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}`;
}

function clamp(value, min, max, fallback) {
  const n = Number(value);
  return Number.isFinite(n) ? Math.min(max, Math.max(min, n)) : fallback;
}

function cx(...parts) {
  return parts.filter(Boolean).join(" ");
}

/** Token scope. Changing primary here also refreshes --lf-primary-rgb. */
export function LumenProvider({
  primary, primaryRgb, glow, density, motion = true,
  className, style, children, ...rest
}) {
  const vars = {};
  if (primary) {
    vars["--lf-primary"] = primary;
    const rgb = primaryRgb || hexToRgbChannels(primary);
    if (rgb) { vars["--lf-primary-rgb"] = rgb; }
  }
  if (glow !== undefined) { vars["--lf-glow"] = String(clamp(glow, 0, 1.5, 0.75)); }
  if (density !== undefined) { vars["--lf-density"] = String(clamp(density, 0.8, 1.25, 1)); }
  return h("div", {
    className: cx(className, !motion && "lf-motion-off"),
    style: { ...vars, ...style },
    ...rest
  }, children);
}

export function Eyebrow({ children, className, ...rest }) {
  return h("p", { className: cx("lf-eyebrow", className), ...rest }, children);
}

export function Label({ children, className, ...rest }) {
  return h("span", { className: cx("lf-label", className), ...rest }, children);
}

export function Title({ children, className, ...rest }) {
  return h("h2", { className: cx("lf-title", className), ...rest }, children);
}

export function Hint({ children, className, ...rest }) {
  return h("p", { className: cx("lf-hint", className), ...rest }, children);
}

export function Frame({ children, className, ...rest }) {
  return h("div", { className: cx("lf-frame", className), ...rest }, children);
}

export function Panel({ title, aside, frame = true, head = true, children, className, ...rest }) {
  const kids = Array.isArray(children) ? children : [children];
  return h("section", { className: cx("lf-panel", frame && "lf-frame", className), ...rest },
    head ? h("div", { className: "lf-panel__head" },
      h(Title, null, title),
      h(Label, null, aside)) : null,
    h("div", { className: "lf-panel__body" }, ...kids));
}

export function Console({ children, className, ...rest }) {
  return h("section", { className: cx("lf-panel", "lf-frame", "lf-console", className),
    "aria-label": "参数控制台", ...rest }, children);
}

export function Swatch({ preset, color, active, className, ...rest }) {
  return h("button", {
    className: cx("lf-swatch", className),
    style: { "--swatch": color },
    "data-lf-preset": preset,
    "aria-pressed": Boolean(active),
    ...rest
  });
}

export function Button({ active, children, className, ...rest }) {
  return h("button", { className: cx("lf-btn", className),
    "aria-pressed": active === undefined ? undefined : Boolean(active), ...rest }, children);
}

export function Tag({ children, className, ...rest }) {
  return h("span", { className: cx("lf-tag", className), ...rest }, children);
}

export function Scan({ className, ...rest }) {
  return h("div", { className: cx("lf-scan", className), ...rest });
}

export function DotGrid({ className, ...rest }) {
  return h("div", { className: cx("lf-dotgrid", className), ...rest });
}

export function Meter({ label, value = 0, className, ...rest }) {
  const v = clamp(value, 0, 100, 0);
  return h("div", { className, ...rest },
    h("div", null, h(Label, null, label, " · ", Math.round(v))),
    h("div", {
      className: "lf-meter", role: "meter",
      "aria-valuenow": Math.round(v), "aria-valuemin": 0, "aria-valuemax": 100
    }, h("div", { className: "lf-meter__fill", style: { width: `${v}%` } })));
}

export function Hud({ value = 0, className, ...rest }) {
  const v = clamp(value, 0, 100, 0);
  const offset = (289 * (1 - v / 100)).toFixed(2);
  return h("svg", {
    className: cx("lf-hud", className), viewBox: "0 0 120 120", role: "img",
    "aria-label": `HUD 环形仪表，读数 ${Math.round(v)}`, ...rest
  },
    h("circle", { className: "lf-hud__ticks", cx: 60, cy: 60, r: 55, fill: "none", strokeWidth: 2, strokeDasharray: "1 8" }),
    h("circle", { className: "lf-hud__track", cx: 60, cy: 60, r: 46 }),
    h("circle", { className: "lf-hud__value", cx: 60, cy: 60, r: 46, style: { strokeDashoffset: offset } }),
    h("text", { x: 60, y: 66, textAnchor: "middle",
      style: { fill: "var(--lf-text)", font: "500 20px var(--lf-mono)" } }, Math.round(v)));
}

export function Chart({ values = [], className, ...rest }) {
  const bars = values.map((value, index) => h("div", {
    key: index, className: "lf-chart__bar",
    style: { height: `${clamp(value, 0, 100, 0)}%` }
  }));
  return h("div", { className: cx("lf-chart", className), role: "img",
    "aria-label": `柱状图，${values.length} 个数据点`, ...rest }, bars);
}

export function Kpi({ label, value, delta, className, ...rest }) {
  return h("div", { className: cx("lf-kpi", className), ...rest },
    h(Label, null, label),
    h("span", { className: "lf-kpi__value" }, value),
    h("span", { className: "lf-kpi__delta" }, delta));
}

export function Status({ state = "ok", label, className, ...rest }) {
  const modifier = state === "alert" ? "lf-dot--alert" : state === "pulse" ? "lf-dot--pulse" : "";
  return h("span", { className: cx("lf-tag", className), ...rest },
    h("span", { className: cx("lf-dot", modifier) }), label);
}

export function Crystal({ small = false, className, ...rest }) {
  return h("div", { className: cx("lf-crystal", small && "lf-crystal--sm", className), ...rest });
}

export const COMPONENTS = Object.freeze([
  "LumenProvider", "Eyebrow", "Label", "Title", "Hint", "Frame", "Panel",
  "Console", "Swatch", "Button", "Tag", "Scan", "DotGrid", "Meter",
  "Hud", "Chart", "Kpi", "Status", "Crystal"
]);
