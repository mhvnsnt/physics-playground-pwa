# HOOK-TEST — Adri finger-cheek hook, FSMP (2026-11-17)

Hook v3 clip (391f @ 30fps) run through the FSMP lattice + corner drive with the
W5-cleaned arm and the v3 tongue drivers. Owner order: show if it actually works
this time — cheek tent, arm/hand de-jittered, tongue sliding out over teeth/lips
with zero clipping.

**Status: VIDEO GATE PENDING — capture DEAD, not running.** The physics profile passes. The 4-cam capture died OOM 2026-11-17 ~12:39 UTC (single-process browser, ~25 frames/cam) and its successor relaunch also died; frames on disk are partial only (full 69 / wide 19 / face 22 / tongue 1 of 391 each; measures hold frame 0 only) and NO videos exist yet. `capture_chunked.sh` (30-frame chunks, fresh browser per chunk) is the prescribed resume path for the successor — do NOT re-run the single-process full-range capture. The own-eyes whole-video verdict per defect goes in §7 after the videos land. Nothing in this report claims a defect fixed until that gate is done.

## 1. What was tested (the five defects)

| Defect | Bar |
|---|---|
| Cheek stretch / tent | Finger hooks the cheek and the skin tents laterally like the source hook video (R2: corner +8.0 mm, patch +11.0 mm, patch > corner = tent gradient; source corner ~+7.9 mm) |
| Hand / arm jitter | Wrist/hand jitter down vs R2 (hook-beat world med 2.98 / p95 18.27 / max 26.52 mm) |
| Face accuracy | Corner + patch motion matches v3 (which nailed the R2 anchors) |
| Tongue clipping | Tongue slides out over teeth/lips with ZERO interpenetration |
| Full-body collision | No new collisions; breast settle from FSMP is physics, not a defect |

## 2. Harness (frozen after profile 3)

`index.html` = W10 proof harness + v3 clip application, 1280×720, 30 fps, 391f.
- FSMP lattice + corner drive REPLACE cheek corr on 5 bones
  (`lipCornerR`, `nasolabialMouthCornerR`, `nasolabialLowerR`, `cheekUpperR`,
  `cheekLowerR`). Corner drive = the clip's OWN corr on the 3 corner bones;
  `nasolabialLowerR` + `cheekUpperR` get NO kinematic motion (lattice only).
  Other corr bones stay kinematic (v3 application).
- Arm = v3 two-bone IK on the W5-CLEANED arm. Palm frame maps through the
  SOLVE-cam basis (clip cfg camOff z 0.7344), NOT the render camera, so the 4
  render cams never change the arm pose.
- Clip cfg applied: jawRad 0.65, camOff [0.005, 0, 0.7344],
  lookOff [0, 0.0067, 0.03].
- Tongue01–04 are DYNAMIC in `adri-fsmp.xml`; the harness `drive()`s all 4 tongue
  bones to clip-driven world positions pre-step (W10 pattern). FSMP tongue SDF
  handle DISABLED (`enableTongue: false`); collision via the
  `window.__tongueStep(frame, ch)` seam post-step. The shipped `tongue_step.js`
  is a STUB (`window.__tongueStep = null`) — the capture runs the v3 kinematic
  tongue. Child B's real XPBD step is in `tongue/tongue_step.js` (NOT wired in).
- Poke: force follows the clip's OWN lipCornerR corr magnitude —
  force = clamp(|corr| / 30 mm, 0, 1) × 0.6 N, gated to the hook beat [144, 356);
  direction = head-carried outward+forward (−1, 0, 0.3) via the head delta
  (W10 direction; 0.5 N → 8.58 mm tent in W10). The fingertip is glued to the
  cheek (wrist planted, arm rides the head), so fingertip travel CANNOT drive
  the poke — the corr-driven force replaced it (profile 1/2 finding).
- Cheek CPU skinning is HEAD-AWARE (delta in head frame,
  `M_k^head * B_k(rest)^-1`, exact under T_k ≈ T_head). FSMP lattice rides the
  head via head-local rest in `lab/core/fsmp.js`.
- Cameras via `?cam=`: full (0, 0.9, 3.5), wide (0, 1.0, 5.2),
  face (0, 1.58, 0.55), tongue (0.02, 1.50, 0.42).

Re-run notes: `Adri.glb` is NOT in this repo (sha256
`fda4424e70f68110b1f9bc1fac6ad7e80f888d7cee5ef67a71c4d70b63bbbf2a`, same file as
v3 — place it next to `index.html`). FSMP assets resolve via
`docs/build-a-bitch/ceiling/w10` (in the capture rig this was a symlink to the
W10 staging dir; in this repo those assets are already on main at
`docs/build-a-bitch/ceiling/w10/` — recreate the symlink to re-run).
`capture_hook.py` serves the harness on port 8997 and captures 391 frames per
cam (resumable: frames >20 KB are skipped, physics re-stepped on resume).

