#!/usr/bin/env python3
"""Build TOP100-STUDY.md + top100-index-facts.json from top100-study-raw.json.
Staged only. Ranks 1-40 full entries; ranks 41-100 compact, same numbers.
No re-ranking. Fix-up 2026-11-05: video44 dropped (byte-identical duplicate of
video173), backfilled with video133 at rank 36 — Step 1 files (top100.json,
TOP100-RANKING.md) updated for that fix-up, documented in the ranking MD.
"""
import json, os
from pathlib import Path
from collections import Counter

BASE = Path.home() / "workspace"
OUT = BASE / "top100-work"
VM = BASE / "video-mocap"
rows = json.load(open(OUT / "top100-study-raw.json"))
rows.sort(key=lambda r: r["rank"])
top = {e["video_folder"]: e for e in json.load(open(OUT / "top100.json"))["top100"]}

def face_line(cov):
    if not cov: return "none at threshold (face ~0 or all peaks <0.5)"
    return "; ".join(f"{c['entry']} {c['channel']} {c['peak']:.2f} @f{c['frame']}" for c in cov[:8])

def acts_for(r):
    pd = r["pose_derived"]; kw = r["keywords"]; out = []
    if r["folder"] == "masturhub-109026":
        # oral-act clip: no dance/posing claims from hip oscillation here
        if (pd.get("hands_near_face_frac") or 0) > 0.05:
            out.append(f"B6 hand placement near face/hair ({pd['hands_near_face_frac']:.0%} of detected frames)")
        out.append("ORAL (system level): jaw/pucker/funnel timing tracked; cheek proxy OWED (dead channel); object timing is a separate hand-keyed track (object_track.csv), never merged into body data")
        out.append("Solo acts S1-S3, penetrative P1-P5: NO verified coverage in this clip (catalog OWED — no dedicated act clip in the 100)")
        return out
    if ("danc" in kw or "sway" in kw):
        out.append("B4 hip sway/grind — dance/posing rhythm reference (TRACKED parts: hip-centre oscillation)")
    if "arch" in kw or "stretch" in kw or "yoga" in kw:
        out.append("B3 arching/stretch — posture reference (TRACKED where pose covers the spine chain)")
    if "kneel" in kw and pd.get("kneeling_like"):
        out.append("B5 kneeling posture — TRACKED as posture; kneeling act + face pairing still OWED")
    if (pd.get("hands_near_face_frac") or 0) > 0.05:
        out.append(f"B6 hand placement near face/hair ({pd['hands_near_face_frac']:.0%} of detected frames)")
    if (pd.get("head_bob_B1") or {}).get("resid_sd_norm"):
        out.append("B1 head bob/nod — inside talking/posing motion (no isolated clean cycle)")
    if "squat" in kw or "gym" in kw:
        out.append("gym/workout movement reference (squat/press/lunge per REPORT, system level only)")
    if "pole" in kw:
        out.append("pole-area posing reference (system level only)")
    _low = ((r.get("content_snip") or "") + " " + (top[r["folder"]].get("content") or "")).lower()
    if "tutorial" in _low or "blender tutorial" in _low:
        out.append("CAUTION: screen-recorded tutorial content — the pose track is of on-screen imagery, not a live subject; reference only, not a live-subject retarget source")
    if "bite" in kw or "chew" in kw:
        out.append("ORAL-ADJACENT: bite/chew timing only — not a lemon fill/hold/release clip (O1-O3 stay AUTHORABLE)")
    if not out:
        out.append("posing only — no dance/stretch/act reference beyond the pose track itself")
    out.append("Solo acts S1-S3, penetrative P1-P5: NO verified coverage in this clip (catalog OWED — no dedicated act clip in the 100)")
    return out

