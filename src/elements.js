/* SPDX-License-Identifier: MIT */
/* Lumen Frame - data-driven custom elements.
   Requires tokens.css only. Every color comes from a CSS custom property,
   so presets changed on :root propagate into every shadow root. */
(function () {
  "use strict";

  var SHARED = [
    ":host { display: inline-block; font-family: var(--lf-font); color: var(--lf-text); }",
    "* { box-sizing: border-box; }",
    ":host([data-lf-motion='off']) * { animation: none !important; transition: none !important; }",
    "@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }"
  ].join("\n");

  var live = new Set();
  var watching = false;

  function syncMotion() {
    var query = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
    var reduced = Boolean(query && query.matches);
    var off = document.documentElement.classList.contains("lf-motion-off") || reduced;
    live.forEach(function (el) { el.setAttribute("data-lf-motion", off ? "off" : "on"); });
  }

  function watchMotion() {
    if (watching) { return; }
    watching = true;
    new MutationObserver(syncMotion).observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["class"]
    });
    var query = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
    if (query && query.addEventListener) { query.addEventListener("change", syncMotion); }
  }

  function esc(value) {
    return String(value).replace(/[&<>"']/g, function (c) {
      return c === "&" ? "&amp;" : c === "<" ? "&lt;" : c === ">" ? "&gt;" : c === '"' ? "&quot;" : "&#39;";
    });
  }

  function pct(value, fallback) {
    var n = Number(value);
    return isFinite(n) ? Math.max(0, Math.min(100, n)) : fallback;
  }

  function define(tag, attrs, css, render) {
    if (customElements.get(tag)) { return; }

    class LumenElement extends HTMLElement {
      static get observedAttributes() { return attrs; }

      constructor() {
        super();
        var shadow = this.attachShadow({ mode: "open" });
        var style = document.createElement("style");
        style.textContent = SHARED + "\n" + css;
        shadow.appendChild(style);
        this.mount = document.createElement("div");
        shadow.appendChild(this.mount);
      }

      connectedCallback() {
        live.add(this);
        watchMotion();
        syncMotion();
        this.mount.innerHTML = render(this);
      }

      disconnectedCallback() { live.delete(this); }

      attributeChangedCallback() {
        if (this.mount && this.isConnected) { this.mount.innerHTML = render(this); }
      }
    }

    customElements.define(tag, LumenElement);
  }

  /* <lf-meter label="SIGNAL" value="82"></lf-meter> */
  define("lf-meter", ["label", "value"], [
    ".wrap { width: 100%; min-width: 160px; }",
    ".label { font: 400 var(--lf-fs-label) / 1.4 var(--lf-mono); letter-spacing: 0.06em; color: var(--lf-text-muted); }",
    ".track { height: 8px; margin-top: 6px; border-radius: 8px; overflow: hidden; background: rgba(var(--lf-primary-rgb), 0.1); }",
    ".fill { height: 100%; border-radius: 8px; background: linear-gradient(90deg, var(--lf-primary), var(--lf-accent-violet)); box-shadow: 0 0 calc(12px * var(--lf-glow)) rgba(var(--lf-primary-rgb), 0.55); transition: width var(--lf-dur) var(--lf-ease); }"
  ].join("\n"), function (el) {
    var value = pct(el.getAttribute("value"), 0);
    return '<div class="wrap"><span class="label">' + esc(el.getAttribute("label") || "") +
      ' · ' + Math.round(value) + '</span><div class="track" role="meter" aria-valuenow="' + Math.round(value) +
      '" aria-valuemin="0" aria-valuemax="100"><div class="fill" style="width:' + value + '%"></div></div></div>';
  });

  /* <lf-hud value="71"></lf-hud> */
  define("lf-hud", ["value"], [
    "svg { width: 116px; height: 116px; }",
    ".ticks { fill: none; stroke: var(--lf-border-strong); transform-origin: 60px 60px; animation: spin 28s linear infinite; }",
    ".track { fill: none; stroke: rgba(var(--lf-primary-rgb), 0.14); stroke-width: 6; }",
    ".value { fill: none; stroke: var(--lf-primary); stroke-width: 6; stroke-linecap: round; stroke-dasharray: 289; transform: rotate(-90deg); transform-origin: 60px 60px; filter: drop-shadow(0 0 calc(6px * var(--lf-glow)) var(--lf-primary)); transition: stroke-dashoffset var(--lf-dur) var(--lf-ease); }",
    ".readout { fill: var(--lf-text); font: 500 20px var(--lf-mono); }",
    "@keyframes spin { to { transform: rotate(360deg); } }"
  ].join("\n"), function (el) {
    var value = pct(el.getAttribute("value"), 0);
    var offset = 289 * (1 - value / 100);
    return '<svg viewBox="0 0 120 120" role="img" aria-label="读数 ' + Math.round(value) + '">' +
      '<circle class="ticks" cx="60" cy="60" r="55" stroke-width="2" stroke-dasharray="1 8"></circle>' +
      '<circle class="track" cx="60" cy="60" r="46"></circle>' +
      '<circle class="value" cx="60" cy="60" r="46" style="stroke-dashoffset:' + offset.toFixed(2) + '"></circle>' +
      '<text class="readout" x="60" y="66" text-anchor="middle">' + Math.round(value) + '</text></svg>';
  });

  /* <lf-chart values="34,58,46,78"></lf-chart> */
  define("lf-chart", ["values"], [
    ".bars { display: flex; align-items: flex-end; gap: 8px; width: 100%; min-width: 190px; height: 92px; }",
    ".bar { flex: 1; border-radius: 2px 2px 0 0; background: linear-gradient(180deg, var(--lf-primary), rgba(var(--lf-primary-rgb), 0.06)); box-shadow: 0 0 calc(10px * var(--lf-glow)) rgba(var(--lf-primary-rgb), 0.28); }",
    ".bar:nth-child(3n) { background: linear-gradient(180deg, var(--lf-accent-violet), rgba(var(--lf-primary-rgb), 0.06)); }",
    ".bar:nth-child(4n) { background: linear-gradient(180deg, var(--lf-accent-amber), rgba(var(--lf-primary-rgb), 0.06)); }"
  ].join("\n"), function (el) {
    var raw = String(el.getAttribute("values") || "").split(",");
    var bars = raw.map(function (part) {
      var height = pct(part.trim(), 0);
      return '<div class="bar" style="height:' + height + '%" title="' + esc(part.trim()) + '"></div>';
    }).join("");
    return '<div class="bars" role="img" aria-label="柱状图，' + raw.length + ' 个数据点">' + bars + "</div>";
  });

  /* <lf-kpi label="THROUGHPUT" value="2,048" delta="+12.4%"></lf-kpi> */
  define("lf-kpi", ["label", "value", "delta"], [
    ".box { display: flex; flex-direction: column; gap: 2px; }",
    ".label { font: 400 var(--lf-fs-label) / 1.4 var(--lf-mono); letter-spacing: 0.06em; color: var(--lf-text-muted); }",
    ".value { font: 500 var(--lf-fs-metric) / 1.1 var(--lf-mono); letter-spacing: -0.02em; text-shadow: 0 0 calc(18px * var(--lf-glow)) rgba(var(--lf-primary-rgb), 0.45); }",
    ".delta { font: 400 11px var(--lf-mono); color: var(--lf-success); }"
  ].join("\n"), function (el) {
    return '<div class="box"><span class="label">' + esc(el.getAttribute("label") || "") +
      '</span><span class="value">' + esc(el.getAttribute("value") || "") +
      '</span><span class="delta">' + esc(el.getAttribute("delta") || "") + "</span></div>";
  });

  /* <lf-status state="alert" label="ALERT"></lf-status> */
  define("lf-status", ["state", "label"], [
    ".tag { display: inline-flex; align-items: center; gap: 6px; font: 400 var(--lf-fs-label) / 1 var(--lf-mono); letter-spacing: 0.06em; color: var(--lf-primary); background: var(--lf-primary-faint); border: 1px solid var(--lf-border); border-radius: 2px; padding: 5px 9px; }",
    ".dot { width: 8px; height: 8px; border-radius: 50%; background: var(--lf-success); box-shadow: 0 0 calc(10px * var(--lf-glow)) var(--lf-success); }",
    ".dot--alert { background: var(--lf-danger); box-shadow: 0 0 calc(10px * var(--lf-glow)) var(--lf-danger); }",
    ".dot--pulse { animation: pulse 1.8s ease-in-out infinite; }",
    "@keyframes pulse { 50% { opacity: 0.3; transform: scale(0.76); } }"
  ].join("\n"), function (el) {
    var state = el.getAttribute("state") || "ok";
    var modifier = state === "alert" ? " dot--alert" : state === "pulse" ? " dot--pulse" : "";
    return '<span class="tag"><span class="dot' + modifier + '"></span>' +
      esc(el.getAttribute("label") || "") + "</span>";
  });

  /* <lf-crystal></lf-crystal> */
  define("lf-crystal", [], [
    ":host { width: 54px; height: 54px; }",
    ".gem { position: relative; width: 100%; height: 100%; filter: drop-shadow(0 0 calc(14px * var(--lf-glow)) rgba(var(--lf-primary-rgb), 0.55)); }",
    ".gem::before, .gem::after { content: ''; position: absolute; inset: 0; }",
    ".gem::before { clip-path: polygon(50% 0, 100% 32%, 50% 100%, 0 32%); background: linear-gradient(135deg, rgba(255,255,255,0.88), rgba(var(--lf-primary-rgb), 0.58) 38%, rgba(var(--lf-primary-rgb), 0.1) 74%); }",
    ".gem::after { clip-path: polygon(50% 0, 100% 32%, 50% 42%, 0 32%); background: linear-gradient(180deg, rgba(255,255,255,0.92), rgba(var(--lf-primary-rgb), 0.38)); }"
  ].join("\n"), function () {
    return '<div class="gem" role="img" aria-label="水晶标记"></div>';
  });

  window.LumenFrame = Object.freeze({ syncMotion: syncMotion });
})();
