# Phase 3 — Daldri likeness build: READY, blocked on the Blender lock

**Date:** 2026-11-08 ~18:10 CST. **Status: the ICT fit PASSED; Phase 3 is fully
prepped and ready to run. It has NOT run yet — the Blender lock is held by the
tail-motion render (~4.5 h remaining), and the Adri face-keys wait loop will
claim the lock next unless the parent reorders.**

## The fit (already done, PASSED)

ICT-FaceKit Light (MIT, commit `da5f95a607f5e6b37755b38d3385d7f2853732e5`),
fit to the v2 no-glasses identity landmarks at lambda 1.0:
**mean 2.103%, median 2.008%, max 5.899%** (bars: mean ≤3%, max ≤6%).
Per-region: brows 3.55%, jaw_outline **2.76%** (attempt 2: 7.87%), nose 1.31%,
lips 2.33%. The chin is fixed (jaw max 3.79% vs 18.23%). Full report:
`~/workspace/likeness-pilot1/ICT-FIT-REPORT-2026-11-08.md`.

## Phase 3 prep (done this turn, all in `~/workspace/likeness-pilot1/phase3/`)

| File | What it does |
|---|---|
| `build_likeness.py` | Opens `daldri_work.blend`, saves as `daldri_likeness.blend` (original never touched), aligns ICT to Daldri, transfers the delta as a "Photo Face" shape key, adds the 3 piercings, builds the locs + scalp cap, hides her straight hair (banked). Writes `likeness_build_log.json`. |
| `render_likeness.py` | Opens the likeness blend, verifies the state, renders 8 shots (Cycles 64, bright background, floor): front head-and-shoulders (the §6.1 gate render), front full, 3/4 full, back full, front clothed, + smile/blink/jaw animation-gate stills. Writes `renders/likeness_render_log.json`. |
| `gate_likeness.py` | MediaPipe on the front head-and-shoulders render vs the v2 identity landmarks (§6.1: mean ≤3%, max ≤6%), per-region, worst 10 + the §6.2 feature gates + the §6.3 animation gate. Writes `renders/likeness_gate.json`. |
| `ict_mean.obj` | The ICT mean head as an OBJ (same faces as `fitted_head.obj`), generated from `ict_basis.npz` — the build script needs it. |
| `glb_read.py` | Minimal GLB reader (no dependency) — used to measure Daldri's head anchors from her phone GLB. |

All 4 scripts compile (`py_compile` + AST check passed). Nothing has run in
Blender yet.

## Pre-validated alignment (measured this turn, plain Python — no Blender)

