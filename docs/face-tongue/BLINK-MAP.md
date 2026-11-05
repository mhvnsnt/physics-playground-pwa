# BLINK MAP — game-wide, from files + tracked data

Jay's order (2026-11-04): none of the models blink right now — fix that.
Jay's correction, same job: eyelids must be tracked with mocap. The game
blink driver is built from REAL tracked eyelid data, NOT authored timing
invented from scratch. Authored fill only where tracked data genuinely
gaps, labelled as authored.

## 1. Measured blink timing (tracked eyeBlinkLeft/Right)

Method: mean(eyeBlinkLeft, eyeBlinkRight) per detected frame, hysteresis
episodes (rise >= 0.40, fall < 0.25), counted when peak >= 0.50 and
duration <= 1.0 s. Longer episodes are sustained closures, reported
separately, never counted as blinks. Times come from the CSVs' own `t`
column (seconds), not from assumed frame rates.

Source videos (all with >= 20 s detected face and >= 5 blinks):
video022 (95 blinks), video153 (38), video018 (33), video139 (33),
video050 (18), video154 (16), video056 (14), video016 (14), video052 (14),
video156 (11), video140 (7), video328 (7) — 300 closures, 223 events.

Excluded as atypical (real, but not natural blink behaviour): extreme
close-up / eye-roll videos 143 (max blink 0.62, 0 blinks in 15.2 s —
sustained closure/roll), 168, 170, 162, 157.

Measured, pooled:
- Closure duration: median 0.167 s (IQR 0.133–0.333 s)
- Close phase (rise to peak): median 0.034 s — one 30 fps frame, i.e.
  the SAMPLING FLOOR; the true close is at or faster than this.
  Driver uses 0.05 s.
- Open phase (peak to fall): median 0.133 s (IQR 0.100–0.200 s)
- Inter-event interval: median 2.17 s (IQR 1.27–4.20 s)
- Closures per event: 76% single, 17% double, 8% triple+ (mean 1.35)
- Gap inside a multi-closure event: median 0.266 s (IQR 0.133–0.40 s)
- Pooled rate: ~22 closures/min, ~16 events/min of detected face time
  — talking/posing performance footage, NOT resting; labelled as such.

Sensitivity note: a stricter peak >= 0.70 threshold drops video022 from
95 to 21 blinks — MediaPipe rarely peaks above 0.70 on a normal blink,
so 0.70 undercounts and 0.50 is the faithful threshold. A peak >= 0.40
threshold gives similar counts to 0.50 (video022: 108, video153: 34),
so the pooled numbers are not threshold-fragile at 0.50.

Per-video rates vary widely (10–40 closures/min) with content — talking
and posing blink faster than resting. The driver samples the pooled
distribution; it does not claim a resting rate.

## 2. Blink driver (staged game)

`~/workspace/integrated-rebuild/modules/idle-life.js`:
`MEASURED_BLINK_STATS` (the numbers above, with sources) +
`createBlinkDriver()` + `createLifeDriver(..., { blinkTargets })`.

- State machine: idle → closing (0.05 s) → opening (0.133 s) →
  gap (0.133–0.40 s) → closing … → idle. Event size weighted from
  measured shares (76/17/8). Interval sampled from the measured IQR
  (1.27–4.20 s).
- Expression contract: the driver returns a lid value 0..1 while
  blinking and `null` otherwise. `null` means "expression owns the
  lids" — the blink overrides lids briefly, then the expression
  resumes. It never fights the expression driver.
- Interface is control-type agnostic: the 3D layer maps the 0..1 value
  onto morphs (Adri FACS blink, Jessy `Blinks`) or bone rotations
  (eyelid bone sets below). The driver itself invents no morph/bone.
- Verified by node test (seeded): 20 events in 60 s, single closures
  0.17 s (= measured 0.167 s), multi-closure events 0.5–1.0 s,
  intervals 1.5–5.1 s, peak 1.0 reached, nulls outside blinks, trace
  shows fast close (0.05 s) and slower open (0.133 s).

## 3. Rig-motion idle template

`~/workspace/rig-motion-pass/pose_idle.py`: shapekey blink changed from
two blinks per 48-frame loop (60/min) to ONE blink event per loop with
the measured profile (close frame 11→12, open frames 12→16, ~0.21 s vs
measured median 0.167 s, IQR up to 0.333 s).

LOOP-RATE LIMIT, stated plainly: a repeating 2 s loop blinks 30/min,
above the measured 16 events/min — the loop format cannot hold a
2.17 s median interval. The game driver (non-looping) uses the true
measured intervals; the template uses the measured closure PROFILE
only. No finished clips were re-rendered in this job.
Bone-eyelid keying in the rig-motion pass is OWED: the template keys
blink shapekeys only; per-rig eyelid-bone rotation axes need the same
calibration the face-proof work does, and are not guessed here.

