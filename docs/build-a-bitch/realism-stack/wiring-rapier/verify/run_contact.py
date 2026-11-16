"""Run the contact harness in headless Chromium, screenshot each phase,
dump the contact log + metrics as JSON. Usage: python3 run_contact.py [outdir]"""
import json, sys, time, os
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/verify/shots"
os.makedirs(OUT, exist_ok=True)

SHOTS = {}  # phase -> path

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 480, "height": 270})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.goto("http://127.0.0.1:8471/payload/verify/contact-harness.html", wait_until="load")
    # wait for boot (models loaded, rig built)
    pg.wait_for_function("window.__contact && (window.__contact.buildReport || window.__contact.phase==='error')", timeout=120000)
    state = pg.evaluate("window.__contact")
    print("BOOT phase:", state.get("phase"), "errors:", state.get("errors"))
    print("buildReport:", json.dumps(state.get("buildReport"), indent=1))
    print("modelInfo:", json.dumps(state.get("modelInfo"), indent=1))
    print("regionsA:", json.dumps(state.get("regionsA")))
    print("regionsB:", json.dumps(state.get("regionsB")))
    print("bvhLoaded:", state.get("bvhLoaded"), "regionError:", state.get("regionError"), "bvhError:", state.get("bvhError"))

    seen = set()
    t0 = time.time()
    while time.time() - t0 < 180:
        s = pg.evaluate("({phase: window.__contact.phase, done: window.__contact.done, frames: window.__contact.frames.length})")
        ph = s["phase"]
        if ph not in seen:
            seen.add(ph)
            path = os.path.join(OUT, f"phase-{ph}.png")
            pg.screenshot(path=path)
            SHOTS[ph] = path
            print(f"[{time.time()-t0:5.1f}s] phase -> {ph}  shot {path}")
        # extra shot: first frame with contacts > 0 (visible first touch)
        if "touch" not in seen:
            m = pg.evaluate("window.__contact.frames.length ? window.__contact.frames[window.__contact.frames.length-1] : null")
            if m and m.get("contacts", 0) > 0:
                seen.add("touch")
                path = os.path.join(OUT, "phase-first-touch.png")
                pg.screenshot(path=path)
                SHOTS["touch"] = path
                print(f"[{time.time()-t0:5.1f}s] FIRST TOUCH frame={m['frame']} t={m['t']} gap={m['gapMm']} capDepth={m['capDepthMm']}  shot {path}")
        if s["done"]:
            break
        time.sleep(0.05)
    # final shot at done
    pg.screenshot(path=os.path.join(OUT, "phase-final.png"))
    full = pg.evaluate("window.__contact")
    with open(os.path.join(OUT, "contact-log.json"), "w") as f:
        json.dump(full, f, indent=1)
    print("ERRORS:", errs[:10])
    print("SUMMARY:", json.dumps(full.get("summary"), indent=1))
    print("PHASELOG:", json.dumps(full.get("phaseLog")))
    print("EVENTS:", json.dumps(full.get("events")[:12], indent=1))
    b.close()
print("SHOTS:", SHOTS)
