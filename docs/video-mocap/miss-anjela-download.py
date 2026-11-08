#!/usr/bin/env python3
"""Miss Anjela batch downloader: 37 grid reels, numbers 174-210, one at a time.
Writes per-folder CLAIM.txt, FAILED.md (on failure) or INFO.txt (on success)."""
import os, subprocess, sys, json

BASE = "/home/hatch/workspace/video-mocap"
REELS = [
    (174, "1360052019388227", "118"), (175, "2197882304500507", "246"),
    (176, "2377123519728484", "325"), (177, "1650970696557106", "368"),
    (178, "1102484312633803", "385"), (179, "942600658730855", "419"),
    (180, "1462286519330798", "322"), (181, "1562887709206654", "677"),
    (182, "1818564269461104", "826"), (183, "1512386474280182", "842"),
    (184, "29160330800265350", "745"), (185, "1622987725565977", "956"),
    (186, "1504236776095530", "775"), (187, "1183158160966401", "831"),
    (188, "1031644306617543", "752"), (189, "999940086481031", "1.7K"),
    (190, "1436829601868339", "1.7K"), (191, "2295672447888657", "2.9K"),
    (192, "1873236180755017", "1.2K"), (193, "999974582445579", "1.2K"),
    (194, "1437313147878743", "1.3K"), (195, "1460271849374719", "1.6K"),
    (196, "1171546378867083", "992"), (197, "1460124282747659", "1.3K"),
    (198, "4215638415400038", "1.2K"), (199, "3806539946166895", "1.1K"),
    (200, "2119374928943591", "1K"), (201, "1331296662346767", "980"),
    (202, "1863837511420630", "1.2K"), (203, "2178180956412110", "1.6K"),
    (204, "1671401051006971", "1.6K"), (205, "2339928466856028", "5.2K"),
    (206, "2423746941787507", "1.8K"), (207, "1016103161518630", "2.8K"),
    (208, "2454365415384127", "1.5K"), (209, "1345502374272589", "1.3K"),
    (210, "1106482985706741", "2.6K"),
]
results = {}
for num, reel, views in REELS:
    d = os.path.join(BASE, f"video{num}")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "CLAIM.txt"), "w") as f:
        f.write(f"Claimed by Miss Anjela batch job: video {num} = reel {reel} (grid tile views {views})\n")
    if os.path.exists(os.path.join(d, f"v{num}.mp4")):
        results[num] = "already-present"; print(f"{num} already present", flush=True); continue
    if os.path.exists(os.path.join(d, "FAILED.md")) and num != 174:
        results[num] = "already-failed"; print(f"{num} already failed", flush=True); continue
    out = os.path.join(d, f"v{num}.%(ext)s")
    cmd = ["python3", "-m", "yt_dlp", "--no-warnings",
           "-f", "bv*[height<=1080]+ba/b[height<=1080]/bv+ba/b",
           "-o", out, f"https://www.facebook.com/reel/{reel}/"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        err = (r.stderr or "").strip().splitlines()
        errline = err[-1] if err else ""
    except subprocess.TimeoutExpired:
        r = None; errline = "TIMEOUT after 600s"
    mp4 = os.path.join(d, f"v{num}.mp4")
    if r is not None and r.returncode == 0 and os.path.exists(mp4):
        info = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
            "format=size,duration", "-show_entries", "stream=codec_name,width,height,r_frame_rate",
            "-of", "default=noprint_wrappers=1", mp4], capture_output=True, text=True).stdout
        sha = subprocess.run(["sha256sum", mp4], capture_output=True, text=True).stdout
        with open(os.path.join(d, "INFO.txt"), "w") as f:
            f.write(f"reel {reel} grid_views {views}\n{info}{sha}")
        results[num] = "downloaded"; print(f"{num} OK", flush=True)
    else:
        with open(os.path.join(d, "FAILED.md"), "w") as f:
            f.write(f"# Video {num} — FAILED\n\n- Page: Miss Anjela (profile 61574768731891)\n- Reel: https://www.facebook.com/reel/{reel}/\n- Grid views: {views}\n- Error: {errline}\n\nDownloaded via yt-dlp first try, no login/cookie/browser. Remaining route: parent's FDown browser job. No private-video tool used.\n")
        results[num] = f"failed: {errline}"; print(f"{num} FAILED {errline}", flush=True)
print(json.dumps(results, indent=1))
