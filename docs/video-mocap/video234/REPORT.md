# Video 234 — Miss Anjela reel, tile 54

## Identity
- Tile: 54 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/39915524478060935/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v234.mp4` — 4766575 B, vp9, 720x1280, 24.000 fps, 13.625 s, 327 frames
- SHA-256: `723580372a9f6f4ee7b3dd1f8e3e8f7456cf25d41a98df702b4a3350b6503fab`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track234.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/81/163/244/326)
- Single woman, alone, outdoors at night in a pink off-shoulder knit dress and heels, long curly hair. She walks along a roadside dirt path: starting near the camera looking down (frame 0), then walking away in rear view down the path past a road and lit buildings (frame 326). A night walk clip, not a dance, pose-hold, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–326, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects. Scene-cut detection at threshold 0.4 found no cuts, consistent with the continuous night walk in the frame checks.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (327 rows each, every frame)
- Pose, 33 landmarks: **327/327**
- Face mesh, 478 landmarks: **20/327**
- Face blendshapes, 52 categories: **20/327** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **20/327**
- Hands, 2x21: **23/327** frames with a hand.
- Silhouette + body parameters: **327 rows**; selfie mask on 327/327 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- A night outdoor walk reference: frontal-to-rear walk on a path, natural arm swing. NOT a dance or contact/poke reference; face tracked only 20/327 frames (head down / back to camera), so it is a weak face reference.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v234.mp4`, `track234.py`, `v234_pose.csv`, `v234_face_mesh.csv`, `v234_face_blendshapes.csv`, `v234_eyes_lips.csv`, `v234_hands.csv`, `v234_body_params.csv`, `video234_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
