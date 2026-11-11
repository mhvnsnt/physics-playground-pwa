#!/usr/bin/env python3
"""Physique Lab Video Downloader — our own original video downloader.

Name it exactly that everywhere: Physique Lab Video Downloader.

Public pattern only (the same pattern any downloader site shows):
  paste a link -> resolve the canonical page -> list HD/SD formats
  -> download an MP4 -> probe it with ffprobe -> write motion notes.

Implementation is original code built on the industry-standard tools
yt-dlp and ffmpeg/ffprobe. It does NOT copy any downloader site's code,
does NOT use any downloader site's service, does NOT bypass a login,
a paywall, DRM, or a private-content gate. Only links the user sends,
public only. Downloaded media files are kept OUT of the repo.

FIXED ROUTE (2026-11-08, Jay's order — only this downloader from now on,
no GetFVid browser-task workaround, no downloader-site fallback, no
session export): yt-dlp 2026.10.26 (latest; master has the identical
facebook.py) + --impersonate chrome (needs curl_cffi in the venv) +
--no-check-certificates, all four URL forms (share, canonical reel,
m.watch, www watch). Public reels download first try (2508, 2515, 2516).
Gated reels fail honestly with "Cannot parse data" on every form —
Facebook serves no video data for them to a logged-out requester
(login-shell page, no video markers; Tahoe endpoint errors 1357005);
that is the reel's own gate, not a parser bug. The Facebook-specific
entry point with resolve + verify + sidecar JSON + FAILED.md is
fb_download.py in this same directory; this file's download/info
commands use the same hardened flags.

Usage:
  python3 download.py info <url>
  python3 download.py download <url> [--out DIR] [--name STEM]
  python3 download.py probe <file.mp4>
  python3 download.py notes <file.mp4> [--out FILE.json]

yt-dlp is invoked as a Python module (PYTHONPATH must include the
yt-dlp install, e.g. ~/.local/lib/python3.12/site-packages, or install
yt-dlp on PATH). ffmpeg/ffprobe must be on PATH.

Notes output schema: physique-lab.physics-notes/1
  Notes here are MEASURED from the file only: duration, fps, resolution,
  frame count, and scene-change timestamps from ffmpeg. Pose landmarks
  are NOT invented: if MediaPipe is not installed, the notes say so
  plainly (pose_tracking: "pending-mediapipe") and no landmark data
  is claimed.
"""
import json
import os
import subprocess
import sys

TOOL_NAME = "Physique Lab Video Downloader"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def yt_dlp(*args):
    """Run yt-dlp as a module, falling back to the binary on PATH."""
    cmd = [sys.executable, "-m", "yt_dlp", *args]
    r = run(cmd)
    if r.returncode != 0 and "No module named" in r.stderr:
        r = run(["yt-dlp", *args])
    return r


def yt_dlp_hardened(*args):
    """Fixed route (2026-11-08): --impersonate chrome (curl_cffi) +
    --no-check-certificates. Plain retry only if the failure is about
    impersonation itself (curl_cffi missing)."""
    r = yt_dlp("--impersonate", "chrome", "--no-check-certificates", *args)
    if r.returncode != 0 and ("curl_cffi" in r.stderr
                              or "impersonat" in r.stderr.lower()):
        r = yt_dlp("--no-check-certificates", *args)
    return r


def cmd_info(url):
    r = yt_dlp_hardened("--no-warnings", "-j", "--skip-download", url)
    if r.returncode != 0:
        print(f"[{TOOL_NAME}] info failed: {r.stderr.strip()[-500:]}", file=sys.stderr)
        return 1
    d = json.loads(r.stdout)
    formats = []
    for f in d.get("formats") or []:
        if f.get("vcodec") not in (None, "none"):
            formats.append({
                "format_id": f.get("format_id"),
                "ext": f.get("ext"),
                "width": f.get("width"),
                "height": f.get("height"),
                "fps": f.get("fps"),
                "tbr": f.get("tbr"),
            })
    out = {
        "tool": TOOL_NAME,
        "id": d.get("id"),
        "title": d.get("title"),
        "uploader": d.get("uploader"),
        "webpage_url": d.get("webpage_url"),
        "duration_s": d.get("duration"),
        "view_count": d.get("view_count"),
        "video_formats": formats,
    }
    print(json.dumps(out, indent=2))
    return 0


