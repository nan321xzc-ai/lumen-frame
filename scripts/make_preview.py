#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate README preview assets from a real headless browser.

Each frame is a temporary copy of a shipped page with a negative
animation-delay injected, so the animation phase is reproducible. No pixel is
drawn or faked: every frame is rendered by the local Chrome/Edge from the
project's own CSS.

The shipped real-map page keeps its WorkBuddy proxy placeholders verbatim and
never contains a usable key. --tmap-port / --tmap-secret are optional runtime
values applied ONLY to temporary preview copies so a local render can show the
official base map; no credential is stored in this script or in any shipped
file. Without them, cosmos previews show the offline degradation state.

Usage:
    python scripts/make_preview.py                  # overview PNG/GIF + 6 component GIFs + cosmos
    python scripts/make_preview.py --stages-only   # only the 6 component GIFs
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
STAGE = ROOT / "docs" / "motion-stage.html"
COSMOS = ROOT / "cosmos.html"
GLOBE = ROOT / "globe.html"
OUT = ROOT / "docs"
STAGE_KEYS = ("scan", "sweep", "hud", "pulse", "meter", "chart")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from browser_smoke import find_chrome  # noqa: E402


def render(chrome: Path, tmp: Path, tag: str, phase: float,
           width: int, height: int, destination: Path,
           source: Path = PAGE, base_dir: Path = ROOT, extra_head: str = "",
           proxy: tuple[str, str] | None = None, wait: int = 0,
           webgl: bool = False) -> None:
    text = source.read_text(encoding="utf-8")
    base = '<base href="' + base_dir.as_uri() + '/">'
    phase_css = ("<style>*,*::before,*::after{animation-delay:-" +
                 f"{phase:.2f}" + "s !important}</style>")
    html = text.replace("<head>", "<head>\n" + base + "\n" + extra_head, 1)
    html = html.replace("</head>", phase_css + "</head>", 1)
    if proxy:
        html = (html.replace("__WB_HTTP_PORT__", proxy[0])
                    .replace("__WB_TMAP_SECRET__", proxy[1]))
    page = tmp / (tag + ".html")
    page.write_text(html, encoding="utf-8")

    command = [
        str(chrome),
        "--headless=new",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--user-data-dir={tmp / ('profile-' + tag)}",
        f"--window-size={width},{height}",
        "--screenshot=" + str(destination),
    ]
    if webgl:
        # Software WebGL for the real three.js globe; no GPU needed.
        command += ["--use-gl=angle", "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader", "--disable-dev-shm-usage"]
    else:
        command.append("--disable-gpu")
    command.append(page.as_uri())
    if wait:
        command.append(f"--virtual-time-budget={wait}")
    proc = subprocess.run(command, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=90)
    if not destination.is_file():
        raise RuntimeError(f"frame {tag} not rendered: {proc.stderr.strip()[:300]}")


def save_gif(image_module, frames, path: Path, duration: int, colors: int) -> None:
    palette = frames[0].quantize(colors=colors, method=image_module.Quantize.FASTOCTREE)
    indexed = [frame.quantize(palette=palette, dither=image_module.Dither.FLOYDSTEINBERG)
               for frame in frames]
    indexed[0].save(path, save_all=True, append_images=indexed[1:],
                    duration=duration, loop=0, optimize=True, disposal=2)


def build_overview(chrome: Path, tmp: Path, image_module, frames_count: int, step: float) -> None:
    cover_raw = tmp / "overview-cover.png"
    render(chrome, tmp, "overview-cover", 0.0, 1280, 800, cover_raw)
    image_module.open(cover_raw).convert("RGB").save(OUT / "preview.png", optimize=True)
    print("rendered: docs/preview.png")

    frames = []
    for i in range(frames_count):
        raw = tmp / f"overview-{i:02d}.png"
        render(chrome, tmp, f"overview-{i:02d}", i * step, 960, 600, raw)
        frames.append(image_module.open(raw).convert("RGB"))
    save_gif(image_module, frames, OUT / "preview.gif", 120, 128)
    print(f"rendered: docs/preview.gif ({frames_count} frames)")


def build_stages(chrome: Path, tmp: Path, image_module,
                 frames_count: int, step: float) -> None:
    target = OUT / "stages"
    target.mkdir(exist_ok=True)
    for key in STAGE_KEYS:
        frames = []
        for i in range(frames_count):
            tag = f"stage-{key}-{i:02d}"
            raw = tmp / (tag + ".png")
            head = "<script>window.LF_STAGE=" + json.dumps({"c": key, "phase": i * step}) + ";</script>"
            render(chrome, tmp, tag, i * step, 560, 320, raw,
                   source=STAGE, base_dir=ROOT / "docs", extra_head=head)
            frames.append(image_module.open(raw).convert("RGB"))
        path = target / (key + ".gif")
        save_gif(image_module, frames, path, 150, 96)
        print(f"rendered: docs/stages/{key}.gif ({frames_count} frames, {path.stat().st_size:,} bytes)")


