#!/usr/bin/env python3
"""Stars v2 lanes mocap — sourcing + prep phase (tracking runs separately).

Route: Pornhub public free search pages via yt-dlp (PornHubPagedVideoList),
one representative clip per lane. Pornhub's library is verified-uploaders-only
(post-2020 purge). NO paywall, NO sign-in, NO leak/repost sites, NO guessed
video URLs: candidates come only from the site's own search listing.
Duplicate-check: viewkey grepped against MASTER-INDEX.json and all local
summary / index-update files before downloading.
Per-clip: full source kept on disk; tracking uses a 60 s excerpt (whole clip
if <= 150 s) because the full tracker runs ~2 fps — excerpt range is recorded
plainly and the full source is retained for rerun. No porn video links are
written into REPORT.md or CLIPS-V2-LANES.md; the canonical URL lives only in
the machine-readable INDEX-UPDATE reconciliation entries.
Numbers 407-422, claimed 2026-11-05 (follow sibling Acts-25 claims 397-406).
"""
import importlib.util, json, os, re, shutil, subprocess, sys, urllib.parse

BASE = "/home/hatch/workspace/video-mocap"
SPEC = importlib.util.spec_from_file_location("drv", os.path.join(BASE, "fb-batch-361-375-driver.py"))
DRV = importlib.util.module_from_spec(SPEC)
ARGS = sys.argv[1:]  # save before the import shim below touches argv
sys.argv = ["driver"]
SPEC.loader.exec_module(DRV)
run, ffprobe, sha256 = DRV.run, DRV.ffprobe, DRV.sha256
SUMMARY = os.path.join(BASE, "clips-v2-lanes-summary.json")
MASTER = "/home/hatch/workspace/mocap-library/MASTER-INDEX.json"
# Sibling Acts-25 lane-4 (gaping) downloads seen in process list 2026-11-05 ~06:01:
# do not source the same clips for the gaping lane.
SIBLING_BLOCKLIST = {"6655b74aa52b0", "6529cffdd2a65", "65c3a36c60f52"}

LANES = [
    (407, "gaping", ["gaping"]),
    (408, "squirting", ["squirting"]),
    (409, "urine drinking / watersports", ["watersports", "piss drinking"]),
    (410, "vomiting / gagging", ["vomiting", "gagging puke"]),
    (411, "gangbangs", ["gangbang"]),
    (412, "double penetration", ["double penetration"]),
    (413, "DAP (double anal penetration)", ["double anal penetration", "double anal"]),
    (414, "triple penetration", ["triple penetration"]),
    (415, "triple anal", ["triple anal"]),
    (416, "big toys (solo with a big toy)", ["big dildo solo", "huge dildo"]),
    (417, "odd insertions", ["strange insertion", "odd insertion", "extreme insertion"]),
    (418, "ahegao (held-beat face clip)", ["ahegao"]),
    (419, "background: Black thick/curvy", ["ebony thick", "ebony pawg"]),
    (420, "background: Latina", ["latina thick", "latina pawg"]),
    (421, "background: Asian", ["asian thick", "japanese big ass"]),
    (422, "background: other", ["indian thick", "arab big ass"]),
]

def load_summary():
    if os.path.exists(SUMMARY):
        try:
            return json.load(open(SUMMARY))
        except Exception:
            return []
    return []

def save_summary(rows):
    # merge by video number against the fresh on-disk copy: the tracking
    # runner may update entries concurrently; never clobber with stale state.
    fresh = load_summary()
    by_num = {r["video"]: r for r in fresh}
    for r in rows:
        by_num[r["video"]] = r
    merged = [by_num[k] for k in sorted(by_num)]
    with open(SUMMARY, "w") as f:
        json.dump(merged, f, indent=2)

