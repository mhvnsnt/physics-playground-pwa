"""Run the geometry probe in headless Chromium, dump bone positions + gaps."""
import json, sys, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 480, "height": 270})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.goto("http://127.0.0.1:8471/payload/verify/probe-geometry.html", wait_until="load")
    pg.wait_for_function("window.__probe && window.__probe.done", timeout=120000)
    state = pg.evaluate("window.__probe")
    print("ERRORS:", errs[:5], "probe errors:", state.get("errors"))
    print("RADII:", json.dumps(state.get("radii")))
    for r in state.get("rows", []):
        print(json.dumps(r))
    b.close()
