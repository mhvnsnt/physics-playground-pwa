# Full-body demos — Pass 1 showcase + Pass 2 motion

Order per character: Pass 1 (T-pose allowed, first time only, full
hair/texture/eyes) then Pass 2 (motion, no stuck T-pose after that).
System-level life study: docs/life-systems-study.md, lab/life-systems.js.

## Kiriko — DONE, both passes
- Source: original Kiriko Blacked.blend (SultryRenders, original/normal,
  NOT curvy) + textures/ 169 MB, loaded as-is; phone copy
  kiriko_phone_textured.glb, 39,333,284 B, 4 meshes, 29 materials,
  30 textures / 14 images, 1 skin, 246 joints.
- Pass 1 full .blend: kiriko_pass1_fullblend.png (1080x1080, Cycles,
  green hair topknot + white bow, eyebrows, eyelashes, eyes/irises/
  pupils/sclera/cornea/moisture, face/lips/teeth, tattoos as in file).
  Pass 1 phone copy: kiriko_pass1_tpose.png (480x480, Cycles 8 samples).
- Pass 2: kiriko_pass2_motion.mp4, 480x480, 3.1 s, 31 sampled frames,
  action AUTHORED_LIFE (labelled AUTHORED, not a real clip — source
  .blend has 0 actions). Keyframed chains, measured from phone GLB:
  Genesis 246 bones; hips=hip, spine=abdomenLower, chest=chestUpper,
  neck=neckLower, head=head; L/R collar, ShldrBend, ForearmBend, Hand,
  ThighBend, Shin, Foot, Toe; 44 finger bones (Index/Mid/Ring/Pinky/
  Thumb x3 + carpals); toe bones incl. BigToe + 4 SmallToes x2;
  face bones incl. eyes, brows, eyelids, jaw, tongue; jiggle bones
  lPectoral/rPectoral (+drv). No named butt bone in Genesis phone GLB —
  butt jiggle in Physique Lab is driven by thigh/pectoral chains +
  XPBD, not a butt bone name; do not invent one.
- Honest limits: motion at 480 px is subtle — arms bend, elbows bend,
  knees bend, head turns, fingers curl (finger curl is keyframed but
  not individually readable at 480 px); shoulder rotation axis on
  Genesis gives modest arm raise, not a full overhead raise. Jiggle
  is lag/settle keyframes on pectoral bones + intermediate breath
  keys, NOT a Wiggle Bones bake on this character yet. Wiggle Bones
  1.1.2 bake was proved only on a 5-bone test chain, not a real
  character — that bake is still owed per character.
- Original .blend rigs (for reference, not phone): Genesis 246 +
  Rigify 624 (Rigify drives Genesis via 234 Copy Transforms), 415
  shapekeys, 74 images, 0 missing, 0 actions.

## Lae'zel — DONE as a measured real-clip demo, with a quality caveat
- Source: laezel_real.glb, 4,756,452 B, BG3 Female Rig 418 bones
  on import (417 in earlier bone-map doc — 1 extra is the .001
  rig object; do not quote both as one number), 1 skin,
  action 'BG3 Female Rig.001|Scene' frame range 0.8-120 in this
  GLB excerpt (full .blend clip is 1-501).
- Pass 1: laezel_pass1_tpose.png (480x480, Cycles 8 samples).
  Pass 2: laezel_pass2_realclip.mp4, 3.2 s, 16 sampled frames
  1-151 step 10 at 5 fps. Movement proved by pixel diff:
  frame 1 vs 51 mean abs diff 1.524; frame 1 vs 111 diff 0.012
  (action ends at 120, pose returns toward rest).
- CAVEAT, honest: this phone GLB has 0 textures on the local
  copy, so the render is dark clay, not textured skin/hair/eyes.
  Per Jay's correction, his direct load of the original is
  perfect — the clay/dark result is Muse's local phone copy,
  not a property of his download. Do NOT present Lae'zel's
  phone-copy render as a textured showcase. A textured
  Lae'zel showcase needs the original .blend loaded with its
  textures linked, which was not re-proved in this job.
- Jiggle chains (measured GLB): Pectoral L/R, Butt L/R,
  abdomenLower/Upper, ThighBend L/R, Tail0-15.

## Adri — DONE, both passes, from the original .blend (2026-11-03)
- Source: ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend
  (340 MB), loaded as-is with load_ui=False; phone copy
  adri_phone.glb 85,331,312 B was inspected but NOT used for the
  renders, because the phone GLB is body-only (Adri Mesh + a helper
  icosphere, no hair/clothes meshes) and would have come out bald.
- Measured: Adri Rig 727 bones (plus Hair 1 Rig 89, Hair 2 Rig 57),
  161 meshes, 106 images, 0 missing by filepath check, 0 actions,
  9 lights. Body 20,525 verts, 557 shapekeys (prior diag).
