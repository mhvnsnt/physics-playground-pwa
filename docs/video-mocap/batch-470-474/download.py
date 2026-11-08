#!/usr/bin/env python3
"""Download batch 470-474: pinned yt-dlp route, share -> canonical reel -> m.facebook.
Writes per-video download results JSON + FAILED.md / INDEX-UPDATE.md for failures.
Usage: python3 download.py [num ...]  (default: all five new numbers)
"""
import json, os, re, subprocess, sys

BASE = "/home/hatch/workspace/video-mocap"
LINKS = {
    470: "https://www.facebook.com/share/v/19vbvkSkCj/",
    471: "https://www.facebook.com/share/v/1FSxqyQKdS/",
    472: "https://www.facebook.com/share/r/1J29TsB1Ws/",
    473: "https://www.facebook.com/share/r/1FoAgXton2/",
    474: "https://www.facebook.com/share/r/1CD5wEx7ae/",
}
# link 5 (1E1HV3tG4k) is a re-send of video 469 - duplicate, no download.

def run(cmd, timeout=300):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as e:
        return -1, (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "") + (e.stderr or "")

def probe(url):
    """Return (ok, info_dict_or_None, raw). -j gives JSON metadata."""
    rc, out = run(["python3", "-m", "yt_dlp", "--no-check-certificates", "-j", "--no-playlist", url])
    if rc != 0:
        return False, None, out
    try:
        info = json.loads(out.strip().splitlines()[-1])
        return True, info, out
    except Exception:
        return False, None, out

def extract_reel_id(text):
    m = re.search(r"\[facebook\]\s*(\d+)", text)
    return m.group(1) if m else None

def main():
    nums = [int(a) for a in sys.argv[1:]] or [470, 471, 472, 473, 474]
    results = {}
    for num in nums:
        folder = os.path.join(BASE, f"video{num}")
        os.makedirs(folder, exist_ok=True)
        share = LINKS[num]
        out_mp4 = os.path.join(folder, f"v{num}.mp4")
        rec = {"video": num, "share_url": share, "status": None, "reel_id": None,
               "owner": None, "caption": None, "canonical_url": None, "file": None,
               "error": None, "attempts": []}
        # form 1: share link probe
        ok, info, raw = probe(share)
        rec["attempts"].append({"form": "share", "ok": ok, "err": (raw.strip().splitlines()[-1][:200] if raw.strip() else "")})
        reel = None
        if ok and info:
            reel = str(info.get("id"))
        else:
            reel = extract_reel_id(raw)
        if reel:
            rec["reel_id"] = reel
            rec["canonical_url"] = f"https://www.facebook.com/reel/{reel}/"
        if ok and info:
            rec["owner"] = info.get("uploader") or info.get("uploader_id")
            rec["caption"] = (info.get("description") or "")[:500]
            # download best (<=1080p preferred, but take best available)
            rc, dl = run(["python3", "-m", "yt_dlp", "--no-check-certificates", "-f",
                          "bv*[height<=1080]+ba/b[height<=1080]/b", "-o", out_mp4, share], timeout=600)
            rec["attempts"].append({"form": "download-share", "ok": rc == 0 and os.path.exists(out_mp4),
                                    "err": dl.strip().splitlines()[-1] if dl.strip() else ""})
            if rc == 0 and os.path.exists(out_mp4):
                rec["status"] = "DOWNLOADED"
            else:
                rec["status"] = "FAILED"
                rec["error"] = "download failed after probe ok: " + rec["attempts"][-1]["err"]
        else:
            # form 2: canonical reel
            tried = []
            if reel:
                for label, url in (("reel", rec["canonical_url"]),
                                   ("m.facebook", f"https://m.facebook.com/watch/?v={reel}"),
                                   ("watch", f"https://www.facebook.com/watch/?v={reel}")):
                    ok2, info2, raw2 = probe(url)
                    tried.append({"form": label, "ok": ok2, "err": (raw2.strip().splitlines()[-1][:200] if raw2.strip() else "")})
                    if ok2 and info2:
                        rec["owner"] = info2.get("uploader") or info2.get("uploader_id")
                        rec["caption"] = (info2.get("description") or "")[:500]
                        rc, dl = run(["python3", "-m", "yt_dlp", "--no-check-certificates", "-f",
                                      "bv*[height<=1080]+ba/b[height<=1080]/b", "-o", out_mp4, url], timeout=600)
                        tried.append({"form": f"download-{label}", "ok": rc == 0 and os.path.exists(out_mp4),
                                        "err": (dl.strip().splitlines()[-1][:200] if dl.strip() else "")})
                        if rc == 0 and os.path.exists(out_mp4):
                            rec["status"] = "DOWNLOADED"
                        else:
                            rec["status"] = "FAILED"
                            rec["error"] = "download failed after probe ok"
                        break
                rec["attempts"].extend(tried)
                if rec["status"] is None:
                    rec["status"] = "FAILED"
                    rec["error"] = "Cannot parse data on share + canonical reel + m.facebook + watch forms (yt-dlp 2026.10.26, --no-check-certificates)"
            else:
                rec["status"] = "FAILED"
                rec["error"] = "Cannot parse data on share form; no reel ID recoverable from error output"
        if rec["status"] == "DOWNLOADED":
            rec["file"] = f"v{num}.mp4"
            import hashlib
            h = hashlib.sha256()
            with open(out_mp4, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            rec["sha256"] = h.hexdigest()
            rec["size"] = os.path.getsize(out_mp4)
        else:
            with open(os.path.join(folder, "FAILED.md"), "w") as f:
                f.write(f"# Video {num} — FAILED\n\n- Share (verbatim): {share}\n")
                if rec["reel_id"]:
                    f.write(f"- Reel ID: {rec['reel_id']}\n- Canonical: {rec['canonical_url']}\n")
                f.write(f"- Error: {rec['error']}\n")
                f.write("- Recovery owed: FDown via live browser (Jay's ordered route — his own downloader link https://share.google/nEo1YAwWa14GOIQRg resolves to fdown.net, verified 2026-11-05 ~16:51) or Jay upload.\n")
                f.write("- No private-video tool without Jay's explicit say-so for that route.\n")
        results[num] = rec
        print(json.dumps(rec, indent=2), flush=True)
    json.dump(results, open(os.path.join(BASE, "batch-470-474", "download_results.json"), "w"), indent=2)

if __name__ == "__main__":
    main()