def dup_check(viewkey):
    """True if viewkey appears in master index or any local summary/update."""
    if viewkey in SIBLING_BLOCKLIST:
        return ["sibling Acts-25 lane-4 download (process list 2026-11-05)"]
    hits = []
    try:
        with open(MASTER, errors="ignore") as f:
            for line in f:
                if viewkey in line:
                    hits.append("MASTER-INDEX.json")
                    break
    except Exception:
        pass
    # targeted check: master index + every local summary / index-update /
    # download-provenance file (a sourced viewkey only ever lands in one of these)
    import glob
    pats = [os.path.join(BASE, "*summary*.json"), os.path.join(BASE, "*INDEX-UPDATE*"),
            os.path.join(BASE, "video*", "v*.info.json"),
            os.path.join(BASE, "video*", "*summary*.json")]
    seen = set()
    for pat in pats:
        for p in glob.glob(pat):
            if os.path.abspath(p) == os.path.abspath(SUMMARY) or p in seen:
                continue
            seen.add(p)
            try:
                with open(p, errors="ignore") as f:
                    if viewkey in f.read():
                        hits.append(p)
            except Exception:
                pass
    return hits

def search_candidates(term, n=12):
    url = "https://www.pornhub.com/video/search?search=" + urllib.parse.quote_plus(term)
    p = run(["python3", "-m", "yt_dlp", "--no-check-certificates", "--flat-playlist", "--playlist-end", str(n),
             "--no-warnings", "--print", "%(id)s | %(title)s | %(webpage_url)s", url],
            timeout=180, cwd="/tmp")
    out = []
    for line in (p.stdout or "").splitlines():
        m = re.match(r"^([0-9a-f]{13}) \| (.*) \| (https?://\S+)$", line.strip())
        if m:
            out.append({"viewkey": m.group(1), "title": m.group(2), "url": m.group(3)})
    return out, (p.stderr or "")[-500:]

def download_candidate(num, viewkey, folder):
    os.makedirs(folder, exist_ok=True)  # sibling jobs have removed claim dirs mid-run before
    out = os.path.join(folder, f"v{num}.mp4")
    url = f"https://www.pornhub.com/view_video.php?viewkey={viewkey}"
    errors = []
    for attempt in range(2):
        p = run(["python3", "-m", "yt_dlp", "--no-check-certificates", "--no-playlist", "--no-warnings",
                 "-f", "best[height<=720][ext=mp4]/best[height<=720]/best",
                 "--write-info-json", "-o", out, url], timeout=600, cwd=folder)
        log = (p.stdout or "") + (p.stderr or "")
        if p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
            return {"status": "DOWNLOADED", "file": os.path.basename(out), "errors": errors}
        # flaky Pornhub: a failed run sometimes still leaves a complete file
        if os.path.exists(out) and os.path.getsize(out) > 10_000_000:
            probe = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "csv=p=0", out], timeout=60, cwd=folder)
            if probe.stdout.strip():
                return {"status": "DOWNLOADED", "file": os.path.basename(out),
                        "errors": errors + [{"attempt": attempt, "note": "yt-dlp rc!=0 but file probes OK"}]}
        errors.append({"attempt": attempt, "error": log.strip()[-600:]})
    return {"status": "FAILED", "file": None, "errors": errors}

