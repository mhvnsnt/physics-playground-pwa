# Afro proof video — v25 (seated bun + fixed neck back)

## Deliverable
- `angel-megami-v25-afro-proof.mp4` — 160 frames, 640×960, 20 fps, h264, 8.0 s,
  1,906,576 B, sha256 `e4ceaf77dde7cf7836b1875a52fe4e5b…`, full-decode clean.
- Stills: `afro-proof-v25-settle-f000.png` (settle), `afro-proof-v25-turn-f044.png`
  (turn peak), `afro-proof-v25-sway-f133.png` (sway peak).

## Base
- Body GLB: `megami-angel-graft-v25.glb` (PP PR #187, merged 2026-11-16 09:19:32Z,
  merge 9345449c; 62,221,612 B, md5 `3df087588bdc0e0700bae6381638dd98`) —
  v24 bun re-seat + v25 neck-back fix (full tattoo restored), on top of v23
  (white-lines removal, neck shave, bun re-seat attempt).
- Afro: REFIT-FINAL part + v2 strands bake (1,016,713 strand verts, 1000 guides),
  same collideMass QS as the v22 proof
  (`ty=0.26&cx=0.30&cy=0.10&cz=0.78&masscol=1&mstand=0.003&mdamp=0.65&msmooth=3`).
- Choreography: identical to the v22 proof (settle / head-turn / sway), same
  cameras, same stage harness (`_v22-held-jobs-20261110`), only the base GLB swapped.

## Why this render exists
The afro video the owner was watching was the OLD v22 one (rebuilt from v22
frames) and still showed the white jagged zigzag across her chest. That line
was removed in v23 (PR #183) but no afro video was ever rendered on v23/v24/v25.
This is the first moving afro proof on the fixed base.

## Own-eyes gate (frames viewed: f000, f044, f080, f100, f133, f159 + f133 from the encode)
- **Chest CLEAN — PASS.** No white zigzag in any frame. Ankh + XIV tattoos
  visible. Direct A/B vs v22 f044: v22 shows the zigzag plainly across the
  chest; v25 f044 shows clean skin at the same frame/camera.
- **Neck smooth — PASS (front + 3/4).** No shelf, no flare, from the front and
  at the head-turn 3/4 angle (f080/f100).
- **Movement — PASS.** Real head-turn + sway; afro mass visibly shifts
  frame to frame (f000 vs f133 vs f159 are different poses, not a held still).
- **Bun seat — NOT VISIBLE in this video.** The choreo's camera is fixed front
  and the afro covers the top of the head at every angle the head reaches
  (checked f044/f080/f100/f133). Nothing floats or reads wrong from the front,
  but the bun-seat proof stays with the v24 PR #186 static side-by-sides
  (front / profile / q34 / back — bun lowered 18 mm and rooted).
- **Neck-back + full tattoo — NOT VISIBLE in this video** (back of the neck
  never turns to camera). Proof stays with the v25 PR #187 static renders.

## Render notes (for the record)
- DIAG on v25: EXIT=0. sdfBakedFrom pilot2-v5; collisionSet 1 sphere / 6 capsules /
  sdf; 6811 strand particles; targetLift 0.26; bones Head/Neck/Spine2/Chest found.
- Stage deps had been swept from disk (`_collision-20261109/` gone; BodySDF
  existed nowhere). Restored from clouddog-storage release
  `collision-20261109-20261110` (tar sha256 `ff447e97ee75fcbfd81d39314d70cde2596522f18ba6f8f5c3f6430c3bfe86cf`,
  verified; extracted `build/game/js/{collision.js, hair-spring.js}`,
  `work/node_modules/three`, `baked/megami-v5/{megami-body.sdf.json/.bin, megami-collision.json}`).
- Render ran in 30-frame epochs (resume via epoch file). A VM/daemon restart
  killed the driver mid-epoch-5 (~11:00 UTC); 120/160 frames survived on disk,
  server 8843 restarted, driver relaunched and resumed from frame 120 —
  no frames re-rendered. All epochs exit 0; final: `DONE: f000..f159 all captured`.
- Known residuals (pre-existing, unchanged from v22): afro card-shard look
  (part-level card geometry); pale placeholder iris; stray strand spikes.

## Files
- `angel-megami-v25-afro-proof.mp4`
- `afro-proof-v25-settle-f000.png`
- `afro-proof-v25-turn-f044.png`
- `afro-proof-v25-sway-f133.png`
