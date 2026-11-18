# HONEYBEBOW TWO-HAND HOOK — HOOK REPORT (Lane 4)

Owner order 2026-11-17 ~19:19–19:20 EST + FINAL SPLIT correction
(~19:24/19:25 EST): ALL mechanics are PROVEN ON ADRI — the example
videos are shot on Adri, the original, and Adri is THE proof model for
the mechanics. The NEW G8F Honeybebou model carries the full stack too
(all physics/mechanics AND the aesthetics). Adri's tongue stays pink;
the new model's tongue is green like the source.

Lane: 4 — two-hand hook. Workdir
`~/workspace/_honeybebou-newmodel-20261117/hook/` (CHECKPOINT.md there).
Repo: `mhvnsnt/physics-playground-pwa`,
`docs/build-a-bitch/ceiling/honeybebou/newmodel/hook/`.

## Source (landed, do not re-derive)

Facebook reel 2375345066557785 by Honeybebou, 216f @ 30 fps. Both index
fingers hooked INSIDE both mouth corners, pulling outward; other fingers
curled below the chin. Lateral pull: mouthStretch L 0.888 / R 0.853,
mouthSmile ~0.99, jawOpen (true MediaPipe) avg 0.035, peak 0.602 @f156.
Hands tracked 9/216f only (f153–161, release) — palms out of frame during
the hook, so the hook drive reuses the landed W6 hook_hands clip, stated
plainly. Final pose f180–215 is a CLOSED-LIP smile (hot-pink glossy lips,
orange-red painted smile extensions at the corners).

## What changed vs v2 (PR #254, single right arm)

v2's residuals (RENDER-REPORT-v2.md): right-index only, pressing on the
cheek beside the corner (not hooked in), left corner unpulled, gape a
jaw-drop oval (composite jawOpen mean 0.93), final smile slightly open
showing teeth. This lane:

1. **True jaw.** `jawOpen := jawOpen_mp` (gain 1.0): mean 0.0329, max
   0.602 @f156, f180–215 mean 0.0056. The v2 composite jawOpen (mean
   0.66, 1.0 @f0) is a gape proxy, not jaw. The gape now comes from the
   stretch channels at full gain, pulled by the fingers.
2. **Two arms.** Left arm = mirror of the right (wrist lateral negated,
   palm copied straight, curls copied). Palms out of frame in the source
   + hands tracked 9/216f → the left hand is a stated MIRROR, not
   re-tracked. Left corr = mirror of right corr (world-x negated),
   including new `nasolabialLowerL`.
3. **Hook plant, closed-loop (2 iterations).** v2's right fingertip sat
   a median 34.6 mm from the R corner (pressing the cheek beside it).
   Per-frame fingertip→corner offsets from the achieved geometry are
   projected onto the per-frame geometric head axes, W5-cleaned, and
   added to the wrists (IOD 67.15 mm). Iteration 2 verified (profile3):
   tip–corner distance median **R 2.7 mm / L 2.8 mm** (f72: 3.2/2.6 mm;
   f142: 3.3/5.4 mm). The fingertips are ON the corners through the beat.
4. **Lateral stretch, not jaw drop.** Lip gap / mouth width: f0 0.31,
   f72 0.36, f142 0.41 (source ~0.33; v2's jaw-drop oval was 0.59–0.81).
   The lips part because the fingers stretch the mouth open — the lip
   channels are coupled to the measured composite gape
   (`mouthLowerDown = max(measured, 0.85*gape)`,
   `mouthUpperUp = max(measured, 0.70*gape)`), NOT because the jaw drops.
5. **Closed-lip final smile.** f180–215: `mouthClose` ramps 0→1.0 over
   f180–190, mouthSmile L/R floored at 0.45 from f185 (measured smile
   collapses to ~0.005 @f202 — tracking noise, not a frown). jawOpen
   stays ~0.005.
6. **Release shifted to the source beat.** The v2 clip's release (wrist
   drop + finger fold) starts at f150, but the source's fingers stay in
   the corners until f156 (profile3: tips 20–41 mm off at f151–155).
   The baked f150–160 release is undone and re-applied at f156–166;
   the plant correction freezes at the f149 value for f150–155 (later
   residuals are release-contaminated) and ramps out f156–166.
