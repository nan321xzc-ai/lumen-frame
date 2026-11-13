#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Lumen Frame headless-browser smoke test.

`--strict` is a static contract. This script executes the real CSS/JS in a
real browser and verifies computed styles, Shadow DOM inheritance and the
motion off-switch. Requires a local Chrome or Edge; nothing is downloaded.

Usage:
    python scripts/browser_smoke.py
    python scripts/browser_smoke.py --chrome "C:/path/to/chrome.exe"
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SMOKE_PAGE = ROOT / "tests" / "browser-smoke.html"

CHROME_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)
# GitHub Actions runners (and Linux/macOS) expose Chrome on PATH instead.
UNIX_CHROME_NAMES = (
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "microsoft-edge", "microsoft-edge-stable",
)


def find_chrome(explicit: str | None) -> Path | None:
    if explicit:
        path = Path(explicit)
        return path if path.is_file() else None
    for path in CHROME_CANDIDATES:
        if path.is_file():
            return path
    for name in UNIX_CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Lumen Frame browser smoke test")
    parser.add_argument("--chrome", help="path to a Chrome/Edge executable")
    args = parser.parse_args()

    if not SMOKE_PAGE.is_file():
        print(f"smoke page missing: {SMOKE_PAGE}", file=sys.stderr)
        return 2

    chrome = find_chrome(args.chrome)
    if chrome is None:
        print("No local Chrome/Edge found. Pass --chrome <path>.", file=sys.stderr)
        return 2

    print(f"Browser: {chrome}")
    with tempfile.TemporaryDirectory(prefix="lumen-chrome-") as profile:
        command = [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            f"--user-data-dir={profile}",
            "--virtual-time-budget=2000",
            "--dump-dom",
            SMOKE_PAGE.as_uri(),
        ]
        try:
            proc = subprocess.run(command, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=120)
        except (OSError, subprocess.TimeoutExpired) as exc:
            print(f"browser launch failed: {exc}", file=sys.stderr)
            return 2

    dom = html.unescape(proc.stdout)
    block = re.search(r"<pre[^>]*>(.*?)</pre>", dom, re.S)
    report = block.group(1) if block else dom
    for line in report.splitlines():
        stripped = line.strip()
        if re.match(r"^(PASS|FAIL) ", stripped):
            print("  " + stripped)

    summary = re.search(r"SMOKE: (\d+) passed, (\d+) failed", report)
    if not summary:
        print("SMOKE: no result reported by the page", file=sys.stderr)
        if proc.stderr:
            print(proc.stderr.strip()[:600], file=sys.stderr)
        return 1

    passed, failed = int(summary.group(1)), int(summary.group(2))
    print(f"Result: {passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
