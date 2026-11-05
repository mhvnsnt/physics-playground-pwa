# Area B — Video mocap at 60 fps + retargeting

**Project:** Physique Lab (private Blender / Three.js physics sandbox)
**Date researched:** 2026-11-04
**Scope rule for this file:** No repo push, no commercial files copied, no guessed URLs.
Every URL in §1 was returned by `browser.search` or `browser.open` in this research
session. Prices and plan limits change often and secondary round-ups disagree with
each other — where that happens this file says so and tells the reader to re-check
the vendor's own pricing page before budgeting. Nothing here is a substitute for
reading the licence that ships with a specific file at pull time.

---

## 1. Sources actually fetched

Primary / vendor / official docs (opened and read):

- MediaPipe Pose Landmarker — Google AI Edge:
  https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?authuser=0
- MediaPipe Face Landmarker (Web) — Google AI Edge:
  https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/web_js?authuser=002
- MediaPipe Hand Landmarker (Web) — Google AI Edge:
  https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker/web_js?authuser=0
- CMU mocap BVH usage guide (DeepWiki summary of the una-dinosauria/cmu-mocap
  README / READMEFIRST.txt):
  https://deepwiki.com/una-dinosauria/cmu-mocap/5-usage-guide
- Rokoko — Retarget an animation in Blender (Rokoko Support):
  https://support.rokoko.com/hc/en-us/articles/4410463481489-Retarget-an-animation-in-Blender
- Rokoko — Retarget an animation in Cinema 4D (Rokoko Support; same
  source/target/bake pattern, useful cross-check):
  https://support.rokoko.com/hc/en-us/articles/41608064455953-Retarget-an-animation-in-Cinema-4D
- OpenCV issue 22304, AV1 decode failure with the bundled FFmpeg DLL:
  https://github.com/opencv/opencv/issues/22304

Secondary / comparison / workflow sources (found by search, used only where noted
and never as a sole source for a licence claim):

- Rokoko Vision pricing round-up:
  https://aitools.fyi/rokoko-vision
- AI mocap comparison (DeepMotion / Rokoko Video / Move.ai / Cascadeur):
  https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison
- Markerless mocap comparison (Move.ai, DeepMotion, Plask, Rokoko):
  https://kreatli.com/blog/best-ai-powered-motion-capture-tools
- DeepMotion alternatives, incl. Move One 60 fps recommendation and Plask's
  24-bone BVH limit:
  https://wavespeed.ai/blog/3d-model-access/deepmotion-alternatives/
- Motion-capture software comparison (Rokoko, DeepMotion, Move AI, Plask):
  https://rankite.com/blog/best-motion-capture-software
- Free mocap guide, incl. CMU format/age limits and ACCAD re-export:
  https://mocaponline.com/blogs/mocap-news/free-motion-capture-animations-guide
- yt-dlp format-selection notes:
  https://github.com/aeonbridge/ab-anthropic-claude-skills/blob/HEAD/output/yt-dlp/SKILL.md
- FFmpeg frame-extraction / frame-rate-check notes:
  https://github.com/evolv3ai/cookie---ai-video-production-framework/blob/HEAD/_cookie/skills/ffmpeg/SKILL.md
- FFmpeg frame-rate matching, CFR vs VFR warning:
  http://umatechnology.org/how-to-match-ffmpeg-output-frame-rate-to-a-youtube-playlist-source/
- Mixamo-to-Blender 2026, incl. Quaternius CC0 library note:
  https://app.cinevva.com/guides/mixamo-to-blender-2026
- Mixamo licence decision note (Adobe FAQ + General Terms §3.6 summary):
  https://github.com/sktkkoo/yorishiro/blob/HEAD/docs/decisions/mixamo-idle-import.md
- Blender motion-capture / retargeting skill (Mixamo → Rigify mapping example,
  copy-rotation + bake pattern):
  https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md
- RetargetKit product page (rig families recognised, rest-pose problem):
  https://superhivemarket.com/products/retargetkit?search_id=50484226
- ARKit face tracking overview (52 movements, 60 fps, 1,220-point mesh claim):
  https://www.sidekickinteractive.com/uncategorized/apples-arkit-for-scanning-and-tracking-faces/
- ARKit blendshape reference (52 names, fixed 0–51 order, 0.0–1.0 range):
  https://deepwiki.com/shun126/livelinkface_arkit_receiver/5.5-arkit-blendshapes-reference
- MediaPipe face breakdown (468 surface + 10 iris = 478):
  https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/beauty-filters-gaze-correction-ar-effects-mediapipe
- Monocular MediaPipe validation vs 8-camera optoelectronic system (planar
  tasks moderate–good, transverse/distal rotation poor):
  https://mdpi-res.com/d_attachment/sensors/sensors-26-06248/article_deploy/sensors-26-06248.pdf?version=1790866506
- MonoPerfCap (monocular reconstruction is ill-posed: depth ambiguity, occlusion):
  https://ar5iv.labs.arxiv.org/html/1708.02136

**Not fetched, therefore not cited as sources:** vendor pricing pages themselves
(Rokoko, DeepMotion, Move.ai) were not opened in this session — their prices
below are reported as secondary-source figures with that caveat, and must be
re-checked on the vendor page before any purchase. No Adobe Mixamo FAQ page,
no Apple ARKit developer page, and no Move.ai / DeepMotion docs page is cited
directly, for the same reason.

---

## 2. Tool comparison — what each actually outputs, and what it cannot do

### 2.1 MediaPipe (Google) — the free, local, landmark-level baseline

MediaPipe is **not** a rig exporter. It outputs landmarks and blendshape
scores per frame; turning those into bone rotations, a BVH/FBX, or a rigged
character is work the Physique Lab pipeline still has to do (see §4).

