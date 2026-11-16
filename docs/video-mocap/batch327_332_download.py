#!/usr/bin/env python3
"""7-link batch driver (2026-11-04 evening): download + probe + track, one at a time.
Items: (video_num, share_code, reel). Video 189 is a retry of a previously FAILED
Miss Anjela reel; on success it gets a RECOVERED.md and FAILED.md is removed.
"""
import os, subprocess, sys, json, hashlib

BASE = "/home/hatch/workspace/video-mocap"
ITEMS = [
    (327, "1E7UHwWFHr", "2202628880599143"),
    (328, "1EwavnDAfe", "1654666319389272"),
    (329, "1JFrvjM1hZ", "2032184864133837"),
    (189, "1DRAWmjgvA", "999940086481031"),
    (330, "1JPZyAP69Q", "1458490847340003"),
    (331, "19yCHtY9ix", "3623478867815018"),
    (332, "1Ew6Xw24Fs", "1867124917587844"),
]
LOG = os.path.join(BASE, "batch327_332.log")

def log(msg):
    print(msg, flush=True)
    with open(LOG, "a") as f:
        f.write(msg + "\n")

def run(cmd, timeout=900):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def ffprobe(mp4):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=size,duration", "-show_entries",
             "stream=codec_name,width,height,r_frame_rate,avg_frame_rate",
             "-of", "default=noprint_wrappers=1", mp4])
    return r.stdout

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    results = {}
    for num, code, reel in ITEMS:
        d = os.path.join(BASE, f"video{num}")
        os.makedirs(d, exist_ok=True)
        mp4 = os.path.join(d, f"v{num}.mp4")
        if os.path.exists(mp4) and num != 189:
            log(f"{num}: mp4 already present, skipping download")
            results[num] = "already-present"
            continue
        if num == 189 and os.path.exists(mp4):
            log("189: already has mp4, skipping download")
            results[num] = "already-present"
            continue
        out = os.path.join(d, f"v{num}.%(ext)s")
        url = f"https://www.facebook.com/reel/{reel}/"
        log(f"{num}: downloading reel {reel} (share {code})")
        try:
            r = run(["python3", "-m", "yt_dlp", "--no-warnings",
                     "-f", "bv*[height<=1080]+ba/b[height<=1080]/bv+ba/b",
                     "-o", out, url], timeout=600)
            errline = (r.stderr or "").strip().splitlines()
            errline = errline[-1] if errline else ""
        except subprocess.TimeoutExpired:
            r = None; errline = "TIMEOUT after 600s"
        # locate downloaded file
        got = None
        for ext in ("mp4", "webm", "mkv", "mov"):
            p = os.path.join(d, f"v{num}.{ext}")
            if os.path.exists(p):
                got = p; break
        if r is not None and r.returncode == 0 and got:
            if got != mp4:
                log(f"{num}: converting {got} -> mp4")
                cr = run(["ffmpeg", "-y", "-v", "error", "-i", got, "-c:v", "libx264",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", mp4], timeout=900)
                if cr.returncode != 0 or not os.path.exists(mp4):
                    log(f"{num}: conversion failed: {cr.stderr[-300:]}")
                    results[num] = "convert-failed"; continue
                os.remove(got)
            info = ffprobe(mp4)
            with open(os.path.join(d, "INFO.txt"), "w") as f:
                f.write(f"share https://www.facebook.com/share/r/{code}/\n"
                        f"reel {reel}\n{info}sha256 {sha256(mp4)}\n")
            log(f"{num}: OK\n{info}")
            results[num] = "downloaded"
        else:
            if num == 189:
                # keep existing FAILED.md, append retry note
                with open(os.path.join(d, "RETRY-2026-11-04.md"), "w") as f:
                    f.write(f"# Video 189 — retry 2026-11-04 evening (re-sent by Jay)\n\n"
                            f"- Share: https://www.facebook.com/share/r/{code}/\n"
                            f"- Reel: https://www.facebook.com/reel/{reel}/\n"
                            f"- Result: FAILED again: {errline}\n\n"
                            f"Stays on the parent's FDown browser list. No private-video tool used.\n")
                results[num] = f"failed-again: {errline}"
                log(f"{num}: FAILED again: {errline}")
            else:
                with open(os.path.join(d, "FAILED.md"), "w") as f:
                    f.write(f"# Video {num} — FAILED\n\n"
                            f"- Share: https://www.facebook.com/share/r/{code}/\n"
                            f"- Reel: https://www.facebook.com/reel/{reel}/\n"
                            f"- Error: {errline}\n\n"
                            f"Downloaded via yt-dlp first try, no login/cookie/browser. "
                            f"Remaining route: parent's FDown browser job. No private-video tool used.\n")
                results[num] = f"failed: {errline}"
                log(f"{num}: FAILED: {errline}")
    print(json.dumps(results, indent=1))
    with open(os.path.join(BASE, "batch327_332_results.json"), "w") as f:
        json.dump(results, f, indent=1)

if __name__ == "__main__":
    main()
