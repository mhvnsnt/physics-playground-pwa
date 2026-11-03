# Auto-rig pipeline — in-house ARP-class workflow (Top-50 #7)

**Status: WIRED+USED (in-house build).** The paid original (Auto-Rig Pro,
~$50) stays purchase-gated for the owner; this pipeline delivers the same
workflow from free components and is what production uses.

## Behavior spec (studied from public material)

From the add-on's public docs/tutorials — the workflow, not the code:

1. **Guided placement** — markers/joints are placed on the character
   (here: measured automatically from the mesh's proportions, with a
   proportion template that can be hand-adjusted in `bone_spec.json`).
2. **One-click rig generation** — a full deform rig appears, correctly
   named for the target engine.
3. **Skinning with corrective options** — automatic weights, smoothing,
   influence limits.
4. **Retargeting** — animations move between rigs with rest-pose
   compensation; the game rig plays the library's clips.
5. **Game-ready export** — deform bones only, no control rig, engine
   naming preserved.

## Our implementation (free components combined)

| Piece | Component | License |
|---|---|---|
| Template | `bone_spec.json` — the ecosystem's own 52-joint set (names measured off a production fighter GLB; identical to what `lab/core/humanoid.js` maps) | repo |
| Rig generation + skinning | `autorig.py` — fitted armature build, bone-heat automatic weights, envelope fallback, weight smoothing + limit-total(4) correctives (the same bpy operators Rigify/CATS wrap) | repo / GPL (Blender) |
| Retargeting | world-space rotation transfer with rest-pose compensation, Hips translation scaled by height ratio; DEF- (Rigify/Quaternius) map built in | repo |
| Corrective-rig tier | **BlenRig 6** (GPL-3.0, pulled in mhvnsnt/cape-jones `production/tools/blenrig6`, local copy at `~/workspace/blend-physics-playground/addons/blenrig`) remains the hand-authored corrective rig for hero characters; this pipeline's deform-only export is the game tier underneath it | GPL-3.0 |
| Export gate | `tools/blender5/validate_gltf.py` (Khronos validator) runs on every output | Apache-2.0 |

## Run it

```bash
xvfb-run -a env -u PYTHONPATH $BLENDER -b \
  --python tools/blender5/autorig/autorig.py -- \
  --input intake_model.glb --out intake_model_rigged.glb --stage all \
  --source-anim ual_character.glb --clip Dance_Loop \
  --report intake_model.autorig.json
```

Stages can run separately (`characterize` is read-only and prints the
JSON report: meshes, existing bones, morphs, height, verdict).

## Fix history (2026-11-02, post-merge hardening)

The first merged version's proof render caught three real bugs; all
three are fixed and re-proven — the renders tell the story
(`build1-autorig-rigged-dance-after-20261102.png` = v2, exploded;
`-v3-` = core pose fixed, hand debris; `-v8-` = clean):

1. **Retarget double-transform** — pose bones were assigned a
   parent-relative matrix where `PoseBone.matrix` expects the
   armature-space matrix; children compounded the error and the pose
   exploded. Fixed: assign the desired armature-space matrix directly
   (Blender back-solves `matrix_basis`), and capture the source REST
   pose with no action applied (v2 captured frame 0 of the dance
   itself as "rest").
2. **Front detection yawed the rig 90°** — the mean-of-lowest-verts
   toe signal (~8 cm) was swamped by foot placement noise, so one rig
   was built sideways and bone-heat poisoned every weight. Fixed:
   arm-span axis determines the side axis; toe-vs-heel max extents
   pick the sign.
3. **Weight pruning rejected** — a distance-based influence audit was
   built twice (head-point, then segment thresholds) and measured:
   with the rig correctly placed, bone-heat is geographically sound,
   and stylized anatomy (mitten hands 12–19 cm from the template's
   finger segments) makes absolute thresholds misfire on most
   legitimate influences; the pruned render was visibly worse. The
   audit that ships is **orphan repair only** (verts with no deform
   influence get their nearest bone segment), which fixed the real
   `neutral_bone` shard case.

## Honest limits

- Placement is **proportion-template** based (the same starting point as
  marker auto-detection in the paid tool): non-humanoid proportions
  (very long arms, digitigrade legs, tails) need the template adjusted
  in `bone_spec.json` or a manual pass — the characterize report flags
  odd proportions before you waste a skin.
- Bone-heat skinning can fail on non-manifold/intake-messy meshes; the
  pipeline falls back to envelope weights and **says so in the report**
  (never silently). CATS-style mesh repair is the upstream fix.
- Retargeting transfers rotation + Hips translation; foot IK cleanup is
  a polish step, not claimed here. Finger pairs map when the source has
  them (Rigify DEF- sets do).
- Proof of use: checkpoint + renders in
  `~/workspace/agent-ops/proofs/top50-wiring/` — statue before
  (`build1-autorig-statue-before-20261102.png`) and the auto-rigged
  statue mid-Dance_Loop (`build1-autorig-rigged-dance-after-v8-20261102.png`:
  clean pose, articulated fingers, no debris).
