#!/usr/bin/env python3
"""Video 483 MULTI-POSE assignment (Stage B): raw detections -> stable per-person IDs.

Input: v483_pose_multi_raw.json (Stage A, num_poses=8 raw detections).
Method: greedy mutual-best nearest-neighbour on hip-centre (fallback shoulder
centre, then nose), threshold 0.10 normalised, shoulder-agreement check 0.18,
coast grace 15 frames. No continuity is faked: gaps, ambiguous matches and
hip jumps >0.15 are logged, never smoothed over.

Then: referee/audience filtering (by track stats + visual check), W1..W6
labelling, per-person CSVs + per-person body-region CSV + track summary JSON.
Lead-only results are NOT touched.
"""
import csv, json, math, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "v483_pose_multi_raw.json")
MATCH_DIST = 0.10      # normalised hip-centre distance for a match
SHOULDER_AGREE = 0.18  # shoulder-centre distance must be under this too
COAST = 15             # frames a track may go unseen before it closes
JUMP_FLAG = 0.15       # hip jump between consecutive detections = possible swap

POSE_NAMES = ["nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye", "r_eye_out",
              "l_ear", "r_ear", "l_mouth", "r_mouth", "l_shoulder", "r_shoulder",
              "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_pinky", "r_pinky",
              "l_index", "r_index", "l_thumb", "r_thumb", "l_hip", "r_hip",
              "l_knee", "r_knee", "l_ankle", "r_ankle", "l_heel", "r_heel",
              "l_foot", "r_foot"]

def anchor(det):
    """(hip_cx, hip_cy, sh_cx, sh_cy, nose_x, nose_y) — hip first."""
    return (det["hip_cx"], det["hip_cy"], det["sh_cx"], det["sh_cy"],
            det["nose_x"], det["nose_y"])

