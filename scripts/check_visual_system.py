#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Lumen Frame visual contract checker.

Usage:
    python scripts/check_visual_system.py --strict
    python scripts/check_visual_system.py --snapshot

--strict    verify the contract and compare against the committed snapshot
--snapshot  accept the current visual state and rewrite tests/visual-contract.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

MODULES = ("base.css", "surfaces.css", "indicators.css", "data.css", "motion.css")
STAGE_MODULES = ("cosmos.css",)
TOKENS = SRC / "tokens.css"
TOKENS_JSON = SRC / "tokens.json"
BUNDLE = SRC / "components.css"
RUNTIME = SRC / "aurora.js"
ELEMENTS = SRC / "elements.js"
PAGE = ROOT / "index.html"
WC_PAGE = ROOT / "webcomponents.html"
GEO_PAGE = ROOT / "cosmos.html"
GEO_JS = SRC / "cosmos.js"
MAP_TEMPLATE = ROOT / "docs" / "map-compliant.html"
GLOBE_PAGE = ROOT / "globe.html"
GLOBE_JS = SRC / "globe" / "globe.js"
GLOBE_CSS = SRC / "globe" / "globe.css"
VENDOR = ROOT / "vendor" / "three-scope-map"
VENDOR_README = VENDOR / "README.md"
VENDOR_LICENSE = VENDOR / "licenses" / "Summer-Platform-Restriction-1.1.txt"
ASSET_MANIFEST = VENDOR / "licenses" / "asset-manifest.json"
CACHE_META = VENDOR / "geography" / "earth-geography-cache.json"
THREE_BUNDLE = ROOT / "vendor" / "three" / "three-0.176.0" / "three.global.js"
THREE_LICENSE = ROOT / "vendor" / "three" / "three-0.176.0" / "LICENSE-MIT.txt"
SNAPSHOT = ROOT / "tests" / "visual-contract.json"
VERSION_FILE = ROOT / "VERSION"
BANNED_MAP_SOURCES = ("google.com/maps", "maps.googleapis", "mapbox", "openstreetmap",
                      "apple.com/maps", "bing.com/maps")

STAGE_GIFS = ("scan", "sweep", "hud", "pulse", "meter", "chart")
REQUIRED_FILES = (
    "README.md", "PRODUCT.md", "DESIGN.md", "LICENSE", "NOTICE.md",
    "CITATION.cff", "CHANGELOG.md", "CONTRIBUTING.md", "VERSION",
    "index.html", "webcomponents.html", "cosmos.html", "globe.html",
    "src/cosmos.css", "src/cosmos.js", "docs/map-compliant.html",
    "src/globe/globe.js", "src/globe/globe.css",
    "src/globe/geo-cache.js", "src/globe/texture-cache.js",
    "scripts/build_geo_cache.py",
    "docs/cosmos.png", "docs/cosmos.gif", "docs/globe.png", "docs/globe.gif",
    "vendor/three/three-0.176.0/three.global.js",
    "vendor/three/three-0.176.0/LICENSE-MIT.txt",
    "vendor/three-scope-map/README.md",
    "vendor/three-scope-map/licenses/Summer-Platform-Restriction-1.1.txt",
    "vendor/three-scope-map/licenses/NOTICE.txt",
    "vendor/three-scope-map/licenses/THIRD_PARTY_NOTICES.md",
    "vendor/three-scope-map/licenses/asset-sources.json",
    "vendor/three-scope-map/licenses/asset-manifest.json",
    "vendor/three-scope-map/licenses/third-party/three-MIT.txt",
    "vendor/three-scope-map/geography/earth-geography-cache.json",
    "vendor/three-scope-map/geography/world-outlines.f32.gz",
    "vendor/three-scope-map/geography/hologram-mask.rgba.gz",
    # The local-only restricted/ quarantine note is intentionally NOT required
    # in a published clone: that directory is excluded via .gitignore.
    "scripts/browser_smoke.py", "scripts/make_preview.py", "scripts/check_pixels.py",
    "tests/browser-smoke.html", "tests/pixel-baseline.png",
    "docs/preview.png", "docs/preview.gif", "docs/motion-stage.html",
    "react/package.json", "react/README.md", "react/demo.html",
    "react/src/index.js", "react/src/index.d.ts",
    "react/tests/ssr.test.mjs", "react/scripts/build-demo.mjs",
) + tuple("docs/stages/" + key + ".gif" for key in STAGE_GIFS)
VERSIONED_FILES = (
    "README.md", "DESIGN.md", "CITATION.cff", "CHANGELOG.md",
    "index.html", "webcomponents.html", "cosmos.html", "globe.html", "src/tokens.json",
    "react/package.json", "react/README.md", "react/src/index.js", "react/demo.html",
    "react/scripts/build-demo.mjs",
)

