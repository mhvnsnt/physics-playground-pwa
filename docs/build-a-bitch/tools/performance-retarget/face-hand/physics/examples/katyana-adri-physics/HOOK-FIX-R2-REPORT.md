# Adri Hook Fix ROUND 2 — the stretch reads, the wide camera is actually wide

Parent REJECTED the run-3 videos (PR #190) on own-eyes inspection
2026-11-16: (1) the stretch does not read — fingertip near the corner but
the cheek is NOT visibly grabbed and stretched, no lateral pull, no corner
dragged wide, nothing like the source; (2) the "wide" videos are NOT wide
— same tight crop as the regular ones, right half of the frame BLACK,
cheek cropped out. This round fixes both. The run-3 files stay on main
as the rejected record; this round adds new files, it does not overwrite
them.

## Why the stretch didn't read (measured)

Run 3's mechanism worked — it hit its targets exactly (corner +4.5 mm,
patch +6.0 mm). The targets were conservative, not the channel. Probe
transfer proved lipCornerR 33%, cheekUpperR 52%. The source drags its
corner ~+8 mm at peak pull with dramatic lateral skin tenting. Run 3
admitted the stretch was modest; modest is not enough — the owner already
rejected the hover once. The deformation must be VISIBLE AT VIEW SIZE.

## Why the wide camera wasn't wide (two causes, both measured)

(a) `harness_lite/index.html` had `renderer.setSize(270,480)` (edited Nov 9
23:49, AFTER the Nov 9 videos) inside a 540x960 Playwright viewport —
screenshots 540x960 with the render in the top-left quarter, right half +
bottom half black. Fixed: restored `setSize(540,960)` (siblings
harness_up/kiriko use 540,960).
(b) `capture.py` do_capture periodic restart (i%120==0) called bare
`open_page(p)` instead of `open_cfg()` — cfg LOST after f120, camera
reverts to harness default camOff z=0.42. PROVEN by md5: wide vs tight
frames DIFFER f0000/f0060/f0119, IDENTICAL f0120/f0180/f0210/f0300. All
hook-beat frames (f145+) were rendered with the wrong default camera.
Fixed: restart uses `open_cfg()` + camera-z logging.

## The fix (run 4, `solve_hook_r4.py`)

Same arm repair as run 3 (65 frames, 7 clusters), same anchors
f180/210/240/300/371/390, same wrist-offset two-pass + verify. Changes:

1. **Stretch targets raised to the source:** corner +8.0 mm, patch
   +11.0 mm (patch > corner = tent gradient), cheekUpper/Lower MAG0 x1.5
   (9.5->14.25, 9.9->14.85) so the wider cheek wall follows the patch.
   Calibration (4 iterations): lipCornerR 23.7, nasolabialMouthCornerR
   44.2, nasolabialLowerR 44.2, cheekUpperR 14.2, cheekLowerR 14.8 mm at
   full pull. Corner nailed at every anchor (f390 -8.0 vs -8.0 target);
   patch is a compromise — overshoots at high-pull anchors (f371 -12.4,
   f390 -13.7 vs -9.7/-11 targets) and undershoots at mid-pull (f210
   -4.0, f300 -5.9 vs -4.6/-6.8) because the patch response saturates at
   high mags.
2. **Return fade:** the mouth is CLOSED at f371-390 (source lip 13-14
   distance 0.001, hand resting in the chin-palm rest) while mouth WIDTH
   stays max (smile), so PULL stayed 1.0 and the corr sat at full
   strength on a closed mouth. `return_fade(fi) = 1 - sstep(fi, 355, 390)`
   multiplies the corr scale in the FINAL application loop only
   (calibrate() untouched). Hook beat (fi<=355) untouched.
3. **Framing:** harness setSize 540x960 + capture restart open_cfg().
   Tight camera camOff z 0.7344, wide camOff z 1.15 — verified distinct
   in the gate probe (camera z 0.7156 vs 1.1312).

## Ribbon defect (run-4 regression, f366-390) — root cause + fix

A flat skin ribbon buckled out sideways from behind the hand at the end
of the performance (onset f366-370, full ribbon f390; f365 clean). It
appeared only in run 4. The first hypothesis (cheek corr at full strength
on a closed mouth) is DEAD: the ribbon persisted in the run-4b gate probe
after the return fade, and at f390 the 4b corr is ZERO delta (r4b f390
corr == base corr exactly). The second hypothesis (one-frame-lagged arm
IK) is also WRONG as the ribbon cause: the double-apply masked it in
short sequences but did NOT fix the 31-frame capture tail, whose f390
still has the ribbon.

ROOT CAUSE (proven by measurement): `nasolabialLowerR` is in the data's
corr (13 bones) but was MISSING from `CORR_BONES` in
`harness_lite/index.html` (12 bones) — so it is NOT in `driven`,
`resetDriven()` never resets it, and the corr ADDS to its position EVERY
`__applyFrame` → ACCUMULATION. Measured in-browser: fresh f210/f390
local [-0.0487,0.0824,0.0163] (rest); after tail seq f360-390 local X
-0.5421 (world [-0.5321,1.7437,-0.0317]); after full seq f0-210 local X
-3.198 (world [-2.6943,2.0663,1.6428]) — the bone drifts METRES sideways.
Its skinned cheek verts get dragged with it; at f370+ the bone lands at
the frame's left edge and the stretched skin reads as the flat ribbon.
At f210 the bone is ~1-2.7 m off-frame so its verts are invisible (no
ribbon at the hook beat). v2 had NO ribbon because its nasolabialLowerR
mag was 24.25 mm (vs r4 44.2) — accumulation stayed below the visible
threshold.

