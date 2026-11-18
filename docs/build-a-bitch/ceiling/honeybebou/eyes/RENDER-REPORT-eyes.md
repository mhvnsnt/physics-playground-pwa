# Lane 2 — Eye + Iris Mocap (per-eye vergence): Render Report

**Program:** Honeybebou new-model program (coordinator `~/workspace/_honeybebou-newmodel-20261117/`).
**Lane workdir:** `~/workspace/_honeybebou-newmodel-20261117/eyes/`.
**Date:** 2026-11-18 (build) / 2026-11-17 (source reel).
**Proof model:** Adri — THE proof model for the mechanics per the owner FINAL SPLIT
(2026-11-17 ~19:24–19:25 EST). The drive is model-agnostic (same format as
`drive.json`, extended) so it ports to the new G8F Honeybebou model once it exists.
Adri's tongue stays pink; nothing about Adri's tongue was touched.

## What was built

Per-eye iris tracking + a vergence channel + a drive that rotates each eyeball
independently — the thing v2 lacked (v2 had conjugate gaze only, so the cross-eye
did not read).

- **Ground truth is brown-iris color segmentation fused with MediaPipe iris
  landmarks**, arbitrated by brown-disc score. MediaPipe iris landmarks and ARKit
  `eyeLook` CLAMP at the extremes and this is why v2 showed conjugate gaze: at
  f8 the B-eye iris landmark (473) sits in the middle of the white while the real
  brown iris is hard against the inner canthus (verified on 3x magnified crops).
  ARKit shares the failure (OutL 0.68 @f2 says B looks OUT when it looks IN).
- **Drive:** `drive-eyes.json` = `drive.json` + an `eyes` block per frame
  (`yaw_deg`/`pitch_deg` per eye L/R, `vergence_deg`, `conj_yaw_deg`,
  `conj_pitch_deg`). Same format, extended, never a second schema.
  Conventions: yaw+ = iris image-right, pitch+ = iris up; inward_A = +yaw_A,
  inward_B = −yaw_B; vergence+ = convergent. Eye A = image-left (iris 468 /
  ARKit Right); eye B = image-right (iris 473 / ARKit Left). Neutral = MEDIAN
  over the final pose f180–215 (A u −0.0415, v −0.0185; B u −0.0468, v −0.0080).
- **Cleanup (W5 pipeline, PR #203):** pop repair BEFORE filtering (incl. a
  pop-into-hole rule: a jump >12° leading into a ≥3-frame hole is bad measurement
  and is holed, not bridged — the f58 B +46° jump poisoned the v3 squint bridge);
  gap fill (linear interp); One Euro on quaternions, profile finger 2.5/0.15,
  vector amplitude retention **0.958** (gate ≥0.90 PASS; gentle 4.0/0.15 scored
  0.966 but the finger profile was chosen per the W5 gate procedure — see
  `eyes-metrics.json` for both trials).
- **Visibility gates (a squint sliver is not data):** blink >0.25 (expanded
  −3/+8 frames — the lid-closing/reopening corrupts the centroid), lid h/w <0.07,
  disc score <0.50, iris area <120 px in both seg methods. Coverage kept:
  A 131/216, B 141/216 measured; holed A f48–99 (squint cluster) + f121, f154–167,
  f178–195; B f59–95 + f7, f9–12, f110–111, f154–167, f178–194. Long bridges are
  flagged, not hidden (see `eyes-metrics.json` `holed_frames`).
- **Clip:** the v2 clip with ONLY the eyeLook channels replaced by the
  iris-measured yaw/pitch (channels = iris radians / 0.30, the harness driver
  gain; values >1.0 are intentional — the canthus cross reaches 2.35 units =
  40.4°, while ARKit's nominal 0..1 range only encodes 17.2°; the drivers apply
  w raw, no clamp — verified by reading `buildDrivers()`). Non-eye channel diffs
  vs the v2 clip: **0**. Max |eyeLook| 2.35 (f0 B). Harness change (shared file,
  additive): `cam=eyes` preset added to `render/hook-www/index.html`
  (pos (0,1.60,0.55), lookAt (0,1.60,0)); default behaviour untouched.

