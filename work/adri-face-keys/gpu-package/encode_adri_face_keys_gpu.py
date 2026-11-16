"""Encode the Adri face-keys frame sequence into the labelled mp4.

GPU-ADAPTED COPY of encode_adri_face_keys.py. Changes vs the local script
(only these):
  1. Work dir comes from env var ADRI_WORKDIR (default: current dir), so it
     runs on a Colab / Lightning GPU machine instead of the VM's
     /home/hatch paths.
  2. Font is found, not hard-coded: DejaVuSans at the standard path first,
     then LiberationSans, then the first sans font fc-list reports. Colab
     has DejaVu; a Lightning Studio image may not — the script fails loudly
     instead of encoding with a missing font.
Everything else — timings.json labels, drawtext filters, libx264 crf 20 —
is identical to the local script.

Reads <workdir>/timings.json and frames/frame_####.png, burns each key's
name (+ group) onto its segment with ffmpeg drawtext, and writes
adri_face_keys.mp4 (480x640, 24 fps, H.264).

Usage:
  python3 encode_adri_face_keys_gpu.py
"""
import json, os, subprocess, sys

OUTDIR = os.environ.get("ADRI_WORKDIR", os.getcwd())
FRAMEDIR = os.path.join(OUTDIR, "frames")

def find_font():
    """Find a usable TTF for ffmpeg drawtext. Colab ships DejaVu at the
    standard path; a Lightning Studio image may not — try LiberationSans,
    then whatever fc-list reports first. Fail loudly, never encode fontless."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    try:
        r = subprocess.run(["fc-list", ":sans", "file"], capture_output=True,
                           text=True, timeout=30)
        for line in r.stdout.splitlines():
            path = line.split(":")[0].strip()
            if path.endswith(".ttf") and os.path.exists(path):
                return path
    except Exception:
        pass
    sys.exit("NO FONT FOUND for the text labels — install fonts-dejavu and re-run")

FONT = find_font()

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