7. **Tongue unchanged** (kinematic v3 drivers; Lane 3 owns tongue
   biology). Adri's tongue stays pink — no color/material edit anywhere.

## Harness fixes found by measurement (in `index-twohand.html`)

- **Left palm mirror.** The 180°-about-cam-Y palm mirror is wrong (L
  fingertip 74.8 mm from the corner, pointing at the camera). A reflected
  palm basis has det −1 and cannot be a quaternion. Fix: mirror the hand
  ROTATION by conjugation across the geometric head sagittal plane
  (R′ = M·R·M). L residual fell 64.7 → 37.4 mm; finger-direction error
  vs a perfect mirror at f72 is [−0, 1, 9] mm.
- **Lower-lip driver bug (v3 latent).** The v3 `mouthLowerDown` driver
  moves the lower lip BACKWARD, not down: the lower lip's parent
  (`lowerFaceRig`) is rotated ~67° about X, so parent −y in head space
  is (0, +0.388, −0.922) — up and back (measured lipLow delta
  [+1, +2, −6.4] mm for a commanded down-move; GLB hierarchy confirms).
  The upper lip is fine (parent −y = head-down, transfer ~100%). Fix:
  lower-lip offsets use the parent-space DOWN vector (0, +0.388, +0.922).
  This bug also affects the v3 harness generally — flagged to the
  coordinator (other lanes using the v3 drivers push the lower lip into
  the mouth instead of down).
- **Center lips.** `mouthLowerDown`/`mouthUpperUp` move only the
  inner/outer lip bones, not `lipLowerMiddle`/`lipUpperMiddle` — the
  center gap never opened (20.4 mm at f0 with the coupling on). The
  drivers now also move the center lips (0.004/side; sides 0.008).
- **Contact.** Per-frame fingertip-to-corner distance per side is in
  `__measure` (`tipCornerRmm`/`tipCornerLmm`) + own-eyes
  interpenetration check. The collision contract itself stays Lane 5's
  deliverable; this lane does not fork it. (Lane 5 checkpoint read
  2026-11-17: Stream B built only the Mae knee sign flip (PR #240); no
  collision asset exists to consume yet.)

## Files in this directory (repo path `newmodel/hook/`)

| File | What it is |
|---|---|
| `clip-twohand.json` | 216-frame two-hand clip (jaw=mp × 0.35 calibrated, plant-corrected wrists, mirrored left arm/corr, stretch+smile stabilization, lip coupling with jaw-scaled fade, shifted release, final smile with pucker/funnel zeroed). Current sha256 `758dc74ad819810e25b19fa8b8565e6f5ee62f8d604dcd52c40ea809ff6f39b7` (iteration-5 final, profile11-verified for the hook beat). |
| `clip-twohand-iter4.json` | Backup of the iteration-4 clip (before the iteration-5 pucker patch; f0–179 byte-identical to the final clip). sha256 `c96ed136397b6b84544fc4350bf2e72cf5691936b0d34a5bea9909e316c01424`. |
| `build_clip_twohand.py` | Builds the clip from the v2 clip + drive.json + v2 measures (self-documenting; all corrections derived from measured geometry, with the double-release-drop fix, the f149 freeze, the stretch/smile stabilization, and the coupling fade recorded in it). |
| `make_harness_twohand.py` | Asserted string replacements turning the v2 `index.html` into `index-twohand.html` (JS syntax checked with `node --check`). |
| `index-twohand.html` | The two-hand harness (51,264 B; fetches `clip-twohand.json`; needs the v2 `hook-www` sibling files: `Adri.glb`, `mapping.json`, `three.min.js`, `GLTFLoader.js`, `fflate.min.js`, `lab/core/fsmp.js`, `tongue_step.js`, `docs/build-a-bitch/ceiling/w10/`). |
| `apply_residual_correction.py` | Iteration-2/3 closed-loop wrist correction from a profile run's measures (per-side residuals, W5-cleaned, raw edge residuals, conditional f149 freeze — data-driven on the clip's wrist drop — ramp-out with the release). |
| `capture_twohand.py` | Chunked Playwright capture (own port 8931; profile mode = physics-only, no screenshots). |
| `capture/measures-profile11.json` | Iteration-4 verification measures (216f) — the final numbers for the hook beat (tip–corner median 1.8/1.7 mm, gap/W 0.31–0.39). The full-capture measures (`measures-twohand.json`) are generated by the final capture run; the clip's f0–179 frames are unchanged since profile11, so these numbers stand. |
| `capture/measures-profile9.json` | Iteration-3 verification measures (216f; superseded by profile11). |

