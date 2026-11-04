#!/usr/bin/env python3
"""mdown — our own original general video downloader, pattern only.

mdown is the reverse-engineered-as-pattern successor to the Physique Lab
Video Downloader v2: same FDown-style user flow (one link or a bulk list
-> resolve -> list qualities -> download chosen MP4 or audio-only ->
verify size/hash/duration -> log URLs + quality + hash for reruns), but
general: it handles video from YouTube, TikTok, Facebook, Instagram,
Twitter/X, Reddit, and anywhere else yt-dlp carries an extractor for.
Site support comes from yt-dlp itself; see `mdown sites` for the live
list on this machine. No FDown code, HTML, assets, branding, or service
is copied or used; no private-video page-source route is built.

User-facing flow studied from FDown.vn's PUBLIC pages (its own FAQ/how-to,
not its code, HTML, assets, branding, or service):
  1. Copy a video link (Share -> Copy link).
  2. Paste the link, press Download.
  3. Pick a quality (1080p / 720p / 540p / 360p) or MP3 audio, and save the file.
  4. Bulk mode: paste many links and download them all.
FDown adds no watermark of its own; neither do we — we save the file as
published. FDown's private-video page-source tool is NOT implemented here
and must not be added: public videos only, no login, no paywall, no DRM,
no private-content gate bypass, no backend scraping.

Implementation is original code on the industry-standard tools yt-dlp and
ffmpeg/ffprobe, building on our own v1 tool (repo: tools/video-downloader/
download.py). It does NOT copy FDown's code or use FDown's service.

Usage:
  python3 download.py sites                  # list yt-dlp extractors on this machine
  python3 download.py info <url>                # resolve + list qualities
  python3 download.py list <url>                # same, qualities only
  python3 download.py download <url> [--quality 1080p|720p|540p|360p|best]
                                               [--audio] [--out DIR] [--name STEM]
  python3 download.py bulk <list.txt> [--quality ...] [--out DIR]
  python3 download.py probe <file>              # ffprobe + sha256
  python3 download.py verify <file> <sha256>    # check a recorded hash

Every download appends one JSON line to <out>/download-log.jsonl with:
share_url, canonical_url, video_id, title, uploader, quality,
file, bytes, sha256, duration_s, width, height, fps, status.
That log is the rerun key: a video can be re-fetched and re-verified
from its logged URLs and hash later.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

TOOL_NAME = "mdown"

QUALITY_HEIGHTS = {"1080p": 1080, "720p": 720, "540p": 540, "360p": 360}
SITES = [
    ("youtube", ("youtube.com", "youtu.be")),
    ("tiktok", ("tiktok.com",)),
    ("facebook", ("facebook.com", "fb.watch", "fb.com")),
    ("instagram", ("instagram.com",)),
    ("twitter", ("twitter.com", "x.com")),
    ("reddit", ("reddit.com", "redd.it")),
]


def detect_site(url):
    low = url.lower()
    for name, hosts in SITES:
        if any(h in low for h in hosts):
            return name
    return "generic (yt-dlp extractor)"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def yt_dlp(*args):
    """yt-dlp as a module first (bare binary is not on PATH on this VM)."""
    r = run([sys.executable, "-m", "yt_dlp", *args])
    if r.returncode != 0 and "No module named" in r.stderr:
        r = run(["yt-dlp", *args])
    return r


def fetch_info(url):
    """Resolve a share/reel URL and return yt-dlp's info dict, or raise."""
    r = yt_dlp("--no-warnings", "-j", "--skip-download", url)
    if r.returncode != 0:
        err = (r.stderr or "").strip().splitlines()
        raise RuntimeError(err[-1] if err else "yt-dlp info failed")
    return json.loads(r.stdout)