## 4. Per-model blink controls

Status key: NAME-MAPPED = control name parsed from the file (GLB JSON
or Blender dump) but blink deformation NOT yet drive-verified on that
model. DRIVE-VERIFIED would require rendering the lids closing on that
model — only Qhala's face in general has a rendered drive proof, and
it did not include blink. No model below is claimed drive-verified
for blink. Nothing is faked by scaling eyes or darkening textures.

| Model | Type | Blink control | Status |
|---|---|---|---|
| Adri | Bone + original morphs | Bones: eyelidUpper/Inner/Outer.L/R + eyelidLower/Inner/Outer.L/R. Morphs (ORIGINAL blend only, phone GLB has 0 morphs): facs_cbs_EyeBlinkLeft/Right_div2 | NAME-MAPPED (both routes); morph route needs a re-export to reach the phone file |
| Original Kiriko | Bone (Genesis + Rigify) | Genesis: lEyelidUpper/Inner/Outer + lEyelidLower/Inner/Outer (L/R mirrored). Rigify approx exists in original; shipped GLB is Genesis-only | NAME-MAPPED |
| Qhala | Bone (Rigify) | eyelid_upper_master + eyelid_upper_01–05 + eyelid_lower_master + eyelid_lower_01–05, per side | NAME-MAPPED |
| Daldri | Bone (Rigify + metarig) | lid.T.L/R + lid.T.L/R.001–003, lid.B.L/R + lid.B.L/R.001–003 | NAME-MAPPED (shipped GLB; metarig names work-blend verified, not shipped) |
| Conduit | Unknown | No GLB on disk to scan; original is `Conduit Model.blend` only, not opened in this job (Blender contention) | OWED — scan original blend for lid/blink bones |
| Melanie Hazelton | Bone (by name) | blink.L, blink.R, eyelidupper.L/R, eyelidlower.L/R — found ONLY in the failed-unverified export `failed-unverified-2026-11-03/exports/melanie_phone.glb` | NAME-ONLY, from a FAILED-UNVERIFIED file — must be re-verified from a clean file before use; never presented as a fixed model |
| Jessy | Morph (bilateral) | Morph `Blinks` (no per-side blink key); `Happy Eyes` is a closed happy-eye shape, not a blink | CANDIDATE — deformation unverified; bilateral only |
| Kasumi | Bone | `head eyelid upper left/right`, `head eyelid lower left/right a/b` | NAME-MAPPED (GLB-only; 350 MB original not re-opened) |
| Chun-li Summer | Unknown | No GLB on disk; original is `Chunli Summer.blend` only, not opened in this job | OWED — scan original blend for lid/blink bones |
| Pond | Bone (224-bone original rig) | Head_eyelid_left/right upper_1a–1d, lower_1a–1d, inner, outer | NAME-MAPPED (uses pond_boots.glb, not the shipped 52-bone file with 0 face bones) |
| Rahkasa | Bone | uppereye01–03 + lowereye01–03 + eyelash01–06, per side | NAME-MAPPED |
| Madelyn | NONE in measured file | No eyelid bones in the measured GLB; 0 morphs in measured files; no Madelyn original blend found on disk | OWED — author a blink control or leave honestly unmapped; the 92-morph claim is UNVERIFIED, not fact |
| Lestya | Unknown | No file located in bounded search | OWED — locate file first |

## 5. Proof

Local-capture screenshots/video of Adri, Kiriko, and Qhala blinking in
the staged select (eyes closed mid-blink + open) — see the proof
section of this job's final report for file paths. If capture proves
unobtainable here, the map + driver above still stand, and the capture
is reported as owed, not faked.

## 6. What still cannot blink, and why

- Madelyn: no blink control in any measured file — needs an authored
  control (sibling face work) or stays still-eyed, honestly.
- Conduit, Chun-li Summer: original blends not opened in this job —
  blink unknown until scanned.
- Melanie: only a failed-unverified export names blink bones — needs
  a clean file before any claim.
- Jessy: bilateral morph only, deformation unverified — blink may read
  as both eyes together, which is correct for a blink, but the morph's
  closed shape is unverified.
- All bone-blink models: rotation axes/directions for lid bones are
  NOT calibrated in this job — the driver outputs 0..1 and the 3D
  layer must map it per rig (same calibration the face-proof work
  does for jaw/tongue). A 0..1 value applied to a wrong axis is not
  a blink, and is not claimed as one.
