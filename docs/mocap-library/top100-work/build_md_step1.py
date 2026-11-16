#!/usr/bin/env python3
"""Render TOP100-RANKING.md from top100.json + scan CSVs (Step 1, staged)."""
import csv, json, os
from datetime import datetime

WORK = os.path.expanduser("~/workspace/top100-work")
j = json.load(open(os.path.join(WORK, "top100.json")))
loose = list(csv.DictReader(open(os.path.join(WORK, "scan_loose.csv"))))
scan = {r["unit"]: r for r in csv.DictReader(open(os.path.join(WORK, "scan_all.csv")))}
top = j["top100"]
spec15 = j["face_specialists_top15"]
spec_rest = j["face_specialists_rest"]
c = j["counts"]
now = "2026-11-04 ~23:39 CST (scan run 2026-11-05 05:30 UTC; folders video392-396 appeared during the scan as CLAIM-only)"

L = []


def dur(e):
    return f"{e['duration_s']:.2f}" if e.get("duration_s") is not None else "—"


def pct(det, tot):
    return f"{det / tot * 100:.1f}%" if tot else "—"


L.append("# TOP 100 best all-round mocap clips — measured ranking (Step 1)")
L.append("")
L.append(f"**Staged only — nothing pushed, downloaded, or re-tracked. Scanned {now}.**")
L.append("")
L.append("**Headline, read first:** the library only holds **102 eligible all-round clips** "
         "once face-only close-ups are excluded and the creator cap + duplicate-reel rule are applied, "
         "so this 'top 100' runs all the way down to a **5.3% score at rank 100**. Ranks 1–~40 are genuinely "
         "strong (score ≥ ~65%); ranks ~85–100 are thin filler (score < ~35%) that only made the list because "
         "there was nothing better to backfill with. Step 2 should weight the top of the list, not treat "
         "rank 100 as 'best'. The two fixes that would actually raise the bar are (a) re-tracking the 82 "
         "loose pose-only clips and the 145 failed/claimed folders, and (b) sourcing new clips — not "
         "re-ranking the same 170.")
L.append("")
L.append("## Counts")
L.append("")
L.append("| Universe | Count |")
L.append("|---|---:|")
L.append(f"| Folder units scanned under `~/workspace/video-mocap/` (videoNNN + masturhub-109026) | {c['folder_units_scanned']} |")
L.append(f"| Loose top-level clip stems scanned (no folder) | {c['loose_top_level_stems_scanned']} |")
L.append(f"| **Total units scanned** | **{c['units_scanned_total']}** |")
L.append(f"| Folders with all three tracks measured (pose + face mesh + hands CSVs) | {c['scored_folders']} |")
L.append(f"| Face-specialist folders excluded from the all-round pool | {c['face_specialist_folders_excluded']} |")
L.append(f"| All-round pool (scored minus specialists) | {c['all_round_pool']} |")
L.append(f"| **Top 100 (this ranking)** | **{c['top100']}** |")
L.append(f"| UNKNOWN folders (no tracking CSVs) | {c['unknown_folders']} |")
L.append(f"| Loose partial clips (pose-only, not ranked) | {c['loose_partial']} |")
L.append("")
_med = sorted(e["score"] for e in top)[50]
_workhorses = ", ".join(f"{e['video_folder']} ({e['total_frames']}f, {e['score']}%)" for e in top if e["total_frames"] >= 1000)
L.append(f"Score range in the 100: **100.0% (video301) down to 5.3% (video134)**. "
         f"Median score of the 100 is {_med:.1f}%. Long workhorses (≥1,000 frames) in the 100: {_workhorses}.")
L.append("")
L.append("## Method (exact — so anyone can reproduce this from disk)")
L.append("")
L.append("1. **Units.** Every directory matching `videoNNN` under `~/workspace/video-mocap/` (314 at scan time, "
         "video006–video396 plus video44) plus `masturhub-109026` = 315 folder units. Plus 82 loose top-level "
         "clip stems (`*_pose.csv` with no folder). No separate Anjela 'chunk folders' exist on disk — the Anjela "
         "coverage is the video038–174 folders plus the chunk/assignment JSONs, which were used only for creator "
         "cross-checks. `batch15`, `demos`, `face-mocap`, `lib`, `retarget`, `stars-v2`, `thumbs` are not clip "
         "folders and were not ranked as clips.")