def quality_table(info):
    """Map yt-dlp formats to FDown-style quality labels (height buckets)."""
    seen = {}
    for f in info.get("formats") or []:
        if f.get("vcodec") in (None, "none"):
            continue
        h = f.get("height")
        if not h:
            continue
        label = "1080p" if h >= 1080 else "720p" if h >= 720 else "540p" if h >= 540 else "360p"
        cur = seen.get(label)
        if cur is None or (f.get("tbr") or 0) > (cur.get("tbr") or 0):
            seen[label] = {"label": label, "height": h, "width": f.get("width"),
                           "fps": f.get("fps"), "ext": f.get("ext"),
                           "format_id": f.get("format_id"), "tbr": f.get("tbr")}
    return [seen[k] for k in ("1080p", "720p", "540p", "360p") if k in seen]


def format_selector(quality, audio):
    if audio:
        return "ba[ext=m4a]/ba/bestaudio"
    if quality in (None, "best"):
        return "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b"
    h = QUALITY_HEIGHTS[quality]
    return (f"bv*[height<={h}][ext=mp4]+ba[ext=m4a]/"
            f"bv*[height<={h}]+ba/b[height<={h}][ext=mp4]/b[height<={h}]")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_file(path):
    r = run(["ffprobe", "-v", "error",
             "-show_entries", "format=duration,size",
             "-show_entries", "stream=codec_name,width,height,r_frame_rate",
             "-of", "json", path])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()[-400:]}")
    return json.loads(r.stdout)


def log_entry(outdir, entry):
    path = os.path.join(outdir, "download-log.jsonl")
    with open(path, "a") as fh:
        fh.write(json.dumps(entry) + "\n")
    return path


def do_download(share_url, outdir, stem, quality, audio):
    """Resolve -> list -> download chosen quality -> verify -> log."""
    os.makedirs(outdir, exist_ok=True)
    info = fetch_info(share_url)
    canonical = info.get("webpage_url") or share_url
    table = quality_table(info)
    template = os.path.join(outdir, (stem or "%(id)s") + ".%(ext)s")
    if audio:
        r = yt_dlp("--no-warnings", "-f", format_selector(quality, audio),
                   "--extract-audio", "--audio-format", "mp3",
                   "-o", template, canonical)
    else:
        r = yt_dlp("--no-warnings", "-f", format_selector(quality, audio),
                   "--merge-output-format", "mp4", "-o", template, canonical)
    if r.returncode != 0:
        err = (r.stderr or "").strip().splitlines()
        raise RuntimeError(err[-1] if err else "yt-dlp download failed")
    # Find the produced file: prefer stem, else newest file in outdir.
    if stem:
        produced = os.path.join(outdir, stem + (".mp3" if audio else ".mp4"))
        if not os.path.exists(produced):
            produced = None
    else:
        produced = None
    if not produced:
        cands = [os.path.join(outdir, f) for f in os.listdir(outdir)
                 if f.endswith((".mp4", ".mp3", ".m4a")) and not f.startswith(".")]
        if not cands:
            raise RuntimeError("download finished but no media file found")
        produced = max(cands, key=os.path.getmtime)
    p = probe_file(produced)
    fmt = p.get("format", {})
    video = next((s for s in p.get("streams", []) if s.get("width")), {})
    entry = {
        "tool": TOOL_NAME, "site": detect_site(share_url), "share_url": share_url, "canonical_url": canonical,
        "video_id": info.get("id"), "title": info.get("title"),
        "uploader": info.get("uploader"),
        "quality_requested": quality or "best", "audio_only": bool(audio),
        "qualities_available": [q["label"] for q in table],
        "file": os.path.basename(produced), "bytes": int(fmt.get("size", 0) or os.path.getsize(produced)),
        "sha256": sha256_file(produced),
        "duration_s": float(fmt.get("duration", 0) or 0),
        "width": video.get("width"), "height": video.get("height"),
        "fps": video.get("r_frame_rate"), "status": "downloaded",
    }
    log_entry(outdir, entry)
    return entry


