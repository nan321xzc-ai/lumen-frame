/* SPDX-License-Identifier: MIT */
/* Lumen Frame / real globe stage.
   Geometry and textures are the byte-identical upstream assets documented in
   vendor/three-scope-map/README.md; this renderer is an independent Lumen Frame
   implementation and contains no source code from the reference project.

   Upstream attribution retained per Summer Platform Restriction License 1.1 §3:
     Copyright (c) 2026 宋夏天Dazzle
     作者全平台ID：宋夏天Dazzle；公众号：送你整个夏天
     LicenseRef-Summer-Platform-Restriction-1.1
     https://github.com/songsummer920-dazzle/three-scope-map-skill
   Satellite day/normal/specular/lights textures: mrdoob/three.js r176, MIT.
*/
(function () {
  "use strict";

  var T = window.THREE;
  var GEO = window.LUMEN_GEO_CACHE;
  var TEX = window.LUMEN_GLOBE_TEXTURES;
  var canvas = document.getElementById("lf-globe");
  var statusEl = document.getElementById("lf-globe-status");

  function setStatus(text, isError) {
    if (!statusEl) { return; }
    statusEl.textContent = text;
    statusEl.hidden = false;
    statusEl.classList.toggle("lf-globe-status--error", Boolean(isError));
  }
  function clearStatus() { if (statusEl) { statusEl.hidden = true; } }
  function fail(err) {
    console.error("[LumenGlobe]", err);
    setStatus("地球资产加载失败：" + (err && err.message ? err.message : err), true);
  }

  if (!T || !GEO || !TEX || !canvas) {
    fail(new Error("three.js、几何缓存或贴图缓存未就绪"));
    return;
  }

  /* Real GCJ-02 city nodes. Decorative only: no administrative meaning. */
  var HUBS = [
    { name: "北京", lon: 116.40, lat: 39.90 },
    { name: "上海", lon: 121.47, lat: 31.23 },
    { name: "深圳", lon: 114.06, lat: 22.55 },
    { name: "成都", lon: 104.07, lat: 30.67 },
    { name: "西安", lon: 108.94, lat: 34.34 },
    { name: "杭州", lon: 120.15, lat: 30.27 },
    { name: "武汉", lon: 114.31, lat: 30.60 },
    { name: "广州", lon: 113.26, lat: 23.13 },
    { name: "新加坡", lon: 103.82, lat: 1.35 },
    { name: "东京", lon: 139.69, lat: 35.68 },
    { name: "伦敦", lon: -0.13, lat: 51.51 },
    { name: "纽约", lon: -74.01, lat: 40.71 }
  ];
  var LINKS = [[0, 1], [0, 4], [0, 9], [0, 10], [0, 11], [1, 2], [1, 5],
               [1, 8], [2, 7], [3, 4], [3, 6], [5, 9], [6, 7], [8, 10],
               [9, 11], [10, 11]];

  var TAU = Math.PI * 2;
  var R = 2.0;
  var OUTLINE_R = GEO.outlines.radius;   // 2.012, from the upstream bake

  /* Equirectangular -> three.js SphereGeometry UV convention.
     u = (lon+180)/360, v = (90-lat)/180, matching the reference bake. */
  function llToVec(lon, lat, radius) {
    var phi = (90 - lat) * Math.PI / 180;
    var theta = (lon + 180) * Math.PI / 180;
    return new T.Vector3(
      -radius * Math.cos(theta) * Math.sin(phi),
       radius * Math.cos(phi),
       radius * Math.sin(theta) * Math.sin(phi)
    );
  }

  function inflate(base64) {
    var bin = atob(base64);
    var bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) { bytes[i] = bin.charCodeAt(i); }
    if (typeof DecompressionStream !== "function") {
      return Promise.reject(new Error("浏览器不支持 DecompressionStream(gzip)"));
    }
    var stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    return new Response(stream).arrayBuffer().then(function (buf) {
      return new Uint8Array(buf);
    });
  }

  function loadTexture(uri, srgb) {
    return new Promise(function (resolve, reject) {
      new T.TextureLoader().load(uri, function (tex) {
        if (srgb) { tex.colorSpace = T.SRGBColorSpace; }
        tex.anisotropy = 4;
        resolve(tex);
      }, undefined, reject);
    });
  }

  function glowSprite() {
    var c = document.createElement("canvas");
    c.width = c.height = 64;
    var g = c.getContext("2d");
    var grad = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    grad.addColorStop(0, "rgba(255,255,255,1)");
    grad.addColorStop(0.22, "rgba(255,255,255,0.85)");
    grad.addColorStop(0.55, "rgba(255,255,255,0.20)");
    grad.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 64, 64);
    var tex = new T.CanvasTexture(c);
    return tex;
  }

  var renderer, scene, camera, earthGroup, orbitGroup;
  var surfaceMat, atmoMat, outlineMat, arcMat, nodeMat, flowSprites = [], arcCurves = [];
  var starMat, ringMats = [];
  var palette, phase = null;
  var start = 0, drag = null, autoRot = 0;
  var reducedQuery = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;

  function readPalette() {
    var cs = getComputedStyle(document.documentElement);
    var parts = (cs.getPropertyValue("--lf-primary-rgb") || "42, 247, 255")
      .split(",").map(function (n) { return parseFloat(n) || 0; });
    return {
      accent: new T.Color(parts[0] / 255, parts[1] / 255, parts[2] / 255),
      glow: parseFloat(cs.getPropertyValue("--lf-glow")) || 0.75,
      density: parseFloat(cs.getPropertyValue("--lf-density")) || 1,
      motionOff: document.documentElement.classList.contains("lf-motion-off") ||
                 Boolean(reducedQuery && reducedQuery.matches)
    };
  }

  var VERT = [
    "varying vec2 vUv;",
    "varying vec3 vNormalW;",
    "varying vec3 vViewDir;",
    "void main() {",
    "  vUv = uv;",
    "  vec4 wp = modelMatrix * vec4(position, 1.0);",
    "  vNormalW = normalize(mat3(modelMatrix) * normal);",
    "  vViewDir = normalize(cameraPosition - wp.xyz);",
    "  gl_Position = projectionMatrix * viewMatrix * wp;",
    "}"
  ].join("\n");

  var FRAG_SURFACE = [
    "uniform sampler2D uDay;",
    "uniform sampler2D uLights;",
    "uniform sampler2D uSpec;",
    "uniform sampler2D uHolo;",
    "uniform vec3 uAccent;",
    "uniform float uGlow;",
    "uniform float uHoloMix;",
    "uniform float uTime;",
    "varying vec2 vUv;",
    "varying vec3 vNormalW;",
    "varying vec3 vViewDir;",
    "void main() {",
    "  vec3 n = normalize(vNormalW);",
    "  vec3 v = normalize(vViewDir);",
    "  vec3 L = normalize(vec3(0.58, 0.34, 0.76));",
    "  float lit = dot(n, L);",
    "  vec3 day = texture2D(uDay, vUv).rgb;",
    "  vec3 night = texture2D(uLights, vUv).rgb;",
    "  float spec = texture2D(uSpec, vUv).r;",
    "  float land = texture2D(uHolo, vUv).r;",
    "  float dayMix = smoothstep(-0.24, 0.32, lit);",
    "  vec3 col = mix(night * 1.55, day * 1.08, dayMix);",
    "  col = mix(col, col * vec3(0.56, 0.92, 1.16), 0.48);",
    "  col *= 0.70 + 0.38 * (lit * 0.5 + 0.5);",
    "  vec3 H = normalize(L + v);",
    "  col += vec3(0.52, 0.82, 1.0) * spec * pow(max(dot(n, H), 0.0), 26.0) * 0.48;",
    "  col += uAccent * land * (0.12 + 0.30 * uHoloMix) * uGlow;",
    "  float fres = pow(1.0 - max(dot(n, v), 0.0), 2.5);",
    "  col += uAccent * fres * (0.58 + 0.10 * sin(uTime * 0.7)) * uGlow;",
    "  vec2 g = abs(fract(vUv * vec2(36.0, 18.0)) - 0.5);",
    "  float grid = smoothstep(0.486, 0.5, max(g.x, g.y));",
    "  col += uAccent * grid * 0.11;",
    "  gl_FragColor = vec4(col, 1.0);",
    "}"
  ].join("\n");

  var FRAG_ATMO = [
    "uniform vec3 uAccent;",
    "uniform float uGlow;",
    "varying vec3 vNormalW;",
    "varying vec3 vViewDir;",
    "void main() {",
    "  vec3 n = normalize(vNormalW);",
    "  vec3 v = normalize(vViewDir);",
    "  float f = pow(1.0 - max(dot(n, v), 0.0), 3.1);",
    "  gl_FragColor = vec4(uAccent * f * 0.85 * uGlow, f * 0.85);",
    "}"
  ].join("\n");

  function buildStars() {
    var count = 2600;
    var pos = new Float32Array(count * 3);
    var seed = 20261113;
    function rnd() { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; }
    for (var i = 0; i < count; i++) {
      var u = rnd() * 2 - 1, a = rnd() * TAU, r = 16 + rnd() * 22;
      var s = Math.sqrt(1 - u * u);
      pos[i * 3] = r * s * Math.cos(a);
      pos[i * 3 + 1] = r * u;
      pos[i * 3 + 2] = r * s * Math.sin(a);
    }
    var geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(pos, 3));
    starMat = new T.PointsMaterial({
      color: 0xbfe9ff, size: 0.055, sizeAttenuation: true,
      transparent: true, opacity: 0.72, depthWrite: false,
      blending: T.AdditiveBlending
    });
    scene.add(new T.Points(geo, starMat));
  }

  function buildOrbits() {
    orbitGroup = new T.Group();
    var specs = [[2.55, 0.42, 0.30], [2.86, -0.62, 0.22], [3.20, 0.18, 0.14]];
    specs.forEach(function (s) {
      var pts = [];
      for (var k = 0; k <= 200; k++) {
        var a = k / 200 * TAU;
        pts.push(new T.Vector3(Math.cos(a) * s[0], 0, Math.sin(a) * s[0]));
      }
      var geo = new T.BufferGeometry().setFromPoints(pts);
      var mat = new T.LineBasicMaterial({
        color: palette.accent, transparent: true, opacity: s[2],
        blending: T.AdditiveBlending, depthWrite: false
      });
      ringMats.push(mat);
      var line = new T.Line(geo, mat);
      line.rotation.x = s[1];
      line.rotation.z = s[1] * 0.35;
      orbitGroup.add(line);
    });
    /* Outer dial: 72 ticks, purely decorative. */
    var tickPos = [];
    for (var i = 0; i < 72; i++) {
      var a = i / 72 * TAU;
      var r0 = 3.34, r1 = (i % 6 === 0) ? 3.48 : 3.41;
      tickPos.push(Math.cos(a) * r0, Math.sin(a) * r0, 0,
                   Math.cos(a) * r1, Math.sin(a) * r1, 0);
    }
    var tg = new T.BufferGeometry();
    tg.setAttribute("position", new T.Float32BufferAttribute(tickPos, 3));
    var tm = new T.LineBasicMaterial({
      color: palette.accent, transparent: true, opacity: 0.42,
      blending: T.AdditiveBlending, depthWrite: false
    });
    ringMats.push(tm);
    orbitGroup.add(new T.LineSegments(tg, tm));
    scene.add(orbitGroup);
  }

  function greatCircle(a, b) {
    var start = llToVec(a.lon, a.lat, 1).normalize();
    var end = llToVec(b.lon, b.lat, 1).normalize();
    var omega = Math.acos(Math.max(-1, Math.min(1, start.dot(end))));
    var sinO = Math.sin(omega);
    var pts = [];
    for (var i = 0; i <= 72; i++) {
      var t = i / 72;
      var v;
      if (sinO < 1e-5) {
        v = start.clone();
      } else {
        v = start.clone().multiplyScalar(Math.sin((1 - t) * omega) / sinO)
          .add(end.clone().multiplyScalar(Math.sin(t * omega) / sinO));
      }
      v.normalize().multiplyScalar(OUTLINE_R + 0.012 + 0.34 * Math.sin(Math.PI * t) * (omega / Math.PI));
      pts.push(v);
    }
    return pts;
  }

  function buildNetwork() {
    /* Tubes instead of GL lines: linewidth is ignored on most platforms, and
       real thickness is what makes the arc network read at a glance. */
    arcMat = new T.MeshBasicMaterial({
      color: palette.accent, transparent: true, opacity: 0.72,
      blending: T.AdditiveBlending, depthWrite: false
    });
    var spriteTex = glowSprite();
    LINKS.forEach(function (pair, idx) {
      var pts = greatCircle(HUBS[pair[0]], HUBS[pair[1]]);
      arcCurves.push(pts);
      var tube = new T.TubeGeometry(new T.CatmullRomCurve3(pts), 72, 0.0075, 5, false);
      earthGroup.add(new T.Mesh(tube, arcMat));
      var mat = new T.SpriteMaterial({
        map: spriteTex, color: palette.accent, transparent: true,
        blending: T.AdditiveBlending, depthWrite: false, opacity: 0.95
      });
      var sprite = new T.Sprite(mat);
      sprite.scale.set(0.17, 0.17, 1);
      sprite.userData.offset = idx / LINKS.length;
      sprite.userData.curve = pts;
      earthGroup.add(sprite);
      flowSprites.push(sprite);
    });

    HUBS.forEach(function (hub) {
      var p = llToVec(hub.lon, hub.lat, OUTLINE_R + 0.02);
      var mat = new T.SpriteMaterial({
        map: spriteTex, color: palette.accent, transparent: true,
        blending: T.AdditiveBlending, depthWrite: false, opacity: 0.98
      });
      var s = new T.Sprite(mat);
      s.position.copy(p);
      s.scale.set(0.24, 0.24, 1);
      earthGroup.add(s);
      flowSprites.push(s);
    });
  }

  function applyPalette() {
    palette = readPalette();
    if (!surfaceMat) { return; }
    surfaceMat.uniforms.uAccent.value.copy(palette.accent);
    surfaceMat.uniforms.uGlow.value = palette.glow;
    atmoMat.uniforms.uAccent.value.copy(palette.accent);
    atmoMat.uniforms.uGlow.value = palette.glow;
    outlineMat.color.copy(palette.accent);
    arcMat.color.copy(palette.accent);
    starMat.opacity = 0.55 + 0.22 * palette.density;
    ringMats.forEach(function (m) { m.color.copy(palette.accent); });
    flowSprites.forEach(function (s) { s.material.color.copy(palette.accent); });
    if (outlineMat) { outlineMat.opacity = 0.30 + 0.30 * palette.glow; }
  }

  function resize() {
    if (!renderer) { return; }
    var w = window.innerWidth, h = window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  function tick(now) {
    requestAnimationFrame(tick);
    if (!renderer) { return; }
    var t = phase !== null ? phase : (now - start) / 1000;
    if (!palette.motionOff && phase === null) {
      autoRot += 0.0016;
      earthGroup.rotation.y = autoRot + (drag ? drag.rotY : 0);
      orbitGroup.rotation.z += 0.00035;
    }
    surfaceMat.uniforms.uTime.value = t;
    flowSprites.forEach(function (s) {
      if (!s.userData.curve) { return; }
      var p = ((t * 0.13 + s.userData.offset + (phase === null ? 0 : 0.37)) % 1 + 1) % 1;
      var idx = Math.min(s.userData.curve.length - 1, Math.floor(p * (s.userData.curve.length - 1)));
      s.position.copy(s.userData.curve[idx]);
      var fade = Math.sin(Math.PI * p);
      s.material.opacity = 0.35 + 0.65 * fade;
    });
    renderer.render(scene, camera);
  }

  function bindInteraction() {
    canvas.addEventListener("pointerdown", function (e) {
      drag = { x: e.clientX, y: e.clientY, rotY: earthGroup.rotation.y - autoRot,
               rotX: earthGroup.rotation.x };
      canvas.setPointerCapture(e.pointerId);
      canvas.style.cursor = "grabbing";
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!drag) { return; }
      var dy = (e.clientY - drag.y) * 0.005;
      earthGroup.rotation.y = autoRot + drag.rotY + (e.clientX - drag.x) * 0.005;
      earthGroup.rotation.x = Math.max(-0.7, Math.min(0.7, drag.rotX + dy));
    });
    function end() { drag = null; canvas.style.cursor = "grab"; }
    canvas.addEventListener("pointerup", end);
    canvas.addEventListener("pointercancel", end);
    canvas.addEventListener("wheel", function (e) {
      e.preventDefault();
      camera.position.z = Math.max(4.6, Math.min(13, camera.position.z + e.deltaY * 0.006));
    }, { passive: false });
    window.addEventListener("resize", resize);

    var observer = new MutationObserver(applyPalette);
    observer.observe(document.documentElement, { attributes: true,
      attributeFilter: ["style", "class"] });
    if (reducedQuery && reducedQuery.addEventListener) {
      reducedQuery.addEventListener("change", applyPalette);
    }
  }

  function setMode(mode) {
    if (!surfaceMat) { return; }
    surfaceMat.uniforms.uHoloMix.value = mode === "holo" ? 1 : 0;
  }

  function boot(assets) {
    if (typeof window.LUMEN_GLOBE_PHASE === "number") { phase = window.LUMEN_GLOBE_PHASE; }
    palette = readPalette();
    scene = new T.Scene();
    camera = new T.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 120);
    camera.position.set(0, 0.35, 8.6);
    camera.lookAt(0, 0, 0);
    renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    renderer.setClearColor(0x000000, 0);
    renderer.outputColorSpace = T.SRGBColorSpace;

    earthGroup = new T.Group();
    /* Default view faces Asia / the Pacific rim, where most hub nodes sit. */
    earthGroup.rotation.y = 3.02 + (phase === null ? 0 : phase * 0.34);
    scene.add(earthGroup);

    /* Hologram atlas: 3072x1536 RGBA, baked by the upstream project. */
    var holo = new T.DataTexture(assets.mask, GEO.hologram.width,
                                 GEO.hologram.height, T.RGBAFormat);
    holo.flipY = true;
    holo.needsUpdate = true;
    holo.minFilter = T.LinearFilter;
    holo.magFilter = T.LinearFilter;

    surfaceMat = new T.ShaderMaterial({
      uniforms: {
        uDay: { value: assets.day },
        uLights: { value: assets.lights },
        uSpec: { value: assets.specular },
        uHolo: { value: holo },
        uAccent: { value: palette.accent.clone() },
        uGlow: { value: palette.glow },
        uHoloMix: { value: 0.32 },
        uTime: { value: 0 }
      },
      vertexShader: VERT,
      fragmentShader: FRAG_SURFACE
    });
    earthGroup.add(new T.Mesh(new T.SphereGeometry(R, 128, 96), surfaceMat));

    /* World outline cache: 291,142 spherical vertices as line segments. */
    var outlineGeo = new T.BufferGeometry();
    outlineGeo.setAttribute("position",
      new T.BufferAttribute(new Float32Array(assets.outlines.buffer), 3));
    outlineMat = new T.LineBasicMaterial({
      color: palette.accent, transparent: true, opacity: 0.52,
      blending: T.AdditiveBlending, depthWrite: false
    });
    earthGroup.add(new T.LineSegments(outlineGeo, outlineMat));

    /* Cloud shell. */
    var cloudMat = new T.MeshBasicMaterial({
      map: assets.clouds, transparent: true, opacity: 0.20,
      depthWrite: false, blending: T.AdditiveBlending
    });
    earthGroup.add(new T.Mesh(new T.SphereGeometry(R + 0.022, 96, 64), cloudMat));

    /* Atmospheric fresnel shell. */
    atmoMat = new T.ShaderMaterial({
      uniforms: { uAccent: { value: palette.accent.clone() },
                  uGlow: { value: palette.glow } },
      vertexShader: VERT,
      fragmentShader: FRAG_ATMO,
      transparent: true, blending: T.AdditiveBlending,
      depthWrite: false, side: T.FrontSide
    });
    earthGroup.add(new T.Mesh(new T.SphereGeometry(R + 0.20, 96, 64), atmoMat));

    buildStars();
    buildOrbits();
    buildNetwork();
    applyPalette();
    bindInteraction();
    resize();

    if (window.LUMEN_GLOBE_MODE) { setMode(window.LUMEN_GLOBE_MODE); }
    renderer.render(scene, camera);   // deterministic first frame for screenshots
    start = performance.now();
    requestAnimationFrame(tick);
    clearStatus();
    window.LUMEN_GLOBE_READY = true;
    window.LumenGlobe = Object.freeze({
      redraw: function () { if (renderer) { renderer.render(scene, camera); } },
      setMode: setMode,
      state: function () {
        return { vertices: GEO.outlines.vertices, hubs: HUBS.length,
                 routes: LINKS.length, hologram: [GEO.hologram.width, GEO.hologram.height],
                 rotation: earthGroup.rotation.y, motionOff: palette.motionOff };
      }
    });
  }

  setStatus("正在装载真实地球资产 · 291,142 顶点轮廓 / 3072×1536 全息图集…");
  Promise.all([
    inflate(GEO.outlines.data),
    inflate(GEO.hologram.data),
    loadTexture(TEX.day, true),
    loadTexture(TEX.lights, true),
    loadTexture(TEX.specular, false),
    loadTexture(TEX.clouds, true),
    loadTexture(TEX.normal, false),
    loadTexture(TEX.chinaEdges, true),
    loadTexture(TEX.chinaGlow, true)
  ]).then(function (res) {
    boot({ outlines: res[0], mask: res[1], day: res[2], lights: res[3],
           specular: res[4], clouds: res[5], normal: res[6],
           chinaEdges: res[7], chinaGlow: res[8] });
  }).catch(fail);
})();
