# MEGAMI AFRO REFIT v2 — PROOF

Owner order: afro v1 was REJECTED (helmet shape, shoulder clipping, stiff
movement). This proof is the refit: a rebuilt dome born on her hairline track,
a reshaped mass that is no longer a uniform sphere, a clearance floor so no
hair geometry starts inside the body, and a scalp-rooted strand re-bake —
run through the same 160-frame choreography as v1 (settle → head turn →
torso sway → settle) in the collision stage, SDF + head-sphere configuration.

**Final GLB of record:** `megami-hair-angel-afro-REFIT-FINAL.glb`
81,362,832 B, sha256 b671d07e6f4b88a5459c1c9e2db54d12ab26ba4c9d7aa0afad726c0829279789
(copy in this folder is byte-identical to the work copy, hash-verified).

**Video:** `after.mp4` — h264, 640×960, 20 fps, exactly 160 frames, 8.0 s,
4,006,207 B. `before.mp4` is v1's after.mp4 (the rejected build, same
choreography) for comparison. Every frame of after.mp4 is on the run's own
camera (see "Wrong-camera render defect" below).

## What was fixed vs v1

- **Helmet shape — fixed by measurement.** v1's mass had r_max ≈ 214 mm in
  EVERY region (a uniform sphere around a ~65–80 mm skull). The v2 reshape,
  computed from head-frame bands: r_max 214.5 → 161.6 mm, half-width
  212.1 → 157.5 mm, crown 259.4 → 221.3 mm. In the frames the hair now reads
  as a fitted afro: face (nose/mouth/chin) visible under the fringe, sides
  resting at the shoulders instead of ballooning past them.
- **Dome/hairline — rebuilt, gate PASS.** The old dome's rim sat ~90–185 mm
  below the real hairline; no placement could fund that travel. The v2 dome
  is built by construction on the bodyscalp hairline track at 1.5 mm
  standoff. Gate (work/dome-gate-welded.json): growth max **1.962** vs the
  ≤2.0 bar — PASS, but the margin is thin and is recorded as such; anchor
  p95 0.031 mm (bar ≤0.5); inside 0; bad tris 0; sd p50 exactly 1.500 mm.
  The growth ruler is the WELDED source: 149 sub-3 mm sliver edges in the
  head patch's closure crumple (front-centre forehead only) were collapsed
  before offsetting, because growth ratios against 0.33 mm degenerate edges
  are not measurable quantities. The ≤2.0 bar itself was NOT changed.
  Rim-to-track error: p50 2.1 / p95 6.9 / max 10.4 mm.
- **Hair starting inside the body — fixed.** The raw reshape dragged
  39,354 verts (3.87%) inside the body. An SDF-gradient clearance floor in
  the bake frame moved 74,260 verts: **bind inside = 0**, min SDF
  +7.92 mm over all 1,016,713 mass verts.
- **Roots:** re-bake (seg-len 0.006) = 1,000 guides / 6,811 particles /
  fringe guides 0 (v1 bake had 249 short fringe guides at seg-len 0.008 in
  the first v2 attempt), round-trip 0.000 mm. Root distance to head joint
  p50 175 → 142 mm; roots in the 12 mm attach band 2.5% → 14.7%.

## Measures — v2 vs v1 (same stage, same choreography, config A both)

Source: work/window-table.json over the 160-frame measures
(measures-after.json both sides). "Inside" = deformed hair verts inside the
body SDF at that frame.

| window | v1 inside | v2 inside | v1 maxPen | v2 maxPen |
|---|---|---|---|---|
| settled f0 | 9,382 | 10,591 | 115.7 mm | 56.6 mm |
| head turn (f19–91) max | 9,623 (f31) | **40,803 (f44)** | 138.9 mm | 88.8 mm |
| torso sway (f92–139) max | 20,875 (f132) | **37,336 (f133)** | 149.7 mm | 110.9 mm |
| run mean | 10,002 | 24,949 | — | — |
| final f159 | 9,349 | 10,524 | — | — |
| run mean penetration depth | 9.06 mm | 7.36 mm | | |
| settled (node, 200 steps) | 9,394 | 10,603 | deepest free 0.0 mm | 7.5 mm |
| bind inside | 6,433 | **0** | | |