| Task | Actually outputs (per frame) | Does NOT output |
|---|---|---|
| Pose Landmarker | 33 3D pose landmarks, in **both** normalised image coordinates and world coordinates; optional segmentation mask. Index list 0–32: nose, eyes, ears, mouth corners, shoulders, elbows, wrists, pinky/index/thumb, hips, knees, ankles, heels, foot indices. World coordinates are in metres with the hip midpoint as origin. | A skeleton, bone rotations, fingers beyond the coarse hand points above, or a rigged file. No absolute camera-space position or true body size — world coordinates are body-relative. |
| Face Landmarker | 478 3D face landmarks (468 face surface + 10 iris, 5 per eye), 52 blendshape scores, and a facial transformation matrix. Blendshapes and the matrix are **off by default** (`outputFaceBlendshapes`, `outputFacialTransformationMatrixes` = False). Left/Right refer to the **subject's** face, not the viewer — a mirrored input inverts them. | A rigged head, tongue motion (see §5: MediaPipe's 52 are not ARKit's 52 — see the `tongueOut` gap), or eye-bone rotations. Gaze is inferred from iris landmarks + look blendshapes, not measured. |
| Hand Landmarker | 21 landmarks per hand (wrist 0; thumb CMC/MCP/IP/tip 1–4; index 5–8; middle 9–12; ring 13–16; pinky 17–20), in image coordinates **and** world coordinates in metres with origin at the hand's geometric centre, plus handedness (subject's left/right, mirrored input inverts it). | Finger bone rotations, contact/pressure, or a hand rig. Small, fast, occluded fingers are the first thing to degrade (see §5). |
| Licence / cost | MediaPipe Tasks code and the Google Developers documentation pages are Apache 2.0 for code samples / CC BY 4.0 for page content as printed on the Pose page. The `.task` model bundles are downloaded separately — keep the model card with the file. No per-minute fee; cost is local compute. | — |
| Frame-rate limit | None imposed by the task itself: it processes whatever decoded frames you feed it, in IMAGE, VIDEO, or LIVE_STREAM (Pose) / IMAGE, VIDEO (Web Face/Hand) running modes. Real throughput depends on device + model variant (Pose lite/full/heavy). **Feeding it 30 fps video and calling the result "60 fps" is false** — see §3. | — |

**Honest verdict:** MediaPipe is the right free first pass for Physique Lab
because it is local, free, and its outputs are documented counts, not marketing
claims. It is **not** a replacement for a full-body mocap solver: it gives
joint *positions*, not a solved skeleton, and its depth (`z`) is an estimate
from a single view, not a measurement (see §5).

### 2.2 Rokoko Video / Vision (Rokoko Studio + Create)

- **What it is now:** AI motion capture from an uploaded video or webcam,
  processed in Rokoko Create (Vision 3.0 solver) and refined in Rokoko Studio,
  then exported as **.FBX or .BVH** for Blender / Unity / Unreal / Cinema 4D /
  Maya. The older "Rokoko Video" real-time webcam product and the current
  Vision upload product are described differently by different round-ups —
  do not assume live-webcam capture still exists in the tier you buy.
- **Outputs:** a solved full-body skeletal animation (body), plus Studio
  cleanup (foot-lock, smoothing, retargeting) and export presets for UE5
  Manny, HumanIK, and Mixamo skeletons. Face Capture is a separate, higher-tier
  feature in several round-ups, not part of every Vision tier.
- **What it cannot / does not do (per secondary sources):** Vision 3.0
  **does not include finger tracking at launch**, and one round-up reports
  removal of live webcam and dual-camera capture in 3.0. Single-camera body
  quality is below a suit and below offline multi-camera solvers; long takes
  drift and need cleanup. It is **not** real-time performance capture in the
  Vision upload flow — it is post-processed.
- **Cost / licence (secondary sources only, re-check vendor page):**
  Starter free tier reported as 30 seconds/month of Vision processing in one
  round-up and 15 seconds/recording in another — the discrepancy itself is
  the finding: **do not budget on either number without opening Rokoko's
  current pricing page.** Basic reported at $10/month billed annually
  ($12 monthly) for 600 seconds; Plus/Pro reported at $20–$50/month in
  different round-ups for live-stream, advanced export, and Face Capture.
  The suit (Smartsuit Pro II, reported ~$2,500–$3,500) is a separate purchase
  and is **not** needed for Vision video capture.
- **Retargeting:** Rokoko's free Blender plugin does source → target bone
  mapping ("Build Bone List"), manual correction, Auto Scale, and bake
  (§4.3). Retargeting itself is stated to need no premium account.

### 2.3 ARKit face capture (Apple, iPhone TrueDepth)

- **Outputs:** 52 blendshape coefficients, each 0.0–1.0, in a fixed order,
  plus head pose / eye rotation parameters in the full ARKit set. One
  overview reports a 1,220-point face mesh updating at 60 fps. It is a
  **depth-sensed** system (TrueDepth projects infrared dots), so unlike
  MediaPipe-from-video it has a real depth input — but only for the face,
  only on TrueDepth hardware (iPhone X and later class), and only one face
  at a time in the standard face-tracking configuration.
- **Cannot do:** full body, hands, or anything from an arbitrary YouTube /
  Facebook video after the fact. ARKit face capture is a **live capture**
  method, not a video post-processing method. If the only source is a
  downloaded video, ARKit cannot be applied to it.
- **Cost / licence:** no per-minute fee; requires Apple hardware and an app
  (e.g. Live Link Face / a custom ARKit app). Blendshape names are Apple's
  standard vocabulary and are widely used as an interchange format
  (MetaHuman, VRChat, Unity) — but the *values* are per-performance data,
  not a licence to reuse someone else's performance commercially.

### 2.4 Move.ai (Move AI)

- **Outputs:** skeletal FBX/BVH from video, cloud-processed. Multi-camera
  mode uses 2–6 (up to 6, some sources say up to 8) iPhones / cameras and is
  positioned as broadcast-grade / comparable to inertial suits; single-camera
  "Move One" accepts one MP4/MOV/AVI upload. Dex hand/finger tracking from
  RGB footage is claimed for the pro tier.
- **Cannot do:** real-time feedback (offline workflow only, per secondary
  sources); it does not match true optical marker precision on hard cases
  (severe occlusion, loose clothing); single-camera quality is well below
  multi-camera. Maximum capture is reported as 60 fps — it cannot invent
  higher rates, and it cannot exceed what the source footage contains.
- **Cost / licence (secondary only, re-check):** pay-as-you-go reported
  from $0.012/second (single-camera Gen 1) to $0.043/second per camera
  (multi-camera Gen 2); a $995 30-day Pro trial is reported in one round-up,
  and another reports the public pricing page has gone away as the company
  shifted toward enterprise. **Treat Move.ai as "verify before planning"** —
  do not assume a self-serve price still exists.
- **Best-fit note for this project:** Move One's own guidance (via the
  DeepMotion-alternatives source) is fixed camera, one centred performer,
  Full HD, **at least 60 fps**. That is a useful acceptance checklist for
  *any* video-mocap source, not just Move.ai.

### 2.5 DeepMotion (Animate 3D)

- **Outputs:** upload a video → cloud AI → rigged 3D character animation,
  downloadable as FBX, BVH, or GLB. Single-person tracking only in the
  catalogue summary found; face tracking offered, hand tracking described
  as limited / planned in older summaries and as simultaneous full-body +
  hand + face in the vendor's newer marketing — another re-check flag.