FIX: added `'nasolabialLowerR'` to `CORR_BONES` in
`harness_lite/index.html` (one line + comment). Corr is per-frame by
design; all 13 data corr bones now reset each frame. This is a
shared-harness bug fix — it also corrects the v2/base renders (same
accumulation below threshold). Verified: with the fixed harness, f390
bone after tail seq is world [-0.0485,1.605,0.0632] (at rest) and f210
bone after full seq is IDENTICAL to the fresh-page baseline; the tail
f390 render is visually clean, no ribbon. The solve/verify numbers are
UNAFFECTED (computed offline from the data file, not from the harness).
The tight + wide captures were re-run fully with the fixed harness
(the pre-fix captures are superseded and were not encoded).

## Verified numbers (independent re-verification from the WRITTEN file,
`verify_hook_r4.json` — 0/234 rows differ from `solve_report_r4.json`)

| metric | run 3 (v2, rejected) | run 4 (v3) | source |
|---|---|---|---|
| corner drag, peak pull | +4.5 mm | +8.0 mm (target, nailed at every anchor) | ~+7.9 mm |
| cheek patch drag | +6.0 mm | +11.0 mm target (f210 -4.0, f300 -5.9, f371 -12.4, f390 -13.7 — saturating response) | dramatic tenting |
| tip_err, engaged frames (n=234) | max 11.3 / p95 2.0 / median 0.0 mm | max 11.3 / p95 1.9 / median 0.0 mm | — |
| tip-cheek, engaged frames | max 5.5 / p95 2.1 / median 1.6 mm | max 5.4 / p95 2.4 / median 1.8 mm | contact |
| mouth width, engaged frames | 59.2-72.7 mm | 59.5-78.3 mm (f390 70.0 after return fade, was 78.5) | — |
| wrist jump, hook beat | median 2.97 / p95 18.27 / max 29.32 mm | median 2.98 / p95 18.27 / max 26.52 mm | — |

Worst tip_err rows are the accepted transitions: f155-157 (11.3/11.0/9.7
mm, hand arriving) and f357 (8.8 mm, corner->nearest-cheek rule switch).

## Own-eyes gate (FINISHER, 2026-11-16 ~11:15 EST) — PASS, with a stated limit

From frames extracted from the ACTUAL mp4s (`gate_v3/`), not harness
previews:

- **Framing FIXED.** Wide side-by-side f180/f210/f240/f300/f356/f380/
  f390 all show the full face + hand + upper body, 540x960 full-bleed
  (right-half mean brightness ~122, not black). Tight vs wide md5
  differ at f210/f300/f390. The v2 identical-framing failure is gone.
- **Hook beat reads.** At f180/f210/f240/f300 the index finger is
  hooked at the mouth corner, the corner is dragged, and the cheek
  visibly follows the finger. Tight f210 shows the corner drag plainly
  against the source at the same beat. This is a real, visible
  hook-and-stretch at view size — v2's "cheek just sits there" is gone.
- **STATED LIMIT (do not hide it).** The source's dramatic lateral skin
  tenting is still stronger than Adri's — Adri's pull reads as a clear
  corner drag + cheek follow, not a full tent. The owner judges whether
  it's enough; the wide video is supplied so he can see it plainly.
- **Tail clean.** f356 transit smooth, f380/f390 clean — NO ribbon,
  hand returns to the chin-palm rest matching the source end state.
- **Nose/nasolabial fold:** no visible distortion at 44.2 mm corr.
- **Videos:** 4 mp4s, all 13.03 s / 391f, full-decode clean —
  solo 2,245,931 B, side-by-side 4,288,147 B, wide solo 1,451,237 B,
  wide side-by-side 3,487,099 B.

Gate probe (harness, before capture): wide-hook f180/f210/f240/f300 +
tight f210/f300 — finger hooked in at the mouth corner, corner dragged,
cheek pulled sideways; base-vs-r4 comparison at f210/f300 shows the
difference plainly (base: fist beside jaw, cheek untouched; r4: finger at
corner, corner dragged, cheek following). Nose/nasolabial fold: NO
distortion at 44.2 mm corr. f356 transit smooth.

## Files

- `render_data_hook_r4.json` (391f @30fps) — the run-4 solve (4b).
  Base: `render_data_physics.json` (PR #138 + physics pass).
- `solve_report_r4.json` — calibration mags, arm-repair clusters,
  per-frame verify rows.
- `verify_hook_r4.json` — independent re-verification from the written
  file (4b). `verify_hook_r4a.json` preserves the pre-fade 4a verify.
- `HOOK-FIX-R2-REPORT.md` — this file.
- Run-3 files (`render_data_hook.json`, `solve_report.json`,
  `verify_hook_file.json`, `HOOK-FIX-REPORT.md`) stay on main untouched
  as the rejected record.

## Scope

Hook/cheek + camera framing only. Tongue, chin-cup, face identity, gaze
untouched.
