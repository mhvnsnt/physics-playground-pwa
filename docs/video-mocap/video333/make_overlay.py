#!/usr/bin/env python3
"""Video 333 overlay: H.264 source + pose skeleton (green) + face-mesh dots (cyan)
+ hand dots (red). Same draw routine for video frames and stills. No tongue
points are ever drawn: no tongue channel exists in these trackers."""
import csv, os, cv2

BASE = os.path.dirname(os.path.abspath(__file__))
JOINTS = ["nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye", "r_eye_out",
          "l_ear", "r_ear", "l_mouth", "r_mouth", "l_shoulder", "r_shoulder",
          "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_pinky", "r_pinky",
          "l_index", "r_index", "l_thumb", "r_thumb", "l_hip", "r_hip",
          "l_knee", "r_knee", "l_ankle", "r_ankle", "l_heel", "r_heel", "l_foot", "r_foot"]
LINKS = [("nose", "l_eye_in"), ("l_eye_in", "l_eye"), ("l_eye", "l_eye_out"),
         ("nose", "r_eye_in"), ("r_eye_in", "r_eye"), ("r_eye", "r_eye_out"),
         ("l_mouth", "r_mouth"), ("l_shoulder", "r_shoulder"),
         ("l_shoulder", "l_elbow"), ("l_elbow", "l_wrist"),
         ("r_shoulder", "r_elbow"), ("r_elbow", "r_wrist"),
         ("l_shoulder", "l_hip"), ("r_shoulder", "r_hip"), ("l_hip", "r_hip"),
         ("l_hip", "l_knee"), ("l_knee", "l_ankle"), ("l_ankle", "l_heel"), ("l_heel", "l_foot"),
         ("r_hip", "r_knee"), ("r_knee", "r_ankle"), ("r_ankle", "r_heel"), ("r_heel", "r_foot"),
         ("l_wrist", "l_thumb"), ("l_wrist", "l_index"), ("l_wrist", "l_pinky"),
         ("r_wrist", "r_thumb"), ("r_wrist", "r_index"), ("r_wrist", "r_pinky")]


def load(path):
    rows = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            rows[int(r["frame"])] = r
    return rows


def draw(frame, fi, pose, face, hands):
    h, w = frame.shape[:2]
    fr = face.get(fi)
    if fr and fr.get("detected") == "1":
        for i in range(478):
            try:
                x = float(fr[f"lm{i}_x"]); y = float(fr[f"lm{i}_y"])
            except Exception:
                continue
            if 0 <= x <= 1 and 0 <= y <= 1:
                cv2.circle(frame, (int(x * w), int(y * h)), 3, (255, 255, 0), -1)
    pr = pose.get(fi)
    if pr and pr.get("detected") == "1":
        pts = {}
        for j in JOINTS:
            try:
                x = float(pr[j + "_x"]); y = float(pr[j + "_y"])
            except Exception:
                continue
            if 0 <= x <= 1 and 0 <= y <= 1:
                pts[j] = (int(x * w), int(y * h))
        for a, b in LINKS:
            if a in pts and b in pts:
                cv2.line(frame, pts[a], pts[b], (0, 255, 0), 3)
        for p in pts.values():
            cv2.circle(frame, p, 5, (0, 255, 0), -1)
    hr = hands.get(fi)
    if hr and hr.get("detected") == "1":
        try:
            n = int(hr["n_hands"])
        except Exception:
            n = 0
        for hi in range(n):
            for li in range(21):
                try:
                    x = float(hr[f"hand{hi}_lm{li}_x"]); y = float(hr[f"hand{hi}_lm{li}_y"])
                except Exception:
                    continue
                if 0 <= x <= 1 and 0 <= y <= 1:
                    cv2.circle(frame, (int(x * w), int(y * h)), 4, (0, 0, 255), -1)
    cv2.putText(frame, f"video 333 frame {fi}", (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    return frame


def main():
    pose = load(os.path.join(BASE, "vpose.csv"))
    face = load(os.path.join(BASE, "vface_mesh.csv"))
    hands = load(os.path.join(BASE, "vhands.csv"))
    cap = cv2.VideoCapture(os.path.join(BASE, "v333_h264.mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(os.path.join(BASE, "v333_overlay.mp4"),
                          cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    stills = {0, 51, 101}
    fi = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = draw(frame, fi, pose, face, hands)
        out.write(frame)
        if fi in stills:
            cv2.imwrite(os.path.join(BASE, f"overlay_f{fi}.jpg"), frame)
        fi += 1
    cap.release(); out.release()
    print("overlay frames:", fi)


if __name__ == "__main__":
    main()
