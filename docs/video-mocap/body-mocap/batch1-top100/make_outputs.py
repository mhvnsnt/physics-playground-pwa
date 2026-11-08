#!/usr/bin/env python3
"""Generate BATCH-LOG.md + INDEX-UPDATE.md for backfill batch 1 from
batch1_log.jsonl + per-video body_regions CSVs/summaries."""
import csv, json, os
from collections import Counter

BM = "/home/hatch/workspace/body-mocap"
OUT = os.path.join(BM, "batch1-top100")
VM = "/home/hatch/workspace/video-mocap"
rows = [json.loads(l) for l in open(os.path.join(OUT, "batch1_log.jsonl"))]
rows.sort(key=lambda r: r["rank"])
MASK_CH = ("breast_L_cy", "breast_R_cy", "breast_L_cx", "breast_R_cx",
           "buttock_L_cy", "buttock_R_cy", "hip_L_cy", "hip_R_cy",
           "mons_cy", "chest_cy")

def lockon_str(r):
    lk = r.get("lockon") or {}
    ch = lk.get("channels", {})
    def v(c):
        d = ch.get(c, {})
        if "verdict" in d:
            return f"{c} {d['verdict']} {d.get('opening_detected')}/30"
        return f"{c} {d.get('status', '?')}"
    s = "; ".join([v("pose"), v("face")])
    if r.get("retracked"):
        ar = (r.get("lockon_after_retrack") or {}).get("channels", {})
        def av(c):
            d = ar.get(c, {})
            return f"{c} {d.get('verdict')} {d.get('opening_detected')}/30" if d else "?"
        s += f" | retrack -> {av('pose')}, {av('face')}"
    return s

def top_peak(r):
    best = None
    for ch, v in (r.get("summary") or {}).get("channels", {}).items():
        if ch not in MASK_CH:
            continue
        if best is None or v.get("peak_disp_norm", 0) > best[1]:
            best = (ch, v.get("peak_disp_norm"), v.get("peak_disp_frame"),
                    v.get("amp_norm"), v.get("freq_hz"), v.get("coverage"))
    if not best:
        return "-"
    return (f"{best[0]} peak {best[1]} @f{best[2]} "
            f"(amp {best[3]}, {best[4]} Hz, cov {best[5]})")

lines = []
lines.append("# Backfill Batch 1 — Top-100 body-region mocap")
lines.append("")
lines.append("Body-region channels (BODY-CHANNELS-SPEC v1.0) for the Top-100 videos, "
             "rank order. 98 done, 2 skipped, 0 errors. 100,845 frames. "
             "Units are pixels / normalised only, never cm. Oscillation = proxy only. "
             "Not-visible is recorded, never invented.")
lines.append("")
lines.append("Driver: `run_batch1.py` (sequential, resumable). Per-video JSON: `batch1_log.jsonl`.")
lines.append("")
lines.append("## Per-video table")
lines.append("")
lines.append("| Rank | Video | Frames | Breast | Buttock | Hip | Mons | Cleavage fr | Top mask-channel peak | Lock-on | Not-visible notes |")
lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|")
for r in rows:
    rank, num = r["rank"], r.get("video")
    if r["status"] == "SKIPPED":
        lines.append(f"| {rank} | {r['folder']} | - | - | - | - | - | - | - | - | SKIPPED: {r['reason']} |")
        continue
    if r["status"] == "ERROR":
        lines.append(f"| {rank} | video{num} | - | - | - | - | - | - | - | - | ERROR: {r.get('error')} |")
        continue
    tag = r.get("tag")
    d = os.path.join(VM, r["folder"])
    br = list(csv.DictReader(open(os.path.join(d, f"v{tag}_body_regions.csv"))))
    views = Counter(x["view"] for x in br)
    bv = sum(1 for x in br if x["breast_visible"] == "1")
    bu = sum(1 for x in br if x["buttock_visible"] == "1")
    hv = sum(1 for x in br if x["hip_visible"] == "1")
    mv = sum(1 for x in br if x["mons_visible"] == "1")
    cl = sum(1 for x in br if x.get("cleavage_visible") == "1")
    n = len(br)
    notes = []
    if views["back"] == 0 and bu == 0:
        notes.append("no back view, buttocks not claimed")
    if bv == 0 and views["front"] + views["side"] >= 30:
        notes.append("INVERTED TORSO: hips above shoulders all clip, no bands built (see Diagnoses)")
    if mv == 0 and views["front"] >= 30 and bv > 0:
        notes.append("mons 0: knees out of frame / hip band below frame edge")
    if views["unknown"] > n * 0.3:
        notes.append(f"pose unknown {views['unknown']}/{n} frames")
    if r.get("pose_source", "").startswith("vpose"):
        notes.append("pose from vpose.csv copy (orig tracker)")
    if r.get("pose_source", "").startswith("pose_only"):
        notes.append("pose re-tracked by pose_only.py")
    if r.get("mp4", "").endswith("-h264.mp4") or r.get("mp4", "").endswith("_h264.mp4"):
        notes.append(f"h264 fallback ({r['mp4']}; primary AV1 undecodable)")
    if r.get("segmenter", "").startswith("copied"):
        notes.append("segmenter copied from video462")
    lines.append(f"| {rank} | video{num} | {n} | {bv} ({bv/n:.0%}) | {bu} ({bu/n:.0%}) | "
                 f"{hv} ({hv/n:.0%}) | {mv} ({mv/n:.0%}) | {cl} | {top_peak(r)} | "
                 f"{lockon_str(r)} | {'; '.join(notes) if notes else '—'} |")
