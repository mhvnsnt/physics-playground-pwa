import sys, os, cv2
sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from make_overlays_job1 import load_rows, draw
base = "/home/hatch/workspace/video-mocap/masturhub-109026"
pose = load_rows(os.path.join(base, "vpose.csv"))
face = load_rows(os.path.join(base, "vface_mesh.csv"))
hands = load_rows(os.path.join(base, "vhands.csv"))
outdir = os.path.join(base, "overlays"); os.makedirs(outdir, exist_ok=True)
stills = {725, 1145, 2379, 2710}
cap = cv2.VideoCapture(os.path.join(base, "video.mp4"))
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
vw = cv2.VideoWriter(os.path.join(outdir, "m109026_overlay.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 29.97, (w, h))
fi = 0; written = 0
while True:
    ok, frame = cap.read()
    if not ok: break
    frame = draw(frame, fi, pose, face, hands, "MASTURHUB 109026 - FACE/HAND TRACKING (NO TONGUE CHANNEL)")
    vw.write(frame); written += 1
    if fi in stills:
        cv2.imwrite(os.path.join(outdir, f"m109026_overlay_f{fi:04d}.png"), frame)
    fi += 1
cap.release(); vw.release()
print("DONE frames", written)
