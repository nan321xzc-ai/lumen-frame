#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Lumen Frame pixel-level visual regression.

Renders index.html in a local headless Chrome at a fixed viewport with all
animations paused at a fixed phase, then compares against the committed PNG.
This is the pixel layer; `check_visual_system.py --strict` remains the contract
layer. Both are independent gates.

The baseline is tied to one machine's Chrome/font settings. On a different
platform, review the diff and run --update once.

Usage:
    python scripts/check_pixels.py --update   # accept the current render
    python scripts/check_pixels.py --strict   # compare, exit 1 on drift
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
BASELINE = ROOT / "tests" / "pixel-baseline.png"
WIDTH, HEIGHT = 1280, 800
MAX_MEAN_DIFF = 0.15
MAX_CHANGED_RATIO = 0.005
FROZEN_CSS = (
    "<style>*,*::before,*::after{animation-delay:-0.60s !important;"
    "animation-play-state:paused !important}</style>"
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from browser_smoke import find_chrome  # noqa: E402


def capture(chrome: Path, tmp: Path, destination: Path):
    from PIL import Image

    text = PAGE.read_text(encoding="utf-8")
    base = '<base href="' + ROOT.as_uri() + '/">'
    html = text.replace("<head>", "<head>\n" + base, 1)
    html = html.replace("</head>", FROZEN_CSS + "</head>", 1)
    page = tmp / "pixel-probe.html"
    page.write_text(html, encoding="utf-8")

    command = [
        str(chrome), "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", f"--user-data-dir={tmp / 'pixel-profile'}",
        f"--window-size={WIDTH},{HEIGHT}",
        "--screenshot=" + str(destination), page.as_uri(),
    ]
    proc = subprocess.run(command, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=90)
    if not destination.is_file():
        raise RuntimeError("capture failed: " + proc.stderr.strip()[:300])
    return Image.open(destination).convert("RGB")


def compare(baseline, current):
    from PIL import ImageChops, ImageStat

    if baseline.size != current.size:
        return None, None, f"size mismatch: baseline {baseline.size}, current {current.size}"
    diff = ImageChops.difference(baseline, current)
    mean = sum(ImageStat.Stat(diff).mean) / 3
    red, green, blue = diff.split()
    mask = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    histogram = mask.histogram()
    changed = sum(histogram[13:]) / (current.width * current.height)
    return mean, changed, None


def main() -> int:
    parser = argparse.ArgumentParser(description="Lumen Frame pixel regression")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--update", action="store_true", help="write a new baseline")
    group.add_argument("--strict", action="store_true", help="compare against the baseline")
    parser.add_argument("--chrome", help="path to a Chrome/Edge executable")
    args = parser.parse_args()

    chrome = find_chrome(args.chrome)
    if chrome is None:
        print("No local Chrome/Edge found. Pass --chrome <path>.", file=sys.stderr)
        return 2
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Pillow is required: pip install Pillow", file=sys.stderr)
        return 2

    print(f"Browser: {chrome}")
    with tempfile.TemporaryDirectory(prefix="lumen-pixel-") as directory:
        tmp = Path(directory)
        shot = tmp / "capture.png"
        current = capture(chrome, tmp, shot)

        if args.update:
            BASELINE.parent.mkdir(parents=True, exist_ok=True)
            current.save(BASELINE, optimize=True)
            print(f"Baseline written: {BASELINE.relative_to(ROOT).as_posix()} "
                  f"({current.width}x{current.height}, {BASELINE.stat().st_size:,} bytes)")
            return 0

        if not BASELINE.is_file():
            print("Baseline missing. Run: python scripts/check_pixels.py --update", file=sys.stderr)
            return 1
        from PIL import Image
        baseline = Image.open(BASELINE).convert("RGB")
        mean, changed, error = compare(baseline, current)

    print("Lumen Frame / pixel regression")
    print("-" * 60)
    if error:
        print("  [FAIL] " + error)
        print("Result: 0 passed, 1 failed")
        return 1

    checks = [
        (f"mean channel diff {mean:.3f} <= {MAX_MEAN_DIFF:.2f}", mean <= MAX_MEAN_DIFF),
        (f"changed pixel ratio {changed * 100:.2f}% <= {MAX_CHANGED_RATIO * 100:.2f}%",
         changed <= MAX_CHANGED_RATIO),
    ]
    for name, ok in checks:
        print(("  [PASS] " if ok else "  [FAIL] ") + name)
    failed = sum(1 for _, ok in checks if not ok)
    print("-" * 60)
    print(f"Result: {len(checks) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
