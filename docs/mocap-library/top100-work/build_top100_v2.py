"""Build TOP100-v2.md + TOP100-v2.json from ranked-v2.json (v2 run, 2026-11-05).

Same shape as v1 build_top100.py, new files only. Header counts are
computed at runtime from the live index + scan CSV, never pasted.
Source-mix note: Pornhub/XVideos entries are mostly 20-60 s excerpts /
segments, labelled as such in the table; a segment's coverage is NOT
claimed comparable to a full clip without saying so.
"""
import csv, json
from collections import Counter
from pathlib import Path

BASE = Path.home() / "workspace"
IDX = json.load(open(BASE / "mocap-library" / "MASTER-INDEX.json"))
VS = IDX["videos"]
N_ENT = len(VS)
N_TR = sum(1 for v in VS if v.get("status") == "TRACKED")
N_FA = sum(1 for v in VS if v.get("status") == "FAILED")
IDX_BY_VIDEO = {v["video"]: v for v in VS}

rk = json.load(open(BASE / "top100-work" / "ranked-v2.json"))
top = rk["top100"]
face_strong = rk["face_strong_top20"]
scan = {r["video"]: r for r in csv.DictReader(open(BASE / "top100-work" / "scan_coverage-v2.csv"))}
# source breakdown of the scan (per-video source tags)
SRC_COUNTS = Counter(r["source"] for r in scan.values())
COMPLETE = sum(1 for r in scan.values()
               if r["pose_rate"] not in (None, "") and r["face_rate"] not in (None, "")
               and r["hands_rate"] not in (None, ""))
UNVER = [r["video"] for r in scan.values() if r["source"].startswith("UNVERIFIED")]
INDEX_ONLY = [r["video"] for r in scan.values() if "index fallback" in r["source"] and "motion-notes" not in r["source"] and "CSV" not in r["source"] and "face-mocap" not in r["source"]]

# v1 comparison
v1 = json.load(open(BASE / "top100-work" / "TOP100.json"))
v1_top = v1["top100"]
V1_RANK = {str(r["video"]): r["rank"] for r in v1_top}
V1_SCORE = {str(r["video"]): r["score"] for r in v1_top}

# excerpt / segment videos in the v2 top 100 (Pornhub + XVideos entries)
EXCERPT_VIDEOS = {397, 399, 400, 401, 407, 408, 409, 428, 429, 431, 432, 433, 434, 435,
                  436, 437, 438, 439, 440, 441, 442, 443, 444, 445}
PLATFORM = {}
for v in VS:
    if v.get("source_platform"):
        PLATFORM[v["video"]] = v["source_platform"]

def platform_tag(n):
    p = PLATFORM.get(int(n))
    if p == "pornhub":
        return "PH excerpt"
    if p == "xvideos":
        return "XV segment"
    return ""

def angles_md(a):
    return " | ".join([
        f"pose: {a['pose']}", f"face: {a['face']}", f"eyes: {a['eyes']}",
        f"lips: {a['lips']}", f"hands: {a['hands']}",
        f"body: {a['body_params']}", f"silhouette: {a['silhouette']}",
        f"rhythm: {a['rhythm']}", f"jiggle: {a['jiggle_proxy']}",
        f"segments: {a['segments']}"])

def move_note(r):
    vid = str(r["video"])
    if vid in V1_RANK:
        d = V1_RANK[vid] - r["rank"]  # positive = moved up
        return f"v1 rank {V1_RANK[vid]} (score {V1_SCORE[vid]:.3f}) → v2 rank {r['rank']}, {'up' if d > 0 else 'down' if d < 0 else 'same'} {abs(d)}" if d != 0 else f"v1 rank {V1_RANK[vid]} (score {V1_SCORE[vid]:.3f}) → v2 rank {r['rank']}, unchanged"
    return "NEW in v2 top 100 (not in v1 top 100)"

