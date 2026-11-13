/* SPDX-License-Identifier: MIT */
/* Lumen Frame / compliant real-map stage.

   The base map is Tencent Maps GL JS in default proxy mode: the client ships
   no usable API key, and all service requests are routed by the SDK through
   the WorkBuddy local proxy configured in cosmos.html. Every piece of
   real-world geometry on this page is drawn with official TMap layers
   (MultiPolyline / MultiMarker / MultiLabel). We never draw borders,
   administrative outlines, coastlines or territorial claims ourselves: those
   come from the compliant official base map.

   The Canvas layer draws only non-geographic decoration (star field, dial,
   orbit arcs). It is not a map and contains no coordinates.

   Hub coordinates are GCJ-02 city centres used as decorative link endpoints.
   They are illustrative and are not intended for positioning, routing,
   navigation or any administrative attribution. */
(function () {
  "use strict";

  var TAU = Math.PI * 2;
  var HUBS = [
    { id: "beijing",   name: "北京",     lat: 39.9042,  lng: 116.4074 },
    { id: "shanghai",  name: "上海",     lat: 31.2304,  lng: 121.4737 },
    { id: "guangzhou", name: "广州",     lat: 23.1291,  lng: 113.2644 },
    { id: "chengdu",   name: "成都",     lat: 30.5728,  lng: 104.0668 },
    { id: "xian",      name: "西安",     lat: 34.3416,  lng: 108.9398 },
    { id: "urumqi",    name: "乌鲁木齐", lat: 43.8256,  lng: 87.6168 },
    { id: "harbin",    name: "哈尔滨",   lat: 45.8038,  lng: 126.5349 },
    { id: "kunming",   name: "昆明",     lat: 25.0389,  lng: 102.7183 },
    { id: "tokyo",     name: "东京",     lat: 35.6762,  lng: 139.6503 },
    { id: "singapore", name: "新加坡",   lat: 1.3521,   lng: 103.8198 },
    { id: "dubai",     name: "迪拜",     lat: 25.2048,  lng: 55.2708 },
    { id: "frankfurt", name: "法兰克福", lat: 50.1109,  lng: 8.6821 }
  ];
  var LINKS = [[0, 1], [0, 6], [0, 5], [1, 2], [1, 8], [2, 3],
               [2, 9], [3, 7], [3, 4], [4, 5], [5, 10], [5, 11],
               [9, 10], [8, 1], [7, 9], [2, 8]];

  var canvas = document.getElementById("lf-cosmos");
  var statusBar = document.getElementById("lf-geo-status");
  if (!canvas || !canvas.getContext) { return; }
  var ctx = canvas.getContext("2d");
  if (!ctx) { return; }

  var W = 0, H = 0, DPR = 1;
  var start = null;
  var fixedPhase = window.LUMEN_GEO_PHASE;
  var palette = { hex: "#2af7ff", rgb: "42, 247, 255", glow: 0.75, motionOff: false };
  var map = null, layers = null;
  var proxied = false;

  function readPalette() {
    var s = getComputedStyle(document.documentElement);
    palette.hex = (s.getPropertyValue("--lf-primary") || "#2af7ff").trim();
    palette.rgb = (s.getPropertyValue("--lf-primary-rgb") || "42, 247, 255").trim();
    palette.glow = parseFloat(s.getPropertyValue("--lf-glow")) || 0.75;
    palette.motionOff = document.documentElement.classList.contains("lf-motion-off") ||
      Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function rgba(alpha) { return "rgba(" + palette.rgb + ", " + alpha + ")"; }

  /* ---------- Non-geographic Canvas decoration ---------- */

  var stars = [];
  function seedStars() {
    var seed = 20261113;
    function rnd() {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    for (var i = 0; i < 190; i++) {
      stars.push({ x: rnd(), y: rnd(), r: 0.4 + rnd() * 1.1,
                   a: 0.10 + rnd() * 0.38, p: rnd() * TAU });
    }
  }

  function resize() {
    DPR = Math.min(2, window.devicePixelRatio || 1);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    canvas.style.width = W + "px";
    canvas.style.height = H + "px";
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  }

  function drawStars(t) {
    for (var i = 0; i < stars.length; i++) {
      var s = stars[i];
      var twinkle = 0.72 + 0.28 * Math.sin(t * 0.7 + s.p);
      ctx.fillStyle = rgba(s.a * twinkle * Math.min(1, palette.glow + 0.25));
      ctx.fillRect(s.x * W, s.y * H, s.r, s.r);
    }
  }

  function drawDial(t) {
    var cx = W * 0.5, cy = H * 0.50;
    var r = Math.min(W * 0.415, H * 0.455);
    var spin = t * 0.055;
    ctx.lineWidth = 1;
    ctx.strokeStyle = rgba(0.09 * palette.glow);
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, r * 0.965, 0, TAU); ctx.stroke();

    for (var i = 0; i < 144; i++) {
      var a = i / 144 * TAU + spin;
      var long = i % 12 === 0;
      var inner = r - (long ? 16 : i % 3 === 0 ? 9 : 4);
      ctx.strokeStyle = rgba((long ? 0.44 : 0.16) * palette.glow);
      ctx.lineWidth = long ? 1.4 : 0.8;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * inner, cy + Math.sin(a) * inner);
      ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
      ctx.stroke();
    }
    ctx.font = "10px var(--lf-mono), monospace";
    ctx.fillStyle = rgba(0.4 * palette.glow);
    for (var q = 0; q < 4; q++) {
      var ang = q / 4 * TAU + spin;
      ctx.fillText("0" + q, cx + Math.cos(ang) * (r + 20) - 6,
                   cy + Math.sin(ang) * (r + 20) + 3);
    }
  }

  function drawOrbits(t) {
    var cx = W * 0.5, cy = H * 0.50;
    var base = Math.min(W * 0.40, H * 0.44);
    ctx.lineWidth = 1;
    for (var i = 0; i < 3; i++) {
      var rot = 0.34 * i + t * 0.018 * (i % 2 ? -1 : 1);
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rot);
      ctx.strokeStyle = rgba((0.10 + i * 0.035) * palette.glow);
      ctx.beginPath();
      ctx.ellipse(0, 0, base * (1 + i * 0.06), base * (0.40 + i * 0.055), 0, 0, TAU);
      ctx.stroke();
      ctx.restore();
    }
  }

  function drawSweep(t) {
    var cx = W * 0.5, cy = H * 0.50;
    var r = Math.min(W * 0.415, H * 0.455);
    var a = t * 0.42 - Math.PI / 2;
    for (var i = 0; i < 22; i++) {
      var ang = a - i * 0.016;
      ctx.fillStyle = rgba((0.55 - i * 0.023) * palette.glow);
      ctx.beginPath();
      ctx.arc(cx + Math.cos(ang) * r, cy + Math.sin(ang) * r, 2.2 - i * 0.06, 0, TAU);
      ctx.fill();
    }
  }

  function render(t) {
    ctx.clearRect(0, 0, W, H);
    drawStars(t);
    drawDial(t);
    drawOrbits(t);
    drawSweep(t);
  }

  function frame(ts) {
    if (start === null) { start = ts; }
    var t = palette.motionOff ? 0 :
      (typeof fixedPhase === "number" ? fixedPhase : (ts - start) / 1000);
    render(t);
    requestAnimationFrame(frame);
  }

  /* ---------- Official TMap layers ---------- */

  function proxyReady() {
    var cfg = window._TMapSecurityConfig;
    return Boolean(cfg && cfg.serviceHost &&
      cfg.serviceHost.indexOf("__WB_HTTP_PORT__") === -1 &&
      cfg.serviceHost.indexOf("__WB_TMAP_SECRET__") === -1);
  }

  function markerSvg(hex) {
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">' +
      '<circle cx="24" cy="24" r="19" fill="none" stroke="' + hex +
      '" stroke-opacity=".38" stroke-width="1.4"/>' +
      '<circle cx="24" cy="24" r="11" fill="' + hex + '" fill-opacity=".20"/>' +
      '<circle cx="24" cy="24" r="4.5" fill="' + hex + '"/></svg>';
    return "data:image/svg+xml," + encodeURIComponent(svg);
  }

  function routeStyle() {
    return new TMap.PolylineStyle({
      color: palette.hex, width: 2.2, borderWidth: 0, lineCap: "round",
      showArrow: true, arrowOptions: { space: 64 }
    });
  }

  function buildLayers() {
    var routes = LINKS.map(function (pair, i) {
      return {
        id: "route-" + i, styleId: "route",
        paths: [new TMap.LatLng(HUBS[pair[0]].lat, HUBS[pair[0]].lng),
                new TMap.LatLng(HUBS[pair[1]].lat, HUBS[pair[1]].lng)]
      };
    });
    var markers = HUBS.map(function (h) {
      return { id: h.id, styleId: "hub", position: new TMap.LatLng(h.lat, h.lng) };
    });
    var labels = HUBS.map(function (h) {
      return { id: "name-" + h.id, styleId: "name",
              position: new TMap.LatLng(h.lat, h.lng), content: h.name };
    });

    var polyline = new TMap.MultiPolyline({
      id: "lf-geo-routes", map: map, enableGeodesic: true, enableSimplify: false,
      styles: { route: routeStyle() }, geometries: routes
    });
    var markerLayer = new TMap.MultiMarker({
      id: "lf-geo-hubs", map: map,
      styles: { hub: new TMap.MarkerStyle({ width: 48, height: 48,
        anchor: { x: 24, y: 24 }, src: markerSvg(palette.hex) }) },
      geometries: markers
    });
    var labelLayer = new TMap.MultiLabel({
      id: "lf-geo-labels", map: map,
      styles: { name: new TMap.LabelStyle({ color: palette.hex, size: 12,
        offset: { x: 0, y: -24 }, angle: 0, alignment: "center",
        verticalAlignment: "middle" }) },
      geometries: labels
    });
    return { routes: polyline, hubs: markerLayer, names: labelLayer };
  }

  function applyPalette() {
    if (!layers || !window.TMap) { return; }
    layers.routes.setStyles({ route: routeStyle() });
    layers.hubs.setStyles({ hub: new TMap.MarkerStyle({ width: 48, height: 48,
      anchor: { x: 24, y: 24 }, src: markerSvg(palette.hex) }) });
    if (typeof layers.names.setStyles === "function") {
      layers.names.setStyles({ name: new TMap.LabelStyle({ color: palette.hex,
        size: 12, offset: { x: 0, y: -24 }, angle: 0, alignment: "center",
        verticalAlignment: "middle" }) });
    }
  }

  function setStatus(ok) {
    var bar = document.getElementById("lf-geo-status");
    if (bar) { bar.hidden = ok; }
    document.body.classList.toggle("lf-geo-degraded", !ok);
  }

  function init() {
    readPalette();
    seedStars();
    resize();
    window.addEventListener("resize", function () { resize(); render(0); });
    requestAnimationFrame(frame);

    if (window.TMap && typeof TMap.Map === "function") {
      try {
        map = new TMap.Map("lf-geo-map", {
          center: new TMap.LatLng(34.5, 108.0),
          zoom: 4.2, pitch: 52, rotation: -12,
          viewMode: "3D", showControl: false,
          baseMap: { type: "vector", features: ["base", "building2d"] }
        });
        layers = buildLayers();
      } catch (err) {
        layers = null;
      }
    }
    proxied = proxyReady() && Boolean(map) && Boolean(layers);
    setStatus(proxied);

    if (window.MutationObserver) {
      var observer = new MutationObserver(function () {
        readPalette();
        applyPalette();
      });
      observer.observe(document.documentElement,
        { attributes: true, attributeFilter: ["style", "class"] });
    }
  }

  window.LumenGeo = Object.freeze({
    state: function () {
      return { realMap: proxied, sdk: Boolean(window.TMap),
               hubs: HUBS.length, routes: LINKS.length, width: W, height: H };
    },
    redraw: function () { resize(); render(0); }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
