#!/usr/bin/env python3
"""Step-1 ranking build (this task's spec; staged only, read-only on video-mocap).

SCORE = mean(pose%, face%, hands%), detected column only, CSV primary.
FACE-SPECIALISTS: folders whose own REPORT says framing is head-and-shoulders /
face-only / extreme close-up (body below chest not in frame) and/or that pose
rows are close-up extrapolation, NOT usable body data. Excluded from the 100.
CREATOR CAP: at most 4 per KNOWN creator; 'unknown' is uncapped (no creator on
file to cap) - stated as a limitation in the MD.
DUPLICATE REEL: one folder per canonical reel in the 100 (higher score kept),
other folder listed as duplicate-dropped, backfilled. Raw pool ranks shown so
either list can be reconstructed.
Tie-break: score desc, total frames desc, folder name asc.
NOTE: sibling files TOP100.md / TOP100.json / build_top100.py in this same
directory are a DIFFERENT ranking (gap bonus, sampled loose clips ranked,
pose<0.20 face-only rule). This build follows this task's spec exactly and
does not overwrite those files.
"""
import csv, json, os, re, subprocess, glob

BASE = os.path.expanduser("~/workspace/video-mocap")
WORK = os.path.expanduser("~/workspace/top100-work")

SPECIALISTS = {
    "video143": "REPORT: extreme close-up, head and shoulders filling the frame; face-expression clip, not a body clip.",
    "video147": "REPORT: head-and-shoulders selfie close-up; 'not a body clip' phrasing on disk.",
    "video149": "REPORT: head-and-shoulders selfie close-up; 'a face-expression / talking clip, not a body clip'.",
    "video154": "REPORT: selfie framing, head + upper torso only; 'NOT a body/pose reference'.",
    "video156": "REPORT: extreme face close-up; 'NOT a body/pose reference (no body in view)'.",
    "video157": "REPORT: head-and-shoulders close-up; 'face clip, not a body clip' phrasing on disk.",
    "video158": "REPORT: head-and-shoulders close-up; 'not a body clip' phrasing on disk.",
    "video162": "REPORT: extreme face-only close-up throughout; 'the body below the head is never in frame'.",
    "video168": "REPORT: head-and-shoulders selfie close-up; 'not a body clip' phrasing on disk.",
    "video170": "REPORT: cropped close-up; below-shoulder landmarks are extrapolations, not measurements; hands out of frame.",
    "video211": "REPORT: car head-and-shoulders selfie; 'no body below' phrasing on disk.",
    "video213": "REPORT: head-and-shoulders selfie; 'no body below the chest in frame'.",
    "video214": "REPORT: EXTREME face close-up filling the whole frame (face track 0/334: pink chin/jaw mask occludes the lower face).",
    "video215": "REPORT: head-and-shoulders selfie; 'no body below' phrasing on disk.",
    "video216": "REPORT: head-and-shoulders selfie; 'no body below the chest in frame'.",
    "video328": "REPORT label: FACE-ONLY + CLOSE-CROP; 'pose rows below the head are close-up extrapolation'.",
    "video330": "REPORT: extreme face-only close-up selfie; 'pose rows are close-up extrapolation, not usable body data'.",
    "video332": "REPORT: reclined face selfie; 'pose rows are close-up extrapolation, NOT usable body data'.",
    "video361": "REPORT: head-and-shoulders selfie; 'Body below chest NOT in frame'.",
    "video364": "REPORT: head-and-shoulders indoors (pizza-dog eating; oral bite/chew). Shares reel ID 1410348454540184 with video378 on disk (counts differ) - verify in Step 2.",
    "video373": "REPORT: face close-up talking; 'Hands OUT OF FRAME (0/538). Body NOT in frame'. Duplicate folder video387 holds the same reel.",
    "video378": "REPORT: head-and-shoulders selfie; hip landmarks EXTRAPOLATED in this crop; body below shoulders NOT MEASURABLE. Shares reel ID 1410348454540184 with video364 on disk (counts differ) - verify in Step 2.",
    "video387": "Duplicate folder of video373 (same canonical reel 1557688869716926, identical counts); listed here as the duplicate, primary is video373.",
}


