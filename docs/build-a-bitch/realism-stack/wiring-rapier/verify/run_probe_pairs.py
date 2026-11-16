"""Run the pair-distances probe in headless Chromium."""
import json
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 480, "height": 270})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.goto("http://127.0.0.1:8471/payload/verify/probe-pairs.html", wait_until="load")
    pg.wait_for_function("window.__probePairs && window.__probePairs.done", timeout=120000)
    state = pg.evaluate("window.__probePairs")
    print("ERRORS:", errs[:5], "probe errors:", state.get("errors"))
    for r in state.get("rows", []):
        print(json.dumps(r))
    b.close()