L.append("2. **Counts, never row totals.** For each folder, the pose / face-mesh / hands CSVs were counted on the "
         "`detected` column only (value `1`), total = that CSV's own row count. Verified: every folder CSV uses "
         "header `frame,t,detected,...` with detected values strictly 0/1. A CSV's row total was never used as a "
         "detection count. Cross-checks against motion-notes `tracks` counts found **0 discrepancies** in the "
         "170 scored folders; INFO.txt spot-checks (video380, video386) also agree exactly.")
L.append("3. **Layouts handled.** Standard `vNNN_pose/face_mesh/hands.csv` (142 folders); bare `vpose/vface_mesh/vhands.csv` "
         "(28 folders: video211+, video361+, masturhub-109026 — these were invisible to the earlier top-15 scan, which "
         "covered only the 142 standard-format folders; e.g. video331, rank 7 here at 93.67%, is a bare-layout folder). "
         "Merged clips: video030/video033 base CSVs are the merged whole clip (q1–q4 are range parts, not separate clips); "
         "video155 base CSVs are the whole 15,256-frame clip (c1–c4b / `_ckpt` files are segment/checkpoint parts). "
         "Checkpoint (`_ckpt`) files were never counted. Motion-notes JSON counts were the fallback where a track CSV was "
         "missing — that fallback was needed **0 times** among scored folders (all 170 have all three CSVs).")
L.append("4. **Score.** `SCORE = (pose% + face% + hands%) / 3`, each % = detected frames / that track's total rows. "
         "No gap bonus, no catalog bonus, no length bonus. Tie-break: score desc, then total frames desc, then folder name asc. "
         "Short perfect clips rank high on coverage alone — frame counts are shown beside every score, per the standing method.")
L.append("5. **Creator.** Taken from the folder's motion-notes `owner`, else its REPORT.md Owner line, else a batch/chunk "
         "index entry for that video number — never guessed from a filename. Anjela tiles are credited 'Miss Anjela' from "
         "their REPORT identity lines ('Tile N, Miss Anjela Facebook Reels grid') even where the Owner line itself says "
         "'not returned'. Values like 'unknown', 'not returned', 'none returned', 'not recorded' are recorded as `unknown`. "
         "**Cap: at most 4 clips per known creator.** `unknown` is uncapped (it is not a creator — there is no one to cap); "
         "69 of the 100 are `unknown`, which is a data gap Step 2/3 should note, not a diversity win.")
L.append("6. **Face-specialists (excluded).** A clip is a face-specialist when its own REPORT says the framing is "
         "head-and-shoulders / face-only / extreme close-up (body below the chest not in frame) and/or that its pose rows "
         "are close-up extrapolation, 'NOT usable body data'. Hands% is reported as supporting evidence, not the gate — "
         "video213 scores 97.66% with hands 92.97% yet its REPORT says 'no body below the chest in frame', so it is a "
         "specialist, not an all-rounder. 23 folders excluded (22 unique clips + duplicate folder video387).")
L.append("7. **Duplicate reels.** One folder per canonical reel in the 100 (higher score kept, other listed, backfilled). "
         "8 duplicate reel groups exist among scored folders; 6 dropped out during the fill, 1 pair sits inside the "
         "specialists (373/387), 1 pair shares a reel ID inside the specialists with differing counts (364/378 — flagged "
         "for Step 2 to verify, not merged).")
L.append("8. **Duration.** From motion-notes `duration_s` first, else `download.duration_s`, else INFO.txt `duration=`, "
         "else ffprobe on the folder's mp4 (tracked copy preferred). Never from a label. All 100 in this ranking have a "
         "duration from one of those sources.")
L.append("9. **Loose clips.** The 82 loose stems have pose CSVs only at top level, tracked sampled (e.g. video001: 432 pose "
         "rows for an 863-frame / 28.77 s mp4 — every 2nd frame), and face/hands exist only as 10 fps samples in "
         "`face-mocap/` (different detected columns, different denominator). Their full-frame detected counts cannot be "
         "determined at parity with the folder clips, so per the task rule they are UNKNOWN for this ranking and are listed "
         "separately below — not ranked, not guessed, not mixed in with sampled rates.")