def ffprobe_duration(folder):
    cands = sorted(glob.glob(os.path.join(folder, "*-h264.mp4"))) or \
        sorted(glob.glob(os.path.join(folder, "v*.mp4"))) or \
        sorted(glob.glob(os.path.join(folder, "*.mp4")))
    for mp4 in cands:
        try:
            out = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", mp4],
                capture_output=True, text=True, timeout=30).stdout.strip()
            if out:
                return round(float(out), 2), f"ffprobe:{os.path.basename(mp4)}"
        except Exception:
            continue
    return None, ""


def clean_text(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def why_line(r):
    mn = min(float(r["pose_pct"]), float(r["face_pct"]), float(r["hands_pct"]))
    frames = int(r["total_frames"])
    if mn >= 95:
        tier = "Near-perfect on all three tracks"
    elif mn >= 85:
        tier = "Strong all-round"
    elif mn >= 70:
        tier = "Good all-round"
    elif mn >= 50:
        tier = "Mid all-round, weakest track still over half"
    else:
        tier = "All-round by mean, but one track is thin - check before retarget"
    length = "short" if frames < 200 else "long" if frames >= 1000 else "mid-length"
    content = clean_text(r["content"])[:110]
    return f"{tier} (weakest {mn:.1f}%) over {frames} {length} frames. {content}"


def main():
    rows = list(csv.DictReader(open(os.path.join(WORK, "scan_all.csv"))))
    by_unit = {r["unit"]: r for r in rows}
    scored = [r for r in rows if r["score"] != ""]
    for r in scored:
        r["score_f"] = float(r["score"])
        for k in ("pose_pct", "face_pct", "hands_pct"):
            r[k + "_f"] = float(r[k])
        r["frames_i"] = int(r["total_frames"])

    pool = [r for r in scored if r["unit"] not in SPECIALISTS]
    pool.sort(key=lambda r: (-r["score_f"], -r["frames_i"], r["unit"]))
    for i, r in enumerate(pool, 1):
        r["raw_rank"] = i

    taken, capped_out, dup_dropped = [], [], []
    creator_counts = {}
    seen_reels = {}
    for r in pool:
        if len(taken) >= 100:
            break
        creator = r["creator"]
        if creator != "unknown" and creator_counts.get(creator, 0) >= 4:
            capped_out.append(r)
            continue
        reel = r["reel_id"]
        if reel and reel in seen_reels:
            dup_dropped.append((r, seen_reels[reel]))
            continue
        taken.append(r)
        if creator != "unknown":
            creator_counts[creator] = creator_counts.get(creator, 0) + 1
        if reel:
            seen_reels[reel] = r["unit"]
    assert len(taken) == 100, f"only filled {len(taken)}"

    need = [r for r in taken if not r["duration_s"]]
    spec_rows = [by_unit[u] for u in SPECIALISTS if u in by_unit and by_unit[u]["score"] != ""]
    need += [r for r in spec_rows if not r["duration_s"]]
    need += [r for r in capped_out if not r["duration_s"]]
    for r in need:
        d, src = ffprobe_duration(os.path.join(BASE, r["unit"]))
        if d is not None:
            r["duration_s"], r["duration_src"] = d, src

    def entry(r, rank):
        return {
            "rank": rank,
            "raw_rank": r.get("raw_rank"),
            "video_folder": r["unit"],
            "score": r["score_f"],
            "total_frames": r["frames_i"],
            "pose_detected": int(r["pose_det"]), "pose_total": int(r["pose_total"]),
            "pose_pct": r["pose_pct_f"],
            "face_detected": int(r["face_det"]), "face_total": int(r["face_total"]),
            "face_pct": r["face_pct_f"],
            "hands_detected": int(r["hands_det"]), "hands_total": int(r["hands_total"]),
            "hands_pct": r["hands_pct_f"],
            "creator": r["creator"],
            "duration_s": float(r["duration_s"]) if r["duration_s"] != "" else None,
            "duration_src": r["duration_src"],
            "content": clean_text(r["content"])[:170],
            "why": why_line(r),
            "reel_id": r["reel_id"] or None,
        }

    top100 = [entry(r, i) for i, r in enumerate(taken, 1)]
    # video387 is the duplicate folder of video373 (same reel, identical
    # counts): excluded from the pool, but ranked once only, under video373.
    spec_rank_rows = [r for r in spec_rows if r["unit"] != "video387"]
    spec_sorted = sorted(spec_rank_rows, key=lambda r: (-float(r["face_pct"]), -int(r["face_det"]), r["unit"]))
    spec_entries = []
    for r in spec_sorted:
        e = entry(r, None)
        e.pop("raw_rank", None)
        e["evidence"] = SPECIALISTS[r["unit"]]
        e["face_peak"] = r["face_peak"]
        spec_entries.append(e)
    spec_top15, spec_rest = spec_entries[:15], spec_entries[15:]

    unknown = []
    for r in rows:
        if r["score"] != "":
            continue
        folder = os.path.join(BASE, r["unit"])
        if os.path.exists(os.path.join(folder, "FAILED.md")):
            reason = "FAILED.md on disk; no tracking CSVs in folder"
        elif os.path.exists(os.path.join(folder, "CLAIM.txt")):
            reason = "CLAIM.txt only; claimed but not tracked (no CSVs, no REPORT)"
        else:
            reason = "No tracking CSVs in folder (no FAILED.md, no CLAIM.txt)"
        unknown.append({"video_folder": r["unit"], "reason": reason})

    loose = list(csv.DictReader(open(os.path.join(WORK, "scan_loose.csv"))))

    import collections
    creator_counts_final = collections.Counter(e["creator"] for e in top100)
    capped_creators = {c: n for c, n in creator_counts_final.items() if c != "unknown" and n >= 4}

    out = {
        "generated": "Top-100 Step 1 ranking, staged only (nothing pushed, downloaded or re-tracked).",
        "method": "score = mean(pose%, face%, hands%) from detected column only; cap 4 per known creator; face-only close-ups excluded to specialists; one folder per canonical reel.",
        "counts": {
            "folder_units_scanned": len(rows),
            "loose_top_level_stems_scanned": len(loose),
            "units_scanned_total": len(rows) + len(loose),
            "scored_folders": len(scored),
            "face_specialist_folders_excluded": len([r for r in scored if r["unit"] in SPECIALISTS]),
            "all_round_pool": len(pool),
            "top100": len(top100),
            "unknown_folders": len(unknown),
            "loose_partial": len(loose),
        },
        "creator_counts_top100": dict(sorted(creator_counts_final.items(), key=lambda kv: -kv[1])),
        "creators_at_cap": capped_creators,
        "top100": top100,
        "face_specialists_top15": spec_top15,
        "face_specialists_rest": spec_rest,
        "capped_out_during_fill": [
            {"video_folder": r["unit"], "raw_rank": r["raw_rank"], "score": r["score_f"],
             "creator": r["creator"], "total_frames": r["frames_i"]} for r in capped_out],
        "duplicate_reel_dropped_during_fill": [
            {"video_folder": r["unit"], "raw_rank": r["raw_rank"], "score": r["score_f"],
             "reel_id": r["reel_id"], "kept_folder": kept} for r, kept in dup_dropped],
        "unknown_folders": unknown,
        "loose_partial": loose,
    }
    with open(os.path.join(WORK, "top100.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"top100={len(top100)} pool={len(pool)} capped_out={len(capped_out)} dup_dropped={len(dup_dropped)}")
    print("creators at cap:", capped_creators)
    print("top100 creator counts:", dict(creator_counts_final.most_common(12)))
    print("cutoff rank100:", top100[-1]["video_folder"], top100[-1]["score"],
          "| rank1:", top100[0]["video_folder"], top100[0]["score"])
    print("capped_out:", [(r['unit'], r['raw_rank'], r['score_f'], r['creator']) for r in capped_out])
    print("dup_dropped:", [(r['unit'], kept) for r, kept in dup_dropped])
    print("spec order:", [(e['video_folder'], e['face_pct']) for e in spec_entries])
    return out


if __name__ == "__main__":
    main()