def angles_block(r):
    pd = r["pose_derived"]; el = r["eyes_lips"]; bo = r["body"]; cv = r["counts_verified"]
    pose = f"pose {cv['pose'][0]}/{cv['pose'][1]} ({cv['pose'][2]:.1f}%)"
    face = f"face {cv['face'][0]}/{cv['face'][1]} ({cv['face'][2]:.1f}%)"
    hands = f"hands {cv['hands'][0]}/{cv['hands'][1]} ({cv['hands'][2]:.1f}%)"
    eyes = (f"eye_open L/R med {el.get('eye_open_l_median')}/{el.get('eye_open_r_median')}; "
            f"blink episodes L {el.get('eyeBlinkLeft_episodes')} ({el.get('blink_rate_per_min')}/min); "
            f"gaze_dx med {el.get('gaze_dx_l_median')}" if el and el.get('eye_open_l_median') is not None else "eyes/lips table: no measurable rows (face 0 or no eye rows)")
    lips = (f"jaw_open med {el.get('jaw_open_median')}; mouth_open_ratio med {el.get('mouth_open_ratio_median')}; "
            f"smile L/R med {el.get('smile_l_median')}/{el.get('smile_r_median')}; lip_pucker_ratio med {el.get('lip_pucker_ratio_median')}"
            if el and el.get('jaw_open_median') is not None else "lips: no measurable rows")
    body_s = "; ".join(f"{k.replace('_median','')} {v}" for k, v in bo.items() if k.endswith("_median") and v is not None) or "no mask widths"
    seg = f"seg_detected {bo.get('seg_detected')} rows" if bo.get("seg_detected") is not None else "segmentation: no body rows"
    depth = f"nose_z p5-p95 {pd.get('nose_z_p5_p95')}; hip_z p5-p95 {pd.get('hip_z_p5_p95')} (normalised units, relative only)"
    hv = pd.get("hip_vertical_rhythm") or {}; hh = pd.get("hip_horizontal_rhythm") or {}
    rhythm = (f"hip vertical {hv.get('dominant_freq_hz')} Hz (resid SD {hv.get('resid_sd_norm')}); "
              f"hip horizontal {hh.get('dominant_freq_hz')} Hz (resid SD {hh.get('resid_sd_norm')}); "
              f"optical flow NOT computed in this pass — rhythm is from the pose series only")
    jp = r["jiggle_proxies"]
    jig = "; ".join(f"{k} amp {v['amp_norm']} @ {v.get('freq_hz')} Hz" if "amp_norm" in v else f"{k}: {v.get('note')}" for k, v in jp.items()) or "none"
    vol = r["volume_proxy"]
    jig += f" | volume relative index mean {vol.get('mean')} std {vol.get('std')} (n={vol.get('n_frames')})" if vol.get("n_frames") else " | volume: NOT COMPUTABLE (no mask widths)"
    files = r.get("files") or []
    frame_check = "frame-check stills on disk (frames/ or check frames — see folder)" if any("frame" in x or "check" in x for x in files) else "no frame-check stills on disk — not invented"
    return [f"pose: {pose}", f"face: {face}", f"eyes: {eyes}", f"lips: {lips}", f"hands: {hands}",
            f"body params (normalised only, never cm): {body_s}", f"segmentation: {seg}",
            f"depth (relative only): {depth}", f"optical flow / rhythm: {rhythm}",
            f"jiggle proxy (detrended oscillation only): {jig}", f"frame check: {frame_check}"]

def gaps_line(r):
    filled, owed = [], []
    if r["sidecars"]["face_peaks_written"]: filled.append("face peaks (52ch maxima) NEW in this run")
    else: filled.append("face peaks sidecar on disk (computed by this pass)")
    if r["sidecars"]["jiggle_volume_written"]: filled.append("jiggle/volume proxy NEW in this run")
    else: filled.append("jiggle/volume sidecar on disk (computed by this pass)")
    if r["sidecars"]["segments_written"]: filled.append("segment map NEW in this run")
    elif r["segments_status"] == "existing_in_motion_notes": filled.append("segment map already in motion notes")
    elif r["segments_status"] == "sidecar_from_this_pass": filled.append("segment map sidecar on disk (computed by this pass)")
    if r.get("cuts_unreliable"): owed.append(f"segment map OWED — scene detector unreliable ({r.get('cuts_raw_flagged_count')} flagged frames)")
    if r["counts_verified"]["face"][2] == 0: owed.append("face layer OWED for this clip (face 0 — use a separate face clip)")
    if r["counts_verified"]["hands"][2] < 20: owed.append("hands thin (<20% — retarget hands from another clip)")
    if r["counts_verified"]["pose"][2] < 50: owed.append("pose thin (<50% — body retarget partial)")
    if not r["face_covered"]: owed.append("no face-catalog entry at threshold")
    return "Filled: " + "; ".join(filled) + ". | Still owed: " + ("; ".join(owed) if owed else "none in this pass")

