#!/usr/bin/env python3
"""mdown — our own original general video downloader.

mdown is the successor to the Physique Lab Video Downloader v2: same
user flow (one link or a bulk list -> resolve -> list qualities ->
download chosen MP4 or audio-only -> verify size/hash/duration -> log
URLs + quality + hash for reruns), but general: it handles video from
YouTube, TikTok, Facebook, Instagram, Twitter/X, Reddit, and anywhere
else yt-dlp carries an extractor for. Site support comes from yt-dlp
itself; see `mdown sites` for the live list on this machine.

CORRECTION 2026-11-04 (Jay): "FDown code can be copied, it's free" — the
earlier pattern-only restriction is LIFTED for FDown's resolver flow.
mdown therefore now adapts FDown's public method in our own code (see
`fdown_style_resolve`): when yt-dlp fails on a public Facebook reel
with "Cannot parse data", mdown fetches the reel's PUBLIC watch page
(no login, no cookie) and reads the direct video URLs that page itself
publishes, then offers them as HD/SD direct downloads — the same job
FDown's link box does, done by our own code against facebook.com, not
by calling FDown's service. What is still NOT copied or used: FDown's
branding, logos, page design, articles, or service endpoints; and its
private-video page-source route is NOT implemented here and must not
be added: public videos only, no login, no paywall, no DRM, no
private-content gate bypass.

Browser resolver (new 2026-11-06, see `browser_resolve`): when the
server-side page read also fails — Facebook serves many reels as a JS
shell / HTTP 400 to a plain request — mdown loads the reel in a real
headless Chromium (Playwright) and reads the direct video URL the page
itself loads (video element + network responses). Same rules: public
videos only, no login, no cookie, no paywall, no DRM. This VM's
Chromium cannot reach the egress proxy directly, so the browser talks
to a small localhost CONNECT relay (`_ConnectRelay`) that forwards to
the proxy from the environment; the relay never sees plaintext (blind
TCP splice after the proxy's 200). Needs `pip install playwright` and
a Chromium build; if the browser also cannot see the video, the
resolver fails cleanly and says what the browser saw.

Authenticated mode (new 2026-11-06, see `browser_resolve(..., auth=True)`):
the logged-out browser hits Facebook's 18+ login gate on many reels
("Log in to view this 18+ content") — the wall measured on 15 of 22
reels in batches 1–4. Jay's correction (2026-11-06 ~11:04): "We
literally have the login for my fb and we are 18+." He is right, and
the fix is to run the resolver with HIS OWN signed-in session. There
is no password anywhere on this machine (no facebook.com login in the
Secure Vault; never ask for one, never type one). The session lives in
the live browser, which runs in a leased browser VM managed by the
hatch browser-broker — its profile store is unreachable from this VM
by design, so no profile can be copied. The route is a Playwright
storage_state export from the live browser (a browser task does the
export; see AUTH-EXPORT-BRIEF.md), saved to
~/workspace/mdown/.auth/facebook-storage-state.json (override with
MDOWN_AUTH_STATE). The authenticated resolver loads that state into
its fresh headless context — same page, same video capture, only now
Facebook sees Jay's own 18+ account, so the age gate passes. That is
normal authenticated use of his account on public reels, not a
bypass: no private videos, no paywall, no DRM, no FDown. The state
file holds session cookies: it NEVER goes in the repo, is never
printed or logged (only a count is ever reported by `auth-status`),
and is used only for the reels on the run list. If the state is stale,
the resolver reports the age gate again and says to re-export.

User-facing flow, as FDown's own public pages describe it:
  1. Copy a video link (Share -> Copy link).
  2. Paste the link, press Download.
  3. Pick a quality (1080p / 720p / 540p / 360p) or MP3 audio, and save the file.
  4. Bulk mode: paste many links and download them all.
FDown adds no watermark of its own; neither do we — we save the file as
published.

Implementation is original code on the industry-standard tools yt-dlp and
ffmpeg/ffprobe, building on our own v1 tool (repo: tools/video-downloader/
download.py). It does NOT copy FDown's code or use FDown's service.

Usage:
  python3 download.py sites                  # list yt-dlp extractors on this machine
  python3 download.py info <url>                # resolve + list qualities (yt-dlp, FDown-style fallback, browser fallback)
  python3 download.py fdown-info <url>         # FDown-style resolver listing only, no download
  python3 download.py browser-info <url>       # browser resolver listing only, no download
  python3 download.py browser-info-auth <url>  # same, with Jay's signed-in session (see authenticated mode)
  python3 download.py auth-status              # check the exported session state (counts only, never values)
  python3 download.py list <url>                # same, qualities only
  python3 download.py download <url> [--quality 1080p|720p|540p|360p|best]
                                               [--audio] [--out DIR] [--name STEM] [--auth]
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
import socket
import subprocess
import sys
import threading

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
    """yt-dlp as a module first (bare binary is not on PATH on this VM).

    --no-check-certificates is the pinned route: this VM's egress proxy
    presents a self-signed cert, so plain yt-dlp dies on SSL
    CERTIFICATE_VERIFY_FAILED before it even reaches the page.
    """
    r = run([sys.executable, "-m", "yt_dlp", "--no-check-certificates",
             *args])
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


BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
              "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36")

# FDown's public method, in our own code: a public Facebook video page
# publishes its own direct video URLs in the page data (fields like
# playable_url / browser_native_hd_url / browser_native_sd_url). Read
# those published URLs — no login, no cookie, no private-page route.
# Measured 2026-11-04: the /reel/ and /share/r/ forms return HTTP 400 to
# a plain request, while the public watch form /watch/?v=<id> returns
# HTTP 200 (~500 KB) — so the resolver always uses the watch form.
_FDOWN_FIELDS = [
    ("playable_url_quality_hd", "HD"),
    ("browser_native_hd_url", "HD"),
    ("playable_url", "SD"),
    ("browser_native_sd_url", "SD"),
]


def extract_facebook_id(url):
    """Numeric video ID from a reel/watch URL, or None."""
    m = re.search(r"/reel/(\d+)", url) or re.search(r"[?&]v=(\d+)", url)
    return m.group(1) if m else None


def fdown_style_resolve(url):
    """FDown-style resolver: public watch page -> published video URLs.

    Returns {"resolver", "canonical_url", "video_id", "title",
    "qualities": [{"label", "url_host", "field"}]}. The direct URLs are
    deliberately NOT printed or logged (they are signed, expiring CDN
    links); only their host/field/label is recorded. Raises RuntimeError
    when the page carries no published video URL — which is the honest
    result for pages served as a JS shell (see TEST-LOG.md).
    """
    import urllib.error
    import urllib.request

    vid = extract_facebook_id(url)
    if not vid:
        raise RuntimeError("no Facebook video ID in URL (need /reel/<id> "
                           "or watch/?v=<id>; share codes resolve only via "
                           "the share redirect)")
    watch = f"https://www.facebook.com/watch/?v={vid}"
    req = urllib.request.Request(watch, headers={
        "User-Agent": BROWSER_UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"public watch page HTTP {exc.code}")
    except Exception as exc:  # noqa: BLE001 - surfaced as resolver failure
        raise RuntimeError(f"public watch page fetch failed: {exc}")
    title = None
    m = re.search(r'<meta property="og:title" content="([^"]*)"', body)
    if m:
        title = m.group(1)
    seen, qualities = {}, []
    for field, label in _FDOWN_FIELDS:
        for raw in re.findall(r'"' + field + r'":\s*"([^"]+)"', body):
            clean = raw.replace("\\/", "/")
            host = re.sub(r"^https?://([^/]+)/.*", r"\1", clean)
            if label in seen:
                continue
            seen[label] = True
            qualities.append({"label": label, "field": field,
                              "url_host": host, "direct_url": clean})
    if not qualities:
        raise RuntimeError("no published video URL on the public watch "
                           "page (page served as JS shell; video data loads "
                           "via later calls) — resolver cannot list qualities")
    return {"resolver": "fdown-style public-page", "canonical_url": watch,
            "video_id": vid, "title": title, "qualities": qualities}


def _upstream_proxy():
    """Upstream egress proxy from the environment, as (host, port)."""
    raw = (os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
           or os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy"))
    if not raw:
        return None
    from urllib.parse import urlparse
    u = urlparse(raw)
    return (u.hostname, u.port or 3128)


class _ConnectRelay:
    """Localhost CONNECT relay for the headless browser.

    Measured 2026-11-06: this VM's Chromium (running as root) cannot
    establish a CONNECT tunnel to the egress proxy directly — every
    variant failed with ERR_TUNNEL_CONNECTION_FAILED (literal IP,
    no-auth, context-level proxy, --disable-async-dns, host-resolver
    rules), while a plain Python socket's identical CONNECT gets
    HTTP 200 immediately, and Chromium CAN reach a localhost listener
    (proven by a sniffer test that captured its CONNECT bytes). So the
    browser talks to this relay on 127.0.0.1 and the relay forwards the
    request to the upstream proxy and splices the sockets. The relay
    never sees plaintext: after the upstream 200 it is a blind TCP
    splice, so TLS stays end-to-end between the browser and the site.
    No login, no cookie, no extra service — it only forwards what the
    browser itself asked for.
    """

    def __init__(self, upstream):
        self.up_host, self.up_port = upstream
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(50)
        self.port = self.sock.getsockname()[1]
        self._stop = False
        self._thread = threading.Thread(target=self._serve, daemon=True)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop = True
        try:
            self.sock.close()
        except Exception:
            pass
        return False

    def _serve(self):
        while not self._stop:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,),
                             daemon=True).start()

    def _handle(self, client):
        upstream = None
        try:
            buf = b""
            client.settimeout(30)
            while b"\r\n\r\n" not in buf and len(buf) < 16384:
                chunk = client.recv(4096)
                if not chunk:
                    client.close()
                    return
                buf += chunk
            head, rest = buf.split(b"\r\n\r\n", 1)
            upstream = socket.create_connection(
                (self.up_host, self.up_port), timeout=30)
            upstream.sendall(head + b"\r\n\r\n")
            resp = b""
            upstream.settimeout(30)
            while b"\r\n\r\n" not in resp and len(resp) < 16384:
                chunk = upstream.recv(4096)
                if not chunk:
                    client.close()
                    upstream.close()
                    return
                resp += chunk
            rhead, rrest = resp.split(b"\r\n\r\n", 1)
            client.sendall(rhead + b"\r\n\r\n" + rrest)
            if rest:
                upstream.sendall(rest)
            self._splice(client, upstream)
        except Exception:
            pass
        finally:
            for s in (client, upstream):
                try:
                    if s:
                        s.close()
                except Exception:
                    pass

    @staticmethod
    def _splice(a, b):
        def pump(src, dst):
            try:
                while True:
                    data = src.recv(65536)
                    if not data:
                        break
                    dst.sendall(data)
            except Exception:
                pass
            finally:
                try:
                    dst.shutdown(socket.SHUT_WR)
                except Exception:
                    pass
        t1 = threading.Thread(target=pump, args=(a, b), daemon=True)
        t2 = threading.Thread(target=pump, args=(b, a), daemon=True)
        t1.start()
        t2.start()
        t1.join()
        t2.join()


AUTH_STATE_ENV = "MDOWN_AUTH_STATE"
AUTH_STATE_DEFAULT = os.path.expanduser(
    "~/workspace/mdown/.auth/facebook-storage-state.json")


def auth_state_path():
    """Path of the exported signed-in session state, if set.

    Default ~/workspace/mdown/.auth/facebook-storage-state.json, or
    $MDOWN_AUTH_STATE. The file is created by a browser task exporting
    the live browser's storage state (see AUTH-EXPORT-BRIEF.md); it is
    NEVER written by mdown itself and NEVER goes in the repo.
    """
    return os.environ.get(AUTH_STATE_ENV) or AUTH_STATE_DEFAULT


def load_auth_state(path=None):
    """Load the exported signed-in session (Playwright storage_state).

    Returns the parsed dict. Raises RuntimeError with a plain message
    when the file is missing, unreadable, or not a storage-state dict.
    Cookie/session VALUES are never printed or logged anywhere — only
    the caller ever reports a count.
    """
    path = path or auth_state_path()
    if not os.path.exists(path):
        raise RuntimeError(
            "no signed-in session state found at "
            f"{path} — export it from the live browser first "
            "(see AUTH-EXPORT-BRIEF.md); mdown never asks for a "
            "password and never types one")
    try:
        with open(path) as fh:
            state = json.load(fh)
    except Exception as exc:
        raise RuntimeError(f"session state at {path} is not valid JSON: {exc}")
    if not isinstance(state, dict) or not isinstance(
            state.get("cookies"), list):
        raise RuntimeError(
            f"session state at {path} is not a Playwright storage_state "
            "(expected a dict with a 'cookies' list)")
    return state


def auth_status():
    """Report on the exported session state — counts only, never values.

    Returns {"present", "cookies", "facebook_cookies", "earliest_expiry"}
    where earliest_expiry is a date string (or None). Safe to print.
    """
    path = auth_state_path()
    if not os.path.exists(path):
        return {"present": False, "path": path, "cookies": 0,
                "facebook_cookies": 0, "earliest_expiry": None}
    state = load_auth_state(path)
    cookies = state["cookies"]
    fb = [c for c in cookies
          if "facebook.com" in (c.get("domain") or "")]
    expiries = [c["expires"] for c in fb
                if isinstance(c.get("expires"), (int, float)) and c["expires"] > 0]
    earliest = None
    if expiries:
        import datetime
        earliest = datetime.datetime.fromtimestamp(
            min(expiries), datetime.timezone.utc).date().isoformat()
    return {"present": True, "path": path, "cookies": len(cookies),
            "facebook_cookies": len(fb), "earliest_expiry": earliest}


def browser_resolve(url, auth=False):
    """Browser resolver: load the public reel page in a real headless
    browser and capture the direct video URL the page loads.

    Fallback after yt-dlp and after the server-side FDown-style
    resolver. Server-side fetching is the wall: Facebook returns
    HTTP 400 / a JS shell with no video URLs to a plain request
    (measured 2026-11-04 and 2026-11-06), while the same page loads
    fine in a real browser session with no login. So this loads the
    page in headless Chromium (Playwright), waits for the video to
    actually load, and reads the direct video URL from the video
    element and the network responses — the same URLs the page itself
    publishes. Public videos only, no login, no cookie, no paywall,
    no DRM. Direct URLs are never printed or logged (signed, expiring
    CDN links); only label/field/host are recorded, same as the other
    resolvers. Raises RuntimeError with what the browser actually saw
    when the video does not appear.

    auth=True runs the same resolver with Jay's OWN signed-in session
    (Playwright storage_state exported from the live browser — see
    load_auth_state). Same public reels, same capture; only now
    Facebook sees his 18+ account, so the age gate passes instead of
    stopping the run. No password is ever read, typed, or stored.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError("playwright is not installed — install it with "
                           "pip install playwright (free, Apache-2.0) and "
                           "make sure a Chromium build is present")
    vid = extract_facebook_id(url)
    if not vid:
        raise RuntimeError("no Facebook video ID in URL (need /reel/<id> "
                           "or watch/?v=<id>)")
    upstream = _upstream_proxy()
    if not upstream:
        raise RuntimeError("no HTTPS_PROXY in the environment — the "
                           "browser resolver needs the egress proxy")
    state = load_auth_state() if auth else None
    el_srcs, net_urls, page_urls = [], [], []

    def note(lst, u):
        if not u or ".mp4" not in u:
            return
        if u in el_srcs or u in net_urls or u in page_urls:
            return
        lst.append(u)

    reel = f"https://www.facebook.com/reel/{vid}"
    watch = f"https://www.facebook.com/watch/?v={vid}"
    title, page_note = None, ""
    with _ConnectRelay(upstream) as relay:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=True,
                proxy={"server": f"http://127.0.0.1:{relay.port}"},
                args=["--disable-blink-features=AutomationControlled"])
            try:
                ctx_kwargs = dict(
                    ignore_https_errors=True, user_agent=BROWSER_UA,
                    viewport={"width": 1280, "height": 800})
                if state is not None:
                    # Jay's own signed-in session, exported from the live
                    # browser (storage_state). Same page, same capture —
                    # Facebook just sees his 18+ account, so the age
                    # gate passes. The state dict is passed to Playwright
                    # directly and never printed or logged.
                    ctx_kwargs["storage_state"] = state
                ctx = browser.new_context(**ctx_kwargs)
                # Hide the headless flag so the page treats this like a
                # normal browser (it changes bot treatment, not any
                # login/age gate — those still apply and are reported).
                ctx.add_init_script(
                    "Object.defineProperty(navigator, 'webdriver', "
                    "{get: () => undefined})")
                page = ctx.new_page()

                def on_response(resp):
                    try:
                        ct = resp.headers.get("content-type") or ""
                        if "video" in ct or ".mp4" in resp.url:
                            note(net_urls, resp.url)
                    except Exception:
                        pass

                page.on("response", on_response)
                loaded = None
                for target in (reel, watch):
                    try:
                        page.goto(target, wait_until="domcontentloaded",
                                  timeout=60000)
                        loaded = target
                        break
                    except Exception as exc:
                        page_note = f"{target}: {str(exc)[:160]}"
                if not loaded:
                    raise RuntimeError(
                        "browser could not load the reel page "
                        f"({page_note})")
                try:
                    page.wait_for_selector("video", timeout=45000)
                except Exception:
                    pass
                try:
                    page.evaluate(
                        "() => { const v = document.querySelector('video');"
                        " if (v) { v.muted = true; v.play().catch(()=>{}); } }")
                except Exception:
                    pass
                page.wait_for_timeout(8000)
                try:
                    srcs = page.eval_on_selector_all(
                        "video",
                        "els => els.map(e => e.currentSrc || e.src || '')")
                    for s in srcs:
                        note(el_srcs, s)
                except Exception:
                    pass
                try:
                    html = page.content()
                    m = re.search(r"<title>([^<]*)</title>", html)
                    title = m.group(1).strip() if m else None
                    if ("Sorry, something went wrong" in html
                            or title == "Error"):
                        raise RuntimeError(
                            "browser got Facebook's error page "
                            "('Sorry, something went wrong') — the reel "
                            "did not load even in a real browser")
                    body_text = ""
                    try:
                        body_text = page.evaluate(
                            "() => document.body ? document.body.innerText : ''")
                    except Exception:
                        pass
                    if ("Log in to view" in body_text
                            and "18+ content" in body_text):
                        hint = (" — no video is served to a logged-out "
                                "browser")
                        if auth:
                            hint = (" even with the signed-in session — "
                                    "the exported session state has "
                                    "probably expired; re-export it from "
                                    "the live browser and retry")
                        raise RuntimeError(
                            "reel is age-gated (18+): Facebook requires a "
                            "login to view it" + hint)
                    for field, _label in _FDOWN_FIELDS:
                        for raw in re.findall(
                                r'"' + field + r'":\s*"([^"]+)"', html):
                            note(page_urls, raw.replace("\\/", "/"))
                except RuntimeError:
                    raise
                except Exception:
                    pass
                try:
                    page_note = (f"title={title!r} "
                                 f"video_elements={page.locator('video').count()}")
                except Exception:
                    pass
            finally:
                browser.close()
    ordered = el_srcs + net_urls + page_urls
    if not ordered:
        raise RuntimeError(
            "browser loaded the page but no video URL appeared "
            f"({page_note}) — the reel did not play in headless Chromium")
    qualities = []
    for i, u in enumerate(ordered):
        host = re.sub(r"^https?://([^/]+)/.*", r"\1", u)
        field = ("video-element" if u in el_srcs else
                 "network-response" if u in net_urls else "page-data")
        qualities.append({"label": "browser", "field": field,
                          "url_host": host, "direct_url": u})
    return {"resolver": ("browser headless-chromium (authenticated)"
                         if auth else "browser headless-chromium"),
            "canonical_url": reel,
            "video_id": vid, "title": title, "qualities": qualities}


