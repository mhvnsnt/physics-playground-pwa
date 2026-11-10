# Reel study — what she actually does, frame by frame
### Source: Facebook reel 2430215264052490 ("How I be walking around the gym on leg day", squishyymama)
### Data: MediaPipe Pose Landmarker (heavy), 188/188 frames, image + world landmarks, all 33 points
### Computed by `src/study_reel.py` → `study.json` (every number below is that script's output)

This study replaces v1's assumptions. V1 posed the arms from two stills and
derived the feet from the roll signal's phase; both are replaced here by
tracked data and a stated contact inference.

## The performance in phases

Yaw (hip-line facing, unwrapped): total sweep **−182°**, range −214°..0° —
she overturns ~32° past the back-¾ point around f150–165 and comes back.
Facing sectors (40°/140° thresholds on the facing vector):

| Frames | Sector | What happens |
|---|---|---|
| f0–40 | profile (her left side to camera) | Entry. Standing weight shifts, arms already flexed up. Small steps L f17–29, R f4–11. |
| f41–82 | **front — the measurement window** | Full frontal waddle: sway/roll/bounce at their measured peaks, double-biceps flex held, feet shuffling (L lift f36–47, R lifts f54–64 and f70–87). |
| f83–116 | profile (turning out) | Rotation continues on the same ~0.94 Hz weight-shift rhythm; arms still flexed; steps L f107–115, R f109–116. |
| f117–171 | profile/back-¾ — **point regime** | Left arm extends toward the camera, up over her shoulder (tracked wrist: +0.25 m toward camera, above shoulder height); right hand drops to her lower back. Held with the rhythm still running underneath (steps L f123–141, R f142–148, f162–179). |
| f172–187 | profile, recovering | Point releases, both wrists come forward again, turn settles. |

## Arms — tracked through the whole clip, not a held still

Elbow angle (180° = straight), smoothed, from world landmarks:

- **Flex hold (f0–~110):** elbow L mean **79°**, R mean **81°** — a real
  front double-biceps flex, but *not static*: both elbows breathe ±20° with
  the sway, wrists ride ~0.2–0.35 m in front of the shoulders. Around **f90
  the left elbow dips to ~38°** (hand pulled in toward the face/chest) —
  a tracked transient, kept in the retarget.
- **Transition ~f100–117:** wrists separate — L wrist swings toward the
  camera and up, R wrist drops back and down.
- **Point (f117–171, wrist-configuration rule in the script):** L wrist up
  and toward camera, R hand at the lower back (wrist −0.28 m behind the
  shoulder line). Elbow L in the point reads ~103–116° (arm extended but
  not locked straight — or elbow-track noise; elbow R visibility is only
  0.45, so the point's exact elbow angle is the track's weakest number).
- **Recovery (f172–187):** both wrists return forward.

V1 error this corrects: v1 held the flex f0–143 and blended to the point at
f138–152. The tracked transition is ~25 frames earlier and the point lasts
~54 frames, not 44.

## Feet — a mostly-planted shuffle (contact inference, stated)

Feet are occluded by sweatpants; ankle visibility is < 0.5 in 27% (L) /
36% (R) of frames. What the ankle signal *does* show: excursion above a
21-frame rolling floor is **median 6 px (L) / 11 px (R) ≈ 1–2 cm**, p90
30/26 px, max 37/57 px. She is not stepping continuously — the feet stay
planted and the pelvis dances over them, with occasional small steps.

**Inference rule (used by the solve):** a side is in LIFT when its smoothed
ankle excursion exceeds 18 px (~3.4 cm) for ≥ 4 frames; touchdown when it
falls below 10 px for ≥ 3 frames. Between lifts the foot is PLANTED at its
touchdown position and pelvis motion is absorbed by the knees.

Inferred lifts — L: f17–29, f36–47, f107–115, f123–141 · R: f4–11,
f54–64, f70–87, f109–116, f142–148, f162–179. Roughly alternating, on the
weight-shift rhythm. V1 error this corrects: v1 invented a continuous
3.2 cm sinusoidal step for both feet for all 188 frames.

## Pelvis — the driver (measured, frontal window f30–84 unless noted)

- Lateral sway **6.6 cm p5–p95** @ ~0.94 Hz; vertical bounce **3.9 cm**
  frontal / **6.1 cm** whole clip; roll **10.0° p5–p95** (1.7–2.5× relaxed
  walking); L/R hip anti-phase differential **±14 mm** per hip.