lines = []
lines.append("# Top 100 all-round mocap clips — v2 ranking (re-run on the live index)")
lines.append("")
lines.append("**Method (standing, Jay 2026-11-04 ~23:21, unchanged in v2 except where noted):** see [METHOD-v2.md](METHOD-v2.md). "
             "Score = mean(pose, face, hands detected rates, measured from CSVs) + gap bonus "
             "(+0.02 per distinct rare/authorable catalog entry covered, max +0.06). "
             "Cap 4 per recorded creator (8 for owner-unrecorded, flagged). "
             "Face-only clips (pose < 0.20 and face >= 0.50) go to a specialists list — "
             "that list is EMPTY in this library (see the note below). "
             "A face-strong list (face >= 0.90) is given instead, labelled as face-strong, not face-only.")
lines.append("")
lines.append(f"**Library at ranking time (v2):** MASTER-INDEX.json, **{N_ENT} entries — {N_TR} tracked, {N_FA} failed** "
             f"(recomputed from the JSON at run time; v1 ranked on 376 entries — 241 tracked, 135 failed). "
             f"**Scanned:** all {N_TR} tracked entries from disk; {COMPLETE} with all three rates measured; "
             f"{len(UNVER)} unverified; index-fallback-only (no disk source): {INDEX_ONLY if INDEX_ONLY else 'none'}. "
             f"Scan source breakdown: {dict(SRC_COUNTS)}. "
             f"**Top 100 creators:** {len(set((r['owner'] or '').strip() or '(owner unrecorded)' for r in top))} recorded owners. "
             f"**Excluded by the cap:** {rk.get('excluded_by_cap')} — all still ranked, just capped out of the top 100; see ranked-v2.json for their uncapped scores.")
lines.append("")
lines.append("**Source mix (v2 scope change):** the index now also covers Pornhub and XVideos public-free entries "
             "(Acts-25 lanes, Stars-v2 — 32 entries appended in the 376+ reconciliation, covering 31 distinct source videos; "
             "407 and 433 are two track runs of ONE file, so 433 is ranked and 407 is excluded from the pool — see METHOD-v2.md). "
             "Those clips are mostly **excerpts / segments (20–60 s windows), NOT full clips** — they are labelled "
             "`PH excerpt` / `XV segment` in the table below, and a 20 s segment's coverage is NOT treated as comparable "
             "to a full clip without saying so. Short perfect clips rank high on coverage alone — frame count is shown beside every score.")
lines.append("")
lines.append("**Duplicate rule (v2):** video 386 is a duplicate-numbered folder (same reel as 372) and folders 376–389 are a second "
             "numbering of the same 15 links as 361–375 — none of them appear as separate ranked videos. The canonical 372 entry is ranked, never 386.")
lines.append("")
lines.append("**Standing limits (never softened):** rates are MediaPipe 2D detection rates, not 3D capture; widths are pixel/normalised estimates, "
             "never tape measurements; jiggle values are mask-width proxies, never tissue movement; tongue is visible-only, never tracked "
             "(no tongue column); not-visible is recorded as not-visible. Rhythm is NOT computed in this pass.")
lines.append("")
lines.append("## Top 15 in detail (v2 — NO pick made here; the retarget pick is Jay's)")
lines.append("")
lines.append("Per-clip: v1 rank shown for movement. Retarget notes say Adri first / original Kiriko fit + blockers, per the standing method; "
             "they are notes, not a pick.")
lines.append("")
for r in top[:15]:
    tag = platform_tag(r["video"])
    tag_s = f" [{tag}]" if tag else ""
    lines.append(f"### {r['rank']}. Video {r['video']}{tag_s} — score {r['score']:.3f} (mean {r['mean']:.3f}, gap +{r['gap_bonus']:.2f})")
    lines.append(f"- Creator (as recorded): {r['owner'] or '(owner unrecorded)'} | Frames: {r['frames']} | "
                 f"pose {r['pose_rate']} | face {r['face_rate']} | hands {r['hands_rate']} | "
                 f"motion: {(r['motion_label'] or r['motion_type'] or '—')[:120]}")
    lines.append(f"- v1 movement: {move_note(r)}")
    lines.append(f"- Catalog covered: {'; '.join(r['catalog']) if r['catalog'] else 'none of the mapped entries'}")
    lines.append(f"- Retarget: {r['retarget']}")
    lines.append(f"- Angles: {angles_md(r['angles'])}")
    lines.append("")