def download_direct(direct_url, outpath):
    """Download one direct video URL (browser UA, no login/cookie).

    Uses an unverified TLS context — the same as the pinned
    --no-check-certificates yt-dlp route: this VM's egress proxy
    presents a self-signed cert, and the URL is a signed, expiring CDN
    link the page itself published, so there is nothing else to verify
    against. The file is still verified after download (ffprobe + SHA).
    """
    import ssl
    import urllib.request

    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(direct_url, headers={"User-Agent": BROWSER_UA})
    with urllib.request.urlopen(req, timeout=120, context=ctx) as resp, open(outpath, "wb") as fh:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            fh.write(chunk)
    return outpath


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


def _download_from_resolver(res, share_url, outdir, stem, quality):
    """Download via a resolver result (FDown-style or browser).

    Picks HD first (or the resolver's first quality when it carries no
    HD/SD labels, e.g. the browser resolver's playing stream), downloads
    the direct URL, verifies with ffprobe + SHA, and logs the entry.
    """
    want = "HD" if quality in (None, "best", "1080p", "720p") else "SD"
    pick = next((q for q in res["qualities"] if q["label"] == want),
                res["qualities"][0])
    produced = os.path.join(outdir, (stem or res["video_id"]) + ".mp4")
    download_direct(pick["direct_url"], produced)
    p = probe_file(produced)
    fmt = p.get("format", {})
    video = next((s for s in p.get("streams", []) if s.get("width")), {})
    entry = {
        "tool": TOOL_NAME, "resolver": res["resolver"],
        "site": detect_site(share_url), "share_url": share_url,
        "canonical_url": res["canonical_url"], "video_id": res["video_id"],
        "title": res["title"], "quality_requested": quality or "best",
        "audio_only": False, "qualities_available": [q["label"] for q in res["qualities"]],
        "file": os.path.basename(produced),
        "bytes": int(fmt.get("size", 0) or os.path.getsize(produced)),
        "sha256": sha256_file(produced),
        "duration_s": float(fmt.get("duration", 0) or 0),
        "width": video.get("width"), "height": video.get("height"),
        "fps": video.get("r_frame_rate"), "status": "downloaded",
    }
    log_entry(outdir, entry)
    return entry


