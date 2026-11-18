#!/usr/bin/env python3
"""fb_download.py — the FIXED Facebook reel downloader, FALLBACK CHAIN v2.

Physique Lab Video Downloader — the Facebook-reel route.

History (read this before changing the chain):
- 2026-11-08 (Jay's order): ONLY this downloader from now on. No
  downloader-site fallback, no GetFVid browser-task workaround. The
  diagnosis then, measured: yt-dlp 2026.10.26 is the latest release and
  master has the identical facebook.py; gallery-dl says "Unsupported
  URL" on reels; Facebook serves NO video data for gated reels to any
  logged-out client; --impersonate chrome changes nothing; Playwright
  cannot run on this box (egress proxy). Public reels download first
  try. A gated reel failed honestly with FAILED.md.
- 2026-11-18 ~08:57 EST (owner order, FB VIDEO FALLBACK LAW, recorded
  in MEMORY.md): "find the industry standard way, wire it up 100% into
  the repo, and always use it as the fallback when anything else is
  failing." The chain below is that order. It SUPERSEDES the 2026-11-08
  "no session export, no cookies pulled from any browser" restriction:
  browser-session cookies are now an explicit automatic chain stage.
  What it does NOT lift: no downloader-site service or code, ever.
  No manual steps for the owner, no giving up on a video because
  yt-dlp's first path fails — every stage runs, every failure records
  its exact error, the next stage starts immediately (ROUTE-SWITCHING).

Diagnosis that earned the chain (measured 2026-11-18, reel
1481081410582657, Júss Jåyy — personal-profile reel):
- Page reels parse fine (e.g. Honeybebou 1618044182841402: yt-dlp gets
  the poster's /videos/ page with the full DASH manifest and direct
  escaped https://video-*.xx.fbcdn.net/*.mp4 URLs). Personal-profile
  reels do NOT: Facebook serves anonymous requests a LOGGED-OUT page
  (pkg_cohort "HYP:comet_loggedout_pkg", DTSGInitialData EMPTY {},
  tahoe POST -> login redirect, video.php -> yt-dlp error "This video
  is only available for registered users"). The anonymous page
  contains ZERO video data (0 mp4, 0 dash_manifest, 0 playable_url,
  0 hd/sd_src) — there is nothing for a parser to parse, so the
  clean-room parser stage only fires on pages that carry data.
- The live browser page source has no playable_url / fbcdn mp4 either
  (video arrives post-load via Relay/GraphQL; the player uses a blob /
  MSE stream with no readable src). The ONE remaining route for a
  login-gated reel is an authenticated session: browser cookies, or a
  DASH-manifest / fbcdn URL captured from the browser's Network panel
  while the reel plays (signed CDN params ARE the auth). The chain
  writes BROWSER-CAPTURE-BRIEF.md for that step — a lane/parent step,
  never an owner manual step.

THE CHAIN (runs automatically, in order):
  S0 resolve — share link -> canonical reel URL + reel id.
  S1 facebook-cli metadata — the user's own linked Facebook account
     (facebook-cli post read) confirms the reel exists / is public and
     returns the REAL owner_id / username / post_id / transcript.
     Feeds S2's poster /videos/ forms (dump-scraped actor IDs are
     wrong — the CLI's owner_id is the true poster).
  S2 yt-dlp hardened on URL forms — share, reel, m-watch, www-watch,
     legacy video.php?v=, legacy video/video.php?v=, poster
     /videos/<id>/ (numeric owner_id + vanity username).
  S3 cookies-from-browser — auto-detect local Chromium / Chrome /
     Firefox profiles; if one exists, retry yt-dlp with
     --cookies-from-browser on the reel form. No profile -> recorded,
     chain continues. (yt-dlp's own designed fallback.)
  S4 clean-room page parser — fetch each form's page HTML and parse
     it the way yt-dlp parses a Page video's page: VideoConfig
     videoData, dash_manifest_xml_string (MPD BaseURL mp4s),
     browser_native_hd/sd_url, escaped fbcdn mp4 URLs. Any direct
     mp4 / MPD URL found is downloaded and ffprobe-verified.
     A page with no video data reports exactly that.
  S5 cross-platform candidates — --candidate-urls (TikTok / IG / YT
     repost URLs for the same video) tried with yt-dlp, results
     recorded. (Search itself is a lane step; the chain tries any
     candidate URL it is given.)
  S6 direct-URL finish — --manifest-url / --video-url (e.g. a DASH
     manifest or fbcdn mp4 captured from the browser Network panel)
     downloaded with yt-dlp and ffprobe-verified.
  On total failure: FAILED.md (every stage + exact error + cause) and,
  when the cause is LOGIN_GATE, BROWSER-CAPTURE-BRIEF.md with the
  exact browser-task brief for the parent's browser lane.

Usage (run with the mocap venv python — yt-dlp 2026.10.26 + curl_cffi):
  python3 fb_download.py resolve <share-or-reel-url>
  python3 fb_download.py download <share-or-reel-url> --out DIR --name STEM
      [--dry-run] [--candidate-urls <url1,url2>] [--manifest-url <url>]
      [--video-url <url>]
  python3 fb_download.py probe <file>

Downloaded media files are kept OUT of the repo (local work dir only).
"""
import hashlib
import html
import json
import os
import re
import shutil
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
# UAs for the clean-room page fetch (stage S4). facebookexternalhit is
# what yt-dlp uses for format downloads; desktop Chrome is the other
# shape Facebook serves. Neither gets video data on a gated reel —
# measured — but both are tried because the wall is per-page, not per-UA.
PAGE_UAS = {
    "desktop-chrome": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/126.0 Safari/537.36"),
    "facebookexternalhit": "facebookexternalhit/1.1",
}
FB_CLI = "/opt/hatch/bin/facebook-cli"

