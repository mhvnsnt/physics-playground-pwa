# Video 295 — Miss Anjela tile 114, fully tracked

## Identity
- Tile 114, chunk 106–139, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/2825968561133402/
- Owner: not returned by the download (no uploader/caption recorded); none invented.
- Note: the original chunk driver exceptioned on this tile (ffprobe `streams` error) and moved on; the resume worker downloaded, verified, and tracked it, so it is not left as an exception.

## File facts (verified with ffprobe + sha256sum)
- File: `v295.mp4` — 1,340,951 B, VP9, 720×1280, 30 fps, 3.067 s, 92 frames
- SHA-256: `2e04e1202ea4404211f3ed0b0bb6f0bb6bca951f0026ff05d167b6835d751a48`
- VP9 reads all 92 frames in OpenCV on this VM, so tracking ran on v295.mp4 directly; no H.264 working copy was needed.
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source 30 fps, via `track295.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this run's CSVs were first written under `v250_*` names (the resume driver's copy step replaced only the video filename, not the output names) and were renamed to `v295_*` before verification; row counts were re-verified after the rename.

## Content (frame checks 0/23/46/69/91, contact sheet `v295_sheet.jpg`)
- One woman, alone on a boat, with a coastal town across the water behind her. Pale yellow top, bright yellow crochet shorts with pink trim, long dark curly hair, sunglasses pushed up on her head, gold bracelets.
- She poses and sways in place: turns side to rear to camera, looks over her shoulder at the camera, raises one arm overhead, small hip sway and weight shift. A posing clip, not a walk, dance routine, or stretch.
- Segments (segment rule): ONE segment, frames 0–91, FEMALE, single subject. No cuts, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (92 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **92/92 detected**
- Face mesh, 478 landmarks: **92/92 detected**
- Face blendshapes, 52 categories: **92/92 detected** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and no tongue values are invented.
- Eyes/lips derived table: **92/92 detected**
- Hands, 2×21: **76/92** frames with a hand — hands leave frame or go behind the body/railing at times; nothing filled in for the other 16 frames.
- Silhouette + body parameters: **92 rows**; selfie mask on 92/92.

## Face numbers
- jawOpen median 0.0004 / max 0.0059 — mouth effectively closed throughout.
- mouthPucker median 0.0822 / max 0.3749 — mild pucker moments, not sustained.
- mouthSmile medians L 0.136 / R 0.0469, maxima L 0.8327 / R 0.6168 — a slight, mostly left-side smile that opens up in moments (3/4 over-shoulder angle; the left/right gap is an angle artefact, not anatomy).
- browInnerUp median 0.58 / max 0.9534 — brows held raised throughout.
- browDown medians ~0.0005–0.0008 — effectively absent; not a frowning clip.
- eyeBlink medians L 0.2309 / R 0.0808 — tracker-threshold medians only, not a verified blink rate; the 3/4 angle makes one eye read more closed than the other.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths, medians: shoulder 0.049, hip 0.0473 (normalised units) — rear/3/4-view projections, NOT frontal anatomical widths.
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 284.5, chest 236.0, waist 249.0, hip 427.5. Hip row is wide in rear view; medians only, with caution.
- Thigh/calf columns are ABSENT from this run's body_params CSV, so thigh gap and calf widths are **NOT MEASURABLE** from this track — no values are estimated or filled in.
- Hip-centre x range 0.5294–0.6869, y 0.7221–0.8143 — small sway in a held posing spot, not a walk path.
- Buttock separation: the tracker itself records "NOT VISIBLE as separation line in side profile" on all 92 frames — **no separation measurement is claimed**.
- Tissue jiggle: **NOT MEASURED** — width variation here is posing sway and camera angle, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A boat-deck posing reference: over-shoulder look at camera, arm raised overhead, hip sway and weight shift in place, raised brows, slight smile, hair moving with the turns.
- NOT a walk, dance, stretch, or locomotion reference; NOT a frontal-face reference for most of the clip (face is 3/4 over-shoulder); NOT a hand reference for 16/92 frames; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, POSE/SWAY ON A BOAT, 3/4-REAR VIEW.

## Deliverables in this folder
- `v295.mp4`, `track295.py`, `v295_pose.csv`, `v295_face_mesh.csv`, `v295_face_blendshapes.csv`, `v295_eyes_lips.csv`, `v295_hands.csv`, `v295_body_params.csv`, `v295_sheet.jpg` (frame checks 0/23/46/69/91), `video295_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
