# Rigify vs Daz Genesis (MHX / Diffeomorphic) — not the same rig

| | Rigify (Blender) | Daz Genesis (Daz Studio) via Diffeomorphic |
|---|---|---|
| Where it lives | Blender, bundled, GPL | Daz Studio first; imported into Blender by Diffeomorphic |
| Rig type | Generated from a metarig: DEF/ORG/MCH + controls, IK/FK | Genesis figure rig, imported as MHX (or Rigify-converted by Diffeomorphic) |
| Face | Face bones from the human metarig; expressions need shape keys/drivers from the model | Genesis morphs / expressions (e.g. Daz expression products) |
| Licence note | Blender GPL | Daz content is Daz-owned; only use Genesis figures the user legally owns, private use only |
| Phone copy | GLB keeps DEF bones + skin + baked clip only | Same GLB limit applies after import |

**Translation between them is the retarget map, not a shared rig.**
Physique Lab's 21-job universal bone map (WH-Canonical-22, Western Heart
`lab/skeleton/canonical_skeleton.json` + `retarget_maps.json`) translates
job names (hips, spine, chest, neck, head, arms, legs, feet, toes) to
each rig's bone names. An animation made for Genesis does not play
directly on Rigify, and vice versa — it must be retargeted through that
map, and the result must be labelled retargeted, never as an embedded clip.

**For Kiriko / Lae'zel style models:** most SmutBase Blender models in
this project already carry a Rigify rig in the `.blend`. Keep that rig.
Do not re-rig a Rigify model as Genesis, and do not re-rig a Genesis
model as Rigify unless the user asks for a conversion — convert by
Diffeomorphic import + retarget, and measure the result.
