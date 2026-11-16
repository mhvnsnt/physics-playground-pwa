# Kiriko (original, SultryRenders, NOT curvy) — bone map DRAFT (confirm from build log)

Source copy: `lane11-work/kiriko/kiriko_src.blend` (28,463,254 B).
From the earlier `fullbody-demos/kiriko/kiriko_bones.json` (GLB-era map, to be
re-confirmed on the blend): hips `hip`, spine `abdomenLower`, chest
`chestUpper`, neck `neckLower`, head `head`; L: collar `lCollar`, upper
`lShldrBend`, fore `lForearmBend`, hand `lHand`, thigh `lThighBend`, shin
`lShin`, foot `lFoot`, toe `lToe`; R mirrored with `r` prefix.

## Arm-sign warning (must validate, do NOT assume Jessy's signs)

Jessy's relaxed-arm baseline (L -0.9 / R +0.9 rad on local Z) was measured
on Jessy's Rigify-FK rig. Kiriko's rig is a different rig family
(abdomenLower/chestUpper + lShldrBend) with different bone rolls. The build
must validate walk 7 + sit 37 visually: if arms read T-posed or raised,
flip Kiriko's arm-z signs (per-character config) and rebuild BEFORE the
full render. Never ship T-posed arms.

## Existing material (kept listed, NOT double-counted)

- AUTHORED_LIFE demo → relabel "inhuman walk" (staged patch; file kept,
  NOT counted as her normal walk).
- RETARGETED_v01 spine stretch: 432 frames, NOT loop-clean, spine/hips/legs
  only, arms near rest — NOT full-body.
- AUTHORED_idle_60: root-bob only (60f, loopable).
- Canonical textured phone GLB 39,333,284 B (superseded by the new set GLB
  when measured).
- New set: 9 AUTHORED clips (idle, walk, sit, lean, dance, lie, wave,
  reach, hands_on_hips), all loop-clean, bright plain background.
