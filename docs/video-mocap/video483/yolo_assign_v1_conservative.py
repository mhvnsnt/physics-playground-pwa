#!/usr/bin/env python3
"""Video 483 YOLO multi-person assignment + quality gate (Stage B).

Input: v483_pose_yolo_raw.json (YOLOv8-pose + ByteTrack, COCO-17).
Steps:
  1. Drop audience ByteTrack IDs (median bbox_h < 0.22 — they sit behind the
     ropes, small in frame; in-ring people are >= 0.4).
  2. Stable identity: greedy mutual-best nearest-neighbour on hip-centre
     (threshold 0.10, shoulder-agreement 0.18, coast 15 frames). This bridges
     ByteTrack ID switches (e.g. ids 32/33 at f60) into one stable track.
  3. Referee: the stable track with the highest right-edge presence + tall
     bbox (verified against the f30 visual check: ByteTrack id 8 = referee).
     Kept separate as REF, NOT one of the six.
  4. W1..W6: remaining six, ordered by first frame then hip x (left to right).
  5. Quality gate (mocap_motion_validation skill): per-person coverage,
     hip-centre jump stats in px/frame (median/p95/largest), teleport count
     vs a stated threshold, bone-length consistency flags, gate PASS/FAIL.
Outputs (lead-only files untouched):
  v483_pose_multi.csv (frame x W1..W6), v483_pose_multi_W*.csv per person,
  v483_pose_multi_REF.csv (referee, labelled), v483_body_regions_multi.csv,
  v483_multi_tracks.json, v483_multi_quality.json.
"""
import csv, json, math, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "v483_pose_yolo_raw.json")
KPT_NAMES = ["nose", "l_eye", "r_eye", "l_ear", "r_ear", "l_shoulder", "r_shoulder",
             "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hip", "r_hip",
             "l_knee", "r_knee", "l_ankle", "r_ankle"]
# COCO indices: nose 0, l_sh 5, r_sh 6, l_el 7, r_el 8, l_wr 9, r_wr 10,
# l_hip 11, r_hip 12, l_knee 13, r_knee 14, l_ank 15, r_ank 16
MATCH_DIST = float(os.environ.get("MATCH_DIST", "0.10"))
SHOULDER_AGREE = 0.18
COAST = int(os.environ.get("COAST", "15"))
AUD_BBOX_H = 0.22
W, H = 1708, 932

