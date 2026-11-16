# Video 271 — Miss Anjela tile 90, fully tracked

## Identity
- Tile 90 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1795205648266996/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v271.mp4` — 2078039 B, vp9, 720x1280, 30.0 fps, 7.7 s, 231 frames
- SHA-256: `79f00ce61ddcaac399be8e42591c2cea940976f63a879549e137890079a26f2a`
- Tracking ran on v271.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track271.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/57/115/173/230)
- Single woman, alone, outdoors on a paved path beside a metal railing, modern grey building behind her. Blue one-shoulder swimsuit with a bright floral print, big curly dark hair with flowers in it, barefoot, carrying a sarong/towel and a small bag in one hand.
- One continuous take, no cuts: she walks along the path, mostly side-on to the camera, head mostly down/turned, then turns toward the camera near the end. A walking clip, not a held pose, dance, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–230, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (231 rows each, every frame)
- Pose, 33 landmarks: **231/231**
- Face mesh, 478 landmarks: **0/231**
- Face blendshapes, 52 categories: **0/231** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **0/231**
- Hands, 2x21: **203/231** frames with a hand.
- Silhouette + body parameters: **231 rows**.

## Face numbers
- Blendshape medians: not computed (no blendshape rows) — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A real outdoor walking reference: barefoot walk with natural arm swing, one hand carrying a sarong/towel, side view turning to front near the end.
- Face is 0/231 in the tracker even though a face is visible to a human in the frame checks — the head is mostly down/turned, the face is small in frame, and hair partly covers it, so the face detector never locked. Face/expression data is NOT AVAILABLE from this clip; expression data must come from another source. Nothing filled in.
- NOT a held-pose, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, OUTDOOR WALK (side-to-front).
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v271.mp4`, `track271.py`, `v271_pose.csv`, `v271_face_mesh.csv`, `v271_face_blendshapes.csv`, `v271_eyes_lips.csv`, `v271_hands.csv`, `v271_body_params.csv`, frame checks in `frames/`, `video271_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
