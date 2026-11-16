# Video 384 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/14yohSiZr3u/
- Canonical reel: https://www.facebook.com/reel/2244926882737722/ (resolved from the share redirect; this share code was sent twice in Jay's message set — same link, tracked once here.)
- Batch: FB 15-link batch (batch15), link 10. Duplicate-checked first: share code and reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list.

## Download (pinned route)
- File: `v384.mp4` — 1,761,847 B, AV1, 720x1280, 30 fps, 9.97 s, SHA-256 `919ca0df73d719e1120d1963063746a5e72eddd038ecb504d45a1f2ac5d72061`.
- Working copy (AV1 reads 0 frames in OpenCV): `v384_h264.mp4` — 2,666,971 B, H.264, tracked from this copy.

## Content — MONTAGE, 8 segments (from check frames 0/50/75/95/150/225/245/298, viewed)
On-screen text throughout: "Winter Arc Loading...". One woman (same person across person segments, by outfit/room continuity where visible). Cuts by ffmpeg gt(scene,0.35) via pts_time: 36, 64, 82, 108, 180, 230, 260. Segment rule applied: each segment is labelled separately, never averaged together.
- 0-35: mirror selfie, frontal, grey top + green leggings, phone held up covering her face.
- 36-63: mirror selfie, slightly different angle/pose, same outfit.
- 64-81: mirror selfie, side angle, same outfit.
- 82-107: OUTDOOR WALK-AWAY, rear view, blue hoodie, walking down a street away from camera. A real walk-away segment, distant/small in frame — the clip's only locomotion.
- 108-179: NON-PERSON insert, kept and labelled: meal-prep containers (broccoli, carrots, shrimp, mushrooms). No person, no pose, no face — contributes nothing to motion tracks.
- 180-229: sticky-note wall, BACK VIEW, green/yellow top, black/pink bonnet, sticking coloured day-notes (Day 1, Day 2...) on a wall.
- 230-259: HAND-ONLY close-up: hand holding an infused-water bottle (cucumber/lemon/greens).
- 260-298: SHADOW WALK: the person's shadow on pavement plus one leg in blue — shadow only, not a body track.

## Tracks (299 rows, every frame)
- Pose, 33 landmarks: **209/299** — detected in the mirror, walk-away, and notes-wall segments; absent in the meal-prep, bottle, and shadow segments (no body to track — real gaps).
- Face mesh / blendshapes / eyes-lips: **0/299** — face is phone-covered in the mirror segments, back view in walk/notes segments, and absent elsewhere. No face claim of any kind.
- Hands, 2x21: **131/299** — phone holding, note sticking, bottle holding.
- Silhouette + body parameters: 299 rows; widths are clothed spans in pixels/normalised units, NOT cm, and only meaningful inside person segments. Shadow-segment rows are NOT body measurements.
- Jiggle/volume/mass proxies (`v384_jiggle_volume.json`): computed across detected frames only — hips_vertical amp 0.0539, hips_horizontal 0.1473, shoulders_vertical 0.0688. These span DIFFERENT segments (mirror posing + walk + notes wall), so they are NOT one motion's jiggle or rhythm — do not quote them as a single figure. Volume/mass proxies: same warning; relative indices only, never litres/cm/kg.

## Catalog mapping (all-videos rule)
- Faces catalog: nothing tracked here (face 0).
- Acts catalog: mirror posing (3 angles), a rear-view walk-away (82-107 — the only walk in this batch so far), back-view note-sticking, hand-only bottle hold. The walk-away is short and distant: usable as walk timing reference only, NOT a walk cycle (too few steps, too small in frame).
- NOT a dance, NOT a poke clip.

## Lesson
- A montage's value is per-segment, never whole-clip: this one clip contributes a walk-away, a back view, and mirror posing, plus two non-motion inserts that must stay labelled as such. Averaging across its cuts would produce a meaningless track.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