lines.append("## Top 100 — full list (v2)")
lines.append("")
lines.append("| Rank | Video | Score | Mean | Pose | Face | Hands | Frames | Source | Creator (as recorded) | Motion |")
lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
for r in top:
    tag = platform_tag(r["video"])
    lines.append(f"| {r['rank']} | {r['video']} | {r['score']:.3f} | {r['mean']:.3f} | {r['pose_rate']} | {r['face_rate']} | {r['hands_rate']} | {r['frames']} | {tag or 'FB full'} | {(r['owner'] or '(owner unrecorded)')} | {(r['motion_label'] or r['motion_type'] or '—')[:60]} |")
lines.append("")
lines.append("## Per-clip detail, ranks 16–100")
lines.append("")
for r in top[15:]:
    tag = platform_tag(r["video"])
    tag_s = f" [{tag}]" if tag else ""
    lines.append(f"### {r['rank']}. Video {r['video']}{tag_s} — score {r['score']:.3f} (mean {r['mean']:.3f}, gap +{r['gap_bonus']:.2f})")
    lines.append(f"- Creator (as recorded): {r['owner'] or '(owner unrecorded)'} | Frames: {r['frames']} | "
                 f"pose {r['pose_rate']} | face {r['face_rate']} | hands {r['hands_rate']} | "
                 f"motion: {(r['motion_label'] or r['motion_type'] or '—')[:120]}")
    lines.append(f"- v1 movement: {move_note(r)}")
    lines.append(f"- Catalog covered: {'; '.join(r['catalog']) if r['catalog'] else 'none of the mapped entries'}")
    lines.append(f"- Retarget: {r['retarget']}")
    lines.append(f"- Angles: {angles_md(r['angles'])}")
    lines.append("")
lines.append("## Face-strong list (face rate >= 0.90, top 20) — specialists reference, NOT face-only")
lines.append("")
lines.append("Strict face-only (pose < 0.20 and face >= 0.50) is empty in this library — see the note at the top. "
             "This list is face-strong clips, ranked by face rate then mean. Use them for face work; "
             "their body layer is whatever their pose rate says, never more.")
lines.append("")
lines.append("| # | Video | Face | Pose | Hands | Mean | Source | Creator (as recorded) |")
lines.append("|---|---|---|---|---|---|---|---|")
for i, r in enumerate(face_strong, 1):
    tag = platform_tag(r["video"])
    lines.append(f"| {i} | {r['video']} | {r['face_rate']} | {r['pose_rate']} | {r['hands_rate']} | {(float(r['pose_rate']) + float(r['face_rate']) + float(r['hands_rate'])) / 3:.3f} | {tag or 'FB full'} | {(r['owner'] or '(owner unrecorded)')} |")
lines.append("")
lines.append("## Biggest catalog gaps the top 100 still does not fill")
lines.append("")
lines.append("From the faces catalog (CATALOG.md) and acts catalog (ACTS-CATALOG.md), measured 2026-11-04, re-checked against the v2 top 100:")
lines.append("")
lines.append("- **Dead channels — no clip in the library can fill these by tracking:** cheek suck (F1), "
             "cheek puff (F2), cheek raise (F17 / G5), nose wrinkle (F16), straw suck (O6). "
             "cheekPuff / noseSneer / cheekSquint read 0.0 in every video checked. These need authored "
             "controls or a new capture method, not more of the same clips.")
lines.append("- **Visible-only, never tracked:** tongue in any form (F8/F9, G9/G10/G11, O8). Best visible "
             "references in the top 100: 213, 332, 168, 162, 143, 147, 158 — tongue is reference only in all of them.")
