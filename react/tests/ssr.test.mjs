/* SPDX-License-Identifier: MIT */
/* Real React SSR assertions: verifies markup, data clamping, token sync and
   that every emitted lf-* class exists in the shipped CSS modules. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createElement as h } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import * as L from "../src/index.js";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..", "..");
let pass = 0;
let fail = 0;

function check(name, fn) {
  try {
    fn();
    pass++;
    console.log("PASS " + name);
  } catch (error) {
    fail++;
    console.log("FAIL " + name + " | " + error.message);
  }
}

const render = (element) => renderToStaticMarkup(element);
const PRESET_HEXES = ["#2af7ff", "#7dd3fc", "#8b7cff", "#f5a524", "#34d8b0"];

check("all 19 components are exported as functions", () => {
  assert.equal(L.COMPONENTS.length, 19);
  for (const name of L.COMPONENTS) {
    assert.equal(typeof L[name], "function", name + " is not exported");
  }
});

check("Panel renders frame, head and body", () => {
  const html = render(h(L.Panel, { title: "指标", aside: "01 / DEMO" }, "content"));
  assert.match(html, /class="lf-panel lf-frame"/);
  assert.match(html, /class="lf-panel__head"/);
  assert.match(html, /class="lf-panel__body"/);
  assert.match(html, /01 \/ DEMO/);
});

check("Meter maps value to width and ARIA", () => {
  const html = render(h(L.Meter, { label: "SIGNAL", value: 82 }));
  assert.match(html, /width:82%/);
  assert.match(html, /aria-valuenow="82"/);
  assert.match(html, /class="lf-meter__fill"/);
});

check("Meter clamps out-of-range values", () => {
  assert.match(render(h(L.Meter, { value: 999 })), /width:100%/);
  assert.match(render(h(L.Meter, { value: -20 })), /width:0%/);
  assert.match(render(h(L.Meter, { value: "bad" })), /width:0%/);
});

check("Hud computes dash offset from 289 circumference", () => {
  const html = render(h(L.Hud, { value: 71 }));
  assert.match(html, /stroke-dashoffset:83\.81/);
  assert.match(html, /class="lf-hud__value"/);
});

check("Chart renders one bar per value", () => {
  const html = render(h(L.Chart, { values: [34, 58, 46, 78, 64, 92, 70] }));
  assert.equal((html.match(/lf-chart__bar/g) || []).length, 7);
  assert.match(html, /height:34%/);
});

check("Kpi and Status expose semantic classes", () => {
  assert.match(render(h(L.Kpi, { label: "K", value: "2", delta: "+1" })), /class="lf-kpi"/);
  assert.match(render(h(L.Status, { state: "alert", label: "ALERT" })), /lf-dot lf-dot--alert/);
  assert.match(render(h(L.Status, { state: "pulse", label: "ONLINE" })), /lf-dot lf-dot--pulse/);
  assert.match(render(h(L.Crystal, { small: true })), /lf-crystal lf-crystal--sm/);
});

check("LumenProvider keeps primary and primary-rgb in sync", () => {
  const html = render(h(L.LumenProvider, { primary: "#8b7cff" }, "x"));
  assert.match(html, /--lf-primary:#8b7cff/);
  assert.match(html, /--lf-primary-rgb:139, 124, 255/);
});

check("LumenProvider clamps glow/density and honors motion=false", () => {
  const html = render(h(L.LumenProvider, { glow: 9, density: 0.1, motion: false }, "x"));
  assert.match(html, /--lf-glow:1\.5/);
  assert.match(html, /--lf-density:0\.8/);
  assert.match(html, /lf-motion-off/);
});

check("hexToRgbChannels handles 3- and 6-digit HEX", () => {
  assert.equal(L.hexToRgbChannels("#fff"), "255, 255, 255");
  assert.equal(L.hexToRgbChannels("#34d8b0"), "52, 216, 176");
  assert.equal(L.hexToRgbChannels("nope"), null);
});

check("React source contains no hardcoded preset colors", () => {
  const source = readFileSync(join(ROOT, "react", "src", "index.js"), "utf8").toLowerCase();
  const found = PRESET_HEXES.filter((hex) => source.includes(hex));
  assert.deepEqual(found, []);
});

check("every lf-* class emitted by React exists in CSS modules", () => {
  const css = ["base", "surfaces", "indicators", "data", "motion"]
    .map((name) => readFileSync(join(ROOT, "src", name + ".css"), "utf8"))
    .join("\n");
  const defined = new Set([...css.matchAll(/\.(lf-[a-z][a-z0-9_-]*)/g)].map((m) => m[1]));
  const samples = [
    h(L.Panel, { title: "T", aside: "A" }, h(L.Scan), h(L.DotGrid)),
    h(L.Console, null, h(L.Button, null, "go"), h(L.Tag, null, "tag")),
    h(L.Frame, null, "frame"), h(L.Eyebrow, null, "e"), h(L.Label, null, "l"),
    h(L.Title, null, "t"), h(L.Hint, null, "h"),
    h(L.Meter, { label: "S", value: 82 }), h(L.Hud, { value: 71 }),
    h(L.Chart, { values: [1, 2, 3] }), h(L.Kpi, { label: "K", value: "1", delta: "+1" }),
    h(L.Status, { state: "pulse", label: "ON" }), h(L.Status, { state: "alert", label: "AL" }),
    h(L.Crystal, { small: true }), h(L.LumenProvider, { className: "lf-app", motion: false }, "p")
  ];
  const markup = render(h("div", null, ...samples));
  const used = new Set([...markup.matchAll(/class="([^"]*)"/g)]
    .flatMap((m) => m[1].split(/\s+/))
    .filter((name) => name.startsWith("lf-")));
  const missing = [...used].filter((name) => !defined.has(name));
  assert.deepEqual(missing, [], "undefined classes: " + missing.join(", "));
  assert.ok(used.size >= 15, "too few classes checked");
});

console.log(`SSR: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