Daldri's head anchors were measured from her phone GLB **and** will be
re-derived from her own mesh inside the build script (it asserts they agree
within 5 mm, and fails loudly if they don't):

| Anchor | Daldri (Blender m) | ICT (cm) |
|---|---|---|
| nose tip | (0, −0.1281, 2.6354) | (0, 0.091, 13.088) |
| eye L | (0.0598, −0.0478, 2.6778) | (−3.257, 3.461, 9.203) |
| eye R | (−0.0611, −0.0478, 2.6778) | (3.215, 3.472, 9.239) |
| chin | (0, 0.012, 2.4807) | (0, −10.701, 4.952) |

Umeyama similarity (both X signs tested): **fx=−1 wins — scale 1.503, RMS
1.40 cm** (nose 1.57, eyeL 1.47, eyeR 1.53, chin 0.96 cm); fx=+1 gives RMS
6.45 cm. So ICT → Blender is (x,y,z) → (−x, −z, y) × 0.01. Rotation ≈
identity, t ≈ (−0.001, 0.084, 2.632). The 1.4 cm residuals are Daldri's
proportions differing from a human's (wider-set eyes, longer nose-to-chin) —
they do NOT break the transfer, because the delta field is smooth.

## Delta stats (measured this turn)

- Fitted − mean, ICT scale: **mean 0.465 cm, max 2.70 cm**. On Daldri (×1.503):
  mean ~0.70 cm, max ~4.1 cm — but the max is on the **neck/back of the head**
  (ICT vert 10955), which the falloff zeroes out (weight 0 below the chin).
- **Smoothness (why nearest-vertex sampling is sound):** adjacent ICT verts'
  delta differs by mean 0.033 cm, p99 0.17 cm, max 0.51 cm. A 1.4 cm alignment
  error samples a delta off by only ~0.03–0.17 cm.
- Chin delta (ICT cm): (−0.02, +0.36, −0.612) — up + back (shorter, less
  protruding). Nose tip: (−0.021, +0.341, −0.454) — up + back. Brows: L
  (−0.197, −0.128, +0.226), R (+0.278, −0.125, +0.142) — down + forward + wider.
- **Transfer method:** KD-tree nearest ICT vertex, per Daldri body vert with
  z > 2.44; smoothstep falloff 0 at z=2.44 (neck) → 1 at z=2.47 (just below the
  chin at 2.481), so the face gets the full delta and the neck/body get zero.
  The shape key is the identity delta (fitted − mean), NOT a move of Daldri's
  chin to the woman's chin position — Daldri keeps her own geometry, shaped
  by the woman's deviation from the ICT mean.
- **Bone deltas are measured, NOT applied.** The shape key composes with the
  armature (standard Blender stacking); moving rest poses is risky and the
  animation gate does not require it. The build log records the jaw/brow/eye
  bone deltas for the record.

## Piercings (from the straight-on photo, `landmarks_v2/photo_2411_annotated.jpg`, viewed)

- **Lip stud:** just below the lower lip, slightly to **her left** of centre
  (gold, matches the photo).
- **Left-nostril stud:** on her left nostril wing.
- **Left-brow stud:** through her left eyebrow, outer third.
- Each is a small ball + post (metallic gold), parented to the head bone,
  driven by a `Piercings` custom prop on the rig (1 = visible, 0 = hidden,
  via a driver on `hide_render`).

## Locs (from the same photo)

- **44 beveled-curve ropes** (12 azimuths × 4 levels, face-front and centre-
  part gaps excluded — grid simulated in plain Python: 44 roots, 11–12 per
  level, face-front band correctly empty below the brow line), centre part,
  longest to the collarbone (tip z 2.24–2.32 on Daldri; front 2.32, back 2.24),
  slight S-wave, radius 7 mm tapering to ~4 mm at the tip, Daldri's own purple
  hair material. (The build may drop a root or two if it misses the head
  surface — the build log records the final count; the gate is ±20% of the
  photo's ~40–60.)
- **Dark scalp cap** (the head's top verts, offset 6 mm out, dark purple/black
  material) under the loc roots = the dark roots.
- Her straight hair meshes are **hidden, not deleted** (banked in the file).
- The photo shows ~40–60 locs; 44 is inside the ±20% gate. The locs' back is
  **inferred** (all photos are front-facing) — labelled as such.

## Run order (when the lock frees)

```bash
# 1. claim the lock: write HOLDER.txt, verify no Blender is running
# 2. build (one Blender invocation)
blender -b --python ~/workspace/likeness-pilot1/phase3/build_likeness.py
# 3. render (one Blender invocation, 8 shots)
blender -b --python ~/workspace/likeness-pilot1/phase3/render_likeness.py
# 4. gate (no Blender; venv python, MediaPipe needs the lib path)
LD_LIBRARY_PATH=~/workspace/video-mocap/lib \
  ~/workspace/video-mocap/venv/bin/python ~/workspace/likeness-pilot1/phase3/gate_likeness.py
# 5. VIEW the renders (front_hs, 34, back, smile/blink/jaw) before reporting
# 6. if the §6.1 gate passes AND the renders read as her at first glance:
#    report the renders; glasses (stage 7) come LAST, only after the
#    no-glasses likeness is shown.
```

Blender binary: `~/workspace/blender/blender-5.2.0-linux-x64/blender`.
The build script asserts (fails loudly) if: the anchors disagree with the GLB
by >5 mm, the alignment RMS is >2 cm, or the loc count changes between build
and render. The render script asserts Photo Face = 1.0 and the loc/piercing
counts. The animation gate probes the jaw axis (X/Y/Z, picks the one that drops
the chin most) and reports plainly if a control moves nothing — never faked.

## THE BLOCKER — why Phase 3 has not run

- **The Blender lock is HELD for daldri-tail-motion** (since ~10:53 CST).
  The tail full render is at frame **7/96, ~3 min/frame** (measured from the
  frame timestamps) → **~4.5 hours remaining**. It is slow because the 2504
  CPU RTMW track is also running and contending for the 4 vCPUs.
- **Next in line is the Daldri side view** (one still, fast — its agent is
  waiting), then **the Adri face-keys video**: its wait loop
  (`adri-face-keys/wait_for_lock.sh`, PID 81664) claims the lock as soon as
  it reads FREE + no Blender + the side-view PNG exists (or after 30 min FREE
  without it), and the Adri video is **hours** long (146 keys).
- So Phase 3 is queued behind ~5 h of tail render + the side view + a
  multi-hour Adri video. It cannot run in this session by waiting.

## Recommendation (parent's call)

**Run Phase 3 when the tail render finishes, BEFORE the Adri video.** The
likeness is the binding blocker (Jay's priority — it unblocks the whole
face-from-photo programme and Pilot 2), and the Adri video is a "show me"
request that is hours long and can wait a turn. The Adri wait loop will claim
the lock automatically when it frees, so the parent (or a fresh agent) needs
to hold it for Phase 3 explicitly — or pause the Adri loop — before the tail
render ends. Phase 3 itself is ~1–1.5 h of Blender (build ~10 min + 8 Cycles
renders at ~3–4 min each, plus the gate) once it has the lock.

## What is NOT done (honest list)

- The "Photo Face" shape key, piercings, and locs are **not built yet** (no
  Blender run — the lock). No likeness renders exist yet. No §6.1 gate on a
  render yet (the fit gate passed; the render gate is owed after the renders).
- The blink check depends on finding Daldri's eyelid bones by name; if the
  name search fails, the render script logs it plainly and the blink still
  needs a manual bone check.
- Glasses (stage 7, modded black rectangular frames) are **not** part of this
  run — they come last, only after the no-glasses likeness is shown.
