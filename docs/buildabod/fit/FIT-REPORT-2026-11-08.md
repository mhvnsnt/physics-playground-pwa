# Build-A-Bod custom — face fit, video 2509 — REPORT 2026-11-08

**Verdict: FAIL §6. Do not build on this fit.** The ICT-FaceKit fit misses
both gate bars at every lambda. The cause is the source geometry, not the
landmark quality (MediaPipe tracked the face correctly — see the annotated
stills). No frame in this 8-second clip is both frontal AND neutral, and
the fit cannot be fixed by tuning lambda.

## Gate numbers (§6: mean ≤3%, no landmark >6%)

Best lambda is 0.50 (mean-optimal — see sweep):

| | mean | median | max |
|---|---|---|---|
| **2509 neutral fit (lam 0.50)** | **4.466%** | **3.771%** | **15.52%** |
| Pilot 1 ICT fit (lam 1.0, PASSED) | 2.103% | 2.008% | 5.899% |

Per-region (lam 0.50):

| region | n | mean | max |
|---|---|---|---|
| jaw_outline | 36 | **11.101%** | **15.52%** |
| face_other | 266 | 4.224% | 11.702% |
| nose | 74 | 3.622% | 6.418% |
| eyes | 32 | 3.480% | 4.591% |
| brows | 20 | 3.438% | 5.457% |
| lips | 40 | 2.964% | 5.114% |

Worst landmarks (lam 0.50) — all jaw_outline: 389 (15.52%), 356 (14.79%),
251 (13.59%), 127 (13.34%), 162 (12.87%), 109 (12.77%). The lips ALONE
would pass (2.96% / 5.11%); the jaw/face outline is the failure.

## Lambda sweep (the pass does not depend on lambda — it fails everywhere)

| lambda | mean | median | max | clamped |
|---|---|---|---|---|
| 0.01 | 5.237% | 4.721% | 15.522% | 72 |
| 0.02 | 5.167% | 4.555% | 15.567% | 67 |
| 0.05 | 4.984% | 4.284% | 15.024% | 56 |
| 0.10 | 4.746% | 4.046% | 15.376% | 40 |
| 0.15 | 4.633% | 3.989% | 15.419% | 31 |
| 0.20 | 4.565% | 3.933% | 15.370% | 24 |
| 0.30 | 4.485% | 3.833% | 15.255% | 20 |
| **0.50** | **4.466%** | **3.771%** | **15.520%** | **13** |
| 1.00 | 4.558% | 3.819% | 16.519% | 10 |
| 2.00 | 4.778% | 3.960% | 17.535% | 7 |

Mean has a shallow minimum at 0.50; the max never drops below 15%. The
high clamped counts (72 at lam 0.01, 13 even at lam 0.50) show the fitter
pushing coefficients to ±3σ trying to match a configuration no frontal
ICT identity can produce — the signature of a systematic geometry
mismatch, not noise.

## What was used (industry-standard, not hand-built)

- **Model:** ICT-FaceKit Light — https://github.com/USC-ICT/ICT-FaceKit —
  commit `da5f95a607f5e6b37755b38d3385d7f2853732e5` (MIT, verified in the
  Pilot 1 clone). 26,719 verts, 100 PCA identity modes. Same model, same
  fitting code (`ict-fit/fit_ict.py`), same landmark map as Pilot 1's
  PASSING fit. FLAME/SMPL/SMPL-X/BFM nowhere — banned.
- **Landmarks:** MediaPipe Face Landmarker (Apache 2.0), IMAGE mode,
  num_faces=1, output_face_blendshapes=True, min_face_detection_confidence
  0.5, model `video-mocap/face-mocap/face_landmarker.task`. 478 points per
  frame; identity is the 468 face points (iris excluded).
- **Source:** video 2509 (`video2509/v2509.mp4`, SHA256
  a048b137cb260f064977b8e3da8528b75defe46a3edc99eda6074fcdfab4491a, H.264
  576×1024, 8.08 s, 30 fps, 242 frames). Selfie-style talking clip, young
  woman with long light-brown/dark-blonde hair, face filling the frame.

## Frame scoring — the neutral set (what was fitted)

60 frames sampled (every 4th frame), face detected 60/60. Smile =
max(mouthSmileLeft, mouthSmileRight). Clip median smile 0.690, mean 0.576,
min 0.003, max 0.920 — she smiles through most of the clip, like 457.

Neutral window found in a dense re-score (every 2nd frame, f180–f214):
frames with smile ≤0.05: 10. Identity uses 8:

| frame | weight | smile | jawOpen | face width |
|---|---|---|---|---|
| f192 | 1.0 | 0.003 | 0.136 | 494.9 px |
| f194 | 1.0 | 0.007 | 0.118 | 494.1 px |
| f196 | 1.0 | 0.004 | 0.101 | 482.3 px |
| f198 | 1.0 | 0.006 | 0.067 | 471.2 px |
| f200 | 1.0 | 0.004 | 0.051 | 468.9 px |
| f202 | 1.0 | 0.005 | 0.046 | 466.2 px |
| f204 | 1.0 | 0.016 | 0.129 | 456.6 px |
| f206 | 0.5 | 0.036 | 0.095 | 449.9 px |

