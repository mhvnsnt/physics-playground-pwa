#!/usr/bin/env python3
"""Video 483 RTMO appearance matching for orphan fragments (RTMO version).

The position-only clustering cannot link the recovery/hold fragments to the
opening anchors (the women moved through the pile-up). Outfit + hair colour
is the reliable identity signal across the pile-up: red hair (Iyo), blonde +
colourful top, red outfit, black outfit, red/white outfit, grey shirt (ref).

For each fragment track, sample colour at three body points (head/hair,
torso/outfit, knees/shorts) every 5th frame and take the MEDIAN colour
(robust to a few bad frames). Match orphan fragments to the 7 anchors by
L1 colour distance; assign only if close AND clearly closer to one person
than to any other. Pile-up fragments whose torso lands on skin/butt stay
orphan (honest — colour cannot tell them apart there).
Writes v483_rtmo_cluster_override.json (merged with the RTMO position clusters).
"""
import cv2, json, math, os
import numpy as np
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1708, 932
SAMPLE_EVERY = 5

def mean_col(fr, cx, cy, r):
    x, y = int(cx * W), int(cy * H)
    x1, y1 = max(0, x - r), max(0, y - r)
    x2, y2 = min(W, x + r), min(H, y + r)
    crop = fr[y1:y2, x1:x2]
    if crop.size == 0:
        return None
    return crop.reshape(-1, 3).mean(axis=0)  # BGR

def frag_colour(cap, assignments, sid, frames):
    """Median (head, torso, knee) BGR over sampled frames of one fragment."""
    heads, torsos, knees = [], [], []
    for fi in frames[::SAMPLE_EVERY]:
        det = assignments[fi].get(sid)
        if det is None:
            continue
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, fr = cap.read()
        if not ok:
            continue
        k = det["kpts"]
        h = mean_col(fr, k[0][0], k[0][1], 20)
        tx = (k[5][0] + k[6][0] + k[11][0] + k[12][0]) / 4
        ty = (k[5][1] + k[6][1] + k[11][1] + k[12][1]) / 4
        t = mean_col(fr, tx, ty, 30)
        kx = (k[13][0] + k[14][0]) / 2
        ky = (k[13][1] + k[14][1]) / 2
        kn = mean_col(fr, kx, ky, 25)
        if h is not None:
            heads.append(h)
        if t is not None:
            torsos.append(t)
        if kn is not None:
            knees.append(kn)
    def med(xs):
        return np.median(np.array(xs), axis=0) if xs else None
    return {"head": med(heads), "torso": med(torsos), "knee": med(knees),
            "n": len(heads)}

def colour_dist(a, b):
    """L1 distance over the three colour points, normalised to 0-1 per channel."""
    d = 0.0
    n = 0
    for key in ("head", "torso", "knee"):
        if a[key] is not None and b[key] is not None:
            d += float(np.abs(a[key] - b[key]).sum()) / 255.0
            n += 1
    return d / max(n, 1) if n else 9.9

def main():
    with open(os.path.join(BASE, "v483_rtmo_assignments.json")) as f:
        asn = json.load(f)
    assignments = asn["assignments"]
    n_frames = asn["n_frames"]
    with open(os.path.join(BASE, "v483_multi_tracks_v2.json")) as f:
        tj = json.load(f)
    labels = tj["labels"]  # sid -> W1..W6/REF (v2 position clusters, anchors included)
    tracks = tj["tracks"]
    # anchor sids: the 7 labels from v2 (they are the f30 anchors + their clusters)
    # For appearance reference, use ONLY the anchor track itself (f0-60, upright).
    anchor_sid = {}
    for sid, lab in labels.items():
        anchor_sid.setdefault(lab, sid)
    # The v2 labels dict maps every clustered sid; the anchor is the one whose
    # first_frame is smallest in each label group.
    for lab in ["W1", "W2", "W3", "W4", "W5", "W6", "REF"]:
        sids = [s for s, l in labels.items() if l == lab]
        anchor_sid[lab] = min(sids, key=lambda s: tracks[s]["first_frame"])
    print("anchors:", anchor_sid, flush=True)
    cap = cv2.VideoCapture(os.path.join(BASE, "v483_h264.mp4"))
    # frame list per fragment, rebuilt from the assignments
    frag_frames = defaultdict(list)
    for fi, fa in enumerate(assignments):
        for sid in fa:
            frag_frames[sid].append(fi)
    # reference colours from the anchor tracks (their f0-60 detections)
    ref = {}
    for lab, sid in anchor_sid.items():
        frs = [fi for fi in frag_frames[sid] if fi < 90]
        ref[lab] = frag_colour(cap, assignments, sid, frs)
        print(f"ref {lab} ({sid}): n={ref[lab]['n']} head={np.round(ref[lab]['head']).astype(int) if ref[lab]['head'] is not None else None} "
              f"torso={np.round(ref[lab]['torso']).astype(int) if ref[lab]['torso'] is not None else None} "
              f"knee={np.round(ref[lab]['knee']).astype(int) if ref[lab]['knee'] is not None else None}", flush=True)
    # match every unclustered fragment by colour
    cluster_of = dict(labels)
    orphans = []
    for sid in sorted(tracks, key=lambda s: tracks[s]["first_frame"]):
        if sid in cluster_of:
            continue
        tr = tracks[sid]
        if tr["n_det"] < 5:
            orphans.append({"sid": sid, "reason": "too few detections",
                            "n_det": tr["n_det"], "range": [tr["first_frame"], tr["last_frame"]]})
            continue
        fc = frag_colour(cap, assignments, sid, frag_frames[sid])
        if fc["n"] < 3:
            orphans.append({"sid": sid, "reason": "too few colour samples",
                            "n_det": tr["n_det"], "range": [tr["first_frame"], tr["last_frame"]]})
            continue
        dists = {lab: colour_dist(fc, ref[lab]) for lab in ref}
        ranked = sorted(dists.items(), key=lambda kv: kv[1])
        best_lab, best_d = ranked[0]
        second_d = ranked[1][1]
        print(f"{sid}: n={tr['n_det']} f{tr['first_frame']}-{tr['last_frame']} "
              f"best={best_lab} {best_d:.2f} second={ranked[1][0]} {second_d:.2f}", flush=True)
        if best_d < 0.45 and (second_d - best_d) > 0.08:
            cluster_of[sid] = best_lab
        else:
            orphans.append({"sid": sid, "reason": "colour ambiguous/far",
                            "best": best_lab, "best_d": round(best_d, 2),
                            "second": ranked[1][0], "second_d": round(second_d, 2),
                            "n_det": tr["n_det"],
                            "range": [tr["first_frame"], tr["last_frame"]]})
    with open(os.path.join(BASE, "v483_rtmo_cluster_override.json"), "w") as f:
        json.dump({"cluster_of": cluster_of, "orphans": orphans}, f, indent=1)
    print(f"override: {len(cluster_of)} sids clustered, {len(orphans)} orphans", flush=True)
    for lab in sorted(set(cluster_of.values())):
        print(f"  {lab}: {sorted([s for s, l in cluster_of.items() if l == lab])}", flush=True)

if __name__ == "__main__":
    main()
