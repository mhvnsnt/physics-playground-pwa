# Jessy 2.0 — bone map + set inventory (Lane 11, working copy only)

Source (original untouched): `browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend`
(27,588,506 B). Working copy: `lane11-work/jessy/jessy_work.blend`.

## Rig (own rig only)

- Main rig: **Rig.BloodySussy, 525 pose bones**. Second armature in file:
  Rig.Base.BloodySussy, 104 bones (base rig, not posed by this set).
- Source actions: 7, all 0 frames (AreaAction, AreaAction.001, CameraAction,
  Esfera_acción.003/.008/.009/.010 — the Esfera ones are single-key sphere prop
  actions, NOT body clips; the library correctly counts NO Jessy clip before
  this lane).

## 21 standard jobs (measured from the working copy)

| Job | Bone |
|---|---|
| root | root |
| hips | hips |
| spine | torso |
| chest | chest |
| neck | neck |
| head | head |
| collar L / R | shoulder.L / shoulder.R |
| upper arm L / R | upper_arm_fk.L / upper_arm_fk.R |
| forearm L / R | forearm_fk.L / forearm_fk.R |
| hand L / R | hand_fk.L / hand_fk.R |
| thigh L / R | thigh_fk.L / thigh_fk.R |
| shin L / R | shin_fk.L / shin_fk.R |
| foot L / R | foot_fk.L / foot_fk.R |
| toe L / R | toe_fk.L / toe_fk.R |

Posing uses the FK bones in the ORIGINAL blend, AFTER a working-copy-only
FK/IK switch repair (original untouched): the source file ships the ORG
Copy Transforms IK driver stuck at constant 1.0, so ORG always equalled the
IK bone and FK keys were dead — measured in this lane (FK rotation moved no
mesh vertex; sit/walk renders came out identical to rest). The working copy
sets FK copy influence 1 / IK copy influence 0 on 14 ORG bones (both arms +
both legs: ORG-thigh/shin/foot/toe and ORG-upper_arm/forearm/hand, L + R),
i.e. standard Rigify FK mode. The phone GLB stays REJECTED for posing
(Rigify FK does not move the mesh in the exported GLB, torso rotation tore
clothing) — the new phone GLB is a baked-NLA playback export
(force-sampled), and its playback is verified by re-parse (see set report),
not by FK posing in a viewer.

## Everything else attached (nothing dropped silently)

- Meshes: 179 in file; main character meshes all parented to Rig.BloodySussy:
  Jessy.Body 12,829 verts (Jessy.Skin, Jessy.Noshine, Teeth), Jeesy.Hair 2,059,
  Jessy.Pants 1,997, Jessy.shirt 714, Jessy.Bra 622, Jessy.Tennis 606,
  Jessy.Eye.L/R 88 each. Remaining objects are Rigify widgets (WGT-*) and
  scene props/spheres — kept in the work blend, excluded only from the
  camera-fit bounds calculation.
- Shape keys: Jessy.Body 46, Jessy.Bra 29, Jessy.Pants 17, Jessy.shirt 17.
- Images: 10, 7 packed. NOT packed (source state, not a break by this lane):
  JessyHair, Render Result, and `seamless-human-skin-normal-map_550v550.jpg`
  (author's local path `/home/hatch/RandomBS/My Art Folder/3D/...`, does not
  exist on this VM — Cycles warns, render continues textured; skin is
  slightly less detailed, as the showcase already states).
- Textures in the working copy are capped at 1024 px (working copy only).
- Removed or hidden for a variant: NONE. No bare-base variant is made in this
  lane; the set uses the character as she came (bra/shirt/pants/shoes on).

## New animation set (9 clips, all AUTHORED, all loop-clean)

idle 60f, walk 48f, sit 72f, lean 72f, dance 96f, lie 72f, wave 60f,
reach 60f, hands_on_hips 60f — all at 24 fps, start pose = end pose = relaxed
rest (arms relaxed, elbows bent, never T-pose in motion; walk arms swing
opposite their own leg). Jiggle = authored lag/settle keys on the breast
(ORG-/DEF-/plain breast chains) and butt chains, amplitude 0.04 rad (idle),
0.07 rad (walk), 0.08 rad (dance), lag phase 0.7–0.9 rad — NOT a Wiggle Bones
bake (addon not installed in this Blender; no bake is claimed).

## Validation (internal stills only — NEVER delivered as motion proof)

- Walk frame 7 (full stride): legs in stride, arms hanging relaxed at sides,
  NOT T-pose. Sit frame 37: seated, knees bent, hips lowered, arms relaxed.
- Bright plain background, full-body framing, Cycles CPU 8 samples with
  denoising, Subsurf simplify capped at viewport level 1 for motion frames
  (render setting only, model untouched). Full set renders at 480×480.

## Live mini in app

NOT proven (menus/deploy blocked elsewhere). Phone GLB + videos are the
deliverables of this lane; in-app live-mini proof is owed by the deploy work.
