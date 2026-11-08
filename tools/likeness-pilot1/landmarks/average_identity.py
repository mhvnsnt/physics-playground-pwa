#!/usr/bin/env python3
"""Identity averaging for Pilot 1 — Daldri likeness (Phase 2, step 2).
Reads the 3 per-photo JSONs from run_landmarks.py.

Gating (from blendshapes, plan §3 stage 1):
  - photo_1986: mouthSmileLeft 0.4363 / mouthSmileRight 0.5582 -> STRONG smile.
    EXCLUDED from the identity average (would bake a smile into the base).
  - photo_1985: smile 0.0161 / 0.0038, jawOpen 0.0004 -> neutral, weight 1.0.
  - photo_1984: smile 0.0021 / 0.0009, jawOpen 0.0002 -> neutral, weight 1.0.
Jaw is closed in all three (jawOpen <= 0.0004), so no jaw gating needed.

Alignment: photos are framed differently (face widths 429-591 px), so raw
normalised coords must NOT be averaged directly. Each set is aligned to the
common frame by a 2D similarity transform (scale+rotation+translation,
Procrustes on stable anchors: eye outer corners 33/263, inner corners
133/362, nose tip 1) fitted to the mean anchor positions of the two
neutral photos. Averaging then happens in that aligned frame.

Output: identity_landmarks.json — 468 averaged landmarks (x/y/z) + per-
landmark spread (std across ALL 3 photos, in the aligned frame, in
normalised units and as % of mean face width) + weights + occluded list.
Iris landmarks (468-477) are NOT averaged into the identity set: the eyes
are behind glasses in all 3 photos, so iris positions are unreliable.
"""
import json, math, os
import numpy as np

OUT = os.path.expanduser("~/workspace/likeness-pilot1/landmarks")
ANCHORS = [33, 263, 133, 362, 1]  # eye outer/inner corners + nose tip
OCCLUDED = {
    "left_eye_outline":  [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
    "right_eye_outline": [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398],
    "left_iris":  [468, 469, 470, 471, 472],
    "right_iris": [473, 474, 475, 476, 477],
    "left_brow":  [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
    "right_brow": [296, 334, 293, 300, 276, 283, 282, 295, 285, 336],
}
OCCLUDED_ALL = sorted({i for v in OCCLUDED.values() for i in v})

def load(name):
    with open(os.path.join(OUT, f"{name}.json")) as f:
        return json.load(f)

def pts(rec):
    return np.array([[l["x"], l["y"], l["z"]] for l in rec["landmarks"]], dtype=float)

def similarity_to(P, Q):
    """Similarity transform mapping P -> Q (2D, on x/y; z scaled by same factor).
    Returns (R, s, t) so that Q ~= s * P @ R.T + t."""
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
    recs = {n: load(n) for n in ("photo_1986", "photo_1985", "photo_1984")}
    P = {n: pts(r) for n, r in recs.items()}
    assert all(p.shape == (478, 3) for p in P.values())

    weights = {"photo_1986": 0.0, "photo_1985": 1.0, "photo_1984": 1.0}
    # target anchor frame = mean of the two neutral photos' anchors
    target = (P["photo_1985"][ANCHORS, :2] + P["photo_1984"][ANCHORS, :2]) / 2
    aligned = {}
    for n, p in P.items():
        R, s, t = similarity_to(p[ANCHORS, :2], target)
        aligned[n] = apply(p, R, s, t)
        print(f"{n}: align scale={s:.4f} rot_deg={math.degrees(math.atan2(R[1,0], R[0,0])):.2f}")

    used = [n for n, w in weights.items() if w > 0]
    W = np.array([weights[n] for n in used])
    stack = np.stack([aligned[n] for n in used])          # (2, 478, 3)
    avg = np.average(stack, axis=0, weights=W)
    # spread: std across ALL 3 photos in the aligned frame (stability measure)
    all3 = np.stack([aligned[n] for n in ("photo_1986", "photo_1985", "photo_1984")])
    spread = all3.std(axis=0)                              # (478, 3)
    spread2 = stack.std(axis=0)                            # spread within the averaged set
    # face width in the aligned frame (cheek 234 -> 454, normalised units)
    fw = float(np.mean([np.hypot(*(aligned[n][454, :2] - aligned[n][234, :2]))
                        for n in used]))
    print(f"aligned mean face width (normalised): {fw:.4f}")

    identity = {
        "tool": "identity averaging over MediaPipe Face Landmarker outputs (see run_landmarks.py)",
        "photos_used": used,
        "photos_excluded": [{"photo": "photo_1986",
                             "file": recs["photo_1986"]["photo"],
                             "reason": "strong smile (mouthSmileLeft 0.4363, mouthSmileRight 0.5582); "
                                       "including it would bake a smile into the neutral base",
                             "weight": 0.0}],
        "weights": weights,
        "alignment": "2D similarity (Procrustes) on anchors [33, 263, 133, 362, 1] "
                     "(eye corners + nose tip) to the mean anchor frame of the two neutral photos; "
                     "z scaled by the same factor; raw normalised coords were NOT averaged directly "
                     "because the photos are framed differently (face widths 429-591 px)",
        "landmark_count": 468,
        "note": "Identity set is the 468 face landmarks only. Iris landmarks 468-477 are NOT "
                "averaged: the eyes sit behind glasses in all 3 photos, so iris positions are "
                "unreliable. Eye/brow indices listed under occluded_landmarks are DOWN-WEIGHT in "
                "the fit (plan §6.1) — they are measurements through glasses, not clean ones.",
        "mean_face_width_normalised": round(fw, 6),
        "gate_reference": ("§6 gate: mean error <=3 pct of face width, no single landmark >6 pct. "
                          "In aligned normalised units that is mean <= %.4f, max <= %.4f."
                          % (0.03 * fw, 0.06 * fw)),
        "occluded_landmarks": {k: sorted(v) for k, v in OCCLUDED.items()},
        "occluded_landmark_indices_flat": OCCLUDED_ALL,
        "landmarks": [
            {"index": i, "x": round(float(avg[i, 0]), 6), "y": round(float(avg[i, 1]), 6),
             "z": round(float(avg[i, 2]), 6),
             "spread_all3": round(float(np.linalg.norm(spread[i, :2])), 6),
             "spread_all3_pct_face_width": round(float(np.linalg.norm(spread[i, :2]) / fw * 100), 3),
             "spread_within_averaged": round(float(np.linalg.norm(spread2[i, :2])), 6)}
            for i in range(468)
        ],
    }
    with open(os.path.join(OUT, "identity_landmarks.json"), "w") as f:
        json.dump(identity, f, indent=2)
    # headline numbers
    s3 = np.array([np.linalg.norm(spread[i, :2]) / fw * 100 for i in range(468)])
    print(f"spread across all 3 (pct of face width): mean={s3.mean():.2f}% median={np.median(s3):.2f}% max={s3.max():.2f}%")
    worst = np.argsort(s3)[-5:][::-1]
    print("least stable landmarks (index, spread %fw):",
          [(int(i), round(float(s3[i]), 2)) for i in worst])
    occ = [i for i in range(468) if i in OCCLUDED_ALL]
    print(f"occluded/down-weight landmarks in identity set: {len(occ)} of 468")

if __name__ == "__main__":
    main()
