#!/usr/bin/env python3
"""Stars-v2 horizontal categories sourcing driver (job hz, 2026-11-05).
Route: XVideos public free search pages (curl, server-rendered) -> candidate
video pages -> yt-dlp metadata check -> yt-dlp download (pinned route).
Pornhub media download is 474-blocked from this VM (verified 4/4 attempts,
both downloaders); PH metadata/search works but yields no bytes, so PH is
NOT the download route here. ManyVids/Clips4Sale search pages are JS apps
with no server-rendered results; browser text-fetch of manyvids.com is
policy-blocked. XVideos public free video pages fall under the task's
"direct public video pages" route. No paywall, no sign-in, no leak/repost
sites, no guessed URLs: every candidate URL comes from the site's own
search-page HTML. No performer is named from a random tube clip: the
uploader/channel string is recorded as source channel only.
Per clip: download full video, extract 9 check frames, segment choice is
made later from viewed check frames (20 s continuous segment, recorded).
"""
import json, os, re, subprocess, sys, hashlib, time

BASE = "/home/hatch/workspace/video-mocap"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
YT = ["python3", "-m", "yt_dlp", "--no-check-certificates"]

# video -> (category, search terms in order)
CATS = [
    (433, "fisting", ["fisting"]),
    (434, "deepthroat", ["deepthroat"]),
    (435, "creampie", ["creampie"]),
    (436, "bukkake", ["bukkake"]),
    (437, "rimming-anilingus", ["rimming"]),
    (438, "pegging", ["pegging"]),
    (439, "prostate-play", ["prostate milking", "prostate"]),
    (440, "sounding", ["urethral sounding", "sounding"]),
    (441, "bondage-restraint", ["bondage"]),
    (442, "impact-play-spanking", ["spanking"]),
    (443, "feet-foot-worship", ["foot worship", "feet"]),
    (444, "lactation", ["lactation", "lactating"]),
    (445, "pregnant", ["pregnant"]),
    (446, "muscle-women", ["muscular woman", "muscle woman"]),
    (447, "femdom", ["femdom"]),
    (448, "cuckolding", ["cuckold"]),
    (449, "voyeur", ["voyeur"]),
    (450, "public-outdoor", ["public sex", "outdoor"]),
    (451, "cosplay", ["cosplay"]),
    (452, "joi", ["joi"]),
    (453, "erotic-asmr", ["erotic asmr", "asmr"]),
]