def entry_md(r, full=True):
    e = top[r["folder"]]
    lines = [f"### Rank {r['rank']} — {r['folder']} (score {r['score']:.2f}%, {r['frames']} frames, {r['duration_s']} s, creator: {r['creator_step1']})",
             f"Content: {(e.get('content') or r['content_snip'] or '—')[:300]}",
             f"What it teaches: {'; '.join(acts_for(r)[:2])}. Face-catalog coverage ({len(r['face_covered'])} entries): {face_line(r['face_covered'])}.",
             f"Acts (system level only): {'; '.join(acts_for(r))}."]
    if full:
        lines.append("10 angles:")
        lines += [f"- {a}" for a in angles_block(r)]
        lines.append(f"Retarget: {r['retarget']}.")
        lines.append(f"Gaps: {gaps_line(r)}")
    else:
        lines.append(f"Angles (compact): {'; '.join(angles_block(r))}")
        lines.append(f"Retarget: {r['retarget']}.")
        lines.append(f"Gaps: {gaps_line(r)}")
    return "\n".join(lines)

n_fp = sum(1 for r in rows if (VM / r["folder"] / r["sidecars"]["face_peaks_file"]).exists())
n_jv = sum(1 for r in rows if (VM / r["folder"] / r["sidecars"]["jiggle_volume_file"]).exists())
n_sg = sum(1 for r in rows if (VM / r["folder"] / r["sidecars"]["segments_file"]).exists())
n_disc = sum(1 for r in rows if r["counts_verified"]["discrepancies_vs_step1"])
n_noface = sum(1 for r in rows if r["counts_verified"]["face"][2] == 0)
n_unrel = sum(1 for r in rows if r.get("cuts_unreliable"))
cov_count = Counter()
for r in rows:
    for c in r["face_covered"]: cov_count[c["entry"]] += 1
dead_max = {}
for r in rows:
    for k, v in (r["dead_reads"] or {}).items():
        if v is not None: dead_max[k] = max(dead_max.get(k, 0), v)