def cmd_info(url):
    info = fetch_info(url)
    print(json.dumps({
        "tool": TOOL_NAME, "share_url": url, "canonical_url": info.get("webpage_url"),
        "video_id": info.get("id"), "title": info.get("title"),
        "uploader": info.get("uploader"), "duration_s": info.get("duration"),
        "qualities_available": quality_table(info),
    }, indent=2))
    return 0


def cmd_download(url, outdir, stem, quality, audio):
    try:
        entry = do_download(url, outdir, stem, quality, audio)
    except RuntimeError as exc:
        print(f"[{TOOL_NAME}] FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(entry, indent=2))
    return 0


def cmd_bulk(listfile, outdir, quality, audio):
    with open(listfile) as fh:
        urls = [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    results = []
    for i, url in enumerate(urls, 1):
        try:
            entry = do_download(url, outdir, f"bulk_{i:03d}", quality, audio)
            entry["bulk_index"] = i
            print(f"[{i}/{len(urls)}] OK {url} -> {entry['file']} ({entry['bytes']} B)")
        except RuntimeError as exc:
            entry = {"bulk_index": i, "share_url": url, "status": "FAILED",
                     "error": str(exc)}
            print(f"[{i}/{len(urls)}] FAILED {url}: {exc}", file=sys.stderr)
            log_entry(outdir, entry)
        results.append(entry)
    ok = sum(1 for r in results if r.get("status") == "downloaded")
    print(f"[{TOOL_NAME}] bulk done: {ok}/{len(results)} downloaded")
    return 0 if ok == len(results) else 1


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "sites":
        r = yt_dlp("--list-extractors")
        if r.returncode != 0:
            print(f"[{TOOL_NAME}] list-extractors failed", file=sys.stderr); return 1
        names = sorted(set(x.strip() for x in r.stdout.splitlines() if x.strip()))
        print(json.dumps({"tool": TOOL_NAME, "extractor_count": len(names),
                          "named_families": [n for n, _ in SITES],
                          "extractors": names}, indent=2))
        return 0
    if cmd in ("info", "list"):
        if len(argv) < 3:
            print("usage: download.py info <url>"); return 2
        try:
            return cmd_info(argv[2])
        except RuntimeError as exc:
            print(f"[{TOOL_NAME}] FAILED: {exc}", file=sys.stderr); return 1
    if cmd == "download":
        if len(argv) < 3:
            print("usage: download.py download <url> [--quality ...] [--audio] [--out DIR] [--name STEM]"); return 2
        url, outdir, stem, quality, audio = argv[2], ".", None, "best", False
        i = 3
        while i < len(argv):
            if argv[i] == "--out": outdir = argv[i + 1]; i += 2
            elif argv[i] == "--name": stem = argv[i + 1]; i += 2
            elif argv[i] == "--quality": quality = argv[i + 1]; i += 2
            elif argv[i] == "--audio": audio = True; i += 1
            else: i += 1
        return cmd_download(url, outdir, stem, quality, audio)
    if cmd == "bulk":
        if len(argv) < 3:
            print("usage: download.py bulk <list.txt> [--quality ...] [--out DIR]"); return 2
        outdir, quality, audio = ".", "best", False
        i = 3
        while i < len(argv):
            if argv[i] == "--out": outdir = argv[i + 1]; i += 2
            elif argv[i] == "--quality": quality = argv[i + 1]; i += 2
            elif argv[i] == "--audio": audio = True; i += 1
            else: i += 1
        return cmd_bulk(argv[2], outdir, quality, audio)
    if cmd == "probe":
        if len(argv) < 3:
            print("usage: download.py probe <file>"); return 2
        print(json.dumps({"file": argv[2], "sha256": sha256_file(argv[2]),
                          "probe": probe_file(argv[2])}, indent=2))
        return 0
    if cmd == "verify":
        if len(argv) < 4:
            print("usage: download.py verify <file> <sha256>"); return 2
        actual = sha256_file(argv[2])
        print(json.dumps({"file": argv[2], "expected": argv[3], "actual": actual,
                          "match": actual == argv[3].lower()}, indent=2))
        return 0 if actual == argv[3].lower() else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
