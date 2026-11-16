#!/usr/bin/env python3
"""Identity averaging for Pilot 1 — Daldri likeness, ATTEMPT 2 (no-glasses photos).

Reads per-photo JSONs from run_landmarks_v2.py (~/workspace/likeness-pilot1/landmarks_v2/).

Photo set (Jay's 10 new photos, 2026-11-08). One file is a byte-duplicate:
1000182411_4_p0g6.jpg == 1000182399_10_k1pa.jpg (same SHA256) — counted ONCE.

Gating (blendshapes, plan §3 stage 1):
  - photo_2411 (= photo_2399, same file): smile 0.0014/0.0016, jawOpen 0.0023
    -> NEUTRAL, weight 1.0. Straight-on, head straight. (Mouth slightly parted
    with tongue tip visible; jaw closed. Lip shape carries a slight part.)
  - photo_2406: smile 0.0070/0.0056, jawOpen 0.0003 -> NEUTRAL, weight 1.0.
    Headwrap shot (face-only for the fit, not hair). Face small in frame
    (235 px wide) so landmark precision is lower than the others.
  - photo_2412: smile 0.0518/0.0837 -> SLIGHT smile, weight 0.5 (down-weighted
    per the plan, not excluded: largest face in frame, 657 px, straight-on).
  - EXCLUDED (weight 0.0): photo_2410 (smile 0.60/0.48), photo_2407 (0.60/0.50),
    photo_2409 (0.29/0.22), photo_2408 (0.43/0.35) — all smiling; including
    them would bake a smile into the neutral base.
  - EXCLUDED ENTIRELY (not even run for spread): photo_2403
    (1000182403_11_sxb1.png) — it is a phone screenshot of the SAME Facebook
    post as 1000182397_12_9aaa.jpg ("Amii Möon, MAY 16", gallery UI "34 of 56",
    mirror selfie, low quality). Face is cut off at the right edge and the
    landmarks visibly degrade on that side. Same defect as the excluded
    1000182397_12_9aaa.jpg, which was never run either.

Alignment: as in v1 — 2D similarity (Procrustes) on anchors [33, 263, 133,
362, 1] to the mean anchor frame of the two full-weight neutral photos;
z scaled by the same factor. Spread is computed across the 7 usable
non-screenshot photos (2412, 2411, 2410, 2407, 2406, 2409, 2408).

OCCLUDED: empty — no glasses in any photo, so NO landmark is down-weighted
for occlusion (fit.py reads occluded_landmark_indices_flat from this file;
an empty list means full weight everywhere). Brows are still raised
(browInnerUp 0.28-0.68 across the neutral set), so brow height stays the
weakest identity measurement — noted, not down-weighted, because the
measurement itself is now clean.
"""
import json, math, os
import numpy as np

OUT = os.path.expanduser("~/workspace/likeness-pilot1/landmarks_v2")
ANCHORS = [33, 263, 133, 362, 1]  # eye outer/inner corners + nose tip

# name -> (file, weight, reason)
PHOTOS = {
    "photo_2411": ("1000182411_4_p0g6.jpg", 1.0, "neutral, straight-on"),
    "photo_2406": ("1000182406_7_6hal.jpg", 1.0, "neutral, headwrap (face-only)"),
    "photo_2412": ("1000182412_3_up28.jpg", 0.0, "slight smile, EXCLUDED in sensitivity check"),
    "photo_2410": ("1000182410_5_mqlg.jpg", 0.0, "strong smile 0.60/0.48"),
    "photo_2407": ("1000182407_6_7r5z.jpg", 0.0, "strong smile 0.60/0.50"),
    "photo_2409": ("1000182409_8_zkii.jpg", 0.0, "smile 0.29/0.22"),
    "photo_2408": ("1000182408_9_gqfn.jpg", 0.0, "smile 0.43/0.35"),
}
# photo_2399 is the byte-duplicate of photo_2411 — same file, counted once.
# photo_2403 + 1000182397_12_9aaa.jpg: Facebook-post screenshots, excluded entirely.

def load(name):
    with open(os.path.join(OUT, f"{name}.json")) as f:
        return json.load(f)

def pts(rec):
    return np.array([[l["x"], l["y"], l["z"]] for l in rec["landmarks"]], dtype=float)

def similarity_to(P, Q):
    Pc, Qc = P.mean(0), Q.mean(0)
    X, Y = P - Pc, Q - Qc
    U, S, Vt = np.linalg.svd(X.T @ Y)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1, :] *= -1
        R = Vt.T @ U.T
    s = (S * np.array([1, 1])).sum() / (X ** 2).sum()
    t = Qc - s * (Pc @ R.T)
    return R, s, t

def apply(P, R, s, t):
    Q = np.empty_like(P)
    Q[:, :2] = s * (P[:, :2] @ R.T) + t
    Q[:, 2] = P[:, 2] * s
    return Q

