#!/usr/bin/env python3
"""fb_download.py — the FIXED Facebook reel downloader (permanent route, 2026-11-08).

Jay's order (2026-11-08): ONLY this downloader from now on. No GetFVid
browser-task workaround, no downloader-site fallback, no session export,
no cookies pulled from any browser.

What was actually wrong (measured 2026-11-08, not guessed):
- yt-dlp 2026.10.26 is the latest stable release AND yt-dlp master has the
  identical facebook.py (diff 0 lines) — no update fixes "Cannot parse data".
- gallery-dl 1.32.19: "Unsupported URL" on reel URLs.
- Facebook's server serves NO video data for gated reels to ANY anonymous
  client: reel URL -> HTTP 200 login-shell page with zero video markers
  (no playable_url, no Tahoe data, no video id anywhere) — with a full
  desktop-Chrome UA the edge instead answers HTTP 400, same wall either
  way; m.watch -> HTTP 200 login shell; Tahoe POST -> error 1357005 "Your
  Request Couldn't be Processed"; video.php -> login redirect; oembed 400;
  mbasic 400; embed plugin -> JS shell only (static assets, no video URL).
- --impersonate chrome (curl_cffi 0.17.0) changes nothing — identical
  "Cannot parse data" at the same line. It is NOT a fingerprint problem.
- Playwright cannot run on this box: Chromium cannot tunnel through the
  VM's egress proxy at all (example.com fails the same way). And the
  server-side evidence says the page contains no video data for JS to load
  on a gated reel anyway.
- Public reels DO download first try with plain yt-dlp (2508, 2515, 2516):
  m.watch redirects to the owner's /videos/<id>/ page, which carries the
  Tahoe data yt-dlp needs. The split is per-reel and server-side (gated
  vs public), not a parser bug.

So the permanent route is: hardened yt-dlp (latest + impersonation),
all four URL forms, ffprobe verify + SHA-256 + sidecar JSON. A gated reel
fails honestly here with FAILED.md — the only ways to get one are a
signed-in session (needs Jay's explicit say, asked in plain words) or
Jay sending the file himself.

Usage (run with the mocap venv python — yt-dlp 2026.10.26 + curl_cffi):
  python3 fb_download.py resolve <share-or-reel-url>
  python3 fb_download.py download <share-or-reel-url> --out DIR --name STEM [--dry-run]
  python3 fb_download.py probe <file>

Downloaded media files are kept OUT of the repo (local work dir only).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone

TOOL_NAME = "Physique Lab Video Downloader (fb_download)"
YT_DLP_MIN_VERSION = "2026.10.26"
# Minimal UA for the redirect-resolve step: a full desktop-Chrome UA makes
# Facebook's edge answer HTTP 400 on share links (measured). A bare UA
# follows the 302 to the reel URL cleanly. yt-dlp sends its own UA.
RESOLVE_UA = "Mozilla/5.0"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def yt_dlp(*args):
    """Run yt-dlp as a module under this python, else the binary on PATH."""
    r = run([sys.executable, "-m", "yt_dlp", *args])
    if r.returncode != 0 and "No module named" in r.stderr:
        r = run(["yt-dlp", *args])
    return r


def yt_dlp_version():
    r = yt_dlp("--version")
    return (r.stdout or "").strip().splitlines()[0] if r.returncode == 0 else "unknown"


def resolve(url):
    """Share link -> canonical reel URL + reel id. Plain HTTP, no yt-dlp."""
    req = urllib.request.Request(url, headers={"User-Agent": RESOLVE_UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            final = resp.geturl()
    except Exception as e:
        return {"share_url": url, "canonical_url": None, "reel_id": None,
                "error": f"redirect resolve failed: {e}"}
    m = re.search(r"facebook\.com/reel/(\d+)", final)
    if not m:
        m = re.search(r"facebook\.com/[^/]+/videos/(\d+)", final)
    if not m:
        m = re.search(r"[?&]v=(\d+)", final)
    reel_id = m.group(1) if m else None
    canonical = f"https://www.facebook.com/reel/{reel_id}/" if reel_id else final
    return {"share_url": url, "canonical_url": canonical, "reel_id": reel_id}


def forms_for(resolved):
    """The four URL forms, in order. All tried before giving up."""
    rid = resolved["reel_id"]
    share = resolved["share_url"]
    forms = []
    if share:
        forms.append(("share", share))
    if rid:
        forms.append(("reel", f"https://www.facebook.com/reel/{rid}/"))
        forms.append(("m-watch", f"https://m.facebook.com/watch/?v={rid}"))
        forms.append(("www-watch", f"https://www.facebook.com/watch/?v={rid}"))
    return forms


def cmd_resolve(url):
    print(json.dumps(resolve(url), indent=2))
    return 0


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_file(path):
    r = run(["ffprobe", "-v", "error",
             "-show_entries", "format=duration,size,format_name",
             "-show_entries", "stream=codec_name,width,height,avg_frame_rate,nb_frames",
             "-of", "json", path])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()[-500:]}")
    return json.loads(r.stdout)


def cmd_probe(path):
    print(json.dumps(probe_file(path), indent=2))
    return 0


def _try_form(form_url, template, dry_run):
    """One yt-dlp attempt. Impersonated first; plain retry only if the
    failure is about impersonation itself (missing curl_cffi)."""
    base = ["--no-warnings", "--no-check-certificates",
            "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
            "--merge-output-format", "mp4"]
    if dry_run:
        base += ["--simulate", "--skip-download"]
    else:
        base += ["-o", template]
    r = yt_dlp("--impersonate", "chrome", *base, form_url)
    if r.returncode != 0 and ("curl_cffi" in r.stderr or "impersonat" in r.stderr.lower()):
        r = yt_dlp(*base, form_url)
    return r


def _err_tail(stderr):
    lines = [ln for ln in (stderr or "").splitlines() if ln.strip()]
    for ln in reversed(lines):
        if "ERROR" in ln:
            return ln.strip()[:300]
    return (lines[-1].strip()[:300] if lines else "yt-dlp failed with no message")


def cmd_download(url, outdir, stem, dry_run=False):
    ver = yt_dlp_version()
    if ver != YT_DLP_MIN_VERSION:
        print(f"[{TOOL_NAME}] WARNING: yt-dlp is {ver}, expected "
              f"{YT_DLP_MIN_VERSION} — run pip install -U yt-dlp in the venv.",
              file=sys.stderr)
    resolved = resolve(url)
    print(f"[{TOOL_NAME}] yt-dlp {ver}; reel {resolved.get('reel_id')}; "
          f"canonical {resolved.get('canonical_url')}")
    os.makedirs(outdir, exist_ok=True)
    template = os.path.join(outdir, (stem or "video") + ".%(ext)s")
    attempts = []
    for label, form_url in forms_for(resolved):
        r = _try_form(form_url, template, dry_run)
        ok = r.returncode == 0
        attempts.append({"form": label, "url": form_url, "ok": ok,
                         "error": None if ok else _err_tail(r.stderr)})
        print(f"[{TOOL_NAME}] form {label}: {'OK' if ok else 'FAILED — ' + attempts[-1]['error']}")
        if ok:
            break
    if not any(a["ok"] for a in attempts):
        failed = os.path.join(outdir, "FAILED.md")
        with open(failed, "w", encoding="utf-8") as fh:
            fh.write(f"# FAILED — reel {resolved.get('reel_id')}\n\n")
            fh.write(f"- Share link: {resolved.get('share_url')}\n")
            fh.write(f"- Canonical: {resolved.get('canonical_url')}\n")
            fh.write(f"- Date: {datetime.now(timezone.utc).isoformat()} UTC\n")
            fh.write(f"- yt-dlp: {ver}\n\n")
            fh.write("## Attempts (fixed downloader, all forms)\n\n")
            for a in attempts:
                fh.write(f"- {a['form']} ({a['url']}): FAILED — {a['error']}\n")
            fh.write("\n## Cause (measured)\n\nFacebook serves no video data for "
                     "this reel to a logged-out requester (reel URL is a "
                     "login-shell page with no video data, watch page the "
                     "same, Tahoe endpoint errors 1357005). This is the "
                     "reel's own gate, not a parser bug. No downloader-site "
                     "fallback and no session export are used — per Jay's "
                     "fixed-downloader-only order.\n")
            fh.write("\n## Next step\n\nNeeds a signed-in session (Jay's explicit "
                     "say, asked in plain words) or Jay sending the file.\n")
        print(f"[{TOOL_NAME}] FAILED on all forms — wrote {failed}", file=sys.stderr)
        return 1
    if dry_run:
        print(f"[{TOOL_NAME}] dry-run OK: extraction works, no file written.")
        return 0
    # Find the downloaded file and verify it.
    found = [os.path.join(outdir, f) for f in os.listdir(outdir)
             if f.startswith(stem or "video") and f.lower().endswith((".mp4", ".mkv", ".webm"))]
    if not found:
        print(f"[{TOOL_NAME}] yt-dlp said OK but no file appeared in {outdir}",
              file=sys.stderr)
        return 1
    path = max(found, key=os.path.getmtime)
    p = probe_file(path)
    fmt = p.get("format", {})
    video = next((s for s in p.get("streams", []) if s.get("width")), {})
    try:
        num, den = video.get("avg_frame_rate", "0/0").split("/")
        fps = round(int(num) / int(den), 3) if int(den) else None
    except Exception:
        fps = None
    sidecar = {
        "tool": TOOL_NAME,
        "yt_dlp_version": ver,
        "share_url": resolved.get("share_url"),
        "canonical_url": resolved.get("canonical_url"),
        "reel_id": resolved.get("reel_id"),
        "file": os.path.basename(path),
        "sha256": sha256_file(path),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "duration_s": float(fmt.get("duration", 0) or 0),
        "width": video.get("width"),
        "height": video.get("height"),
        "fps": fps,
        "codec": video.get("codec_name"),
        "frame_count": video.get("nb_frames"),
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "attempts": attempts,
    }
    sidecar_path = os.path.splitext(path)[0] + ".json"
    with open(sidecar_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(sidecar, indent=2) + "\n")
    print(json.dumps(sidecar, indent=2))
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, rest = argv[1], argv[2:]
    if cmd == "resolve" and rest:
        return cmd_resolve(rest[0])
    if cmd == "probe" and rest:
        return cmd_probe(rest[0])
    if cmd == "download" and rest:
        outdir, stem, dry_run = "work", None, False
        i = 1
        while i < len(rest):
            if rest[i] == "--out" and i + 1 < len(rest):
                outdir = rest[i + 1]; i += 2
            elif rest[i] == "--name" and i + 1 < len(rest):
                stem = rest[i + 1]; i += 2
            elif rest[i] == "--dry-run":
                dry_run = True; i += 1
            else:
                i += 1
        return cmd_download(rest[0], outdir, stem, dry_run)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