L.append("10. **What was NOT done.** Nothing pushed, downloaded, or re-tracked. No video watched end-to-end for this pass; "
         "content one-liners are the folders' own REPORT content lines (truncated), not new viewing. No creator was guessed "
         "from a filename. Segment splits inside a folder (e.g. video155's 18 segments) were NOT ranked as separate clips — "
         "the task's unit is the folder; segment-level ranking is Step 2 work.")
L.append("")
L.append("## Top 100")
L.append("")
L.append("Raw rank = rank in the 147-clip all-round pool before the creator cap and duplicate-reel rule. "
         "Duration source: motion-notes unless noted ffprobe (see `top100.json`, `duration_src`).")
L.append("")
L.append("| Rank | Raw | Folder | Score | Frames | Pose det/total | Face det/total | Hands det/total | Creator | Dur (s) | Why it ranked |")
L.append("|---:|---:|---|---:|---:|---|---|---|---|---:|---|")
for e in top:
    L.append(f"| {e['rank']} | {e['raw_rank']} | {e['video_folder']} | {e['score']:.2f}% | {e['total_frames']} | "
             f"{e['pose_detected']}/{e['pose_total']} ({e['pose_pct']:.1f}%) | "
             f"{e['face_detected']}/{e['face_total']} ({e['face_pct']:.1f}%) | "
             f"{e['hands_detected']}/{e['hands_total']} ({e['hands_pct']:.1f}%) | {e['creator']} | {dur(e)} | {e['why']} |")
L.append("")
# Below-the-cut identities, computed from the scan (not asserted by hand).
SPEC_UNITS = {"video143","video147","video149","video154","video156","video157","video158","video162",
              "video168","video170","video211","video213","video214","video215","video216","video328",
              "video330","video332","video361","video364","video373","video378","video387"}
_pool = sorted([r for r in scan.values() if r["score"] != "" and r["unit"] not in SPEC_UNITS],
               key=lambda r: (-float(r["score"]), -int(r["total_frames"]), r["unit"]))
_bottom = _pool[-2:]
_v155 = next((e for e in top if e["video_folder"] == "video155"), None)
L.append("Below the cut (all-round pool, not in the 100): raw ranks 146–147 — "
         + "; ".join(f"{r['unit']} (score {float(r['score']):.2f}%, {r['total_frames']} frames)" for r in _bottom)
         + " — the fill stopped at 100 before reaching them. "
           "Every other pool clip is either in the 100, capped out (below), or duplicate-dropped (below).")
L.append("")
L.append("## Face-specialists — top 15 by face coverage")
L.append("")
L.append("Excluded from the all-round 100 because their own REPORTs say the pose rows are close-up extrapolation / "
         "not usable body data. Sorted by face% desc, then face detected frames desc. Face peaks are from the folder's "
         "motion-notes (expression/peaks fields) where present on disk; '—' means no peaks field was on disk for that folder.")
L.append("")
L.append("| # | Folder | Face det/total | Face% | Pose | Hands | Frames | Creator | Face peak | Evidence |")
L.append("|---:|---|---|---:|---:|---:|---:|---|---|---|")
for i, e in enumerate(spec15, 1):
    L.append(f"| {i} | {e['video_folder']} | {e['face_detected']}/{e['face_total']} | {e['face_pct']:.1f}% | "
             f"{e['pose_pct']:.1f}% | {e['hands_pct']:.1f}% | {e['total_frames']} | {e['creator']} | "
             f"{e.get('face_peak') or '—'} | {e['evidence']} |")
L.append("")
L.append("### Face-specialists below the top-15 cut (same exclusion, lower face coverage)")
L.append("")
L.append("| Folder | Face det/total | Face% | Pose | Hands | Frames | Creator | Face peak | Evidence |")
L.append("|---|---|---:|---:|---:|---:|---|---|---|")
for e in spec_rest:
    L.append(f"| {e['video_folder']} | {e['face_detected']}/{e['face_total']} | {e['face_pct']:.1f}% | "
             f"{e['pose_pct']:.1f}% | {e['hands_pct']:.1f}% | {e['total_frames']} | {e['creator']} | "
             f"{e.get('face_peak') or '—'} | {e['evidence']} |")