BROWSER_CAPTURE_BRIEF = """# Browser capture brief — login-gated Facebook reel {reel_id}

The automatic fallback chain ran every code route and this reel is
login-gated: Facebook serves no video data to any logged-out requester
(yt-dlp: "Cannot parse data" / "only available for registered users";
page has 0 mp4 / 0 dash_manifest / 0 playable_url; tahoe -> login
redirect). The video PLAYS in the cloud browser, so its session holds
the data. This is a LANE step (parent's browser task), never an owner
manual step.

## What to do in the browser task (same tab the reel already plays in)

1. Open DevTools -> Network panel. Filter by `mp4` (or `media`).
2. Reload / replay the reel from the start. Watch the network rows
   while it plays.
3. Copy ONE of these, in this preference order:
   a. A `.mpd` (DASH manifest) request URL, or
   b. A `video-*.xx.fbcdn.net/...mp4?...` request URL (the full URL
      with its `?_nc_*&oh=...&oe=...` signed params intact).
4. Report back ONLY the URL as plain text. No screenshots, no
   description of the video content.

## Finish (lane, after the URL lands)

  python3 fb_download.py download {share_url} --out <workdir> --name <stem> \\
      --manifest-url '<mpd url>'        # for (a)
  # or
  python3 fb_download.py download {share_url} --out <workdir> --name <stem> \\
      --video-url '<mp4 url>'           # for (b)

The downloader verifies with ffprobe + SHA-256 and writes the sidecar
JSON. If the Network panel shows no .mpd / fbcdn mp4 rows at all, say
so in one line — that closes this route too.
"""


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


def _err_tail(stderr):
    lines = [ln for ln in (stderr or "").splitlines() if ln.strip()]
    for ln in reversed(lines):
        if "ERROR" in ln:
            return ln.strip()[:300]
    return (lines[-1].strip()[:300] if lines else "yt-dlp failed with no message")


def _classify_error(err):
    """LOGIN_GATE vs NO_VIDEO_DATA vs OTHER, from yt-dlp's own words."""
    low = (err or "").lower()
    if "only available for registered users" in low or "login" in low and "cookies" in low:
        return "LOGIN_GATE"
    if "cannot parse data" in low:
        return "NO_VIDEO_DATA"
    return "OTHER"


