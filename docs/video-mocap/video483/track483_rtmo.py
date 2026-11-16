#!/usr/bin/env python3
"""Video 483 full re-track with RTMO-m (one-stage multi-person pose).

Why RTMO: measured on 9 sample frames vs YOLOv8n-pose / YOLOv8m-pose —
complete skeletons (>=10 kpts >=0.5) 29 vs 19/20; pile-up f150-300 11 vs 6/7;
recovery f450 7 vs 4/3; hold 11 vs 9/10. RTMO SPLITS the hold pair at f700
(visually verified: two distinct heads/legs) where YOLO only duplicates
one chimera skeleton (bt207/bt252 noses within 0.01). Temporal stability:
median frame-to-frame joint jump 10.2px (hold) / 12.6px (pile-up) vs
YOLO W4 41.3px — 3-4x steadier, so the v3 cleaner keeps far more.
Speed ~0.8s/frame CPU -> 945 frames ~13 min. Licence: Apache 2.0 (MMPose).

Writes v483_pose_rtmo_raw.json in the SAME format as
v483_pose_yolo_raw.json (track_id, box_conf, box, kpts, hip_cx/cy,
sh_cx/cy, nose_x/y, bbox_h/w/cx) so the existing assignment pipeline
(rtmo_assign.py, a copy of yolo_assign.py with RTMO anchors) runs
unchanged. track_id here = a first-pass greedy fragment id (hip-centre
0.10 + shoulder agreement 0.18, coast 15) — the assignment script does
its own greedy matching on top and uses track_id only for the audience
filter, anchor identification and bookkeeping.
"""
import json
import math
import os
import time

import cv2
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "v483_h264.mp4")
OUT = os.path.join(BASE, "v483_pose_rtmo_raw.json")
MODEL = os.path.join(BASE, "rtmo-m", "end2end.onnx")
W, H = 1708, 932
SCORE_THR = 0.3      # person-detection score threshold (same as the sample tests)
KPT_MIN = 0.5        # keypoint counted as visible
DET_MIN_KPTS = 4     # a detection needs >=4 visible kpts to be kept
MATCH_DIST = 0.10    # hip-centre gate (normalised), same as yolo_assign Stage 1
SHOULDER_AGREE = 0.18
COAST = 15
PAD = 0.10           # extent-box padding, fraction of box size


def centre(kpts, scores, idxs):
    pts = [kpts[j] for j in idxs if scores[j] >= KPT_MIN]
    if not pts:
        return None
    return (float(np.mean([p[0] for p in pts])) / W,
            float(np.mean([p[1] for p in pts])) / H)


def main():
    from rtmlib import RTMO
    m = RTMO(MODEL, model_input_size=(640, 640), score_thr=SCORE_THR)
    cap = cv2.VideoCapture(VIDEO)
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    assert n_frames == 945, n_frames
    # first-pass greedy fragment matching state
    frags = {}  # fid -> {hip, sh, last_frame}
    next_fid = 1
    data = []
    t0 = time.time()
    for fi in range(n_frames):
        ok, img = cap.read()
        assert ok, fi
        kpts, scores = m(img)
        dets = []
        for i in range(len(kpts)):
            vis = [j for j in range(17) if scores[i][j] >= KPT_MIN]
            if len(vis) < DET_MIN_KPTS:
                continue
            kp = [[float(kpts[i][j][0]) / W, float(kpts[i][j][1]) / H,
                   float(scores[i][j])] for j in range(17)]
            hip = centre(kpts[i], scores[i], (11, 12))
            sh = centre(kpts[i], scores[i], (5, 6))
            if hip is None:
                hip = centre(kpts[i], scores[i], tuple(vis))
            if sh is None:
                sh = centre(kpts[i], scores[i], tuple(vis))
            xs = [kpts[i][j][0] for j in vis]
            ys = [kpts[i][j][1] for j in vis]
            x0, x1 = min(xs), max(xs)
            y0, y1 = min(ys), max(ys)
            pw, ph = (x1 - x0) * PAD, (y1 - y0) * PAD
            x0 = max(0.0, (x0 - pw) / W)
            x1 = min(1.0, (x1 + pw) / W)
            y0 = max(0.0, (y0 - ph) / H)
            y1 = min(1.0, (y1 + ph) / H)
            nose = kp[0] if scores[i][0] >= KPT_MIN else [0.0, 0.0]
            dets.append({
                "kpts": [[round(x, 4), round(y, 4), round(c, 3)] for x, y, c in kp],
                "hip_cx": round(hip[0], 4), "hip_cy": round(hip[1], 4),
                "sh_cx": round(sh[0], 4), "sh_cy": round(sh[1], 4),
                "nose_x": round(nose[0], 4), "nose_y": round(nose[1], 4),
                "box": [round(float(x0), 4), round(float(y0), 4), round(float(x1), 4), round(float(y1), 4)],
                "bbox_h": round(float(y1 - y0), 4), "bbox_w": round(float(x1 - x0), 4),
                "bbox_cx": round(float((x0 + x1) / 2), 4),
                "box_conf": round(float(np.mean([scores[i][j] for j in vis])), 3),
                "_hip": hip, "_sh": sh,
            })
        # greedy match to live fragments
        cand = {fid: fr for fid, fr in frags.items() if fi - fr["last_frame"] <= COAST}
        pairs = []
        for fid, fr in cand.items():
            for di, det in enumerate(dets):
                d_hip = math.hypot(fr["hip"][0] - det["_hip"][0], fr["hip"][1] - det["_hip"][1])
                if d_hip > MATCH_DIST:
                    continue
                d_sh = math.hypot(fr["sh"][0] - det["_sh"][0], fr["sh"][1] - det["_sh"][1])
                if d_sh > SHOULDER_AGREE:
                    continue
                pairs.append((d_hip, fid, di))
        pairs.sort()
        used_f, used_d = set(), set()
        for _, fid, di in pairs:
            if fid in used_f or di in used_d:
                continue
            used_f.add(fid)
            used_d.add(di)
            dets[di]["track_id"] = fid
            frags[fid]["hip"] = dets[di]["_hip"]
            frags[fid]["sh"] = dets[di]["_sh"]
            frags[fid]["last_frame"] = fi
        for di, det in enumerate(dets):
            if di in used_d:
                continue
            fid = next_fid
            next_fid += 1
            det["track_id"] = fid
            frags[fid] = {"hip": det["_hip"], "sh": det["_sh"], "last_frame": fi}
        for det in dets:
            det.pop("_hip", None)
            det.pop("_sh", None)
        data.append({"frame": fi, "t": round(fi / 30.0, 3), "n": len(dets), "dets": dets})
        if (fi + 1) % 100 == 0:
            el = time.time() - t0
            print(f"frame {fi+1}/945 ({el:.0f}s, {el/(fi+1):.2f}s/f, "
                  f"fragments so far: {next_fid-1})", flush=True)
    cap.release()
    raw = {"video": "v483.mp4", "frames": n_frames, "fps": 30, "w": W, "h": H,
           "model": "rtmo-m_16xb16-600e_body7-640x640 (Apache 2.0, MMPose)",
           "conf": SCORE_THR, "imgsz": 640, "tracker": "rtmo-greedy-frag",
           "data": data}
    with open(OUT, "w") as f:
        json.dump(raw, f, default=float)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} B, {next_fid-1} fragments, "
          f"{time.time()-t0:.0f}s total)", flush=True)


if __name__ == "__main__":
    main()