- **Cannot do (consistently reported):** fine finger articulation ("basic
  hand poses, not full finger articulation"), multiple people at once,
  non-humanoid creatures, or high accuracy from unclear footage. Accuracy
  is highly input-dependent. It produces a *rendered character preview*
  as well as motion files — those are different deliverables; only the
  motion file (FBX/BVH) is useful for retargeting to Adri/Jessy/Kiriko/Qhala.
- **Cost / licence (secondary only, re-check):** free tier reported as
  60 credits/month in two round-ups; paid plans reported from $9/month in
  one round-up and $18–$20/month in another. Check the current page; do
  not quote either figure as current.

### 2.6 Comparison table (honest summary)

| Tool | Input | Body | Face | Hands / fingers | Output files | Live or offline | Cost signal (re-check!) | Key limit |
|---|---|---|---|---|---|---|---|---|
| MediaPipe Pose/Face/Hand | Any decoded video frames, local | 33 landmarks, positions only | 478 landmarks + 52 blendshapes | 21 landmarks/hand, positions only | Landmarks/JSON — **you** build BVH/FBX | Either (per-frame) | Free, local compute | No solved rig; depth is estimated; no cm body measurements without calibration |
| Rokoko Vision 3.0 | Uploaded video / webcam (tier-dependent) | Solved full-body skeleton | Separate / higher tier | **No fingers at 3.0 launch** (secondary) | FBX, BVH | Offline (upload → Studio → export) | Free Starter (15–30 s, sources disagree); Basic ~$10/mo | Single-camera accuracy < suit; needs cleanup; pricing fluid |
| ARKit face | Live TrueDepth camera only | No | 52 blendshapes, depth-sensed, 60 fps | No | Blendshape stream (Live Link / app) | Live | Hardware only, no per-minute fee | Cannot run on downloaded video; face only |
| Move.ai | 1 camera (Move One) or 2–6 cameras | Solved skeleton, best multi-cam | Limited | Dex fingers (pro tier claim) | FBX, BVH | Offline cloud | $0.012–$0.043/s/camera reported; enterprise shift reported | No real-time; occlusion/loose clothing; 60 fps cap |
| DeepMotion Animate 3D | Single video upload | Solved rigged character | Limited / offered | Basic poses only (consistently reported) | FBX, BVH, GLB | Offline cloud | Free 60 credits/mo reported; paid $9–$20/mo reported | Single person; humanoid only; input-dependent |

**Recommendation for Physique Lab, in order:**

1. **MediaPipe first** for all video-derived motion in this project: free,
   local, private (no upload of someone else's video to a cloud mocap
   vendor), and its failure modes are visible frame by frame.
2. **CMU / Quaternius open mocap (§4.4) first for walks** — a real walk
   retargeted beats a noisy video-derived walk for Adri/Jessy/Kiriko/Qhala.
3. **Rokoko Vision only as a second pass** on a clip that MediaPipe handles
   badly, after re-checking its current tier, finger limit, and export
   preset — and only for clips Physique Lab has a right to process.
4. **Move.ai / DeepMotion only for a specific, controlled shoot** (fixed
   camera, centred performer, ≥60 fps, Full HD) where their solver is
   genuinely better than MediaPipe on that clip — not as a default.

---

## 3. True 60 fps pipeline from YouTube / Facebook video

### 3.1 The rule that governs everything in this section

**60 fps out requires 60 fps in.** A 30 fps source cannot become true
60 fps motion by asking ffmpeg for `fps=60` — that filter duplicates (or
drops) frames to hit the requested rate, and the duplicates carry no new
body information. A pipeline that only counts output frames will happily
"verify" a duplicated 30 fps clip as 60 fps. §3.5 is therefore not optional.

YouTube caps at 60 fps in the yt-dlp issue discussion found in this
research ("YT only supports up to 60 fps"), and Facebook uploads are
commonly 30 fps — so **check the source first, on every clip**, and record
the source rate in the clip's record. If the source is 30 fps, the honest
label is "30 fps source, sampled at 30 fps" (or "30 fps source, upsampled
to 60 fps by duplication — not true 60 fps motion"), never "60 fps mocap".

### 3.2 Step 1 — List formats, do not guess

```bash
yt-dlp -F "<URL>"
```

Read the fps column. You need a row that actually says 60 (or 59.94 /
60.00). If no 60 fps row exists, stop: there is no 60 fps version to
download for that clip, and any later 60 fps claim would be invented.

### 3.3 Step 2 — Download a 60 fps, H.264-preferred version

Prefer H.264 (`avc1`) at download time — it is the most widely decoded
codec in the OpenCV/MediaPipe path and avoids the AV1 caveat in §3.6.
Fall back to the best 60 fps video if no H.264 60 fps row exists, then
transcode (Step 3), rather than forcing a codec that does not exist.

```bash
# Preferred: 1080p or lower, 60 fps, H.264 video + best audio, merged to MP4
yt-dlp -f "bestvideo[height<=1080][fps=60][vcodec^=avc1]+bestaudio/bestvideo[height<=1080][fps=60]+bestaudio/best[height<=1080][fps=60]" \
  --merge-output-format mp4 -o "clip60.%(ext)s" "<URL>"

# Simpler documented variants (from the yt-dlp notes fetched):
#   Prefer any rate above 30 fps:
#   yt-dlp -f "bestvideo[fps>30]+bestaudio" "<URL>"
#   Cap at 60 fps (useful when a site offers >60 fps):
#   yt-dlp -f "bestvideo[height<=1080][fps<=60]+bestaudio" "<URL>"
```

Notes:

- `fps=60` is an exact match in yt-dlp's filter syntax; a source at
  59.94 fps will **not** match it. If `-F` shows 59.94, use `[fps>=59][fps<=60]`
  or pick that format code explicitly — and record "59.94 fps source"
  in the clip record.
- `--merge-output-format mp4` matters: without it, a VP9/AV1 video +
  Opus audio pair may land in a WebM/MKV that some OpenCV builds handle
  worse. Merging to MP4 does **not** re-encode the video by itself; it
  only re-muxes. Transcoding is Step 3 and is a separate, deliberate act.
- Facebook: yt-dlp format listing works the same way (`-F` first), but
  Facebook's served formats, login requirements, and download availability
  vary by clip and account — if `-F` shows no downloadable 60 fps format,
  that clip has no 60 fps pipeline, full stop. Do not route around a
  missing download button or a login wall to obtain it.

### 3.4 Step 3 — Normalise to H.264 CFR before any frame loop (AV1 caveat)

```bash
# Probe first — never transcode blind
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,r_frame_rate,avg_frame_rate,width,height,nb_frames,duration \
  -of default=noprint_wrappers=1 clip60.mp4

# If codec is AV1 (av01), VP9 (vp09), or the rate is variable, transcode to
# H.264, constant frame rate, at the SOURCE rate (60, or 59.94 — do not invent 60):
ffmpeg -i clip60.mp4 -vf fps=60 -c:v libx264 -preset medium -crf 18 \
  -pix_fmt yuv420p -c:a aac -movflags +faststart clip60_h264.mp4
```

**AV1 / OpenCV caveat — what the sources actually confirm, and what they do not:**

- OpenCV issue 22304 (fetched) reports `cv2.VideoCapture` failing on a
  YouTube AV1 `.mkv` with "Your platform doesn't support hardware
  accelerated AV1 decoding", "Failed to get pixel format", and
  "Missing Sequence Header", attributed by the reporter to the bundled
  `opencv_videoio_ffmpeg*_64.dll` lacking AV1 support.
- Secondary OpenCV/FFmpeg guides fetched agree on the *mechanism* (OpenCV
  delegates decoding to FFmpeg; a build without the codec, or without
  FFmpeg at all, fails to open the file) and on the *fix* (rebuild /
  reinstall with FFmpeg support, or convert first with the FFmpeg CLI).
- What is **not** confirmed: that *all* OpenCV builds fail on AV1. Newer
  FFmpeg (7.1+/8.0 in the guides fetched) and newer OpenCV builds do
  support AV1. So the correct standing rule is: **do not assume AV1
  works in the project's OpenCV build — probe it, and default to
  H.264 for the tracking input.** Converting to H.264 first is cheap,
  deterministic, and removes an entire class of silent frame-drop bugs.
  The H.264 copy is a *working copy*; the downloaded original is kept
  untouched as the provenance record.

Also handle **VFR vs CFR** before tracking: if `r_frame_rate != avg_frame_rate`,
the source is variable-frame-rate, and naive "frame N = N/60 seconds"
timing is wrong. The fetched FFmpeg guide's rule is: CFR → extract at the
known rate; VFR → resample with the `fps` filter (which uses presentation
timestamps) and record that resampling happened, with its duplicate/drop
consequences noted.

### 3.5 Step 4 — Extract frames at fps=60, and verify 60 fps sampling (not just count frames)

```bash
# Extract one image per frame at 60 fps, with presentation timestamps in the name
mkdir -p frames60
ffmpeg -i clip60_h264.mp4 -vf fps=60 -frame_pts true frames60/frame_%06d.png

# --- Verification, all three checks, on every clip ---
# 1. Declared rate of the normalised file:
ffprobe -v error -select_streams v:0 \
  -show_entries stream=r_frame_rate,avg_frame_rate -of csv=p=0 clip60_h264.mp4
#    Expect: 60/1 (or 60000/1001 for 59.94). Anything else = not a 60 fps file.

# 2. Frame count vs duration (the arithmetic check):
ffprobe -v error -show_entries format=duration -of csv=p=0 clip60_h264.mp4
ls frames60/*.png | wc -l
#    Expect: frame_count ≈ duration_seconds × 60, within ±1–2 frames
#    (container rounding / first-frame handling). A 10.0 s clip must yield
#    ~600 frames, not ~300. ~300 frames from a "60 fps" pipeline = the source
#    was 30 fps and something upstream silently halved it.

# 3. Duplication check (the check that catches fake 60 fps):
#    Compare consecutive frames; a true 60 fps source has small but non-zero
#    change on most frames during motion. If every second frame is a byte-
#    identical duplicate of the previous one across the whole clip, the
#    source was 30 fps upsampled to 60 — relabel it (see §3.1) and do not
#    present its motion as 60 fps mocap. Use perceptual hashing or pixel
#    difference, not file size alone:
ffmpeg -i clip60_h264.mp4 -vf "fps=60,select='gt(scene\,0.0001)'" -vsync 0 /dev/null -f null - 2>&1 | grep -c "frame="
#    (Or, simpler and more auditable: hash frames in Python and count exact
#    duplicates per second in the clip record.)
```

**Per-frame tracking loop (the part that must actually run at 60 Hz):**

- Feed the extracted frames (or the H.264 file decoded frame-by-frame)
  to Pose + Face + Hand Landmarkers in VIDEO mode, one result per frame,
  keyed by **frame index + presentation timestamp**, not by wall-clock
  time of the processing loop. Processing speed ≠ sampling rate: a loop
  that runs at 40 fps on a slow machine and drops frames is not a
  60 fps capture, even if the video is 60 fps.
- Record per frame: `frame_index, pts_seconds, pose_present (bool),
  face_present (bool), hands_present (bool), per-landmark visibility /
  presence`. A frame with no detection is a **gap**, not a zero pose —
  gaps are interpolated or held only with that fact recorded (see §5).
- Smooth **after** capture, not during: a light One-Euro / Savitzky-Golay
  or Blender Graph Editor smoothing pass on the baked action, with the
  raw landmark JSON kept alongside. Smoothing during capture hides
  tracking dropouts and makes verification impossible.

**Acceptance checklist for a clip to be labelled "60 fps video mocap":**

- [ ] `-F` showed a 60 (or 59.94) fps source format, format code recorded.
- [ ] Normalised file probes at 60/1 (or 60000/1001), H.264, CFR.
- [ ] Frame count ≈ duration × 60 (±2).
- [ ] Duplication check passes (no systematic every-second-frame duplicates).
- [ ] Landmark JSON has one record per extracted frame, with gaps marked,
        not silently filled.
- [ ] Clip record names the source, its rate, and any resampling.

If any box fails, the clip is labelled with what it actually is
("30 fps source", "VFR resampled", "gaps at frames …"), and downstream
retargeting notes that label.

### 3.6 What "watching at 60 fps" does and does not mean

Continuous playback at 60 Hz (a video player, or a frame loop driven by
presentation timestamps) is **viewing**, not tracking. Tracking at 60 fps
means one Landmarker result per source frame, stored per frame. A player
that plays smoothly while the tracker skips frames has not captured at
60 fps. Conversely, extracting frames with `fps=60` from a 30 fps source
and tracking all of them has not captured new motion — it has tracked
each real pose twice. Both failure modes are caught only by §3.5's three
checks, which is why they are mandatory, not advisory.

---

## 4. Retargeting — from a mocap source to Adri / Jessy / Kiriko / Qhala in Blender

### 4.1 The core problem, stated plainly

Retargeting is **not** copying rotations bone-for-bone. Two rigs almost
never share a rest pose, bone roll, proportions, or naming. Copying a
source bone's local rotation onto a target bone with a different rest
orientation bakes a permanent twist into every frame; copying hip
*location* onto a character with different leg length puts her feet
through the floor or floating above it. Every retargeting tool found in
this research solves the same three sub-problems, in this order:

1. **Map** — which source bone drives which target bone (by name table,
   corrected by hand).
2. **Align rest poses** — express the source motion as *change from the
   source rest pose*, then apply that change to the *target rest pose*,
   so a T-pose source does not force an A-pose target's arms into her hips.
3. **Scale and ground** — scale hip height / root translation by leg
   length (or by the target's own proportions), and keep feet on the floor
   (foot-lock / IK cleanup after baking).

If any of the three is skipped, the result looks wrong in a way that
smoothing cannot fix — which is exactly the "zombie arms / stiff /
inhuman" failure mode already seen on Adri and Kiriko demos. Those demos
must be relabelled, not silently reused as normal walks (per project
history), and the retarget below is how their replacements are built.

### 4.2 Bone-name families — the mapping table you actually have to write per character

No universal bone-name standard exists. The families encountered in the
sources, with their tell-tale naming:

| Family | Root / hips | Spine chain | Arm (left) | Leg (left) | Notes |
|---|---|---|---|---|---|
| CMU BVH (MotionBuilder conversion) | `Hips` (6 DOF root) | `Spine`, `Spine1` (`LowerBack` in some listings) | `LeftShoulder`, `LeftArm`, `LeftForeArm`, `LeftHand` | `LeftUpLeg`, `LeftLeg`, `LeftFoot`, `LeftToeBase` | 31 joints; **no clavicle, no finger motion data** (fingers present as joints with no motion). Frame 0 is an added T-pose; all other frames are original data. |
| Mixamo (`mixamorig:` prefix) | `mixamorig:Hips` | `mixamorig:Spine`, `mixamorig:Spine1`, `mixamorig:Spine2`, `mixamorig:Neck`, `mixamorig:Head` | `mixamorig:LeftShoulder`, `mixamorig:LeftArm`, `mixamorig:LeftForeArm`, `mixamorig:LeftHand` (+ finger bones) | `mixamorig:LeftUpLeg`, `mixamorig:LeftLeg`, `mixamorig:LeftFoot`, `mixamorig:LeftToeBase` | T-pose rest. The Blender skill fetched gives a Mixamo → Rigify example starting `spine ← mixamorig:Hips`, `spine.001 ← mixamorig:Spine`, `spine.004 ← mixamorig:Neck`, `spine.006 ← mixamorig:Head`, `upper_arm.L ← mixamorig:LeftArm`, `thigh.L ← mixamorig:LeftUpLeg` — use it as a *starting* map, then verify every row against the actual target rig. |
| Rigify (Blender) | `spine` chain is the deform spine; control rig bones differ from deform bones | `spine`, `spine.001`, … `spine.006` (head) in the deform/metarig layer | `upper_arm.L`, `forearm.L`, `hand.L` (deform); FK/IK controls are separate bones | `thigh.L`, `shin.L`, `foot.L`, `toe.L` (deform) | **Retarget to the deform bones or to FK controls with the limb switched to FK and the switch keyed** — retargeting to IK controls or to control bones directly is a common failure. Auto-mapping tools "will likely be wrong and incomplete" on Rigify (Rokoko add-on guide) — budget hand-correction time. |
| Genesis (Daz 3/8) | Recognised as a family by RetargetKit, alongside Mixamo, Unreal Mannequin, Rigify, Character Creator/iClone, Auto-Rig Pro, VRoid/VRM, and 3ds Max Biped | — | — | — | Genesis bone names were **not** verified from a fetched Genesis doc in this session, so no Genesis name list is asserted here. If a Physique Lab character turns out to be Genesis-based, pull its actual bone list from its own `.blend` / DUF file and write the map from that list — never from memory. |
| SmutBase / Diffeomorphic characters (Adri, Kiriko, Qhala, Jessy, Daldri in this project) | **Per-character, from its own rig** | Per-character | Per-character | Per-character | This is the project's standing own-rig rule: use the file's own rig, never substitute another character's rig or a generic fit claimed as its own. The map for Adri is not the map for Kiriko, even if both are "Rigify-like" — dump each rig's bone list from its own `.blend` first, then write that character's map. |

**How to dump a target rig's bone list (Blender, working copy only):**

```python
import bpy
arm = bpy.data.objects["Armature"]  # replace with the actual object name
for b in arm.data.bones:
    print(b.name, "| parent:", b.parent.name if b.parent else None)
```

Save that dump with the retarget. A retarget without its bone dump is
unreviewable and unrepeatable.

### 4.3 Method A — Rokoko Blender plugin (free, no premium account needed for retargeting)

From Rokoko's own Blender guide (fetched):

1. Import the source FBX animation into Blender with **Automatic Bone
   Orientation** ticked.
2. Open the Retargeting panel; set the animated armature as **Source**,
   the character armature as **Target**; press **Build Bone List**.
3. **Check every row and fix incorrect or missing bones by hand.**
   (Auto-detect is a draft, not a result — especially on Rigify.)
4. Tick **Auto Scale** if the armatures differ in size, or resize manually.
5. In **Use Pose**, select the pose used for retargeting. **Both armatures
   must be in the same pose** (normally T-pose; character must start in
   T-pose, fingers straight, thumb ~45° from the other fingers per the
   plugin docs).
6. Press **Retarget Animation**; bake to the target.
7. If feet slide through the floor or hips stay in place, **disable Auto
   Scale and/or switch Use Pose to "Current"** and re-bake — Rokoko's own
   troubleshooting step, not a guess.
8. Face animation is retargeted differently in Rokoko's flow: select the
   face data, copy keyframes, paste onto the custom character's face
   keys. Face retargeting is a shape-key / blendshape copy, not a bone
   retarget — do not expect the bone list to carry the face.

**Caveat:** a secondary guide warns the Rokoko add-on "has not yet been
updated to fully work with the latest Blender version" and can produce
Python errors / unpredictable behaviour on new Blender. Test it on the
project's pinned Blender version on a *copy* of one character before
committing the whole cast to it, and keep the Auto-Rig Pro / manual
constraint method (§4.5) as the fallback.

### 4.4 Method B — CMU mocap (the recommended walk source) + open alternatives

**CMU Graphics Lab Motion Capture Database — licence (from the fetched
usage guide, summarising READMEFIRST.txt):**

- "This data is free for use in research and commercial projects worldwide."
- CMU places no restrictions on the original dataset; Bruce Hahne, who
  made the BVH conversion, places no additional restrictions on that conversion.
- **Required acknowledgement when publishing results:** "The data used in
  this project was obtained from mocap.cs.cmu.edu. The database was created
  with funding from NSF EIA-0196217." (The site name is quoted here from
  the fetched guide; the acknowledgement text itself is the licence term.)
- **One hard limit, also from the fetched summaries:** the data "may not
  be resold directly, even converted" / "do not sell the animations
  themselves (even as conversions)". Using CMU walks *inside* Physique
  Lab (private, not sold as animation files) fits the licence; selling
  or redistributing the raw or converted clips as an animation pack
  does not. Keep the licence note with every CMU-derived action.
- **Format:** original ASF/AMC, converted to MotionBuilder-compatible BVH
  (`data/XXX/YY_ZZ.bvh`, subjects 001–144, 2,500+ sequences). Original
  capture 120 fps; the BVH conversion's frame time is 0.0083333 s, with
  some documentation describing a 30 fps processing step — **check the
  `Frame Time` line inside the actual BVH file you import** and resample
  to the project's timeline deliberately, rather than assuming 120, 60,
  or 30. Higher-numbered subjects are generally better quality per the guide.
- **Known gaps:** no clavicle joint; finger/thumb joints contain no motion
  data; original noise / impossible movements are preserved, not cleaned.
  For Adri/Jessy/Kiriko/Qhala walks, fingers must come from elsewhere
  (MediaPipe hands, a hand pose library, or hand-keyed) — CMU alone gives
  a fingerless walk.

**Other open-licensed mocap sources (licence per source, verify at pull time):**

- **ACCAD (Ohio State) re-export of CMU** — reported in the free-mocap
  guide as a BVH re-export with improved retargeting, more directly usable
  than the original CMU files. Same CMU licence terms apply to the
  underlying data; check ACCAD's own page for its conversion note before use.
- **Quaternius Universal Animation Library / Library 2** — reported as
  **CC0** (public-domain dedication), 120+ clips (Library 1) and 130+ clips
  (Library 2), shipped as FBX, GLB, and `.blend`, built on one humanoid rig.
  CC0 means no licence line follows the clip into the project and raw
  redistribution is permitted — but keep the CC0 note with the download
  anyway, so a later reader does not mistake it for a Mixamo clip (see below).
- **Mixamo animations — royalty-free, NOT open-licensed.** Adobe's FAQ
  (as summarised in two fetched secondary sources) says Mixamo is free
  with an Adobe ID, no Creative Cloud subscription required, and its
  characters and animations are royalty-free for personal, commercial,
  and non-profit projects including games — **but** the raw files may
  not be redistributed standalone (e.g. in an asset pack or template),
  and Mixamo is not an open-source licence: it is a service licence.
  The Yorishiro decision note adds the Adobe General Terms §3.6 framing:
  modification and distribution of Content Files *as part of an end-use
  product* is permitted, standalone distribution is excluded. For this
  private project that distinction is manageable (baked animation inside
  Physique Lab, not a redistributed clip pack), but a Mixamo clip must
  **never** be relabelled CC0 or "open-licensed", and its source must
  stay recorded per clip.
- **What is NOT an allowed source here:** any mocap, animation, or rig
  file extracted from a commercial game, decrypted, or taken from a leak
  or crack — even privately. "Techniques/patterns only, files only from
  open licences verified at pull time" is the project's standing rule and
  this file follows it. If a walk cannot be sourced openly, it is
  hand-keyed or MediaPipe-derived, not game-extracted.

**Choosing a CMU walk:** use the CMU index files (spreadsheet / text) to
filter by motion description (walk, sexy/seductive walk is *not* a CMU
category — pick a natural walk, then stylise it in §4.6; do not claim a
CMU clip is something it is not). Prefer higher-numbered subjects,
full-body framing, steady speed, and a clip long enough for at least
two full gait cycles so it can loop cleanly.

### 4.5 Method C — Manual constraint retarget in Blender (fallback, fully auditable)

From the Blender motion-capture skill fetched (checked against Blender 5.2
API in that source):

1. Import source (BVH/FBX) and target into one scene, both in the same
   rest pose as far as possible.
2. Build the bone map (§4.2) as a `{target_bone: source_bone}` dictionary.
3. For each mapped pair, add a **Copy Rotation** constraint
   (`mix_mode='REPLACE'`) on the target bone driven by the source bone —
   or, for the simple case where rest poses already match, copy rotations
   per frame directly (the skill warns this simple path *assumes* shared
   rest pose and bone roll; if they differ, use constraints + bake).
4. **Copy location for the root/hip bone only.** All other bones get
   rotation only — copying locations down the chain double-applies
   parent motion and breaks the skeleton.
5. Bake with visual keying and clear constraints:
   `bpy.ops.nla.bake(bake_types={'POSE'}, visual_keying=True, clear_constraints=True)`
   onto a new action on the target rig.
6. Save the map, the source file name + licence, and the bake settings
   with the action. A baked action without its map is unauditable.

### 4.6 Root motion vs in-place, and hip-height scaling (the two decisions that make or break a walk)

**Root motion vs in-place:**

- **Root motion** = the hips/root bone actually travels through space in
  the animation (the character walks forward in the scene). Correct when
  the character must traverse the world, or when foot placement must match
  ground travel exactly. Requires the target rig to have a root bone that
  the engine / Three.js export treats as the motion root — on Rigify and
  Auto-Rig Pro that root is not always the hips bone, so name it explicitly
  in the retarget record (RetargetKit's note: "root motion where the engine
  expects it — on the rig's root bone rather than the hips when you name one").
- **In-place** = the hips bob and legs cycle but the root stays near the
  origin; forward travel is applied by code (e.g. a walk controller moving
  the character object). Correct for a character-select / showcase walk,
  a treadmill-style loop, or any Three.js scene where the app moves the
  character. Most showcase walks in Physique Lab should be **in-place**,
  so the same clip works in a menu, a room, or a physics scene without
  the character walking off through a wall.
- **Conversion:** to make a root-motion clip in-place, bake the hip/root
  XZ travel into a separate curve (or zero it) and keep only Y (bob);
  to make an in-place clip root-motion, integrate the gait speed. Either
  way, record which form the stored action is in — a clip stored as one
  and played as the other is a classic foot-sliding bug.
- **Foot sliding check:** after baking, scrub the clip with feet visible
  and a floor grid on. A planted foot that slides backwards during stance
  means the hip-travel / leg-length scale is wrong or foot-lock cleanup
  is still owed — fix it with IK foot-lock / stance keys, not by slowing
  the whole clip down (which breaks the gait).

**Hip-height scaling:**

- Do **not** copy the source performer's hip height in metres onto the
  target. Scale by proportion: `target_hip_height = source_hip_height ×
  (target_leg_length / source_leg_length)`, where leg length is measured
  on each rig in its rest pose (hip joint → ankle joint, summed over
  thigh + shin, in the rig's own units).
- Then check the floor: at rest, target feet must touch the floor plane
  (Y = 0 in the scene's convention) with no penetration and no float.
  If they do not, the scale or the rest pose is wrong — fix the scale,
  not the feet, first.
- For the four named characters, hip height, leg length, and the scale
  factor used must be recorded **per character** (Adri ≠ Kiriko ≠ Jessy
  ≠ Qhala — different proportions, different scale factors, different
  resulting bob amplitude). A single global scale factor for all four is
  a bug, not a shortcut.
- **Stylisation after retarget (project requirement, not a licence issue):**
  a CMU natural walk retargeted cleanly is the *base*. The "sexy, natural
  arm swing, hip sway, weight shift, no zombie arms" requirement is then
  applied as a documented edit pass on top: arms opposite legs, relaxed
  elbows, hip sway and weight shift keyed as offsets, jiggle baked as a
  separate physics/secondary pass — never by re-running a bad demo and
  calling it a new walk. The edit pass, its author (tool + settings),
  and the base clip it edited must all be recorded, so the base can be
  recovered.

### 4.7 Per-character retarget checklist (Adri / Jessy / Kiriko / Qhala)

For each character, in this order, on a working copy:

1. Dump her own bone list from her own `.blend` (§4.2). Do not reuse
   another character's map.
2. Note her rig family (Rigify? Diffeomorphic/Genesis-based? custom?),
   rest pose (T / A / other), and whether finger bones, face bones, and
   a root bone exist — missing bones are recorded as gaps, not silently
   mapped to a neighbour bone.
3. Pick the source: CMU walk (preferred) or MediaPipe-derived motion
   (if a specific real performance is required). Record source file,
   licence, and frame rate.
4. Build the map by hand, row by row; auto-detect output is a draft.
5. Retarget (Rokoko plugin or §4.5 constraints), bake, and convert to
   the required form (in-place for showcase, root-motion only where the
   scene needs travel).
6. Scale hips by leg-length proportion (§4.6); verify feet on floor.
7. Fix arms explicitly: relaxed, opposite to legs, no T-pose hold, no
   world-locked stiffness. Fix hands: if the source has no finger data
   (CMU), add a neutral-relaxed hand pose or MediaPipe hand data —
   recorded as an addition, not as source motion.
8. Face: if the source has no face data, face stays neutral or gets a
   separate face pass (§5) — never a frozen face presented as "face mocap".
9. Render bright, well-lit proof (project rule: no dark/moody lighting
   unless explicitly asked) — a walk-cycle video, full body, floor grid
   visible, at least two gait cycles — and store it with the action
   before the action is considered done.

---

## 5. Face / eye / lip / hand tracking limits — and what "not visible" must mean

### 5.1 MediaPipe 478 + 52 vs ARKit 52 — close, but not the same 52

- MediaPipe Face Landmarker: **478 landmarks, 52 blendshape scores.**
  The 478 = 468 face-surface points + 10 iris points (5 per eye).
  The 52 blendshape *scores* are coefficients in the same 0–1 spirit as
  ARKit, and most names coincide — but a fetched secondary analysis
  notes the precise gap: MediaPipe emits 52 categories **including its
  own `_neutral`**, so only **51 are ARKit names**, and **ARKit `tongueOut`
  is absent** from MediaPipe. If a character has a tongue morph, no
  MediaPipe pipeline will ever drive it. Conversely, ARKit's full set
  includes head/eye rotation parameters that some Blender receivers
  deliberately exclude (they belong on bones, not shape keys).
- **Practical rule:** build the blendshape map as an explicit table
  (`mediapipe_name → character_shape_key`, with `_neutral` dropped and
  `tongueOut` marked "no source — leave at 0 / hand-key only"), and
  **never** copy an ARKit 52-order array onto MediaPipe output by index
  without that table. Index-order copying across the two systems is how
  a smile becomes a sneer.
- ARKit (live TrueDepth only): 52 blendshapes, 0.0–1.0, at up to 60 fps,
  with real depth input. It is the better face source *when a live
  iPhone capture is possible*; it is unavailable for downloaded video.
  For video-derived face work in this project, MediaPipe is the source
  and its limits below apply in full.

### 5.2 Iris / gaze — estimation, not measurement

- MediaPipe's 10 iris landmarks (5 per eye) let a pipeline *estimate*
  gaze direction from iris centre vs eye-corner geometry, and the
  `eyeLook*` blendshapes give a coarse look direction. Neither is a
  measured eyeball rotation: there is no eye bone angle, no pupil
  diameter, and no vergence measurement in the output.
- Gaze fails first when: the eye is small in frame, the head is turned
  (iris foreshortened), lighting flattens the iris, or the subject wears
  glasses / heavy lashes. In those frames, gaze must be recorded as
  **low-confidence or not visible**, not as a confident look direction.
- Mirroring warning (both face and hands): MediaPipe's Left/Right are
  the subject's, not the viewer's. A horizontally flipped input (selfie
  preview, mirrored video) inverts them. If the pipeline flips video for
  display, it must un-flip before storing — or the character will blink
  and look with the wrong eye. Record whether the source was mirrored.

### 5.3 Lips, mouth, and expression limits

- Lip/mouth blendshapes (`jawOpen`, `mouthSmile*`, `mouthFunnel`,
  `mouthPucker`, etc.) are coefficients, not phonemes and not lip-sync:
  they describe *how much* a mouth shape is present, not *what sound*
  was spoken. Do not present them as speech capture.
- Small, fast lip motion (consonant shapes, lip tremor) is below the
  reliable resolution of a 1080p face at distance, and is smoothed away
  by most tracking. If a clip needs accurate lip motion, it needs a
  close, well-lit, frontal face at high resolution — a wide full-body
  shot cannot supply it, and the record must say so.
- Blendshape smoothing is only applied by MediaPipe when `num_faces = 1`
  (Face Landmarker Web docs). Multi-face tracking disables it, which
  makes multi-person face data noisier frame-to-frame — another reason
  to prefer single-performer, single-face clips for this project.

### 5.4 Hand limits

- 21 landmarks per hand is a *skeleton of points*, not a hand rig: it
  cannot distinguish a finger curling at the PIP vs DIP joint with the
  same confidence as a body joint, and it cannot report contact, force,
  or finger-to-finger occlusion at all.
- Hands fail first when: they move fast (motion blur at 30 fps — one
  more reason true 60 fps matters for hands), they occlude each other or
  the body, they leave frame, or they are small in frame (full-body shot).
  A hand that is behind the body, out of frame, or below the detection
  confidence threshold is **not visible**, and its bones must hold their
  last *recorded* pose or a neutral pose with the gap marked — never an
  invented curl, point, or grasp.
- Rokoko Vision 3.0 (no fingers at launch, secondary) and DeepMotion
  (basic hand poses) have the same gap from the other direction: even
  paid solvers do not currently give reliable finger articulation from
  a single video. Budget hand-keying time on every video-derived clip.

### 5.5 "Not visible" — the standing rule for this project

**Definition:** a body part, face region, or hand is *not visible* in a
frame when the tracker returns no landmark / a below-threshold presence
or visibility score for it, when it is occluded by another body part or
object, when it is out of frame, or when the shot does not show it at
all (e.g. a waist-up shot has no leg data, a back view has no face data).

**What must happen:**

- The per-frame record stores `present=false` (or the visibility score)
  for that part, and the downstream action stores **no keyframe invented
  for it** in that frame range. Holding the last good pose across a short
  gap is interpolation and must be labelled as such ("held frames
  120–134, left hand occluded"); filling a long gap with a plausible
  invented motion is fabrication and must not be presented as capture.
- Measurement fields derived from video (widths, gaps, ratios, cm) are
  **empty** for parts not visible in that shot — never estimated from a
  different shot, a different character, or a generic body, and never
  back-filled from the character model's own mesh as if it were a
  measurement of the video performer. (Mesh measurements of the *character*
  are a separate, legitimate record — label which one a number is.)
- The clip-level record lists, per body region (face, eyes, lips, hands,
  torso, legs, feet): `visible / partially visible / not visible`, with
  frame ranges for partial visibility. A clip whose face is never visible
  has no face mocap, however good its body motion is.
- **Why this matters technically, not just ethically:** single-view
  3D reconstruction is mathematically ill-posed — multiple different
  3D motions can explain the same 2D images (MonoPerfCap, fetched).
  Depth along the camera axis is ambiguous, and a validation study
  against an 8-camera system (fetched) found single-camera MediaPipe
  good-to-moderate for planar motion (shoulder abduction ICC 0.63–0.82,
  RMSE ~9–11°) but **poor for transverse-plane and fine distal rotation**
  (ICC ≤ 0.34, RMSE > 30° for forearm pronation). Depth uncertainty of
  ±10–25 cm from monocular cues is reported in another fetched source.
  In plain terms: a video-derived walk is a good *performance reference*
  and a usable *base motion after cleanup*; it is not a centimetre-accurate
  measurement of the performer, and no pipeline in §2 changes that without
  a second camera, a depth sensor, or a calibrated reference object of
  known size in frame (and even then, only for the parts that reference
  covers).

### 5.6 Calibration — the only honest route to cm from video

If a future task genuinely needs centimetre numbers from video (not just
motion shape), it needs, *in the same shot*:

1. A reference of known size (calibration board, measured prop, or a
   performer height measured independently and recorded), visible in the
   same plane as the measured part;
2. A fixed, undistorted camera (no zoom change mid-clip, lens distortion
   noted);
3. The measured part visible, unoccluded, and roughly parallel to the
   image plane (foreshortening otherwise corrupts the scale).

Without all three, the answer is "not measurable from this clip", and
the field stays empty. No tool in §2 performs this calibration
automatically from an arbitrary YouTube/Facebook video.

---

## 6. Top findings (for the parent report)

1. **MediaPipe is the right free base, but it is landmarks, not a rig.**
   Pose 33, Face 478 + 52, Hands 21/hand — all documented on Google's own
   pages fetched here. The pipeline's real work is landmark → bone
   rotation → baked action, and that work is where quality is won or lost.
2. **True 60 fps must be verified three ways, or it is not true.**
   Source format (`-F` shows 60), normalised file probes at 60/1, frame
   count ≈ duration × 60, **and** a duplication check. `fps=60` on a
   30 fps source only duplicates frames.
3. **For walks, open mocap beats video mocap.** CMU BVH (free for research
   and commercial use, with acknowledgement, no resale of the clips
   themselves) and Quaternius CC0 are cleaner, loopable, and already
   skeletal. Video-derived motion is the second choice, for specific
   performances — not the default walk source.
4. **Retargeting fails on naming, rest pose, and scale — in that order.**
   Every character needs her own bone dump and map from her own rig;
   rest poses must be aligned before baking; hips must be scaled by
   leg-length proportion and feet checked on the floor. Skipping any
   step reproduces the zombie/inhuman demos already rejected.
5. **"Not visible" is a data state, not a gap to fill.** Face, gaze, lips,
   and hands from a single video are estimates with known failure modes
   (MediaPipe's 52 ≠ ARKit's 52 — no `tongueOut`; gaze is iris-geometry
   estimation; fingers are the first thing to fail). Unseen parts stay
   empty in the record, and monocular video never yields true cm
   measurements without in-shot calibration.

---

## 7. Open questions / re-check before spending money or publishing

- Rokoko Vision: current tier limits (Starter seconds), whether Vision 3.0
  still lacks fingers, and whether live-webcam capture exists in the tier
  Physique Lab would buy — secondary sources disagree; open Rokoko's
  pricing page at decision time.
- Move.ai: whether a self-serve price still exists at all (enterprise
  shift reported) and what Move One single-camera output actually
  contains for fingers.
- DeepMotion: current free-credit amount and whether hand tracking is
  still "basic" or has improved since the summaries fetched here.
- Mixamo: re-read Adobe's current FAQ + Terms at any point a Mixamo clip
  is considered for anything beyond private in-project use.
- Blender version: test the Rokoko Blender plugin on the project's pinned
  Blender version before committing the cast to it (secondary warning
  about latest-Blender compatibility).

---

*End of Area B report. No files were pushed, no commercial files were
copied, and every URL above was returned by browser.search or
browser.open during this session (2026-11-04).*
