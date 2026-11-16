# How to build a real clip from a template (Blender / Unreal, in plain words)

**Start here, not with a download.** Pick one template file, for example
`animation-walk.json`. You will build it in keys and parts, test it, and
only then move to the next move.

## Step 1 — Set up (once per character)
1. Open the character's rig in Blender (or the retargeted skeleton in Unreal).
2. Map the template's generic joint names to your rig's real bone names:
   hips = your root / pelvis bone, spine = your spine bones, chest = your
   chest bone, and so on. Write that map down once per character — do not
   rename the rig to match the template.
3. Set the timeline to 30 fps, so the template's seconds match frames:
   0.25 s = frame 7–8, 0.5 s = frame 15, 1.0 s = frame 30, 2.0 s = frame 60.
   If your project is 60 fps, double the frame numbers; the seconds do not change.

## Step 2 — Key in parts, in this order (test after each part)
1. **Hips / root first.** Key only the hips at each template time. Play it.
   The body should move to the right places and bob at the right times,
   even though the limbs are still stiff. If the hips are wrong, nothing
   else will fix it — fix hips now.
2. **Legs + feet.** Key thighs, shins and feet at the same times. Play it.
   Feet should land where the template says (heel on a step, toe on a
   push-off, flat on a bounce bottom). A foot that slides on the floor
   means a foot key is missing — add a key where the foot plants, do not
   smooth it away.
3. **Spine + chest.** Key spine and chest. Play it. The body should stay
   tall (walk, idle) or twist as a whole (punch) — not bend at one bone.
4. **Arms + hands.** Key upper arms, forearms and hands. Play it. Arms
   swing opposite to legs in a walk, stay guarding in a fight stance, and
   tip side to side in a wave. If an arm looks stiff, add one in-between
   key — not ten.
5. **Head last.** Key neck and head. Play it. Head looks forward in walk
   and idle, at the target in a fight, and at the person waved to in a wave.
   Head bob should be *less* than hips bob, or the whole clip looks shaky.

## Step 3 — Check the loop (the rule that matters most)
- For a loop template (idle, walk, dance): copy the first key to the last
  key, exactly — same pose, same hips height, same foot positions. Play
  it on loop. If you see a snap, the last key does not match the first.
  Fix the last key. Do not add a fade to hide the snap.
- For a one-shot template (wave, punch): check it starts and ends in the
  same stance it will return to (idle for wave, guard for punch). Play
  idle -> wave -> idle, and guard -> punch -> guard. If the return jumps,
  the end key is wrong — fix it.

## Step 4 — Move it to Unreal (when the Blender clip looks right)
1. Export the clip from Blender (FBX, same skeleton as the character).
2. In the UE 5.8 Editor (Editor machine only — not this VM), import it
   into the right Game Feature (`PL_Lab` for idle / walk / wave / dance,
   `PL_Fight` for punch / block / dodge).
3. If the skeleton differs from the Blender rig, use the IK Retargeter:
   map the same generic chains (hips, spine, arms, legs) bone by bone,
   test on one character, then roll out to the rest of the roster.
4. Play it on the character in the lab map. Check: loop clean, feet do
   not slide, hands do not pass through the body, head looks the right way.
   Record what passed — with the clip name and the character name, not
   from memory.

## Step 5 — Build on top (this is the point)
A template is a starting point, not a finished move. To make a new move:
- Copy a template file, rename it, change 2–3 keys (not all of them),
  and give it a new name. Example: copy `animation-walk.json`, lower the
  hips, slow the timing to 1.5 s, and you have a tired walk.
- Add a second layer on top of a finished clip (a head look, a weight
  shift, a hand shape) without re-keying the whole body.
- Keep every new template in this folder, with the same shape (name,
  fps, joint chains, keys, loop rule, variation ideas), so the next move
  is as easy to build as the last one was.

## What still needs a real machine
- Blender work itself (this VM has Blender for measurement in earlier work,
  but building and exporting a new clip still needs Jay's Blender session
  or a machine with the character rig open — no clip was exported here).
- Unreal retarget + in-game test (needs the Editor machine, see Path A plan).
- A phone test of the finished clip (needs a real phone, not an emulator only).
No clip, retarget, or phone test is claimed here. The templates are done;
the clips built from them are the next step, and they start from here.
