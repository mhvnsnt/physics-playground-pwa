# W17/Spec-C Corrective Toolkit — Bug-Fix v1.3.2

Fixes three measured bugs in the shared toolkit the W17/Spec-C lanes
build joints with (`docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/`),
found by the Mae knee-patch lane (PR #228, `docs/build-a-bitch/ceiling/w17-kneefix/W17-MAE-KNEE-PATCH-REPORT.md`).
The toolkit is fixed, not the models. Version 1.2.0 -> 1.3.2.

## Bug 1 — `create_fan_driver` hard-coded ROT_X (joints_fans.py)

**What was wrong.** The fan driver read the joint's rotation on the X
channel, always, whatever the joint's measured bend axis was. Every
Z-bend joint's fan bones were DEAD in a fresh build — they never
rotated in any pose. Mae's knee bends about Z, so her knee fans never
moved; that was the big glossy black wedge. Mae's elbow was also
affected. Both W17 lanes had to hand-retarget the drivers at runtime
(5 drivers per joint).

**What changed.** `create_fan_driver(..., axis="X")` — the driver now
reads `"ROT_" + axis`, and `build_fans` passes the preset's measured
axis. Back-compatible: Adri presets are X, so Adri builds are
byte-identical in behavior.

**Measured before/after.**
- Adri knee (Z preset), fresh build: drivers ROT_Z, fans rotate
  0/-30/-60/-90/-120 deg on Z, 0 on X (test `bug1_z_fans_rotate_on_z_not_x`).
- Adri elbow (X preset, control): drivers ROT_X, fans rotate
  0/-22.5/-45/-67.5/-90 deg exactly (test `bug1_x_control_still_works`).
- Mae re-run: runtime retarget block logs `drivers_retargeted: 0` for
  knee AND elbow (was 5 + 5). No workaround needed any more.
- Mae fan eulers at Z-120: 0/-30/-60/-90/-120 exact (verify_192).
- v25 (X-axis rig): drivers ROT_X unchanged; no retarget block runs.

## Bug 2 — `compute_weight_moves` stole inner-crease weights on layered models (joints_fans.py + new layer_guard.py)

**What was wrong.** The weight move redistributed every mixed
parent/child vertex onto the fan bones, including verts on the inner
layer of a layered model. The fan scheme holds crease verts near rest
while the leg-bone-skinned cover folds away — 25.6 mm separation at
120 deg on Mae's knee — so the volume-preserving base poked through
the collapsing cover as a glossy black wedge.

**What changed.** New `layer_guard.py` module (cover auto-detect from
sibling meshes on the same armature, rest-pose BVHs, signed cover
distance; negative = inside the cover). `compute_weight_moves` takes
`cover_meshes` (None = auto-detect, [] = disabled) +
`cover_clearance_mm` (default 3.0 mm) and skips covered mixed verts —
they keep their leg-bone weights. Every build records the guard
(status ran / not-run / disabled, covers used, clearance, counts) in
the manifest entry — never silent.

**v1.3.1 — the layered-all rule.** The first version skipped only
rest-covered verts (178/365 mixed knee verts on Mae). The fresh build
still showed 108 base-first rays at 120 deg (probe9) with a 6.9 mm
mean gap to the tight (probe6), vs 0 rays / 1.1 mm for the patch
lane's manual restore of the whole 381-vert fold region. Rest
coverage understates the fold: the front-knee verts are bare at rest
but the cover closes over them at bend. So once ANY mixed vertex is
covered at rest (the joint IS layered), ALL mixed vertices keep their
leg-bone weights. The inner layer folds with its cover everywhere in
the fold; volume restoration on a layered joint belongs on the OUTER
layer, not the base. `skip_mode` in the record is `layered-all` or
`none`.

**Measured before/after (Mae Okyra, fresh tools_w17_kneefix re-runs).**
- Knee: 365 mixed -> v1.3.0: 187 moved / 178 skipped; v1.3.1+:
  0 moved / 365 skipped (layered-all, 178 covered at rest).
- Elbow: 193 mixed -> v1.3.0: 89 moved / 104 skipped; v1.3.1+:
  0 moved / 193 skipped (layered-all, 104 covered at rest).
- verify_192 (192 front fold verts): v1.3.0: 106 had fan weight;
  v1.3.1+: 0 — PASS. verify_fold (189 back-fold verts): v1.3.0: 81
  had fan weight; v1.3.1+: 0 — PASS.
- probe9 (base-first rays at 120 deg): defective PR #223 build 121;
  patch lane 0; v1.3.0 build 108; **v1.3.1+ build 0** (pass1 counts
  identical to the patch lane's: LegRing 267, LobgBoot 1194).
- probe6 (gap tight->base at 120 deg): defective 25.6/66.7 mm;
  patch lane 1.1/1.7 mm; v1.3.0 build 6.9/22.7 mm;
  **v1.3.1+ build 1.1/1.7 mm** (mean/max, both directions).
  Base fold displacement mean 0.0620 m vs tight 0.0631 m — they move
  together (patch lane: base 0.0624 m).
- The toolkit fix reproduces the patch lane's manual repair with NO
  model-side patches.

**The honest cost (stated in advance, measured).** The bare-base
volume number drops on layered joints, because the inner layer no
longer preserves volume through its cover: Mae knee 97.34% -> 51.64%
(= fans-off), elbow 96.59% -> 77.99% (= fans-off). The 97.34% was a
bare-base metric from a build that shipped a visible defect. The
acceptance for a layered joint is the LAYERED proof above (probe9
rays 0, gaps <= 2 mm, fold matches the GLB, 192 verts stay put), not
the bare-base volume. Tool 1 is unaffected (residuals identical:
knee 0.000776 mm, elbow 0.0008 mm; ramp no-pop True).

## Bug 3 — JCM keys not clearance-checked at build time (corrective_keys.py)

**What was wrong.** A corrective key could push base verts outside
the outer layer and ship silently. Mae's knee_120 key pushed 4 verts
1.4–3.7 mm outside the boot (clearance there is only 2.4–3.9 mm).

**What changed.** `clamp_key_to_outer_layer` (ports the patch lane's
post-process clamp into the toolkit): after each stage key's driver
is created, `build_corrective_set` poses the joint to the stage
angle, measures the signed base->outer distance with the key live
and muted, and scales over-pushing verts by
`s = (clearance - margin) / push` so the base stays >= margin
(1.0 mm) inside the outer layer. The measure/scale step ITERATES
(max 3) because the signed distance to a curved cover is not linear
in the offset, and it aims 0.05 mm inside the stated margin so the
final state clears the margin with room instead of landing exactly
on the boundary. A vertex whose key-off position is already within
the margin is listed as unfixable (a base/cover clearance issue, not
a key over-push) — never silently passed. Each manifest entry
carries its `clearance_check` report.

**v1.3.3 — the near-cover filter.** The v25 re-run caught a second
defect in the new clamp: v25's knee keys were all scaled to ZERO
because the auto-detected "covers" (hair, torso garments) sit
367–492 mm from the knee, and the signed distance that far away is
meaningless. The clamp now runs ONLY when at least one moved vertex
is within `near_mm` (default 20 mm, EUCLIDEAN distance — the signed
distance can read ~0 for a far-away vertex whose displacement is
perpendicular to the cover normal) of a cover surface; otherwise it
reports not-run and leaves the key untouched. AND the signed distance
itself is measured only against covers within `near_mm` of each
vertex: the old max-across-ALL-covers rule let a far cover (+400 mm
hair) swamp a real near cover (the skirt at -2 mm), zeroing keys the
gate had correctly let through — measured per-cover on v25's knee
(Bottom skirt 0.3 mm away, sd -13.7..-0.3 mm; Top 305 mm, Gaunlet
346 mm, Shoes 235 mm, hair 454–798 mm).

**Measured before/after.**
- Adri elbow, 2 mm shell cover, 8 mm test push: elbow_45: 139
  clamped, min scale 0.0; elbow_90: 95 clamped, min scale 0.0.
  Live base at full bend: worst signed distance -1.0499 mm (target
  -1.05, margin -1.0), 0 violators with key push, 0 verts outside
  the shell (test `bug3_live_base_clears_shell`).
- Far cover (2 m away): not-run, min euclid 1021.8 mm, clamped 0,
  peak key offset 7.833 mm before AND after (byte-identical).
- Mae: clearance check ran on all 6 keys. The near filter also
  restored Mae's elbow slab front restoration to 7.31 mm (the
  original PR #223 value; v1.3.0–1.3.2 had clamped it to 0.0
  against far covers).
- v25: knee keys are trimmed ONLY against the near skirt — clamped
  79/83, 73/89, 54/85, 40/84 across the four stages (partial, not
  all-or-nothing), slab front restoration back to 7.73 mm (the
  original value; v1.3.0–1.3.2 had zeroed it). The 39 remaining
  final violators on knee_120 all read key_push 0.0 (live ==
  zeroed, +6.1..+18.7 mm): the base sits outside the skirt hem at
  120 deg even with the key off — a pre-existing base/cover fit,
  not a key over-push. Listed, not silently passed. (Note: sd near
  the hem edge is unstable — the nearest point flips between the
  skirt's inner and outer surfaces — so clamp decisions on
  hem-edge verts are noisy; the outcome, slab 7.73 preserved with
  partial trimming, is what matters.)

## Regression: W17 knee numbers (Mae + v25)

| model / joint | original (PR #223) | fixed toolkit v1.3.2 | notes |
|---|---|---|---|
| Mae knee on% / off% | 97.34 / 51.64 | 51.64 / 51.64 | layered-all: fans do nothing on the layered inner layer; layered proof passes instead (see Bug 2) |
| Mae elbow on% / off% | 96.59 / 77.99 | 77.99 / 77.99 | same; elbow slab restored 7.31 mm under v1.3.3 (was 0.0 under v1.3.0–1.3.2 — the near filter) |
| Mae retarget (knee+elbow) | 5 + 5 | 0 + 0 | Bug 1 fixed |
| Mae Tool 1 residuals | 0.000776 / 0.0008 mm | identical | clamp did not break the keys |
| v25 knee on% / off% | 276.62 / 276.6 | 276.6 / 276.6 | unmeasurable slice, reproduced (on == off as before) |
| v25 elbow on% / off% | 1.3 / 1.3 | 1.3 / 1.3 | identical |
| v25 drivers | ROT_X | ROT_X | X-axis rig, unchanged |
| v25 knee slab restored | 7.73 mm | 7.73 mm | keys trimmed only against the near skirt (79/83, 73/89, 54/85, 40/84 clamped); 39 final violators all key_push 0.0 (base outside the skirt hem with the key off — pre-existing fit) |
| v25 elbow slab restored | -0.0 mm | -0.0 mm | identical |

## Regression tests

- NEW `test_toolkit_fixes.py` (Adri workhorse GLB): 10/10 PASS —
  `test_toolkit_fixes_results.json` in this PR. Covers: Z-axis
  drivers fire / X pose silent; layer guard skips covered verts and
  keeps their leg weights; key clamp trims an 8 mm over-push and the
  live base stays >= 1 mm inside a synthetic shell; no-cover
  controls record not-run; X-axis back-compat control.
- Existing `test_joints_fans.py` re-run against the fixed toolkit:
  10/11 PASS (source_state, tool1_set_built, fan_bones_created,
  fan_bones_layout, fan_drivers, fan_rotation_fractions,
  weight_conservation, volume_test, no_clobber,
  glb_export_fans_and_morphs). The one FAIL is
  `measure_glb_crosscheck` — the `measure_glb.py` path it was given
  (`build/w11-lafan1-adri/w5/measure_glb.py`) is a 0-byte placeholder
  that prints nothing, so the JSON parse fails. Harness input error,
  not a toolkit failure: the same counts were verified by hand with
  a stdlib GLB parse on the exported GLB — 747 joints (727 + 20),
  108 morph targets (6 keys x 18 prims), 22,853 verts — identical
  to the original lane's green run. The on-main
  `test_joints_fans_results.json` is left untouched.

## Files in this PR

- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/__init__.py`
  — version 1.3.2 + notes.
- `.../corrective_toolkit/joints_fans.py` — Bug 1 (axis param) +
  Bug 2 (layer guard, layered-all).
- `.../corrective_toolkit/layer_guard.py` — NEW shared cover helpers
  (detect + BVH + signed distance).
- `.../corrective_toolkit/corrective_keys.py` — Bug 3 (build-time
  clearance clamp, iterated, proximity-gated).
- `.../corrective_toolkit/test_joints_fans.py` — ROT_X driver
  assertion generalised to the preset axis (behavior-identical for
  Adri's X presets).
- `.../corrective_toolkit/test_toolkit_fixes.py` — NEW regression
  test for the three fixes.
- `.../corrective_toolkit/test_toolkit_fixes_results.json` — NEW,
  run 8: 10/10 PASS.
- `.../corrective_toolkit/TOOLKIT-FIX-v1.3.3-REPORT.md` — this file.

## Workdir evidence (not in the PR)

`~/workspace/_ceiling-100-20261116/build/w17-toolkit-fix/` — CHECKPOINT.md,
fixed-toolkit/, test logs + JSONs, out/mae-okyra/ (re-run #3),
out/megami-v25/ (re-run #2), probe9/probe6/verify outputs.

## Follow-ups (not this lane)

- Volume restoration on a layered joint belongs on the OUTER layer,
  not the base — the outer-layer fan/key build is still owed.
- The probe9 gap metric is vacuous (pass2 hides the base with
  hide_render, which scene.ray_cast ignores — pass1 == pass2);
  base_rays is the real metric. The probe script is the patch
  lane's, untouched here.
- v25's knee slice (276%) and elbow (1.3%) remain unmeasurable by
  the apex slice-polygon test — pre-existing, reproduced not-worse.
