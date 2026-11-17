"""Run the Jolt head-to-head: the identical Adri arm<->torso harness on
Rapier 0.21.0 and on JoltPhysics.js 1.1.1, back to back, same stage,
same viewport, same phases, same metrics.

Usage: python3 run_head_to_head.py [outdir]
  outdir defaults to the verify/ dir next to this script (the payload).
  The stage dir (workdir-only, NOT payload) is expected at
  $L5B_STAGE (or ../.. /stage under the lane workdir):
    stage/assets/{three.min.js, fflate.min.js, GLTFLoader.js, rig.js,
      humanoid.js, rapier.mjs, jolt-physics.wasm-compat.js, Adri_small.glb}
    stage/bvh078/build/index.umd.cjs
    stage/payload -> symlink to the repo worktree root
  Serve it first: cd $L5B_STAGE && python3 -m http.server 8471
  (this script does NOT start the server — one server, both legs).
"""
import json, sys, time, os
from playwright.sync_api import sync_playwright

# L5g: ms-playwright chromium_headless_shell was wiped by the VM restart;
# use the L1 lane's Chrome-for-Testing binary (read-only use) via L5B_CHROME.
CHROME = os.environ.get("L5B_CHROME") or None
LAUNCH = dict(args=["--js-flags=--max-old-space-size=1024",
                    "--disable-dev-shm-usage"])
# L5g: L5B_EXTRA_ARGS (comma-separated) appends Chrome flags — e.g.
# "--single-process,--no-zygote" to cut process overhead on a
# memory-starved VM. Default off.
if os.environ.get("L5B_EXTRA_ARGS"):
    LAUNCH["args"] = LAUNCH["args"] + [a for a in os.environ["L5B_EXTRA_ARGS"].split(",") if a]
if CHROME:
    LAUNCH["executable_path"] = CHROME

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
# L5c: L5B_NORENDER=1 runs the numbers leg with ?norender=1 (no WebGL
# render — the sim is fixed-step so metrics are identical) and no video
# recording, so it survives a memory-starved VM. The proof run is the
# default: rendering ON at 1280x720 with video.
NORENDER = os.environ.get("L5B_NORENDER") == "1"
ENGINE_URL = ("http://127.0.0.1:8471/payload/docs/build-a-bitch/realism-stack/wiring-jolt/verify/contact-harness-jolt.html?engine={engine}&w=1280&h=720"
              + ("&norender=1" if NORENDER else ""))