REQUIRED_TOKENS = (
    "lf-bg", "lf-surface", "lf-border", "lf-border-strong",
    "lf-text", "lf-text-muted", "lf-primary", "lf-primary-rgb",
    "lf-primary-soft", "lf-primary-faint", "lf-glow", "lf-density",
    "lf-radius", "lf-radius-lg", "lf-corner-size", "lf-corner-weight",
    "lf-space", "lf-space-lg", "lf-font", "lf-mono", "lf-fs-body",
    "lf-fs-label", "lf-fs-title", "lf-fs-metric", "lf-dur-fast",
    "lf-dur", "lf-dur-slow", "lf-ease", "lf-danger", "lf-success",
)
REQUIRED_COMPONENTS = (
    "lf-panel", "lf-frame", "lf-scan", "lf-dotgrid", "lf-hud",
    "lf-meter", "lf-dot", "lf-btn", "lf-crystal", "lf-chart",
    "lf-tag", "lf-kpi", "lf-swatch", "lf-console", "lf-grid",
)
CUSTOM_ELEMENTS = ("lf-meter", "lf-hud", "lf-chart", "lf-kpi", "lf-status", "lf-crystal")
FALLBACK_PRESET_HEXES = ("#2af7ff", "#7dd3fc", "#8b7cff", "#f5a524", "#34d8b0")
PALETTE_TO_TOKEN = {
    "background": "lf-bg",
    "cosmos-deep": "lf-cosmos-deep",
    "cosmos-mid": "lf-cosmos-mid",
    "cosmos-veil": "lf-cosmos-veil",
    "surface": "lf-surface",
    "text": "lf-text",
    "text-muted": "lf-text-muted",
    "text-faint": "lf-text-faint",
    "primary": "lf-primary",
    "accent-amber": "lf-accent-amber",
    "accent-violet": "lf-accent-violet",
    "accent-teal": "lf-accent-teal",
    "danger": "lf-danger",
    "success": "lf-success",
}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def sha256(path: Path) -> str:
    if not path.is_file():
        return "MISSING"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def channel(value: int) -> float:
    c = value / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def css_hex(source: str, name: str) -> str | None:
    m = re.search(r"--" + re.escape(name) + r"\s*:\s*(#[0-9a-fA-F]{6})", source)
    return m.group(1) if m else None


def token_map(tokens: str) -> dict[str, str]:
    found = re.findall(r"^\s*(--lf-[a-z0-9-]+)\s*:\s*([^;]+);", tokens, re.M)
    return {name: value.strip() for name, value in found}


def runtime_presets(runtime: str) -> dict[str, str]:
    block = re.search(r"var\s+PRESETS\s*=\s*\{([^}]*)\}", runtime)
    if not block:
        return {}
    return dict(re.findall(r'(\w+)\s*:\s*"(#[0-9a-fA-F]{6})"', block.group(1)))


def defined_elements(source: str) -> list[str]:
    return sorted(set(re.findall(r'\bdefine\("(lf-[a-z-]+)"', source)))


def component_classes(source: str) -> list[str]:
    return sorted(set(re.findall(r"\.(lf-[a-z][a-z0-9-]*)", source)))


def load_json(path: Path) -> dict | None:
    try:
        data = json.loads(read(path))
        return data if isinstance(data, dict) else None
    except (ValueError, TypeError):
        return None


def build_snapshot(version: str, merged: str, tokens: str,
                   runtime: str, elements: str, ratio: float | None) -> dict:
    return {
        "schema": 1,
        "version": version,
        "tokens": token_map(tokens),
        "components": component_classes(merged),
        "modules": {name: sha256(SRC / name) for name in MODULES},
        "stage": {name: sha256(SRC / name) for name in STAGE_MODULES},
        "realmap": {
            "page": sha256(GEO_PAGE),
            "renderer": sha256(GEO_JS),
            "stage_css": sha256(SRC / "cosmos.css"),
            "map_template": sha256(MAP_TEMPLATE),
        },
        "globe": {
            "page": sha256(GLOBE_PAGE),
            "renderer": sha256(GLOBE_JS),
            "stage_css": sha256(GLOBE_CSS),
            "three_bundle": sha256(THREE_BUNDLE),
            "geo_cache": sha256(SRC / "globe" / "geo-cache.js"),
            "texture_cache": sha256(SRC / "globe" / "texture-cache.js"),
            "asset_manifest": sha256(ASSET_MANIFEST),
        },
        "presets": runtime_presets(runtime),
        "custom_elements": defined_elements(elements),
        "contrast": round(ratio, 2) if ratio is not None else None,
    }


