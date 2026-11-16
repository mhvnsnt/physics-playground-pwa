# Animation library — clips

`library.json` (and `by-model/*.json`) is the metadata for all 205 clips.
`clips/` contains symlinks to the actual clip GLBs in `video-mocap/retarget/`
(the source of truth, hashed in MASTER-INDEX.json). Symlinks are used deliberately:
the 205 GLBs total 9.2 GB, and copying them would duplicate that on disk for no
benefit — a symlink resolves to the same hashed file. If the library is copied
elsewhere, copy the GLB files themselves (sizes + SHA-256 in library.json) and
replace the links.

Method for every clip: 2D-plane proxy retarget (video-mocap/retarget.py) —
21-job universal bone map, hips location only, limb/torso rotations from
image-plane segment angles at 0.5 scale, clamped. These are NOT 3D mocap bakes
and NOT ARKit/Rokoko capture. Face/lip clips do not exist as retargets yet:
video 131's face/blendshape tracks have no retarget clip, and videos 133/134
are tutorial screen recordings (method only, no body clip).

Missing models: no Qhala, Daldri, Pond, or Jessy retarget clips exist yet.
Baking them needs each model's own bone map measured from its own rig —
see REPORT.md improvement flags. Never substitute another model's clip and
call it that model's animation.