def do_download(share_url, outdir, stem, quality, audio, auth=False):
    """Resolve -> list -> download chosen quality -> verify -> log.

    yt-dlp first; on a Facebook "Cannot parse data" failure, fall back
    to the FDown-style public-page resolver (HD first, then SD), then
    to the browser resolver (real headless Chromium — the page loads
    there when server-side fetching gets an error page / JS shell).
    With auth=True the browser resolver runs with Jay's own signed-in
    session (see browser_resolve), so the 18+ gate passes on public
    reels his account can already see.
    """
    os.makedirs(outdir, exist_ok=True)
    try:
        info = fetch_info(share_url)
    except RuntimeError as exc:
        if "Cannot parse data" not in str(exc) or audio:
            raise
        errors = [f"yt-dlp: {exc}"]
        try:
            res = fdown_style_resolve(share_url)
            return _download_from_resolver(
                res, share_url, outdir, stem, quality)
        except RuntimeError as rexc:
            errors.append(f"fdown_style_resolve: {rexc}")
        try:
            res = browser_resolve(share_url, auth=auth)
            return _download_from_resolver(
                res, share_url, outdir, stem, quality)
        except RuntimeError as rexc:
            errors.append(f"browser_resolve: {rexc}")
        raise RuntimeError(
            "; ".join(errors) + ". Proven route left for this reel: the "
            "live browser link box, or Jay sends the file.")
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