## Iteration 4 — jaw calibration + final-smile retune (2026-11-17 ~01:25–01:40 EST)

- **Own-eyes failures on the smoke frames:** (a) f156 read as a big
  round GAWKING oval (upper + lower teeth fully visible, dark
  interior) — the jaw-drop oval the lane exists to fix, back for 2–4
  frames at the release. Numbers said gap/W 0.56; the eye said worse.
  (b) f202 final smile PURSED into a small "o" / fish-lips
  (mouthClose 1.0 + smile floor 0.45) instead of the source's gentle
  closed-lip line-smile. f170 release reads fine (hands gone, mouth
  closing).
- **Jaw calibration (fix a):** Adri's jaw at 0.602 opens a 55 mm gap
  vs the source's ~37 mm (the source gap is flat ~33–37 mm through
  the beat — the jaw adds almost no gap there because the mouth is
  already stretched open by the fingers). JAW_GAIN = 0.35
  (jawOpen := jawOpen_mp × 0.35; peak 0.21). The coupling fade is
  scaled by the same gain so the fingers still do most of the parting
  at f156. Profile10: f156 gap/W **0.38 (source 0.37)**, f155 0.39.
  Smoke3 f156: wide flat opening, fingers at the corners, chin
  dropped moderately — reads as a wide rectangle, NOT a gawking oval.
  Trade-off named: the chin drop is smaller than the source's.
- **Final-smile retune (fix b, first try):** mouthClose 1.0 → 0.65,
  smile floor 0.45 → 0.30. The pucker SURVIVED (smoke3 f202 still an
  "o") — the driver was not close/smile.

## Iteration 5 — the pucker was a tracker artifact (2026-11-17 ~01:40 EST)

- **Root cause:** `mouthPucker 0.477` measured in drive.json at f202.
  The pucker is ~0.009 through the whole hook beat and rises only
  after the release (mean 0.340 f180–215, max 0.658 @f198) while the
  smile collapses to 0.004 — the tracker reads the CLOSED-LIP SMILE
  as a pucker (lips pressed together + smile lost). The STUDY is
  explicit the source's final pose is a closed-lip smile.
- **Fix:** mouthPucker + mouthFunnel zeroed f180–215 in the build
  script; the clip was patched directly (verified: exactly 72 diffs,
  36 frames × 2 channels, all f180+, nothing else changed — backup
  `clip-twohand-iter4.json`, sha256
  `c96ed136397b6b84544fc4350bf2e72cf5691936b0d34a5bea9909e316c01424`).
  Smoke4 f202: the pucker is GONE — lips together in a soft line,
  slightly upturned, no teeth, no "o". Gentle closed-lip smile. PASS.
- **Final clip sha256
  `758dc74ad819810e25b19fa8b8565e6f5ee62f8d604dcd52c40ea809ff6f39b7`**
  (iteration-4 wrists + iteration-5 pucker fix; f0–179 byte-identical
  to the iteration-4 clip, so profile11's measures stand for the hook
  beat).
- **Profile11 verification (final, hook beat):** tip–corner median
  f0–155 **R 1.8 mm / L 1.7 mm** (mean 2.2/2.4, max 14.1/13.1 at f155
  only); f0 0.3/0.3, f72 1.5/1.4, f142 2.9/3.5, f149 7.2/9.2, f155
  14.1/13.1. Gap/W f0 0.31, f72 0.35, f142 0.34, f155 0.39, f156 0.38
  (source 0.37).

## Smoke frames (own-eyes, final)