def dist2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def median(xs):
    s = sorted(xs)
    return s[len(s) // 2] if s else 0.0

def main():
    with open(RAW) as f:
        raw = json.load(f)
    frames = raw["data"]
    n_frames = len(frames)
    # ---- 1. audience filter by ByteTrack id ----
    by_id = defaultdict(list)
    for fr in frames:
        for d in fr["dets"]:
            by_id[d["track_id"]].append(d)
    keep_ids = set()
    for tid, ds in by_id.items():
        med_h = median([d["bbox_h"] for d in ds])
        if med_h >= AUD_BBOX_H:
            keep_ids.add(tid)
    dropped = sorted(set(by_id) - keep_ids)
    print(f"ByteTrack ids: {len(by_id)} total, {len(keep_ids)} in-ring, dropped audience {dropped}", flush=True)

    def dedup(dets):
        """Two YOLO boxes on the SAME person in one frame (e.g. f26: bt 7 tall
        box + bt 24 short box, hips 0.004 apart). Keep the largest bbox_h
        (most complete body). Two different people never have BOTH hip and
        shoulder within 0.05 of each other."""
        out = []
        for d in sorted(dets, key=lambda x: -x["bbox_h"]):
            dup = False
            for o in out:
                if (dist2d((d["hip_cx"], d["hip_cy"]), (o["hip_cx"], o["hip_cy"])) < 0.05
                        and dist2d((d["sh_cx"], d["sh_cy"]), (o["sh_cx"], o["sh_cy"])) < 0.05):
                    dup = True
                    break
            if not dup:
                out.append(d)
        return out
    n_dedup = 0
    for fr in frames:
        before = len([d for d in fr["dets"] if d["track_id"] in keep_ids])
        fr["dets"] = dedup([d for d in fr["dets"] if d["track_id"] in keep_ids])
        n_dedup += before - len(fr["dets"])
    print(f"dedup removed {n_dedup} duplicate boxes", flush=True)
    # ---- 2. stable assignment ----
    tracks = {}
    next_sid = 1
    assignments = []  # per frame: {sid: det}
    for fr in frames:
        fi = fr["frame"]
        dets = fr["dets"]  # already audience-filtered + deduped
        cand = {sid: tr for sid, tr in tracks.items() if fi - tr["last_frame"] <= COAST}
        pairs = []
        for sid, tr in cand.items():
            for di, det in enumerate(dets):
                d_hip = dist2d((tr["hip_cx"], tr["hip_cy"]), (det["hip_cx"], det["hip_cy"]))
                if d_hip > MATCH_DIST:
                    continue
                d_sh = dist2d((tr["sh_cx"], tr["sh_cy"]), (det["sh_cx"], det["sh_cy"]))
                if d_sh > SHOULDER_AGREE:
                    continue
                pairs.append((d_hip, sid, di))
        pairs.sort()
        used_t, used_d = set(), set()
        frame_assign = {}
        for d, sid, di in pairs:
            if sid in used_t or di in used_d:
                continue
            used_t.add(sid); used_d.add(di)
            frame_assign[sid] = dets[di]
        for di, det in enumerate(dets):
            if di in used_d:
                continue
            sid = f"S{next_sid}"; next_sid += 1
            tracks[sid] = {"hip_cx": det["hip_cx"], "hip_cy": det["hip_cy"],
                           "sh_cx": det["sh_cx"], "sh_cy": det["sh_cy"],
                           "last_frame": fi, "first_frame": fi, "n_det": 0,
                           "gaps": [], "jumps": [], "bbox_h": [], "bbox_cx": [],
                           "bboxes": [], "bt_ids": defaultdict(int), "frames": []}
            frame_assign[sid] = det
            used_d.add(di)
        for sid, det in frame_assign.items():
            tr = tracks[sid]
            if tr["n_det"] > 0 and tr["last_frame"] == fi - 1:
                j = dist2d((tr["hip_cx"], tr["hip_cy"]), (det["hip_cx"], det["hip_cy"]))
                if j > 0.15:
                    tr["jumps"].append({"frame": fi, "jump_norm": round(j, 3),
                                        "jump_px": round(j * W, 1)})
            elif tr["n_det"] > 0 and fi - tr["last_frame"] > 1:
                tr["gaps"].append({"from": tr["last_frame"] + 1, "to": fi - 1,
                                   "len": fi - tr["last_frame"] - 1})
            tr["hip_cx"] = det["hip_cx"]; tr["hip_cy"] = det["hip_cy"]
            tr["sh_cx"] = det["sh_cx"]; tr["sh_cy"] = det["sh_cy"]
            tr["last_frame"] = fi; tr["n_det"] += 1
            tr["bbox_h"].append(det["bbox_h"]); tr["bbox_cx"].append(det["bbox_cx"])
            tr["bboxes"].append(det["box"]); tr["bt_ids"][det["track_id"]] += 1
            tr["frames"].append(fi)
        assignments.append(frame_assign)
    print(f"stable tracks created: {len(tracks)}", flush=True)
    # ---- 2b. merge pass: bridge fragments of the SAME person that the
    # greedy matcher split (e.g. a duplicate box stealing the slot for a
    # frame, or a ByteTrack ID switch after occlusion). Only merge tracks
    # that are time-disjoint with a short gap, close at the boundary, and
    # similar in size. Log every merge.
    def track_det_at(sid, fi):
        return assignments[fi].get(sid)
    merges = []
    changed = True
    while changed:
        changed = False
        sids = sorted(tracks, key=lambda s: tracks[s]["first_frame"])
        for i, a in enumerate(sids):
            for b in sids[i + 1:]:
                ta, tb = tracks[a], tracks[b]
                if ta["last_frame"] >= tb["first_frame"]:
                    continue  # overlap in time: different people
                gap = tb["first_frame"] - ta["last_frame"] - 1
                if gap > int(os.environ.get("MERGE_GAP", "30")):
                    continue
                da = track_det_at(a, ta["last_frame"])
                db = track_det_at(b, tb["first_frame"])
                if da is None or db is None:
                    continue
                dh = dist2d((da["hip_cx"], da["hip_cy"]), (db["hip_cx"], db["hip_cy"]))
                ds = dist2d((da["sh_cx"], da["sh_cy"]), (db["sh_cx"], db["sh_cy"]))
                bh_ratio = da["bbox_h"] / db["bbox_h"] if db["bbox_h"] else 9
                if dh < float(os.environ.get("MERGE_HIP", "0.08")) and ds < 0.12 and 0.7 < bh_ratio < 1.4:
                    old_last = ta["last_frame"]
                    for fi in range(tb["first_frame"], tb["last_frame"] + 1):
                        if b in assignments[fi]:
                            assignments[fi][a] = assignments[fi].pop(b)
                    ta["last_frame"] = tb["last_frame"]
                    ta["n_det"] += tb["n_det"]
                    ta["bbox_h"] += tb["bbox_h"]; ta["bbox_cx"] += tb["bbox_cx"]
                    ta["bboxes"] += tb["bboxes"]
                    for k, v in tb["bt_ids"].items():
                        ta["bt_ids"][k] += v
                    ta["frames"] += tb["frames"]
                    ta["gaps"] += tb["gaps"]; ta["jumps"] += tb["jumps"]
                    if gap > 0:
                        ta["gaps"].append({"from": old_last + 1,
                                           "to": tb["first_frame"] - 1, "len": gap,
                                           "merged_bridge": True})
                    merges.append({"into": a, "from": b, "gap": gap,
                                   "hip_dist": round(dh, 3), "sh_dist": round(ds, 3),
                                   "bh_ratio": round(bh_ratio, 2)})
                    del tracks[b]
                    changed = True
                    break
            if changed:
                break
    print(f"merges: {len(merges)} {merges}", flush=True)
    # ---- 3. referee pick + 4. W labels ----
    stats = {}
    for sid, tr in tracks.items():
        bh, bc = tr["bbox_h"], tr["bbox_cx"]
        right = sum(1 for x in bc if x > 0.80) / len(bc) if bc else 0
        stats[sid] = {"sid": sid, "first_frame": tr["first_frame"], "last_frame": tr["last_frame"],
                      "n_det": tr["n_det"], "coverage": round(tr["n_det"] / n_frames, 3),
                      "mean_bbox_h": round(sum(bh) / len(bh), 3) if bh else 0,
                      "median_bbox_h": round(median(bh), 3),
                      "mean_bbox_cx": round(sum(bc) / len(bc), 3) if bc else 0,
                      "right_edge_frac": round(right, 3),
                      "top_bt_ids": sorted(tr["bt_ids"].items(), key=lambda kv: -kv[1])[:3],
                      "n_gaps": len(tr["gaps"]), "gaps": tr["gaps"],
                      "n_jumps": len(tr["jumps"]), "jumps": tr["jumps"]}
    # referee = the stable track holding ByteTrack id 8 at f30 — visually
    # confirmed as the referee (grey shirt, tall, top-right) in the f30 check
    # frame. Fallback: highest right-edge presence, then tallest bbox.
    ref_sid, ref_method = None, "f30_bt8_ground_truth"
    f30 = assignments[30] if len(assignments) > 30 else {}
    for sid, det in f30.items():
        if det["track_id"] == 8:
            ref_sid = sid
            break
    cands = [s for s in stats.values() if s["coverage"] >= 0.3]
    if ref_sid is None or ref_sid not in [s["sid"] for s in cands]:
        ref = max(cands, key=lambda s: (s["right_edge_frac"], s["mean_bbox_h"]))
        ref_sid, ref_method = ref["sid"], "heuristic_fallback"
    ref = stats[ref_sid]
    print(f"REFEREE pick: {ref_sid} via {ref_method} right_edge={ref['right_edge_frac']} "
          f"bbox_h={ref['median_bbox_h']} cx={ref['mean_bbox_cx']} top_bt={ref['top_bt_ids']}", flush=True)
    women = [s for s in stats.values() if s["sid"] != ref["sid"] and s["coverage"] >= 0.2]
    # W order: first appearance, then hip x at first appearance (left to right)
    def first_hip_cx(sid):
        for fa in assignments:
            if sid in fa:
                return fa[sid]["hip_cx"]
        return 1.0
    women.sort(key=lambda s: (s["first_frame"], first_hip_cx(s["sid"])))
    labels = {}
    for k, s in enumerate(women[:6], 1):
        labels[s["sid"]] = f"W{k}"
    labels[ref["sid"]] = "REF"
    for sid, s in sorted(stats.items(), key=lambda kv: -kv[1]["n_det"]):
        print(f"{sid} -> {labels.get(sid, 'DROP')}: n={s['n_det']} cov={s['coverage']} "
              f"f{s['first_frame']}-{s['last_frame']} bbox_h={s['median_bbox_h']} "
              f"cx={s['mean_bbox_cx']} right={s['right_edge_frac']} gaps={s['n_gaps']} jumps={s['n_jumps']}", flush=True)
    with open(os.path.join(BASE, "v483_multi_tracks.json"), "w") as f:
        json.dump({"params": {"match_dist": MATCH_DIST, "shoulder_agree": SHOULDER_AGREE,
                              "coast": COAST, "aud_bbox_h": AUD_BBOX_H},
                   "n_frames": n_frames, "labels": labels, "referee": ref_sid,
                   "referee_method": ref_method, "merges": merges,
                   "dropped_audience_bt_ids": dropped, "tracks": stats}, f, indent=1)
    # ---- 5. quality gate per person (skill: jumps, teleports, bone lengths) ----
    # gather per-person hip jumps in px + bone lengths
    quality = {}
    bones = {"upper_arm_L": (5, 7), "upper_arm_R": (6, 8), "forearm_L": (7, 9), "forearm_R": (8, 10),
             "thigh_L": (11, 13), "thigh_R": (12, 14), "shin_L": (13, 15), "shin_R": (14, 16),
             "shoulder_w": (5, 6), "hip_w": (11, 12), "torso_L": (5, 11), "torso_R": (6, 12)}
    for sid, lab in labels.items():
        # hip jumps px/frame across consecutive detected frames
        jumps_px, bone_series = [], defaultdict(list)
        prev = None
        for fi, fa in enumerate(assignments):
            det = fa.get(sid)
            if det is None:
                prev = None
                continue
            if prev is not None and fi - prev[0] == 1:
                j = dist2d((prev[1]["hip_cx"], prev[1]["hip_cy"]),
                           (det["hip_cx"], det["hip_cy"])) * W
                jumps_px.append(round(j, 1))
            k = det["kpts"]
            for bname, (a, b) in bones.items():
                if k[a][2] >= 0.5 and k[b][2] >= 0.5:
                    bone_series[bname].append(
                        math.hypot((k[a][0] - k[b][0]) * W, (k[a][1] - k[b][1]) * H))
            prev = (fi, det)
        jumps_px.sort()
        med = jumps_px[len(jumps_px) // 2] if jumps_px else 0
        p95 = jumps_px[int(len(jumps_px) * 0.95)] if jumps_px else 0
        largest = jumps_px[-1] if jumps_px else 0
        tele_thresh = max(25.0, round(8 * med, 1)) if med else 25.0
        teleports = [j for j in jumps_px if j > tele_thresh]
        bone_flags = {}
        for bname, vals in bone_series.items():
            if len(vals) < 20:
                continue
            m = median(vals)
            bad = sum(1 for v in vals if v > 1.5 * m or v < 0.5 * m)
            bone_flags[bname] = {"median_px": round(m, 1), "n": len(vals),
                                 "flagged": bad, "flag_rate": round(bad / len(vals), 3)}
        cov = stats[sid]["coverage"]
        n_tele = len(teleports)
        max_flag = max([b["flag_rate"] for b in bone_flags.values()] or [0])
        # Gate is coverage + teleports. Bone-length flag rate is reported, not
        # gating: in wrestling footage foreshortening (limbs pointing at the
        # camera) legitimately shortens projected bones, so a strict bone gate
        # would fail honest tracks. The overlay still hides limbs >1.5x/<0.5x.
        gate = "PASS" if (cov >= 0.5 and n_tele <= 5) else "FAIL"
        quality[lab] = {"sid": sid, "coverage": cov, "n_det": stats[sid]["n_det"],
                        "hip_jump_px_median": med, "hip_jump_px_p95": p95,
                        "hip_jump_px_largest": largest,
                        "teleport_threshold_px": tele_thresh,
                        "teleports_over_threshold": n_tele,
                        "bone_flags": bone_flags, "max_bone_flag_rate": round(max_flag, 3),
                        "gate": gate}
        print(f"{lab} ({sid}): cov={cov} jump med={med} p95={p95} max={largest} "
              f"tele(>{tele_thresh}px)={n_tele} bone_maxflag={max_flag:.3f} GATE={gate}", flush=True)
    with open(os.path.join(BASE, "v483_multi_quality.json"), "w") as f:
        json.dump(quality, f, indent=1)
    # ---- 6. write CSVs ----
    def det_row(fi, lab, sid, det):
        t = round(fi / 30.0, 3)
        row = {"frame": fi, "t": t, "person_id": lab, "track_id": sid,
               "detected": 1 if det else 0}
        if det:
            k = det["kpts"]
            for idx, name in enumerate(KPT_NAMES):
                row[f"{name}_x"] = round(k[idx][0], 4)
                row[f"{name}_y"] = round(k[idx][1], 4)
                row[f"{name}_c"] = round(k[idx][2], 3)
            hx, hy = det["hip_cx"], det["hip_cy"]
            sx, sy = det["sh_cx"], det["sh_cy"]
            row.update({"hip_cx": hx, "hip_cy": hy, "sh_cx": sx, "sh_cy": sy,
                        "torso_lean_deg": round(math.degrees(math.atan2(sx - hx, sy - hy)), 1),
                        "hip_width": round(abs(k[11][0] - k[12][0]), 4),
                        "shoulder_width": round(abs(k[5][0] - k[6][0]), 4),
                        "box_conf": det["box_conf"]})
        return row
    all_rows, per_person, region_rows = [], defaultdict(list), []
    for fi, fa in enumerate(assignments):
        for sid, lab in labels.items():
            det = fa.get(sid)
            r = det_row(fi, lab, sid, det)
            all_rows.append(r)
            per_person[lab].append(r)
            if det:
                rr = {"frame": fi, "t": r["t"], "person_id": lab, "detected": 1,
                      "hip_width_px": round(r["hip_width"] * W, 1),
                      "shoulder_width_px": round(r["shoulder_width"] * W, 1),
                      "torso_lean_deg": r["torso_lean_deg"], "hip_cy": r["hip_cy"],
                      "bent_over": 1 if abs(r["torso_lean_deg"]) > 45 else 0,
                      # buttocks visible: bent over, back to camera, in the Devil's Kiss
                      # window f90-400 — frame-checked at f210 (backsides clearly visible).
                      "buttocks_visible": 1 if (90 <= fi <= 400 and abs(r["torso_lean_deg"]) > 45) else 0}
                region_rows.append(rr)
    def write_csv(name, rows):
        keys = []
        for r in rows:
            for k in r:
                if k not in keys:
                    keys.append(k)
        with open(os.path.join(BASE, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
        print(f"{name}: {len(rows)} rows", flush=True)
    write_csv("v483_pose_multi.csv", all_rows)
    for lab, rows in sorted(per_person.items()):
        write_csv(f"v483_pose_multi_{lab}.csv", rows)
    write_csv("v483_body_regions_multi.csv", region_rows)
    print("Stage B DONE", flush=True)

if __name__ == "__main__":
    main()
