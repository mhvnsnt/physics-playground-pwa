# Video references — vertical AND horizontal

Staged only. Nothing pushed, no live file touched, no Blender render run.
Extends `~/workspace/mature-faces-actions/CATALOG.md` (31 entries),
`ACTS-CATALOG.md` (40 motions + 1 method), `COVERAGE.md`, `SOURCES.md` —
it does not replace them. Frame ranges below come from those audits'
measured REPORTs/CSVs, never from memory.

## What "vertical" and "horizontal" mean here (both readings, covered)

1. **Orientation** — vertical = portrait (taller than wide), horizontal =
   landscape (wider than tall). Measured by ffprobe on the original mp4
   in each video folder (not the H.264 working copy, not an overlay).
2. **Depth and breadth** — vertical = deeper per entry (every study
   angle on one clip), horizontal = wider coverage across all groups.
   A clip is only called "studied" when it has been read in all ten
   study angles (below). Most library clips have been read in 3–5.

## Orientation audit — measured result

- Folders scanned: 278 (`videoNNN` under `~/workspace/video-mocap/`).
- Folders WITH a video file measured: **147**.
  - **Portrait: 145 (98.6% of measured)** — dominant resolutions:
    720x1280 (86), 1080x1920 (24), 1440x2560 (10), 576x1024 (6),
    540x960 (5), 1152x2048 (4), others (10).
  - **Landscape: 1 (0.7%)** — video 165, 1280x720, 8,703.915 s
    (2h25m), 1,034,488,314 B. Contents UNKNOWN (probe killed mid-run
    in an earlier job). Never run full mocap blind on it; a short
    sampled probe (first/middle/last minute) is the next step, and
    only after Jay confirms that is worth the time.
  - **Square: 1 (0.7%)** — video 051, 720x720.
- Folders WITHOUT a video file: **131** — these are failed videos
  (174–210 FDown queue, 212, 167), in-flight batches (219+, 334+),
  or claim-only folders. Their orientation is UNKNOWN, not zero —
  they are not counted in either column.
- Audit files: `orientation_audit.jsonl` + `orientation_audit_par.jsonl`
  (merged by `scripts/check_orientation.py`, deduped by video).

### What orientation changes for tracking

- **Portrait helps faces, hurts bodies.** A face close-up fills a
  portrait frame, so blendshape channels peak high (143: pucker 0.98,
  brow 0.99). The same framing crops feet, hips, and often hands, so
  body widths and full-body rhythm are NOT measurable (143, 168, 170,
  211, 213, 215, 216 are all head-and-shoulders — body NOT MEASURABLE).
- **Portrait hurts two-person acts.** Two bodies side by side do not
  fit a portrait frame; one body is cropped or occludes the other,
  and the single-subject tracker picks the lead and drops the rest
  (183: hip-centre x range 0.195–0.770 = subject switching, not motion).
- **Landscape is what acts need and what we do not have.** A side-view
  two-person rhythm clip, a kneeling act with the face visible, an
  arching clip with room to move — all of these need horizontal room.
  Landscape act clips are therefore OWED, not optional.
- **Tilt is not orientation.** Video 211 is a TILTED portrait car
  selfie: it tracks fine (face 165/165), but head-orientation reads
  include the camera tilt. Record the tilt; do not correct it away
  silently. A clip stored sideways must be normalised to upright
  BEFORE tracking, or pose y-axes invert — a rotated input is a
  tracking error, not a result.
- **Resolution is not quality.** The 576x1024 FDown recoveries track
  as well as 1080x1920 for pose/face (video 148: actual 576x1024,
  full tracks). What breaks tracking is framing + light + occlusion,
  not pixel count: 214 (1080x1920, masked extreme close-up) yields
  face 0/334.

## The ten study angles (vertical depth — every clip, every time)

1. **Pose** — 33 landmarks, joint trajectories, hip-centre rhythm.
2. **Face blendshapes** — 52 channels, peaks + timing (not just maxima).
3. **Eyes** — gaze direction + blink episodes (rate, duration,
   double-blinks — the mocap blink source, per the 2026-11-04 rule).
4. **Lips** — pucker/funnel/roll/press as a separate read from jaw.
5. **Hands** — 2x21 landmarks, phase timing (when hands move vs the
   body rhythm), gaps labelled framing/occlusion, never filled.
6. **Segmentation** — mask widths per region (shoulder/chest/waist/
   hip/thigh/calf), thigh gap, buttock visibility (NOT VISIBLE where
   the angle does not show it).
7. **Depth estimate** — relative depth only (Depth Anything V2 SMALL),
   used as a shape cue, never as metres.
8. **Optical flow / rhythm** — cycle rate (cycles/s) from hip-centre
   or jaw oscillation, phase 0–1 per frame, tempo shifts.
9. **Jiggle proxy** — detrended width/landmark oscillation (see
   JIGGLE-VOLUME-MASS.md), per region, with glitch outliers counted.
10. **Frame check** — the human eye on check frames, because the
    tracker under-reads (170 eye roll 0.38 vs visibly full roll;
    162 detector drops at the f323 tongue peak — key by hand).

## Per-group best references (horizontal breadth)

### Face singles + combos (CATALOG.md F/C groups) — PORTRAIT, deep
- All-rounder: **143** (1152x2048 portrait, 457f) — pucker 0.98@442,
  funnel 0.76@44, jawOpen 0.87@367, browInner 0.99@389, smile 0.95@174.
  Study angles done: pose (head only), face, eyes, lips, hands 6/457
  (framing), segmentation (shoulders only). Missing: body, depth,
  jiggle (no body in frame).
- Eye roll + jaw: **168** (1080x1920, 431f) — jawOpen 0.91@332,
  lookUp 0.84@179, sustained section ~f257+ (tongue visible, NOT in
  CSV). BrowDown 0.42/0.54 — the only strong brow-lower source with 157.
