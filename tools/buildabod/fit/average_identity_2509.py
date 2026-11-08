#!/usr/bin/env python3
"""Identity averaging for the Build-A-Bod custom — video 2509 neutral window.

Reads per-frame JSONs from score_frames_2509.py (frame_landmarks_dense/).
Method = Pilot 1's average_identity_v2.py, unchanged: 2D similarity
(Procrustes) on anchors [33, 263, 133, 362, 1] (eye corners + nose tip)
to the mean anchor frame of the full-weight neutral frames; z scaled by
the same factor. 468 face landmarks only (iris 468-477 not averaged).

Neutral set (smile = max(mouthSmileLeft, mouthSmileRight), from the
dense-window scoring, 18 frames f180-f214):
  FULL WEIGHT (1.0): f192, f194, f196, f198, f200, f202, f204
    smile 0.003-0.016, jawOpen 0.045-0.136 (mouth slightly parted, talking).
  HALF WEIGHT (0.5): f206 — smile 0.036, jawOpen 0.095.
  EXCLUDED: f188, f190 (jawOpen 0.24-0.30, mouth open mid-speech);
    f208-f214 (smile 0.06-0.12, rising); every other sampled frame
    (smile 0.18-0.92).
  EXCLUDED from the identity (diagnostic only): the FRONTAL frames f8/f12/
    f28/f32 — nose_x_ratio 0.48-0.51, eye tilt ~0 deg, biggest faces in
    frame — but smile 0.18-0.25, so they are NOT neutral and must not bake
    a smile into the base. They are fitted separately as a labelled
    diagnostic (see FIT-REPORT) to separate yaw error from smile error.

KNOWN LIMITS of this identity (stated, not hidden):
  - YAW: the neutral window is turned, not frontal. Nose-tip x across the
    cheek line (234->454) sits at 0.30 (frontal = 0.50), eye tilt -1 to
    -6 deg. The 2D similarity alignment does NOT correct out-of-plane yaw,
    so one side of the face is foreshortened in the fit. The frontal
    frames are yaw-free but smiling — there is no frame in this clip that
    is BOTH frontal AND neutral.
  - MOUTH PARTED: jawOpen 0.045-0.136 in the neutral set, upper teeth
    visible — she is mid-speech. The fitted neutral will carry a slightly
    parted mouth; the build must close it (or note it) rather than bake it.
  - BROWS RAISED: browInnerUp 0.15-0.32 across the neutral set — brow
    height is the weakest identity measurement (same caveat as Pilot 1).
  - All 7 full-weight frames are consecutive within ~0.5 s — effectively
    one held pose, so the average does not span multiple moments.
"""
import json, math, os
import numpy as np

FIT = os.path.expanduser("~/workspace/buildabod-custom/fit")
SRC = os.path.join(FIT, "frame_landmarks_dense")
ANCHORS = [33, 263, 133, 362, 1]

# frame -> (weight, reason)
FRAMES = {
    192: (1.0, "neutral, smile 0.003, jawOpen 0.136"),
    194: (1.0, "neutral, smile 0.007, jawOpen 0.118"),
    196: (1.0, "neutral, smile 0.004, jawOpen 0.101"),
    198: (1.0, "neutral, smile 0.006, jawOpen 0.067"),
    200: (1.0, "neutral, smile 0.004, jawOpen 0.051"),
    202: (1.0, "neutral, smile 0.005, jawOpen 0.046"),
    204: (1.0, "neutral, smile 0.016, jawOpen 0.129"),
    206: (0.5, "near-neutral, smile 0.036, jawOpen 0.095, down-weighted"),
}