L.append("")
L.append("Notes: video387 is the duplicate folder of video373 (same reel 1557688869716926, identical counts) and is not "
         "ranked separately. video364 and video378 both carry reel ID 1410348454540184 on disk but with different counts "
         "and different REPORT content — Step 2 must verify whether that ID is shared or misrecorded before treating them "
         "as one clip. video214 is a face close-up whose face track is 0/334 because a pink chin/jaw mask occludes the lower "
         "face; it is listed for completeness, not as face coverage.")
L.append("")
L.append("## Creator-diversity cap — accounting")
L.append("")
L.append(f"Final creator counts in the 100: {json.dumps(j['creator_counts_top100'])}. "
         "Only **Miss Anjela** hit the cap of 4. Kept Anjela clips: "
         + ", ".join(f"{e['video_folder']} (rank {e['rank']}, {e['score']:.2f}%)" for e in top if e['creator'] == 'Miss Anjela')
         + ". Every other known creator has ≤3 in the 100 (Daphaney Ramera 3, Mercedes Demon 2, Melissa Coleman 2, "
           "Calypsodreamsss 2, jaylapage 2, the rest 1 each). **69 of the 100 are creator `unknown`** — uncapped, because no "
           "creator is recorded on disk for them; if the coordinator wants unknown-creator clips capped too, that needs a "
           "rule decision (the sibling ranking in this same directory caps owner-unrecorded at 8 — see divergence note below).")
L.append("")
L.append("Capped out during the fill (Miss Anjela clips that would otherwise have ranked, in pool order — all 39 dropped, "
         "backfilled from the next-ranked clips):")
L.append("")
L.append("| Folder | Raw rank | Score | Frames |")
L.append("|---|---:|---:|---:|")
for r in j["capped_out_during_fill"]:
    L.append(f"| {r['video_folder']} | {r['raw_rank']} | {r['score']:.2f}% | {r['total_frames']} |")
L.append("")
L.append("## Duplicate-reel accounting")
L.append("")
L.append("8 duplicate reel groups exist among the 170 scored folders. 6 dropped out during the fill (kept folder shown):")
L.append("")
L.append("| Dropped folder | Raw rank | Score | Reel | Kept folder |")
L.append("|---|---:|---:|---|---|")
for r in j["duplicate_reel_dropped_during_fill"]:
    L.append(f"| {r['video_folder']} | {r['raw_rank']} | {r['score']:.2f}% | {r['reel_id']} | {r['kept_folder']} |")
L.append("")
L.append("Remaining 2 groups did not affect the all-round fill: video373/video387 (same reel, both face-specialists — "
         "373 kept as the specialist primary, 387 listed as its duplicate) and video364/video378 (shared reel ID "
         "1410348454540184 on disk with differing counts/content — both face-specialists, flagged for Step 2 verification).")
L.append("")
L.append("## UNKNOWN / excluded folders (145)")
L.append("")
L.append("No tracking CSVs in the folder, so no detected counts can be determined. Not guessed, not ranked.")
L.append("")
failed = [u for u in j["unknown_folders"] if "FAILED.md" in u["reason"]]
claimed = [u for u in j["unknown_folders"] if "FAILED.md" not in u["reason"]]
L.append(f"### Failed downloads — 140 folders (FAILED.md on disk, no tracking CSVs)")
L.append("")
L.append(", ".join(u["video_folder"] for u in failed))
L.append("")
L.append("### Claimed, not yet tracked — 5 folders (CLAIM.txt only; these appeared during this scan)")
L.append("")
L.append(", ".join(u["video_folder"] for u in claimed))
L.append("")
L.append("## Loose top-level clips — partial, NOT ranked (82)")
L.append("")
L.append("Pose CSV only at top level, sampled tracking; face/hands exist only as 10 fps samples in `face-mocap/` "
         "(sampled rates shown where a summary exists). Full-frame detected counts cannot be determined at parity, "
         "so these are UNKNOWN for this ranking. Pose counts below ARE measured from the loose pose CSV's `detected` column.")
L.append("")
L.append("| Stem | Pose det/total (sampled) | Face-mocap sampled rates |")
L.append("|---|---|---|")
for r in loose:
    tot = r["pose_total"]
    det = r["pose_det"]
    pp = f"{det}/{tot} ({(int(det) / int(tot) * 100):.1f}%)" if tot != "" and int(tot) else "—"
    L.append(f"| {r['stem']} | {pp} | {r['face_mocap_sampled'] or 'no face-mocap summary'} |")
