# Make-your-own-character pipeline

Private, staged only. This pipeline builds ORIGINAL characters from the
construction patterns measured in `teardown/TEARDOWN.md`. It copies no mesh,
texture, rig, or file from any collected model, and no real person's likeness.
Every stage ends with proof before the next stage starts.

Tools (all free): Blender 5.2 LTS (GPL, already on this VM), Blender's built-in
Rigify concepts (metarig → generated rig, kept as two rigs), Blender shape keys
+ drivers, Blender Principled materials, glTF exporter (Blender's own), ffmpeg
for proof video. No paid tool, no copied asset. Where a step below names a
commercial tool's concept (Daz-style morphs, Genesis-style bone names), the
concept is rebuilt in Blender's own workflow — the tool itself is not used
and its files are not imported.

## Construction order (do not skip stages)

### Stage 0 — Design sheet (text + reference board, no likeness)
- Character concept in words: silhouette, build, hair, clothing layers.
- Proportions written down first (height, shoulder/hip/waist ratios as
  design targets, not measurements of any real person or collected model).
- Proof: design sheet file. Gate: if the character is meant to look like a
  specific real woman, STOP — see the Likeness gate below. No likeness work
  starts without documented approval.

### Stage 1 — Bare-skin base mesh (the character)
- One body mesh (or body + head pair), clean quad topology, single UV map,
  mirrored construction (Mirror modifier while modelling, applied at the end).
- Separate meshes from the start for: head (if separate), eyes, teeth, tongue,
  hair, and each clothing/accessory layer. Nothing is baked into the body.
- Proof: bright front + 3/4 stills of the bare base, mesh stats (verts,
  polys, UV check). No textures yet is fine at this stage; clay is honest
  here and only here — later stages must be textured.

### Stage 2 — Rig (own rig, two layers)
- Source/metarig: a simple humanoid skeleton (root, pelvis, spine chain,
  neck, head, upper/lower arms, hands with fingers, upper/lower legs, feet,
  toes). Kept hidden in the working file.
- Generated/deform rig: DEF bones driven by the source rig, plus control
  bones for FK/IK arms and legs, a jaw bone, brow/lid/lip control bones,
  and a segmented tongue chain (base + 4+ segments + IK) where the character
  needs tongue motion. Face bones are named by part (browInner, eyelidUpper,
  lipCorner…), not by index.
- Arms: the rest pose is relaxed (arms slightly out and down, elbows soft),
  never a hard T-pose as the shipped pose. A T-pose is a rigging pose only.
- Skinning: automatic weights first, then hand-checked weight painting on
  shoulders, hips, knees, elbows, fingers. Zero-weight verts on a skinned
  mesh are a fault; rigid meshes (eyes, teeth, accessories) are recorded as
  rigid by design, parented to a bone, not fake-weighted.
- Proof: bone count + layer list, weight coverage report, stills of the rig
  in a relaxed pose and in one bent-limb pose (elbow/knee bend with no
  collapsing volume).

### Stage 3 — Morphs (two families)
- Body-shape keys on the body mesh: overall build plus per-region sliders
  (waist, hips, thighs, bust size/shape, arms, legs), each as a named key
  with a driver, each checked at 0, 0.5 and 1.0.
- Face expression keys on the head mesh: brow up/down, lids, blink, smile,
  grin, pucker, frown, cheek, jaw open (bone-driven jaw + lip keys together).
  Named keys, not index numbers.
- Pose-correction keys where a bend collapses (knee, elbow, shoulder) — the
  Kiriko/Qhala pattern: a correction key per problem bend, driven by the
  bend bone's rotation.
- Proof: a still per key family at full value, plus a morph sweep still
  (0 → 1) for the headline body slider.

### Stage 4 — Materials and textures (role maps, original art only)
- Principled BSDF trees per region: BaseColor + Normal + Roughness maps,
  painted/created for this character only (procedural maps or original
  paintings — never another model's images, never a photo of a real person
  unless the Likeness gate is passed and the photo is hers to use).
- Eyes: separate eye meshes with their own iris/pupil materials; hair: its
  own material and, when large, its own hair rig (Adri pattern).
- Proof: textured front + 3/4 stills, bright lighting, plain background,
  per-mesh image list. A clay still at this stage is a failure, not a proof.

### Stage 5 — Clothing and accessories (layers over the base)
- Each garment is its own mesh on the same rig, with its own ARMATURE
  modifier; where it covers the body, the body gets a Mask modifier for
  that region (Daldri/Pond pattern).
- Hair, footwear, eyewear, props: same rule — separate mesh, same rig,
  recorded by name. Removals are recorded by name; the bare base is never
  edited to fit a garment.
- Proof: stills with each layer on, and one still with all layers off
  (bare base intact underneath).

### Stage 6 — Motion (life before shipping)
- Idle: breathing (chest scale/rotation), blink/gaze, arm/upper-body sway.
- At least one authored or retargeted locomotion or gesture clip from an
  open licence (CMU, Quaternius CC0), retargeted to this rig's own bone map.
- No T-posed file is ever presented as alive. A motion file with no arm,
  face, or upper-body movement is a failed motion file.
- Proof: a motion video (bright, plain background) showing idle + gesture,
  plus a loop-closure check where the clip is meant to loop.

### Stage 7 — Phone export + landing proof
- Export copy only: strip control/widget shapes, apply the Mask rule
  (delete exactly the masked verts, because glTF ignores Mask modifiers),
  keep the full deform rig, keep textures at full size for heroes
  (2048 px max on phone, 4096 px only where the original art supports it).
- Export, then re-import the GLB and verify: bone count exact, every mesh
  skinned or recorded rigid, every mesh textured, actions present.
- Proof: phone-GLB side-by-side stills vs the Blender render (mesh by mesh,
  texture by texture), plus the motion video from Stage 6 playing from the
  GLB. Landing happens only after Jay judges this proof.

## Per-character template checklist

Copy this block per character and fill it; an empty box is a remaining stage,
never a pass.

- [ ] Stage 0 design sheet (no likeness, or Likeness gate passed + approval filed)
- [ ] Stage 1 bare base mesh + stats + stills
- [ ] Stage 2 rig (source + deform, bone count, weight coverage) + relaxed-pose stills
- [ ] Stage 3 body keys + face keys + correction keys + sweep stills
- [ ] Stage 4 materials (per-region map list) + textured stills
- [ ] Stage 5 clothing layers (each named, masks recorded) + layer stills
- [ ] Stage 6 idle + clip + motion video
- [ ] Stage 7 GLB re-import verification + side-by-side proof + Jay's judgement

## Comparison table — studied model vs pipeline adoption

| Construction step | Adri | Kiriko | Qhala | Daldri | Pond | Pipeline adopts |
|---|---|---|---|---|---|---|
| Base mesh | Daz base, per-region meshes | Genesis 8 base, 20,516 verts | Custom body+head, 15,439 + 7,709 | Daz base, 23,822 body | Single body 20,911 + suit | One bare base (body or body+head), clean quads, separate part meshes |
| Rig layers | Daz 727 + hair rigs 89/57 | Genesis 246 + Rigify 624 | Metarig 774 + generated 1,463 | Metarig 174 + generated 1,046 | Single rig 224 | Source rig + generated deform rig, both kept; ship the full deform rig |
| Face system | Rigify face bones + tongue chain 18 | Genesis FACS keys (415) + Rigify face bones | 37 head keys + tongue chain 15 segments | Rigify face bones, body keys 31 | 67 body keys, plain bone rig | Face keys + face bones together: keys for expressions, bones for jaw/tongue/eyes |
| Morph organisation | Diffeomorphic morph system | 415-key Daz set + 268 panty pose keys | 35 body + 37 head, named sliders | 31 body keys | 67 body + 10 suit, shared set | Two families (body / face), named keys, drivers, correction keys per bend |
| Materials | Per-region diffuse+bump, wet/spec maps | Per-region diffuse+normal, 74 images | BaseColor+Normal+glow, 4096 px, packed | Principled + vertex-colour mixing, 42 materials | Simple BaseColor+Roughness, 2048 px, packed | Role maps per region (BaseColor, Normal, Roughness), original art only |
| Clothing | Separate meshes on same rig | Separate skinned/rigid meshes | No clothing meshes (base is the character) | Full layer stack + Mask + Solidify + Subsurf | Suit/gloves/boots + Mask on body and suit | Separate garment meshes, Mask where covered, export-copy masked-vert deletion |
| Hair | Two hair rigs, 150k verts | One 217k-vert hair mesh | Brows/lashes as meshes + head keys | Several hair meshes, mirrored | 1,224-vert hair on main rig | Hair sized to its rig: small hair rides the main rig, large hair gets its own rig |
| Phone export | Drops hair rigs + clothes (FAULT) | Drops Rigify rig + meshes (FAULT) | Drops glow maps, downsamples (FAULT) | Drops metarig + face maps (FAULT) | Drops to 52-bone skeleton (FAULT, fixed by boots job) | Full rig + full maps + full meshes, verified by GLB re-import |

## Likeness gate — producer rule, not a technical step

NO real woman's exact likeness is built in this job. No persons are named
here and no reference photos have been supplied for any likeness build.

Before any specific real person's likeness is ever built:
1. That person must give documented approval first — in writing, naming the
   likeness use (private game use, and separately any other use). A verbal
   "she's fine with it" from anyone else is not approval.
2. The approval, the reference material she provided herself, and the scope
   (private only, unless she approves otherwise) are filed with the character
   record before modelling starts.
3. The likeness stays private unless she approves otherwise in writing.
   Private use does not become publishing, sharing, or selling later without
   a separate approval.
4. If approval cannot be documented, the character is built as an original
   character that does not reproduce her likeness, or it is not built.

This gate is not worked around by building "close enough" or by starting
from a photo without approval. Any future likeness request that arrives
without documented approval stops at Stage 0.