def build_cosmos(chrome: Path, tmp: Path, image_module,
                 frames_count: int, step: float,
                 proxy: tuple[str, str] | None = None) -> None:
    cover_raw = tmp / "cosmos-cover.png"
    render(chrome, tmp, "cosmos-cover", 0.9, 1440, 900, cover_raw,
           source=COSMOS, base_dir=ROOT,
           extra_head="<script>window.LUMEN_GEO_PHASE=0.9;</script>",
           proxy=proxy, wait=2500)
    image_module.open(cover_raw).convert("RGB").save(OUT / "cosmos.png", optimize=True)
    print("rendered: docs/cosmos.png")

    frames = []
    for i in range(frames_count):
        phase = i * step
        tag = f"cosmos-{i:02d}"
        raw = tmp / (tag + ".png")
        head = "<script>window.LUMEN_GEO_PHASE=" + f"{phase:.3f}" + ";</script>"
        render(chrome, tmp, tag, phase, 1200, 750, raw,
               source=COSMOS, base_dir=ROOT, extra_head=head, proxy=proxy, wait=2500)
        frame = image_module.open(raw).convert("RGB")
        frames.append(frame.resize((960, 600), image_module.LANCZOS))
    path = OUT / "cosmos.gif"
    save_gif(image_module, frames, path, 140, 128)
    print(f"rendered: docs/cosmos.gif ({frames_count} frames, {path.stat().st_size:,} bytes)")


def build_globe(chrome: Path, tmp: Path, image_module,
                frames_count: int, step: float) -> None:
    """Render the real three.js globe with software WebGL (swiftshader)."""
    cover_raw = tmp / "globe-cover.png"
    render(chrome, tmp, "globe-cover", 0.9, 1440, 900, cover_raw,
           source=GLOBE, base_dir=ROOT,
           extra_head="<script>window.LUMEN_GLOBE_PHASE=0.9;</script>",
           wait=9000, webgl=True)
    image_module.open(cover_raw).convert("RGB").save(OUT / "globe.png", optimize=True)
    print("rendered: docs/globe.png")

    frames = []
    for i in range(frames_count):
        phase = i * step
        tag = f"globe-{i:02d}"
        raw = tmp / (tag + ".png")
        head = "<script>window.LUMEN_GLOBE_PHASE=" + f"{phase:.3f}" + ";</script>"
        render(chrome, tmp, tag, phase, 1200, 750, raw,
               source=GLOBE, base_dir=ROOT, extra_head=head,
               wait=9000, webgl=True)
        frame = image_module.open(raw).convert("RGB")
        frames.append(frame.resize((960, 600), image_module.LANCZOS))
    path = OUT / "globe.gif"
    save_gif(image_module, frames, path, 140, 128)
    print(f"rendered: docs/globe.gif ({frames_count} frames, {path.stat().st_size:,} bytes)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Lumen Frame preview assets")
    parser.add_argument("--frames", type=int, default=12, help="overview GIF frame count")
    parser.add_argument("--step", type=float, default=0.3, help="seconds of phase per overview frame")
    parser.add_argument("--stage-frames", type=int, default=8, help="frames per component GIF")
    parser.add_argument("--stage-step", type=float, default=0.26, help="seconds of phase per component frame")
    parser.add_argument("--only", choices=("all", "overview", "stages", "cosmos", "globe"),
                        default="all", help="which assets to render")
    parser.add_argument("--stages-only", action="store_true", help="alias for --only stages")
    parser.add_argument("--cosmos-frames", type=int, default=12, help="cosmos GIF frames")
    parser.add_argument("--cosmos-step", type=float, default=0.42, help="phase seconds per cosmos frame")
    parser.add_argument("--globe-frames", type=int, default=12, help="globe GIF frames")
    parser.add_argument("--globe-step", type=float, default=0.38, help="phase seconds per globe frame")
    parser.add_argument("--tmap-port", default=None, help="local proxy port for real base-map previews")
    parser.add_argument("--tmap-secret", default=None, help="local proxy path token for real base-map previews")
    parser.add_argument("--chrome", help="path to a Chrome/Edge executable")
    args = parser.parse_args()
    proxy = (args.tmap_port, args.tmap_secret) if args.tmap_port and args.tmap_secret else None
    if args.stages_only:
        args.only = "stages"

    chrome = find_chrome(args.chrome)
    if chrome is None:
        print("No local Chrome/Edge found. Pass --chrome <path>.", file=sys.stderr)
        return 2
    try:
        from PIL import Image
    except ImportError:
        print("Pillow is required: pip install Pillow", file=sys.stderr)
        return 2
    if not STAGE.is_file():
        print(f"motion stage missing: {STAGE}", file=sys.stderr)
        return 2
    if not COSMOS.is_file():
        print(f"cosmos page missing: {COSMOS}", file=sys.stderr)
        return 2

    OUT.mkdir(exist_ok=True)
    print(f"Browser: {chrome} | mode: {args.only}")
    with tempfile.TemporaryDirectory(prefix="lumen-preview-") as directory:
        tmp = Path(directory)
        if args.only in ("all", "overview"):
            build_overview(chrome, tmp, Image, args.frames, args.step)
        if args.only in ("all", "stages"):
            build_stages(chrome, tmp, Image, args.stage_frames, args.stage_step)
        if args.only in ("all", "cosmos"):
            build_cosmos(chrome, tmp, Image, args.cosmos_frames, args.cosmos_step, proxy)
        if args.only in ("all", "globe"):
            build_globe(chrome, tmp, Image, args.globe_frames, args.globe_step)

    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
