import csv, cv2, sys
SRC = "/home/hatch/workspace/video-mocap/video171/v171.mp4"
CSV = "/home/hatch/workspace/video-mocap/video171/v171_pose.csv"
OUT = "/home/hatch/workspace/video-mocap/video171/v171_part2_male_overlay.mp4"
START, END = 310, 467
JOINTS = ["nose","l_eye_in","l_eye","l_eye_out","r_eye_in","r_eye","r_eye_out",
          "l_ear","r_ear","l_mouth","r_mouth","l_shoulder","r_shoulder",
          "l_elbow","r_elbow","l_wrist","r_wrist","l_pinky","r_pinky",
          "l_index","r_index","l_thumb","r_thumb","l_hip","r_hip",
          "l_knee","r_knee","l_ankle","r_ankle","l_heel","r_heel","l_foot","r_foot"]
LINKS = [("nose","l_eye_in"),("l_eye_in","l_eye"),("l_eye","l_eye_out"),
         ("nose","r_eye_in"),("r_eye_in","r_eye"),("r_eye","r_eye_out"),
         ("l_mouth","r_mouth"),("l_shoulder","r_shoulder"),
         ("l_shoulder","l_elbow"),("l_elbow","l_wrist"),
         ("r_shoulder","r_elbow"),("r_elbow","r_wrist"),
         ("l_shoulder","l_hip"),("r_shoulder","r_hip"),("l_hip","r_hip"),
         ("l_hip","l_knee"),("l_knee","l_ankle"),("l_ankle","l_heel"),("l_heel","l_foot"),
         ("r_hip","r_knee"),("r_knee","r_ankle"),("r_ankle","r_heel"),("r_heel","r_foot"),
         ("l_wrist","l_thumb"),("l_wrist","l_index"),("l_wrist","l_pinky"),
         ("r_wrist","r_thumb"),("r_wrist","r_index"),("r_wrist","r_pinky")]
rows = {}
with open(CSV) as f:
    for r in csv.DictReader(f):
        rows[int(r["frame"])] = r
cap = cv2.VideoCapture(SRC)
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = 30.0
vw = cv2.VideoWriter(OUT, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
fi = 0; written = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    if START <= fi <= END:
        r = rows.get(fi)
        pts = {}
        if r and r["detected"] == "1":
            for j in JOINTS:
                try:
                    x = float(r[j + "_x"]); y = float(r[j + "_y"]); v = float(r[j + "_v"])
                except (TypeError, ValueError):
                    continue
                if v >= 0.5:
                    pts[j] = (int(x * w), int(y * h))
            for a, b in LINKS:
                if a in pts and b in pts:
                    cv2.line(frame, pts[a], pts[b], (0, 255, 0), 3)
            for p in pts.values():
                cv2.circle(frame, p, 6, (0, 0, 255), -1)
        cv2.rectangle(frame, (0, 0), (w, 70), (0, 0, 0), -1)
        cv2.putText(frame, "VIDEO 171 - PART 2 - MALE - DANCE/GESTURE", (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        vw.write(frame); written += 1
    fi += 1
cap.release(); vw.release()
print("wrote", written, "frames to", OUT)
