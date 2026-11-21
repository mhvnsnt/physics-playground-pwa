# Somnia humanoid roll — study

## What this is

A study of a humanoid robot rolling over on the floor — stomach to back
(prone to supine). The robot is Somnia Robotics' humanoid, shown in two
versions of the same roll: a white mesh human-shaped exterior (female form)
and the exposed mechanical skeleton, often split-screen.

The video frames the roll as step 2 of a 4-step fall recovery:
Fall → **Rotate** → Position limbs → Stand up. Only the rotation is shown
here — no stand-up, no different surfaces, no unassisted run.

**Source video:** Facebook reel 1165662746147182, posted 2026-11-20 by
Techniahqrobot Ghainon. The video itself lives on the release, not in this
repo:

- [somnia-roll-1165662746147182.mp4 on release somnia-roll-study-20261121](https://github.com/mhvnsnt/physics-playground-pwa/releases/tag/somnia-roll-study-20261121)
- Video: 716×1274, 30 fps, 2671 frames, 89.05 s, 10,401,948 B
- sha256 `80c50505ff2645f611f50e5932fd352cd128bcffbdaf76ceec4dda7980e54626`

## The roll, measured

Two live rolls timed at full rate. Both take about **2 seconds** for the
full 180° turn — roughly 90–95° per second on average, with a much faster
peak (motion-blur frames).

- **Skeleton roll (9–15 s):** setup 9.0–12.0 s (arm sweep, leg lift, leg
  swings over and plants); power stroke 12.0–12.2 s (one leg swings up
  vertical and plants as a push-off lever); main rotation 12.2–14.0 s
  (torso twists ~90° onto its side, arm plants, body rolls); settle
  14.0–15.0 s (supine, limbs reposition). Main 180° rotation ≈ 2.0 s.
- **Shell roll (18.5–21.5 s):** fastest motion ~18.6 s; side-lying ~19.0 s;
  supine ~20.5 s; settled ~21.2 s. Main rotation ≈ 1.9–2.2 s.
- **Inset roll #1 (3.5–6.5 s):** same move in a small window, ≈ 2 s,
  consistent with the live timings.

## How the roll works

- **It is segmented, not a log-roll.** Limb swing starts it (arm sweep
  across, then a leg swings over) → torso twists → hips rotate last.
  Shoulders lead hips by ~0.3–0.5 s; the waist carries a visible twist
  through the whole rotation. The roll is a wave travelling head → hips,
  not a rigid body rotating.
- **The leg swing is the power stroke.** One leg lifts high, swings over
  the body line, and plants vertical as a push-off lever.
- **Ground contact is continuous and multi-point.** The contact patch rolls
  along the body: hand → forearm → shoulder → ribcage → hip → thigh → knee.
  The body is never airborne and never pivots on a single point.
- **The shell deforms at contact.** The mesh exterior compresses and
  wrinkles on the contact side (buttock/thigh flatten against the mat);
  the breast forms shift with gravity as the torso rotates. The shell is a
  soft layer over a rigid skeleton — it does NOT drive the motion, it
  RESISTS it. The narration names the cost: thickness / flexibility /
  resistance → joint mobility + energy consumption.

## The 5 gaps vs our models — honest score 0/5

Our closest existing pieces (the waddle's pelvis sway/roll, XPBD cleft
physics, the universal contact law, SquishyFX/FSMP jiggle) are all
standing or in-air — none of them touch a floor. Against the five things
this roll's bar requires, we are at **0/5 as systems**:

1. **Floor as a collider.** No clip of ours has ever had the body touch
   the floor — no ground-contact system exists. The roll needs continuous
   multi-point contact with a contact polygon that moves along the body.
   Gap: whole system, not an increment.
2. **Shoulder-leads-hips twist sequencing.** Our mocap retargets (LAFAN1)
   are upright locomotion; no rolling motion, no waist-twist wave. The
   roll's timing signature is shoulders ~0.3–0.5 s ahead of hips.
3. **Contact-driven shell deformation.** Our soft-body deforms in air
   (jiggle, hook stretch). It has never wrinkled or compressed against an
   external surface. The Somnia shell wrinkling at the buttock/thigh
   contact is the exact phenomenon our SquishyFX would need to produce —
   against a floor, not in free space.
4. **Joint torque through a roll.** We have no torque model; the skeleton's
   planted-leg lever + leg-swing power stroke is the mechanism our rigs
   would need to express.
5. **Shell-as-resistance.** Our models treat the exterior as the visual
   layer; here the exterior is a physical load (thickness / flexibility /
   resistance → mobility + energy). That is a modelling distinction, not
   just a visual one.

The bar is: **body rolls on the floor and the floor pushes back visibly.**
We have not attempted that motion once. The waddle proves we can do pelvis
roll and glute deformation in the air; nothing proves floor contact,
rolling, or contact wrinkling.

## Honesty flags (what the video does NOT establish)

- Autonomous vs pre-programmed: NOT established — the narrator asks it
  outright ("Autonomous? / Pre-programmed?" badges at 76–81 s).
- Full recovery: NOT shown. No stand-up, no different surfaces, no
  unassisted run.
- Single flat mat only. No friction variation, no slope, no obstacle.

So the demonstrated bar is a repeatable prone → supine rotation on a flat
mat with full ground contact — not autonomous fall recovery anywhere.

## Files in this folder

- `STUDY.md` — the full study (timings, mechanics frame by frame, gaps,
  key frames).
- `CHECKPOINT.md` — the study work log (watch pass, segment map).
- `contact_s1.png` … `contact_s6.png` — contact-sequence sheets
  (1440×2135 each).
- `dense_shell.png` — dense shell-roll frames.
- `dense_skel_a.png`, `dense_skel_b.png` — dense skeleton-roll frames
  (incl. the leg-swing power stroke).
- `README.md` — this file.

The source video is NOT in this folder — it lives on
[release somnia-roll-study-20261121](https://github.com/mhvnsnt/physics-playground-pwa/releases/tag/somnia-roll-study-20261121).