## Measured vergence (degrees, from `drive-eyes.json` / `eyes-metrics.json`)

| Beat | vergence mean | inA | inB | note |
|---|---|---|---|---|
| f0–47 (hook, tongue out) | +7.4 (max +30.5) | −4.8 | +19.6 | beat-1 cross, B-driven |
| f48–59 (retract) | −12.8 | −20.7 | −4.9 | A BRIDGED f48–99 |
| f60–71 (widest mouth) | −8.0 | −14.8 | −1.2 | BRIDGED (squint) |
| f72–95 (tongue out, squint) | −6.7 | −5.8 | −7.6 | mostly bridged |
| f108–143 (tongue out + wiggle) | −3.3 | −9.8 | +3.2 | swap region |
| f144–155 (hands emerging) | −8.9 | −7.1 | −10.7 | |
| f156–179 (RELEASE, eye roll) | −5.0 | −1.1 | −8.9 | roll + slight divergence |
| f180–215 (final pose) | **+0.3** (max +3.8) | +0.9 | −0.3 | eyes on camera |

Key frames: f8 verg +19.6 (inB +34.0); f12 verg +21.3; f127 verg +1.5
(inA +5.0, inB −2.0 — the swap: A in / B centered); f142 verg −10.5;
f178 conj. pitch +3.6 (pitA +4.5, pitB +2.7); f200 verg +3.3.
Jerk RMS: A yaw 12.7→3.1, B yaw 16.4→4.0, A pitch 5.9→1.4, B pitch 4.4→1.0.
Ranges: A yaw [−24.4,+20.5], B yaw [−40.4,+15.7] (B −40.4° is the anatomical-limit
canthus cross at f0–8, full-disc validated, score 0.99–1.0 — NOT an artifact).

## Proof video (own-eyes gate)

`proof/honeybebou-eyes-side-by-side-20261117.mp4` — 1280×1442, 216 frames,
30 fps, 7.2 s. Top = source eye-band crop (per-frame landmark bbox, 16:9,
undistorted); bottom = Adri eyes-cam, 1:1. Also `proof/honeybebou-adri-eyes-20261117.mp4`
(Adri only) and `proof/honeybebou-eyes-filmstrip-20261117.png` (12 frames).

Gate method: filmstrip (every 18f) + both contact sheets (every 6th frame,
all 36) + full-size stills at f8, f12, f127, f178, f200 + 2x magnified roll
strip (f156/162/168/174/178) and final-pose strip (f190/200/210). Every 6th
frame of the whole video was looked at; no blank or broken frames
(Adri frame sizes 368–522 KB, median 501 KB; 216/216 good).

### Verdicts per beat

- **Cross-eye f0–47: PASS.** Reads strongly. f8/f12 full-size: Adri's image-right
  eye (B) iris hard at the inner canthus, image-left eye (A) centered — exactly
  the source. L/R mapping verified correct (not mirrored).
- **Cross-eye f108–143: PASS.** The swap reads: at f127 Adri's image-LEFT eye
  (A) is turned inward while the right eye (B) is centered — the opposite eye
  from beat 1. This asymmetry is the thing v2 could not show at all.
- **Eye rolls f156–179: PARTIAL.** Direction correct and the irises visibly rise
  through f156→f178 on the 2x strip (brows lift, eyes widen), but the magnitude
  is about half the source's — the f178 still reads as up-gaze rather than a
  dramatic roll. Mechanism (measured, not guessed): the iris-center pitch during
  the roll is genuinely small (pitA +4.5°, pitB +2.7° at f178; lid-fraction
  check: source iris sits 7.2% of the opening higher at f178 than at f200 for
  eye A, 1.8% for eye B). The source's dramatic roll look is mostly lids/brows/
  head, which are ARKit-driven and already at v2 levels. No pitch gain was
  applied: inflating the measured rotation to match the look would be
  fabrication, and a blanket gain would corrupt beat 1 (pitch already +21.7°).
  Follow-up (not this lane): the remaining roll magnitude lives in the lids.
