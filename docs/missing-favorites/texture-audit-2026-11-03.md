# Qhala texture + full-model audit — 2026-11-03

Plain first: the skin pictures themselves are NOT speckled. They are smooth, dark purple/black skin with bright neon green markings. The speckled, patchy look in the first picture came mostly from how that picture was rendered, plus a few real material settings that make the neon lines too loud and the face too dark. The original file is not missing textures — all 14 pictures are packed inside it.

## What the picture got wrong (render side, Muse-side)
- First picture was Cycles at only 8 samples, small (480x640), character far away, against a busy garden background picture that is also the only light. Dark skin + low samples + bright background = grain and speckle.
- The file itself has NO lights and NO camera. It is set to Eevee, not Cycles. So any render needs its own camera and lights added — the first picture did not have a proper studio light setup.
- The garden background picture (chinese_garden_4k.hdr, 4096x2048, packed) fights with the character for attention and lights her unevenly.

## What is real in the original file (source side, to fix in the working copy, never by blaming the download)
- Body skin picture: dark purple/black with neon green tribal markings, 4096x4096. Head skin picture: mostly black with neon green hood trim. That dark base is the design, not a missing texture — but it needs light to read, it will always look black in a dark render.
- Glow picture is plugged straight into glow (emission), and the glow-trim picture drives how strong that glow is. So the neon lines glow at full strength even in daylight, and they overpower the skin. Fix: turn glow strength down for a normal showcase, keep full glow only as a separate glow mode.
- Head glow is a special case, checked pixel by pixel: the head glow picture is identical to the head skin picture (0 difference at preview size, same average colour). So the face is not just glowing on its trim lines, it is glowing its whole skin picture again. That doubles the neon trim and makes the face read dark with bright green lines instead of lit skin. Fix: give the head a trim-only glow picture, or turn head glow way down for a normal showcase.
- Head roughness (how shiny/dull the face is) is driven by the eye-mask picture, which is almost all black with two small white eye shapes. That picture is meant to mask the eyes, not to set shine for the whole face. Fix: give the face its own even roughness, use the eye-mask only for the eyes.
- Mouth bump (normal) strength is 5.0 — five times normal. That will look cracked/noisy up close. Body and head are 1.0, which is normal. Fix mouth to 1.0.
- Eyebrows use a plain black material with no picture at all. Eye sockets use a plain black material too (376 faces on the head). Black is right for sockets inside, wrong if any of those faces show on the surface — check the head faces by material slot before calling it done.
- Eyes: iris and sclera are inside grouped nodes, not simple pictures, and the phone copy lost their pictures entirely — in the phone file they have no skin picture, so eyes will look flat/grey there. Fix: bake/flatten the eye materials for the phone copy, or give the phone copy simple eye pictures.
- Eyebrows and eyelashes: eyelashes list 4 materials but all 83 faces use only slot 0, so the other 3 slots are dead weight. Eyebrows are a tiny 30-face mesh using the black material.
- All materials use hashed transparency. Nothing here needs transparency except maybe lashes, so that setting can cause dither/speckle in some viewers. Fix: set body/head/mouth/nails to opaque, keep transparency only where a picture actually has see-through parts.

## Mesh, rig, and movement — all areas, not just texture
- Real shape: body 15,439 points / 16,800 faces, head 7,709 / 8,328, claws, tongue, eyes — about 36,667 faces total before smoothing. All faces are smooth-shaded, all skin UVs sit inside 0-1, no UV outside the picture. Good.
- Smoothing: body smoothing level 1, head level 2, plus head has a shrink-wrap to the eyes. That is why Blender warned the head mesh "may be exported wrongly" for the phone file — the phone export has to bake that smoothing/shrink-wrap down first, not just copy the raw head.
- Rig: two rigs in the file — qhala_rig 1,463 bones (the live one) and cobra_girl_metarig 774 bones (hidden, the build rig). Body and head each have TWO bone modifiers, both turned on, both pointing at the same live rig. At rest pose that does nothing visible, but the first time she moves it will deform twice. Fix: delete the duplicate bone modifier, keep one.
- Tongue: one broken driver — tongue14 spline bone, Blender warns it on every load. Fix or remove that driver, then re-test tongue movement.
- Shape sliders: body 35, head 37, all at 0 at rest (thicc, belly, hips, thighs, arms, butt, legs, tail thickness, chest shapes, nipple/areola sizes, etc. on body; face sliders on head). 9 drivers on body sliders, 2 on head. No animation clips at all in the file (0 actions) — motion must be made, labelled AUTHORED, never claimed as a real clip from the file.
- Weighting: every body and head point has some bone weight, but body has 35 empty bone groups and head has 137 empty groups (bones with no points). Clean those out for the phone copy, they are dead weight, not a break.
- No lights, no camera, no animation in the file — all three have to be made for a showcase, they are not missing from the download, they were never in it.

## Phone copy — what it kept and lost
- Phone file: qhala_phone.glb, 67,346,196 bytes, 8 meshes, 2 skins (1,463 + 774 joints), 11 pictures, 0 animations.
- Kept: body/head/mouth skin, glow, normal pictures, nails picture.
- Lost/changed: eye pictures (iris/sclera flat), glow-trim pictures dropped (glow still full strength 1,1,1), head eye-mask turned into a shine/metal picture (wrong use), a plain black "Material" for the Cube meshes, head mesh warning still open, no animations.
- Phone size: 4096 pictures are too heavy for a phone copy. Keep 4096 in the original, make a 1024/2048 phone set.

## Fix order
1. Re-render proof first, before changing the model: close framing, plain background, studio lights, higher samples, glow turned down — to prove the skin pictures are smooth when lit right.
2. Fix the render/showcase settings (lights, camera, background, samples, framing).
3. Fix materials in a working copy: glow strength down / glow mode separate, face roughness even, mouth bump 1.0, eye-mask only for eyes, opaque where no transparency is needed, eyebrows/eyelashes checked face by face.
4. Fix the rig copy: one bone modifier, tongue driver fixed, empty bone groups cleaned, head smoothing baked for phone.
5. Re-export phone copy with eye pictures baked, glow at showcase strength, 1024/2048 pictures, then re-check it loads textured and moves.
6. Only then: Pass 2 motion video, bone map, live mini. Do not call Qhala wired until those are done.