md = []
md.append("# TOP 100 — deep study + gap-fill (Step 2)\n")
md.append("**Staged only — nothing pushed, nothing landed. Built from Step 1 (`top100.json` / `TOP100-RANKING.md`); no re-ranking. Fix-up 2026-11-05: video44 (rank 36) dropped as a byte-identical duplicate of video173 and backfilled with video133 (rank 101 under the canonical spec, raw 146) at rank 36 — Step 1 files updated for that fix-up, documented in `TOP100-RANKING.md`. All 100 clip folders exist on disk with mp4 + pose/face/hands/blendshape/eyes/body CSVs + motion notes — verified by re-reading the CSVs in this pass.**\n")
md.append("## What was already complete vs what this pass filled\n")
md.append(f"- Already complete before this pass (all three tracks + blendshapes + eyes/lips + body params on disk): **100/100** — every clip already had the full deeper tracker pass. The gaps were in the *derived* layers, not the tracks.")
md.append(f"- Face peaks (52-channel maxima + frame numbers): only ~9 motion notes carried them; this pass computed them from the blendshape CSVs — `vNNN_face_peaks.json` sidecars now on disk for **{n_fp}/100** clips (new files, motion notes untouched).")
md.append(f"- Jiggle/volume proxies: 67 motion notes carried some jiggle key, 33 carried none, and **0 carried a volume key**. This pass wrote `vNNN_jiggle_volume.json` sidecars — now on disk for **{n_jv}/100** clips (same shape as the v378/v384/v386 sidecars: detrended oscillation proxy + relative volume index + mass-as-relative-index note).")
md.append(f"- Segment maps: 26 motion notes carried a `segments` field. This pass ran ffmpeg scene detection gt(scene,0.35) where missing — `vNNN_segments.json` sidecars now on disk for **{n_sg} clips** that had neither segments nor cuts on disk (the rest keep their motion-notes segments).")
md.append(f"- Count verification vs Step 1: **{100 - n_disc}/100 agree exactly** on pose/face/hands detected counts; {n_disc} discrepancies (listed per clip below).")
md.append(f"- Could not be completed: **{n_noface} clips have face 0** (face-away / back-to-camera / side-profile — no face layer exists to fill; a face layer must come from another clip, never invented). **{n_unrel} clip(s) have an unreliable scene detector** (flashing/light changes flagged as cuts — segment map owed pending contact-sheet review). No clip was missing its video file; nothing was re-downloaded.")
md.append(f"- Thin tail (Step 1's warning, kept): ranks ~85–100 score <35% (rank 100: 5.3%). Entries below rank 40 are compact and say so; do not treat rank 100 as 'best'.")
md.append("\n## Honesty rules applied (every entry)\n")
md.append("- No cm, no mass from pixels. Volume = relative index from 2D mask widths only; mass = volume x assumed density, relative index only, never kg. Jiggle = detrended oscillation proxy only (15-frame rolling-median detrend, residual SD + dominant FFT frequency 0.5–12 Hz) — never true tissue movement.")
md.append("- No tongue column invented (no tongue column exists in any tracker CSV). Cheek-suck/puff, nose wrinkle, cheek raise stay OWED: cheekPuff/noseSneer/cheekSquint read 0.0 in every clip checked (max across the 100: " + ", ".join(f"{k} {v:.4f}" for k, v in dead_max.items()) + ").")
md.append("- Not-visible recorded, never invented. Group clips are lead-subject-only, never averaged across subjects. Non-person inserts are kept and labelled, never deleted. Optical flow was NOT computed in this pass — rhythm is from the pose hip-centre series only.")
md.append("- Creator 'unknown' on 69/100 is a data gap, recorded per clip, never guessed from a filename.")
md.append("\n## Duplicate-verification verdicts (Step 1 flags — resolved here)\n")
md.append("### video364 vs video378 — SAME CLIP, two downloads (both genuine, keep ONE as primary)\n")
md.append("- Same share URL verbatim (`https://www.facebook.com/share/r/1DSMNRjxjt/`) and same reel ID `1410348454540184` on disk in both folders; same content (pizza-dog, same on-screen text 'Whatcha know about a pizza dog?', same woman, 468 frames, 15.6 s).")
md.append("- Different files because Facebook served different renditions: v364.mp4 = 2,071,032 B H.264 720x1280 (SHA-256 `b4d008f0…`), v378.mp4 = 3,625,976 B AV1 1440x2560 (SHA-256 `82f379aa…`, H.264 working copy v378_h264.mp4). Different resolution/encode explains the differing counts (face 294 vs 300, hands 121 vs 83) — tracking the same frames at different resolutions.")
md.append("- Verdict: **same reel, duplicate download — not two clips.** Primary keeper: **video378** (higher-resolution original + H.264 working copy + fuller REPORT with frame checks + jiggle_volume sidecar + INDEX-UPDATE). video364 stays on disk as the alternate-resolution duplicate and must never be ranked alongside 378. Both are face-specialists (head-and-shoulders crop), neither is in the top 100, so the ranking is unaffected.")
md.append("### video44 vs video173 — BYTE-IDENTICAL DUPLICATE (found by this pass — Step 1 missed it: video44 carries no reel ID)\n")
md.append("- Same file, byte for byte: v44.mp4 and v173.mp4 are both 735,155 B with SHA-256 `25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842`. Identical 92-frame counts (pose 92/92, face 92/92, hands 0/92) and identical content line in both rankings. This is the ONLY size collision among the 100 mp4s (checked all 100 by size, then hashed the collision group).")
md.append("- Identity: video173 carries a reel ID on disk (share 1NFhEP7Eud, reel `1338301478279506`). video44's folder is Jay's direct upload labelled only as a *candidate* for video 44 (reel `3269914576536422`, which stayed FAILED/private — FDown private-video tool not used), with identity explicitly UNCONFIRMED by reel ID in its own REPORT.")
md.append("- Verdict: **same clip on disk twice.** Keep **video173** (rank 35) — it carries a reel ID. video44 (rank 36) is the duplicate copy of the same upload; its 'candidate for 44' identity remains unconfirmed and must not be stated as fact. **RESOLVED in fix-up 2026-11-05: video44 dropped from the 100 and backfilled with video133 (rank 101 under the canonical spec — next eligible pool clip after raw 145; raw 146, score 3.07%, reel `1313908164140329`, no reel duplicate in the 100), placed at rank 36 to preserve rank stability. video133 is a Blender screen-recording tutorial (Snorlax soft-belly, Dylan Brooks), not a live subject — its pose/face detections are detector hits on on-screen imagery, stated in its entry and REPORT. video128 is NOT the backfill: it is rank 64, already in the 100 (raw 101 != rank 101).** The two ranks' identical scores were one clip counted twice, not two clips.")
md.append("### video386 vs video372 — DUPLICATE CONFIRMED (Step 1's keep-372 stands)\n")
md.append("- Same reel `4906840122883481`, same share/reel URL, same content (white 'New York' tee, black waist trainer, bonnet with rollers, hip sway), same 451 frames / 15.045 s. v372.mp4 = 5,572,133 B H.264 (SHA-256 `5f437ef5…`); v386.mp4 = 15,647,223 B AV1 1080x1920 (SHA-256 `a3a8d3d7…`, H.264 copy v386_h264.mp4). Counts differ trivially by encode (face 448 vs 447, hands 408 vs 404).")
md.append("- Verdict: **duplicate confirmed.** Keep **video372** in the ranking (rank 5, 96.60%) as Step 1 did; video386 is the same clip at higher resolution, kept on disk only, never ranked separately.")
md.append("\n## Face-catalog coverage across the 100 (entries with at least one clip at threshold)\n")
for entry, cnt in sorted(cov_count.items(), key=lambda kv: -kv[1]):
    md.append(f"- {entry}: {cnt}/100 clips")