## 3. Profile 3 (harness physics, no screenshots — `/tmp/measures-profile.json`)

Ready: bones 52, adriIOD 0.06715 (67.15 mm), cheekVerts 122, cheekBindErr
0.001 mm (skin bind exact), tongueStep False (stub), jawRad 0.65,
camOff z 0.7344. 391/391 frames, no errors.

- **Poke works during the hook beat:** force 0.39–0.59 N (follows the corr);
  hookMagHeadMm 8.7–14.6 mm (peak 14.55 @ f347; source ~7.9 mm corner, W10
  8.58 mm @ 0.5 N — right scale, lattice bone slightly hot).
- **Patch lattice (CPU skin tent):** 4.4–7.9 mm during the beat.
- **Patch total mean (posed verts):** 5.3–6.4 mm mid-beat — matches R2's
  −4.0 / −5.9 anchors in magnitude. Patch total max 34–44 mm is a
  mouth-corner vert (the corner moves ~30 mm there — present in v3 too, not a
  new spike).
- **Corner:** construction-identical to v3 (same drivers + same corr on the
  corner bones); f390 magnitude 10.33 mm vs R2's 8.0 mm target.
- **Late (f371/f390) patch mean falls to 1.16 / −1.84 mm vs R2's −12.4 / −13.7:**
  the lattice releases when the poke stops at f356 (finger left) while v3's
  corr holds the drag late. v3's late numbers are themselves flagged
  "saturating" in the R2 report, and the release is physically correct — a
  known trade-off, not faked.
- **Tongue in this profile:** v3 kinematic (clipping intact per §5).

**METRIC CAVEAT (honest):** R2's anchors are signed hook-only components with
an undocumented baseline/axis; this lane's corner/patch numbers are
head-compensated TOTALS (drivers + corr + lattice) and are not directly
comparable frame-by-frame. The VIDEO (own-eyes) is the arbiter. The
face-cam smoke test (other session, frames 200–206) independently reproduces
profile 3: hookMag 10.9–11.7 mm, corner 29.9–34.4 mm, patchMax 6.3–6.9 mm,
force 0.39–0.46 N.

## 4. Child A — W5 de-jitter (`dejitter/`)

Full report: `dejitter/DEJITTER-REPORT.md`. World-space hook-beat wrist jump
(harness IOD 67.15 mm): before 2.63 / 12.38 / 28.35 → after 1.74 / 8.49 /
14.39 mm (med / p95 / max); clip-space hook-beat median 0.00 (plant pinned);
jerk RMS −78–80%. Elbow anatomy gate PASS: 0 forearm-forward violations in
hook beat f144–355 (raw had 1 @ f158). Plant runs: [165,194), [195,208),
[210,287), [288,341), [342,350).

OPEN (not papered over): R2 world baseline 2.98 / 18.27 / 26.52 mm NOT
reproduced by the replica (2.63 / 12.38 / 28.35) — absolute comparison vs R2
unresolved; IOD discrepancy 42.36 mm (solve) vs 67.15 mm (GLB/harness); pole
degeneracy f55–64 / f356–367 pre-existing, NOT fixed (harness pole problem,
will show in video tail / pre-hook).

## 5. Child B — tongue collision (`tongue/`)

Full report: `tongue/TONGUE-REPORT.md`. Verdict: **the tongue does NOT slide
out with zero interpenetration.** Kinematic tongue touches lower teeth on
158/158 tongue-out frames (min surface distance 0.00–0.78 mm) and passes
THROUGH them on all 158 (tri-tri intersections); rest-relative honest bar: the
source model ALREADY overlaps lower teeth at rest (256 intersecting tri pairs —
anatomy); the clip ADDS beyond rest on 19/158 frames, worst +42 pairs @ f208.
XPBD projection (W8/W9 `xpbd-tongue.mjs`, picked; W10 `fsmp-tongue.mjs` NOT
picked) clears ~2/3: node penetration −3.87 → −0.49…−1.22 mm on smoke frames
(9 frames: 165–169, 207, 208, 228, 314), tip correction ≤5.04 mm — still fails
W8 acceptance (≥ −0.2 mm). Root cause (decomposed): driver-frame defect — v3
`TW` tongue push uses the REST parent quaternion, so with jaw open ~30° the
"forward" push rotates ~30° DOWN into the lower teeth; jaw alone changes
nothing (co-rotation invariant); curl contributes ~nothing. W10 probe SDF is
INVALID for this clip (out-of-grid on 158/158 frames; tongue drops to z~1.52 m,
box z 1.600–1.622 m) — its pen/collisions are clamped edge artifacts; W10 proof
tongue numbers do not reproduce.

Tongue-out frames: 158, ranges 165–169, 179–187, 207–350; peak tongueOut 0.912
@ f314; peak curl 1.75 @ f230; jawOpen 0.674–0.892 in 207–350 (= 26–33°).
Worst kinematic bone-sphere penetration: −12.26 mm (tongue02 vs lower teeth
@ f228, 143/158 frames); tip never clips (+2.81 mm min); upper teeth never
binding (44–98 mm).