lines.append("- **Rare single-source tracked entries:** brow lower (F15/G15 — 168/157 only), frown (F20 — 157 only), "
             "lip suck (F5/G8 — 151 only), eye wide (F13 — 162 only). The top 100 covers each of these through "
             "exactly one clip; losing that clip loses the entry.")
lines.append("- **Authorable, no isolated segment:** lip bite (F10/G7), gaze to the side/down/crossed (G1/G2/G3), "
             "half-lidded/dazed hold (C5/G4), brow relaxed/slack (G16), head tilt back (B2/S5), "
             "pleasure-build / peak+decay / teasing / dazed-after combos (K1–K4). No top-100 clip isolates one.")
lines.append("- **Two-person entries (P1–P5) — all OWED:** group clips exist in the library (e.g. 4, 145, 146, 183) "
             "but the tracker follows the lead subject only, so no two-person timing exists. Retargeting a group "
             "clip gives one person's motion, never a pair.")
lines.append("- **Solo acts (S1–S3) and breathing rhythm (S6) — OWED as dedicated clips.** No top-100 clip is a "
             "dedicated solo-act or breathing-rhythm source. The Acts-25 / Stars-v2 excerpt lanes (PH/XV) are the "
             "nearest material, but they are 20–60 s windows, not dedicated full-clip sources, and several lanes "
             "still have no tracked entry at all (see the failed entries 392–396, 430).")
lines.append("- **Kneeling + face pairing and arching + face pairing — OWED as pairings.** Body and face exist "
             "separately (kneeling 169/142 body-only, face 0; arching 135), never together in one clip in this audit.")
lines.append("")
lines.append("## Sources and reproducibility")
lines.append("")
lines.append(f"- MASTER-INDEX.json ({N_ENT} entries, {N_TR} tracked, {N_FA} failed), scan_coverage-v2.csv (per-video measured "
             f"rates + source tag), ranked-v2.json (same ranking, machine-readable), scan_coverage_v2.py, rank_videos_v2.py, "
             f"angles_v2.py, build_top100_v2.py — all in ~/workspace/top100-work/.")
lines.append("- Score formula and cap are in METHOD.md / METHOD-v2.md. Re-running the v2 scripts on the same index and the "
             "same video folders reproduces this ranking; if the index changes, re-run before quoting ranks. Nothing in this "
             "job was pushed anywhere; staged only.")

Path(BASE / "top100-work" / "TOP100-v2.md").write_text("\n".join(lines))
out = {"top100": top, "face_strong_top20": face_strong,
       "face_only_specialists": rk.get("specialists", []),
       "dup_file_excluded": rk.get("dup_file_excluded"),
       "dup_file_note": rk.get("dup_file_note"),
       "method": rk["method"],
       "library": {"entries": N_ENT, "tracked": N_TR, "failed": N_FA},
       "scan_sources": {k: v for k, v in SRC_COUNTS.items()},
       "scan_complete_all_three_rates": COMPLETE,
       "scan_unverified": UNVER,
       "scan_index_fallback_only": INDEX_ONLY,
       "excluded_by_cap": rk.get("excluded_by_cap"),
       "gaps": ["F1 cheek suck", "F2 cheek puff", "F17 cheek raise", "F16 nose wrinkle", "O6 straw suck",
                "F8/F9 tongue (visible only)", "F10 lip bite", "G1/G2/G3 gaze", "C5/G4 half-lid",
                "B2 head tilt back", "K1-K4 combos", "P1-P5 two-person", "S1-S3 solo acts", "S6 breathing rhythm"]}
json.dump(out, open(BASE / "top100-work" / "TOP100-v2.json", "w"), indent=1, default=str)
print("wrote TOP100-v2.md + TOP100-v2.json")
print("top100 count:", len(top), "face_strong:", len(face_strong))
print("v1->v2 top15:", [(r["video"], r["rank"]) for r in top[:15]])