- Shoulder sway **10.6 cm EXCEEDS hip sway** (ratio 0.62) — a property of
  this performance (she sways into the flex). Not corrected away: the
  chest is solved from the tracked shoulder line, so this emerges.
- Weight-shift (roll) extremes in the window: f30 (+), f34 (−), f68 (+),
  f81 (−). Tissue differential peaks land ~3 frames after each extreme
  (spring lag ~103 ms at the 0.94 Hz drive — model-derived, verified
  against the ported spring in `src/tissue.js`).

## Track quality (bounds everything downstream)

Visibility means — ankles L 0.72 / R 0.64 · knees L 0.64 / R 0.48 ·
elbows L 0.68 / R 0.45 · wrists L 0.72 / R 0.54. The far-side (her right)
arm and knee are the weak tracks. The solve forward-fills joints under
0.30 visibility and reports its FK residual against the tracks so the
error is bounded in print, not hidden.

## How this class of motion is recreated professionally (method)

1. **Solve in capture space, retarget by orientation deltas.** Standard
   mocap practice (MotionBuilder/Blender retarget): build per-joint
   frames from the capture, apply *delta* rotations onto the target rig's
   rest frames. No per-channel gains. The one unobservable DOF here —
   pelvis pitch — is estimated as a 0.5 share of the tracked torso
   sagittal lean (the standard pelvis/torso split when only the torso
   line is tracked) and labelled ESTIMATED.
2. **Limbs by two-bone analytic IK** with the tracked middle joint as
   pole; **feet by contact constraints**: planted during inferred
   support, IK-pinned, so pelvis sway bends the knees instead of
   skating the feet (standard gait cleanup).
3. **Secondary soft tissue by verlet spring bones** (VRM Spring Bone /
   KawaiiPhysics model): the Physics repo's `JiggleBoneSystem`
   formulation with the measured glute study band (PR #12) — ported,
   not re-invented (see `src/tissue.js` and its band test).
4. **QA by residuals**: FK joint positions vs source tracks (RMS/p95),
   and derived-curve deltas (sway/bounce/roll source vs render) per
   phase. Both are in the delta report; nothing is tuned by eye.

## Solve calibration addendum (measured during the v2 build)

Two calibration facts about this track, both measured, both applied as
global constants (never per-frame):

1. **The world track is anisotropic.** Its lateral scale calibrates to
   f_cal = 0.548 (frontal sway 0.120 world units → the image-measured
   6.6 cm), but under that scalar the hip→ankle span reads 0.417 m
   against a 0.893 m leg, and the hip-line roll reads 3.8° frontal
   against the image's 10.0°. Vertical therefore carries its own scalar
   k_y = 2.143, anchored on the target rig's leg span (Adri hip joint
   0.969 m → foot origin 0.076 m). After rescaling, solved roll reads
   8.4° frontal vs the image's 10.0° — the residual is tracker temporal
   smoothing, reported in the delta report, not tuned away.
2. **All solve targets are absolute stage positions.** Hip-relative
   tracked offsets are placed on the hip-joint base (root displacement +
   0.969 m). The first v2 pass omitted the base and the leg IK saturated
   toward below-floor targets — caught by frame inspection, fixed here.

Head: yaw/pitch from the nose vector (the ear line collapses in profile —
it spreads along the camera axis), clamped to anatomical neck limits
(±65° yaw, −30/+40° pitch, relative to the chest frame); head roll is
inherited from the chest. Fingers: curl scalars from the tracker's
wrist→tip distances (index / pinky / thumb channels, clip p10–p90),
flexion axes found empirically per chain at build time.

## Retraction — L/R anti-phase reading is DEAD (owner 2026-11-10)

- RETRACTED (owner 2026-11-10): the re-study's 152-degree L/R anti-phase finding is DEAD. Both cheeks move at the same time, together, in phase, as one mass. Apparent alternation is perspective — one side comes into view as she rolls/turns, the other rolls out — not phase.
- The 152-degree number must not be used in any fix. Any downstream drive/fit that consumed the anti-phase reading (per-side differential travel, anti-phase anchors) must be re-derived from the in-phase reading.
- The L/R hip vertical differential ±14 mm/hip anti-phase numbers recorded above describe the pelvis-roll trace as measured, not cheek phase; do not read them as cheek anti-phase. Source: `~/MEMORY.md`, entry "GLUTE STUDY REDO — MEASURE, DON'T GUESS", RETRACTED note (owner 2026-11-10).