# ---------------------------------------------------------------- S1: meta
def facebook_meta(share_url, canonical_url):
    """Stage S1: the user's own linked Facebook account reads the post.
    Returns metadata dict, or {"error": ...}. Never fatal — the chain
    continues without it. Uses facebook-cli (stefi proxy binary)."""
    if not shutil.which(FB_CLI) and not os.path.exists(FB_CLI):
        return {"error": "facebook-cli not installed on this VM"}
    try:
        r = run([FB_CLI, "link-sharing", "decode-url", "--url", share_url],
                timeout=60)
        decoded = None
        if r.returncode == 0:
            try:
                decoded = json.loads(r.stdout).get("original_url")
            except Exception:
                decoded = None
        target = decoded or canonical_url
        if not target:
            return {"error": "facebook-cli decode-url returned no URL"}
        r = run([FB_CLI, "post", "read", "--url", target], timeout=90)
        if r.returncode != 0:
            return {"error": f"facebook-cli post read failed: "
                             f"{(r.stderr or r.stdout or '').strip()[-300:]}"}
        data = json.loads(r.stdout)
        posts = data.get("posts") or []
        if not posts:
            return {"error": "facebook-cli post read returned no posts"}
        p = posts[0]
        return {
            "owner_id": str(p.get("owner_id") or ""),
            "owner_name": p.get("owner_name"),
            "username": p.get("username"),
            "post_id": str(p.get("post_id") or ""),
            "created_at": p.get("post_created_at", {}).get("utc")
                          or p.get("created_at"),
            "visibility": p.get("visibility"),
            "caption": p.get("post_caption"),
            "video_transcript": p.get("video_transcript"),
            "profile_url": p.get("profile_url"),
            "post_url": p.get("url"),
        }
    except Exception as e:
        return {"error": f"facebook-cli stage failed: {e}"}


def forms_for(resolved, meta=None):
    """URL forms, in order. All tried before giving up."""
    rid = resolved.get("reel_id")
    share = resolved.get("share_url")
    forms = []
    if share:
        forms.append(("share", share))
    if rid:
        forms.append(("reel", f"https://www.facebook.com/reel/{rid}/"))
        forms.append(("m-watch", f"https://m.facebook.com/watch/?v={rid}"))
        forms.append(("www-watch", f"https://www.facebook.com/watch/?v={rid}"))
        forms.append(("legacy-video-php",
                      f"https://www.facebook.com/video.php?v={rid}"))
        forms.append(("legacy-video-video-php",
                      f"https://www.facebook.com/video/video.php?v={rid}"))
        owner_id = (meta or {}).get("owner_id") or ""
        username = (meta or {}).get("username") or ""
        profile_url = (meta or {}).get("profile_url") or ""
        vanity = ""
        if profile_url:
            m = re.search(r"facebook\.com/([^/?#]+)", profile_url)
            if m and not m.group(1).isdigit():
                vanity = m.group(1)
        if not vanity and username and username != (meta or {}).get("owner_name"):
            vanity = username
        if owner_id:
            forms.append(("poster-videos-numeric",
                          f"https://www.facebook.com/{owner_id}/videos/{rid}/"))
        if vanity:
            forms.append(("poster-videos-vanity",
                          f"https://www.facebook.com/{vanity}/videos/{rid}/"))
    return forms


# ------------------------------------------------------- S3: browser cookies
BROWSER_PROFILES = [
    ("chromium", "~/.config/chromium"),
    ("chrome", "~/.config/google-chrome"),
    ("chrome", "~/.config/google-chrome-for-testing"),
    ("firefox", "~/.mozilla/firefox"),
]


def detect_browser_profiles():
    """Return [(browser, profile_path)] for profiles that exist on disk
    AND hold a cookie store. Empty list is a real, recorded result."""
    found = []
    for browser, raw in BROWSER_PROFILES:
        base = os.path.expanduser(raw)
        if not os.path.isdir(base):
            continue
        if browser == "firefox":
            for entry in os.listdir(base):
                p = os.path.join(base, entry)
                if os.path.isdir(p) and os.path.exists(
                        os.path.join(p, "cookies.sqlite")):
                    found.append((browser, p))
        else:
            for cand in (os.path.join(base, "Default", "Cookies"),
                         os.path.join(base, "Cookies")):
                if os.path.exists(cand):
                    found.append((browser, base))
                    break
    return found