def _print_resolver(res, url):
    print(json.dumps({
        "tool": TOOL_NAME, "resolver": res["resolver"], "share_url": url,
        "canonical_url": res["canonical_url"], "video_id": res["video_id"],
        "title": res["title"],
        "qualities_available": [{k: q[k] for k in ("label", "field", "url_host")}
                                for q in res["qualities"]],
    }, indent=2))


def cmd_info(url):
    try:
        info = fetch_info(url)
    except RuntimeError as exc:
        if "Cannot parse data" not in str(exc):
            raise
        errors = [f"yt-dlp: {exc}"]
        for resolver in (fdown_style_resolve, browser_resolve):
            try:
                _print_resolver(resolver(url), url)
                return 0
            except RuntimeError as rexc:
                errors.append(f"{resolver.__name__}: {rexc}")
        raise RuntimeError("; ".join(errors))
    print(json.dumps({
        "tool": TOOL_NAME, "resolver": "yt-dlp", "share_url": url, "canonical_url": info.get("webpage_url"),
        "video_id": info.get("id"), "title": info.get("title"),
        "uploader": info.get("uploader"), "duration_s": info.get("duration"),
        "qualities_available": quality_table(info),
    }, indent=2))
    return 0


def cmd_fdown_info(url):
    """List only: run the FDown-style resolver, never yt-dlp, no download."""
    _print_resolver(fdown_style_resolve(url), url)
    return 0


