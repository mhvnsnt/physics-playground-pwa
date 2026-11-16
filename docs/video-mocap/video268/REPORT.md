# Video 268 — Miss Anjela tile 87, fully tracked

## Identity
- Tile 87 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1101601382480019/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v268.mp4` — 1754251 B, h264, 720x1280, 30.0 fps, 9.033 s, 271 frames
- SHA-256: `eb367e33aee6a2755755595d3ee1b39b32e13cd0e4a97bbbb6c3ea144ac21d2e`
- Tracking ran on v268.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track268.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/67/135/203/270)
- Single woman, alone, in a kitchen (brick wall, white fridge, sink counter, open shelves, tiled wall). Short blonde curly hair, green lace-trimmed slip dress, tattoos on arms and legs, bracelets, necklace.
- One continuous take, no cuts: she stands at the kitchen counter/sink area, turns and looks over her shoulder at the camera, shifts position around the counter, and ends rear-view at the sink. A casual at-home standing/turning clip, not a walk, dance, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–270, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (271 rows each, every frame)
- Pose, 33 landmarks: **271/271**
- Face mesh, 478 landmarks: **111/271**
- Face blendshapes, 52 categories: **111/271** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **111/271**
- Hands, 2x21: **137/271** frames with a hand.
- Silhouette + body parameters: **271 rows**.

## Face numbers
- Blendshape medians: {'jawOpen': 0.0002, 'mouthPucker': 0.306, 'mouthSmileLeft': 0.0849, 'mouthSmileRight': 0.108, 'browInnerUp': 0.766} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A casual at-home movement reference: standing at a counter, turning, looking over the shoulder at camera, small weight shifts and steps, rear view at the end.
- Face is tracked on only 111/271 frames (face turned away for much of the clip), so it is a partial face reference at best; on tracked frames brows are held raised (browInnerUp median 0.766), mouth mostly closed (jawOpen median 0.0002), smile medians ~0.08–0.11 — light smile moments, not a big-smile clip.
- NOT a walk, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, AT-HOME TURNING/COUNTER.
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v268.mp4`, `track268.py`, `v268_pose.csv`, `v268_face_mesh.csv`, `v268_face_blendshapes.csv`, `v268_eyes_lips.csv`, `v268_hands.csv`, `v268_body_params.csv`, frame checks in `frames/`, `video268_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