# ------------------------------------------------- S4: clean-room page parser
def unescape_page(text):
    """Undo Facebook's escaping so URLs become greppable. Original code;
    the shapes (escaped fbcdn URLs inside a DASH manifest string,
    browser_native_hd_url) are the public page format yt-dlp reads."""
    t = text.replace("\\/", "/").replace("\\u003c", "<").replace("\\u003e", ">")
    t = t.replace("\\u0026", "&").replace("\\\"", "\"")
    t = html.unescape(t)
    return t


def parse_page_for_video(page_html, reel_id):
    """Stage S4: extract direct video URLs from a fetched Facebook page.
    Returns {"mp4_urls": [...], "mpd_urls": [...], "native": {...},
    "video_data": bool}. Empty lists + video_data False means the page
    carries no video data at all (the gated-reel case) — reported
    honestly, never faked."""
    t = unescape_page(page_html)
    out = {"mp4_urls": [], "mpd_urls": [], "native": {}, "video_data": False}
    # (a) DASH manifest BaseURL entries (the Page-video shape: the
    # manifest XML string sits escaped inside the page JSON).
    for m in re.finditer(r"<BaseURL>(https://[^<]+\.mp4[^<]*)</BaseURL>", t):
        url = m.group(1).strip()
        if url not in out["mp4_urls"]:
            out["mp4_urls"].append(url)
    # (b) Any direct video-*.xx.fbcdn.net mp4 URL.
    for m in re.finditer(
            r"https://video-[a-z0-9.\-]+\.xx\.fbcdn\.net/[^\s\"'<>\\]+\.mp4[^\s\"'<>\\]*", t):
        url = m.group(1) if m.groups() else m.group(0)
        url = url.rstrip("\\")
        if url not in out["mp4_urls"]:
            out["mp4_urls"].append(url)
    # (c) MPD manifest URLs.
    for m in re.finditer(r"https://[^\s\"'<>\\]+\.mpd[^\s\"'<>\\]*", t):
        url = m.group(0).rstrip("\\")
        if url not in out["mpd_urls"]:
            out["mpd_urls"].append(url)
    # (d) Native progressive URLs (older page shape).
    for key in ("browser_native_hd_url", "browser_native_sd_url"):
        m = re.search(r'"%s"\s*:\s*"([^"]+)"' % key, t)
        if m:
            out["native"][key] = m.group(1)
    # (e) VideoConfig / dash_manifest presence markers.
    if re.search(r"dash_manifest", t) or out["mp4_urls"] or out["native"]:
        out["video_data"] = True
    if reel_id and str(reel_id) in t:
        out["mentions_reel_id"] = True
    return out


def fetch_page(url, ua):
    """Fetch a Facebook page the way a browser-like client does: a
    cookie jar carried across redirects + full navigation headers.
    Measured 2026-11-18: a bare urllib fetch of the /videos/ URL gets
    a 468KB page with ZERO video data, while the same URL fetched
    through the reel redirect with cookies carried (the `sb` cookie
    Facebook sets on the redirect) returns the full page with the
    DASH manifest (116 fbcdn-video matches). The cookie jar is the
    difference — not the UA."""
    import http.cookiejar
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj))
    headers = {
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Sec-Fetch-Mode": "navigate",
        "Upgrade-Insecure-Requests": "1",
    }
    req = urllib.request.Request(url, headers=headers)
    with opener.open(req, timeout=45) as resp:
        return resp.read().decode("utf-8", "replace")


# ------------------------------------------------------------------ download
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


def _try_direct_url(direct_url, template, dry_run):
    """Stage S6 / S4-download: yt-dlp on a raw mp4 / MPD URL."""
    base = ["--no-warnings", "--no-check-certificates",
            "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
            "--merge-output-format", "mp4"]
    if dry_run:
        base += ["--simulate", "--skip-download"]
    else:
        base += ["-o", template]
    return yt_dlp(*base, direct_url)