def run_engine(p, engine, outdir, videos_dir):
    os.makedirs(outdir, exist_ok=True)
    ctx = p.chromium.launch(**LAUNCH).new_context(
        viewport={"width": 1280, "height": 720},
        **({} if NORENDER else {"record_video_dir": videos_dir,
                                "record_video_size": {"width": 1280, "height": 720}}),
    )
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.goto(ENGINE_URL.format(engine=engine), wait_until="load")
    pg.wait_for_function(
        "window.__contact && (window.__contact.buildReport || window.__contact.phase==='error')",
        timeout=180000)
    state = pg.evaluate("window.__contact")
    print(f"[{engine}] BOOT phase:", state.get("phase"), "errors:", state.get("errors"))
    print(f"[{engine}] buildReport:", json.dumps(state.get("buildReport"), indent=1))
    print(f"[{engine}] modelInfo:", json.dumps(state.get("modelInfo"), indent=1))
    print(f"[{engine}] bvhLoaded:", state.get("bvhLoaded"),
          "regionError:", state.get("regionError"), "bvhError:", state.get("bvhError"))
    seen = set()
    t0 = time.time()
    while time.time() - t0 < 600:
        s = pg.evaluate("({phase: window.__contact.phase, done: window.__contact.done, frames: window.__contact.frames.length})")
        ph = s["phase"]
        if ph not in seen:
            seen.add(ph)
            # L5c: no screenshots in NORENDER mode — a screenshot forces a
            # compositor ReadPixels that OOM-kills the renderer on this VM
            # (the numbers leg has no canvas to capture anyway).
            # L5g: screenshots are best-effort — a compositor ReadPixels can
            # wedge/timeout for 30 s under box memory pressure (L5g proof
            # attempt 1 died on the first-touch shot); a failed shot must
            # never kill the run. The Playwright video is the proof.
            if not NORENDER:
                path = os.path.join(outdir, f"phase-{ph}.png")
                try:
                    pg.screenshot(path=path, timeout=10000)
                    print(f"[{engine}] [{time.time()-t0:5.1f}s] phase -> {ph}  shot {path}")
                except Exception as e:
                    print(f"[{engine}] [{time.time()-t0:5.1f}s] phase -> {ph}  shot SKIPPED ({type(e).__name__})")
            else:
                print(f"[{engine}] [{time.time()-t0:5.1f}s] phase -> {ph}")
        if "touch" not in seen:
            m = pg.evaluate("window.__contact.frames.length ? window.__contact.frames[window.__contact.frames.length-1] : null")
            if m and m.get("contacts", 0) > 0:
                seen.add("touch")
                if not NORENDER:
                    path = os.path.join(outdir, "phase-first-touch.png")
                    try:
                        pg.screenshot(path=path, timeout=10000)
                        print(f"[{engine}] [{time.time()-t0:5.1f}s] FIRST TOUCH frame={m['frame']} t={m['t']} gap={m['gapMm']} capDepth={m['capDepthMm']}  shot {path}")
                    except Exception as e:
                        print(f"[{engine}] [{time.time()-t0:5.1f}s] FIRST TOUCH frame={m['frame']} t={m['t']} gap={m['gapMm']} capDepth={m['capDepthMm']}  shot SKIPPED ({type(e).__name__})")
                else:
                    print(f"[{engine}] [{time.time()-t0:5.1f}s] FIRST TOUCH frame={m['frame']} t={m['t']} gap={m['gapMm']} capDepth={m['capDepthMm']}")
        if s["done"]:
            break
        time.sleep(0.5)
    if not NORENDER:
        try:
            pg.screenshot(path=os.path.join(outdir, "phase-final.png"), timeout=10000)
        except Exception as e:
            print(f"[{engine}] final shot SKIPPED ({type(e).__name__})")
    full = pg.evaluate("window.__contact")
    with open(os.path.join(outdir, "contact-log.json"), "w") as f:
        json.dump(full, f, indent=1)
    print(f"[{engine}] ERRORS:", errs[:10])
    print(f"[{engine}] SUMMARY:", json.dumps(full.get("summary"), indent=1))
    print(f"[{engine}] PHASELOG:", json.dumps(full.get("phaseLog")))
    video_path = pg.video.path() if pg.video else None
    pg.close()
    ctx.close()
    return full, video_path


def main():
    lane = os.environ.get("L5B_WORKDIR", os.path.expanduser(
        "~/workspace/_ceiling-completion-20261117/closing/l5b-jolt"))
    videos_dir = os.path.join(lane, "videos-raw")
    os.makedirs(videos_dir, exist_ok=True)
    # L5c: L5B_ENGINES=rapier|jolt (comma-separated) runs one leg at a
    # time — a crash in leg 2 must not cost a re-run of leg 1.
    engines = [e.strip() for e in os.environ.get("L5B_ENGINES", "rapier,jolt").split(",") if e.strip()]
    results = {}
    with sync_playwright() as p:
        for engine in engines:
            outdir = os.path.join(OUT, f"run-{engine}-adri")
            full, video_path = run_engine(p, engine, outdir, videos_dir)
            results[engine] = full.get("summary")
            with open(os.path.join(outdir, "run.log"), "w") as f:
                f.write(f"engine: {engine}\n")
                f.write(f"summary: {json.dumps(full.get('summary'), indent=1)}\n")
                f.write(f"phaselog: {json.dumps(full.get('phaseLog'))}\n")
                f.write(f"video: {video_path}\n")
            print(f"[{engine}] video raw: {video_path}")
    # L5g: merge into the existing summary instead of overwriting it — a
    # single-engine run (L5B_ENGINES=jolt) must not wipe the other leg.
    merged = {}
    _sum_path = os.path.join(OUT, "head-to-head-summary.json")
    try:
        with open(_sum_path) as f:
            merged = json.load(f)
    except Exception:
        merged = {}
    merged.update(results)
    with open(_sum_path, "w") as f:
        json.dump(merged, f, indent=1)
    print("HEAD-TO-HEAD SUMMARY:", json.dumps(merged, indent=1))


if __name__ == "__main__":
    main()
