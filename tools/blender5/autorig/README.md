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
  `~/workspace/agent-ops/proofs/top50-wiring/` (before/after + the rig
  playing a retargeted clip).