- **Eyes return to camera f180–215: PASS.** Centered and steady on the magnified
  f190/f200/f210 strip. The feared ±5–9° per-frame B-yaw wobble in the raw
  numbers does not read after the One Euro filter.
- **Squint/blink bridged regions (f48–99, f178–194):** no visible artifacts —
  the eyes are shut where the source's are shut, and the bridges never show a
  wrong-direction eye.

## Failures hit during the render (for the record)

- **Blank-render failure (~01:03–01:19):** a full 216-frame capture "completed"
  but every frame after f12 was blank (dark background + HUD, ~14 KB). Root cause:
  `/tmp` 96% full — Playwright put Chrome's temp profile in `/tmp`, the GPU
  process broke, WebGL context lost, canvas empty while JS/measures kept running
  (the trap: measures looked normal). The hook lane hit the same failure and
  fixed it with TMPDIR→workdir. Fix applied to `capture_eyes.py`: TMPDIR =
  `eyes/tmp/` (home disk) + a startup probe that logs `webgl context lost:` and
  refuses to capture on True. Verified: context False, frames back to ~510 KB.
- **OOM kills (2):** the renderer target crashed twice under machine-wide memory
  pressure (other lanes running Blender + uploads + captures concurrently).
  Mitigation: 20-frame then 10-frame chunks, fresh browser per chunk; all 216
  frames landed. A background chunked run was also SIGTERMed once at ~13 min
  (cause unknown — the script is resumable, so the run continued from frame 43).
- **`/tmp` wipe (~01:56):** my extracted reel frames + `iris_fused2.json` were
  wiped by pressure cleanup mid-lane. The side-by-side was re-based on the v2
  lane's surviving reel frames (`/tmp/honeybebou-reel/frames/f%04d.png`,
  405×720, 1-based); the iris numbers come from `iris-track.json` in this
  workdir (never in /tmp). Nothing was re-derived from scratch.
- **Exec child-process writes are intermittently EPERM-blocked** on this VM
  (waves of minutes; disk is fine, 50 GB free). Workarounds used: file tools
  always work; python retry loops around dumps; symlinks instead of copies.

## Files (sha256, local — read back from main after merge per the checklist)

- `eyes/drive-eyes.json` — 986d7a8a843bbbd3f39d63e8666c72ecf8192cfefc3074ccefe19b5e958a0a9a
- `eyes/eyes-metrics.json` — bf666c6ff090fe9cfe95d79450e279e0dafd606cee2cfd9dd6cdae6abcd57ce6
- `eyes/iris-track.json` — d17c12d17b4b2addbcc8a1c6d5f6556d41d781cf7a0b338816e1a2b5ca04dff2
- `proof/honeybebou-eyes-side-by-side-20261117.mp4` — 0ddcd977e01e46b9b0496014fa26921c695460b2b181cacc1a74f835dc480c13
- `proof/honeybebou-adri-eyes-20261117.mp4` — 53c23a5f4407bd1e783b9e605c57707f4ffe8f87a396bd097f77509faf5f255e
- `proof/honeybebou-eyes-filmstrip-20261117.png` — 76d765c89380bce109491562d2039237f93e6aa1a9abd72c3fd3189948a1e431

## What is live vs baked (honest)

- LIVE: per-eye eyeball yaw/pitch + vergence, driven every frame from the
  iris-measured drive through the existing harness eye drivers (no harness fork
  except the additive `cam=eyes` preset).
- BAKED / carried over unchanged from v2: face blendshapes, lids, brows, jaw,
  tongue, head, arm/hook (non-eye channel diffs vs the v2 clip = 0).
- The drive is model-agnostic (degrees in head space + vergence channel) and
  ports to the new G8F model unchanged.
