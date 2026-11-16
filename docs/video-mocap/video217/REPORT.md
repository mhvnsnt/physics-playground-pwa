# Video 217 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1BXRv8d1VN/
- Canonical reel / owner / caption: not recorded by the download job, nothing invented. On-screen text in the clip reads "Him: arch ya back more .. / Me:" — a meme caption, quoted here only as the clip's own text, not as a claim about any person.
- Duplicate check: share code `1BXRv8d1VN` was claimed as video 217 by the 9-link batch job.

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v217.mp4` — 1,501,685 B, AV1, 1440×2560, 30 fps, 5.989 s, 180 frames nominal, SHA-256 `4456048c040d5ef1e445fbe6d21ca7b9c09be70bc2d3e83ab40681bc0dde79ed`.
- Working copy: `v217-h264.mp4` — 3,577,217 B, H.264, 1440×2560 (tracking source; original AV1 retained untouched). Tracker read 178 frames (nominal 180 — two-frame shortfall, last-frame rounding like 213/215; the clip's end frames are the same arched pose, nothing material missing).
- The 9-link batch job downloaded the file, made the H.264 copy, extracted 5 check frames and wrote `track217.py`, then errored before tracking. This resume job ran the existing tracker script unchanged — no re-download, no overwrite of the verified mp4.

## Content (frame checks 0 / 44 / 89 / 133 / 177)
Single woman indoors on an orange couch, white tank top, filmed from the side/front-side: she arches her back into a posed back-bend (the clip's own caption jokes about arching more), with an over-shoulder look to camera, eyes closing, and a hand moving to her hip/waist (check frame 89). A framed poster and a portrait print hang on the wall behind her. No second person, no walk, no dance, no poke.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: one segment, frames 0–177, FEMALE, single subject, arched-back posing.
- Segments: 0–177, FEMALE, single-subject, side/front-side arched-back couch pose (over-shoulder look, eyes closing, hand to hip).

## Tracks (every frame at 30 fps, 178 rows each)
- Pose, 33 landmarks: **169/178** (9 missing rows are the most foreshortened arched frames — nothing filled in)
- Face mesh, 478 landmarks: **172/178**
- Face blendshapes, 52 categories: **172/178** — verified: NO `tongue*` category in this tracker's blendshape output.
- Eyes/lips derived table: **172/178**
- Hands, 2×21: **118/178** frames with a hand (112 one-hand, 6 two-hand) — the hand moving to hip/waist and the phone hand at the frame edge.
- Silhouette + body parameters: **178 rows**

## Face numbers (the usable result)
Blendshape scores, detected frames only (0.0–1.0):
- mouthPucker median 0.0264 / max 0.9706 (frame 73) — a strong pout moment inside the pose (the "Me:" face of the caption).
- jawOpen median 0.0011 / max 0.5230 (frame 44) — mouth essentially closed except one opening.
- mouthSmileLeft median 0.0386 / max 0.7850 (frame 170); mouthSmileRight median 0.0468 / max 0.8520 (frame 170) — smile only at the very end.
- browInnerUp median 0.3113 / max 0.8271 — lower than the close-up selfies in this batch; no saturation warning needed beyond the usual (blendshape score, not a measured brow angle).
- eyeBlink medians L 0.2848 / R 0.1905 — NOT a blink rate (eyes close as part of the pose, check frame 89).
- Eyes/lips table: jaw_open (landmark distance) median 0.0068 / max 0.0504; mouth_open_ratio median 0.0581.

## Body parameters (pose widths are side-view projections, NOT anatomy)
- `torso_lean_deg` in the pose CSV ranges −155.7° to −114.6° — this is a FORMULA ARTEFACT of the arched, side-facing pose (the shoulder–hip line is near-horizontal in a back-bend), exactly like video 146's −172.4° artefact. It is NOT INTERPRETABLE as a lean angle and must never be quoted.
- Pose is a single-subject side/front-side track: usable as a spine-arch / back-bend pose shape (shoulder–hip–knee landmark path through the arch), NOT as a walk or a frontal body measurement. Hip/waist widths from this side view are depth projections, never anatomical widths. Thigh gap: NOT MEASURABLE (side view, legs together/foreshortened). Buttocks: visible clothed in side profile; no 3D depth claimed, no separation measurement. Jiggle: NOT MEASURED.

## Blender / gameplay lesson (only what is visible)
A spine-arch / back-bend posing reference: a held arched-back couch pose with over-shoulder look, eyes closing, hand to hip, and one strong pout beat. It pairs with video 135 (arching / spine back-bend ROM) as a second, clothed, couch-based arch example — 217 adds the over-shoulder face layer 135 lacks. NOT a walk, dance, or locomotion reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v217.mp4` (original AV1), `v217-h264.mp4` (H.264 working copy, tracking source)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 178 rows each (short names, as produced by this batch's scripts)
- `track217.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_44.jpg`, `check_89.jpg`, `check_133.jpg`, `check_177.jpg`
- `video217_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. `torso_lean_deg` is an artefact on this pose, never quoted. Nothing pushed. Does NOT need the FDown browser route.
