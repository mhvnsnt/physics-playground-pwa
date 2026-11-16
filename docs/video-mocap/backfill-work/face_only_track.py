#!/usr/bin/env python3
"""Face-only full-frame backfill: 478 face mesh + 52 blendshapes + eyes/lips derived.
Faster than the 4-model tracker; pose/hands/bodyparams already exist sampled for these videos.
2D only, no cm, no tongue channel (this tracker's blendshape output has no tongue category)."""
import cv2, csv, os, math, sys, json
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
VIDEO, OUTDIR, PREFIX = sys.argv[1], sys.argv[2], sys.argv[3]
MAXW = 640
def dist(a,b): return math.hypot(a[0]-b[0], a[1]-b[1]) if a and b else None
def main():
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    opts = mp_vision.FaceLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path="/home/hatch/workspace/video-mocap/face-mocap/face_landmarker.task"), running_mode=mp_vision.RunningMode.VIDEO, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    face_rows, blend_rows, eye_rows = [], [], []
    with mp_vision.FaceLandmarker.create_from_options(opts) as face:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok: break
            if frame.shape[1] > MAXW:
                frame = cv2.resize(frame, (MAXW, int(frame.shape[0]*MAXW/frame.shape[1])))
            ts_ms = int(i/fps*1000); t = round(i/fps, 3)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            fr = face.detect_for_video(mp_img, ts_ms)
            flm = fr.face_landmarks[0] if fr.face_landmarks else None
            frow = {"frame": i, "t": t, "detected": 1 if flm else 0}
            if flm:
                for idx, lm in enumerate(flm):
                    frow[f"lm{idx}_x"]=round(lm.x,4); frow[f"lm{idx}_y"]=round(lm.y,4); frow[f"lm{idx}_z"]=round(lm.z,4)
            face_rows.append(frow)
            brow = {"frame": i, "t": t, "detected": 1 if fr.face_blendshapes else 0}
            if fr.face_blendshapes:
                for c in fr.face_blendshapes[0]: brow[c.category_name]=round(c.score,4)
            blend_rows.append(brow)
            erow = {"frame": i, "t": t, "detected": 1 if flm else 0}
            if flm:
                def P(idx): return (flm[idx].x, flm[idx].y)
                l_eye_w = dist(P(33), P(133)); r_eye_w = dist(P(263), P(362))
                l_c = ((P(33)[0]+P(133)[0])/2, (P(33)[1]+P(133)[1])/2); r_c = ((P(263)[0]+P(362)[0])/2, (P(263)[1]+P(362)[1])/2)
                l_iris = (sum(flm[k].x for k in range(468,473))/5, sum(flm[k].y for k in range(468,473))/5)
                r_iris = (sum(flm[k].x for k in range(473,478))/5, sum(flm[k].y for k in range(473,478))/5)
                mw = dist(P(61), P(291)); mh = dist(P(13), P(14))
                erow.update({"eye_open_l": round(dist(P(159),P(145))/l_eye_w,4) if l_eye_w else "",
                    "eye_open_r": round(dist(P(386),P(374))/r_eye_w,4) if r_eye_w else "",
                    "gaze_dx_l": round((l_iris[0]-l_c[0])/l_eye_w,4) if l_eye_w else "",
                    "gaze_dy_l": round((l_iris[1]-l_c[1])/l_eye_w,4) if l_eye_w else "",
                    "gaze_dx_r": round((r_iris[0]-r_c[0])/r_eye_w,4) if r_eye_w else "",
                    "gaze_dy_r": round((r_iris[1]-r_c[1])/r_eye_w,4) if r_eye_w else "",
                    "jaw_open": round(mh,4), "mouth_width": round(mw,4)})
                if fr.face_blendshapes:
                    d = {c.category_name: round(c.score,4) for c in fr.face_blendshapes[0]}
                    for k in ["eyeBlinkLeft","eyeBlinkRight","browInnerUp","jawOpen","mouthSmileLeft","mouthSmileRight","mouthPucker","mouthStretchLeft","mouthStretchRight"]:
                        erow[k]=d.get(k,"")
            eye_rows.append(erow)
            i += 1
            if i % 300 == 0: print(f"frame {i} face={bool(flm)}", flush=True)
    cap.release()
    def write(name, rows):
        keys=[]
        for r in rows:
            for k in r:
                if k not in keys: keys.append(k)
        with open(os.path.join(OUTDIR, name), "w", newline="") as f:
            w=csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
        print(name, len(rows), "rows")
    write(f"{PREFIX}_face_mesh.csv", face_rows)
    write(f"{PREFIX}_face_blendshapes.csv", blend_rows)
    write(f"{PREFIX}_eyes_lips.csv", eye_rows)
    print(json.dumps({"frames": i, "fps": fps, "face_det": sum(r["detected"] for r in face_rows)}))
if __name__ == "__main__":
    main()
