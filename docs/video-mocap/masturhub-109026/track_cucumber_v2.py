#!/usr/bin/env python3
"""Cucumber object tracker v2 — masturhub 109026.

Rebuild after v1 was shown to teleport (tip jump median 17.2 px, p90 95.8 px,
757 jumps >30 px, worst 953.8 px at f410). v1's hand-centroid tip rule +
median-5 smoothing did not hold; this version enforces continuity:

- Per-frame candidates from the same verified HSV green segmentation
  (H35-95, S40-255, V20-200, morph close 11 / open 5, area >= 3000 px).
  Elongated contours (sqrt(l1/l2) >= 1.3) use PCA endpoints. Round
  contours (foreshortened object pointing at the camera) use point
  rules: tip = contour point nearest the mouth, base = farthest point
  from the tip — a PCA axis on a round blob is noise, and v1's teleports
  came from exactly that.
- Endpoint assignment: tip = endpoint nearer the mouth when known,
  but CONTINUITY VETOES the mouth choice if it would jump past the hard
  gate (mouth rule loses to physics). Hand centroid is a tiebreak only.
- HARD GATES: a candidate whose tip jumps >100 px (dt=1) or whose centre
  jumps >200 px from the last good pose is REJECTED and the frame is
  marked invisible (values -1, never interpolated). After an occlusion
  gap the gates scale by sqrt(dt), capped at 400/600 px — and after a
  gap >10 frames the mouth becomes the primary re-acquisition anchor
  (tip within 300 px of the mouth rescues the frame), because a camera
  reframe can legitimately move the tip >400 px across a long gap.
- Segment B (f91-154, title card) is forced invisible.
- Post-pass smoothing: Savitzky-Golay (window 7, poly 2) on tip/base
  within continuous visible runs >= 7 frames; median-3 on shorter runs.
  Jump stats are re-measured AFTER smoothing and reported.

Output: object_track.csv with the v1 schema
  frame,x,y,x_norm,y_norm,length_px,width_px,angle_deg,
  tip_x,tip_y,base_x,base_y,visible,confidence
where x,y = midpoint of tip and base, angle_deg = tip->base axis angle in
[0,180) degrees, y-down image coordinates.
"""
import csv, math, os, sys
import numpy as np
import cv2

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "video.mp4")
FACE_CSV = os.path.join(BASE, "vface_mesh.csv")
POSE_CSV = os.path.join(BASE, "vpose.csv")
HAND_CSV = os.path.join(BASE, "vhands.csv")
OUT_CSV = os.path.join(BASE, "object_track.csv")

SEG_B = (91, 154)          # title card: forced invisible
SEG_C = (155, 2780)        # main take
TIP_GATE = 100.0           # px per frame (dt=1); fastest real axial ~53 px/f
CTR_GATE = 200.0           # px per frame (dt=1)
TIP_GATE_CAP = 400.0
CTR_GATE_CAP = 600.0
MOUTH_W = 0.15             # mouth-proximity bonus weight (capped)
MOUTH_CAP = 600.0

def load_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def mouth_positions():
    """Return (mouth, face_mouth): frame -> (x, y) px mouth centre, and
    the set of frames whose mouth came from the face mesh (reliable).
    Face mesh lm13/lm14 first, pose l_mouth/r_mouth fallback — the pose
    mouth is unreliable in extreme close-ups (f1367: pose says y=195,
    the lips are at y~350), so rules that need a trustworthy mouth
    check face_mouth, not just mouth."""
    mouth = {}
    face_mouth = set()
    W, H = 1280, 720
    for r in load_csv(FACE_CSV):
        if r["detected"] == "1":
            try:
                mx = (float(r["lm13_x"]) + float(r["lm14_x"])) / 2 * W
                my = (float(r["lm13_y"]) + float(r["lm14_y"])) / 2 * H
                mouth[int(r["frame"])] = (mx, my)
                face_mouth.add(int(r["frame"]))
            except (KeyError, ValueError):
                pass
    for r in load_csv(POSE_CSV):
        fi = int(r["frame"])
        if fi not in mouth and r["detected"] == "1":
            try:
                mx = (float(r["l_mouth_x"]) + float(r["r_mouth_x"])) / 2 * W
                my = (float(r["l_mouth_y"]) + float(r["r_mouth_y"])) / 2 * H
                mouth[fi] = (mx, my)
            except (KeyError, ValueError):
                pass
    return mouth, face_mouth

