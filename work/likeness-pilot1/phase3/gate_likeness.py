"""Phase 3 — §6 gate on the likeness render (no Blender needed).

Runs MediaPipe Face Landmarker (Apache 2.0, IMAGE mode) on the front
head-and-shoulders likeness render, aligns its 468 landmarks to the v2
identity landmarks (2D similarity on anchors 33/263/133/362/1 — eye corners
+ nose tip, the §6.1 stable points), and reports the §6.1 landmark gate:
mean/median/max as % of face width (face width = the identity set's
mean_face_width_normalised, 0.237633), per-region, worst 10.
Gate: mean <= 3%, no single landmark > 6%.
Also reports the §6.2 feature gates that are measurable from the build log
(locs count/length, piercings, no glasses) — the visual ones are marked
"check the renders by eye".

Run (venv python, LD_LIBRARY_PATH set for MediaPipe):
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib \
  ~/workspace/video-mocap/venv/bin/python gate_likeness.py
Writes likeness_gate.json into phase3/renders/.
"""
import json, os
import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

PHASE3 = os.path.expanduser("~/workspace/likeness-pilot1/phase3")
RENDER = os.path.join(PHASE3, "renders", "daldri_likeness_front_hs.png")
IDENT = os.path.expanduser("~/workspace/likeness-pilot1/landmarks_v2/identity_landmarks_v2.json")
LMAP = os.path.expanduser("~/workspace/likeness-pilot1/ict-fit/ict_landmark_map.json")
MODEL = os.path.expanduser("~/workspace/video-mocap/face-mocap/face_landmarker.task")
OUT = os.path.join(PHASE3, "renders", "likeness_gate.json")
ANCHORS = [33, 263, 133, 362, 1]


def umeyama2d(P, Q):
    muP, muQ = P.mean(0), Q.mean(0)
    X, Y = P - muP, Q - muQ
    C = (Y.T @ X) / len(P)
    U, S, Vt = np.linalg.svd(C)
    d = np.sign(np.linalg.det(U @ Vt))
    D = np.diag([1, d])
    R = U @ D @ Vt
    s = float((S * np.array([1, d])).sum() / ((X ** 2).sum() / len(P)))
    t = muQ - s * R @ muP
    return s, R, t


def main():
    ident = json.load(open(IDENT))
    id_lm = np.array([[l["x"], l["y"]] for l in ident["landmarks"]], dtype=float)
    face_w = float(ident["mean_face_width_normalised"])
    regions = [json.load(open(LMAP))["map"][str(i)]["region"] for i in range(468)]

    img_bgr = cv2.imread(RENDER)
    assert img_bgr is not None, "cannot read render %s" % RENDER
    h, w = img_bgr.shape[:2]
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=MODEL),
        running_mode=mp_vision.RunningMode.IMAGE,
        num_faces=1, output_face_blendshapes=True,
        min_face_detection_confidence=0.5)
    with mp_vision.FaceLandmarker.create_from_options(opts) as lm:
        img = mp.Image(image_format=mp.ImageFormat.SRGB,
                       data=cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
        res = lm.detect(img)
    assert res.face_landmarks, "no face detected in the render"
    ren = np.array([[p.x, p.y] for p in res.face_landmarks[0][:468]], dtype=float)
    print("render %dx%d, face detected, %d landmarks" % (w, h, len(ren)))

    s, R, t = umeyama2d(ren[ANCHORS], id_lm[ANCHORS])
    ren_al = s * (ren @ R.T) + t
    err = np.linalg.norm(ren_al - id_lm, axis=1)  # normalised units
    err_pct = err / face_w * 100.0
    print("alignment: scale %.4f (render->identity)" % s)

    per_region = {}
    for rg in sorted(set(regions)):
        sel = np.array([x == rg for x in regions])
        per_region[rg] = {"n": int(sel.sum()),
                          "mean_err": round(float(err_pct[sel].mean()), 3),
                          "max_err": round(float(err_pct[sel].max()), 3)}
    worst = np.argsort(-err_pct)[:10]
    report = {
        "render": RENDER,
        "reference": IDENT,
        "face_width_normalised": face_w,
        "gate": "mean <= 3%, no single landmark > 6% (§6.1)",
        "mean_err": round(float(err_pct.mean()), 3),
        "median_err": round(float(np.median(err_pct)), 3),
        "max_err": round(float(err_pct.max()), 3),
        "pass": bool(err_pct.mean() <= 3.0 and err_pct.max() <= 6.0),
        "per_region": per_region,
        "worst_landmarks": [{"landmark": int(i), "region": regions[i],
                             "err": round(float(err_pct[i]), 3)} for i in worst],
    }
    # §6.2 feature gates (measured from the build log; visual checks are by eye)
    build = json.load(open(os.path.join(PHASE3, "likeness_build_log.json")))
    report["feature_gates"] = {
        "locs_count": build["locs"]["count"],
        "locs_count_gate": "photos show ~40-60 locs; count within ±20%",
        "locs_longest_m": max(l["length_m"] for l in build["locs"]["items"]),
        "locs_longest_gate": "longest loc reaches the collarbone (tip z ~2.24-2.32 on Daldri)",
        "piercings": [p["name"] for p in build["piercings"]],
        "glasses_in_render": "none (no-glasses likeness; Eye Glass meshes untouched)",
        "visual_checks_owed": "centre part visible; locs purple with dark roots; "
                               "face reads as the woman at first glance (side-by-side)",
    }
    # §6.3 animation gate (from the render log)
    rlog = json.load(open(os.path.join(PHASE3, "renders", "likeness_render_log.json")))
    report["animation_gate"] = rlog.get("animation_gate", {})
    print(json.dumps({k: v for k, v in report.items() if k != "worst_landmarks"}, indent=1))
    print("worst:", report["worst_landmarks"])
    print("GATE:", "PASS" if report["pass"] else "FAIL")
    with open(OUT, "w") as f:
        json.dump(report, f, indent=2)
    print("written", OUT)


if __name__ == "__main__":
    main()