- Laugh: **170** (1440x2560, 411f) — jawOpen 0.77@327, smile 0.69,
  squint 0.67. Caveat: lookUp channel under-reads (0.38) — frame-check.
- Held pout: **147** (720x1280, 173f) — pucker 0.77 sustained,
  browInner 0.91, jawOpen max 0.05 (mouth closed in the pout).
- Lip suck (only source): **151** (1080x1440, 160f) — rollLower
  0.87@116, press 0.73, pose + hands 160/160, hip sway + pout pairing.
- New batch face additions: **211** (1440x2560, tilted, tongue-out
  visible not tracked, pucker 0.95), **213** (sustained closed-eye
  smile, pucker 0.90), **215** (best side-eye glances, pucker 0.97),
  **216** (sustained smile, B&W filter does not break tracking).
- Backfill pool all-rounders (portrait, full-frame face): **022**
  (pucker 0.98, jaw 0.82, brow 0.99, lookUp 0.98, smile 0.99),
  **050**, **125**, **018** (1,831 frames).
- OWED (no reference in any orientation): cheek suck, cheek puff,
  cheek raise, nose wrinkle (dead channels — see CATALOG.md);
  tongue in any form (visible in 168/143/147/158/162, measured in 0);
  lip bite isolated; held half-lid; clean rhythmic head bob;
  head tilt back.

### Head/body actions (CATALOG.md B group) — PORTRAIT, mixed depth
- Hip sway/grind: **152** (1080x1440, 210f) — rear-view gym hip sway
  f70–209, pose 207/210; **151** (sway + pout + hands); **333**
  (1080x1920 bedroom sway); **153** (living-room dance sway);
  **161** (patio posing + short walk toward camera).
- Arching: **135** (720x1280, arching ROM); **152** bent-over-to-
  standing sequence. Arch + face pairing: OWED (no clip has both).
- Kneeling: **169** (kneeling hip-mobility, face 0), **142**
  (kneeling stretch). Kneeling + face pairing: OWED.
- Hand placement: **151** (160/160), **158** (hand at hair),
  **162** (hand at head, early frames). Face-close-up hand gaps are
  framing, not failures.
- OWED: kneeling + face, arching + face, head tilt back (any clip).

### Solo acts (ACTS S group) — NO REFERENCE in any orientation
- No dedicated solo-act clip is verified anywhere in the library.
  Seated posing (145, 179) is posing, not an act. Kneeling stretches
  (169, 142) are stretches, not acts. S1–S6 all OWED; the clip spec
  is: seated, frontal, face visible, 30+ s, one subject — the
  face-visible requirement is the whole point (a body-only solo
  clip repeats the 169 mistake: pose 452/452, face 0/452).
- Landscape need: a solo act in landscape would give full-body
  framing + face in one shot. No landscape solo clip exists.

### Penetrative acts (ACTS P group) — NO REFERENCE in any orientation
- No facing, rear, or side penetrative clip is verified anywhere.
  Closest structural references (NOT act coverage): **137** (two
  women facing each other dancing, side profile, face 0/182 —
  rhythm reference only), **145** (two women, foreground lead only,
  face 3/193), **179** (two women, one subject tracked, second
  woman NOT tracked), **183** (three women, tracker switches
  subjects — group layer only, never single-subject motion).
- Landscape need: CRITICAL. A side-view two-person rhythm clip
  (P3 + P4 + P5 in one shoot) basically requires landscape. OWED.
- Method (P6) is the deliverable until a clip exists: split by cut,
  verify lead stability by hip-centre x range, record face coverage
  per segment, hand-key contact timing (labelled HAND-KEYED), never
  average two subjects (the 171 two-part rule, applied generally).

### Oral activities (ACTS O group) — PORTRAIT parts only, no full clip
- Jaw/lip/funnel parts are TRACKED (143 jaw 0.87, 156 funnel 0.79,
  151 roll/press). The cheek parts are OWED everywhere (dead
  channel). No lemon fill/hold/release clip exists yet; the O1–O3
  phases are defined and the cheek proxy + hand-keyed object timing
  track are the build items, not new footage of the same kind.
- Oral mechanics that DO transfer from existing portrait clips:
  chew-adjacent jaw oscillation (talking clips — NOT chew data,
  labelled as such), straw-adjacent funnel (143/156), sour-adjacent
  squint + pucker (168/158). A transfer is labelled a transfer.
- OWED: the lemon clip itself (fill = jaw ramp + cheek inflation,
  hold = 2+ s plateau, release = jaw drop + cheek collapse + object
  stagger timing); a held cheek-suck clip (negative-direction test
  for the cheek proxy); a straw-suck clip (O6, defining channel dead
  until the proxy exists).

## What is OWED, in one list (orientation + angle)

1. Any landscape act clip (solo, two-person, kneeling+face,
   arching+face) — the library has exactly one landscape file and
   its contents are unknown.
2. Any square act clip (only 051 is square; it is not an act clip).
3. Cheek/nose/tongue data in ANY orientation (tracker-side fix, not
   a footage fix).
4. Face + body pairing clips in ANY orientation (kneeling+face,
   arching+face, solo+face, two-person+face) — body and face exist
   separately, never together, in this audit.
5. A sampled probe of video 165 (the only landscape file) — first,
   middle, last minute only — before any decision about it.
6. Depth-estimate angle on any clip (rank-6 tool not yet run on a
   library frame — the stub refuses to fake it; see PIPELINE.md).
7. RTMPose cross-check angle on 152/143 (rank-5 tool not installed
   yet — install script provided, cross-check reported against
   MediaPipe, never a silent replacement).