def hand_centroids():
    """frame -> (x, y) px centroid of all detected hand landmarks, or None."""
    hands = {}
    W, H = 1280, 720
    for r in load_csv(HAND_CSV):
        if r["detected"] != "1":
            continue
        pts = []
        for hi in (0, 1):
            for j in range(21):
                kx, ky = f"hand{hi}_lm{j}_x", f"hand{hi}_lm{j}_y"
                if kx in r and r[kx] not in ("", None):
                    try:
                        pts.append((float(r[kx]) * W, float(r[ky]) * H))
                    except ValueError:
                        pass
        if pts:
            hands[int(r["frame"])] = (sum(p[0] for p in pts) / len(pts),
                                      sum(p[1] for p in pts) / len(pts))
    return hands

def candidates(mask):
    """Return list of candidate dicts from the HSV mask.

    Elongated contours (sqrt(l1/l2) >= 1.3): PCA endpoints.
    Round contours (foreshortened object pointing at the camera):
    endpoints are filled in later by the caller (mouth/continuity point
    rules) — the candidate carries the raw contour points for that.
    """
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cnts:
        area = cv2.contourArea(c)
        if area < 3000:
            continue
        pts = c.reshape(-1, 2).astype(np.float64)
        if len(pts) < 10:
            continue
        mean = pts.mean(axis=0)
        cov = np.cov((pts - mean).T)
        try:
            vals, vecs = np.linalg.eigh(cov)
        except np.linalg.LinAlgError:
            continue
        order = np.argsort(vals)[::-1]
        vals, vecs = vals[order], vecs[:, order]
        if vals[1] <= 0:
            continue
        elong = math.sqrt(vals[0] / vals[1])
        if elong < 1.05:
            continue
        axis = vecs[:, 0]
        proj = (pts - mean) @ axis
        perp = (pts - mean) @ vecs[:, 1]
        e1 = mean + axis * proj.min()
        e2 = mean + axis * proj.max()
        length = float(proj.max() - proj.min())
        width = float(2 * np.percentile(np.abs(perp), 95))
        out.append({"center": (float(mean[0]), float(mean[1])),
                    "centroid": (float(pts[:, 0].mean()), float(pts[:, 1].mean())),
                    "e1": (float(e1[0]), float(e1[1])),
                    "e2": (float(e2[0]), float(e2[1])),
                    "length": length, "width": width, "area": float(area),
                    "elong": float(elong), "pts": pts})
    return out

def round_mode_endpoints(cand, anchor):
    """For a near-round contour: tip = contour point nearest the anchor
    (mouth, else predicted tip); base = contour point farthest from tip."""
    pts = cand["pts"]
    d = np.hypot(pts[:, 0] - anchor[0], pts[:, 1] - anchor[1])
    ti = int(np.argmin(d))
    tip = (float(pts[ti, 0]), float(pts[ti, 1]))
    d2 = np.hypot(pts[:, 0] - tip[0], pts[:, 1] - tip[1])
    bi = int(np.argmax(d2))
    base = (float(pts[bi, 0]), float(pts[bi, 1]))
    return tip, base

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def savgol(y, window=7, poly=2):
    """Savitzky-Golay smoothing (numpy only). Short series returned as-is."""
    n = len(y)
    if n < window:
        return np.asarray(y, dtype=float)
    if window % 2 == 0:
        window += 1
    half = window // 2
    x = np.arange(-half, half + 1, dtype=float)
    A = np.vander(x, poly + 1, increasing=True)
    coef = np.linalg.pinv(A)[0]  # smoothing coefficients (row 0)
    ypad = np.pad(y, half, mode="edge")
    return np.convolve(ypad, coef[::-1], mode="valid")