Excluded: f188/f190 (jawOpen 0.24–0.30, mouth open mid-speech); f208–f214
(smile 0.06–0.12, rising); all other sampled frames (smile 0.18–0.92).
Identity spread within the averaged set: mean 0.76%, median 0.58%, max
2.02% of face width — the landmarks are stable; the fit failure is not
landmark noise. Least stable: chin points 377/378/379/400 (talking).

Alignment: 2D similarity (Procrustes) on anchors [33, 263, 133, 362, 1]
to the mean anchor frame of the full-weight frames; z scaled by the same
factor (Pilot 1's method, unchanged).

## Why it fails — measured causes, ranked

1. **Yaw in the neutral window (the main cause).** Nose-tip x across the
   cheek line (234→454) sits at **0.30 (frontal = 0.50)**, eye tilt −1 to
   −6°. Her head is turned ~25° to her left through the whole neutral
   window; she is looking off-camera, not at the lens. The 2D similarity
   alignment does NOT correct out-of-plane yaw, so one side of the face
   is foreshortened — and the jaw outline, the region that carries the
   yaw, is exactly where the error lives (11.1% mean, all 10 worst points).
2. **Extreme close-up perspective.** The face fills the frame (face width
   450–500 px in a 576 px-wide image, 78–87% of frame width) at selfie
   distance. Pilot 1's perspective control showed a D=50 cm selfie alone
   injects mean 0.93%, max 5.39%, mostly in the jaw — this clip is closer
   than that. The 2D orthographic fit has no perspective correction.
3. **Low resolution.** Source is 576×1024. Landmark precision on a
   500-px-wide face is coarser than Pilot 1's photos (up to 657 px faces
   from multi-megapixel stills).
4. **Mouth parted (minor).** jawOpen 0.045–0.136 in the neutral set, upper
   teeth visible — she is mid-speech. The fitted neutral would carry a
   slightly parted mouth. Lips nearly pass anyway (2.96% / 5.11%).
5. **Brows raised (minor).** browInnerUp 0.15–0.32 across the neutral set —
   brow height is the weakest identity measurement (same caveat as Pilot 1).

## Frontal diagnostic — and why it is NOT a clean control

The only frontal moments (f8/f12/f28/f32: nose_x_ratio 0.48–0.51, eye
tilt ~0°) were fitted separately as a labelled diagnostic
(`identity_landmarks_2509_frontal_diag.json`, NEVER the fit identity —
smile 0.18–0.25 baked in). Result: **worse, not better** — lam 1.00 mean
6.689%, max 19.232%; brows 7.22%, eyes 7.87%, nose 5.58%, jaw 12.19%.

Reason, measured: those frames are CROPPED by the frame edges. Face bbox
f12: x[−39, 597], y[−135, 576] on a 576×1024 frame — the face extends past
the left, right, and top edges; landmark x-range [−0.068, 1.037], i.e.
landmarks extrapolated outside the image. f8/f28 are cropped the same way;
f32 is cropped at the top. On top of that, eyeSquint is 0.40–0.67 in those
frames (squinting with the smile) vs 0.04–0.23 in the neutral window.

So the diagnostic cannot cleanly separate yaw error from smile error.
What it DOES prove: **there is no frame in this clip that is both frontal
AND neutral.** The neutral window is yawed; the frontal moments are
cropped, squinting, and smiling.

## What would unblock the face

A straighter source from Jay — one front-facing clip or a few photos where
she looks AT the camera, whole face inside the frame (not cropped at the
edges), mouth closed, not smiling, reasonably lit. The same ICT route
would then be re-run unchanged; Pilot 1's pass (2.10%) shows the method
works when the source is straight-on. Alternatively a different face
source (another video of the same woman, or photos). Do NOT lower the §6
bar, do NOT fit the smiling/cropping frames and call them neutral, do NOT
invent a yaw correction — the fitter is Pilot 1's proven code, used as-is.

## Files

- `~/workspace/buildabod-custom/fit/` —
  `FIT-REPORT-2026-11-08.md` (this file),
  `identity_landmarks_2509.json` (468-pt neutral identity + weights +
  exclusions + yaw/parted-mouth notes),
  `identity_landmarks_2509_frontal_diag.json` (labelled diagnostic only),
  `score_frames_2509.py`, `average_identity_2509.py`,
  `average_frontal_diag_2509.py`,
  `frames/` (60 sampled frames, every 4th),
  `frames_dense/` (18 frames, f180–f214 every 2nd),
  `frame_landmarks/` + `frame_landmarks_dense/` (per-frame 478-pt JSONs +
  all 52 blendshapes),
  `annotated/` (8 annotated stills of the used neutral frames),
  `fit_2509_lam*/fit_report.json` (full sweep; fitted head kept only for
  lam 0.50 — the other lambdas' .obj/.npz/.png were deleted to save quota,
  reports kept),
  `fit_2509_frontal_diag_lam*/fit_report.json` (diagnostic reports only).

## Build status

**No build.** No shape key, no renders, no Blender run. The build (Photo
Face key on Build-A-Bod + Pond body) waits on a PASSING §6 fit from a
straighter source, then takes its place in the Blender lock queue
(Adri video → Daldri likeness Phase 3 → Pond pelvic → full-body life →
tail resume).
