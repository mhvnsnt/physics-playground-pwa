#!/usr/bin/env python3
"""Verify the W1 feet-end CLOSED re-render — full 236 frames (f1868-2103).
Same checks as verify_w1feetend_zoom.py (completeness, edge margins,
frame-diff continuity, 15-frame contact sheets) PLUS the labia/anus
HSV sweep with the SAME mask + ROI as the diagnosis
(pond_labia_states.md): vulva must read ~0 px at rest, anus ~0 px.
Pass bars (task): closed at rest, opens only where the action warrants
it, labia visibly move/jiggle with thrust + breathing, heartbeat pulse
visible, no flicker, no snaps, no T-pose, nothing cut off.
Usage: python3 verify_pond_closed.py [--frames DIR] [--out DIR]
Then watch the 16 contact sheets end to end — a stills-only check is a
failed check (the HSV numbers support the watch, they do not replace it).
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="/home/hatch/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-closed")
ap.add_argument("--out", default="/home/hatch/workspace/pond-boots-work/labia-realism/build/verify-closed")
ap.add_argument("--mp4", default="/home/hatch/workspace/pond-boots-work/labia-realism/build/v471-pond-thrusts-smooth-roll-feetend-CLOSED.mp4")
a = ap.parse_args()
FRAMES, OUT = a.frames, a.out
os.makedirs(OUT, exist_ok=True)

BG = np.array([197, 197, 197], dtype=np.int16)
THRESH = 25
frames = list(range(1868, 2104))
missing = [f for f in frames if not os.path.exists(os.path.join(FRAMES, f"frame_{f:04d}.png"))]
print(f"frames present: {len(frames) - len(missing)}/236  missing: {missing[:10]}")

# --- HSV vulva/anus sweep (same method as the diagnosis) ---
import cv2
def hsv_sweep(path):
    img = cv2.imread(path)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[:, :, 0] <= 12) | (hsv[:, :, 0] >= 168)) & (hsv[:, :, 1] > 70) & (hsv[:, :, 2] > 110)
    roi = np.zeros_like(mask)
    roi[500:660, 200:340] = True
    m = (mask & roi).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, _, stats, cent = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return {"vulva_area": 0, "vulva_wh": [0, 0], "anus_area": 0}
    areas = stats[1:, cv2.CC_STAT_AREA]
    i = int(np.argmax(areas)) + 1
    x, y, w, h, area = [int(v) for v in stats[i]]
    cy = float(cent[i][1])
    # anus: any other component below the vulva centroid, area >= 15
    anus = 0
    for j in range(1, n):
        if j == i:
            continue
        if stats[j, cv2.CC_STAT_AREA] >= 15 and float(cent[j][1]) > cy + 25:
            anus = max(anus, int(stats[j, cv2.CC_STAT_AREA]))
    return {"vulva_area": int(area), "vulva_wh": [w, h], "anus_area": anus}

prev = None
diffs, bboxes, sweep = [], [], {}
min_margin = {"left": 999, "right": 999, "top": 999, "bottom": 999}
worst_edge = None
for f in frames:
    p = os.path.join(FRAMES, f"frame_{f:04d}.png")
    if not os.path.exists(p):
        continue
    im = np.asarray(Image.open(p).convert("RGB"), dtype=np.int16)
    assert im.shape == (960, 540, 3), (f, im.shape)
    mask = np.abs(im - BG).max(axis=2) > THRESH
    ys, xs = np.where(mask)
    if len(xs):
        x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
        bboxes.append((f, x0, x1, y0, y1, x1 - x0 + 1, y1 - y0 + 1))
        m = {"left": x0, "right": 539 - x1, "top": y0, "bottom": 959 - y1}
        for k, v in m.items():
            if v < min_margin[k]:
                min_margin[k] = v
                worst_edge = (f, k, v, x0, x1, y0, y1)
    if prev is not None:
        diffs.append((f - 1, f, float(np.abs(im - prev).mean())))
    prev = im
    sweep[f] = hsv_sweep(p)

diffs_sorted = sorted(diffs, key=lambda t: -t[2])
med = float(np.median([d for _, _, d in diffs]))
print(f"frame-diff median={med:.3f} mean={float(np.mean([d for _, _, d in diffs])):.3f} "
      f"max={diffs_sorted[0][2]:.3f} (frames {diffs_sorted[0][0]}->{diffs_sorted[0][1]})")
print("top 10 diffs:")
for x, y, d in diffs_sorted[:10]:
    print(f"  {x}->{y}: {d:.3f}")
print(f"min margin to frame edge: {min_margin}  worst: {worst_edge}")
# HSV sweep summary + key frames (diagnosis used the same table)
areas = [sweep[f]["vulva_area"] for f in frames if f in sweep]
print(f"vulva HSV area px2: min {min(areas)} max {max(areas)} mean {float(np.mean(areas)):.0f} "
      f"frames>0: {sum(1 for v in areas if v > 0)}/236")
for f in (1868, 1900, 1974, 2000, 2050, 2103):
    s = sweep.get(f, {})
    print(f"  f{f}: vulva {s.get('vulva_wh')} area {s.get('vulva_area')}  anus area {s.get('anus_area')}")
old = {"1868_rest": 1627, "1974_peak": 1604}
new = {"1868_rest": sweep[1868]["vulva_area"], "1974_peak": sweep[1974]["vulva_area"]}
print(f"OLD open look: rest {old['1868_rest']} px2, peak {old['1974_peak']} px2 | "
      f"NEW closed: rest {new['1868_rest']} px2, peak {new['1974_peak']} px2")

report = {
    "frames_present": len(frames) - len(missing),
    "missing": missing,
    "frame_diff_median": med,
    "frame_diff_mean": float(np.mean([d for _, _, d in diffs])),
    "frame_diff_max": diffs_sorted[0][2],
    "frame_diff_max_pair": [diffs_sorted[0][0], diffs_sorted[0][1]],
    "top10_diffs": [[x, y, round(d, 3)] for x, y, d in diffs_sorted[:10]],
    "min_margin": min_margin,
    "worst_edge": worst_edge,
    "vulva_area_min_max_mean": [min(areas), max(areas), round(float(np.mean(areas)), 1)],
    "vulva_frames_detected": sum(1 for v in areas if v > 0),
    "key_frames": {str(f): sweep[f] for f in (1868, 1900, 1974, 2000, 2050, 2103) if f in sweep},
    "old_vs_new": {"old": old, "new": new},
    "pass_bars": {
        "closed_at_rest_f1868_area_le_50": new["1868_rest"] <= 50,
        "nothing_cut_off_min_margin_ge_50": all(v >= 50 for v in min_margin.values()),
        "no_snap_frame_diff_max_le_3": diffs_sorted[0][2] <= 3.0,
    },
}
with open(os.path.join(OUT, "verify.json"), "w") as fh:
    json.dump(report, fh, indent=2)
with open(os.path.join(OUT, "hsv_sweep.json"), "w") as fh:
    json.dump({str(k): v for k, v in sweep.items()}, fh, indent=2)

# contact sheets: 15 consecutive frames per sheet (+ crotch zoom strip)
CH = 15
for si in range(0, len(frames), CH):
    chunk = frames[si:si + CH]
    tw, th = 180, 320
    sheet = Image.new("RGB", (tw * 5, th * 3), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        p = os.path.join(FRAMES, f"frame_{f:04d}.png")
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB").resize((tw, th))
        x, y = (i % 5) * tw, (i // 5) * th
        sheet.paste(im, (x, y))
        dr.text((x + 4, y + 4), f"f{f}", fill=(255, 255, 0))
    sheet.save(os.path.join(OUT, f"sheet_{si // CH + 1:02d}_f{chunk[0]}-{chunk[-1]}.png"))
print(f"sheets written: {len(range(0, len(frames), CH))} in {OUT}")

# mp4 assembly (same settings as the delivered clip: H.264, 30 fps)
if len(missing) == 0:
    cmd = ["ffmpeg", "-y", "-framerate", "30", "-i",
           os.path.join(FRAMES, "frame_%04d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", a.mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(a.mp4):
        probe = subprocess.run(["ffprobe", "-v", "error", "-count_frames",
                                "-select_streams", "v:0", "-show_entries",
                                "stream=nb_read_frames,width,height,r_frame_rate",
                                "-of", "json", a.mp4],
                               capture_output=True, text=True)
        info = json.loads(probe.stdout) if probe.stdout else {}
        print("MP4:", a.mp4, os.path.getsize(a.mp4), "bytes;", info)
        report["mp4"] = {"path": a.mp4, "bytes": os.path.getsize(a.mp4), "ffprobe": info}
        with open(os.path.join(OUT, "verify.json"), "w") as fh:
            json.dump(report, fh, indent=2)
    else:
        print("MP4 ENCODE FAILED:", r.stderr[-500:])
print("verify.json written")
