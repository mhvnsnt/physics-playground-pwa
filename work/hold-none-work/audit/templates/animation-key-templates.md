# Animation key templates — plain-words guide

Read this with `animation-key-templates.json`. Every number in the JSON is a starting point.
Change it. That is the point.

## The body, in parts

Think of the body as chains, not as one lump:

- **Core chain**: hips → spine → chest → neck → head. This carries weight, lean, and breath.
- **Arm chain (left and right)**: chest → shoulder → elbow → wrist. This carries reach,
  punch, wave, and hold.
- **Leg chain (left and right)**: hips → thigh → knee → ankle. This carries steps, crouch,
  and stance.
- **Jiggle parts (not bones, but soft parts that lag behind)**: chest, belly, hips.
  They do not need a bone pose. They need a spring: stiffness, damping, delay.

If a model does not have one of these joints, skip that joint in the template. The rest
of the clip still works.

## The 6 templates

### 1. idle-breath — loop, 2.4 seconds

- Feel: standing, breathing, alive but still.
- Keys: 0.00 rest → 0.50 chest rises a little, shoulders rise 2 degrees → 1.00 back to rest.
  The JSON writes this as 0, 0.5, 1.0 so it loops cleanly (start = end).
- Build on it: add a head tilt, a weight shift from one foot to the other, a hand on a hip.
  Keep the breath slow or it looks nervous.

### 2. walk — loop, 1.0 seconds (2 steps)

- Feel: normal walk, not a run, not a strut.
- Keys: 0.00 left foot forward, right foot back → 0.50 right foot forward, left foot back
  → 1.00 back to left foot forward (same as 0.00, so it loops).
- Joint work: thigh swings about 20 degrees forward/back, knee bends when the leg passes,
  hips sway side to side a few degrees, arms swing opposite to the legs, chest stays level.
- Build on it: change step length (thigh angle), change bounce (hips up/down), add a
  hip sway for a confident walk, or a slouch for a tired walk.

### 3. jab — one-shot, 0.5 seconds, returns to idle

- Feel: quick punch, snap back.
- Parts in order: **startup** (0.00–0.20, arm pulls back a little, body turns),
  **active** (0.20–0.30, arm snaps straight, shoulder drives forward),
  **recover** (0.30–1.00, arm comes back, body settles).
- That startup/active/recover split is the template for EVERY strike. Change the arm,
  the angle, or the timing, and you have a new move (cross, hook, kick, slap).
- Build on it: make the recover slower for a heavy hit, faster for a jab, add a hip turn
  for power, add a jiggle impulse on the active key (see jiggle template).

### 4. hip-sway — loop, 1.6 seconds (dance / sway)

- Feel: relaxed sway, weight moving side to side.
- Keys: hips left → centre → hips right → centre, with chest following a beat behind
  and arms loose. Knees stay soft (slightly bent the whole time).
- Build on it: speed it up for dance, slow it down for a sway, add a head nod on each
  beat, add a hand snap on the side keys.

### 5. bounce-jiggle-test — loop, 1.2 seconds

- Feel: a test, not a dance. The body bounces gently up and down so Jay can tune jiggle.
- Keys: hips down (crouch a little) → hips up (rise) → back down. Jiggle parts lag
  behind: when hips go up fast, chest/belly/hips jiggle parts are still going down,
  then they spring back.
- Tune it with three numbers per jiggle part: stiffness (higher = snappier),
  damping (higher = settles faster, less wobble), delay (higher = lags more).
  Start with the JSON numbers, then change one number at a time and watch.
- Build on it: this is the tuning clip for every model. Run it on a new model first,
  before any dance or walk, and set that model's jiggle numbers here.

### 6. sit-to-stand — one-shot, 1.2 seconds

- Feel: sit down, pause, stand up. A life-sim building block.
- Keys: stand → crouch (thighs bend, hips drop, back stays straight) → sit (pause)
  → rise → stand. The pause in the middle is a key too — a held pose is still a key.
- Build on it: this is how chairs, beds, and benches work in life-sim. Any "use furniture"
  action is sit-to-stand with a different seat height and a different pause length.

## Loop rules (so clips do not jump)

1. Loop clips start and end on the same pose. Check the first and last key — they match.
2. One-shot clips do not need to match. They play once, then the app returns to idle.
3. If Jay adds a key in the middle, the loop still works as long as first = last.
4. If Jay changes the clip length in seconds, the 0-to-1 key times stay the same.
   Only the speed changes.

## From keys to a real model (the wiring steps)

1. Pick a template clip from the JSON.
2. Map its joint names to the model's real bone names (hips → model's hip bone, and so on).
3. Play it on the model at slow speed first. Fix any joint that bends the wrong way.
4. Set jiggle numbers with the bounce-jiggle-test clip.
5. Save the tuned numbers back into a copy of the JSON for that model. Do not overwrite
   the template — copy it, then tune the copy.