def cmd_download(url, outdir, stem):
    os.makedirs(outdir, exist_ok=True)
    template = os.path.join(outdir, (stem or "%(title).80s") + ".%(ext)s")
    # HD first: best video + best audio merged to MP4; yt-dlp falls back
    # to the best single MP4 if no separate streams exist.
    r = yt_dlp_hardened("--no-warnings", "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
               "--merge-output-format", "mp4", "-o", template, url)
    print(r.stdout[-2000:])
    if r.returncode != 0:
        print(f"[{TOOL_NAME}] download failed: {r.stderr.strip()[-800:]}", file=sys.stderr)
        return 1
    print(f"[{TOOL_NAME}] downloaded to {outdir}")
    return 0


def probe_file(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size,format_name",
             "-show_entries", "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames",
             "-of", "json", path])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()[-500:]}")
    return json.loads(r.stdout)


def cmd_probe(path):
    print(json.dumps(probe_file(path), indent=2))
    return 0


def cmd_notes(path, outpath):
    """Measured notes only. No invented pose landmarks."""
    p = probe_file(path)
    fmt = p.get("format", {})
    video = next((s for s in p.get("streams", []) if s.get("width")), {})
    fps = None
    try:
        num, den = video.get("avg_frame_rate", "0/0").split("/")
        fps = round(int(num) / int(den), 3) if int(den) else None
    except Exception:
        fps = None
    # Scene changes: real ffmpeg measurement, used as a timing scaffold.
    scenes = []
    r = run(["ffmpeg", "-i", path, "-vf",
             "select='gt(scene,0.4)',showinfo", "-f", "null", "-"])
    for line in (r.stderr or "").splitlines():
        if "showinfo" in line and "pts_time:" in line:
            try:
                t = line.split("pts_time:")[1].split()[0]
                scenes.append(round(float(t), 3))
            except Exception:
                pass
    try:
        import mediapipe  # noqa: F401
        pose_status = "mediapipe-installed"
    except Exception:
        pose_status = "pending-mediapipe"
    notes = {
        "schema": "physique-lab.physics-notes/1",
        "tool": TOOL_NAME,
        "source_file": os.path.basename(path),
        "duration_s": float(fmt.get("duration", 0) or 0),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "width": video.get("width"),
        "height": video.get("height"),
        "fps": fps,
        "codec": video.get("codec_name"),
        "frame_count": video.get("nb_frames"),
        "scene_change_times_s": scenes,
        "pose_tracking": pose_status,
        "landmarks": None,
        "note": ("Motion timing scaffold only. No pose landmarks are claimed "
                 "until a pose tracker (MediaPipe) runs on the file."),
    }
    text = json.dumps(notes, indent=2)
    if outpath:
        with open(outpath, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"[{TOOL_NAME}] notes written to {outpath}")
    else:
        print(text)
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, rest = argv[1], argv[2:]
    if cmd == "info" and rest:
        return cmd_info(rest[0])
    if cmd == "download" and rest:
        outdir, stem = "work", None
        i = 1
        while i < len(rest):
            if rest[i] == "--out" and i + 1 < len(rest):
                outdir = rest[i + 1]; i += 2
            elif rest[i] == "--name" and i + 1 < len(rest):
                stem = rest[i + 1]; i += 2
            else:
                i += 1
        return cmd_download(rest[0], outdir, stem)
    if cmd == "probe" and rest:
        return cmd_probe(rest[0])
    if cmd == "notes" and rest:
        outpath = None
        if "--out" in rest:
            outpath = rest[rest.index("--out") + 1]
        return cmd_notes(rest[0], outpath)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
