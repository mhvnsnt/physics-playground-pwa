# Video 292 — Miss Anjela tile 111, fully tracked

## Identity
- Tile 111, chunk 106–139, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1133546005843252/
- Owner: not returned by the download (no uploader/caption recorded); none invented. The clip itself is a public theme-park walkway scene.
- Note: CLAIM.txt and v292.mp4 were already on disk when this resume worker started (previous worker died mid-tile); ffprobe verification, H.264 check, tracking, and this report were completed by the resume worker.

## File facts (verified with ffprobe + sha256sum)
- File: `v292.mp4` — 2,861,295 B, VP9, 720×1280, 30 fps, 5.412 s, 162 frames
- SHA-256: `8a42cce7b439bfeb2a54136aa7cb562073259a5fa5fc33e77a7027b61c39fa74`
- VP9 reads all 162 frames in OpenCV on this VM, so tracking ran on v292.mp4 directly; no H.264 working copy was needed.
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source 30 fps, via `track292.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/40/81/121/161, contact sheet `v292_sheet.jpg`)
- One woman, the lead subject, walking outdoors through a busy theme-park walkway (a "Seuss Landing" arch is visible in the background). Grey leggings, white trainers, long dark curly hair. She starts near a stone wall, then walks away from the camera down the walkway, with other park visitors walking around her.
- One continuous take, no cuts. It is a natural walk, not a posed routine, dance, or stretch.
- Segments (segment rule): ONE segment, frames 0–161, FEMALE, single lead subject. Other park visitors appear in the background and walk through frame, but they are not the tracked subject and no group routine is performed — the tracker is lead-subject-only (num_poses=1), so nothing is averaged across people. No male segment, no group segment, no non-person cutaway.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (162 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **162/162 detected**
- Face mesh, 478 landmarks: **0/162 detected** — rows exist but contain only frame/t/detected, because the lead subject is seen from behind/side and her face is never frontal enough for the face tracker. No face numbers are reported.
- Face blendshapes, 52 categories: **0/162 detected** — same reason; the file has no blendshape columns at all (no face was ever detected to name them from). Verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and no tongue values are invented.
- Eyes/lips derived table: **0/162 detected** — same reason; no eye/lip numbers are reported.
- Hands, 2×21: **71/162** frames with a hand — hands are tracked when the arms swing into a trackable position during the walk; otherwise out of frame or behind the body. Nothing filled in for the other 91 frames.
- Silhouette + body parameters: **162 rows**; selfie mask on 162/162.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths (lead subject only), medians: shoulder 0.0963, hip 0.0683 (normalised units). These are small because the subject is distant in frame and mostly rear-view — they are projections, NOT frontal anatomical widths.
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 445.5, chest 443.5, waist 434.0, hip 464.5. **Caution: these mask widths are NOT reliable for this clip** — in a busy walkway the mask row can span the lead subject plus nearby pedestrians at the same row, so the mask numbers likely overstate her width. Use the pose widths for the lead subject, not the mask widths.
- Thigh gap: median 143.5 px, nonzero on 111/162 rows — this is a walking stride gap (legs apart mid-stride), NOT a standing anatomical gap, and it comes from the same mask that can merge bystanders, so treat it as a stride indicator only.
- Hip-centre x range 0.5126–0.6695, y 0.4409–0.5384 — a walk path moving across and slightly down the frame as she walks away, not a held pose.
- Tissue jiggle: **NOT MEASURED** — width variation here is walking motion, camera distance, and bystander merging, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A natural outdoor walking reference: relaxed arm swing while walking, weight shift step to step, rear-view walking gait, hair moving with the walk, walking through a crowd without interacting with it.
- NOT a frontal-face reference (face never tracked), NOT a posing/dance/stretch reference, NOT a hand reference for most of the clip (hands on 71/162 frames only), NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-LEAD-SUBJECT, REAR-VIEW WALK, OUTDOORS, WITH BACKGROUND PEDESTRIANS UNTRACKED.

## Deliverables in this folder
- `v292.mp4`, `track292.py`, `v292_pose.csv`, `v292_face_mesh.csv`, `v292_face_blendshapes.csv`, `v292_eyes_lips.csv`, `v292_hands.csv`, `v292_body_params.csv`, `v292_sheet.jpg` (frame checks 0/40/81/121/161), `video292_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
