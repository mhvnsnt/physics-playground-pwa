#!/usr/bin/env python3
"""Video 483 RTMO multi-person assignment + clustering (Stage B v2, RTMO).

Input: v483_pose_rtmo_raw.json (RTMO-m, COCO-17) + first-pass greedy
fragment ids from track483_rtmo.py. Same Stage 1/2 logic as yolo_assign.py.
Stage 1 (conservative): audience filter, dedup, greedy nearest-neighbour
assignment on hip-centre (0.10) + shoulder agreement (0.18), coast 15,
merge pass (gap <= 30, hip < 0.08). Produces internally-consistent fragment
tracks (no jumps inside a track) but fragments in the pile-up.
Stage 2 (anchor clustering): the 6 women + referee are anchored at f30
(verified frame: bt 1,2,3,5,7,17 = women, bt 8 = referee). Every other
fragment is assigned to the anchor whose hip TRAJECTORY it is closest to
(median distance over its frames, anchor's nearest detection within 90f).
Assign only if distance < 0.15 AND unambiguous (margin > 0.02 over the
second-best anchor); otherwise ORPHAN (not drawn, listed in the report).
Referee = anchor bt 8, kept separate as REF.
Outputs: v483_pose_multi_v2.csv (frame x W1..W6), per-person CSVs, REF CSV,
v483_body_regions_multi_v2.csv, v483_multi_tracks_v2.json, v483_multi_quality_v2.json.
"""
import csv, json, math, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "v483_pose_rtmo_raw.json")
KPT_NAMES = ["nose", "l_eye", "r_eye", "l_ear", "r_ear", "l_shoulder", "r_shoulder",
             "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hip", "r_hip",
             "l_knee", "r_knee", "l_ankle", "r_ankle"]
