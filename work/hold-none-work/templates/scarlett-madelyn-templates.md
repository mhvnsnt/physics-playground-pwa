# Animation key/part templates — Scarlett & Madelyn (ORIGINAL)

These templates are **original patterns written for this job**. They are not copies of
any game animation, not transcriptions of the CMU clip, and not Mixamo files.
They give Jay timing, key poses, joint chains, and loop structure to build on top
of — pose these keys on the rig, set the interpolation noted, and the motion
reads. All angles below are plain, round, invented values (a starting sketch,
not measured data). Frames are at **24 fps** unless noted.

## How to use a template

1. Pick the character's chain list (below) — pose only the bones listed.
2. Set the keyframes at the listed frames, in the listed order.
3. Use **Bezier** interpolation for loops (smooth in/out) and **Linear** for the
   fast strike frames of the jab, then Bezier back to guard.
4. Loop structure: for loops, the last key is a copy of the first key
   (same pose) so playback wraps without a pop. The `loop` field in the JSON
   gives the exact wrap frames.
5. Root/hips: keep the hips at the same height through the whole template
   except where a dip is listed — do not slide the character across the floor.
   These templates are in-place (no root travel).

## Joint chains (pose these bones, and only these, for each template)

Scarlett (Rigify-style deform bones, from the phone GLB):
- hips: `hips`
- spine: `DEF-spine`, `DEF-spine.003`, `DEF-spine.006`
- neck/head: `neck`, `head`
- arm L: `DEF-shoulder.L`, `DEF-upper_arm.L`, `DEF-forearm.L`, `DEF-hand.L`
- arm R: same with `.R`
- leg L: `DEF-thigh.L`, `DEF-shin.L`, `DEF-foot.L`
- leg R: same with `.R`
- jiggle chains (secondary, follow the main motion, do not key by hand unless
  the template says so): `DEF-breast.L/R`, `Butt_L/R`, `DEF-tail` chain.

Madelyn (weighted deform bones, from the phone GLB):
- hips: `root.x`
- spine: `spine_01.x`, `spine_03.x`, `spine_05.x`
- neck/head: `neck.x`, `J_Bip_C_Head`
- arm L: `shoulder.l`, `arm.l`, `arm_stretch.l`, `forearm.l`, `forearm_stretch.l`, `hand.l`
- arm R: same with `.r`
- leg L: `thigh.l`, `thigh_stretch.l`, `leg.l`, `leg_stretch.l`, `foot.l`
- leg R: same with `.r`
- jiggle chains (secondary): `LeftBreast1` / `RightBreast1`, `LeftButtock` /
  `RightButtock`, `TailBase`, hair chains.

## Template 1 — Idle breath sway (loop, 72 frames, 3 seconds)

A calm standing loop. The whole trick is small: breath in the chest, weight
shifting side to side, arms hanging loose.

| Frame | Pose (original sketch) |
|------|------------------------|
| 1 | Stand straight, arms relaxed at sides, chin level. This is the loop home pose. |
| 18 | Breath in: chest up a touch, shoulders back a touch, hips shift slightly to the left foot. |
| 36 | Breath out, settle back through the home pose toward the other side. |
| 54 | Breath in again: chest up a touch, hips shift slightly to the right foot. |
| 72 | Copy of frame 1 exactly — loop wraps here. |

- Loop: frames 1–72, wrap 72 → 1.
- Interpolation: Bezier everywhere.
- Jiggle: breast/butt chains follow the chest/hips motion passively; do not key them.

## Template 2 — Boxing bounce loop (loop, 48 frames, 2 seconds)

A light guard bounce. Feet stay planted; the bounce comes from the knees, not
from jumping. This is the base layer a jab or cross plays on top of.

| Frame | Pose (original sketch) |
|------|------------------------|
| 1 | Guard: lead foot forward, rear foot back, knees soft, both fists up at chin height, elbows tucked. Home pose. |
| 12 | Down-beat: knees bend a little more, hips drop a touch, fists stay at chin height. |
| 24 | Up-beat: knees straighten back to guard, hips rise back to home height, chest opens a touch. |
| 36 | Down-beat again (same as frame 12). |
| 48 | Copy of frame 1 exactly — loop wraps here. |

- Loop: frames 1–48, wrap 48 → 1.
- Interpolation: Bezier; keep the bounce even (12 frames down, 12 up).
- Hands: fists stay closed and at chin height the whole loop — the bounce must
  not make the guard drop.
- To build on top: play a jab (Template 3) starting on any down-beat frame,
  then return to this bounce.

## Template 3 — Jab (one-shot, 12 frames, 0.5 seconds)

One straight lead punch from guard, then back to guard. Not a loop — it starts
and ends in the Template 2 guard pose.

| Frame | Pose (original sketch) |
|------|------------------------|
| 1 | Guard (same as Template 2 frame 1). |
| 3 | Wind-up: lead fist pulls back a touch, rear shoulder turns a touch toward the lead side, weight stays on the rear foot. |
| 6 | Strike: lead arm snaps straight forward at shoulder height, fist turns palm-down, rear arm stays guarding the chin, hips twist a touch toward the punch. |
| 9 | Recover: lead arm bends back halfway, hips untwist. |
| 12 | Guard again (same as frame 1). |

- Loop: none (one-shot). Chain it after any Template 2 down-beat.
- Interpolation: Linear from frame 3 → 6 (fast strike), Bezier 6 → 12 (soft return).
- Feet: do not move the feet during the jab — the power reads from the hip
  twist, not from stepping.

## What these templates are NOT

- Not the CMU135_04_boxing clip in the phone GLBs (that clip is real mocap,
  retargeted — see the profiles for its labelling).
- Not game moves, not Steam files, not Mixamo files.
- Not measured from any other artist's animation. If a template pose happens
  to look like a common boxing pose, that is because boxing guard/jab/bounce
  are generic human motions, described here in original words and numbers.
