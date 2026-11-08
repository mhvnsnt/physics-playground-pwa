# FACS wiring — LANDING MANIFEST (PARTIAL: proof stills pending)

Status: tables + mapping code + unit tests are done and verified.
AU proof stills on Adri + Qhala are NOT yet rendered: the single-Blender
slot is held by the sibling Adri/Kiriko/Qhala 143 render job, and this
job waits for a free slot rather than running a second Blender.
This manifest will be completed (proof paths + viewed verdicts) when the
stills exist. Nothing below claims a still that does not exist yet.

## What is landed in this folder (staged, not pushed, no live-file changes)

- `facs_tables.json` — AU table (AU1–AU46 + gaze codes G61–G64), ARKit-52
  channel map, Adri channel→shape-key map (51 channels), Qhala
  channel→shape-key map (16 channels), Kiriko bone formulas.
- `facs_map.py` — forward (blendshape→AU) and reverse (AU→blendshape→model)
  mapping. Rules baked in: MAX-combine except AU28 mean; AU25/26/27
  magnitude-split from jawOpen (working convention); AU23/AU24 and
  AU33/AU34 shared channels flagged "shared"; AU43 sequence-only
  (sustained closure ≥ 6 frames @ 30 fps, else AU45 blink); eye rolls are
  gaze codes G61–G64, NOT AUs; intensity letters 0/A/B/C/D/E (working
  convention, not Ekman-certified).
- `build_tables.py` — table builder.
- `tests/test_facs_map.py` — 17 tests on REAL video-143 timeline frames.
  Verified this job: **17/17 pass** (brow raise frame 0, jaw split frame
  366, pucker peak frame 443, gaze-not-AU frame 138, tongue-absent frame
  443, unobserved AUs None, shared pairs, AU43 run 173–198, roundtrips,
  Adri/Qhala key mapping, intensity letters).
- `proof/facs_proof.py` — proof renderer (in-memory only, never saves the
  source blend; detaches shape-key action in memory so posed values hold).

## Tongue rule (do not fold into AU tables)

Tongue is NOT a FACS AU. `tongueOut` stays a separate channel.
AU19 is emitted ONLY when a tongueOut value is supplied; the tracker
CSVs carry no tongue column, so AU19 is None/unobserved for them —
never 0-by-default, never faked from jawOpen/pucker. The proof stills
do not set tongueOut and claim no AU19.

## AU proof stills — PENDING (to be filled in)

Planned poses, from `facs_map.aus_to_model` (verified by direct call
this job, before any render):
- Brow (AU1+AU2): Adri → facs_bs_BrowInnerUpLeft/Right_div2 + facs_BrowOuterUpLeft/Right;
  Qhala → "eyebrow up".
- Smile (AU6+AU12): Adri → facs_bs_CheekSquintLeft/Right_div2 + facs_bs_MouthSmileLeft/Right_div2;
  Qhala → "smile" (cheekSquint channels unmapped on Qhala — reported, not dropped silently).
- Pucker (AU18): Adri → facs_bs_MouthPucker_div2; Qhala → "pucker".
- Render spec: bright Cycles, textured, 512×512 face crop, 32 samples + denoising.
- Sources (read-only, never saved over): Adri `~/workspace/video-mocap/video143/animation/adri/adri_face.blend`;
  Qhala `~/workspace/qhala-frontback-work/qhala_armfix.blend`.
- Proof files (to be added): `proof/facs_adri_{brow,smile,pucker}.png`,
  `proof/facs_qhala_{brow,smile,pucker}.png`, each viewed before claiming.

## Known limits (honest, not hidden)

- `models/` and `proof/` were EMPTY at job start (checked 2026-11-05).
  No model copies were made into `models/`; proof renders read the
  source blends above in place.
- Qhala maps only 16 channels: AU9 (noseSneer) and cheekSquint have no
  Qhala head key and are reported as unmapped, never silently dropped.
- Adri `_div2` keys are half-strength morphs: key value = min(1, 2×channel).
- No Kiriko AU stills are owed in this job (Adri + Qhala only); Kiriko
  stays as bone formulas in the tables.

## Completion checklist

- [x] Tables + mapping code present
- [x] Unit tests 17/17 pass on real timeline frames
- [ ] AU proof stills rendered (Adri × 3, Qhala × 3)
- [ ] Each still viewed and verdict recorded here
- [ ] This manifest marked COMPLETE (remove PARTIAL header)