def main():
    recs = {n: load(n) for n in PHOTOS}
    P = {n: pts(r) for n, r in recs.items()}
    assert all(p.shape == (478, 3) for p in P.values())

    weights = {n: v[1] for n, v in PHOTOS.items()}
    used = [n for n, w in weights.items() if w > 0]
    full = [n for n in used if weights[n] == 1.0]
    # target anchor frame = mean of the full-weight neutral photos' anchors
    target = np.mean([P[n][ANCHORS, :2] for n in full], axis=0)
    aligned = {}
    for n, p in P.items():
        R, s, t = similarity_to(p[ANCHORS, :2], target)
        aligned[n] = apply(p, R, s, t)
        print(f"{n}: align scale={s:.4f} rot_deg={math.degrees(math.atan2(R[1,0], R[0,0])):.2f}")

    W = np.array([weights[n] for n in used])
    stack = np.stack([aligned[n] for n in used])
    avg = np.average(stack, axis=0, weights=W)
    spread = np.stack([aligned[n] for n in PHOTOS]).std(axis=0)
    spread2 = stack.std(axis=0)
    fw = float(np.mean([np.hypot(*(aligned[n][454, :2] - aligned[n][234, :2]))
                        for n in used]))
    print(f"aligned mean face width (normalised): {fw:.4f}")

    identity = {
        "tool": "identity averaging over MediaPipe Face Landmarker outputs (attempt 2, no-glasses photos)",
        "photos_used": used,
        "photos_excluded": [
            {"photo": n, "file": PHOTOS[n][0], "reason": PHOTOS[n][2], "weight": 0.0}
            for n, v in PHOTOS.items() if v[1] == 0.0
        ] + [
            {"photo": "photo_2399", "file": "1000182399_10_k1pa.jpg",
             "reason": "byte-identical duplicate of photo_2411 (same SHA256); counted once as photo_2411",
             "weight": 0.0},
            {"photo": "photo_2403", "file": "1000182403_11_sxb1.png",
             "reason": "phone screenshot of the same Facebook post as 1000182397_12_9aaa.jpg "
                       "(Amii Möon, MAY 16, gallery UI '34 of 56', mirror selfie, low quality); "
                       "face cut off at the right edge, landmarks visibly degraded there",
             "weight": 0.0},
            {"photo": "photo_2397", "file": "1000182397_12_9aaa.jpg",
             "reason": "phone screenshot of a Facebook post (gallery UI, mirror selfie, low quality); excluded per task",
             "weight": 0.0},
        ],
        "weights": weights,
        "alignment": "2D similarity (Procrustes) on anchors [33, 263, 133, 362, 1] "
                     "(eye corners + nose tip) to the mean anchor frame of the full-weight "
                     "neutral photos; z scaled by the same factor",
        "landmark_count": 468,
        "note": "Identity set is the 468 face landmarks only (iris 468-477 not averaged). "
                "No glasses in any photo, so occluded_landmark_indices_flat is EMPTY — "
                "no down-weighting for occlusion. Brows are still raised "
                "(browInnerUp 0.28-0.68 in the neutral set), so brow height stays the "
                "weakest identity measurement. photo_2411's mouth is slightly parted "
                "(tongue tip visible, jaw closed); photo_2406's face is small in frame "
                "(235 px) and headwrapped (face-only).",
        "mean_face_width_normalised": round(fw, 6),
        "gate_reference": ("§6 gate: mean error <=3 pct of face width, no single landmark >6 pct. "
                           "In aligned normalised units that is mean <= %.4f, max <= %.4f."
                           % (0.03 * fw, 0.06 * fw)),
        "occluded_landmarks": {},
        "occluded_landmark_indices_flat": [],
        "landmarks": [
            {"index": i, "x": round(float(avg[i, 0]), 6), "y": round(float(avg[i, 1]), 6),
             "z": round(float(avg[i, 2]), 6),
             "spread_all7": round(float(np.linalg.norm(spread[i, :2])), 6),
             "spread_all7_pct_face_width": round(float(np.linalg.norm(spread[i, :2]) / fw * 100), 3),
             "spread_within_averaged": round(float(np.linalg.norm(spread2[i, :2])), 6)}
            for i in range(468)
        ],
    }
    with open(os.path.join(OUT, "identity_landmarks_v2_sens2photo.json"), "w") as f:
        json.dump(identity, f, indent=2)
    s7 = np.array([np.linalg.norm(spread[i, :2]) / fw * 100 for i in range(468)])
    print(f"spread across 7 usable photos (pct of face width): mean={s7.mean():.2f}% median={np.median(s7):.2f}% max={s7.max():.2f}%")
    worst = np.argsort(s7)[-5:][::-1]
    print("least stable landmarks (index, spread %fw):",
          [(int(i), round(float(s7[i]), 2)) for i in worst])
    print("occluded/down-weight landmarks in identity set: 0 of 468 (no glasses)")

if __name__ == "__main__":
    main()
