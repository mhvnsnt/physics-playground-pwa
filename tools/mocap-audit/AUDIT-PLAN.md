# 500-Video Mocap Audit — Plan

**Date:** 2026-11-06. **Auditor:** audit coordinator (ced681cd).
**Scope:** every video number 1–505 in the mocap library.
**Status: AUDIT ONLY. Nothing was re-tracked, re-downloaded, or re-rendered here.**
Fixes run through the one standard pipeline (quality coordinator 80933731),
**now PROVEN: 498 gate VERDICT PASS, parent re-checked the JSON + ffprobe +
8 watched frames 2026-11-06 ~11:56, overlay delivered to Jay.** Rollout
coordinator is running T0 (497/496/485/482, then 503). No per-video hand scripts.

**Audit corrections (this audit fixed its own measurement errors before
reporting):** (1) the probe picked the wrong mp4 for videos with several
files (399's 625 s source file read pose coverage as 0.11 instead of 1.0) —
now deterministic, prefers the clip mp4, never `_source_`/`_seg`/excerpt/
TRUNCATED/UNVERIFIED files; (2) coverage understated 2× for 15 fps sampled
CSVs — now counts rows × frame gap; (3) lock-on is now the true first second
(frame < 30) as a fraction, with the same ≥2/3 / ≥1/3 bands. Final counts
below are after all three fixes. See F13/F14.

## 1. Counts — the inventory, measured

**Video numbers:** 500 numbers exist (1–505). **423–427 were never assigned**
(no index entry, no folder, no file anywhere).

| Source | Count |
|---|---|
| MASTER-INDEX.json entries | 418 (417 numbered + 1 null at position 350) |
| Index TRACKED / FAILED | 271 / 146 (+1 null entry, Miss Anjela reel 955226590476760, FAILED "Cannot parse data") |
| Per-video folders on disk (`videoNNN/`) | 418 |
| Flat-file videos (root of video-mocap, no folder) | 82 (5 named slugs: videos 1–5; 77 `vNN` files) |
| Folders NOT in the index (INDEX-UPDATEs pending) | 87 numbers (376–389, 398, 402–422, 446–453, 464–505) |
| Index entries with NO folder | 69 (early numbers; their data is flat files) |

**Overall verdicts (500 videos):**

| Verdict | Count | Meaning |
|---|---|---|
| PASS | 140 | Track passes the gate. Overlay re-render only. |
| MARGINAL | 73 | Re-track through the fixed pipeline. |
| FAIL | 79 | Re-track through the fixed pipeline. |
| FACE_ONLY | 12 | Face close-up; no usable body data. Re-label, never body-retarget. |
| NEEDS_DOWNLOAD | 194 | No mp4 and no pose CSV on disk. Download first (see §5). |
| HAS_TRACK_NO_VIDEO | 1 | 407 — pose CSV exists, mp4 gone. Check 433's file first (407/433 are the same file, SHA 923de693…). |
| UNTRACKED | 1 | 165 — mp4 on disk, never tracked. Track it. |

**Per-check verdicts (of 500):**

| Check | PASS | MARGINAL | FAIL | UNMEASURED / other |
|---|---|---|---|---|
| Jump (frame-median teleport rate) | 158 | 69 | 74 | 199 (no track to measure) |
| First-second lock-on (pose in first second) | 283 | 8 | 11 | 198 |
| Pose coverage | 233 | 45 | 27 | 195 |
| Face coverage | 47 | 31 | 143 | 197 + 82 NOT_TRACKED (flat era, face never tracked) |
| Hands coverage | 24 | 70 | 126 | 198 + 82 NOT_TRACKED |
| Arm aliveness | 192 PASS | — | 3 TPOSE_LIKE | 305 (no elbows in CSV or arms not measurable) |
| Overlay | 0 PASS | — | 216 FAIL_OLD_RENDERER | 284 MISSING |
| Body regions | 2 CORRECTED_IN_NOTES (44, 484) | — | 2 KNOWN_ERROR (498, 499) | 210 UNVERIFIED, 286 NO_REGIONS_CSV |

## 2. Method — the meters and the thresholds

Standard: `~/workspace/custom-skills/mocap_motion_validation/SKILL.md`.
Every number below was computed from the CSVs on disk (audit_metrics.json);
nothing was guessed. Where a check cannot be measured from disk, it says so.

**Jump gate (the main meter).** For each consecutive pair of detected frames,
take the MEDIAN displacement across body landmarks (arms + torso + legs),
visibility-gated (landmark visibility ≥ 0.5 in both frames), divided by the
frame gap (flat-era CSVs sample every 2nd frame). A frame is a TELEPORT frame
when that median exceeds **5% of frame height** (resolution-independent;
96 px at 1080×1920). PASS = <1% teleport frames; MARGINAL = 1–5%;
FAIL = >5%. The frame-median (not the pooled per-point jump) is the gate:
one fast limb does not fail a clip, but the whole skeleton jumping does.
Supporting numbers recorded per video: pooled per-point median/p90/p99/max,
body-only median/p99/max, per-group medians (face/arm/torso/leg).

**Lock-on.** Pose detected in the FIRST SECOND of video (rows with frame
< 30 at 30 fps), as a fraction of those rows. PASS ≥ 2/3, MARGINAL 1/3–2/3,
FAIL < 1/3 — the same ≥20/30 and ≥10/30 rules as fractions, so gap-1 CSVs
keep their old verdicts and 15 fps sampled CSVs (15 rows in the first
second) are judged on the same second, not on two seconds. A FAIL here does
not by itself prove tracker failure — a clip that opens on a back or lying
down genuinely has no pose in frame 1 — the re-track step checks the cause
(re-track backwards from the first stable frame).

**Coverage.** Detected rows × frame gap ÷ total frames (ffprobe frame count
of the CLIP mp4, else CSV rows). The gap factor matters: flat-era CSVs sample
every 2nd frame, so a fully tracked 15 fps CSV covers 2 video frames per row
— without it coverage read 0.50 for a complete track (the videos 1–5 bug,
F14). PASS ≥0.90, MARGINAL 0.50–0.90, FAIL <0.50. Flat-era videos (82) never
tracked face or hands — recorded NOT_TRACKED, not FAIL; the re-track adds
those tracks.

**Probe selection.** The ffprobe table maps each video to its CLIP mp4 only:
`vNNN.mp4` first, then `vNNN_h264`/`-h264.mp4`, then other `vNNN`-prefixed
files — never `_source_`, `_seg`, `-excerpt`, `TRUNCATED`, `UNVERIFIED`, or
`.temp` files, which are different-length cuts and corrupt the frame-count
denominator (F13). Slug-named files map to videos 1–5. Deterministic: no
dependence on parallel-probe line order.

**Arm aliveness.** Upper-arm angle from vertical (shoulder→elbow, aspect
-corrected), per arm (each arm needs only its own shoulder+elbow visible).
TPOSE_LIKE = both arms >60° from vertical for ≥2 s continuously AND the arms
still (arm-group median jump <3 px/frame). Raised-but-moving arms (dance,
stretch) get an ARMS_RAISED_REVIEW flag instead — 16 videos, human watch
confirms frozen vs held stretch.

**Face-only detection.** A clip is FACE_ONLY when nothing below the shoulders
was ever confidently visible (best below-shoulder landmark median visibility
<0.5) AND pose coverage ≥0.90 AND face coverage ≥0.50. The ~100% pose rows
in those clips are extrapolation, never body data. Shoulders alone do not
count — in a head-and-shoulders shot the shoulders ARE in frame while
everything below is invented. (Median visibility over landmarks is the WRONG
test here: a side-view clip like 295 Pond has a visible near side and a hidden
far side, so its median is low while the body is genuinely in frame.)

**Overlay.** Old renderer FAIL by construction (verified by reading
overlay485/496/497/498/499/501 scripts): it draws ALL landmarks of a detected
row with no per-point visibility check, plus a `putText` title bar on every
frame. No new-pipeline overlay exists yet. 216 overlays exist (all old
renderer); 284 videos have none.

**Body regions.** Flags as recorded in the CSV, marked UNVERIFIED — the audit
did not watch frames to check them (except the known cases: 484 corrected in
CORRECTION.md, 498/499 known geometry-label errors, 44 corrected in notes).
Re-track time re-checks each flag against what is actually visible.

**Face-crop recovery owed.** Face coverage <0.50 with pose coverage ≥0.50
and mp4 present: 118 videos. Recovery is a standard step inside the re-track,
with temporal support (≥10 consecutive frames — the 503 lesson: the 0.15 nose
gate alone passes false locks in profile).

**Dark-gap check owed.** 22 candidate videos (keyword scan of motion notes
for bed/blanket/pillow/mattress/couch/lying): 32, 42, 131, 135, 136, 145, 173,
217, 227, 301, 316, 325, 332, 333, 363, 371, 397, 399, 472, 476, 489, 503.
Zoom the dark gaps before calling them shadow (484 lesson). Known: 484
positive (real exposure through a blanket gap); 498/499/501 negative
(checked). The list is candidates, not confirmed bed clips.

### Calibration anchors (why these thresholds)

| Video | Frame-tele % | Body med px | Lock-on | Verdict | Note |
|---|---|---|---|---|---|
| 151 (the bar) | 0.0 | 2.5 | 30/30 | PASS | The standard a good track meets |
| 301 (#1 top-100) | 0.0 | 3.2 | 30/30 | PASS | |
| 1, 2 (flat era) | 0.0 | 1.3 / 4.8 | 15/15 | PASS | Early clips were good (15 rows = first second at 15 fps sampling) |
| 3 (flat era) | 5.56 | — | 13/15 | FAIL | Fails on jumps alone; coverage 0.988 after the gap correction |
| 4 (flat era) | 0.0 | — | 15/15 | PASS | |
| 497 | 0.40 | 5.0 | 30/30 | PASS | |
| 503 (worker gate: core PASS) | 0.0 | 17.3 | 30/30 | PASS | Frame-median agrees with the human watch; the pooled per-point metric did NOT (3.9% — polluted by far-side invisible points). Gate on visibility-filtered body points + frame-median, not pooled raw points. |
| 482 | 1.48 | 14.1 | 27/30 | MARGINAL | |
| 487 | 5.49 | 16.0 | 25/30 | FAIL | |
| 496 | 6.97 | 8.4 | 30/30 | FAIL | |
| 485 | 11.07 | 20.4 | 30/30 | FAIL | |
| 498 (the proof clip) | 10.53 | 18.5 | 15/30 | FAIL | Worst of the recent batch, as expected |
| 499 | 5.32 | 24.5 | 14/30 | FAIL | |
| 500 | 10.61 | 35.5 | 2/30 | FAIL | |
| 483 (lead-only) | 15.35 | 14.7 | 30/30 | FAIL | Superseded by the T0 multi re-track |
| 484 | 0.0 | 19.0 | 0/30 | FAIL | Jumps pass; lock-on + coverage fail (pose only exists in shot 2). The gate needs all checks, not jumps alone. |

## 3. Findings — what the audit proved

- **F1. The "IMAGE mode" root cause is WRONG for the main trackers.** `track.py`
  (shared batch tracker), every `trackNNN.py` template, and `mocap_pipeline.py`
  all use `RunningMode.VIDEO` + `detect_for_video` with advancing timestamps.
  The only IMAGE-mode use on disk is the face-crop recovery step in
  `mocap_pipeline.py` (correct use: per-frame re-detection on crops for frames
  where tracking failed). The jitter is detection instability — tracking is
  lost constantly on these clips (occlusion, dim light, backs to camera,
  lying down) and MediaPipe re-detects, so the skeleton jumps. The fix is
  smoothing + confidence gating + the measured gate, NOT a mode switch.
  The quality coordinator must be told: VIDEO mode is already in use.
- **F2. Old overlays draw inferred points by construction + a title bar.**
  Verified by reading the renderer code (see §2). All 216 existing overlays
  fail the "draw only seen points, no title bar" check and must be re-rendered
  by the new renderer. 284 videos have no overlay at all.
- **F3. Face-close-up extrapolation: 12 videos** (46, 147, 156, 158, 168, 170,
  211, 328, 330, 332, 373, 387) have ~100% pose rows whose below-shoulder
  landmarks were never seen (visibility ≈ 0.0 for hips/legs). Their pose rows
  must never be retargeted as body motion. They are face specialists; re-label
  them, do not body-retrack them. (373 and 387 are the same reel, duplicate
  folders.)
- **F4. Flat-era CSVs (82 videos, mostly 1–130) are 15 fps sampled** (frame gap
  2), pose-only, subset landmarks only (nose/shoulders/hips/knees/ankles — no
  elbows, wrists, or ears), and have NO visibility columns. Arm angles cannot
  be measured for them, and their jumps include out-of-frame points (coords
  beyond 1.0) with no way to filter. The re-track replaces them with full
  30 fps, 33-landmark, visibility-carrying tracks.
- **F5. 37 index-TRACKED videos have no mp4 on disk — not 82.** The "82"
  counted index `mp4`-field nulls; disk truth is 37. Of those, 36 also have
  no pose CSV (fully missing — re-download + re-track) and 1 (407) has a pose
  CSV (check 433's file first; same file, SHA 923de693…).
- **F6. Face is the weakest track.** 143 FAIL + 31 MARGINAL + 47 PASS (folder
  era); 82 flat-era videos never tracked face at all. 118 videos owe
  face-crop recovery as a standard re-track step.
- **F7. Held-raised-arms TPOSE_LIKE: 3 videos (6, 8, 70)** — arms >60° for
  6.3 s / 7.9 s / 8.6 s AND still (<3 px/frame arm motion). 70 is top-100
  rank 11: human watch at re-track time confirms frozen vs held stretch.
  A further 13 videos have raised-but-moving arms (review flag only).
- **F8. 120 has 0 pose detections in 211 rows** (back view + covered head).
  The same pose model will fail again; needs a different approach or accept
  as un-trackable. It is in T3 as a FAIL, flagged here so nobody re-runs the
  same tracker on it blindly.
- **F9. 503 passes the audit gate (frame-tele 0.0%)**, agreeing with the
  worker's independent gate. Known inconsistency (not fixed here):
  `v503_body_params.csv` derived columns come from raw pre-smoothing pose;
  the re-track regenerates them cleanly.
- **F10. 295 Pond passes the audit gate** (frame-tele 0.0%, pose 1.0, face 1.0).
  Its body visibility median is low (0.355) only because the far side is
  hidden — the near side is solid (shoulders/hips 0.98–1.0). Do NOT label it
  face-only. Its known faults (arms ~80–90°, frozen face, crotch blob) are
  retarget/anatomy issues, not tracking issues.
- **F11. Video 44 is in NEEDS_DOWNLOAD but is special**: the private-video
  route stays off limits unless Jay explicitly authorises that specific
  route. Do not re-download it through the normal route.
- **F12. 165 has an mp4 but was never tracked** (index FAILED). Track it
  through the fixed pipeline; do not assume the index status.
- **F13. The audit's own probe picked the wrong mp4 (found and fixed before
  reporting).** `probe_raw.txt` is written by a parallel ffprobe run, so its
  line order is a race; `load_probe` kept the first entry per video. For
  399 that was `v399_source_1080p.mp4` — a 625 s source file — and pose
  coverage read 0.11 instead of 1.0, flipping 399 PASS→FAIL between two
  audit runs. The same hazard existed for every video with a `_seg`,
  `-excerpt`, `TRUNCATED`, or `UNVERIFIED` cut (433–445, 408/409, 215/218,
  327). Fixed: deterministic clip preference in `metrics.py` (`vNNN.mp4`
  first, then the h264 transcode, never a source/segment/excerpt file) +
  the slug→number map for videos 1–5 (their mp4s were probed but never
  mapped, so 1–5 measured against a nominal 1000 scale). 399 is PASS again
  (pose 0.9957, 2101 frames); 400/401 are MARGINAL on pose coverage
  (0.97/0.999 — their verdicts come from other checks, not the probe).
- **F14. Coverage understated 2× for 15 fps sampled CSVs (found and fixed
  before reporting).** Coverage was detected rows ÷ total frames, but a
  gap-2 CSV covers 2 video frames per row — a fully tracked flat-era clip
  read 0.50. Fixed: rows × frame gap ÷ total frames, capped at 1.0; lock-on
  now measures the true first second (frame < 30) as a fraction. Effect:
  pose coverage PASS 164→233, FAIL 67→27; overall PASS 88→140, FAIL
  114→79. The retargeted FAIL tier collapsed 42→8 — most "retargeted
  FAILs" were a measurement artifact, not bad tracking. Videos 1, 2, 4, 5
  are PASS again (pose 0.98–1.0, lock-on 15/15); video 3 stays FAIL on
  jumps (5.56%).

## 4. Fix queue — ordered by value

Re-tracks run through the proven one pipeline, in batches, re-measured after
each batch (this audit re-run = the gate). T0 is parent-ordered and goes first
regardless of audit verdict (497 and 503 already pass the gate; they are
re-tracked because the pipeline, not the numbers, is what is being fixed).
T0 overlaps the other tiers by design: 497 and 503 are also in PASS, 483 is
also in T3 — so the tier sizes sum to 503, not 500. The tiers are a work
order, not a partition.

- **T0 — proof sequence (parent-ordered):** 498, 497, 496, 485, 482, 503,
  483-multi. (483 in T3 below is the old lead-only track; the T0 multi
  re-track replaces it — do not re-track 483 twice.)
- **T1 — top-100 FAIL by rank (24):** 70, 111, 133, 49, 13, 112, 363, 384, 8,
  166, 51, 362, 365, 41, 6, 172, 40, 171, 159, 47, 146, 35, 119, 134.
- **T1 — top-100 MARGINAL by rank (29):** 139, 136, 217, 130, 153, 366, 52, 85,
  11, 141, 150, 132, 17, 142, 26, 48, 131, 375, 128, 32, 54, 218, 374, 30, 31,
  163, 57, 33, 42.
- **T2 — already retargeted into the game, FAIL (8):** 3, 22, 24, 39, 50, 63,
  90, 129. (Was 42 before the F14 coverage correction — most of the old
  T2 FAILs were the 2× coverage artifact, not bad tracking.)
- **T2 — already retargeted, MARGINAL (22):** 15, 19, 28, 36, 43, 55, 58, 60,
  62, 74, 75, 83, 84, 95, 97, 104, 107, 114, 115, 118, 123, 125.
- **T3 — other FAIL by teleport rate (44):** 433, 249, 143, 215, 157, 431, 429,
  149, 428, 443, 437, 440, 483, 183, 434, 409, 397, 500, 444, 467, 436, 490,
  370, 441, 495, 408, 501, 378, 320, 364, 432, 469, 214, 487, 499, 325, 326,
  462, 435, 442, 120, 438, 445, 484. (120: see F8. 483: see T0 note.)
- **T4 — other MARGINAL by teleport rate (21):** 455, 439, 473, 388, 154, 470,
  400, 259, 380, 468, 342, 454, 213, 401, 238, 476, 361, 246, 162, 382, 279.
- **PASS (140) — overlay re-render only, no re-track:** 1–2, 4–5, 7, 9–10, 12,
  14, 16, 18, 20–21, 23, 25, 27, 29, 34, 37–38, 45, 53, 56, 59, 61, 64–69,
  71–73, 76–82, 86–89, 91–94, 96, 98, 100–103, 105–106, 108–110, 113, 116–117,
  121–122, 124, 126–127, 135, 137–138, 140, 144–145, 148, 151–152, 155, 160–161,
  164, 169, 173, 179, 196, 201, 216, 227, 233–234, 240, 250–251, 256, 268, 271,
  277, 282, 285, 292, 295, 301, 306, 313, 316, 322, 327, 329, 331, 333, 336,
  341, 347, 349, 351–355, 359–360, 367–369, 371–372, 383, 386, 399, 456–457,
  459, 466, 471–472, 488–489, 491, 497, 503.
- **FACE_ONLY (12) — re-label, no body re-track:** 46, 147, 156, 158, 168,
  170, 211, 328, 330, 332, 373, 387.
- **Download queue (194).** Authenticated-list first (mdown authenticated
  mode, newest first): 505, 486, 480, 477, 475, 464, 492, 493, 494, 461, 391,
  358, 357, 502, 504. Then the rest: 44*, 99, 167, 174–178, 180–182, 184–195,
  197–200, 202–210, 212, 219–226, 228–232, 235–237, 239, 241–245, 247–248,
  252–255, 257–258, 260–267, 269–270, 272–276, 278, 280–281, 283–284, 286–291,
  293–294, 296–300, 302–305, 307–312, 314–315, 317–319, 321, 323–324, 334–335,
  337–340, 343–346, 348, 350, 356–357, 376–377, 379, 381, 385, 389–396, 398,
  402–406, 410–422, 430, 446–453, 458, 460–461, 463–465, 474–475, 477–481, 486,
  492–494, 502, 504–505. (*44: private-video route — Jay's explicit call only,
  see F11. 99 is index-TRACKED but fully missing on disk.)
- **Singletons:** 407 — check 433's file before re-downloading (same file).
  165 — track the mp4 on disk through the fixed pipeline.

**Parallel workstreams (inside every re-track, not separate passes):**
face-crop recovery owed on 118 videos (list in fix_queue.json); dark-gap zoom
checks on 22 candidates (§2); arms-raised review on 16 videos (6, 8, 52, 70,
98, 132, 144, 163, 218, 227, 372, 374, 386, 388, 409, 471); body-region flags
re-checked against visible frames (210 unverified; 498/499 numbers known
wrong).

## 5. Order of operations

1. **498 proof — DONE 2026-11-06 ~11:56.** Gate VERDICT PASS, parent
   re-checked (JSON + ffprobe + 8 watched frames), overlay delivered to Jay.
2. **T0 rollout — UNDERWAY** (rollout coordinator: 497/496/485/482, then 503
   re-track + 483-multi).
3. **T1 → T2 → T3 → T4** re-tracks in batches through the proven pipeline.
   Re-measure after each batch (re-run this audit's scripts); a batch is done
   only when its videos pass the gate.
4. **Overlay re-renders** for all 270 tracked videos once the new renderer
   exists (draw only seen points, no title bar).
5. **Downloads** (authenticated list first) → new wins tracked through the
   fixed pipeline, never the old scripts.
6. **INDEX-UPDATE reconciliation** (87 folders not in the index, plus pending
   updates) — separate job, never edit MASTER-INDEX.json directly.

## 6. What this audit did NOT do (limits, stated plainly)

- No re-tracks, downloads, renders, or visual watches of all 500 clips.
  Verdicts come from the CSVs + code on disk, not from watching.
- Body-region flags were NOT verified against frames (except the known cases).
- First-second FAILs: genuine cause (opens on back / lying down) vs tracker
  failure is not distinguished in the table — the re-track step checks.
- The 3 TPOSE_LIKE flags need a human watch (frozen vs held stretch).
- Jump metrics depend on the CSVs as recorded; a re-track changes them, and
  the audit must be re-run to confirm.
- The 503 body_params inconsistency (derived columns from pre-smoothing
  pose) is recorded, not fixed — the re-track regenerates it cleanly.
- Face-crop recovery owed is computed from coverage (face <0.50 + pose
  ≥0.50); whether the face is actually frontal is checked at re-track time.

## 7. Files produced (all under ~/workspace/video-mocap-audit/)

- `AUDIT-PLAN.md` — this file.
- `audit_table.csv` / `audit_table.json` — one row per video (500), every
  measured number + every per-check verdict + overall verdict.
- `audit_metrics.json` — the raw measured numbers behind the table.
- `fix_queue.json` — the queue tiers as machine-readable lists.
- `survey.json` — the index-vs-disk inventory (folders, flat files, CSV row
  counts, docs present).
- `probe_raw.txt` — ffprobe results for 483 mp4s (dims/fps/frames/codec).
- `survey.py`, `survey_fixup.py`, `metrics.py`, `visfix.py`, `verdicts.py`,
  `calibrate.py` — the audit scripts. Re-run `metrics.py` + `visfix.py` +
  `verdicts.py` after any re-track batch to re-measure.