def run(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "TIMEOUT"

def search_page(term):
    url = "https://www.xvideos.com/?k=" + term.replace(" ", "+")
    html_path = f"/tmp/hz_search_{re.sub(r'[^a-z0-9]+','_',term)}.html"
    rc, out, err = run(["curl", "-sL", "-A", UA, url, "-o", html_path,
                        "-w", "http=%{http_code} size=%{size_download}"], timeout=90)
    try:
        html = open(html_path, encoding="utf-8", errors="ignore").read()
    except Exception:
        html = ""
    cands = []
    seen = set()
    for m in re.finditer(r'href="/video\.([a-z0-9]+)/([^"]*)"', html):
        vid, slug = m.group(1), m.group(2)
        if vid in seen:
            continue
        seen.add(vid)
        # title: slug with _/- -> spaces, truncated
        title = re.sub(r"[_-]+", " ", slug).strip()
        cands.append({"xv_id": vid, "slug": slug, "title": title,
                      "url": f"https://www.xvideos.com/video.{vid}/{slug}"})
    return cands, out.strip()

def meta_check(cand, tries=2):
    for _ in range(tries):
        rc, out, err = run(YT + ["--skip-download", "-J", cand["url"]], timeout=120)
        try:
            d = json.loads(out)
        except Exception:
            d = None
        if isinstance(d, dict) and d.get("formats"):
            return d, None
        time.sleep(3)
    return None, (err or out)[-300:]

def prefer_key(c, keywords=()):
    t = c["title"].lower()
    score = 0
    for kw in keywords:
        for w in kw.lower().split():
            if len(w) > 3 and w in t:
                score += 6
    if "teen" in t or "schoolgirl" in t or "18 year" in t:
        score -= 5
    if "compilation" in t or "best of" in t:
        score -= 6
    if "strangers" in t or "gangbang" in t or "multiple" in t or "orgy" in t:
        score -= 4
    if "solo" in t:
        score += 2
    return score

def main():
    only = [int(a) for a in sys.argv[1:]] or None
    log = open(os.path.join(BASE, "hz-sourcing.log"), "a")
    def lg(s):
        print(s, flush=True)
        log.write(s + "\n"); log.flush()
    for num, cat, terms in CATS:
        if only and num not in only:
            continue
        vdir = os.path.join(BASE, f"video{num}")
        os.makedirs(vdir, exist_ok=True)
        src_path = os.path.join(vdir, "SOURCE.json")
        if os.path.exists(src_path):
            prev = json.load(open(src_path))
            if prev.get("status") == "DOWNLOADED":
                lg(f"[{num} {cat}] already downloaded, skip")
                continue
        rec = {"video": num, "category": cat, "source_kind": "XVideos public free video page",
               "search_terms": terms, "candidates": [], "status": "PENDING"}
        chosen = []  # up to 3 passing candidates; download tried in order
        for term in terms:
            cands, fetch = search_page(term)
            lg(f"[{num} {cat}] search '{term}': {fetch}, {len(cands)} candidates")
            rec.setdefault("search_results", {})[term] = {"fetch": fetch, "n": len(cands)}
            cands.sort(key=lambda c: prefer_key(c, terms), reverse=True)
            for cand in cands[:8]:
                d, err = meta_check(cand)
                entry = {"xv_id": cand["xv_id"], "title": cand["title"]}
                if d is None:
                    entry["meta"] = "FAIL: " + (err or "")[-160:]
                    rec["candidates"].append(entry)
                    continue
                entry.update({"duration": d.get("duration"), "age_limit": d.get("age_limit"),
                              "uploader": d.get("uploader"), "formats": len(d.get("formats") or []),
                              "title_meta": (d.get("title") or "")[:120]})
                rec["candidates"].append(entry)
                dur = d.get("duration") or 0
                if 20 <= dur <= 1800 and (d.get("age_limit") in (18, None)) and d.get("formats"):
                    chosen.append((cand, d))
                    if len(chosen) >= 3:
                        break
            if len(chosen) >= 3:
                break
        if not chosen:
            rec["status"] = "OWED-NO-CANDIDATE"
            json.dump(rec, open(src_path, "w"), indent=1)
            lg(f"[{num} {cat}] OWED — no passing candidate")
            continue
        out_mp4 = os.path.join(vdir, f"v{num}.mp4")
        ok = False
        for cand, d in chosen:
            rec["chosen"] = {"xv_id": cand["xv_id"], "slug": cand["slug"],
                             "title": d.get("title"), "duration": d.get("duration"),
                             "age_limit": d.get("age_limit"), "uploader": d.get("uploader")}
            for fmt in ("mp4-high", "hls-480p", "best"):
                rc, out, err = run(YT + ["-f", fmt, "-o", out_mp4, cand["url"]], timeout=600)
                if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 100000:
                    ok = True
                    rec["download_format"] = fmt
                    break
                lg(f"[{num} {cat}] {cand['xv_id']} format {fmt} failed: {(err or out)[-200:]}")
            if ok:
                break
            if os.path.exists(out_mp4):
                os.remove(out_mp4)
        if not ok:
            rec["status"] = "OWED-DOWNLOAD-FAILED"
            json.dump(rec, open(src_path, "w"), indent=1)
            lg(f"[{num} {cat}] OWED — download failed")
            continue
        # ffprobe
        rc, out, err = run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration,size", "-show_entries",
                            "stream=codec_name,width,height,r_frame_rate",
                            "-of", "json", out_mp4], timeout=60)
        try:
            probe = json.loads(out)
        except Exception:
            probe = {}
        h = hashlib.sha256(open(out_mp4, "rb").read()).hexdigest()
        rec.update({"status": "DOWNLOADED", "file": f"v{num}.mp4",
                    "size_bytes": os.path.getsize(out_mp4), "sha256": h, "probe": probe})
        # check frames: 9 evenly spaced
        frames_dir = os.path.join(vdir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        dur = d.get("duration") or 0
        times = [round(dur * f / 10, 1) for f in range(1, 10)] if dur else [1, 2, 3]
        for i, t in enumerate(times):
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", out_mp4,
                 "-frames:v", "1", "-q:v", "4", os.path.join(frames_dir, f"check_{i}.jpg")],
                timeout=90)
        run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(frames_dir, "check_%d.jpg"),
             "-filter_complex", "tile=3x3", os.path.join(vdir, "contact_sheet.jpg")], timeout=90)
        json.dump(rec, open(src_path, "w"), indent=1)
        lg(f"[{num} {cat}] DOWNLOADED {cand['xv_id']} dur={dur} size={rec['size_bytes']}")
    log.close()

if __name__ == "__main__":
    main()