def source_contact_sheet(num, folder, src, duration_s):
    """9 frames across the full source -> contact sheet for excerpt choice."""
    os.makedirs(folder, exist_ok=True)
    d = os.path.join(folder, "source_frames")
    os.makedirs(d, exist_ok=True)
    fracs = [0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.90]
    paths = []
    for k, fr in enumerate(fracs):
        t = fr * duration_s
        dst = os.path.join(d, f"src_{k}_{int(t)}s.jpg")
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(round(t, 1)), "-i", src,
             "-vframes", "1", dst], timeout=120, cwd=folder)
        if os.path.exists(dst):
            paths.append(dst)
    try:
        from PIL import Image
        imgs = []
        for dst in paths:
            im = Image.open(dst).convert("RGB")
            im.thumbnail((320, 320))
            imgs.append(im)
        if imgs:
            cols = 3
            rows_n = (len(imgs) + cols - 1) // cols
            W = max(im.width for im in imgs) * cols
            H = max(im.height for im in imgs) * rows_n
            sheet = Image.new("RGB", (W, H), (0, 0, 0))
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % cols) * im.width, (i // cols) * im.height))
            sheet.save(os.path.join(d, "contact_sheet.jpg"), quality=85)
    except Exception as e:
        print(f"contact sheet failed video{num}: {e}", flush=True)
    return paths

def prep_tracking(num, folder, src_name, info):
    """Decide tracking source: whole clip if <=150 s, else 60 s excerpt at 20%.
    Returns (tracking_src, excerpt or None). Excerpt choice is provisional —
    reviewer may move the window after the source contact-sheet review."""
    src = os.path.join(folder, src_name)
    dur = info["duration_s"] or 0
    if dur and dur > 150:
        start = round(dur * 0.20, 1)
        ex = os.path.join(folder, f"v{num}-excerpt.mp4")
        if os.path.exists(ex):
            os.remove(ex)  # never trust a leftover from a killed encode
        # stream copy (no re-encode): fast even on a loaded VM; cut lands on
        # the keyframe at/just before the requested start — recorded as such.
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-i", src, "-t", "60",
             "-c", "copy", ex], timeout=300, cwd=folder)
        if os.path.exists(ex) and os.path.getsize(ex) > 100_000:
            ex_info = ffprobe(ex)
            if (ex_info["duration_s"] or 0) >= 50:
                return os.path.basename(ex), {"start_s": start, "dur_s": 60,
                                              "full_duration_s": dur,
                                              "note": "60 s excerpt at 20% in, keyframe-aligned stream copy; full source retained"}
    if info["codec"] != "h264":
        h264 = os.path.join(folder, f"v{num}-h264.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-c:a", "aac", h264], timeout=600, cwd=folder)
        if os.path.exists(h264):
            return os.path.basename(h264), None
    return src_name, None