def describe(key: str, actual, expected) -> str:
    if isinstance(actual, dict) and isinstance(expected, dict):
        changed = sorted(k for k in set(actual) | set(expected) if actual.get(k) != expected.get(k))
        return f"{key}: {len(changed)} changed key(s) -> {', '.join(changed[:6])}"
    if isinstance(actual, list) and isinstance(expected, list):
        added = sorted(set(actual) - set(expected))
        removed = sorted(set(expected) - set(actual))
        return f"{key}: +{added[:6]} -{removed[:6]}"
    return f"{key}: expected {expected!r}, got {actual!r}"


def compare_snapshot(actual: dict, expected: dict) -> list[str]:
    problems = []
    for key in ("schema", "version", "tokens", "components", "modules", "stage",
                "realmap", "globe", "presets", "custom_elements"):
        if actual.get(key) != expected.get(key):
            problems.append(describe(key, actual.get(key), expected.get(key)))
    a, e = actual.get("contrast"), expected.get("contrast")
    if a is None or e is None or a < e - 0.005:
        problems.append(f"contrast regressed: expected >= {e}, got {a}")
    return problems


def run_checks(compare: bool) -> tuple[list[tuple[str, bool, str]], dict, float | None]:
    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, bool(ok), detail))

    version = read(VERSION_FILE).strip()
    tokens = read(TOKENS)
    module_sources = {name: read(SRC / name) for name in MODULES}
    merged = "\n".join(module_sources.values())
    bundle = read(BUNDLE)
    runtime = read(RUNTIME)
    elements = read(ELEMENTS)
    page = read(PAGE)
    wc_page = read(WC_PAGE)
    token_data = load_json(TOKENS_JSON)

    for rel in REQUIRED_FILES:
        check("file exists: " + rel, (ROOT / rel).is_file())
    for name in MODULES:
        check("module exists: src/" + name, (SRC / name).is_file())

    missing_tokens = [t for t in REQUIRED_TOKENS if not re.search(r"--" + re.escape(t) + r"\s*:", tokens)]
    check(f"tokens.css defines all {len(REQUIRED_TOKENS)} required tokens",
          not missing_tokens, "missing: " + ", ".join(missing_tokens) if missing_tokens else "")

    missing_components = [c for c in REQUIRED_COMPONENTS if not re.search(r"\." + re.escape(c) + r"\b", merged)]
    check(f"component modules define all {len(REQUIRED_COMPONENTS)} components",
          not missing_components, "missing: " + ", ".join(missing_components) if missing_components else "")

    undemoed = [c for c in REQUIRED_COMPONENTS if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', page)]
    check("index.html demonstrates every component", not undemoed,
          "missing: " + ", ".join(undemoed) if undemoed else "")

    for name in MODULES:
        check("index.html links src/" + name, f'src/{name}"' in page)
    check("index.html links src/tokens.css first",
          page.find('src/tokens.css"') != -1 and page.find('src/tokens.css"') < page.find('src/base.css"'))

    imports = re.findall(r'@import\s+url\("([^"]+)"\)', bundle)
    check("components.css bundle imports every module in order", imports == list(MODULES),
          "imports: " + ", ".join(imports))

    for name, source in module_sources.items():
        check("SPDX header in src/" + name, "SPDX-License-Identifier: MIT" in source)

    for name, source in module_sources.items():
        check("balanced braces in src/" + name,
              source.count("{") == source.count("}"),
              f"{source.count('{')} open / {source.count('}')} close")

    preset_hexes = set(FALLBACK_PRESET_HEXES)
    if token_data and isinstance(token_data.get("presets"), dict):
        preset_hexes |= set(token_data["presets"].values())
    layer = (merged + "\n" + bundle + "\n" + elements + "\n"
             + read(ROOT / "react" / "src" / "index.js") + "\n"
             + read(ROOT / "docs" / "motion-stage.html")).lower()
    hardcoded = sorted(h for h in preset_hexes if h in layer)
    check("component layer and shadow DOM are palette-agnostic", not hardcoded,
          "hardcoded: " + ", ".join(hardcoded) if hardcoded else "")

    check("runtime keeps --lf-primary and --lf-primary-rgb in sync",
          '"--lf-primary"' in runtime and '"--lf-primary-rgb"' in runtime)
    check("runtime exposes glow, density and motion controls",
          all(k in runtime for k in ("--lf-glow", "--lf-density", "lf-motion-off")))
    check("reduced-motion media query present", "prefers-reduced-motion: reduce" in module_sources["motion.css"])
    check("motion-off fallback present in CSS, runtime and shadow DOM",
          ".lf-motion-off" in module_sources["motion.css"]
          and "lf-motion-off" in runtime
          and "data-lf-motion" in elements)
    check("focus-visible styles present", ":focus-visible" in merged)

    bg, text = css_hex(tokens, "lf-bg"), css_hex(tokens, "lf-text")
    ratio = contrast(text, bg) if bg and text else None
    check("text/background contrast", ratio is not None and ratio >= 4.5,
          f"{ratio:.2f}:1 (min 4.5)" if ratio is not None else "unresolved color tokens")

    check("src/tokens.json is valid JSON", token_data is not None)
    if token_data:
        check("tokens.json version matches VERSION", token_data.get("version") == version,
              f"VERSION={version}, json={token_data.get('version')}")
        tmap = token_map(tokens)
        mismatched = [k for k, t in PALETTE_TO_TOKEN.items()
                      if token_data.get("palette", {}).get(k) != tmap.get("--" + t)]
        check("tokens.json palette matches tokens.css", not mismatched,
              "mismatch: " + ", ".join(mismatched) if mismatched else "")
        check("tokens.json presets match aurora.js",
              token_data.get("presets") == runtime_presets(runtime))
        check("preset hexes available to the palette-agnostic check",
              sorted(token_data.get("presets", {}).values()) == sorted(FALLBACK_PRESET_HEXES))

    defined = defined_elements(elements)
    check("elements.js defines all 6 custom elements", defined == sorted(CUSTOM_ELEMENTS),
          "defined: " + ", ".join(defined))
    demoed_elements = [t for t in CUSTOM_ELEMENTS if "<" + t in wc_page]
    check("webcomponents.html demonstrates every custom element",
          len(demoed_elements) == len(CUSTOM_ELEMENTS),
          "used: " + ", ".join(demoed_elements))
    check("webcomponents.html loads elements.js and tokens.css",
          "src/elements.js" in wc_page and "src/tokens.css" in wc_page)
    check("custom elements use shadow DOM", "attachShadow" in elements)

    smoke = read(ROOT / "tests" / "browser-smoke.html")
    check("browser smoke page exercises the @import bundle", "../src/components.css" in smoke)
    for rel in ("docs/preview.png", "docs/preview.gif"):
        asset = ROOT / rel
        check(rel + " is a real render, not a placeholder",
              asset.is_file() and asset.stat().st_size > 20000,
              f"{asset.stat().st_size:,} bytes" if asset.is_file() else "missing")

    react_pkg = load_json(ROOT / "react" / "package.json")
    check("react package version matches VERSION and declares React peer",
          bool(react_pkg) and react_pkg.get("version") == version
          and "react" in (react_pkg.get("peerDependencies") or {}),
          f"VERSION={version}" if react_pkg else "invalid react/package.json")
    check("react demo is a generated SSR artifact",
          "GENERATED by react/scripts/build-demo.mjs" in read(ROOT / "react" / "demo.html"))
    check("React SSR test asserts CSS class parity",
          "every lf-* class emitted by React" in read(ROOT / "react" / "tests" / "ssr.test.mjs"))
    for key in STAGE_GIFS:
        rel = "docs/stages/" + key + ".gif"
        asset = ROOT / rel
        check(rel + " is a real component animation",
              asset.is_file() and asset.stat().st_size > 10000,
              f"{asset.stat().st_size:,} bytes" if asset.is_file() else "missing")
    baseline = ROOT / "tests" / "pixel-baseline.png"
    check("pixel regression baseline is present",
          baseline.is_file() and baseline.stat().st_size > 20000,
          f"{baseline.stat().st_size:,} bytes" if baseline.is_file() else "missing")

    geo_page = read(GEO_PAGE)
    geo_js = read(GEO_JS)
    stage_css = read(SRC / "cosmos.css")
    map_template = read(MAP_TEMPLATE)

    page_scripts = re.findall(r'<script[^>]*src="([^"]+)"', geo_page)
    template_scripts = re.findall(r'<script[^>]*src="([^"]+)"', map_template)
    tmap_urls = [u for u in page_scripts if "map.qq.com/api/gljs" in u]

    check("real-map page loads the official GL JS SDK after the proxy config",
          len(tmap_urls) == 1 and "_TMapSecurityConfig" in geo_page
          and geo_page.index("_TMapSecurityConfig") < geo_page.index("map.qq.com/api/gljs"))
    check("real-map page keeps both WorkBuddy runtime placeholders verbatim",
          "__WB_HTTP_PORT__" in geo_page and "__WB_TMAP_SECRET__" in geo_page)
    check("real-map page ships no usable API key",
          bool(page_scripts) and all("key=" not in u for u in page_scripts)
          and "mapStyleId" not in geo_page and "TMap.setConfig" not in geo_page)
    check("real-map page declares the official base-map boundary",
          all(k in geo_page for k in ("腾讯地图 GL JS", "官方底图",
                                     "不自行绘制任何边界", "docs/map-compliant.html")))
    check("real-map page has an explicit degraded, non-map state",
          "lf-geo-status" in geo_page and "hidden" in geo_page
          and "不是地图" in geo_page and "lf-geo-degraded" in geo_js)
    check("official map container has a fixed height",
          "height: 100vh" in stage_css or "height:100vh" in stage_css)
    check("real-map renderer uses official TMap layer classes only",
          all(k in geo_js for k in ("new TMap.Map", "TMap.MultiPolyline",
                                    "TMap.MultiMarker", "TMap.MultiLabel",
                                    "TMap.PolylineStyle", "TMap.MarkerStyle",
                                    "TMap.LabelStyle", "TMap.LatLng"))
          and not any(k in geo_js for k in ("THREE.", "WebGLRenderer", "LUMEN_SPHERE",
                                            "geo-land", "fetch(")))
    check("real geographic arcs use the official geodesic option",
          "enableGeodesic: true" in geo_js and "setStyles" in geo_js)
    check("real-map renderer has motion-off and token-driven palette paths",
          all(k in geo_js for k in ("motionOff", "readPalette",
                                    "prefers-reduced-motion", "MutationObserver")))
    check("real-map stage CSS is palette-agnostic and carries an SPDX header",
          "SPDX-License-Identifier: MIT" in stage_css
          and not any(h in stage_css.lower() for h in preset_hexes))

    hubs = re.findall(r'\{ id: "[a-z]+",\s+name:', geo_js)
    links_block = re.search(r"var LINKS = \[(.*?)\];", geo_js, re.S)
    pairs = re.findall(r"\[(\d+),\s*(\d+)\]", links_block.group(1)) if links_block else []
    max_idx = max((max(int(a), int(b)) for a, b in pairs), default=-1)
    check("real-map hub and route counts are internally consistent",
          len(hubs) == 12 and len(pairs) == 16 and len(set(pairs)) == 16
          and max_idx < len(hubs), f"hubs={len(hubs)} routes={len(pairs)} max={max_idx}")
    check("real-map page states the real route count", "16 条大圆航线" in geo_page)

    check("compliant map template uses the default proxy and zero key",
          "_TMapSecurityConfig" in map_template
          and "__WB_HTTP_PORT__" in map_template
          and "__WB_TMAP_SECRET__" in map_template
          and any("map.qq.com/api/gljs" in u for u in template_scripts)
          and all("key=" not in u for u in template_scripts)
          and "mapStyleId" not in map_template and "TMap.setConfig" not in map_template)
    globe_page = read(GLOBE_PAGE)
    globe_js = read(GLOBE_JS)
    globe_css = read(GLOBE_CSS)
    shipped = (geo_page + geo_js + stage_css + map_template +
               globe_page + globe_js + globe_css).lower()
    check("no prohibited overseas map source is referenced",
          not any(host in shipped for host in BANNED_MAP_SOURCES))
    check("no derived geographic dataset or sphere generator remains",
          not (SRC / "sphere-mask.js").exists()
          and not (ROOT / "scripts" / "build_sphere.py").exists()
          and not (SRC / "geo-land.js").exists()
          and "Natural Earth" not in shipped)
    for rel in ("docs/cosmos.png", "docs/cosmos.gif"):
        asset = ROOT / rel
        check(rel + " is a real browser render",
              asset.is_file() and asset.stat().st_size > 20000,
              f"{asset.stat().st_size:,} bytes" if asset.is_file() else "missing")

    vendor_readme = read(VENDOR_README)
    upstream_license = read(VENDOR_LICENSE)
    three_license = read(THREE_LICENSE)
    manifest = load_json(ASSET_MANIFEST)
    cache_meta = load_json(CACHE_META)
    geo_cache_src = read(SRC / "globe" / "geo-cache.js")
    tex_cache_src = read(SRC / "globe" / "texture-cache.js")
    globe_scripts = re.findall(r'<script[^>]*src="([^"]+)"', globe_page)

    check("globe page loads three.js, both baked caches, renderer and runtime in order",
          [u.rsplit("/", 1)[-1] for u in globe_scripts[:5]] ==
          ["three.global.js", "geo-cache.js", "texture-cache.js", "globe.js", "aurora.js"],
          ", ".join(u.rsplit("/", 1)[-1] for u in globe_scripts[:5]))
    check("globe page declares decorative outlines and the official base-map boundary",
          all(k in globe_page for k in ("连续线条", "不构成任何边界或行政归属认定",
                                        "腾讯地图 GL JS 官方底图",
                                        "docs/map-compliant.html", "cosmos.html")))
    check("upstream license, NOTICE and third-party notices ship verbatim",
          "Summer Platform Restriction License 1.1" in upstream_license
          and "LicenseRef-Summer-Platform-Restriction-1.1" in upstream_license
          and (VENDOR / "licenses" / "NOTICE.txt").is_file()
          and (VENDOR / "licenses" / "THIRD_PARTY_NOTICES.md").is_file()
          and (VENDOR / "licenses" / "third-party" / "three-MIT.txt").is_file())
    for label, text in (("vendor README", vendor_readme),
                        ("baked geometry", geo_cache_src),
                        ("baked textures", tex_cache_src),
                        ("globe renderer", globe_js)):
        check(f"upstream attribution retained in {label}",
              all(k in text for k in ("宋夏天Dazzle", "送你整个夏天",
                                      "LicenseRef-Summer-Platform-Restriction-1.1")))
    check("three.js MIT license ships with the bundled runtime",
          "MIT" in three_license and THREE_BUNDLE.stat().st_size > 500000,
          f"{THREE_BUNDLE.stat().st_size:,} bytes")

    asset_entries = (manifest or {}).get("assets", {})
    manifest_ok = bool(asset_entries)
    for rel_path, entry in asset_entries.items():
        asset_file = VENDOR / rel_path
        if (not asset_file.is_file() or sha256(asset_file) != entry.get("sha256")
                or asset_file.stat().st_size != entry.get("bytes")):
            manifest_ok = False
            break
    check("vendor manifest matches every shipped asset hash", manifest_ok,
          f"{len(asset_entries)} assets")

    payload_match = re.search(r"window\.LUMEN_GEO_CACHE\s*=\s*(\{.*\});",
                              geo_cache_src, re.S)
    payload = json.loads(payload_match.group(1)) if payload_match else {}
    meta_ok = bool(cache_meta and payload)
    if meta_ok:
        for section in ("outlines", "hologram"):
            part = payload.get(section, {})
            meta_ok = meta_ok and part.get("gzipSha256") == cache_meta[section]["gzipSha256"]
            meta_ok = meta_ok and part.get("rawSha256") == cache_meta[section]["sha256"]
            meta_ok = meta_ok and part.get("rawBytes") == cache_meta[section]["bytes"]
    check("baked geometry payload matches the upstream hash lock", meta_ok,
          f"vertices={cache_meta['outlines']['vertices']}" if cache_meta else "missing meta")
    check("globe renderer consumes baked caches and official three.js API only",
          all(k in globe_js for k in ("LUMEN_GEO_CACHE", "LUMEN_GLOBE_TEXTURES",
                                      "DecompressionStream", "T.DataTexture",
                                      "T.SphereGeometry", "T.TubeGeometry",
                                      "CatmullRomCurve3", "T.ShaderMaterial"))
          and "geo-land" not in globe_js and "fetch(" not in globe_js)
    check("globe renderer has motion-off, token palette and reduced-motion paths",
          all(k in globe_js for k in ("motionOff", "readPalette", "MutationObserver",
                                      "prefers-reduced-motion", "--lf-primary-rgb",
                                      "LUMEN_GLOBE_PHASE")))
    check("globe stage CSS is palette-agnostic and carries an SPDX header",
          "SPDX-License-Identifier: MIT" in globe_css
          and not any(h in globe_css.lower() for h in preset_hexes))

    hubs_n = len(re.findall(r'\{ name: "[^"]+", lon:', globe_js))
    links_match = re.search(r"var LINKS = \[(.*?)\];", globe_js, re.S)
    links_n = len(re.findall(r"\[\d+,\s*\d+\]", links_match.group(1))) if links_match else 0
    check("globe hub, route and geometry counts are internally consistent",
          hubs_n == 12 and links_n == 16
          and ">12</strong>" in globe_page and ">16</strong>" in globe_page
          and "291,142" in globe_page and "3072 × 1536" in globe_page
          and cache_meta["outlines"]["vertices"] == 291142,
          f"hubs={hubs_n} routes={links_n} vertices={cache_meta['outlines']['vertices']}")

    restricted = VENDOR / "geography" / "restricted"
    quarantine_note = restricted / "RIGHTS-UNRESOLVED.md"
    runtime_refs = globe_page + globe_js + page + wc_page + geo_page
    no_runtime_refs = all(name not in runtime_refs for name in
                         ("china.json", "zhejiang.json", "south-sea-context.json",
                          "restricted/world.json"))
    if restricted.is_dir():
        # Local working copy: the quarantine must stay intact.
        quarantine_ok = (quarantine_note.is_file()
                         and "reuse-rights-unresolved" in quarantine_note.read_text(encoding="utf-8")
                         and no_runtime_refs)
        detail = "quarantined locally, excluded from git"
    else:
        # Published clone: the directory must be absent altogether.
        quarantine_ok = no_runtime_refs
        detail = "not shipped (public release)"
    check("restricted administrative GeoJSON is quarantined or absent for release",
          quarantine_ok, detail)
    check("restricted administrative GeoJSON is excluded from the published repo",
          "geography/restricted/" in read(ROOT / ".gitignore"))
    for rel in ("docs/globe.png", "docs/globe.gif"):
        asset = ROOT / rel
        check(rel + " is a real WebGL browser render",
              asset.is_file() and asset.stat().st_size > 100000,
              f"{asset.stat().st_size:,} bytes" if asset.is_file() else "missing")

    for rel in VERSIONED_FILES:
        check(f"version {version} present in {rel}", version in read(ROOT / rel))

    snapshot = build_snapshot(version, merged, tokens, runtime, elements, ratio)
    if compare:
        saved = load_json(SNAPSHOT)
        check("visual regression snapshot exists", SNAPSHOT.is_file())
        if saved is not None:
            problems = compare_snapshot(snapshot, saved)
            check("visual state matches committed snapshot", not problems,
                  "; ".join(problems) if problems else "")
        else:
            check("visual regression snapshot is valid JSON", False, "run --snapshot to regenerate")

    return results, snapshot, ratio


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the Lumen Frame visual contract")
    parser.add_argument("--strict", action="store_true", help="exit non-zero on any failure")
    parser.add_argument("--snapshot", action="store_true", help="accept and write the current visual state")
    args = parser.parse_args()

    if args.strict and args.snapshot:
        print("--strict and --snapshot cannot be combined", file=sys.stderr)
        return 2

    results, snapshot, _ = run_checks(compare=args.strict)
    print("Lumen Frame / visual contract")
    print("-" * 72)
    for name, ok, detail in results:
        line = "  [PASS] " + name if ok else "  [FAIL] " + name
        if detail:
            line += "  -  " + detail
        print(line)
    passed = sum(1 for _, ok, _ in results if ok)
    failed = len(results) - passed
    print("-" * 72)
    print(f"Result: {passed} passed, {failed} failed")

    if args.snapshot:
        if failed:
            print("Snapshot NOT written: fix the failed checks first.", file=sys.stderr)
            return 1
        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                            encoding="utf-8")
        print(f"Snapshot written: {SNAPSHOT.relative_to(ROOT).as_posix()}")
        return 0

    if args.strict and failed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
