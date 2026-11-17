#!/usr/bin/env python3
"""Capture the BodyPhysics waddle proof: step the proof harness in headless
Chromium, screenshot every frame, ffmpeg -> mp4 + filmstrip + report.json.

Stream D, OWNER-FIXES 2026-11-17. The WEB runtime proof of the unified
always-on layer: the baked waddle clip plays in the harness with
BodyPhysics live (SquishyFX + JiggleEngine + FSMP + XPBD stepping every
frame). 188 frames @ 29.97 fps, 1280x720 — the same frames, fps and size
as Stream E's perf-vs-source video, same camera, so the two are
comparable frame for frame.

Usage (from the repo root):
    python3 docs/build-a-bitch/body-physics/proof-harness/capture.py \
        --repo . --out docs/build-a-bitch/body-physics/proof

Serves the REPO ROOT over http (ES modules + fetch need http, not
file://). Vehicle: Playwright + swiftshader, the same pattern as the
w8w9 XPBD proof capture (build/w8w9-xpbd-core/proof/capture.py).

Outputs in --out:
    adri-waddle-bodyphysics-20261117.mp4  (188f, 1280x720 @29.97)
    frames/f0000.png ... f0187.png
    report.json       (per-frame BodyPhysics reports + attach status)
    filmstrip.png     (every 6th frame, whole motion arc — the full-motion
                       gate artifact; sampled stills alone are NOT a gate)

Exit code: 0 only if all 188 frames captured AND physicsOffFrames == 0
(the always-on check: every rendered frame stepped the physics). Any
subsystem that failed to attach is in report.json's attach status — the
capture does not hide it, and the proof video is not a pass if a
subsystem the clip needs is missing.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

NAME = "adri-waddle-bodyphysics-20261117"
TOTAL = 188
FPS = "29.97"
W, H = 1280, 720


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True, help="repo root (served over http)")
    ap.add_argument("--out", required=True, help="output dir for proof artifacts")
    ap.add_argument("--port", type=int, default=8129)
    args = ap.parse_args()

    repo = os.path.abspath(args.repo)
    out = os.path.abspath(args.out)
    frames_dir = os.path.join(out, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for f in os.listdir(frames_dir):
        os.remove(os.path.join(frames_dir, f))

    harness = ("docs/build-a-bitch/body-physics/proof-harness/harness.html"
               "?model=adri"
               "&clip=/docs/build-a-bitch/body-physics/proof/adri-waddle-20261117.animclip.json"
               "&camera=/docs/build-a-bitch/body-physics/proof/adri-waddle-20261117.camera.json"
               f"&w={W}&h={H}")
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(args.port), "--bind", "127.0.0.1"],
        cwd=repo, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    reports = []
    attach_status = None
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader",
                      # Lean flags (Stream D 2026-11-17): the stock launch
                      # OOM-crashed the tab on this 8 GB VM (swiftshader +
                      # FSMP/XPBD step); --disable-dev-shm-usage and the
                      # JS heap cap keep the 188-frame run alive.
                      "--disable-dev-shm-usage", "--no-sandbox",
                      "--disable-background-networking", "--disable-extensions",
                      "--js-flags=--max-old-space-size=2048"])
            page = browser.new_page(viewport={"width": W, "height": H})
            page.on("console", lambda m: print("[page]", m.type, m.text[:300])
                    if m.type in ("error", "warning") else None)
            page.on("pageerror", lambda e: print("[pageerror]", str(e)[:500]))
            page.goto(f"http://127.0.0.1:{args.port}/{harness}")
            page.wait_for_function("window.__ready === true", timeout=180000)
            print("harness ready")
            attach_status = page.evaluate("window.__attachStatus")
            print("attach status:", json.dumps(attach_status, indent=1)[:1200])
            for f in range(TOTAL):
                rep = page.evaluate("window.__stepFrame()")
                reports.append(rep)
                # 120 s timeout (Stream D 2026-11-17): swiftshader ReadPixels
                # at 1280x720 takes ~13 s on this VM; the 30 s default
                # timed out on frame 0.
                page.screenshot(path=os.path.join(frames_dir, f"f{f:04d}.png"),
                                timeout=120000)
                if f % 30 == 0:
                    print(f"frame {f}/{TOTAL} zones:",
                          {z["zone"]: z["peakMm"] for z in rep.get("zones", [])})
            browser.close()
    finally:
        server.terminate()

    video = os.path.join(out, NAME + ".mp4")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", FPS, "-i",
        os.path.join(frames_dir, "f%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", video,
    ], check=True)
    # Full-motion gate artifact: every 6th frame (32 frames), 8x4 grid.
    filmstrip = os.path.join(out, "filmstrip.png")
    subprocess.run([
        "ffmpeg", "-y", "-i", os.path.join(frames_dir, "f%04d.png"),
        "-vf", "select='not(mod(n\\,6))',scale=320:180,tile=8x4",
        "-frames:v", "1", filmstrip,
    ], check=True)

    # physicsOffFrames is cumulative per report (rendered - stepped), so
    # the FINAL report's value is the total, not a sum over frames.
    off_total = reports[-1].get("physicsOffFrames", 0) if reports else -1
    peak_glutes = max((max([z["peakMm"] for z in r.get("zones", [])
                            if z["zone"] == "glutes"], default=0)
                       for r in reports), default=0)
    report = {
        "name": NAME, "frames": len(reports), "fps": float(FPS),
        "size": [W, H], "attach_status": attach_status,
        "physicsOffFrames_total": off_total,
        "peak_glute_mm": round(peak_glutes, 1),
        "video": os.path.basename(video),
        "video_bytes": os.path.getsize(video),
        "video_sha256": sha256(video),
        "filmstrip_sha256": sha256(filmstrip),
        "per_frame": reports,
    }
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(report, f, indent=1)
    print("wrote", video, report["video_bytes"], "bytes sha256",
          report["video_sha256"][:16] + "...")
    print("filmstrip:", filmstrip, os.path.getsize(filmstrip), "bytes")
    print("physicsOffFrames total:", off_total, "| peak glute mm:", peak_glutes)
    if len(reports) != TOTAL:
        print("FAIL: captured %d/%d frames" % (len(reports), TOTAL))
        return 1
    if off_total != 0:
        print("FAIL: physicsOffFrames = %d — frames shipped with physics off"
              % off_total)
        return 1
    print("PASS: %d frames, physics on for every rendered frame" % TOTAL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
