# Honeybebou Face — Performance Study + Mocap + Adri Drive

Owner order 2026-11-17 ~17:20 EST. Source: Facebook reel 2375345066557785 by
Honeybebou, posted 2026-11-17 08:19 EST, caption "cosplay #clowngirl #ahegao".
1440x2560, AV1, 30 fps, 216 frames, 7.2 s. Repo release
`honeybebou-face-20261117`, reel.mp4 sha256
`e53b30083cc155f9ac802c5cca214695091a0e3e6adfd8ca85cbaf9212525e42` (pull-back
verified). This is the real-world version of the Adri finger-cheek hook beat
(fingers in the mouth corners + tongue out) — see STUDY.md.

## What was done

1. **Study** (STUDY.md): frame-by-frame breakdown of the 9-beat performance,
   measured mouth pull, tongue, eyes, and full face-paint/hair/collar likeness
   notes.
2. **Face mocap**: MediaPipe Face Landmarker (478 pts + 52 ARKit) + Hand
   Landmarker on all 216 frames (tracked.json), tongue measured by green
   segmentation (tongue.json), W5 cleanup (pop repair BEFORE filtering, gap
   fill, One Euro) into drive.json (v2). Retarget: retarget_honey.py,
   fix_drive.py.
3. **Proof video**: side-by-side reel vs Adri driven by the same performance
   (proof/honeybebou-adri-side-by-side-v2-20261117.mp4, 1686x720, 216f,
   30 fps, 7.2 s). Parent own-eyes gate: **PASS with stated residuals**.
4. **Likeness plan** (LIKENESS-PLAN.md): two tracks — performance on Adri
   (this lane) and the likeness model on DAZ G8F (separate build).

## The performance (measured)

The reel STARTS in the beat — the tongue is out from frame 0. Beats:
f0–47 tongue out + hook; f48–59 tongue retracts; f60–71 widest mouth, tongue
hidden; f72–95 tongue out again; f96–107 tracker blind (12f gap); f108–143
tongue out + wiggle, extension peak @f142; f144–155 tongue out; f156–179
release (tongue in, fingers leave); f180–215 final smile pose.
Key peaks (cleaned): jawOpen 0.602 @f156 (MediaPipe, before the gape fix);
mouthStretch L 0.888 / R 0.853; mouthSmile ~0.99 @f71–75; browInnerUp 0.849
@f202; eyeLookUp 0.558 @f178. The pull is LATERAL (fingers), not jaw drop.

## Mocap findings (measured, honest)

- Face tracked 151/216 (70%). Missing: f27–50 (24f), f96–107 (12f) +
  scattered singles. Gap-bridged (W5 stage 1).
- Hands tracked 9/216 (f153–161, release only). Palms out of frame during
  the hook — the Hand Landmarker cannot find them. The finger-hook drive
  reuses the landed W6 hook_hands clip — stated plainly, not re-tracked.
- tongueOut reads 0.000 all clip (MediaPipe gives no tongue). Tongue
  envelope measured by green segmentation: present 155/216f, extension peak
  @f142. The tongue is her real tongue, coated vivid green on top, pink at
  the edges — NOT a prop tongue.
- cheekSquint 0.000 all clip; eyeWide max 0.06 (negligible).
- W5 cleanup: pop repair FIRST (38 frames, 9 channels), gap fill 65 frames,
  One Euro face profile (2.0/0.10). Gains per retarget.py (jawOpen 1.30,
  stretch 1.05, blink clip-0.05*1.30). No AMP anywhere.
- Live 557-morph chain BLOCKED (no Adri source blend exists) — the drive is
  bone-based + FSMP/XPBD layers, NOT a live morph drive.

## Two defects found by the v1 render gate — and fixed

The v1 side-by-side (proof/honeybebou-adri-side-by-side-20261117.mp4, the
rejected record) failed its own-eyes gate on two defects in the retarget
data. Both were fixed in drive.json v2 (drive-v1.json preserved):

1. **Mouth gape FAIL f0–155.** MediaPipe jawOpen read ~0.00–0.14 through the
   beat (v1 jawOpen @f72 = 0.0424). Root cause: the gape is finger-pull, not
   jaw drop; ARKit-52 has no channel for it. The lip landmarks 13/14
   COLLAPSE onto the tongue when it is out (0–6 px apart at f12/f108/f144
   while the mouth is wide open), so landmark lip height is unusable.
   Fix: jawOpen re-derived as composite
   max(mouth-width 61↔291 normalised vs the 458 px final-pose baseline,
   tongue green presence /130000, MediaPipe jawOpen), One Euro smoothed.
   Original kept as jawOpen_mp. Verified: gape means f0–60 0.93, f60–72
   0.738, f108–143 0.855, f180–215 0.046.
2. **Head pitch FAIL after f162.** The transformation matrix itself reports
   pitch −17..−22° from f156 onward (raw matrix, verified) while the frames
   show the head UPRIGHT. Fix: pop repair on yaw/pitch/roll + sustained-step
   repair (ramp detected at f157, bridged from +1.7° @f154 to 0° upright,
   verified on the f180/f215 frames). Verified: pitch f180–215 mean 0.6°.

