# W17 Mae Knee Black-Patch Fix — Lane Report

**Lane:** MAE KNEE-BLACK-PATCH (Build-A-Bitch / CEILING program)
**Date:** 2026-11-17 (work 00:40–05:15 EST)
**Base:** W17 knee-fix lane, PR #223 (merged 2026-11-17T03:16Z)
**Model:** Mae Okyra (`MaeOkyra-main.glb`, 6,563,484 B, sha256 `35c3d900…`)
**Status:** FIXED — verified numerically and by own-eyes. Proof video re-shot.

## The defect (as found)

After PR #223 made Mae's knee bend (child `leg_stretch.l`, axis Z, sign −1),
a glossy BLACK PATCH showed at the inside of the knee fold at 60°+,
visible in `w17-kneefix-mae-knee-120-20261116.png`. The W17 knee-fix lane
diagnosed it as "the black base body showing through a gap in the grey
undie layer" — pre-existing model layering, revealed by the knee now
bending. **That diagnosis is wrong in its mechanism, and this lane
measured the real one.**

## Corrected diagnosis (measured, in order)

The brief's assumed mechanism — the undie layer gapping at the fold — is
**disproven**:

- **Probe 1/2:** `MaeOkyra_Undie` has ZERO verts within 0.20 m of the knee
  pivot; the layer at the knee is `MaeOkyra_TightUndie`, whose fold verts
  carry the SAME leg-bone weights as the base (to 3 decimals). Rest gap
  tight→base 1.2 mm; at 120° the gap is 1.1 mm — **the tight does NOT gap
  from the base at the fold**.
- **Probe 3:** raycast from behind the knee: 0 exposed base at rest, 60°,
  120° (the boot covers the back of the knee from that angle).
- **Probe 4 (hide matrix, tools blend, 120°):** hiding the base removes
  the patch (it IS the BaseModel); hiding the tight changes NOTHING
  (byte-identical) — the tight covers nothing at the fold; the base is
  IN FRONT of (outside) the tight there.
- **Probe 5:** the FRESH GLB at 120° is CLEAN pink — the patch is NOT
  inherent to Mae's skinning. **The tools build introduced it.**

**Root cause #1 — dead fan bones (the big wedge).** The W17 fan build
re-weighted the base mesh's fold verts off the leg bones onto fan bones
(`mae-okyra_fan_c_leg_stretch.l_000/045/090/135/180`). The fan drivers
read the child bone's **ROT_X in LOCAL_SPACE, hard-coded**
(`joints_fans.py` `create_fan_driver`) — but Mae's knee bends about **Z**,
so ROT_X stays 0 and **the fan bones never rotate in any pose** (probe 7).
The base fold stays near rest while the tight folds 120° → the base pokes
through the tight AND the boot → glossy black wedge. The W17 "fans-on
97.34%" was measured by posing fans directly, never via these drivers.

**Root cause #2 — knee JCM keys over-push (the hairline sliver).** After
the weights were restored, a thin black sliver remained at the front-inner
crease. Probe 10 (keys verified 0.0 at render) removes it; probe 13
measures it: the `knee_120` key pushes the front-crease verts forward
(+Y) by up to **10.1 mm** (rest space); at 120° four sliver verts sit
**1.4–3.7 mm OUTSIDE the boot** (boot clearance there is only 2.4–3.9 mm).
The key's sculpt exceeds the outer layer's clearance — a corrective key
on an inner layer must never push past the outer layer.

## The fix (three patches, all scripted + reproducible)

All three patches are post-processes on the PR #223 tools blend
(`out/mae-okyra/mae-okyra-tools.blend`, untouched). The patched blends
are workdir-held (21 MB each, never in the PR — the repair is the
scripts + the served GLB).

1. **Patch 1 — back-fold weight restore** (`apply_knee_weight_patch.py`):
   189 fold-zone base verts (0.20 m, back) restored to the served GLB's
   leg-bone weights (frame fit θ=346.978°, residual 0.00001 m, index
   correspondence VERIFIED). 173 verts had fan weight removed.
   → gaps at 120°: 0.0256/0.0667 m → 0.0011/0.0017 m; base displacement
   0.0128 m → 0.0620 m (tight 0.0631 m). **But own-eyes: the patch was
   STILL there** — the weight fix was real but not the patch's cause.
2. **Patch 2 — full knee-fan weight restore** (`apply_knee_weight_patch2.py`):
   probe 11 found 192 MORE base verts still carrying knee-fan weight (all
   on the FRONT of the knee); probe 12 proved 172 of them lagged badly
   (|disp| 0.05–0.10 m vs GLB 0.19–0.24 m). All 192 restored to GLB
   weights (0 unmatched, index VERIFIED). Total fan-weight removal:
   365 verts. → probe 12 vs GLB: **real-lag verts = 0**. The big black
   wedge is GONE (own-eyes), base-first rays 121 → 8.