md.append("\nNot covered by ANY clip in the 100 at threshold: F1 cheek suck, F2 cheek puff, F16 nose wrinkle, F17 cheek raise (all OWED — dead tracker channels), F10 lip bite (no isolated bite segment), C1 ahegao combo and C5 dazed hold (tongue/held-state parts missing), G1-G3 gaze side/down/crossed (channels exist, no measured maxima pass run — zero-footage computation still owed), G4/G5/K1-K4 combos (no verified single-clip build/decay/tail segments).")
md.append("\nNote on F15/G15 (brow lower): 35/100 clips read browDownLeft ≥0.3 here (28 ≥0.5, peaks to 0.99) — much higher than the face-close-up audit's 'rare' reading (168/157 only). These are real channel reads with peak + frame cited per clip, but browDown in full-body framing can couple to head pose, so treat the count as channel coverage, not as 35 verified frowns; frame-check before retargeting a frown from any single clip.")
md.append("\n## Acts-catalog coverage across the 100 (system level only)\n")
md.append("- Body/face actions with real coverage: B4 hip sway / dance rhythm (many clips), B1 head bob/nod inside talking/posing clips, B6 hand placement near face/hair (clips with hands near face), B3 arching/stretch (stretch/yoga clips), B5 kneeling posture (kneeling clips — posture only).")
md.append("- Solo acts S1-S3, penetrative acts P1-P5: **zero verified coverage in the 100** — no dedicated act clip exists; the catalog entries stay OWED. Dance/posing rhythm is a rhythm reference only, never act coverage.")
md.append("- Oral O1-O9: only masturhub-109026 carries oral timing (jaw/pucker/funnel tracked; cheek proxy OWED; object timing is a separate hand-keyed track). No lemon fill/hold/release clip (O1-O3) exists in the 100; bite/chew timing in any other clip is oral-adjacent only.")
md.append("\n## Per-clip entries — ranks 1–40 (full)\n")
for r in rows[:40]:
    md.append(entry_md(r, full=True)); md.append("")