def main():
    only = [int(x) for x in ARGS] if ARGS else None
    rows = load_summary()
    by_num = {r["video"]: r for r in rows}
    for num, lane, terms in LANES:
      try:
          if only and num not in only:
              continue
          if num in by_num and by_num[num].get("status") in ("DOWNLOADED", "TRACKED", "PREPPED"):
              print(f"video{num} already {by_num[num]['status']}, skipping", flush=True)
              continue
          folder = os.path.join(BASE, f"video{num}")
          os.makedirs(folder, exist_ok=True)
          print(f"=== video{num} lane={lane} ===", flush=True)
          entry = {"video": num, "lane": lane, "status": None,
                   "source_kind": "Pornhub public free video (verified-uploader library)"}
          # already-on-disk (e.g. manually verified download): reuse, never re-fetch
          existing = os.path.join(folder, f"v{num}.mp4")
          picked = None
          attempts_log = []
          if os.path.exists(existing) and os.path.getsize(existing) > 10_000_000:
              probe = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                           "-of", "csv=p=0", existing], timeout=60, cwd=folder)
              if probe.stdout.strip():
                  vk = None
                  ijson = os.path.join(folder, f"v{num}.info.json")
                  if os.path.exists(ijson):
                      try:
                          ij = json.load(open(ijson))
                          m = re.search(r"viewkey=([0-9a-f]{13})", ij.get("webpage_url", "") or "")
                          vk = m.group(1) if m else ij.get("id")
                      except Exception:
                          pass
                  if vk:
                      picked = ({"viewkey": vk, "title": "", "url": ""},
                                {"status": "DOWNLOADED", "file": os.path.basename(existing), "errors": []})
                      print(f"video{num} reusing on-disk v{num}.mp4 viewkey={vk}", flush=True)
          if not picked:
              for term in terms:
                  cands, err = search_candidates(term)
                  print(f"video{num} term={term!r} candidates={len(cands)}", flush=True)
                  for c in cands:
                      hits = dup_check(c["viewkey"])
                      if hits:
                          attempts_log.append({"viewkey": c["viewkey"], "skipped": "duplicate", "hits": hits})
                          continue
                      dl = download_candidate(num, c["viewkey"], folder)
                      if dl["status"] == "DOWNLOADED":
                          picked = (c, dl)
                          break
                      attempts_log.append({"viewkey": c["viewkey"], "title": c["title"],
                                           "failed": dl["errors"]})
                  if picked:
                      break
                  attempts_log.append({"term": term, "search_error": err})
          if not picked:
              entry["status"] = "FAILED"
              entry["attempts"] = attempts_log
              with open(os.path.join(folder, "FAILED.md"), "w") as f:
                  f.write(f"# Video {num} — FAILED (public free route)\n\n- Lane: {lane}\n- Search terms tried: {terms}\n- No candidate downloaded via the pinned yt-dlp route. Exact errors:\n")
                  for a in attempts_log:
                      f.write(f"\n```\n{json.dumps(a, indent=2)[:1500]}\n```\n")
                  f.write("\nRemaining route: parent job (live-browser / creator-posted clip). Same yt-dlp forms not retried blindly.\n")
              rows.append(entry) if num not in by_num else rows.__setitem__(rows.index(by_num[num]), entry)
              save_summary(rows)
              print(f"video{num} FAILED lane={lane}", flush=True)
              continue
          c, dl = picked
          src_name = dl["file"]
          src = os.path.join(folder, src_name)
          info = ffprobe(src)
          entry["viewkey"] = c["viewkey"]
          entry["canonical_url"] = f"https://www.pornhub.com/view_video.php?viewkey={c['viewkey']}"
          entry["mp4"] = src_name
          entry["size_bytes"] = info["size_bytes"] or os.path.getsize(src)
          entry["sha256"] = sha256(src)
          entry.update({k: info[k] for k in ("codec", "width", "height", "fps", "duration_s", "nominal_frames")})
          entry["download_attempts"] = attempts_log
          # info.json (yt-dlp metadata) — provenance on disk only
          ijson = os.path.join(folder, f"v{num}.info.json")
          if os.path.exists(ijson):
              try:
                  ij = json.load(open(ijson))
                  entry["uploader"] = ij.get("uploader")
                  entry["upload_date"] = ij.get("upload_date")
              except Exception:
                  pass
          # source contact sheet for excerpt choice
          entry["source_frames"] = source_contact_sheet(num, folder, src, info["duration_s"] or 0)
          tracking_src, excerpt = prep_tracking(num, folder, src_name, info)
          entry["tracking_source"] = tracking_src
          entry["excerpt"] = excerpt
          entry["h264_copy"] = tracking_src if tracking_src not in (src_name,) else None
          # tracker assets + track script
          for fn, srcf in [("pose_landmarker.task", os.path.join(BASE, "pose_landmarker.task")),
                           ("face_landmarker.task", os.path.join(BASE, "video211", "face_landmarker.task")),
                           ("hand_landmarker.task", os.path.join(BASE, "video211", "hand_landmarker.task")),
                           ("selfie_segmenter.tflite", os.path.join(BASE, "video211", "selfie_segmenter.tflite"))]:
              dst = os.path.join(folder, fn)
              if not os.path.exists(dst):
                  shutil.copyfile(srcf, dst)
          tpl = open(os.path.join(BASE, "video211", "track211.py")).read()
          tpl = tpl.replace("Video 211", f"Video {num}").replace("v211-h264.mp4", tracking_src)
          with open(os.path.join(folder, f"track{num}.py"), "w") as f:
              f.write(tpl)
          entry["status"] = "PREPPED"
          if num in by_num:
              rows[rows.index(by_num[num])] = entry
          else:
              rows.append(entry)
          save_summary(rows)
          print(f"video{num} PREPPED src={src_name} {info['duration_s']}s tracking={tracking_src} excerpt={excerpt}", flush=True)
      except Exception as e:
        import traceback
        print(f"video{num} ERROR: {e}", flush=True)
        traceback.print_exc()
        rows2 = load_summary()
        byn = {r["video"]: r for r in rows2}
        err_entry = {"video": num, "lane": lane, "status": "ERROR", "error": str(e)[:1000]}
        if num in byn:
            rows2[rows2.index(byn[num])] = err_entry
        else:
            rows2.append(err_entry)
        save_summary(rows2)
    print("SOURCING DONE", flush=True)

if __name__ == "__main__":
    main()