3. **Patch 3 — knee JCM key clamp** (`apply_key_clamp.py`): for each knee
   key (30/60/90/120), measured the signed base→boot distance (BVH) with
   the key live vs muted at that angle; where the live base is outside
   the boot or within 1 mm, scaled that vert's key offset by
   s = (zeroed_clearance − 1 mm) / push (clamped [0,1]). Clamped verts:
   30:24 (min scale 0.458), 60:23 (0.429), 90:18 (0.371), 120:26 (0.279).
   The keys keep 28–100% of their correction; only the overreach past
   the boot is trimmed. → base-first rays 8 → **0**.

## Verification

| Check | Before (PR #223) | After patch 3 |
|---|---|---|
| Base-first rays, 120°, probe camera (3600 rays) | 121 | **0** |
| Boot first-hit rays | 1088 | 1194 |
| Tight↔base gap, 120° (mean/max) | 0.0256 / 0.0667 m | 0.0011 / 0.0017 m |
| Base fold displacement, 120° | 0.0128 m | 0.0620 m (tight 0.0631 m) |
| Real-lag verts vs GLB (probe 12) | 172 | **0** |
| Own-eyes, 120° close-up | big glossy black wedge | clean pink fold |
| Own-eyes, 60° close-up | black sliver at crease | clean pink fold |
| Fresh-GLB reference (same camera, 120°) | clean | matches |

**Re-shot proof video** (same harness as the knee fix, patch3 blend):
`w17-mae-knee-patch-20261117.mp4` — 1280×720, 24 fps, 3.375 s,
81 frames (walk 48 + knee 12 + elbow 9 + hand 12), 173,928 B,
sha256 `aba62b8c99186aff360a4a15b91108d1f7cfaf0d6239635ef024e02c1d118ee6`,
full-decode clean. Own-eyes on the shoot frames: f0048 (0°) legs
straight, clean; f0057 (120°) knee fully bent, foot follows, fold
smooth pink, **no black patch**. Knee still bends exactly as PR #223
(the knee CFG is untouched: `leg_stretch.l`, Z, −1, follower `c_leg_fk.l`).

The shoot took three Blender runs (two OOM kills under concurrent-lane
memory pressure; frames land incrementally, resume script
`shoot_proof_patch3.py` skips PNGs already on disk — a copy of the
knee-fix harness with skip-existing + an absolute toolkit path; the
original is untouched).

## What did NOT change

- Mae's proportions, textures, and knee bend: untouched (knee CFG
  byte-identical to PR #223; no mesh vertex moved, only vertex-group
  weights and shape-key offsets).
- The fan bones, fan drivers, and fan vertex groups remain (now empty
  on the base at the knee). The keys remain, clamped.
- Nothing else on Mae was touched. The v25 elbow re-point, the served
  Megami morph repair, and the W2/W3/W4 face chain remain separate
  follow-ups (not this lane).

## Toolkit follow-ups (report, do not fix here)

1. **`create_fan_driver` reads ROT_X hard-coded** — it must read the
   joint's bend axis (ROT_X/Y/Z per `joint_info`). Every Z-bend joint's
   fans are dead (Mae knee + Mae elbow; v25's knee bends about X so its
   fans fire). The "fans-on" volume numbers never apply to a rendered
   video until this is fixed.
2. **`compute_weight_moves` steals inner-crease verts' weights on layered
   models** — the same poke-through recurs on the next tools re-run
   unless the fan build checks the outer layers' clearance.
3. **Corrective keys are not clearance-checked against outer layers** —
   the key clamp in this lane is the first such check; the toolkit
   should clamp JCM sculpts to the outer layer at build time.
4. The W17 knee-fix lane's earlier diagnosis ("undie layer gaps at the
   fold") is superseded by this report; the undie layer never gapped.

## Files in this PR

`docs/build-a-bitch/ceiling/w17-kneefix/mae-knee-patch/` — repair
scripts (`apply_knee_weight_patch.py`, `apply_knee_weight_patch2.py`,
`apply_key_clamp.py`, `export_glb_fold_weights.py`,
`export_glb_fanverts.py`, `verify_patch.py`), probe scripts
(`probe_undie_knee9.py` … `probe_undie_knee13.py`,
`render_glb_samecam.py`, `shoot_proof_patch3.py`), verification data
(`mae_glb_fold_weights.json`, `glb_weights_fanverts.json`,
`patch_report.json`, `patch2_report.json`, `clamp_report.json`,
`probe9_patch3.json`, `probe13.json`, `verify3.json`, `shoot.json`),
proof video + rest/120° stills. Report:
`docs/build-a-bitch/ceiling/w17-kneefix/W17-MAE-KNEE-PATCH-REPORT.md`.
