# Adri Hook Fix — finger grabs, hooks, and stretches the cheek

Owner verdict 2026-11-16 02:24 EST on the Nov 9 Adri physics clips
(`adri_physics_solo` / `adri_physics_side_by_side`): "The finger still did
not grab and hook and stretch the cheek like it's supposed to." Parent
own-eyes at f210 confirmed it: in the source the index finger is hooked
INTO the cheek, pulling it out sideways; Adri's hand hovered beside the
jaw, fingers curled, no contact, cheek undeformed.

## What was wrong (measured, physics base)

- Fingertip (prim 8, right index) to cheekR surface: median 10.3 mm on
  pull frames, min 0.7 mm — never 0. No contact anywhere.
- At f210 the fingertip sat 62 mm from the mouth corner (19 mm lateral +
  59 mm depth) — at the jaw's side/back, not at the corner. Source tip
  ~6 mm from the corner.
- Mouth width shortfall ~9.4 mm total vs source (right corner ~4.9 mm,
  left corner ~7.4 mm — left is a PR #138 issue, not the hook; this fix
  targets the RIGHT corner only).
- Base arm data teleports: wrist jumps 50–100 mm/frame in clusters
  (f198–208, f263–284, f301–328, f341–348) while source tracking is
  steady — a defect in the lost template→final arm conversion, not in
  the tracking. Unrepaired, the video shows hand pops.

## The fix (run 3, `solve_hook.py`)

1. **Arm repair** — 65 frames in 7 clusters ((159,161), (197,209),
   (262,273), (279,285), (300,304), (318,328), (341,354)) interpolated
   (wrist + palm, Gram-Schmidt re-orthonormalized, curls if
   discontinuous). Union of wrist-jump frames (|Δwrist| > 25 mm) and
   tip-cheek dropout frames.
2. **Cheek corr FIRST, then seat the finger onto the stretched surface**
   (fixes the prior solver's seat-then-stretch decoupling). Calibrated
   closed-loop at anchors f180/210/240/300/371/390 to corner +4.5 mm
   outward and hook-point patch +6 mm: lipCornerR 13.33 mm,
   nasolabialMouthCornerR 24.25 mm, nasolabialLowerR 24.25 mm,
   cheekUpperR 9.5 mm, cheekLowerR 9.9 mm (fixed). Corr ADDS to the
   frame's existing per-bone corr.
3. **Wrist offset per frame** (head-frame IOD): seat the fingertip onto
   the stretched cheek — hook point ~8 mm lateral to the stretched
   corner on f161–350, nearest-cheek-point rule on f351–390 (finger
   rides up the cheek). Smoothed over time, weighted by engagement.

## Verified numbers (finisher re-verified from the WRITTEN file,
`verify_hook_file.json` — 0/234 rows differ from `solve_report.json`)

| metric | before (base) | after (hook) |
|---|---|---|
| tip–corner distance, f210 | 62 mm | 6.0 mm |
| tip–corner distance, f300 | 57.4 mm | 6.1 mm |
| tip_err, engaged frames (n=234) | — | max 11.3 / p95 2.0 / median 0.0 mm |
| tip–cheek, engaged frames | median 10.3 mm, never 0 | max 5.5 / p95 2.1 / median 1.6 mm |
| mouth width, peak pull | 63.5–64.8 mm | 59.2–72.7 mm (peak frames 71–72 mm, target ~71) |
| wrist jump, hook beat | median 3.63 / p95 47.90 / max 99.95 mm | median 2.97 / p95 18.27 / max 29.32 mm |

Worst tip_err rows are the accepted transitions: f155–157 (11.3/11.2/9.7
mm, hand arriving, engagement ramping) and f357 (9.2 mm, corner→nearest-
cheek rule switch). Wrist max 29.32 mm exceeds the ≲22 mm expectation at
f159 (23.0), f356 (29.3), f358 (28.7) — per-frame inspection shows all
three are sustained directional motion, not pops: f159–162 is the
(159,161) repair-cluster interpolation slope; f356–369 is the PULL→CUP
return transit (~19–21 mm/frame for 14 frames, direction consistent).
Visually confirmed smooth at f356 (see gate notes).

Rendered mouth width (harness `__measure`, cR–cL): f210 81.3 → 86.8 mm,
f300 84.4 → 92.6 mm.

## Own-eyes gate (finisher, 2026-11-16)

Rendered 391 frames with `render_data_hook.json` (proof camera, same as
Nov 9) plus a pulled-back gate camera (camOff z 0.7344 → 1.15) so the
whole head + hand are in frame. Wide-camera f180/f210/f240/f300 all show
the index finger EXTENDED with the fingertip in contact with the cheek
at the mouth corner through the whole hook beat; the base at f210 shows
the curled fist beside the jaw. No visible distortion of the nose or
nasolabial fold from the 24.2 mm nasolabial corr. Transitions f156
(finger arriving) and f350–357 (hand returning) read as smooth motion,
no pops; glitch clusters f198–208 / f321–328 / f344–348 clean. f390
returns to the chin-palm rest, matching the source end state.

**Gate: PASS.** The grab + hook read at view size.

**Stated limit — do not hide it:** the stretch is real but modest
compared with the source. Corner +4.5 mm outward, cheek patch +6 mm;
the source drags its corner ~7.9 mm with dramatic lateral skin tenting,
ours does not tent that hard. The owner judges the stretch; the wide
proof videos are supplied so he can see it plainly.

## Files

- `render_data_hook.json` (391f @30fps) — the solve. Base:
  `render_data_physics.json` (PR #138 + physics pass).
- `solve_report.json` — calibration mags, arm-repair clusters, per-frame
  verify rows (f, tip_err, tip-cheek, mouth width).
- `verify_hook_file.json` — finisher's independent re-verification from
  the written file.
- `HOOK-FIX-REPORT.md` — this file.

## Scope

Hook/cheek only. Tongue, chin-cup seating (passed, gap mean 1.59 mm),
face identity, gaze untouched.