## Render v2 gate — PARENT OWN-EYES PASS (2026-11-17 ~23:50 EST)

Parent watched the whole v2 video (dense 36-frame filmstrip + full-res
f0/f72/f108/f180): (a) gape PASS (magnitude) — wide open with tongue hanging
out through the beat; (b) head pitch PASS — upright at f168/178/185/201/204,
the v1 ~19° back-tilt gone; (c) tongue timing PASS, read mostly PASS
(pink/flesh, not the source's green; dips inside the lip at f120; curls at
f72 re-emerge); (d) eyes PARTIAL — blinks/squints read, eye-roll @f178 reads
as gaze-up, cross-eye @f0 does NOT read (conjugate gaze, no vergence
channel); (e) finger hook PARTIAL — right-index only, corner drag 15–28 mm,
left corner unpulled, fingertip presses ON the cheek not INTO the corner
(single-arm harness limit); (f) no gross tongue clipping seen, collision
unmeasured (SDF off); (g) face in frame + textures PASS. Small residual:
final smile — Adri's mouth stays slightly open showing teeth vs the source's
closed-lip smile. Gape SHAPE residual: jaw-drop vertical oval vs the source's
finger-pull lateral stretch.

## Live vs kinematic (v2)

LIVE: FSMP cheek lattice (38 virtual bones, 122 patch verts, 0.42–0.47 N
poke), corner drive, all 47 mapped ARKit-52 drivers, jaw driver fed the
composite gape, eyes, W6 hand/arm. KINEMATIC: tongue (v3 TW push from
measured ext/wiggle) — **XPBD tongue is NOT live** (no bridge from Child B's
ESM step to the classic-script harness; even wired, protrusion is
kinematic-seeded and its residual −0.49..−1.22 mm fails the W8 ≥ −0.2 mm bar —
follow-up integration lane). Hands time-warped from the hook-test v3 clip,
NOT re-tracked from this reel. Harness change: none — clip.json swap only.
Capture: 4× 60-frame chunks, fresh browser per chunk, multi-process, port
8927; one exec-service restart mid-capture (chunk 2 killed silently at
~f163, resumed via the chunked script's resume path) and the same restart
wiped /tmp (reel re-pulled from the release, sha256 matched exactly).

## Likeness plan (summary — full plan in LIKENESS-PLAN.md)

Two tracks. Track 1 (this lane): the performance on Adri — the drive,
harness, and physics already exist for her; the proof shows Adri doing
Honeybebou's performance, not Honeybebou herself. Track 2 (separate build):
the likeness on DAZ Genesis 8 Female — real face morphs from reference
(the industry-standard way), biggest native pack ecosystem, gated on the
login-gated DAZ base unblock (same as W12/W13) + an ARKit-52→G8F mapping.
Face paint is a toggleable texture layer (Megami glam-hub pattern). Hair:
G8F curly pack or sculpt on the afro pattern + flower clips. Collar:
procedural pleats. Braces: teeth accessory. Body: not visible in the reel —
default, do not invent it. Reference: her public reel frames only (the
source filmstrip is in this PR; the 7 full-res key frames are in the lane
workdir). No paywall bypass, no contact, no scraping her other accounts.

## Files in this PR

- STUDY.md, LIKENESS-PLAN.md, HONEYBEBOW-REPORT.md (this file)
- tracked.json (2,130,289 B), tongue.json, drive.json (v2), drive-v1.json,
  metrics.json, metrics_fix.json
- track_honey.py, measure_tongue.py, retarget_honey.py, fix_drive.py
- proof/honeybebou-adri-side-by-side-v2-20261117.mp4 (3,651,371 B, sha256
  2ad3fa6384650dba45b6c7f21311f57e267942d95977e195f5bae6ba71754d44)
- proof/honeybebou-adri-face-v2-20261117.mp4 (1,101,933 B, sha256
  b02259cdf402fde89c351e5f954d0883b06c56e0c4016f394ffd73d8bcc46aa0)
- proof/honeybebou-adri-filmstrip-v2-20261117.png (1,396,338 B, sha256
  b8133109039f860b34c6246caaf0e2f094f214c349522b9d8d4fd50e3e4298a0)
- proof/measures-face-v2.json (231,607 B, sha256
  da4fcfbf1ca7ed481a0514056cdccea57cc065ebb81d34a76b1f08cceb738101)
- proof/RENDER-REPORT-v2.md
- proof/honeybebou-adri-side-by-side-20261117.mp4 (v1, REJECTED record) +
  proof/RENDER-REPORT.md (v1 report)
- source-filmstrip-small.jpg (source reel filmstrip, downscaled — likeness reference)

## Notes for the parent

- The render lane installed a working headless Chrome (curl from
  Chrome-for-Testing, 153.0.8010.12, in ~/.cache/ms-playwright/). The
  MEMORY.md note that the web glute-slap re-shoot is "BLOCKED (no working
  headless browser)" is now stale — that re-shoot is unblocked from the
  install side.
- /tmp is a 512 MB tmpfs and hit 100% during the first render's frame check;
  it was cleaned back to ~1–52%. The reel frames in /tmp are ephemeral —
  the durable source is the release.
- Workdir: ~/workspace/_honeybebou-face-20261117/ (CHECKPOINT.md).