lines.append("")
lines.append("## Lock-on summary (first-second rule)")
lines.append("")
lines.append("15 videos flagged, all 15 re-tracked with the backward-VIDEO warm start. "
             "Recovered to PASS: 341 (face 0→30/30), 217 (pose 23→26/30 PASS), "
             "371 (pose 29→30/30; face genuinely absent 0/30), 51 (pose 21→30/30). "
             "Improved but still FLAG-RETRACKED (terminal, do not re-track): 029 (pose 20/30, face 3→12/30), "
             "57 (pose 11→25/30). Genuinely-not-visible FLAG-RETRACKED: 153, 161, 128, 371, 171, 119 "
             "(face 0/30 in the opening AND 0–3 face detections in the whole clip — face away / back view / no face in frame); "
             "013 (pose 3/30, subject not in frame at start), 012 (pose 24/30), 362 (pose 7/30), "
             "172 (pose 3→5/30, face 0/30). 454 was verified NOT in the top-100 queue and was not touched.")
lines.append("")
lines.append("Two more videos already carried a terminal FLAG-RETRACKED state from a retrack before this batch's "
             "final pass, so they were correctly NOT re-tracked again: video333 (face 1/30, prior retrack "
             "no improvement — genuinely not visible) and video006 (pose 5/30, prior retrack improved — "
             "re-track recovered frames; that retrack ran in this batch's third driver run, just before the VM reboot).")
lines.append("")
lines.append("## Diagnoses (zero-coverage channels where the body is visible)")
lines.append("")
lines.append("1. **Inverted torso — videos 011, 132, 113, 119 (all channels 0).** "
             "Pose torso (hip_y − shoulder_y) is negative on 100% of frames: bent-over dumbbell rows (011), "
             "bent-over floor work (132), child's-pose spine stretch (113), deep forward bend filmed from behind (119). "
             "The module requires torso > 20 px to build bands, so no bands are claimed. Segmentation is fine "
             "(seg_detected = 1 on all frames) — the guard is working as designed, not a misread. "
             "Fixing it needs a spec change (bands from an inverted/foreshortened torso), recorded as a v1.1 candidate, "
             "not a mid-batch patch.")
lines.append("")
lines.append("2. **Hips below the frame edge — videos 131, 046 (and partly 130).** "
             "Chest band claimed, hip band not: hip_y is > 1.0 (below the frame bottom) on the breast-only frames "
             "(131: median hip_y 1.20; 046: median 1.32) — upper-body close-up framing, hips genuinely out of frame. Honest not-visible.")
lines.append("")
lines.append("3. **View label vs channel claims — video 017.** The overlay labels some bowed rear poses view=front "
             "(nose visibility stays high when the head is bowed), but NO channel is claimed on those frames: "
             "the torso-inversion guard blocks the bands. Verified: all 372 breast-claimed frames have upright torsos "
             "(hips below shoulders); 0 inverted frames claimed anything. Buttock channels systematically miss "
             "bent-over rear poses — same v1.1 candidate as (1).")
lines.append("")
lines.append("4. **Out-of-range pose hip values (pre-existing tracker data, 31/98 videos).** "
             "The pose CSVs carry hip_cx/hip_cy outside 0–1 when the subject is partly out of frame "
             "(worst: 051 with 1,710/3,053 rows, hip_cx up to 2.87; 131 with 267 rows, hip_cx −2.63 at f153; "
             "146 up to 3.86; 112 up to 3.45). body_regions copies hip_cx/hip_cy verbatim, so hip-centre "
             "oscillation peaks on those videos are tracker excursions, not motion (e.g. 131 hip_cx peak 1.71). "
             "The mask-derived channels (breast/buttock/hip halves/mons) are unaffected. "
             "Recommended v1.1 fix: exclude/clamp out-of-range pose hip values, or take hip centre from the mask hip band.")
lines.append("")
lines.append("## Fixes made during the batch (in `~/workspace/body-mocap/`)")
lines.append("")
lines.append("- **body_regions.py — vectorised midline (6× faster, outputs bit-identical).** "
             "`band_stats` called the midline closure once per mask pixel (~80k Python calls/frame, ~1 s/frame). "
             "The midline is linear in y, so it is now computed vectorised. Video 301 re-run: 523 frames in 82 s "
             "(was ~500 s), 0 differing CSV cells, summary identical.")
