"""Encode the Adri face-keys frame sequence into the labelled mp4.

Reads ~/workspace/adri-face-keys/timings.json and frames/frame_####.png,
burns each key's name (+ group) onto its segment with ffmpeg drawtext,
and writes adri_face_keys.mp4 (480x640, 24 fps, H.264).

Usage:
  python3 encode_adri_face_keys.py
"""
import json, os, subprocess, sys

OUTDIR = "/home/hatch/workspace/adri-face-keys"
FRAMEDIR = os.path.join(OUTDIR, "frames")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def esc(text):
    # ffmpeg drawtext escaping for a single-quoted text value
    return (text.replace("\\", "\\\\").replace("'", "\\'").replace(":", "\\:")
                .replace("%", "\\%").replace("\n", " "))

def main():
    timings = json.load(open(os.path.join(OUTDIR, "timings.json")))
    fps = timings["fps"]
    segs = timings["segments"]
    total = timings["total_frames"]
    # sanity: frames on disk
    frames = sorted(f for f in os.listdir(FRAMEDIR) if f.endswith(".png"))
    assert len(frames) == total, "frames on disk %d != total %d" % (len(frames), total)
    print("frames on disk:", len(frames), "total:", total)

    filters = []
    # lead-in title
    t0 = 0.0
    t1 = (timings["lead_in"]) / fps
    filters.append(
        "drawtext=fontfile={font}:text='{txt}':fontsize=30:fontcolor=white:"
        "box=1:boxcolor=black@0.55:boxborderw=12:x=(w-text_w)/2:y=h-90:"
        "enable='between(t,{a:.3f},{b:.3f})'".format(
            font=FONT, txt=esc("Adri — all 146 face keys"),
            a=t0, b=t1))
    for s in segs:
        a = (s["start_frame"] - 1) / fps
        b = (s["end_frame"] - 1) / fps
        label = "%s — %s" % (s["group"], s["key"])
        filters.append(
            "drawtext=fontfile={font}:text='{txt}':fontsize=26:fontcolor=white:"
            "box=1:boxcolor=black@0.55:boxborderw=12:x=(w-text_w)/2:y=h-90:"
            "enable='between(t,{a:.3f},{b:.3f})'".format(
                font=FONT, txt=esc(label), a=a, b=b))
    # tail card
    a = (total - timings["tail"]) / fps
    b = total / fps
    filters.append(
        "drawtext=fontfile={font}:text='{txt}':fontsize=30:fontcolor=white:"
        "box=1:boxcolor=black@0.55:boxborderw=12:x=(w-text_w)/2:y=h-90:"
        "enable='between(t,{a:.3f},{b:.3f})'".format(
            font=FONT, txt=esc("Adri — 146 face keys, done"),
            a=a, b=b))

    vf = ",".join(filters)
    out = os.path.join(OUTDIR, "adri_face_keys.mp4")
    cmd = ["ffmpeg", "-y", "-framerate", str(fps), "-i",
           os.path.join(FRAMEDIR, "frame_%04d.png"),
           "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-movflags", "+faststart", out]
    print("encoding", len(filters), "drawtext filters ...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        print(r.stderr[-3000:])
        sys.exit("ffmpeg failed")
    print("DONE", out, os.path.getsize(out), "bytes")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size", "-show_entries", "stream=width,height,r_frame_rate",
         "-of", "json", out], capture_output=True, text=True)
    print(probe.stdout)

if __name__ == "__main__":
    main()