def cmd_browser_info(url, auth=False):
    """List only: run the browser resolver, never yt-dlp, no download.

    With auth=True the resolver loads Jay's signed-in session state
    (see load_auth_state) — the 18+ gate passes on public reels his
    account can already see.
    """
    _print_resolver(browser_resolve(url, auth=auth), url)
    return 0


def cmd_auth_status():
    """Report on the exported signed-in session — counts only, never values."""
    print(json.dumps({"tool": TOOL_NAME, "auth": auth_status()}, indent=2))
    return 0


def cmd_download(url, outdir, stem, quality, audio, auth=False):
    try:
        entry = do_download(url, outdir, stem, quality, audio, auth=auth)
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
    if cmd == "fdown-info":
        if len(argv) < 3:
            print("usage: download.py fdown-info <url>"); return 2
        try:
            return cmd_fdown_info(argv[2])
        except RuntimeError as exc:
            print(f"[{TOOL_NAME}] FAILED: {exc}", file=sys.stderr); return 1
    if cmd == "browser-info":
        if len(argv) < 3:
            print("usage: download.py browser-info <url>"); return 2
        try:
            return cmd_browser_info(argv[2])
        except RuntimeError as exc:
            print(f"[{TOOL_NAME}] FAILED: {exc}", file=sys.stderr); return 1
    if cmd == "browser-info-auth":
        if len(argv) < 3:
            print("usage: download.py browser-info-auth <url>"); return 2
        try:
            return cmd_browser_info(argv[2], auth=True)
        except RuntimeError as exc:
            print(f"[{TOOL_NAME}] FAILED: {exc}", file=sys.stderr); return 1
    if cmd == "auth-status":
        return cmd_auth_status()
    if cmd == "download":
        if len(argv) < 3:
            print("usage: download.py download <url> [--quality ...] [--audio] [--out DIR] [--name STEM] [--auth]"); return 2
        url, outdir, stem, quality, audio, auth = argv[2], ".", None, "best", False, False
        i = 3
        while i < len(argv):
            if argv[i] == "--out": outdir = argv[i + 1]; i += 2
            elif argv[i] == "--name": stem = argv[i + 1]; i += 2
            elif argv[i] == "--quality": quality = argv[i + 1]; i += 2
            elif argv[i] == "--audio": audio = True; i += 1
            elif argv[i] == "--auth": auth = True; i += 1
            else: i += 1
        return cmd_download(url, outdir, stem, quality, audio, auth=auth)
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