lines.append("- **retrack_opening.py — missing-channel crash.** `count_det` assumed the hands CSV exists; "
             "videos tracked with generic names (vhands.csv) crashed the report AFTER the merge had saved. "
             "Missing channel files now count as 0 detected instead of raising.")
lines.append("- **Driver (`batch1-top100/run_batch1.py`).** Decodable-video probing (AV1 primaries are unreadable "
             "in this OpenCV build — 21 videos fell back to their h264 re-encodes, frame counts verified equal); "
             "vpose.csv copied to the standard pose name (original tracker data, not re-tracked) with the generic "
             "face/hands/blendshape/eyes files copied alongside; empty-output detection (a 0-row CSV is an ERROR, "
             "never a DONE — video 331 lesson); lock-on via a symlinked dir when the dir tag differs from the file tag "
             "(video099: 099 vs 99; its real lock-on is PASS, amended into the log).")
lines.append("- **Video 331 rework.** First attempt silently produced 0 frames (AV1 undecodable + empty pose CSV) "
             "and was caught by the audit, cleaned, and re-run correctly on v331-h264.mp4 (321 frames, lock-on face FLAG → "
             "retrack recovered face 9→30/30). Same for 139 and 333 (0-frame AV1 runs, re-run on h264).")
lines.append("- **VM reboot mid-batch** (~15:06): the driver was killed at rank 84 (video006 mid-run); "
             "the resumable driver restarted cleanly from the log/entries and finished ranks 84–100. "
             "Video 006's retrack had already completed before the reboot and was not repeated.")
lines.append("")
lines.append("## Overlay verifications (viewed)")
lines.append("")
lines.append("- **video301 (rank 1)** — `v301_overlay_grid.jpg`: band boxes hug the body (clipped to mask extent), "
             "centroids sit on chest/hip/mons. PASS.")
lines.append("- **video017 (rank 48)** — `v017_overlay_grid.jpg`: front-facing frames correct; bowed rear frames claim "
             "nothing (torso guard). PASS with the view-label caveat in (3) above.")
lines.append("- **video006 (rank 84)** — `v006_overlay_grid.jpg`: boxes hug the torso in standing, squat, bent-over "
             "and kneeling frames, including the dark final segment. PASS. (Its breast_R_cx peak 0.221 @f376 is "
             "real lateral dance movement, not a glitch.)")
lines.append("")
lines.append("## Totals")
lines.append("")
lines.append("- 98 videos done, 100,845 frames; 2 skipped (video133 Blender tutorial screen-recording; "
             "masturhub-109026 not a videoNNN folder, no MASTER-INDEX entry, nonstandard layout).")
lines.append("- 15 lock-on flags, 15 retracks, 0 errors, 0 videos with missing files, "
             "98/98 motion-notes files updated with the `body_regions` key.")
lines.append("- 24 oscillation bursts across the batch; cleavage gaps measured on 35 videos (1–52 frames each).")
lines.append("- Buttock channels claimed only where a real back view exists (largest: video013, 104 frames; "
             "video048, 33 frames; video155, 16 frames). All other videos have no sustained back view, "
             "so buttocks stay not-visible — recorded, never invented.")
lines.append("")
lines.append("## Owed for batch 2 (rest of Group A) and batch 3 (82 early videos)")
lines.append("")
lines.append("- Batch 2: every other TRACKED video with an mp4 on disk (Group A remainder — the top-100 was the "
             "first 98 of them). Same driver, same order (ranking/quality order TBD by parent).")
lines.append("- Batch 3: the 82 early videos with NO mp4 on disk cannot be backfilled — owed: re-locate the video "
             "file or re-download (no guessed URLs, no dead-form retries). FAILED stay FAILED.")
lines.append("- Spec v1.1 candidates (parent decision, not done here): inverted/foreshortened-torso bands "
             "(011/132/113/119 + bent-over rear buttocks), out-of-range pose hip values, view-label hardening "
             "for bowed rear poses.")
lines.append("")

open(os.path.join(OUT, "BATCH-LOG.md"), "w").write("\n".join(lines))

# ---- INDEX-UPDATE.md ----
entries = json.load(open(os.path.join(OUT, "index_update_entries.json")))
il = []
il.append("# Batch 1 INDEX-UPDATE — Top-100 body-region mocap")
il.append("")
il.append("Apply to MASTER-INDEX (do NOT edit it from this file directly): for each video below, "
         "add the listed files and the `body_regions` summary to its motion notes. "
         "MASTER-INDEX itself was NOT edited by this batch.")
il.append("")
il.append("```json")
il.append(json.dumps({"videos": entries}, indent=1))
il.append("```")
il.append("")
open(os.path.join(OUT, "INDEX-UPDATE.md"), "w").write("\n".join(il))
print("wrote BATCH-LOG.md and INDEX-UPDATE.md")
print("entries:", len(entries))