- Pass 1: adri_pass1.png (1080x1080, Cycles, 16 samples, denoised,
  grey studio world, file lights kept, WGT widgets + floor Plane
  hidden, rest pose). Textured as in file: curly brown hair,
  face/eyes/lips, multicolour fishnet-pattern top + matching
  shorts with neon green trim, tan skin with texture detail.
  NOTE: an earlier Workbench card showed flat black top/shorts,
  tan skin, red/white hair — those were Workbench base colours
  only, NOT the Cycles textures. Do not quote that card as the
  textured look.
- Pass 2: adri_pass2_motion.mp4, 480x480, 3.1 s, 31 frames at
  10 fps, action AUTHORED_LIFE (labelled AUTHORED — source has
  0 actions). FK chains: hips/torso/chest/neck/head,
  upper_arm_fk/forearm_fk/hand_fk/thigh_fk/shin_fk/foot_fk/
  toe_fk L+R, 24 finger bones, pectoral.L/R jiggle keys,
  eye.L/R, jaw lowerJaw(drv). IK_FK set to 1 on all four limb
  parents (file default 0 = IK mode ignores FK keys — that bug
  was found and fixed on Jessy first, see below).
  Movement proved: frame 31 vs 1 mean abs diff 3.023,
  frame 61 vs 1 diff 3.266, frame 91 (return to pose A) 0.136;
  frame 31 viewed: left arm raised, right leg stepped with bent
  knee, head turned.
- Honest limits: Cycles needed VM-memory limits to fit this
  7.7 GB machine under parallel jobs — texture cap 1024,
  subsurf cap 1, 2 threads (peak ~2.4 GB at 480 px); full-res
  textures + full subsurf OOM-killed the render repeatedly
  (exit 137), which is a machine limit, NOT a broken source
  file. Jiggle is lag/settle keys on pectoral bones, NOT a
  Wiggle Bones bake yet. Finger curl is keyed but not
  individually readable at 480 px.

## Jessy 2.0 — DONE, both passes, from the original .blend (2026-11-03)
- Source: Jessy_v2.blend (27 MB, browser_downloads
  sess-3768164200), loaded as-is; phone copy jessy_phone.glb
  15,701,368 B matches the task size.
- Measured: Rig.BloodySussy 525 bones + Rig.Base.BloodySussy
  104 bones, 7 actions all 0 frames (Area/Camera/Esfera
  actions, no character motion), 10 images, 1 missing:
  seamless-human-skin-normal-map_550v550.jpg (author's local
  path //../../../RandomBS/My Art Folder/3D/..., not packed) —
  skin renders slightly less detailed, but body/face/hair/
  clothes textures are present and the render is textured,
  not clay. Do not blame the source file for that one missing
  normal map.
- Pass 1: jessy_pass1.png (1080x1080, Cycles, 32 samples,
  denoised, grey studio world, rest T-pose after pose clear).
  Textured as in file: brown spiky hair, face/eyes/teeth,
  red top, blue pants, grey shoes.
- Pass 2: jessy_pass2_motion.mp4, 480x480, 3.1 s, 31 frames at
  10 fps, action AUTHORED_LIFE (labelled AUTHORED).
  FK chains: hips/torso/chest/neck/head, upper_arm_fk/
  forearm_fk/hand_fk/thigh_fk/shin_fk/foot_fk/toe_fk L+R,
  24 finger bones, breast + Butt.L/R.000 jiggle keys,
  Eye.L/R. First Pass 2 attempt rendered rest pose only
  because (a) unanchored bone search matched MCH-/ORG-
  mechanism bones first and (b) file default IK_FK=0 (IK
  mode) ignores FK keys; both fixed — exact FK names +
  IK_FK=1 keyed on upper_arm_parent/thigh_parent L+R —
  and re-rendered. Movement proved: frame 31 vs 1 diff
  7.327, frame 61 vs 1 diff 7.778, frame 91 diff 0.905;
  frame 31 viewed: left arm raised, right leg stepped with
  bent knee, head turned.
- Honest limits: jiggle is lag/settle keys, NOT a Wiggle
  Bones bake yet; finger curl keyed but not individually
  readable at 480 px.

## Qhala, Daldri, Conduit, Melanie, Kasumi, Chun-li Summer — NO FILE ON DISK
- No .blend/.glb for these five was found in workspace phone-GLB
  folders or browser_downloads sessions in this job. They cannot
  be shown, rendered, or bone-counted until downloaded — that is
  a separate download job, not a render job. Do NOT invent renders
  or bone counts for them. Qhala appears as a served models-data
  entry only; no Qhala model file was found locally in this job.

## Jiggle / life systems wired (code, not a per-character bake yet)
- lab/life-systems.js: breath 14->18/min, heart 72->100 bpm,
  heat 37 + 3.5*S^2, pelvic pulse 0.02 + 0.06*S, wetness roughness
  0.6 -> 0.02, saturation step, intensity decay to neutral.
- Physique Lab defaults: Verlet jiggle 60 / 1.4 / -9.8, XPBD
  12 / 0.12 / 0.8. Wiggle Bones 1.1.2 is the chosen Blender bake
  route; per-character Wiggle bake remains owed.
