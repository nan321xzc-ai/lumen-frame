#!/usr/bin/env python3
"""Bake the borrowed earth geometry caches into an offline JS payload.

This reproduces the reference project's "build-time pre-bake + hash lock + --check"
method on our own terms: the .gz files stay byte-identical to the upstream cache,
and every derived artifact records the source hashes so a stale payload is a hard
failure instead of a silent visual drift.

    python scripts/build_geo_cache.py            # write src/globe/geo-cache.js
    python scripts/build_geo_cache.py --check   # verify, never write (CI gate)

Source data: vendor/three-scope-map/geography/ (see that directory's README.md).
Generated JS: SPDX-License-Identifier: MIT for our wrapper; upstream assets keep
their own licenses recorded in vendor/three-scope-map/licenses/.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEO = ROOT / "vendor" / "three-scope-map" / "geography"
META = GEO / "earth-geography-cache.json"
LICENSES = ROOT / "vendor" / "three-scope-map" / "licenses"
VENDOR = ROOT / "vendor" / "three-scope-map"
OUTPUT = ROOT / "src" / "globe" / "geo-cache.js"
TEX_OUTPUT = ROOT / "src" / "globe" / "texture-cache.js"
MANIFEST = LICENSES / "asset-manifest.json"

# Textures are inlined as data URIs: WebGL refuses local images loaded from
# file:// (tainted canvas), so a plain <img src="...jpg"> would break the
# double-click offline experience. Data URIs are same-origin by definition.
TEXTURES = (
    ("earth-day.jpg", "day", "image/jpeg"),
    ("earth-normal.jpg", "normal", "image/jpeg"),
    ("earth-specular.jpg", "specular", "image/jpeg"),
    ("earth-lights.png", "lights", "image/png"),
    ("earth-clouds.jpg", "clouds", "image/jpeg"),
    ("earth-china-glass-edges.png", "chinaEdges", "image/png"),
    ("earth-china-inner-glow.png", "chinaGlow", "image/png"),
)

# Files that are part of the shipped visual stage. Restricted geography is
# deliberately excluded: it is quarantined, never loaded by the renderer.
SHIPPED = (
    "textures/earth-day.jpg",
    "textures/earth-normal.jpg",
    "textures/earth-specular.jpg",
    "textures/earth-lights.png",
    "textures/earth-clouds.jpg",
    "textures/earth-china-glass-edges.png",
    "textures/earth-china-inner-glow.png",
    "geography/world-outlines.f32.gz",
    "geography/hologram-mask.rgba.gz",
    "geography/earth-geography-cache.json",
    "geography/world.earth-render.json",
    "licenses/Summer-Platform-Restriction-1.1.txt",
    "licenses/NOTICE.txt",
    "licenses/THIRD_PARTY_NOTICES.md",
    "licenses/asset-sources.json",
    "licenses/third-party/three-MIT.txt",
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def bake_blob(path: Path, meta: dict, gz_key: str, raw_key: str) -> dict:
    packed = path.read_bytes()
    raw = gzip.decompress(packed)
    expected_gz = meta[gz_key]["gzipSha256"]
    expected_raw = meta[gz_key][raw_key]
    if sha256(packed) != expected_gz:
        raise SystemExit(f"FATAL: {path.name} gzip sha256 mismatch (stale/corrupt)")
    if sha256(raw) != expected_raw:
        raise SystemExit(f"FATAL: {path.name} decompressed sha256 mismatch")
    if len(raw) != meta[gz_key]["bytes"]:
        raise SystemExit(f"FATAL: {path.name} byte length mismatch")
    return {
        "data": base64.b64encode(packed).decode("ascii"),
        "gzipSha256": expected_gz,
        "rawSha256": expected_raw,
        "rawBytes": len(raw),
        "gzipBytes": len(packed),
    }


def build_payload(meta: dict) -> dict:
    outlines = bake_blob(GEO / "world-outlines.f32.gz", meta, "outlines", "sha256")
    hologram = bake_blob(GEO / "hologram-mask.rgba.gz", meta, "hologram", "sha256")
    return {
        "schema": "lumen-frame/geo-cache@1",
        "source": "vendor/three-scope-map/geography/*.gz (byte-identical upstream cache)",
        "outlines": dict(outlines, radius=meta["outlines"]["radius"],
                         vertices=meta["outlines"]["vertices"]),
        "hologram": dict(hologram, width=meta["hologram"]["width"],
                         height=meta["hologram"]["height"]),
    }


def render_js(payload: dict) -> bytes:
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    header = (
        "/* SPDX-License-Identifier: MIT\n"
        " * Lumen Frame / GENERATED FILE - do not edit by hand.\n"
        " * Built by scripts/build_geo_cache.py from the byte-identical upstream\n"
        " * caches in vendor/three-scope-map/geography/. Re-run that script after\n"
        " * any source change; `--check` fails on a stale payload.\n"
        " *\n"
        " * UPSTREAM ATTRIBUTION (retained per license section 3)\n"
        " * Work: Three Scope Map 3.0.0 / earth geography cache\n"
        " * Copyright (c) 2026 宋夏天Dazzle\n"
        " * 作者全平台ID：宋夏天Dazzle；公众号：送你整个夏天\n"
        " * License: LicenseRef-Summer-Platform-Restriction-1.1\n"
        " * Source: https://github.com/songsummer920-dazzle/three-scope-map-skill\n"
        " * Modification: gzip bytes re-encoded to base64 for offline loading;\n"
        " *               decompressed geometry is byte-identical to upstream.\n"
        " * Full license and third-party notices: vendor/three-scope-map/licenses/\n"
        " *\n"
        " * The satellite/day/normal/specular/lights textures come from\n"
        " * mrdoob/three.js r176 examples (MIT), not from the restricted work.\n"
        " * Data is gzip-compressed; the renderer inflates it with\n"
        " * DecompressionStream('gzip') so file:// works with no network.\n"
        " */\n"
    )
    return (header + "window.LUMEN_GEO_CACHE = " + body + ";\n").encode("utf-8")


def render_texture_js() -> bytes:
    header = (
        "/* SPDX-License-Identifier: MIT\n"
        " * Lumen Frame / GENERATED FILE - do not edit by hand.\n"
        " * Built by scripts/build_geo_cache.py. Data URIs keep WebGL textures\n"
        " * same-origin so globe.html works from file:// with zero network.\n"
        " *\n"
        " * day / normal / specular / lights are byte-identical to\n"
        " * mrdoob/three.js r176 examples/textures/planets/ (MIT).\n"
        " * clouds / chinaEdges / chinaGlow are Three Scope Map 3.0.0 assets:\n"
        " * Copyright (c) 2026 宋夏天Dazzle\n"
        " * 作者全平台ID：宋夏天Dazzle；公众号：送你整个夏天\n"
        " * LicenseRef-Summer-Platform-Restriction-1.1\n"
        " * https://github.com/songsummer920-dazzle/three-scope-map-skill\n"
        " */\n"
    )
    entries = []
    for filename, key, mime in TEXTURES:
        raw = (VENDOR / "textures" / filename).read_bytes()
        entries.append('"' + key + '": "data:' + mime + ';base64,'
                       + base64.b64encode(raw).decode("ascii") + '"')
    body = "window.LUMEN_GLOBE_TEXTURES = {\n  " + ",\n  ".join(entries) + "\n};\n"
    return (header + body).encode("utf-8")


def build_manifest() -> dict:
    entries = {}
    for rel in SHIPPED:
        path = VENDOR / rel
        if not path.is_file():
            raise SystemExit(f"FATAL: required vendor asset missing: {rel}")
        entries[rel] = {"bytes": path.stat().st_size,
                        "sha256": sha256(path.read_bytes())}
    return {"schema": "lumen-frame/vendor-manifest@1", "assets": entries}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true",
                        help="verify generated payload and manifest, never write")
    args = parser.parse_args()

    meta = json.loads(META.read_text(encoding="utf-8"))
    payload = build_payload(meta)          # fails hard on hash mismatch
    expected_js = render_js(payload)
    expected_tex = render_texture_js()
    expected_manifest = json.dumps(build_manifest(), ensure_ascii=False,
                                   indent=2, sort_keys=True) + "\n"
    artifacts = ((OUTPUT, expected_js), (TEX_OUTPUT, expected_tex),
                 (MANIFEST, expected_manifest.encode("utf-8")))

    if args.check:
        problems = []
        for path, expected in artifacts:
            if not path.is_file():
                problems.append(f"missing {path.relative_to(ROOT)}")
            elif path.read_bytes() != expected:
                problems.append(f"stale {path.relative_to(ROOT)}")
        for problem in problems:
            print("[FAIL]", problem)
        if problems:
            print("geo cache: FAILED - run python scripts/build_geo_cache.py")
            return 1
        print("geo cache: OK - geometry, textures and manifest match source hashes")
        return 0

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    for path, expected in artifacts:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(expected)
        print(f"baked: {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")
    print("outlines vertices:", payload["outlines"]["vertices"],
          "| hologram:", f'{payload["hologram"]["width"]}x{payload["hologram"]["height"]}',
          "| textures:", len(TEXTURES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