def dist2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def main():
    with open(RAW) as f:
        raw = json.load(f)
    frames = raw["data"]
    n_frames = len(frames)
    # track state: tid -> {anchor(hip), sh, last_frame, missed, first, n_det, gaps[], jumps[]}
    tracks = {}
    next_tid = 1
    # assignments[frame] = {tid: det}
    assignments = []
    ambiguous = []  # (frame, tid, det_idx, best_d, second_d)
    for fr in frames:
        fi = fr["frame"]
        dets = fr["dets"]
        # candidate tracks: seen within COAST frames
        cand = {tid: tr for tid, tr in tracks.items() if fi - tr["last_frame"] <= COAST}
        pairs = []
        for tid, tr in cand.items():
            for di, det in enumerate(dets):
                d_hip = dist2d((tr["hip_cx"], tr["hip_cy"]), (det["hip_cx"], det["hip_cy"]))
                if d_hip > MATCH_DIST:
                    continue
                d_sh = dist2d((tr["sh_cx"], tr["sh_cy"]), (det["sh_cx"], det["sh_cy"]))
                if d_sh > SHOULDER_AGREE:
                    continue
                pairs.append((d_hip, tid, di))
        pairs.sort()
        used_t, used_d = set(), set()
        frame_assign = {}
        # second-best distances for ambiguity logging
        best_per_det = defaultdict(list)
        for d, tid, di in pairs:
            best_per_det[di].append((d, tid))
        for d, tid, di in pairs:
            if tid in used_t or di in used_d:
                continue
            used_t.add(tid); used_d.add(di)
            frame_assign[tid] = dets[di]
            lst = best_per_det[di]
            if len(lst) > 1 and lst[1][0] - lst[0][0] < 0.02:
                ambiguous.append({"frame": fi, "tid": tid, "det": di,
                                  "best": round(lst[0][0], 4), "second": round(lst[1][0], 4),
                                  "second_tid": lst[1][1]})
        # unmatched detections -> new tracks
        for di, det in enumerate(dets):
            if di in used_d:
                continue
            tid = f"T{next_tid}"; next_tid += 1
            tracks[tid] = {"hip_cx": det["hip_cx"], "hip_cy": det["hip_cy"],
                           "sh_cx": det["sh_cx"], "sh_cy": det["sh_cy"],
                           "last_frame": fi, "first_frame": fi, "n_det": 0,
                           "gaps": [], "jumps": [], "bbox_h": [], "bbox_cx": [],
                           "hip_cx_hist": [], "frames": []}
            frame_assign[tid] = det
            used_d.add(di)
        # update track state
        for tid, det in frame_assign.items():
            tr = tracks[tid]
            if tr["n_det"] > 0 and tr["last_frame"] == fi - 1:
                j = dist2d((tr["hip_cx"], tr["hip_cy"]), (det["hip_cx"], det["hip_cy"]))
                if j > JUMP_FLAG:
                    tr["jumps"].append({"frame": fi, "jump": round(j, 3)})
            elif tr["n_det"] > 0 and fi - tr["last_frame"] > 1:
                tr["gaps"].append({"from": tr["last_frame"] + 1, "to": fi - 1,
                                   "len": fi - tr["last_frame"] - 1})
            tr["hip_cx"] = det["hip_cx"]; tr["hip_cy"] = det["hip_cy"]
            tr["sh_cx"] = det["sh_cx"]; tr["sh_cy"] = det["sh_cy"]
            tr["last_frame"] = fi; tr["n_det"] += 1
            tr["bbox_h"].append(det["bbox_h"]); tr["bbox_cx"].append(det["bbox_cx"])
            tr["hip_cx_hist"].append(det["hip_cx"]); tr["frames"].append(fi)
        assignments.append(frame_assign)
        if fi % 120 == 0:
            print(f"frame {fi} dets={len(dets)} assigned={len(frame_assign)} tracks={len(tracks)}", flush=True)
    # close-out: tracks unseen at the end
    print(f"total tracks created: {len(tracks)}", flush=True)
    # ---- track stats + referee/audience scoring ----
    def mean(xs):
        return sum(xs) / len(xs) if xs else 0.0
    summary = {}
    for tid, tr in tracks.items():
        bh = tr["bbox_h"]; bc = tr["bbox_cx"]
        right_edge = sum(1 for x in bc if x > 0.80) / len(bc) if bc else 0
        summary[tid] = {
            "track_id": tid, "first_frame": tr["first_frame"], "last_frame": tr["last_frame"],
            "n_det": tr["n_det"], "coverage": round(tr["n_det"] / n_frames, 3),
            "mean_bbox_h": round(mean(bh), 3), "median_bbox_h": round(sorted(bh)[len(bh)//2], 3) if bh else 0,
            "mean_bbox_cx": round(mean(bc), 3), "right_edge_frac": round(right_edge, 3),
            "mean_hip_cx": round(mean(tr["hip_cx_hist"]), 3),
            "n_gaps": len(tr["gaps"]), "gaps": tr["gaps"][:20],
            "n_jumps": len(tr["jumps"]), "jumps": tr["jumps"][:20],
        }
    for tid, s in sorted(summary.items(), key=lambda kv: -kv[1]["n_det"]):
        print(f"{tid}: n={s['n_det']} cov={s['coverage']} f{s['first_frame']}-{s['last_frame']} "
              f"bbox_h med={s['median_bbox_h']} cx={s['mean_bbox_cx']} right={s['right_edge_frac']} "
              f"gaps={s['n_gaps']} jumps={s['n_jumps']}", flush=True)
    print(f"ambiguous matches: {len(ambiguous)}", flush=True)
    with open(os.path.join(BASE, "v483_multi_assign_raw.json"), "w") as f:
        json.dump({"params": {"match_dist": MATCH_DIST, "shoulder_agree": SHOULDER_AGREE,
                              "coast": COAST, "jump_flag": JUMP_FLAG},
                   "n_frames": n_frames, "n_tracks": len(tracks),
                   "tracks": summary, "ambiguous": ambiguous}, f, indent=1)
    # save assignments (track_id -> det per frame) for the labelling step
    serial = []
    for fi, fa in enumerate(assignments):
        serial.append({"frame": fi, "assign": {tid: det for tid, det in fa.items()}})
    with open(os.path.join(BASE, "v483_multi_assignments.json"), "w") as f:
        json.dump(serial, f)
    print("wrote v483_multi_assign_raw.json + v483_multi_assignments.json", flush=True)

if __name__ == "__main__":
    main()