**Determinism:** after the camera re-shoot, the proof measures were diffed
against the banked pre-reshoot snapshot (work/measures-banked-before-
reshoot.json): all 160 frames reproduce EXACTLY (inside, maxPen,
meanPen, minD — max diff 0.0; only wall-clock deformMs differs). Three
independent 1-frame close-up runs also reproduced f0 exactly
(inside 10,591, maxPen 56.6 mm).

## DEFECTS — named plainly

1. **In-motion inside-COUNT regression (counts worse, penetration
   shallower).** In the turn and sway windows v2 puts MORE hair inside the
   body than v1 (turn max 40,803 vs 9,623; sway max 37,336 vs 20,875; run
   mean 24,949 vs 10,002) — while penetrating LESS deeply everywhere
   (worst maxPen 110.9 vs 149.7 mm; settled maxPen 56.6 vs 115.7 mm; run
   mean depth 7.36 vs 9.06 mm) and starting from a clean bind (0 vs
   6,433). Cause: the fitted hair lives closer to the body — that is the
   point of the refit — so in motion more of it presses into the SDF
   field, shallowly, instead of a smaller amount spearing deep. This is a
   real regression on the count metric and it is not spun away: on counts
   alone, v2 in motion is worse than v1; on depth and bind cleanliness it
   is better everywhere.
2. **Fringe curtain covers the eyes — NOT A DEFECT (owner ruling 2026-11-10 ~17:15 CST, recorded after this proof).** The source afro's long front tubes hang as a curtain over the eyes in every frame (see frames-after/f000, closeups/hairline-front.png — fringe reaches the nose). The owner never complained about it and likes it (Powerpuff-Girls-style hair over the face). The earlier label calling this the proof's "worst defect" is VOID — keep the fringe as-is; v3 scope is shoulders only.
3. **Flat blade shards at both sides.** Flat sheet-card planes / stretched
   triangles stick out of the mass at face and shoulder level on both
   sides — judged on the corrected run frames (f030, f044, sway frames):
   they are present throughout the run, worst on her left (viewer's
   right), including a large flat shard at cheek/shoulder height and
   shards behind the shoulders in the turn. They read as blades, not hair.
   Settled deform integrity agrees: tris >50 mm = 419 (v2) vs 106 (v1).
4. **Settled inside count slightly worse:** 10,603 (node) / 10,591 (stage
   f0) vs v1's 9,394 / 9,382 — same cause as defect 1 (hair resting closer
   to the body), at roughly half v1's settled penetration depth.
5. **deepestFree 7.5 mm — a phantom SDF pocket, 2 particles.** The settled
   config's deepest free particle (7.5 mm) is exactly 2 free particles
   sitting in a phantom pocket of the SDF at (0.065, 1.523, 0.047);
   zero other free particles are deeper than 3 mm. It is an SDF
   representation artifact, not hair driven into the head.
6. **Welded gate margin is thin.** Growth max 1.962 against the ≤2.0 bar
   leaves 0.038 of headroom. The dome passes as built; any future dome
   edit must re-gate.
7. **Hairline close-ups cannot show a scalp line — the mass covers it.**
   closeups/hairline-front.png: fringe covers forehead and eyes.
   closeups/hairline-temple.png: the side mass (plus a blade shard)
   covers the temple completely.
   closeups/hairline-nape.png: the mass's lower back edge hangs past the
   nape onto the upper back; the nape line itself is under the mass.
   The dome rim's placement on the hairline track is therefore a
   MEASURED result (gate above: anchor p95 0.031 mm; rim track error
   p50 2.1 mm), not something a photograph of this hairstyle can show.
