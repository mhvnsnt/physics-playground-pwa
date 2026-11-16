"""JOB 1 overlays: original footage + MediaPipe pose skeleton + face-mesh dots + hand dots.
Adapted from video171/make_overlay.py (same pose joints/links, same green/red style).
Face mesh: all 478 landmarks drawn as small cyan dots where face_detected=1.
No tongue points are ever drawn: no tongue channel exists in these trackers.
Stills use the exact same draw routine as the video frames (same frame, same overlay).
Usage: python3 make_overlays_job1.py  (jobs defined at bottom; run one at a time via JOB env var)
"""
import csv, os, sys
import cv2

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

def load_rows(path):
    rows = {}
    if not path or not os.path.exists(path):
        return rows
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                rows[int(r["frame"])] = r
            except Exception:
                pass
    return rows

def draw(frame, fi, pose, face, hands, label):
    h, w = frame.shape[:2]
    scale = w / 720.0
    # face mesh dots first (under skeleton)
    fr = face.get(fi)
    if fr and fr.get("detected") == "1":
        r = max(2, int(round(3 * scale)))
        for i in range(478):
            try:
                x = float(fr[f"lm{i}_x"]); y = float(fr[f"lm{i}_y"])
            except Exception:
                continue
            if 0 <= x <= 1 and 0 <= y <= 1:
                cv2.circle(frame, (int(x * w), int(y * h)), r, (255, 255, 0), -1)
    # pose skeleton
    pr = pose.get(fi)
    if pr and pr.get("detected") == "1":
        pts = {}
        for j in JOINTS:
            try:
                x = float(pr[j + "_x"]); y = float(pr[j + "_y"]); v = float(pr[j + "_v"])
            except Exception:
                continue
            if v >= 0.5 and 0 <= x <= 1.2 and 0 <= y <= 1.2:
                pts[j] = (int(x * w), int(y * h))
        lw = max(2, int(round(3 * scale)))
        for a, b in LINKS:
            if a in pts and b in pts:
                cv2.line(frame, pts[a], pts[b], (0, 255, 0), lw)
        for p in pts.values():
            cv2.circle(frame, p, max(4, int(round(6 * scale))), (0, 0, 255), -1)
    # hand dots
    hr = hands.get(fi)
    if hr and hr.get("detected") == "1":
        for hi in (0, 1):
            for li in range(21):
                try:
                    x = float(hr[f"hand{hi}_lm{li}_x"]); y = float(hr[f"hand{hi}_lm{li}_y"])
                except Exception:
                    continue
                if 0 <= x <= 1 and 0 <= y <= 1:
                    cv2.circle(frame, (int(x * w), int(y * h)), max(3, int(round(4 * scale))), (255, 0, 255), -1)
    # label bar (fit text to width)
    bar = max(70, int(round(70 * scale)))
    cv2.rectangle(frame, (0, 0), (w, bar), (0, 0, 0), -1)
    fs = 1.0 * scale
    while fs > 0.4:
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, fs, 2)
        if tw <= w - 30:
            break
        fs -= 0.1
    cv2.putText(frame, label, (15, int(bar * 0.62)), cv2.FONT_HERSHEY_SIMPLEX, fs, (255, 255, 255), 2)
    return frame

def run(src, folder, prefix, start, end, label, stills, out_video):
    base = f"/home/hatch/workspace/video-mocap/{folder}"
    pose = load_rows(os.path.join(base, prefix + "_pose.csv"))
    face = load_rows(os.path.join(base, prefix + "_face_mesh.csv"))
    hands = load_rows(os.path.join(base, prefix + "_hands.csv"))
    outdir = os.path.join(base, "overlays")
    os.makedirs(outdir, exist_ok=True)
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        print("FAIL open", src); return 0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    vw = None
    if out_video:
        vw = cv2.VideoWriter(os.path.join(outdir, out_video), cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (w, h))
    fi = 0; written = 0; saved = []
    still_set = set(stills)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if start <= fi <= end:
            frame = draw(frame, fi, pose, face, hands, label)
            if vw is not None:
                vw.write(frame); written += 1
            if fi in still_set:
                p = os.path.join(outdir, f"{prefix}_overlay_f{fi:04d}.png")
                cv2.imwrite(p, frame); saved.append(p)
        fi += 1
    cap.release()
    if vw is not None:
        vw.release()
    print(f"DONE {folder} video_frames={written} stills={saved} size={w}x{h} range={start}-{end}")
    return written

JOBS = {
    # name: (src, folder, prefix, start, end, label, stills, out_video or None)
    "171p2_stills": ("/home/hatch/workspace/video-mocap/video171/v171.mp4", "video171", "v171",
                     310, 467, "VIDEO 171 - PART 2 - MALE - DANCE/GESTURE",
                     [320, 336, 400, 454], None),
    "171p1": ("/home/hatch/workspace/video-mocap/video171/v171.mp4", "video171", "v171",
              0, 305, "VIDEO 171 - PART 1 - FEMALE - REAR CLOSE-UP",
              [118, 185, 205, 300], "v171_part1_female_overlay.mp4"),
    "168": ("/home/hatch/workspace/video-mocap/video168/v168.mp4", "video168", "v168",
            0, 430, "VIDEO 168 - FACE - POUT + TONGUE-OUT (TONGUE NOT TRACKED)",
            [35, 300, 332, 376], "v168_face_overlay.mp4"),
    "147": ("/home/hatch/workspace/video-mocap/video147/v147-h264.mp4", "video147", "v147",
            0, 172, "VIDEO 147 - FACE - HELD CLOSED-MOUTH POUT",
            [30, 62, 108, 150], "v147_face_overlay.mp4"),
    "149": ("/home/hatch/workspace/video-mocap/video149/v149-h264.mp4", "video149", "v149",
            0, 230, "VIDEO 149 - FACE - TALKING / SMILING",
            [8, 148, 204, 230], "v149_face_overlay.mp4"),
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(JOBS)
    for n in names:
        print("== job", n)
        run(*JOBS[n])
