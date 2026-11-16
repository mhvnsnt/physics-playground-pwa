#!/usr/bin/env python3
"""DIAGNOSTIC ONLY — frontal slight-smile identity for video 2509.

Averages the FRONTAL frames f8, f12, f28, f32 (nose_x_ratio 0.48-0.51,
eye tilt ~0 deg, biggest faces in frame) at equal weight, using the same
Procrustes alignment as average_identity_2509.py. These frames are
NOT neutral (smile 0.18-0.25, jawOpen 0.016-0.036, mouth closed) — they
must NEVER be used as the fit identity. Purpose: separate yaw error from
smile error. If this frontal set fits well and the yawed neutral set does
not, the failure is the yaw. If this also fails, the cause lies elsewhere
(perspective, resolution, mouth).
Output: identity_landmarks_2509_frontal_diag.json (labelled diagnostic).
"""
import json, math, os
import numpy as np

FIT = os.path.expanduser("~/workspace/buildabod-custom/fit")
SRC = os.path.join(FIT, "frame_landmarks")
ANCHORS = [33, 263, 133, 362, 1]
FRAMES = [8, 12, 28, 32]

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
    target = np.mean([P[f][ANCHORS, :2] for f in FRAMES], axis=0)
    aligned = {}
    for f, p in P.items():
        R, s, t = similarity_to(p[ANCHORS, :2], target)
        aligned[f] = apply(p, R, s, t)
        print(f"f{f}: align scale={s:.4f} rot_deg={math.degrees(math.atan2(R[1,0], R[0,0])):.2f}")
    stack = np.stack([aligned[f] for f in FRAMES])
    avg = stack.mean(axis=0)
    fw = float(np.mean([np.hypot(*(aligned[f][454, :2] - aligned[f][234, :2])) for f in FRAMES]))
    nose_ratio = float((avg[1, 0] - avg[234, 0]) / (avg[454, 0] - avg[234, 0]))
    print(f"frontal-diag nose_x_ratio={nose_ratio:.3f} face_width_norm={fw:.4f}")
    identity = {
        "tool": "DIAGNOSTIC ONLY — frontal slight-smile identity, never the fit identity",
        "source": "video 2509 frames f8, f12, f28, f32 (smile 0.18-0.25, mouth closed); "
                  "frontal (nose_x_ratio 0.48-0.51) but NOT neutral",
        "frames_used": FRAMES,
        "landmark_count": 468,
        "note": "Diagnostic to separate yaw error from smile error. Smile is baked into "
                "these landmarks (mouth corners lifted) — a fit on this set cannot be "
                "used for the build.",
        "nose_x_ratio_identity": round(nose_ratio, 3),
        "mean_face_width_normalised": round(fw, 6),
        "occluded_landmarks": {},
        "occluded_landmark_indices_flat": [],
        "landmarks": [
            {"index": i, "x": round(float(avg[i, 0]), 6), "y": round(float(avg[i, 1]), 6),
             "z": round(float(avg[i, 2]), 6)}
            for i in range(468)
        ],
    }
    with open(os.path.join(FIT, "identity_landmarks_2509_frontal_diag.json"), "w") as f:
        json.dump(identity, f, indent=2)
    print("wrote identity_landmarks_2509_frontal_diag.json")

if __name__ == "__main__":
    main()
