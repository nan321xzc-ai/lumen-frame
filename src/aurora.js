/* SPDX-License-Identifier: MIT */
/* Lumen Frame - parameterized runtime. Only touches the four runtime tokens. */
(function () {
  "use strict";

  var root = document.documentElement;
  var PRESETS = {
    cyan: "#2af7ff",
    glacier: "#7dd3fc",
    violet: "#8b7cff",
    amber: "#f5a524",
    jade: "#34d8b0"
  };

  function hexToRgb(hex) {
    var h = hex.replace("#", "");
    if (h.length === 3) { h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2]; }
    var n = parseInt(h, 16);
    return ((n >> 16) & 255) + ", " + ((n >> 8) & 255) + ", " + (n & 255);
  }

  function write(id, text) {
    var el = document.getElementById(id);
    if (el) { el.textContent = text; }
  }

  function forEach(list, fn) { Array.prototype.forEach.call(list, fn); }

  function setPrimary(name) {
    var hex = PRESETS[name];
    if (!hex) { return; }
    root.style.setProperty("--lf-primary", hex);
    root.style.setProperty("--lf-primary-rgb", hexToRgb(hex));
    forEach(document.querySelectorAll("[data-lf-preset]"), function (el) {
      el.setAttribute("aria-pressed", String(el.getAttribute("data-lf-preset") === name));
    });
    write("lf-out-primary", hex);
  }

  function setGlow(value) {
    var v = Math.max(0, Math.min(1.5, Number(value)));
    root.style.setProperty("--lf-glow", String(v));
    write("lf-out-glow", v.toFixed(2));
  }

  function setDensity(value) {
    var v = Math.max(0.8, Math.min(1.25, Number(value)));
    root.style.setProperty("--lf-density", String(v));
    write("lf-out-density", v.toFixed(2));
  }

  var motionEnabled = true;
  function setMotion(on) {
    motionEnabled = Boolean(on);
    root.classList.toggle("lf-motion-off", !motionEnabled);
    var btn = document.getElementById("lf-motion");
    if (btn) {
      btn.setAttribute("aria-pressed", String(motionEnabled));
      btn.textContent = motionEnabled ? "动效 开" : "动效 关";
    }
    write("lf-out-motion", motionEnabled ? "on" : "off");
  }

  function init() {
    forEach(document.querySelectorAll("[data-lf-preset]"), function (el) {
      el.addEventListener("click", function () { setPrimary(el.getAttribute("data-lf-preset")); });
    });

    var glow = document.getElementById("lf-glow");
    if (glow) { glow.addEventListener("input", function () { setGlow(glow.value); }); }

    var densityButtons = document.querySelectorAll("[data-lf-density]");
    forEach(densityButtons, function (el) {
      el.addEventListener("click", function () {
        setDensity(el.getAttribute("data-lf-density"));
        forEach(densityButtons, function (other) {
          other.setAttribute("aria-pressed", String(other === el));
        });
      });
    });

    var motion = document.getElementById("lf-motion");
    if (motion) { motion.addEventListener("click", function () { setMotion(!motionEnabled); }); }

    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
    var prefersReduced = Boolean(reduce && reduce.matches);
    if (reduce && reduce.addEventListener) {
      reduce.addEventListener("change", function (e) { if (e.matches) { setMotion(false); } });
    }

    setPrimary("cyan");
    setGlow(glow ? glow.value : 0.75);
    setDensity(1);
    setMotion(!prefersReduced);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
