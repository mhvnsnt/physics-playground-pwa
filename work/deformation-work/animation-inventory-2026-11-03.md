# Animation inventory for the deformation job — 2026-11-03

Library count unchanged: 10 clips, 9 characters.
- AUTHORED root-bob idles: 8
- RETARGETED: 1 (Kiriko v01 spine stretch, spine/hips/legs only, arms near rest, NOT loop-clean)
- REAL: 1 (Lae'zel female, BG3 Female Rig.001|Scene, 150 f in phone GLB @30 fps, full source clip 1–501, 151–501 NOT in the GLB and NOT counted)

Reclassifications (files kept, entries renamed, NOT counted as normal walks):
- Adri AUTHORED_LIFE demo -> zombie / Frankenstein mummy walk (Halloween/zombie characters only)
- Kiriko AUTHORED_LIFE demo -> inhuman walk

Real open-licensed retarget source on disk:
- CMU 07_01 BVH: walk-fix-2026-11-03/open-pack/07_01.bvh, with per-character cycle JSONs (adri, jessy, kiriko, qhala). Licence: CMU motion capture data is freely available for research/educational use — verify the exact CMU licence text before any redistribution; private use here, no redistribution claimed.
- Video mocap: MediaPipe PoseLandmarker Full pose CSVs in video-mocap/ are tracking data, NOT clips. Only retargets baked from them with rotations all bones, location root/hip only, loop = first=last pose AND velocity, count as RETARGETED.

Never: a dance retargeted as a walk, a tracking CSV counted as a clip, a commercial game animation file copied, a demo counted as a full set.

Full animation sets for Adri, Jessy, Kiriko, Lae'zel, Qhala, and the rest are still OWED — walk-fix and video umbrella jobs own those; this deformation job proves poke/deformation, not a set.