md.append("## Per-clip entries — ranks 41–100 (compact — thin tail, same numbers, less prose)\n")
for r in rows[40:]:
    md.append(entry_md(r, full=False)); md.append("")
md.append("## Still owed (after this pass)\n")
md.append(f"- Face layer for {n_noface} face-0 clips (use a separate face clip; never invent).")
md.append(f"- Segment map for {n_unrel} detector-unreliable clip(s) (contact-sheet review).")
md.append("- DONE in fix-up 2026-11-05: video44 dropped (byte-identical duplicate of video173) and backfilled with video133 at rank 36 (rank 101 under the canonical spec, raw 146, score 3.07%).")
md.append("- Gaze-channel maxima pass (G1/G2/G3) on existing CSVs — zero new footage, one script run.")
md.append("- Mesh cheek/nose measurement build (F1/F2/F16/F17, G5, O1-O3 cheek parts, O6/O7) — the single highest-leverage fix; more clips do not fix it.")
md.append("- Solo-act clip (S1, seated, frontal, face visible), two-person side-view rhythm clip (P3/P4/P5), lemon fill/hold/release clip (O1-O3) — all need Jay's clips, none in the 100.")
md.append("- Creator attribution for the 69 unknown-creator clips — data gap, not guessable from filenames.")
md.append("\n## Files written by this pass\n")
md.append(f"- `top100-study-raw.json` (this study's computed values per clip), `top100-index-facts.json` (INDEX-UPDATE-ready facts), `TOP100-STUDY.md` (this file), `study100.py` / `fixup100.py` / `build_study.py` (the scripts that made them) — all in `~/workspace/top100-work/`.")
md.append(f"- Per-folder sidecars (new files only, nothing overwritten): {n_fp} x `vNNN_face_peaks.json`, {n_jv} x `vNNN_jiggle_volume.json`, {n_sg} x `vNNN_segments.json` under `~/workspace/video-mocap/<folder>/`.")
md.append("- Step 1 files (`top100.json`, `TOP100-RANKING.md`) updated by the 2026-11-05 fix-up (video44 dropped, video133 backfilled at rank 36 — see the ranking MD fix-up note). Sibling `TOP100.md` / `TOP100.json` untouched (different spec). Nothing pushed, nothing landed.")
open(OUT / "TOP100-STUDY.md", "w").write("\n".join(md))
print("STUDY md lines:", len(md))