def load(frame):
    with open(os.path.join(SRC, f"frame_{frame}.json")) as f:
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
    recs = {f: load(f) for f in FRAMES}
    P = {f: pts(r) for f, r in recs.items()}
    assert all(p.shape == (478, 3) for p in P.values())
    weights = {f: v[0] for f, v in FRAMES.items()}
    used = [f for f, w in weights.items() if w > 0]
    full = [f for f in used if weights[f] == 1.0]
    target = np.mean([P[f][ANCHORS, :2] for f in full], axis=0)
    aligned = {}
    for f, p in P.items():
        R, s, t = similarity_to(p[ANCHORS, :2], target)
        aligned[f] = apply(p, R, s, t)
        print(f"f{f}: align scale={s:.4f} rot_deg={math.degrees(math.atan2(R[1,0], R[0,0])):.2f}")

    W = np.array([weights[f] for f in used])
    stack = np.stack([aligned[f] for f in used])
    avg = np.average(stack, axis=0, weights=W)
    spread = stack.std(axis=0)
    fw = float(np.mean([np.hypot(*(aligned[f][454, :2] - aligned[f][234, :2]))
                        for f in used]))
    print(f"aligned mean face width (normalised): {fw:.4f}")

    # yaw diagnostic on the averaged landmarks
    nose_ratio = float((avg[1, 0] - avg[234, 0]) / (avg[454, 0] - avg[234, 0]))
    print(f"identity nose_x_ratio={nose_ratio:.3f} (0.5=frontal)")

    identity = {
        "tool": "identity averaging over MediaPipe Face Landmarker outputs "
                "(video 2509 neutral window, Build-A-Bod custom)",
        "source": "video 2509 (v2509.mp4, SHA256 a048b137cb260f064977b8e3da8528b75defe46a3edc99eda6074fcdfab4491a, "
                  "H.264 576x1024, 8.08 s, 30 fps); frames scored by score_frames_2509.py",
        "frames_used": used,
        "weights": {str(f): weights[f] for f in used},
        "frames_excluded": [
            {"frame": 188, "reason": "jawOpen 0.304, mouth open mid-speech", "weight": 0.0},
            {"frame": 190, "reason": "jawOpen 0.237, mouth open mid-speech", "weight": 0.0},
            {"frame": 208, "reason": "smile 0.063, rising", "weight": 0.0},
            {"frame": 210, "reason": "smile 0.081, rising", "weight": 0.0},
            {"frame": 212, "reason": "smile 0.102, rising", "weight": 0.0},
            {"frame": 214, "reason": "smile 0.118, rising", "weight": 0.0},
            {"frame": "all others (f0-f184, f216-f240 sampled)",
             "reason": "smile 0.18-0.92 (clip median 0.69); not neutral", "weight": 0.0},
            {"frame": "f8/f12/f28/f32 (frontal)",
             "reason": "frontal (nose_x_ratio 0.48-0.51) but smile 0.18-0.25 — NOT neutral; "
                       "fitted separately as a labelled diagnostic only, never averaged in",
             "weight": 0.0},
        ],
        "alignment": "2D similarity (Procrustes) on anchors [33, 263, 133, 362, 1] "
                     "(eye corners + nose tip) to the mean anchor frame of the full-weight "
                     "neutral frames; z scaled by the same factor",
        "landmark_count": 468,
        "note": "Identity set is the 468 face landmarks only (iris 468-477 not averaged). "
                "KNOWN LIMITS: (1) YAW — neutral window is turned, nose_x_ratio 0.30 "
                "(frontal 0.50), eye tilt -1 to -6 deg; 2D similarity does not correct "
                "out-of-plane yaw, so one side is foreshortened in the fit. No frame in "
                "this clip is BOTH frontal AND neutral. (2) MOUTH PARTED — jawOpen "
                "0.045-0.136 in the neutral set, upper teeth visible, mid-speech; the "
                "fitted neutral will carry a slightly parted mouth. (3) BROWS RAISED — "
                "browInnerUp 0.15-0.32, brow height is the weakest measurement. "
                "(4) All 7 full-weight frames are consecutive within ~0.5 s — one held pose.",
        "nose_x_ratio_identity": round(nose_ratio, 3),
        "mean_face_width_normalised": round(fw, 6),
        "gate_reference": ("§6 gate: mean error <=3 pct of face width, no single landmark >6 pct. "
                           "In aligned normalised units that is mean <= %.4f, max <= %.4f."
                           % (0.03 * fw, 0.06 * fw)),
        "occluded_landmarks": {},
        "occluded_landmark_indices_flat": [],
        "landmarks": [
            {"index": i, "x": round(float(avg[i, 0]), 6), "y": round(float(avg[i, 1]), 6),
             "z": round(float(avg[i, 2]), 6),
             "spread_within_averaged": round(float(np.linalg.norm(spread[i, :2])), 6)}
            for i in range(468)
        ],
    }
    with open(os.path.join(FIT, "identity_landmarks_2509.json"), "w") as f:
        json.dump(identity, f, indent=2)
    s = np.array([np.linalg.norm(spread[i, :2]) / fw * 100 for i in range(468)])
    print(f"spread within averaged set (pct of face width): mean={s.mean():.2f}% "
          f"median={np.median(s):.2f}% max={s.max():.2f}%")
    worst = np.argsort(s)[-5:][::-1]
    print("least stable landmarks (index, spread %fw):",
          [(int(i), round(float(s[i]), 2)) for i in worst])

if __name__ == "__main__":
    main()