OPEN: `seedTipErrMaxMm` reaches 67.26 mm @ f314 (seeded tet tip vs bone tip
displacement) — the XPBD bake's seed may not track the bone-posed tongue at
peak protrusion. Wiring the real XPBD step is a FOLLOW-UP lane, not this lane;
the capture ships with the stub tongue (v3 kinematic, clipping intact) and
Child B's numbers in the measures — NO zero-clipping claim.

## 6. Capture

`proof/` — 4 cams × 391f @ 30fps, 1280×720 (other session owns the run;
full → wide → face → tongue, port 8997, ~15 s/frame swiftshader, resumable).
Measures: `proof/measures-{full,wide,face,tongue}.json`. Videos:
`proof/hook-fsmp-adri-20261117-{full,wide,face,tongue}.mp4`.

## 7. Video gate (own-eyes, WHOLE videos — PENDING)

To be filled after the 4 videos land. Gates: cheek tent vs source; hand/arm
jitter; elbow anatomy direction (forearm forward) across the full clip; tongue
clipping (expected to remain — do NOT claim zero clipping); face accuracy;
full-body collision; pole-degeneracy elbow swing at f55–64 / f356–367; breast
settle from FSMP (expected small sag — physics, not a defect).

## 8. Follow-ups (not this lane)

1. Wire Child B's real XPBD tongue step (`tongue/tongue_step.js`) into the
   harness — resolve the seedTipErr 67 mm question first; residual
   −0.49…−1.22 mm still fails the ≥ −0.2 mm acceptance.
2. Driver-frame fix (TONGUE-REPORT.md #6): express the tongueOut push in the
   current jaw/head frame — the cure for tongue clipping.
3. Resolve the R2 metric definitions (signed hook-only component, baseline,
   axis) so future lanes compare numbers directly instead of via construction.

## 9. Payload inventory (sha256, branch `hook-fsmp-test-20261117`)

| File | sha256 |
|---|---|
| `index.html` | `9af3ebe688c99f2b876d4b887aaf81895efc5f2fe71c916941d135728fc14a2b` |
| `tongue_step.js` (stub) | `ea546687e56dc773ec544416ad5fa4c29139c01262fc23ed2621095ba905cc6d` |
| `capture_hook.py` | `65b2f664838903221026d79e48a61978768c27bc408281a1135af3ec8ce9bb65` |
| `clip.json` | `b8ed192371dacc1d34ec4f308c2442196ca4fba61a39464ae9fb4d864bc4bffa` |
| `clip_raw.json` | `98949a2ff623194a87b632592fde0407b6f2233d0fb1d1b794e0afb1a7ef3d5d` |
| `mapping.json` | `2770dd7d787442ba95897877cdf049fd060c9a540176441ef7b3b946c8f7841d` |
| `arm_cleaned.json` | `84612f79ee86244b1ac9db0c999ae6b2674a5f294d0cb4fee5646751df6628e2` |
| `three.min.js` | `f34446bf875b5fb0dcd93819ffe1d9e182d46634ee855f5d904c6c4ac7cdbc95` |
| `GLTFLoader.js` | `b2edda923572c73e6b30b139756d182c87e2c34d022845c6e067a9a0a9544e01` |
| `fflate.min.js` | `c3b34f2e9f5e74d4d7d64e01cac7a0c01954c6c406414d42185c7b53d6875ddf` |
| `w10-proof.html` | `c46ddd2a64ebef88b6913b7e6abe5fe9755a57e0ea7fcd9381814820d805cf66` |
| `lab/core/fsmp.js` | `8cfecc6ac13865fb990cecb6e31d405b4fbf44684a189d691e47425db82815aa` |
| `hook-r2-report.md` | `1dd5169de42873236a30da8a9588f8baaede7ebd81e77ed9519e180a601dad68` |
| `dejitter/DEJITTER-REPORT.md` | `193f222ba8e24dfca10eac80837a64256729836eecf162249799b08762a47528` |
| `dejitter/dejitter_metrics.json` | `e5cdbc98ba6a64738532b9828bcc5e185f9c5b6727c83f5186a32a9550ecdfeb` |
| `tongue/TONGUE-REPORT.md` | `67f17a3bde5fc693596b501015561fd2b389bfa5dae697d8838a9598b452791b` |
| `tongue/tongue_eval.json` | `e01c63772f29959b84a6fa12125181a25e92d5e1217b5b29308f90132ad191d3` |
| `tongue/tongue_step.js` (Child B real API) | `20faebc380917704d254070f26b24af6ff4208974dc9628b38b083cb5f271708` |

`Adri.glb` (NOT in repo): sha256
`fda4424e70f68110b1f9bc1fac6ad7e80f888d7cee5ef67a71c4d70b63bbbf2a`.
