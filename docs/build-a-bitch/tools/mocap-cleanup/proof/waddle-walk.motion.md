# Motion description — adri-waddle-walk (body solve `anim2.json`)
Source: Facebook reel 2430215264052490 ("How I be walking around the gym
on leg day", squishyymama) · Performer: Adri (source performer in reel) ·
Length: 188 frames @ 29.97 fps (~6.3 s)
Description basis: `REEL-STUDY.md` frame-by-frame viewing study in the
source workspace — written from the video, not from this solve.

## One-line summary
A proud, playful gym waddle: she walks a slow turning arc toward and
past the camera holding a front double-biceps flex, hips swaying and
bouncing on a steady beat, then points at the camera with her left arm
while the rhythm keeps running.

## Phases (frame ranges, in order)
| Frames | Facing | What the body is doing |
|---|---|---|
| f0–40 | profile (her left side to camera) | Entry. Standing weight shifts, arms already flexed up. Small steps L f17–29, R f4–11. |
| f41–82 | front — the measurement window | Full frontal waddle: sway/roll/bounce at their peaks, double-biceps flex held, feet shuffling (L lift f36–47, R lifts f54–64, f70–87). |
| f83–116 | profile (turning out) | Rotation continues on the same ~0.94 Hz weight-shift rhythm; arms still flexed; steps L f107–115, R f109–116. |
| f117–171 | profile/back-¾ — point regime | Left arm extends toward camera, up over her shoulder; right hand drops to her lower back. Rhythm still running underneath (steps L f123–141, R f142–148, f162–179). |
| f172–187 | profile, recovering | Point releases, both wrists come forward again, turn settles. |

## Contacts & weight
- Foot plants: long shuffling plants, short lifts (ranges above) — this
  is a waddle, not a stride; planted feet should read ~stationary.
- Weight rhythm: ~0.94 Hz weight shift; frontal bounce p5–p95 ≈ 0.039 m,
  pelvis roll ≈ 10.0° p5–p95 in the front window. These amplitudes are
  the performance — cleanup must not flatten them.

## Arms & hands
- Flex hold (f0–~110): elbows L ≈ 79°, R ≈ 81° mean — a real front
  double-biceps flex, NOT static: elbows breathe ±20° with the sway.
- Transient ~f90: left elbow dips to ~38° (hand pulled toward
  face/chest) — a real beat, keep it.
- Point (f117–171): L wrist +0.25 m toward camera, above shoulder
  height; R wrist −0.28 m behind the shoulder line at her lower back.
  Elbows read ~103–116° (extended, not locked).

## Head & facing
- Total facing sweep −182° (she overturns ~32° past back-¾ around
  f150–165 and comes back). Head rides the turn; no independent head
  action — head jitter in the track is tracker noise, not performance.

## Emphasis & style words
Proud, playful, heavy-footed, deliberate waddle, gym-flex bravado,
confident eye contact in the front window.

## Known tracker trouble (after first track)
- Right elbow during the point: visibility only 0.45 — the point's exact
  right-elbow angle is the track's weakest number.
- Left wrist visibility collapses in stretches (vis ≈ 0.02 in the
  solve's worst frames) — arm direction vectors there are guesses.
- Feet shuffle at low height — ankle height/plant calls are noise-prone;
  exactly what the foot-lock + skate metric exist to check.

## Correction log
- 2026-11-09 cleanup proof pass: gap repair (visibility-gated) →
  One Euro → foot lock. Metrics in `out/metrics_before_after.json`,
  verdicts in `PROOF.md`. Amplitude guard: frontal bounce and sway
  ranges checked before/after — the waddle must survive its own cleanup.