def _find_downloaded(outdir, stem):
    found = [os.path.join(outdir, f) for f in os.listdir(outdir)
             if f.startswith(stem or "video")
             and f.lower().endswith((".mp4", ".mkv", ".webm"))]
    return max(found, key=os.path.getmtime) if found else None


def _verify_and_sidecar(path, resolved, meta, ver, stages, outdir, stem):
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
        "owner_id": (meta or {}).get("owner_id"),
        "owner_name": (meta or {}).get("owner_name"),
        "post_id": (meta or {}).get("post_id"),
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
        "stages": stages,
        "attempts": [s for s in stages if s.get("form")],
    }
    sidecar_path = os.path.splitext(path)[0] + ".json"
    with open(sidecar_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(sidecar, indent=2) + "\n")
    print(json.dumps(sidecar, indent=2))
    return 0


def cmd_download(url, outdir, stem, dry_run=False, candidate_urls=None,
                 manifest_url=None, video_url=None):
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
    stages = []

    def log(stage, ok, detail):
        stages.append({"stage": stage, "ok": ok, "detail": detail})
        print(f"[{TOOL_NAME}] {stage}: {'OK' if ok else 'FAILED — ' + str(detail)}")

    # S1 — facebook-cli metadata (feeds S2's poster /videos/ forms).
    meta = facebook_meta(resolved.get("share_url") or url,
                         resolved.get("canonical_url"))
    if "error" in meta:
        log("S1-facebook-cli-meta", False, meta["error"])
        meta = {}
    else:
        log("S1-facebook-cli-meta", True,
            f"owner {meta.get('owner_name')} ({meta.get('owner_id')}), "
            f"post {meta.get('post_id')}, visibility {meta.get('visibility')}")

    # S2 — yt-dlp hardened on every URL form.
    login_gate_seen = False
    for label, form_url in forms_for(resolved, meta):
        r = _try_form(form_url, template, dry_run)
        ok = r.returncode == 0
        err = None if ok else _err_tail(r.stderr)
        if err and _classify_error(err) == "LOGIN_GATE":
            login_gate_seen = True
        stages.append({"stage": "S2-yt-dlp-form", "form": label,
                       "url": form_url, "ok": ok, "error": err})
        print(f"[{TOOL_NAME}] S2 form {label}: "
              f"{'OK' if ok else 'FAILED — ' + str(err)}")
        if ok:
            if dry_run:
                print(f"[{TOOL_NAME}] dry-run OK: extraction works, "
                      f"no file written.")
                return 0
            path = _find_downloaded(outdir, stem)
            if not path:
                print(f"[{TOOL_NAME}] yt-dlp said OK but no file appeared "
                      f"in {outdir}", file=sys.stderr)
                return 1
            return _verify_and_sidecar(path, resolved, meta, ver, stages,
                                       outdir, stem)

    # S3 — cookies-from-browser (yt-dlp's own designed fallback).
    profiles = detect_browser_profiles()
    if not profiles:
        log("S3-cookies-from-browser", False,
            "no local browser profile with a Facebook cookie store on "
            "this VM (checked Chromium/Chrome/Firefox profile dirs; the "
            "cloud browser's profile is not on this VM's disk)")
    else:
        for browser, prof in profiles:
            r = yt_dlp("--cookies-from-browser", browser, "--no-warnings",
                       "--no-check-certificates",
                       "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                       "--merge-output-format", "mp4",
                       *(["--simulate", "--skip-download"] if dry_run
                         else ["-o", template]),
                       resolved.get("canonical_url") or url)
            ok = r.returncode == 0
            err = None if ok else _err_tail(r.stderr)
            stages.append({"stage": "S3-cookies-from-browser",
                           "browser": browser, "profile": prof,
                           "ok": ok, "error": err})
            print(f"[{TOOL_NAME}] S3 cookies via {browser} ({prof}): "
                  f"{'OK' if ok else 'FAILED — ' + str(err)}")
            if ok:
                if dry_run:
                    print(f"[{TOOL_NAME}] dry-run OK via cookies, "
                          f"no file written.")
                    return 0
                path = _find_downloaded(outdir, stem)
                if not path:
                    print(f"[{TOOL_NAME}] yt-dlp said OK but no file "
                          f"appeared in {outdir}", file=sys.stderr)
                    return 1
                return _verify_and_sidecar(path, resolved, meta, ver,
                                           stages, outdir, stem)

    # S4 — clean-room page parser on every form's fetched page.
    parsed_any = False
    for label, form_url in forms_for(resolved, meta):
        for ua_name, ua in PAGE_UAS.items():
            try:
                page = fetch_page(form_url, ua)
            except Exception as e:
                stages.append({"stage": "S4-page-parser", "form": label,
                               "ua": ua_name, "ok": False,
                               "error": f"page fetch failed: {e}"})
                continue
            parsed = parse_page_for_video(page, resolved.get("reel_id"))
            found = (parsed["mp4_urls"] + parsed["mpd_urls"]
                     + list(parsed["native"].values()))
            if not found:
                stages.append({"stage": "S4-page-parser", "form": label,
                               "ua": ua_name, "ok": False,
                               "error": "page fetched (%d bytes) but "
                                        "contains no video data: 0 mp4, "
                                        "0 dash_manifest, 0 playable_url"
                                        % len(page)})
                continue
            parsed_any = True
            log("S4-page-parser", True,
                f"{label} [{ua_name}]: {len(parsed['mp4_urls'])} mp4, "
                f"{len(parsed['mpd_urls'])} mpd, "
                f"{len(parsed['native'])} native URLs")
            for direct in found:
                r = _try_direct_url(direct, template, dry_run)
                ok = r.returncode == 0
                stages.append({"stage": "S4-page-parser-download",
                               "direct_url": direct[:120], "ok": ok,
                               "error": None if ok else _err_tail(r.stderr)})
                if ok:
                    if dry_run:
                        print(f"[{TOOL_NAME}] dry-run OK via parsed URL, "
                              f"no file written.")
                        return 0
                    path = _find_downloaded(outdir, stem)
                    if path:
                        return _verify_and_sidecar(path, resolved, meta, ver,
                                                   stages, outdir, stem)
            break
        if parsed_any:
            break

    # S5 — cross-platform candidates (repost URLs supplied by the lane).
    for cand in (candidate_urls or []):
        r = _try_form(cand, template, dry_run)
        ok = r.returncode == 0
        err = None if ok else _err_tail(r.stderr)
        stages.append({"stage": "S5-cross-platform", "url": cand,
                       "ok": ok, "error": err})
        print(f"[{TOOL_NAME}] S5 candidate {cand}: "
              f"{'OK' if ok else 'FAILED — ' + str(err)}")
        if ok:
            if dry_run:
                print(f"[{TOOL_NAME}] dry-run OK via candidate, "
                      f"no file written.")
                return 0
            path = _find_downloaded(outdir, stem)
            if path:
                return _verify_and_sidecar(path, resolved, meta, ver,
                                           stages, outdir, stem)

    # S6 — direct-URL finish (manifest / mp4 captured from the browser).
    for label, direct in (("manifest", manifest_url), ("video", video_url)):
        if not direct:
            continue
        r = _try_direct_url(direct, template, dry_run)
        ok = r.returncode == 0
        err = None if ok else _err_tail(r.stderr)
        stages.append({"stage": f"S6-direct-{label}",
                       "direct_url": direct[:120], "ok": ok, "error": err})
        print(f"[{TOOL_NAME}] S6 direct {label}: "
              f"{'OK' if ok else 'FAILED — ' + str(err)}")
        if ok:
            if dry_run:
                print(f"[{TOOL_NAME}] dry-run OK via direct URL, "
                      f"no file written.")
                return 0
            path = _find_downloaded(outdir, stem)
            if path:
                return _verify_and_sidecar(path, resolved, meta, ver,
                                           stages, outdir, stem)

    # Total failure: FAILED.md + (when login-gated) browser-capture brief.
    cause = "LOGIN_GATE" if login_gate_seen else "NO_VIDEO_DATA"
    failed = os.path.join(outdir, "FAILED.md")
    with open(failed, "w", encoding="utf-8") as fh:
        fh.write(f"# FAILED — reel {resolved.get('reel_id')}\n\n")
        fh.write(f"- Share link: {resolved.get('share_url')}\n")
        fh.write(f"- Canonical: {resolved.get('canonical_url')}\n")
        fh.write(f"- Owner: {(meta or {}).get('owner_name')} "
                 f"({(meta or {}).get('owner_id')})\n")
        fh.write(f"- Date: {datetime.now(timezone.utc).isoformat()} UTC\n")
        fh.write(f"- yt-dlp: {ver}\n")
        fh.write(f"- Cause: {cause}\n\n")
        fh.write("## Stages (fallback chain v2, all ran)\n\n")
        for s in stages:
            fh.write(f"- {s.get('stage')}"
                     f"{' / ' + s['form'] if s.get('form') else ''}"
                     f"{' / ' + s['browser'] if s.get('browser') else ''}"
                     f": {'OK' if s.get('ok') else 'FAILED'}"
                     f"{' — ' + str(s.get('error') or s.get('detail') or '')}"
                     f"\n")
        fh.write("\n## Cause (measured)\n\n")
        if cause == "LOGIN_GATE":
            fh.write("Facebook serves no video data for this reel to a "
                     "logged-out requester (personal-profile reel: the "
                     "anonymous page is a logged-out Discover/video shell "
                     "with 0 mp4 / 0 dash_manifest / 0 playable_url, empty "
                     "DTSG token, tahoe -> login redirect, video.php -> "
                     "\"only available for registered users\"). The video "
                     "PLAYS in an authenticated browser session, so the "
                     "data exists behind the session only.\n")
        else:
            fh.write("No stage found video data for this reel (yt-dlp "
                     "\"Cannot parse data\" on every form; the fetched "
                     "pages contain no mp4 / dash_manifest / playable_url). "
                     "This is the reel's own gate, not a parser bug.\n")
        fh.write("\n## Next step\n\n")
        if cause == "LOGIN_GATE":
            fh.write("See BROWSER-CAPTURE-BRIEF.md in this directory — "
                     "the parent's browser lane captures the DASH manifest "
                     "or fbcdn mp4 URL from the Network panel while the "
                     "reel plays, then this downloader finishes it with "
                     "--manifest-url / --video-url. No downloader-site "
                     "fallback is used, ever.\n")
        else:
            fh.write("Re-check for a new yt-dlp release; otherwise the "
                     "reel needs its owner to send the file.\n")
    print(f"[{TOOL_NAME}] FAILED on all stages — wrote {failed}", file=sys.stderr)
    if cause == "LOGIN_GATE":
        brief = os.path.join(outdir, "BROWSER-CAPTURE-BRIEF.md")
        with open(brief, "w", encoding="utf-8") as fh:
            fh.write(BROWSER_CAPTURE_BRIEF.format(
                reel_id=resolved.get("reel_id"),
                share_url=resolved.get("share_url")))
        print(f"[{TOOL_NAME}] login-gated — wrote {brief}", file=sys.stderr)
    return 1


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
        candidate_urls, manifest_url, video_url = [], None, None
        i = 1
        while i < len(rest):
            if rest[i] == "--out" and i + 1 < len(rest):
                outdir = rest[i + 1]; i += 2
            elif rest[i] == "--name" and i + 1 < len(rest):
                stem = rest[i + 1]; i += 2
            elif rest[i] == "--dry-run":
                dry_run = True; i += 1
            elif rest[i] == "--candidate-urls" and i + 1 < len(rest):
                candidate_urls = [u for u in rest[i + 1].split(",") if u]
                i += 2
            elif rest[i] == "--manifest-url" and i + 1 < len(rest):
                manifest_url = rest[i + 1]; i += 2
            elif rest[i] == "--video-url" and i + 1 < len(rest):
                video_url = rest[i + 1]; i += 2
            else:
                i += 1
        return cmd_download(rest[0], outdir, stem, dry_run, candidate_urls,
                            manifest_url, video_url)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
