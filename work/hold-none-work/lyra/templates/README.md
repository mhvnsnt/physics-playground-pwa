# Templates — systems, mechanics, and animation keys to build on top of

**This is the point of this folder, in plain words:** Jay does not need
another list of full game files to chase. He needs small, working starting
points he can build on himself — a menu that already has the right screens
in the right order, a HUD with the right slots, a settings page with the
right groups, and animations described as keys and body parts, with timing
and loop rules, so a new move can be made by changing a few keys.

**What is in here (all original, Lyra-pattern only — no Lyra file copied):**
- `menu-structure.json` — the screen tree: which screens exist, which
  screen each button goes to, what the back button does.
- `hud-layout.json` — the HUD as slots: top-left, top-center, top-right,
  bottom-left, bottom-center, bottom-right, and what goes in each slot
  per mode. Fill a slot, do not redesign the HUD each time.
- `settings-structure.json` — settings as groups (video, sound, controls,
  comfort), each setting with its type, default, and where it is saved.
- `animation-idle.json`, `animation-walk.json`, `animation-wave.json`,
  `animation-dance.json`, `animation-fight-attack.json` — animation
  templates in keys and parts (see below).
- `animation-how-to-build.md` — how to turn a template into a real clip
  in Blender / Unreal, one body part at a time, and how to check the loop.

**How to read an animation template (so you can build on it):**
- A template is a list of **keys**: a time (in seconds) + a pose for a
  body part at that time. Between keys, the software fills in the movement.
  Fewer keys = smoother and easier to change; more keys = more control.
- A **joint chain** is the order a body part follows: hips move first,
  then spine, then chest, then head. Arms hang from the chest; legs hang
  from the hips. If you move the hips, the whole body follows — that is
  why hips are always keyed first.
- **Loop structure** is the rule that makes an animation repeat without
  a jump: the last key must match the first key (same pose, same timing
  position). If the last key does not match the first, you will see a
  snap every time it loops. Fix the last key, do not hide the snap.
- **Timing** is given in seconds at 30 frames per second (30 fps), so
  0.5 s = frame 15, 1.0 s = frame 30. If your project uses 60 fps, double
  the frame numbers — the seconds stay the same.
- **Build in parts, in this order:** 1. hips / root (where the body is,
  how high it bobs) 2. legs + feet (where the feet land) 3. spine / chest
  (how tall, how much lean) 4. arms + hands 5. head (where the eyes look).
  Test after each part. Do not key everything at once and then hunt for
  what looks wrong.
- **Slight animations count:** a template with only 3–5 keys is a real
  starting point. A breathing idle (chest up a little, chest down a little)
  is enough to build a full idle on top of. Do not wait for a "complete"
  file before starting.

**What these templates are NOT:**
- They are not motion-capture files, not Mixamo downloads, and not clips
  from any commercial game. They are short, written descriptions of poses
  and timing, in our own words, for a generic humanoid rig.
- They are not tied to one character's skeleton. The joint names use a
  generic chain (hips, spine, chest, neck, head, upper arm, forearm, hand,
  thigh, shin, foot). Map those names to your rig's real bone names when
  you retarget — do not rename your rig to match this file.
- They do not include any explicit / sexual detail. Poses here are neutral
  (stand, walk, wave, dance bounce, punch). Anything adult-specific is
  Jay's own later work on his own private models, not part of this template.
