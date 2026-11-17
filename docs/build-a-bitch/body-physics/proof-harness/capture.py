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
        --repo . --out /tmp/adri-waddle-bodyphysics-20261117

Serves the REPO ROOT over http (ES modules + fetch need http, not
file://). Vehicle: Playwright + swiftshader, the same pattern as the
w8w9 XPBD proof capture (build/w8w9-xpbd-core/proof/capture.py).

DIRECT-TO-REPO (owner order 2026-11-17): --out is a /tmp dir. Frames
are written to /tmp, the video is assembled from them, streamed up,
and the frames deleted at once — never staged in the workdir.

RESUME (2026-11-17, after the first capture died on frame 12 with no
recovery): existing f%04d.png frames are KEPT, never deleted. The run
starts at the first missing frame index and fast-forwards the harness
(__stepFrame() without screenshots) to that frame, so a crash costs
only the un-captured frames. Blank frames (solid-background readback
failures, the f0009-f0011 failure mode) are detected with PIL (<= 4
unique colours), re-rendered + re-shot once, and recorded in
report.json. A browser/tab crash or repeated evaluate timeout restarts
the browser (max 3 restarts) and resumes from the last good frame.

Outputs in --out:
    adri-waddle-bodyphysics-20261117.mp4  (188f, 1280x720 @29.97)
    frames/f0000.png ... f0187.png
    report.json       (per-frame BodyPhysics reports + attach status)
    filmstrip.png     (every 6th frame, whole motion arc — the full-motion
                       gate artifact; sampled stills alone are NOT a gate)

Exit code: 0 only if all 188 frames captured AND physicsOffFrames == 0
(the always-on check: every rendered frame stepped the physics) AND
no blank frames. Any subsystem that failed to attach is in
report.json's attach status — the capture does not hide it, and the
proof video is not a pass if a subsystem the clip needs is missing.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

try:
    from PIL import Image
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

NAME = "adri-waddle-bodyphysics-20261117"
TOTAL = 188
FPS = "29.97"
W, H = 1280, 720
MAX_RESTARTS = 3


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def first_missing(frames_dir):
    """First frame index with no f%04d.png on disk (TOTAL if complete)."""
    for f in range(TOTAL):
        if not os.path.exists(os.path.join(frames_dir, f"f{f:04d}.png")):
            return f
    return TOTAL


def is_blank(path):
    """True if the PNG is a solid-background readback failure (<= 4 colours)."""
    if not HAVE_PIL:
        return False
    try:
        with Image.open(path) as im:
            im = im.convert("RGB")
            colors = im.getcolors(maxcolors=1 << 24)
            return colors is not None and len(colors) <= 4
    except Exception:
        return False


def prune_blanks(frames_dir):
    """Delete existing frames that are blank readback failures so they are
    re-captured on resume (a blank file otherwise counts as 'present'
    and would be skipped). Returns the pruned frame indices."""
    pruned = []
    for f in range(TOTAL):
        path = os.path.join(frames_dir, f"f{f:04d}.png")
        if os.path.exists(path) and is_blank(path):
            os.remove(path)
            pruned.append(f)
    if pruned:
        print("pruned %d blank frame(s) for re-capture: %s" % (len(pruned), pruned))
    return pruned


def launch_page(pw, executable_path, port, harness):
    browser = pw.chromium.launch(
        executable_path=executable_path,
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
    page.goto(f"http://127.0.0.1:{port}/{harness}")
    page.wait_for_function("window.__ready === true", timeout=180000)
    return browser, page


def capture_session(pw, executable_path, port, harness, frames_dir, start):
    """One browser session: load the harness, fast-forward to `start`,
    screenshot frames start..TOTAL-1. Returns (attach_status, reports,
    blank_frames). Raises on any browser/tab failure (caller restarts)."""
    browser, page = launch_page(pw, executable_path, port, harness)
    try:
        print("harness ready (session start frame %d)" % start)
        attach_status = page.evaluate("window.__attachStatus")
        print("attach status:", json.dumps(attach_status, indent=1)[:1200])
        if start > 0:
            print("fast-forwarding %d frames (no screenshots)..." % start)
            for f in range(start):
                page.evaluate("window.__stepFrame()")
                if f % 30 == 0:
                    print("  ff %d/%d" % (f, start))
            print("fast-forward done")
        blank_frames = []
        for f in range(start, TOTAL):
            page.evaluate("window.__stepFrame()")
            path = os.path.join(frames_dir, f"f{f:04d}.png")
            # 120 s timeout (Stream D 2026-11-17): swiftshader ReadPixels
            # at 1280x720 takes ~13 s on this VM; the 30 s default
            # timed out on frame 0.
            page.screenshot(path=path, timeout=120000)
            if is_blank(path):
                print("frame %d BLANK — re-render + re-shoot once" % f)
                page.evaluate("window.__render()")
                page.screenshot(path=path, timeout=120000)
                if is_blank(path):
                    print("frame %d STILL BLANK — recorded, continuing" % f)
                    blank_frames.append(f)
            if f % 30 == 0:
                print("frame %d/%d" % (f, TOTAL))
        reports = page.evaluate("window.__reports()")
        return attach_status, reports, blank_frames
    finally:
        browser.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True, help="repo root (served over http)")
    ap.add_argument("--out", required=True, help="output dir for proof artifacts (a /tmp dir per direct-to-repo)")
    ap.add_argument("--port", type=int, default=8129)
    ap.add_argument("--executable-path", default=None,
                    help="Chromium binary for Playwright (default: its bundled build; "
                         "this VM uses the ceiling lane's Chrome for Testing)")
    args = ap.parse_args()

    if not HAVE_PIL:
        print("WARNING: PIL unavailable — blank-frame detection disabled")

    repo = os.path.abspath(args.repo)
    out = os.path.abspath(args.out)
    frames_dir = os.path.join(out, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    harness = ("docs/build-a-bitch/body-physics/proof-harness/harness.html"
               "?model=adri"
               "&clip=/docs/build-a-bitch/body-physics/proof/adri-waddle-20261117.animclip.json"
               "&camera=/docs/build-a-bitch/body-physics/proof/adri-waddle-20261117.camera.json"
               f"&w={W}&h={H}")
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(args.port), "--bind", "127.0.0.1"],
        cwd=repo, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    attach_status = None
    reports = []
    blank_set = set()
    restarts = 0
    resumed_from = first_missing(frames_dir)
    print("resume: first missing frame %d/%d" % (resumed_from, TOTAL))
    try:
        with sync_playwright() as pw:
            while True:
                # A blank file from an earlier crashed run counts as
                # missing (prune -> re-capture), not as done.
                blank_set.update(prune_blanks(frames_dir))
                start = first_missing(frames_dir)
                try:
                    # start == TOTAL: reports-only session (fast-forward
                    # re-steps all frames, no screenshots) so report.json
                    # is regenerated for an already-complete frame set.
                    attach_status, reports, session_blanks = capture_session(
                        pw, args.executable_path, args.port, harness,
                        frames_dir, start)
                    blank_set.update(session_blanks)
                    break
                except Exception as e:
                    restarts += 1
                    print("SESSION FAILED at frame %d: %s (restart %d/%d)"
                          % (first_missing(frames_dir), str(e)[:400],
                             restarts, MAX_RESTARTS))
                    if restarts > MAX_RESTARTS:
                        print("FAIL: out of restarts")
                        return 1
                    time.sleep(5)
            # A resumed session's __reports() covers all 188 frames
            # (fast-forward re-steps them); a fresh run likewise.
            if not reports:
                print("FAIL: no reports collected")
                return 1
    finally:
        server.terminate()
    blank_frames = sorted(blank_set)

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
        "resumed_from_frame": resumed_from,
        "restarts": restarts,
        "blank_frames": blank_frames,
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
    print("physicsOffFrames total:", off_total, "| peak glute mm:", peak_glutes,
          "| restarts:", restarts, "| blank frames:", blank_frames)
    if len(reports) != TOTAL:
        print("FAIL: captured %d/%d frames" % (len(reports), TOTAL))
        return 1
    if blank_frames:
        print("FAIL: %d blank frames: %s" % (len(blank_frames), blank_frames))
        return 1
    if off_total != 0:
        print("FAIL: physicsOffFrames = %d — frames shipped with physics off"
              % off_total)
        return 1
    print("PASS: %d frames, physics on for every rendered frame" % TOTAL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
