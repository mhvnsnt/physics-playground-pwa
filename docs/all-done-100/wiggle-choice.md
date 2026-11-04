# Wiggle route choice — CHOSEN, no decision left for Jay

## Choice (one route)

**Wiggle Bones 1.1.2 in Blender 5.2** (Hans-xwh/wiggle-bones, GPL-3.0,
Blender Extensions, described as "fully fixed for Blender 5.0").
This is the 5.2-native choice, and it is the route to use from here
on. No further choice is needed from Jay.

## Why this route, from measured evidence (2026-11-03, headless
5-bone test chain: 0.3 m/bone, root swung 0 -> 40 deg about X frames
1-20, hold to 60, root non-wiggly, tail_02-05 wiggle tail, stiff 60,
damp 0.4, bake = `bpy.ops.wiggle.bake()`)

| Route | Measured result |
|---|---|
| Blender 5.2 + Wiggle 2 original 2.2.4 (upstream master, Apr 2024) | FAILED — `'Bone' object has no attribute 'select'`, at wiggle_2.py line 666, called from bake line 698. Nothing baked (baked diff vs rigid 0.0 m). |
| Blender 5.2 + Wiggle 2 PR #116 fork file (Labhatorian fork code, module "Wiggle 2 (Fork)" 2.0.2) | FINISHED — action `WiggleAction`, baked tip still follows wiggle path with wiggle disabled, baked tip f60 [0, -0.6369, -0.6228], baked max diff vs rigid 1.8868 m, identical to the 4.2 run. BUT upstream master has NOT merged this fix — a fresh clone of master still has the bug, so the fix must come from the PR/fork file, not from upstream. Unmerged = fragile supply chain. |
| Blender 4.2.3 + Wiggle 2 original 2.2.4 | FINISHED — proven fallback, 600 keyframe points counted on the tip bone, same baked tip as above. BUT it means dropping back to Blender 4.2 for wiggle work while the rest of the pipeline is Blender 5.2. |
| Blender 5.2 + Wiggle Bones 1.1.2 (CHOSEN) | FINISHED — bake works, action `WiggleAction`, baked max diff vs rigid 1.8868 m, settled baked tip f60 [0, -0.6369, -0.6228] — the SAME settled baked pose as both other working routes. It is installable from Blender Extensions (a maintained distribution channel, not an unmerged PR file), it is GPL-3.0, and it runs natively on the pipeline's Blender 5.2. |

Decision logic, in plain words: the original 5.2 route is broken;
the PR #116 route works but depends on an unmerged fork file that
upstream could leave behind; the 4.2 route works but splits the
pipeline across two Blender versions. Wiggle Bones 1.1.2 is the only
route that is simultaneously working, 5.2-native, and distributed
through a maintained channel. That is why it wins.

## Honest caveats (not hidden)

- Live (pre-bake) motion differs slightly from original Wiggle 2:
  live max tip diff 2.0276 m vs 1.934 m; live tip f60
  [0, -1.0474, -0.4512] vs original's [0, -0.9216, -0.5395]. The
  SETTLED BAKED pose matches exactly, so baked output is
  cross-validated — but live preview feel will not be pixel-identical
  to original Wiggle 2. Judge baked output, not live preview, when
  comparing.
- The test recipe (flat stiff 60 / damp 0.4) is UNTUNED: the tip swung
  about 1.9 m off the stiff path on a 1.5 m chain. Baking works; the
  feel per character is not tuned yet. Each character still needs its
  own stiffness/damping tuning and Jay's preview before its jiggle is
  called good.
- No Wiggle bake is claimed on a real character yet — only on the
  5-bone test chain above. Physique Lab's own Verlet/XPBD labs stay
  as the fallback.
- Under Blender 5.2 layered actions, tip keyframe-point counting read
  0 despite baked motion; the baked-trajectory check (motion persists
  with wiggle disabled) is the proof used for 5.2 routes. In 4.2 the
  count worked (600).

## Adaptation note (for anyone running the old scripts)

Old Wiggle 2 scripts used flat bone properties. Wiggle Bones 1.1.2
uses a grouped property layout on the pose bone:

- `pose_bone.wiggle.enable`
- `pose_bone.wiggle.tail`
- `pose_bone.wiggle.stiff`
- `pose_bone.wiggle.damp`
- `pose_bone.wiggle.chain`

Adaptation required: rewrite any script that set flat Wiggle 2
properties to set the grouped `pose_bone.wiggle.*` properties
instead, then bake with `bpy.ops.wiggle.bake()` as before and verify
with the baked-trajectory check (disable wiggle, confirm the baked
motion still plays). Do NOT paste old flat-property scripts into
Wiggle Bones 1.1.2 expecting them to work unchanged.

## Fallback order (if the chosen route ever breaks)

1. Wiggle Bones 1.1.2 in Blender 5.2 (chosen, above).
2. PR #116 fork file in Blender 5.2 (works, unmerged — keep a local
   copy of the fork file; do not rely on a fresh upstream clone).
3. Blender 4.2.3 + Wiggle 2 original 2.2.4 (proven, but splits the
   pipeline to an older Blender).
4. Physique Lab's own Verlet/XPBD labs (always available, no Blender
   add-on needed).

Evidence files (prior job, not re-created here):
`all-done-100-work/diffeo-wiggle/results.json`,
`wiggle52_bones.json` (chosen route), `wiggle52_pr116.json`,
`wiggle52_orig.json` (failed route), `wiggle42_orig.json` (fallback).
