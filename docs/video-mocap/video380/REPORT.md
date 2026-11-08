# Video 380 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1CJD3i25o6/
- Canonical reel: https://www.facebook.com/reel/1109673922045884/
- Batch: FB 15-link batch (batch15), link 6. Duplicate-checked first: share code and reel absent from MASTER-INDEX.json, claim files, and the Miss Anjela list. (This share code also appears in Jay's second list in the same message set — same link, tracked once here.)

## Download (pinned route)
- File: `v380.mp4` — 7,320,687 B, AV1, 1080x1920, 30 fps, 14.93 s, SHA-256 `d19ba78bd2c4f47ff17d766ef98b3724a07e1b2e454e85a1371a3538228e9e50`.
- Working copy (AV1 reads 0 frames in OpenCV): `v380_h264.mp4`, H.264, SHA-256 `8127ea921de1da62a5bcd98e5d611fb020eb6e3f2614882c750faa00db7fa1b8`, tracked from this copy.

## Content (from check frames 0/112/224/336/447, viewed)
- One woman indoors, leopard-print outfit, black satin bonnet, tattooed arms, holding a small orange container, talking to camera with expressive face and hand gestures throughout.
- Two segments, one angle change at f394: segment A (0-393) is the talking performance including a back-view pose at f393; segment B (394-447) is a frontal close-up holding the container (final frame motion-blurred). Same woman, same room, same outfit — an angle change, not a new location.
- Face performance: mouthPucker 0.9968 @f19 (opening pout/kiss to camera), browInnerUp 0.9442 @f232, jawOpen 0.6939 @f247 (talking), mouthSmile 0.79 @f312, blinks ~0.66-0.69 @f61. CheekPuff max 0.0012 — the known dead channel, NOT a real reading.
- Hands: 217 frames with hands (gesturing with/around the container, pointing, holding). Face drops to 365/448 when she moves close to the lens / turns at the end (final frame is motion-blurred close-up) — real gaps, not filled.
- No tongue column exists in this tracker output; visible mouth motion while talking is jaw/lip only in the CSVs.

## Tracks (448 rows, every frame)
- Pose, 33 landmarks: **448/448**. Upper body + head fully in frame; lower body below the counter line is partly out of frame, so hip/thigh figures are camera-framing-limited and are NOT quoted as anatomy.
- Face mesh, 478 landmarks: **365/448**; face blendshapes, 52 categories: **365/448**.
- Eyes/lips derived table: **365/448**.
- Hands, 2x21: **217/448** (1 hand: 182, 2 hands: 35).
- Silhouette + body parameters: 448 rows, including shoulder/waist/hip mask widths where the silhouette allows. Widths are clothed spans in pixels/normalised units, NOT cm; circumferences are pi x width proxies only.
- Jiggle/volume/mass proxies (`v380_jiggle_volume.json`): hips_vertical amp 0.0286 @ ~1.08 Hz, hips_horizontal 0.0208 @ ~0.54 Hz, shoulders_vertical 0.0168 @ ~0.74 Hz; hip-width amp 0.1351, waist-width 0.0843 (width oscillation, includes camera/pose motion, NOT tissue displacement). Volume proxy (relative index only): mean 0.46155, std 0.25882, n=439 — high spread reflects framing/close-up changes, not a body change. Mass proxy: relative index only, never kg.

## Catalog mapping (all-videos rule)
- Faces catalog: mouthPucker, jawOpen, browInnerUp, mouthSmile, eyeBlink = TRACKED here (pucker near maximum — a strong pout reference). CheekPuff/cheek suck (AU35), noseSneer, cheekRaise = still OWED (dead channels).
- Acts catalog: talking/lip-sync + hand-gesture performance; NOT a walk, NOT a dance, NOT a poke clip.

## Lesson
- A talking-head clip with near-maximum pucker plus sustained smile/brow range is a strong face-driver reference for Adri and original Kiriko. It teaches nothing about body, walk, or poke.
- No retarget claimed, no cm measurements, no ARKit/Rokoko claims.