8. **Wrong-camera render defect (found and fixed during proofing).** The
   first full render's segment driver dropped the stage's camera query
   string, so f009–f159 were captured on the stage DEFAULT camera (chest
   close-up, head out of frame). The measures were never affected
   (measurement is camera-independent). All 151 frames were re-shot on
   the run's own camera (QS ty=0.26 cx=0.30 cy=0.10 cz=0.78; FACTS camera
   pos [0.299, 1.552, 0.762], targetLift 0.26 — verified identical to the
   original full run in every re-shot segment's log), and f008→f009
   continuity was verified by eye: no seam. The wrong-camera frames were
   overwritten and are not part of this proof.
9. **Camera-lift disclosure.** v1's default stage framing was composed
   around the helmet bulk. The fitted v2 hair is smaller, so the run uses
   the stage's QS lift (ty 0.26, cz 0.78) to frame the head. The SBS pairs
   compensate with matched crops anchored on each frame's hair-mass
   bounding box, so the comparison is subject-matched, not frame-matched.

## Capsule verdict — why shoulders are protected by the SDF, not capsules

The brief asked for shoulder capsules IN. They were measured, in four
settled subsets (200 steps, full-mass deform, measures/settled-v2-*.json):

- A (SDF + head sphere): inside 10,603 · tris >50 mm 419 · deepestFree 7.5 mm
- B (A + neck/shoulder capsules): inside 9,759 · tris >50 mm **6,626**
- C (B + chest capsule r 0.249): tris >50 mm **52,306** · deepestFree 94.1 mm
- D (full PhAT set): tris >50 mm **152,756** · worst edge 366 mm

The PhAT capsules (r 0.12–0.33 m) are body-scale colliders; at every
superset they tear the strand field apart — the "improvement" in inside
count is bought with destroyed hair. **Config of record = A.** Shoulder
protection comes from the whole-body SDF (8.5 mm voxels; the shoulders
are in the field) plus the 8 mm bind clearance floor. This agrees with
the v1 stage's own documented finding. Shoulder contact in the sway
window can be inspected in shoulder/f128.png, f133.png (peak), f138.png:
the side mass drapes onto the shoulder and is held on the surface by the
SDF — the contact is exactly where the sway inside-count peaks.

## Movement / lag verdict

Per-tip azimuth metric (work/lag-v1.json, work/lag-v2.json; corr 1.000
both): slow sinusoid — v1 amplitude ratio 1.030 (overshoot) vs v2 0.987;
lag 0 f vs 1 f; post-stop residual peak 0.1088 vs 0.0619 rad. Fast turn —
peak tip-vs-head deviation 0.1233 (v1) vs 0.0808 rad (v2); overshoot after
return 0.0582 vs 0.0323 rad. **Verdict: v2 is measurably calmer — about
half the residual swing, no overshoot — but this is NOT a dramatic
difference.** The v1 "stiff helmet" read came mostly from the helmet
silhouette and shell-volume root distribution; v2's roots sit closer to
the scalp (attach band 14.7% vs 2.5%), and the motion improvement is real
but modest. Do not oversell it.

## Files in this proof

- `after.mp4` (160 f, corrected camera throughout) · `before.mp4` (v1)
- `frames-after/` — all 160 frames (f000–f008 original full-run frames;
  f009–f159 re-shot on the same camera, FACTS-verified per segment)
- `measures-after.json` + `summary-after.json` — the 160-frame measures
- `side-by-side/sbs-{000,030,044,060,090,120,150}.png` — v1-ON left vs
  v2-ON right, subject-matched crops; every banner number is read from
  the two measures JSONs at build time and was re-verified against them
  (all 7 frames match)
- `closeups/hairline-{front,temple,nape}.png` — bind-pose close-ups
  (see defect 7 for what they can and cannot show)
- `shoulder/{f128,f133,f138}.png` — sway-window shoulder contact
- `measures/` — gate (dome-gate-welded), weld report, floor report,
  lag v1/v2, settled capsule subsets A/B/C/D/OFF
- `megami-hair-angel-afro-REFIT-FINAL.glb` — the build of record (above)

No PR was opened and nothing was merged for this proof.