- **f0 / f72 / f142:** both index fingers at the corners (right
  clearly hooked in; left at the corner's edge at f142 — measures
  2.9/3.5 mm, ON the corners; the visual read is weaker than the
  number at f142, partly the head angle). Mouth wide rectangle,
  lateral pull reads, NOT a jaw-drop oval. Tongue pink, in time.
- **f156 (iteration 4):** wide flat opening, fingers at the corners,
  chin dropped moderately — a wide rectangle, not a gawking oval.
- **f170:** hands gone (released, out of frame), mouth closing. The
  release reads clean.
- **f202 (iteration 5):** closed-lip line-smile, no pucker, no teeth.
- **Wide f72:** full figure — arms raised, hands at the face, mouth
  wide; GP pieces restored in skin, no white triangle.
- **Eyes:** slight cross-eye / inward gaze — the v2 residual
  (conjugate gaze, no vergence); Lane 2's job, not this lane's.

## VM restart + full capture (2026-11-17 ~01:38 EST)

The VM restarted during the first full-capture attempt (uptime 1 min
on re-check; /tmp wiped to 0% — the harness copy was lost with it).
No frames were lost from the lane: every lane file is in the home
dir and hash-verified (clip `758dc74a…`, all 10 profile measures
intact). The harness copy was rebuilt from the v2 hook-www + the lane
files (clip + index shas re-verified matching). The full 216f face-cam
capture is running in 60-frame chunks (resumable — the script skips
existing frames >20 KB); the post-restart CPU herd (load 26) is
making it slow (~25 s/frame at the start, improving as the load
subsides). The side-by-side proof video is assembled from the source
reel (release `honeybebou-face-20261117`, sha `e53b3008…`) and the
Adri capture, same pattern as the v2 side-by-side.

## Cross-lane notes (Lane 5 — Universal Contact, PR #258 merged)

- **Driver bug — FIXED in this harness, not gated.** The v3
  `mouthLowerDown` driver moves the lower lip BACKWARD, not down
  (found by measurement in this lane, 2026-11-17: the lower lip's
  parent `lowerFaceRig` is rotated ~67° about X, so parent −y in head
  space is (0, +0.388, −0.922) — up and back; the commanded down-move
  produced a lipLow delta of [+1, +2, −6.4] mm). The two-hand harness
  (`index-twohand.html`, L/R drivers) offsets along the parent-space
  DOWN vector (0, +0.388, +0.922) instead — verified by code (offsets
  proportional to the DOWN vector) and by measurement (f0 lip gap
  20.4 mm → 32.7 mm after the fix). Lane 5 recorded the bug as a
  driver-correctness gate in CONTACT-CONTRACT.md; the v3 harness
  generally still carries it — that is the shared contract's call,
  not this lane's. This lane's deliverable does not carry the bug.
- **Measurement context.** Lane 5 measured this lane's clip (frozen
  build) + harness: iteration-2 converged (tip–corner R 2.7 / L 2.8
  mm), and consumed the L-palm conjugation method and the jaw/gape
  findings. The final numbers here (profile11) supersede:
  tip–corner R 1.8 / L 1.7 mm. The v2-drive lower-teeth numbers are
  CONTAMINATED (35/157f, −5.26 pinned) because that clip's jaw is the
  composite-gape proxy (median 0.92) vs true jaw mean 0.033 — this
  lane's two-hand clip (jawOpen_mp, calibrated) is the authoritative
  geometry.
- **Blocker state (exact).** The VM write flicker that blocked
  profiles 4–5 CLEARED 2026-11-17 ~01:00 EST and has not recurred;
  the browser has worked continuously since. The VM restarted ~01:38
  EST during the first full-capture attempt (/tmp wiped; the harness
  copy was rebuilt from the v2 hook-www + lane files, shas
  re-verified; no lane files lost). The full capture runs in resumable
  60-frame chunks and is slow only because of post-restart CPU
  contention — not because of the flicker or a browser failure.

## Proof video

Pending the full capture (see above). When it lands, the side-by-side
(source left, Adri right, 1686×720, 216f, 30 fps) goes on the release
`honeybebou-twohand-hook-20261117` and this report is updated with its
sha256 + the gate table.