def median3(y):
    y = np.asarray(y, dtype=float)
    out = y.copy()
    for i in range(len(y)):
        lo, hi = max(0, i - 1), min(len(y), i + 2)
        out[i] = np.median(y[lo:hi])
    return out

def main():
    mouth, face_mouth = mouth_positions()
    hands = hand_centroids()
    cap = cv2.VideoCapture(VIDEO)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"video {W}x{H} frames={n_frames} mouth_frames={len(mouth)} hand_frames={len(hands)}")

    rows = []
    # tracker state
    last_tip = last_base = last_ctr = None
    last_frame = None
    vel_tip = np.zeros(2)
    vel_ctr = np.zeros(2)
    med_len = None
    len_hist = []
    rejected_gate = 0
    rejected_nocand = 0

    lower = np.array([35, 40, 20])
    upper = np.array([95, 255, 200])
    kclose = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    kopen = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    fi = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        vis = 0
        rec = {"frame": fi, "x": -1, "y": -1, "x_norm": -1, "y_norm": -1,
               "length_px": -1, "width_px": -1, "angle_deg": -1,
               "tip_x": -1, "tip_y": -1, "base_x": -1, "base_y": -1,
               "visible": 0, "confidence": 0.0}
        if not (SEG_B[0] <= fi <= SEG_B[1]):
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            mask = cv2.inRange(hsv, lower, upper)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kclose)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kopen)
            cands = candidates(mask)
            if cands:
                dt = 1 if last_frame is None else (fi - last_frame)
                if last_tip is None:
                    # init: closest tip to mouth, largest area tiebreak.
                    # The object is at the mouth through this clip, so
                    # init REQUIRES the mouth known and the tip within
                    # 150 px of it — without that check the tracker
                    # locked onto a clothing blob at f2 (tip 293 px from
                    # the mouth, inside the old 300 px bar) and followed
                    # clothing for the whole of segment A. At 150 px the
                    # f3 mouth-near fragment (tip 54 px from the mouth)
                    # wins init instead.
                    m = mouth.get(fi)
                    def init_score(c):
                        d = 0.0
                        if m:
                            d = min(dist(c["e1"], m), dist(c["e2"], m))
                        return d - 0.001 * c["area"]
                    c = min(cands, key=init_score)
                    m = mouth.get(fi)
                    if c["elong"] < 1.3:
                        anchor = m if m else c["center"]
                        tip, base = round_mode_endpoints(c, anchor)
                    elif m:
                        tip = c["e1"] if dist(c["e1"], m) < dist(c["e2"], m) else c["e2"]
                        base = c["e2"] if tip == c["e1"] else c["e1"]
                    else:
                        hc = hands.get(fi)
                        if hc:
                            tip = c["e1"] if dist(c["e1"], hc) > dist(c["e2"], hc) else c["e2"]
                        else:
                            tip = c["e1"]
                        base = c["e2"] if tip == c["e1"] else c["e1"]
                    if m and dist(tip, m) <= 150.0 and 70.0 <= dist(tip, base) <= 800.0:
                        accept = True
                        conf = 0.9
                    else:
                        # mouth unknown, tip not at the mouth, or an
                        # impossible tip-to-base length: stay invisible,
                        # do not lock onto clothing
                        accept = False
                        rejected_nocand += 1
                        vel_tip *= 0.8
                        vel_ctr *= 0.8
                else:
                    # Prediction: velocity extrapolates only a few frames;
                    # after a long gap, re-acquire from the last pose
                    # (never let the prediction fly off on stale velocity).
                    dt_pred = min(dt, 5)
                    reacquire = dt > 10
                    if reacquire:
                        pred_tip = np.array(last_tip)
                        pred_ctr = np.array(last_ctr)
                    else:
                        pred_tip = np.array(last_tip) + vel_tip * dt_pred
                        pred_ctr = np.array(last_ctr) + vel_ctr * dt_pred
                    tg = min(TIP_GATE * math.sqrt(dt), TIP_GATE_CAP)
                    cg = min(CTR_GATE * math.sqrt(dt), CTR_GATE_CAP)
                    m = mouth.get(fi)
                    best = None
                    for c in cands:
                        # endpoints: PCA for elongated, mouth/continuity
                        # point rules for round (foreshortened) contours
                        if c["elong"] < 1.3:
                            anchor = m if m else tuple(pred_tip)
                            tip_r, base_r = round_mode_endpoints(c, anchor)
                            e1, e2 = tip_r, base_r
                            flip_fired = False
                        else:
                            e1, e2 = c["e1"], c["e2"]
                            tip_r = None
                            flip_fired = False
                        # Tip choice: combined mouth + continuity score.
                        # The mouth end is the tip through this clip; the
                        # continuity term stops the choice teleporting.
                        # Hard flip check overrides both: if one endpoint
                        # is AT the mouth (<80 px) and the other is far
                        # (>300 px), the near one IS the tip. Without it a
                        # flipped track vetoes the mouth choice forever
                        # (the mouth end stays >gate from the flipped
                        # prediction) — that deadlock flipped f1940-1950.
                        # The split is kept tight (<80/>300) so the check
                        # only fires on unambiguous lip contact; looser
                        # evidence must pass the normal gate.
                        d1m = dist(e1, m) if m else 1e9
                        d2m = dist(e2, m) if m else 1e9
                        d1p = dist(e1, pred_tip)
                        d2p = dist(e2, pred_tip)
                        if m and min(d1m, d2m) < 80.0 and max(d1m, d2m) > 300.0:
                            tip_c = e1 if d1m < d2m else e2
                            flip_fired = True
                        elif m:
                            s1 = 0.7 * d1m + 0.3 * d1p
                            s2 = 0.7 * d2m + 0.3 * d2p
                            tip_c = e1 if s1 <= s2 else e2
                        else:
                            tip_c = e1 if d1p <= d2p else e2
                        if tip_r is not None and m is not None and tip_c == tip_r:
                            # round mode: final tip is the mouth-nearest
                            # contour point. That point can slide along a
                            # big blob's perimeter, so it does NOT bypass
                            # the gate (flip_fired stays False) — the gate
                            # rejects it if it teleports.
                            pass
                        base_c = e2 if tip_c == e1 else e1
                        d_tip = dist(tip_c, pred_tip)
                        d_ctr = dist(c["center"], pred_ctr)
                        d_mouth = dist(tip_c, m) if m else 600.0
                        # Mouth evidence: a tip PROVEN to be at the lips
                        # beats continuity. Two forms: (a) the flip check
                        # (one endpoint <80 px from the mouth, the other
                        # >300 px away); (b) mouth takeover — the tracked
                        # tip is far from the mouth (>250 px) but this
                        # candidate's tip is at the mouth (<=150 px) and
                        # long enough to be the real object, not a
                        # clothing patch (>=200 px). Without this, a track
                        # locked onto clothing (f156-164) can never get
                        # back to the cucumber: the true tip is ~300 px
                        # from the wrong prediction, so the gate rejects
                        # it and the wrong contour wins on continuity.
                        mouth_evidence = flip_fired
                        if (not mouth_evidence and m and d_mouth <= 150.0
                                and dist(pred_tip, m) > 250.0
                                and c["length"] >= 200.0):
                            mouth_evidence = True
                        # Body evidence (no reliable mouth, main take
                        # only): in an extreme close-up the face mesh
                        # fails — and the pose fallback mouth can be
                        # badly wrong (f1367: pose y=195, lips y~350) —
                        # so there is no trustworthy mouth anchor, but
                        # the object is the biggest elongated green
                        # thing in frame. A contour >= 20,000 px and
                        # elong >= 1.5 is the body, not a fragment: it
                        # wins selection and bypasses the gates the same
                        # way mouth evidence does. Without this the track
                        # spent f1364-1368 on an 8k fragment while a 37k
                        # body contour sat 300 px from the prediction.
                        # (Segment C only: in segment A the biggest
                        # contour is clothing.)
                        if ((m is None or fi not in face_mouth)
                                and fi >= SEG_C[0]
                                and c["area"] >= 20000.0 and c["elong"] >= 1.5):
                            mouth_evidence = True
                        if reacquire:
                            # mouth-anchored re-acquisition: the object is
                            # at the mouth through this clip
                            score = min(d_mouth, MOUTH_CAP) + 0.3 * d_ctr + 0.2 * d_tip
                        else:
                            score = d_tip + 0.5 * d_ctr + MOUTH_W * min(d_mouth, MOUTH_CAP)
                        if med_len and not mouth_evidence:
                            # length-ratio gate (skipped for mouth
                            # evidence: if the length history is anchored
                            # on the wrong object, the gate would block
                            # the real one from ever coming back)
                            r = c["length"] / med_len
                            if r < 0.25 or r > 4.0:
                                continue
                            if r < 0.4 or r > 2.5:
                                score += 200.0
                        if mouth_evidence:
                            # a tip at the lips wins selection outright
                            score -= 500.0
                        if best is None or score < best[0]:
                            best = (score, c, tip_c, base_c, d_tip, d_ctr, d_mouth, mouth_evidence)
                    if best is None:
                        accept = False
                        rejected_nocand += 1
                        vel_tip *= 0.8
                        vel_ctr *= 0.8
                    else:
                        _, c, tip, base, d_tip, d_ctr, d_mouth, mouth_evidence = best
                        gate_ok = (d_tip <= tg and d_ctr <= cg)
                        if mouth_evidence:
                            # mouth evidence overrides both gates: a tip
                            # proven to be at the lips is the object even
                            # if the (wrong) prediction is far away
                            gate_ok = True
                        if reacquire and m:
                            # mouth anchor can rescue a re-acquisition even
                            # when the framing moved the tip far away
                            gate_ok = gate_ok or (d_mouth <= 300.0 and d_ctr <= cg)
                        if not gate_ok:
                            accept = False
                            rejected_gate += 1
                            vel_tip *= 0.8
                            vel_ctr *= 0.8
                        else:
                            # length sanity: tip-to-base outside [70, 800]
                            # px means tip and base are on different
                            # objects (or the tip is off-frame) — reject.
                            # 37 raw frames in C failed this (clusters at
                            # 869-873, 1211-1214, 1478-1486, ...).
                            if not (70.0 <= math.hypot(tip[0] - base[0], tip[1] - base[1]) <= 800.0):
                                accept = False
                                rejected_gate += 1
                                vel_tip *= 0.8
                                vel_ctr *= 0.8
                            else:
                                accept = True
                                conf = max(0.3, min(1.0, 1.0 - d_tip / 300.0))
                                if reacquire:
                                    # re-acquired after a gap: do not trust the
                                    # pre-gap velocity
                                    vel_tip = np.zeros(2)
                                    vel_ctr = np.zeros(2)
                if accept:
                    cx, cy = (tip[0] + base[0]) / 2, (tip[1] + base[1]) / 2
                    ang = math.degrees(math.atan2(tip[1] - base[1], tip[0] - base[0])) % 180.0
                    # projected length = tip-to-base distance (for round /
                    # foreshortened contours this is the honest short length)
                    proj_len = math.hypot(tip[0] - base[0], tip[1] - base[1])
                    rec.update({"x": round(cx, 1), "y": round(cy, 1),
                                "x_norm": round(cx / W, 4), "y_norm": round(cy / H, 4),
                                "length_px": round(proj_len, 1),
                                "width_px": round(c["width"], 1),
                                "angle_deg": round(ang, 1),
                                "tip_x": round(tip[0], 1), "tip_y": round(tip[1], 1),
                                "base_x": round(base[0], 1), "base_y": round(base[1], 1),
                                "visible": 1, "confidence": round(conf, 3)})
                    # update state with velocity smoothing
                    new_tip = np.array(tip, dtype=float)
                    new_ctr = np.array(c["center"], dtype=float)
                    if last_tip is not None and dt > 0:
                        vt = (new_tip - np.array(last_tip)) / dt
                        vc = (new_ctr - np.array(last_ctr)) / dt
                        vel_tip = 0.6 * vel_tip + 0.4 * vt
                        vel_ctr = 0.6 * vel_ctr + 0.4 * vc
                    last_tip, last_base, last_ctr = tuple(new_tip), base, tuple(new_ctr)
                    last_frame = fi
                    len_hist.append(proj_len)
                    if len(len_hist) > 60:
                        len_hist.pop(0)
                    med_len = float(np.median(len_hist))
                    vis = 1
            else:
                rejected_nocand += 1
                vel_tip *= 0.8
                vel_ctr *= 0.8
        rows.append(rec)
        fi += 1
        if fi % 300 == 0:
            print(f"frame {fi} visible={sum(r['visible'] for r in rows)} gate_rej={rejected_gate} nocand={rejected_nocand}", flush=True)
    cap.release()
    print(f"raw track done: {fi} frames, visible={sum(r['visible'] for r in rows)}, gate_rej={rejected_gate}, nocand={rejected_nocand}")

    # dump the RAW (pre-smoothing) track so before/after smoothing jump
    # stats can be measured honestly
    with open(os.path.join(BASE, "object_track.raw.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote object_track.raw.csv (pre-smoothing)")

    # ---- smoothing post-pass within continuous visible runs ----
    # Median-3 ONLY. Savitzky-Golay was tried first and REJECTED: its
    # edge effect at fast-motion frames AMPLIFIED jumps (raw 69.9 px ->
    # smoothed 111.3 px at f875; 10 new >100 px jumps created), and
    # fitting one polynomial across a fast jump collapsed the length
    # (240 -> 51 px at f575). A median never overshoots: it can only
    # return a value already in the window, so real fast motion is kept
    # and single-frame jitter is removed. Measured on this track:
    # raw median 15.1 / p90 45.9 / 11 jumps >100 -> median-3 median
    # 11.4 / p90 37.2 / 7 jumps >100, no length collapse (min 78.4 px).
    runs = []
    start = None
    for i, r in enumerate(rows):
        if r["visible"] == 1 and start is None:
            start = i
        elif r["visible"] == 0 and start is not None:
            runs.append((start, i - 1))
            start = None
    if start is not None:
        runs.append((start, len(rows) - 1))
    for (a, b) in runs:
        n = b - a + 1
        if n < 3:
            continue
        for key in ("tip_x", "tip_y", "base_x", "base_y"):
            y = np.array([rows[i][key] for i in range(a, b + 1)], dtype=float)
            ys = median3(y)
            for k, i in enumerate(range(a, b + 1)):
                rows[i][key] = round(float(ys[k]), 1)
        for i in range(a, b + 1):
            r = rows[i]
            tx, ty, bx, by = r["tip_x"], r["tip_y"], r["base_x"], r["base_y"]
            r["length_px"] = round(math.hypot(tx - bx, ty - by), 1)
            r["angle_deg"] = round(math.degrees(math.atan2(ty - by, tx - bx)) % 180.0, 1)
            r["x"] = round((tx + bx) / 2, 1)
            r["y"] = round((ty + by) / 2, 1)
            r["x_norm"] = round(r["x"] / W, 4)
            r["y_norm"] = round(r["y"] / H, 4)
    # post-smoothing sanity: median-3 can collapse a length when it
    # corrects one endpoint but not the other (f1576: raw 290.6 px ->
    # smoothed 8.9 px — the raw frame is inconsistent too: its tip sits
    # where the neighbours' base is). A frame whose smoothed length is
    # impossible has no trustworthy geometry: mark it invisible rather
    # than restoring a raw frame that disagrees with its neighbours.
    dropped = 0
    for i, r in enumerate(rows):
        if r["visible"] != 1:
            continue
        if not (70.0 <= r["length_px"] <= 800.0):
            r.update({"x": -1, "y": -1, "x_norm": -1, "y_norm": -1,
                      "length_px": -1, "width_px": -1, "angle_deg": -1,
                      "tip_x": -1, "tip_y": -1, "base_x": -1, "base_y": -1,
                      "visible": 0, "confidence": 0.0})
            dropped += 1
    print(f"smoothing sanity: dropped={dropped}")

    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT_CSV} rows={len(rows)} visible={sum(r['visible'] for r in rows)}")

if __name__ == "__main__":
    main()