facts = {"generated": "Top-100 Step 2 index facts (staged only). For reconciliation against the master index; status/counts are measured from disk in this pass.",
         "duplicate_verdicts": {
           "video364_vs_video378": {"verdict": "SAME CLIP, duplicate download", "reel_id": "1410348454540184",
             "share": "https://www.facebook.com/share/r/1DSMNRjxjt/", "primary_keeper": "video378",
             "evidence": "same share + reel on disk; v364.mp4 2071032 B H.264 720x1280 sha b4d008f0; v378.mp4 3625976 B AV1 1440x2560 sha 82f379aa; counts differ by encode (face 294 vs 300, hands 121 vs 83)"},
           "video44_vs_video173": {"verdict": "BYTE-IDENTICAL DUPLICATE on disk, keep video173; video44 DROPPED from the 100 in fix-up 2026-11-05, backfilled with video133 (rank 101, raw 146) at rank 36", "reel_id_173": "1338301478279506",
             "share_173": "1NFhEP7Eud", "reel_id_44_claimed_unconfirmed": "3269914576536422",
             "evidence": "v44.mp4 and v173.mp4 both 735155 B, SHA-256 25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842; only size collision among the 100 mp4s; video44 identity UNCONFIRMED by reel ID in its own REPORT (user-uploaded candidate)"},
           "video386_vs_video372": {"verdict": "DUPLICATE CONFIRMED, keep video372", "reel_id": "4906840122883481",
             "primary_keeper": "video372", "evidence": "same reel + content + 451 frames/15.045 s; v372.mp4 5572133 B H.264 sha 5f437ef5; v386.mp4 15647223 B AV1 1080x1920 sha a3a8d3d7; face 448 vs 447, hands 408 vs 404"}},
         "counts": {"already_complete_tracks": 100, "face_peaks_sidecars_on_disk": n_fp, "jiggle_volume_sidecars_on_disk": n_jv,
                    "segments_sidecars_on_disk": n_sg, "count_discrepancies_vs_step1": n_disc,
                    "face_zero_clips": n_noface, "detector_unreliable_segments": n_unrel,
                    "unknown_creator": sum(1 for r in rows if r["creator_step1"] == "unknown")},
         "clips": []}
for r in rows:
    mn = {}
    for p in (VM / r["folder"]).glob("*motion_notes.json"):
        try: mn = json.load(open(p)); break
        except Exception: pass
    facts["clips"].append({
        "rank": r["rank"], "folder": r["folder"], "score": r["score"], "status": "tracked",
        "frames": r["frames"], "duration_s": r["duration_s"], "fps": r["fps"],
        "creator": r["creator_step1"], "creator_source": ("motion-notes owner" if r["creator_mn"] else "Step 1 (REPORT identity / batch index — see TOP100-RANKING.md method)") if r["creator_step1"] != "unknown" else "unknown = data gap, never guessed from a filename",
        "creator_motion_notes": r["creator_mn"], "reel_id": r["reel_step1"], "reel_id_motion_notes": r["reel_mn"],
        "file": {"mp4": r.get("mp4_name"), "mp4_size_bytes": r.get("mp4_size"),
                 "sha256_motion_notes": mn.get("sha256") if isinstance(mn, dict) else None},
        "counts_verified": {"pose_detected": r["counts_verified"]["pose"][0], "pose_total": r["counts_verified"]["pose"][1],
                            "face_detected": r["counts_verified"]["face"][0], "face_total": r["counts_verified"]["face"][1],
                            "hands_detected": r["counts_verified"]["hands"][0], "hands_total": r["counts_verified"]["hands"][1],
                            "discrepancies_vs_step1": r["counts_verified"]["discrepancies_vs_step1"]},
        "tracks_present": {"pose_csv": True, "face_mesh_csv": True, "hands_csv": True, "blendshapes_csv": True,
                           "eyes_lips_csv": True, "body_params_csv": True, "motion_notes": r["motion_notes"]},
        "face_catalog_covered": [c["entry"] for c in r["face_covered"]],
        "face_peaks": {k: v for k, v in r["face_peaks"].items() if k in ("mouthPucker","mouthFunnel","jawOpen","browInnerUp","browDownLeft","eyeBlinkLeft","eyeBlinkRight","eyeLookUpLeft","eyeLookUpRight","mouthSmileLeft","mouthSmileRight","mouthFrownLeft","cheekPuff","noseSneerLeft")},
        "segments": {"status": r["segments_status"], "cuts_new": r["cuts_new"], "cuts_unreliable": bool(r.get("cuts_unreliable"))},
        "sidecars_written": r["sidecars"],
        "retarget": r["retarget"],
        "group_lead_only": r["is_group"], "nonperson_insert": r["nonperson"]})
json.dump(facts, open(OUT / "top100-index-facts.json", "w"), indent=1)
print("facts clips:", len(facts["clips"]))
