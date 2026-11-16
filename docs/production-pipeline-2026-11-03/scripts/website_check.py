#!/usr/bin/env python3
"""Website checks: local served-file checks + the live-domain steps.

Local checks (run against a repo checkout / staging folder):
- sw.js cache string (must be the expected version, e.g. v46 for live-fix).
- The live menu file (lab/lab-mainmenu-v2.js) must contain NO emoji
  characters in code (comments excluded by the live-fix test's method:
  this script scans the whole file and reports any emoji it finds, so a
  hit must be triaged, not ignored).
- model-viewer.js must have NO top-level boot auto-load call
  (selectModel(0) is allowed ONLY inside a delete-entry handler).

Local checks alone NEVER prove the live site is fixed. The live steps
below must run in a headed browser on the production domain, AFTER
verifying Vercel actually serves the new commit + new sw.js. If the
served code is old, STOP and report stale — do not claim the fix failed
on its merits.

Live steps (headed browser, in order):
1. Verify served commit + sw.js cache version (response check).
2. Bright shell, never a black blank page.
3. Bright menu: no emoji, no broken avatar, initials circles / plain
   "No model yet" text when no model is loaded.
4. Character Select -> Play Qhala -> real progress -> rendered figure
   OR readable error + Retry (never silent, never black).
5. Bottom nav Lab -> town/world rendering, figures, D-pad.
6. Bottom nav Collection -> Library. Settings -> update check.
7. Models rows tappable, nothing covered by an overlay.
Any step black, covered, silent, or dead = NOT DONE.
"""
import re
import sys
from pathlib import Path

EMOJI = re.compile(
    r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF\u2190-\u21FF\u2300-\u23FF]")


def main():
    if len(sys.argv) < 4:
        print("usage: website_check.py <repo_root> <expected_cache> "
              "<menu_file>", file=sys.stderr)
        return 2
    root, expected, menu = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    sw = root / "sw.js"
    sw_text = sw.read_text(encoding="utf-8", errors="ignore") if sw.exists() else ""
    m = re.search(r"cache[^0-9]*v(\d+)", sw_text, re.I)
    cache_found = f"v{m.group(1)}" if m else None
    menu_text = menu.read_text(encoding="utf-8", errors="ignore") if menu.exists() else ""
    emoji_hits = EMOJI.findall(menu_text)
    viewer = root / "model-viewer.js"
    v_text = viewer.read_text(encoding="utf-8", errors="ignore") if viewer.exists() else ""
    # Top-level auto-load: a selectModel(0) line NOT inside a delete handler.
    # Conservative check: count occurrences and report; a human must confirm
    # the one allowed occurrence is the delete-entry handler.
    auto = [ln for ln in v_text.splitlines() if "selectModel(0)" in ln]
    rec = {
        "sw_cache_expected": expected, "sw_cache_found": cache_found,
        "sw_cache_matches": cache_found == expected,
        "menu_emoji_hits": len(emoji_hits),
        "menu_emoji_sample": emoji_hits[:5],
        "model_viewer_selectModel0_lines": auto,
        "live_steps_required": "see module docstring — headed browser, "
        "after verifying Vercel serves the new commit + sw.js",
    }
    print(__import__("json").dumps(rec, indent=2))
    ok = (rec["sw_cache_matches"] and rec["menu_emoji_hits"] == 0)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
