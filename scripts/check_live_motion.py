#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Verify that showcase motion is real runtime CSS, not a preview-only phase.

Guards the regression this project hit: the six component GIFs are rendered
by injecting a phase into docs/motion-stage.html, so they can look animated
even when the shipped index.html has almost no animation. This probe opens
the real index.html in headless Chrome, reads every component's computed
animation-name, then confirms .lf-motion-off silences all of them.

Usage:
    python scripts/check_live_motion.py
    python scripts/check_live_motion.py --chrome <path>
"""
from __future__ import annotations

import argparse
import html as html_module
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"

# name, selector, pseudo element, expected animation-name
PROBES = [
    ("panel glow breath", ".lf-grid > .lf-panel", "", "lf-live-frame"),
    ("scan line", ".lf-scan", "::after", "lf-sweep"),
    ("dotgrid sweep", ".lf-dotgrid", "::after", "lf-pan"),
    ("HUD ring", ".lf-hud__value", "", "lf-live-arc"),
    ("HUD ticks", ".lf-hud__ticks", "", "lf-spin"),
    ("meter drift", ".lf-meter__fill", "", "lf-live-meter"),
    ("status pulse", ".lf-dot--pulse", "", "lf-pulse"),
    ("alert pulse", ".lf-dot--alert", "", "lf-pulse"),
    ("crystal float", ".lf-crystal", "", "lf-live-crystal"),
    ("chart bar", ".lf-chart__bar", "", "lf-live-bar"),
    ("KPI breath", ".lf-kpi__value", "", "lf-live-kpi"),
]

PROBE_JS = """<script>
window.addEventListener('load', function () {
  var probes = __CONFIG__;
  function nameOf(p) {
    var el = document.querySelector(p.sel);
    if (!el) { return 'MISSING'; }
    return getComputedStyle(el, p.pseudo || null).animationName;
  }
  var rows = probes.map(function (p) {
    return { name: p.name, want: p.want, on: nameOf(p) };
  });
  document.documentElement.classList.add('lf-motion-off');
  rows.forEach(function (row, i) { row.off = nameOf(probes[i]); });
  var out = document.createElement('pre');
  out.id = 'lf-live-probe';
  out.textContent = JSON.stringify(rows);
  document.body.appendChild(out);
});
</script>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Lumen Frame live-motion probe")
    parser.add_argument("--chrome", help="path to a Chrome/Edge executable")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from browser_smoke import find_chrome

    chrome = find_chrome(args.chrome)
    if chrome is None:
        print("No local Chrome/Edge found. Pass --chrome <path>.", file=sys.stderr)
        return 2

    config = [{"name": n, "sel": s, "pseudo": p, "want": w} for n, s, p, w in PROBES]
    probe = PROBE_JS.replace("__CONFIG__", json.dumps(config, ensure_ascii=False))

    text = PAGE.read_text(encoding="utf-8")
    text = text.replace("<head>", '<head>\n<base href="' + ROOT.as_uri() + '/">', 1)
    text = text.replace("</body>", probe + "\n</body>", 1)

    print(f"Browser: {chrome}")
    with tempfile.TemporaryDirectory(prefix="lumen-motion-") as directory:
        tmp = Path(directory)
        page = tmp / "live-probe.html"
        page.write_text(text, encoding="utf-8")
        command = [
            str(chrome), "--headless=new", "--no-sandbox", "--disable-gpu",
            "--hide-scrollbars", f"--user-data-dir={tmp / 'profile'}",
            "--dump-dom", "--virtual-time-budget=1500", page.as_uri(),
        ]
        proc = subprocess.run(command, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=90)
        match = re.search(r'<pre id="lf-live-probe">(.*?)</pre>', proc.stdout, re.S)
        if not match:
            print("probe did not run: " + proc.stderr.strip()[:300], file=sys.stderr)
            return 1
        rows = json.loads(html_module.unescape(match.group(1)))

    print("Lumen Frame / live runtime motion")
    print("-" * 60)
    failed = 0
    for row in rows:
        ok = row["on"] == row["want"] and row["off"] == "none"
        if not ok:
            failed += 1
        detail = f"on={row['on']} (want {row['want']}), off={row['off']}"
        print(("  [PASS] " if ok else "  [FAIL] ") + row["name"] + "  -  " + detail)
    print("-" * 60)
    print(f"Result: {len(rows) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