L.append("")
L.append("## Verification notes")
L.append("")
L.append("- The top of this ranking reproduces the earlier top-15 (same clips, same counts) where the universes overlap: "
         "video301 100%, video151 100%, video034 99.77%, video295 94.2%, video341 92.98%, video139 91.74%, video136 86.7%. "
         "Differences are all explained by scope: the top-15 covered only the 142 standard-format folders, so it missed the "
         "28 bare-layout folders (video331 rank 7 here; video367 rank 3 here) and it ranked video386 where this pass keeps "
         "its higher-scoring duplicate-reel twin video372 (96.60% vs 96.23%).")
L.append("- video155 (15,256 frames, 120 fps) is ranked as ONE folder clip from its base CSVs (pose 15032/15256, face 840/15256, "
         f"hands 9453/15256, score 55.33%) — placed at rank {_v155['rank'] if _v155 else '—'} in the 100. "
         "Its 18 segments are a reporting split, not separate clips, per the task's folder unit.")
L.append("- Kept-in-pool judgement calls, all from REPORT text: video136 (lying face clip, body visible, hands 60.5%) stays in "
         "the pool; video250 (standing rear/side posing, hands 0.31% because hands are out of frame in a back view) stays; "
         "video44 (kneeling posing, body visible, hands 0%) stays; video171 (rear close-up, full body never in frame) stays in "
         "the pool because it is a body crop, not a face-only clip — flagged here for Step 2 to check its usability; "
         "video131/video153/video218 stay despite partial-frame extrapolation notes, because their REPORTs describe them as "
         "body clips with usable segments, not face-only clips.")
L.append("- Scan artifacts for audit: `scan_top100.py` (the counter), `scan_all.csv` (all 315 folders, counts + sources + "
         "creators), `scan_loose.csv` (82 loose stems), `top100.json` (machine-readable ranking + all lists). "
         "Re-run the counter to reproduce any number here.")
L.append("")
L.append("## Divergence note — sibling ranking in this same directory (for the coordinator)")
L.append("")
L.append("`TOP100.md` / `TOP100.json` / `build_top100.py` / `ranked.json` already in `~/workspace/top100-work/` are a "
         "different ranking built by a parallel pass, and this file deliberately does NOT overwrite them. It differs from "
         "this task's spec in four ways the coordinator should reconcile before Step 2 uses either list: "
         "(1) it adds a gap bonus (+0.02 per rare catalog entry, max +0.06) on top of the mean — this task's SCORE is the mean "
         "only; (2) it ranks the 82 loose clips from face-mocap sampled summaries (e.g. video108 pose shown as 73/219) — this "
         "pass treats sampled rates as not comparable to full-frame detected counts and excludes them as UNKNOWN; "
         "(3) its face-only rule is pose < 0.20 and face >= 0.50, which yields an EMPTY specialists list, so it keeps "
         "head-and-shoulders clips like video213 (rank 8 there) and video332 in the all-round 100 — this pass excludes them "
         "because their own REPORTs say the pose rows are extrapolation/not usable body data; "
         "(4) it caps owner-unrecorded at 8 — this pass leaves `unknown` uncapped and reports the 69/100 figure. "
         "The two rankings agree on the top of the list where the rules coincide (video301/video151 at the top).")
L.append("")
L.append("## Files")
L.append("")
L.append("- [TOP100-RANKING.md](TOP100-RANKING.md) — this file")
L.append("- [top100.json](top100.json) — machine-readable 100 + specialists + capped-out + duplicate-dropped + UNKNOWN + loose lists")
L.append("- [scan_all.csv](scan_all.csv) — full measured scan of all 315 folders")
L.append("- [scan_loose.csv](scan_loose.csv) — 82 loose stems, pose-only counts + sampled face-mocap rates")
L.append("- [scan_top100.py](scan_top100.py) — the counter (reproducible)")
L.append("- [build_ranking_step1.py](build_ranking_step1.py) — ranking + JSON builder")
L.append("- [build_md_step1.py](build_md_step1.py) — this MD renderer")

with open(os.path.join(WORK, "TOP100-RANKING.md"), "w") as fh:
    fh.write("\n".join(L) + "\n")
print("WROTE TOP100-RANKING.md lines:", len(L))
