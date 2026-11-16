# Qhala — attached-items checklist, complete-to-100% job

Source: Qhala_Upgrade_Version_1.1.blend, creator AnnoAD, CC BY-NC-SA 4.0,
page https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/
Original MD5 d389801a9aaacb9298822d077ffdec99 — verified unchanged, untouched.
Working masters: qhala_FIXED.blend (fix job) → qhala_COMPLETE.blend (this job).
Phone: qhala_phone.glb (old) → qhala_phone_fixed.glb (fix job) → qhala_phone_complete.glb (this job).

## What the original came with — and where it is now

- Meshes (8 character meshes, plus WGT rig-control meshes): body, head, mouth (part of head
  mesh, material slots), tongue, Tiny Eye, brows (Cube), lashes (Cube.002), hand claws,
  feet claws — ALL present in original, fixed master, complete master, and phone GLB.
- Shape keys: body 35, head 37, feet claws 2, brows 7, lashes 40, eyes 15 — ALL present
  in every master. Phone GLB: body 34 targets, head 36, feet claws 1 (Basis is not a
  target, so these are complete). Brows/lashes/eyes targets were 6/38/13 in the OLD phone
  GLB, then 0 in the fixed phone GLB because the old phone script deliberately cleared
  their shape keys — that was a regression, and the complete GLB restores them by NOT
  clearing shape keys and NOT manually applying Mirror/Subsurf.
- Pictures: 14 packed in the original (body/head/mouth base, normal, glow, glowTrim,
  head eyemask, nails, garden HDR). Fixed/complete masters have 16 (the 14 + 2 new
  trim-only glow pictures, derived from original glow × trim mask). Phone GLB has 10:
  body/head/mouth base + normal + trim glow + mouth glow + nails — full glow pictures
  are kept in the master for the separate full-glow mode, eyemask is kept in the master
  but intentionally NOT used in the phone GLB (it is almost all black and is not a shine
  picture; head roughness is even 0.4 instead).
- Eye pictures: there are none in the original — Tiny Iris/Sclera are procedural node
  groups with no Principled node and no image. A diffuse bake came out black twice
  (emission-driven) and was discarded. Phone eyes use flat colours sampled from the
  proof render: iris yellow-green (0.65, 0.85, 0.15), roughness 0.3; sclera off-white
  (0.95, 0.95, 0.95), roughness 0.4. Pupil shape is geometry/shapekey-driven, iris is a
  ring over the black socket, so it reads as a yellow-green eye with a dark pupil.
  Verified in Blender renders (eyes open green at frame 73, closed at blink frame 37).
  Headed viewer check of the phone GLB eyes is still owed by the parent.
- Rigs: qhala_rig 1,463 bones (character rig, used everywhere), cobra_girl_metarig
  774 bones (hidden build rig, kept hidden and untouched — it is not a second character
  rig, and it is present as a 774-joint skin in the phone GLB, same as the old GLB).
- Actions: 0 in the original. There is no real clip to attach, and none is claimed.
  Motion is AUTHORED: QHala_AUTHORED_LIFE_v01, 144 frames @ 24 fps, loop first=last,
  hips/spine/head sway, arm IK swing with arms dropping from T-pose, leg weight shift,
  tail sway, gaze, tongue, blink, smile, lips part, eyebrow up.
- Materials: body, head, mouth, nails, socket_inner, Material (brows/lashes),
  Tiny Iris, Tiny Sclera — all present, roughness 0.4 body/head/mouth, mouth normal 1.0
  (was 5.0), trim-only emission at strength 1.0, brows/lashes dark purple-grey 0.6.
- Lash material slots: original had 4 (Material, head, mouth, socket) but ALL lash faces
  use slot 0, so the other 3 were dead. The fix job removed them; the complete master
  restores all 4 slots, faces still all slot 0 — render and GLB unchanged, inventory
  now matches the original exactly.
- Lights/camera: none in the original. Fixed/complete masters add Qhala_Camera + 4
  lights (key sun, rim sun, fill, front), bright plain background. GLBs have no
  lights/camera by design.
- Duplicate armature modifiers (body 2, head 2, both on, same rig): FIXED — 1 each.
- Tongue14 orphan driver (warning on every load): FIXED — removed, fixed/complete
  files load with no warning.
- Empty vertex groups (body 35, head 137): kept in masters (original state), cleaned
  in phone copies only.
- WGT control objects: present in masters (rig controls, not character geometry),
  deleted from phone copies only (a stray WGT mesh slipped into the first fixed GLB
  and was removed in the final fixed GLB).

## Head glTF warning — RESOLVED, cause isolated

Old warning: "Mesh cobra_girl_head_MESH is not valid, and may be exported wrongly".
Cause was NOT shapekeys, custom normals, non-manifold edges, vertex colours, Subsurf,
Shrinkwrap, or CorrectiveSmooth (all tested by the fix job). Cause was 2 duplicate
faces in the original head mesh: face 5098 duplicates 5097, face 5117 duplicates 5115
(Blender Mesh.validate() reports exactly those two). Fix: validate() the head mesh
in the complete master — 8,328 → 8,326 polys, validate() now returns clean (False),
and the 2 removed faces were exact duplicates, so nothing visible changes.
The complete phone GLB export log must be checked for the absence of that warning
before the GLB is called clean (export still running at report time — see below).

## Lighting rule applied

Bright, well-lit, plain background only (Jay 2026-11-03 dark-lighting rule).
No dark/moody lighting in any Qhala render or motion video in this job.
World background light grey (0.85, 0.85, 0.88), strength 1.0, plus the 4 master lights.

## Still to verify before Qhala is called fully wired

1. Complete phone GLB export log: head warning absent, morph targets restored
   (brows 6, lashes 38, eyes 13+13, body 34, head 36), header size matches file size.
2. Pass 2 motion video file: Cycles renders at ~170–250 s/frame on this VM under
   sibling load (Eevee and Workbench cannot run headless here — EGL errors, no GPU),
   so the full 144-frame sequence is rendering in the background from the light copy
   (512 textures, Subsurf 0) at 480×640, 8 samples, denoised. Proof frames already
   verified: frame 73 (eyes open, smile peak, neutral crossing) and frame 37
   (blink closed, head turned, arms swinging — see eyes crop). The action file
   qhala_pass2_work.blend is saved and verified evaluating correctly at frame 37.
3. Headed viewer check of the complete phone GLB (eyes + animation) — parent's job.
4. Repo landing of the profile, checklist, and live-mini entry — parent's push job
   (text only, no binaries; GLB stays device-only).