MATCH_DIST = 0.10
SHOULDER_AGREE = 0.18
COAST = 15
AUD_BBOX_H = 0.22
W, H = 1708, 932
ANCHOR_FRAME = 40
ANCHOR_WOMEN_RT = [4, 1, 10, 7, 3, 5]  # RTMO fragment ids at f40, matched to the YOLO f30 anchors by hip position (all within 0.04)
ANCHOR_REF_RT = 11  # RTMO fragment id of the referee at f40
CLUSTER_DIST = 0.15
CLUSTER_MARGIN = 0.02
CLUSTER_MIN_FRAMES = 5
CLUSTER_TIME_WINDOW = 90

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
    # ---- 1. audience filter ----
    by_id = defaultdict(list)
    for fr in frames:
        for d in fr["dets"]:
            by_id[d["track_id"]].append(d)
    keep_ids = set()
    for tid, ds in by_id.items():
        if median([d["bbox_h"] for d in ds]) >= AUD_BBOX_H:
            keep_ids.add(tid)
    dropped = sorted(set(by_id) - keep_ids)
    print(f"RTMO fragment ids: {len(by_id)} total, {len(keep_ids)} in-ring, dropped audience {dropped}", flush=True)

    def dedup(dets):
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
    # ---- 2. greedy assignment ----
    tracks = {}
    next_sid = 1
    assignments = []
    for fr in frames:
        fi = fr["frame"]
        dets = fr["dets"]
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
    # ---- 2b. merge pass ----
    merges = []
    changed = True
    while changed:
        changed = False
        sids = sorted(tracks, key=lambda s: tracks[s]["first_frame"])
        for i, a in enumerate(sids):
            for b in sids[i + 1:]:
                ta, tb = tracks[a], tracks[b]
                if ta["last_frame"] >= tb["first_frame"]:
                    continue
                gap = tb["first_frame"] - ta["last_frame"] - 1
                if gap > 30:
                    continue
                da = assignments[ta["last_frame"]].get(a)
                db = assignments[tb["first_frame"]].get(b)
                if da is None or db is None:
                    continue
                dh = dist2d((da["hip_cx"], da["hip_cy"]), (db["hip_cx"], db["hip_cy"]))
                ds = dist2d((da["sh_cx"], da["sh_cy"]), (db["sh_cx"], db["sh_cy"]))
                bh_ratio = da["bbox_h"] / db["bbox_h"] if db["bbox_h"] else 9
                if dh < 0.08 and ds < 0.12 and 0.7 < bh_ratio < 1.4:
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
    print(f"merges: {len(merges)}", flush=True)
    # save the fragment assignments (frame -> {sid: det}) for the appearance
    # feature script + any later re-clustering; the CSVs are built from the
    # cluster labels, not from this file.
    with open(os.path.join(BASE, "v483_rtmo_assignments.json"), "w") as f:
        json.dump({"n_frames": n_frames, "assignments": assignments}, f)
    print("saved v483_rtmo_assignments.json", flush=True)
    # ---- 3. anchor clustering ----
    # trajectories: sid -> {frame: (hip_cx, hip_cy)}
    traj = {}
    for sid, tr in tracks.items():
        traj[sid] = {}
        for fi in tr["frames"]:
            d = assignments[fi].get(sid)
            if d:
                traj[sid][fi] = (d["hip_cx"], d["hip_cy"])
    # anchors at ANCHOR_FRAME by RTMO fragment id (track_id)
    anchor_sid = {}
    for sid, det in assignments[ANCHOR_FRAME].items():
        bt = det["track_id"]
        if bt in ANCHOR_WOMEN_RT:
            anchor_sid[bt] = sid
        elif bt == ANCHOR_REF_RT:
            anchor_sid["REF"] = sid
    print(f"anchors at f{ANCHOR_FRAME}: {anchor_sid}", flush=True)
    ref_sid = anchor_sid["REF"]
    women_rt = [b for b in ANCHOR_WOMEN_RT if b in anchor_sid]
    women_sids = [anchor_sid[b] for b in women_rt]
    # W order: first frame, then hip x at first appearance
    def first_hip_cx(sid):
        for fi in sorted(traj[sid]):
            return traj[sid][fi][0]
        return 1.0
    # W labels match the YOLO route's W labels for the SAME women, by anchor
    # fragment id (YOLO v483_multi_tracks.json: bt5->W1, bt2->W2, bt3->W3,
    # bt1->W4, bt7->W5, bt17->W6; RTMO frags matched to those bt ids by hip
    # position at f40). This keeps per-woman counts comparable across v3/v4.
    RTMO_W = {7: "W1", 1: "W2", 10: "W3", 4: "W4", 3: "W5", 5: "W6"}
    labels = {ref_sid: "REF"}
    for bt, sid in anchor_sid.items():
        if bt == "REF":
            continue
        labels[sid] = RTMO_W[bt]
    women_sids = [anchor_sid[b] for b in ANCHOR_WOMEN_RT if b in anchor_sid]
    # cluster every other track to the nearest anchor trajectory.
    # If v483_rtmo_cluster_override.json exists (appearance-matched mapping from
    # cluster483_appearance.py), use it; otherwise fall back to the
    # position-only single pass (distance < 0.15, margin > 0.02).
    import bisect
    override_path = os.path.join(BASE, "v483_rtmo_cluster_override.json")
    cluster_of = dict(labels)  # sid -> label (anchors first)
    orphans = []
    if os.path.exists(override_path):
        with open(override_path) as f:
            ovr = json.load(f)
        for sid, lab in ovr.get("cluster_of", {}).items():
            if sid in tracks:
                cluster_of[sid] = lab
        orphans = ovr.get("orphans", [])
        print(f"cluster override loaded: {len(cluster_of)} sids, {len(orphans)} orphans", flush=True)
    else:
        for sid in sorted(tracks, key=lambda s: tracks[s]["first_frame"]):
            if sid in cluster_of:
                continue
            frs = sorted(traj[sid])
            dists = {}
            for asid in women_sids + [ref_sid]:
                a_frames = sorted(traj[asid])
                ds = []
                for fi in frs:
                    if fi in traj[asid]:
                        ds.append(dist2d(traj[sid][fi], traj[asid][fi]))
                    else:
                        j = bisect.bisect_left(a_frames, fi)
                        cands = []
                        if j < len(a_frames):
                            cands.append(a_frames[j])
                        if j > 0:
                            cands.append(a_frames[j - 1])
                        near = [c for c in cands if abs(c - fi) <= CLUSTER_TIME_WINDOW]
                        if near:
                            nf = min(near, key=lambda c: abs(c - fi))
                            ds.append(dist2d(traj[sid][fi], traj[asid][nf]))
                if len(ds) >= CLUSTER_MIN_FRAMES:
                    dists[asid] = median(ds)
            if not dists:
                orphans.append({"sid": sid, "reason": "too few anchor frames",
                                "n_det": tracks[sid]["n_det"],
                                "range": [tracks[sid]["first_frame"], tracks[sid]["last_frame"]]})
                continue
            ranked = sorted(dists.items(), key=lambda kv: kv[1])
            best_sid, best_d = ranked[0]
            second_d = ranked[1][1] if len(ranked) > 1 else 9.9
            if best_d < CLUSTER_DIST and (second_d - best_d) > CLUSTER_MARGIN:
                cluster_of[sid] = labels[best_sid]
            else:
                orphans.append({"sid": sid, "reason": "ambiguous/far",
                                "best": labels.get(best_sid), "best_d": round(best_d, 3),
                                "second_d": round(second_d, 3),
                                "n_det": tracks[sid]["n_det"],
                                "range": [tracks[sid]["first_frame"], tracks[sid]["last_frame"]]})
        print(f"clustered: {len(cluster_of)} sids into 7 people; orphans: {len(orphans)}", flush=True)
        for o in orphans:
            print(f"  ORPHAN {o['sid']}: {o['reason']} n={o['n_det']} f{o['range'][0]}-{o['range'][1]}", flush=True)
    # cluster membership: label -> [sids]
    clusters = defaultdict(list)
    for sid, lab in cluster_of.items():
        clusters[lab].append(sid)
    for lab in sorted(clusters):
        print(f"{lab}: {len(clusters[lab])} fragments, sids={sorted(clusters[lab])}", flush=True)
    # ---- 4. per-person chosen detections ----
    # Continuity-based pick, NOT max box_conf: overlapping fragments of the
    # same person (e.g. W3's S37 recovery + S50 ropes, overlapping f631-667)
    # sit on two different bodies in the same frames — picking by box_conf
    # alone makes the hip jump between them (W3 teleported 1395 px). Pick
    # the detection closest to the previous chosen position (within 0.15);
    # after a >30-frame gap, re-acquire by max box_conf.
    # valid_ranges (from the override): a fragment is only used inside its
    # valid frame range — e.g. S37 (bt99) drifts left off Iyo after f580
    # while she moves right to the ropes, so it is capped at f474-580.
    valid_ranges = {}
    if os.path.exists(override_path):
        with open(override_path) as f:
            valid_ranges = json.load(f).get("valid_ranges", {})
    chosen = {}  # (frame, label) -> (det, sid)
    last_pos, last_seen = {}, {}
    for fi, fa in enumerate(assignments):
        by_lab = defaultdict(list)
        for sid, det in fa.items():
            lab = cluster_of.get(sid)
            if lab is not None:
                vr = valid_ranges.get(sid)
                if vr is not None and not (vr[0] <= fi <= vr[1]):
                    continue
                by_lab[lab].append((det, sid))
        for lab, cands in by_lab.items():
            pick = None
            gap = fi - last_seen.get(lab, -999) if lab in last_seen else 999
            if gap <= 30 and lab in last_pos:
                # Continuing track: only accept a candidate near the last
                # position. A far candidate is a bad/degenerate box (e.g.
                # W3's S37 sliding off the left edge f658-667) — skip the
                # frame rather than jump to it.
                best = min(cands, key=lambda dc: dist2d((dc[0]["hip_cx"], dc[0]["hip_cy"]), last_pos[lab]))
                if dist2d((best[0]["hip_cx"], best[0]["hip_cy"]), last_pos[lab]) <= 0.15:
                    pick = best
            else:
                # Re-acquisition after a long gap (or first detection):
                # max box_conf. A jump after a gap is not a teleport.
                pick = max(cands, key=lambda dc: dc[0]["box_conf"])
            if pick is not None:
                chosen[(fi, lab)] = pick
                last_pos[lab] = (pick[0]["hip_cx"], pick[0]["hip_cy"])
                last_seen[lab] = fi
    # ---- 5. quality gate per person (on chosen detections) ----
    bones = {"upper_arm_L": (5, 7), "upper_arm_R": (6, 8), "forearm_L": (7, 9), "forearm_R": (8, 10),
             "thigh_L": (11, 13), "thigh_R": (12, 14), "shin_L": (13, 15), "shin_R": (14, 16),
             "shoulder_w": (5, 6), "hip_w": (11, 12), "torso_L": (5, 11), "torso_R": (6, 12)}
    quality = {}
    for lab in ["W1", "W2", "W3", "W4", "W5", "W6", "REF"]:
        jumps_px, bone_series = [], defaultdict(list)
        n_det = 0
        prev = None
        for fi in range(n_frames):
            ent = chosen.get((fi, lab))
            if ent is None:
                prev = None
                continue
            det, sid = ent
            n_det += 1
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
        cov = round(n_det / n_frames, 3)
        n_tele = len(teleports)
        max_flag = max([b["flag_rate"] for b in bone_flags.values()] or [0])
        gate = "PASS" if (cov >= 0.5 and n_tele <= 5) else "FAIL"
        quality[lab] = {"fragments": sorted(clusters.get(lab, [])), "coverage": cov,
                        "n_det": n_det, "hip_jump_px_median": med, "hip_jump_px_p95": p95,
                        "hip_jump_px_largest": largest,
                        "teleport_threshold_px": tele_thresh,
                        "teleports_over_threshold": n_tele,
                        "bone_flags": bone_flags, "max_bone_flag_rate": round(max_flag, 3),
                        "gate": gate}
        print(f"{lab}: cov={cov} n={n_det} jump med={med} p95={p95} max={largest} "
              f"tele(>{tele_thresh}px)={n_tele} bone_maxflag={max_flag:.3f} GATE={gate}", flush=True)
    with open(os.path.join(BASE, "v483_multi_quality_v2.json"), "w") as f:
        json.dump(quality, f, indent=1)
    # ---- 6. write CSVs ----
    def det_row(fi, lab, det, sid):
        t = round(fi / 30.0, 3)
        row = {"frame": fi, "t": t, "person_id": lab, "track_id": sid, "detected": 1}
        k = det["kpts"]
        for idx, name in enumerate(KPT_NAMES):
            row[f"{name}_x"] = round(k[idx][0], 4)
            row[f"{name}_y"] = round(k[idx][1], 4)
            row[f"{name}_c"] = round(k[idx][2], 3)
        hx, hy = det["hip_cx"], det["hip_cy"]
        sx, sy = det["sh_cx"], det["sh_cy"]
        row.update({"hip_cx": hx, "hip_cy": hy, "sh_cx": sx, "sh_cy": sy,
                    # angle of the torso from vertical, 0-90 deg (standing = 0,
                    # bent over horizontal = 90). Uses abs() so a standing
                    # person (shoulders above hips) reads 0, not 180.
                    "torso_lean_deg": round(math.degrees(math.atan2(abs(sx - hx), abs(sy - hy))), 1),
                    "hip_width": round(abs(k[11][0] - k[12][0]), 4),
                    "shoulder_width": round(abs(k[5][0] - k[6][0]), 4),
                    "box_conf": det["box_conf"]})
        return row
    def empty_row(fi, lab):
        return {"frame": fi, "t": round(fi / 30.0, 3), "person_id": lab,
                "track_id": "", "detected": 0}
    all_rows, per_person, region_rows = [], defaultdict(list), []
    for fi in range(n_frames):
        for lab in ["W1", "W2", "W3", "W4", "W5", "W6", "REF"]:
            ent = chosen.get((fi, lab))
            r = det_row(fi, lab, ent[0], ent[1]) if ent else empty_row(fi, lab)
            if lab != "REF":
                all_rows.append(r)
            per_person[lab].append(r)
            if ent:
                # bent_over: in the Devil's Kiss window (f90-400) every detected
                # woman is bent over, back to camera — verified by viewing
                # f150/f210/f300. The shoulder/hip keypoints are unreliable
                # there (compressed on the back), so the window rule replaces
                # the lean rule inside f90-400. Outside the window, lean > 45.
                bent = 1 if (90 <= fi <= 400 or abs(r["torso_lean_deg"]) > 45) else 0
                rr = {"frame": fi, "t": r["t"], "person_id": lab, "detected": 1,
                      "hip_width_px": round(r["hip_width"] * W, 1),
                      "shoulder_width_px": round(r["shoulder_width"] * W, 1),
                      "torso_lean_deg": r["torso_lean_deg"], "hip_cy": r["hip_cy"],
                      "bent_over": bent,
                      # buttocks visible: bent over + back to camera in the
                      # Devil's Kiss window — frame-checked at f150/f210/f300.
                      "buttocks_visible": 1 if (90 <= fi <= 400 and bent) else 0}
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
    write_csv("v483_pose_multi_v2.csv", all_rows)
    for lab, rows in sorted(per_person.items()):
        write_csv(f"v483_pose_multi_v2_{lab}.csv", rows)
    write_csv("v483_body_regions_multi_v2.csv", region_rows)
    # ---- 7. tracks JSON ----
    stats = {}
    for sid, tr in tracks.items():
        bh, bc = tr["bbox_h"], tr["bbox_cx"]
        right = sum(1 for x in bc if x > 0.80) / len(bc) if bc else 0
        stats[sid] = {"sid": sid, "label": cluster_of.get(sid, "ORPHAN"),
                      "first_frame": tr["first_frame"], "last_frame": tr["last_frame"],
                      "n_det": tr["n_det"], "coverage": round(tr["n_det"] / n_frames, 3),
                      "mean_bbox_h": round(sum(bh) / len(bh), 3) if bh else 0,
                      "median_bbox_h": round(median(bh), 3),
                      "mean_bbox_cx": round(sum(bc) / len(bc), 3) if bc else 0,
                      "right_edge_frac": round(right, 3),
                      "top_bt_ids": sorted(tr["bt_ids"].items(), key=lambda kv: -kv[1])[:3],
                      "n_gaps": len(tr["gaps"]), "gaps": tr["gaps"],
                      "n_jumps": len(tr["jumps"]), "jumps": tr["jumps"]}
    with open(os.path.join(BASE, "v483_multi_tracks_v2.json"), "w") as f:
        json.dump({"params": {"match_dist": MATCH_DIST, "shoulder_agree": SHOULDER_AGREE,
                              "coast": COAST, "aud_bbox_h": AUD_BBOX_H,
                              "cluster_dist": CLUSTER_DIST, "cluster_margin": CLUSTER_MARGIN,
                              "anchor_frame": ANCHOR_FRAME},
                   "n_frames": n_frames, "labels": {sid: cluster_of[sid] for sid in cluster_of},
                   "referee": ref_sid, "referee_method": "f30_rtmo_anchor",
                   "anchors": {str(k): v for k, v in anchor_sid.items()},
                   "merges": merges, "orphans": orphans,
                   "valid_ranges": valid_ranges,
                   "dropped_audience_bt_ids": dropped, "tracks": stats}, f, indent=1)
    print("Stage B v2 DONE", flush=True)

if __name__ == "__main__":
    main()
