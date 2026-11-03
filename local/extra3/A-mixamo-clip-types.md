# Extra-3 A — Mixamo animation clip TYPES needed for Physique Lab

Plain version: this is a shopping list of *kinds* of movement, not files.
No Mixamo clip was downloaded in this task. Nothing was bought.
When the user is ready to get clips, they search Mixamo by these types,
sign in with their own Adobe ID if Mixamo asks for it, and download one
clip at a time. That sign-in step belongs to the user — it was not done,
bypassed, or tested here.

## The 21 bone jobs every clip maps to

Source: `~/workspace/physique-lab-universal-skeleton.json`
(`standard_jobs`, 21 jobs) and
`~/workspace/pullin-1to6/wh-canonical-map.json`
(WH-Canonical-22, Mixamo 49-joint map).

| # | Physique Lab job | Mixamo bone (no `mixamorig:` prefix) | WH canonical name |
|---|------------------|--------------------------------------|-------------------|
| 1 | hips | Hips | Hips |
| 2 | spine | Spine | Spine |
| 3 | chest | Spine2 | Chest |
| 4 | neck | Neck | Neck |
| 5 | head | Head | Head |
| 6 | shoulder_L | LeftShoulder | LeftShoulder |
| 7 | upperArm_L | LeftArm | LeftArm |
| 8 | lowerArm_L | LeftForeArm | LeftForeArm |
| 9 | hand_L | LeftHand | LeftHand |
| 10 | shoulder_R | RightShoulder | RightShoulder |
| 11 | upperArm_R | RightArm | RightArm |
| 12 | lowerArm_R | RightForeArm | RightForeArm |
| 13 | hand_R | RightHand | RightHand |
| 14 | upperLeg_L | LeftUpLeg | LeftUpLeg |
| 15 | lowerLeg_L | LeftLeg | LeftLeg |
| 16 | foot_L | LeftFoot | LeftFoot |
| 17 | toes_L | LeftToeBase | LeftToeBase |
| 18 | upperLeg_R | RightUpLeg | RightUpLeg |
| 19 | lowerLeg_R | RightLeg | RightLeg |
| 20 | foot_R | RightFoot | RightFoot |
| 21 | toes_R | RightToeBase | RightToeBase |

Notes that change retargeting, copied from the source maps — not guessed:

- Mixamo also has `Spine1`. It maps to `Spine`, same as `Spine`.
  Do not create two spine jobs. `Spine` + `Spine1` -> `spine`,
  `Spine2` -> `chest`. That is the only spine split.
- Mixamo finger bones are NOT in the 21 jobs. They follow their Hand
  job (`wh-canonical-map.json`: "Finger bones follow their Hand").
  A waving or talking clip still works — the hand moves, fingers just
  ride along. Do not invent finger jobs to hold finger data.
- `Root` exists in WH-Canonical-22 but is NOT one of the 21 jobs.
  Root motion (the hips travelling across the floor) is handled at
  import: either bake it into `hips` or strip it for in-place loops.
  Decide per clip (see checklist, step 5) and write the choice down.
- Required for a rig check (from `wh-canonical-map.json`):
  Hips, Chest, Head, Left/Right Arm, ForeArm, Hand, UpLeg, Leg, Foot.
  Spine, Neck, ToeBase are optional — a clip missing only those can
  still pass, with those jobs held at rest.
- Rest-pose warning (from the same map): Mixamo rests in a T-pose with
  non-identity joint orientations, while canonical clips are authored
  in world axes. Retarget must convert world-space deltas, not copy
  local rotations bone-for-bone. Copying local rotations is the most
  common way to get twisted arms and backwards knees.

## Clip TYPES — starter pack

Types, not filenames. Mixamo renames and reorganises its library, so
this list names the movement to search for, not a file to fetch.
Priority: P0 = the life-sim day cannot run without it. P1 = social /
dance, the reason Extra-3 exists. P2 = fills out work and play.

### P0 — everyday life-sim loop (get these first)

| Type | What it must show | Primary jobs (of the 21) | Secondary / notes |
|------|-------------------|--------------------------|-------------------|
| Idle standing | Standing, breathing, small weight shifts, loops cleanly | hips, spine, chest, head, upperLeg_L/R, lowerLeg_L/R, foot_L/R | arms hang, hands relaxed; loop point must not pop |
| Idle sitting | Sitting, breathing, small shifts | hips, spine, chest, upperLeg_L/R, lowerLeg_L/R, foot_L/R | needs a chair-height match; see Smart Object chair in B |
| Walk | Normal walk, arms swinging, loops cleanly | hips, upperLeg_L/R, lowerLeg_L/R, foot_L/R, toes_L/R, spine, chest, upperArm_L/R, lowerArm_L/R | foot contact matters most; sliding feet fail the check |
| Walk to sit / sit down | Standing -> sitting transition | hips, upperLeg_L/R, lowerLeg_L/R, spine, chest | transition, not a loop; pair with Idle sitting |
| Stand up | Sitting -> standing transition | hips, upperLeg_L/R, lowerLeg_L/R, spine, chest | pair with Walk to sit |
| Sit and talk | Sitting, gesturing while talking | head, neck, chest, upperArm_L/R, lowerArm_L/R, hand_L/R | upper body does the work; legs mostly still |
| Standing talk / gesture talk | Talking with hand gestures | head, neck, chest, upperArm_L/R, lowerArm_L/R, hand_L/R, spine | pair with Yarn dialogue in B; gestures must not fight lip/face work in C |
| Eat (sitting) | Eating at a table, hand to mouth, loops | upperArm_L/R, lowerArm_L/R, hand_L/R, head, neck, chest, spine | hand-to-mouth path is the check; prop (food/utensil) is separate, not in the clip |
| Sleep / lie down | Lying still, breathing, getting up | hips, spine, chest, head, upperLeg_L/R, lowerLeg_L/R | long, slow loop; check the body does not sink through the bed |
| Sleep idle (lying) | Lying breathing loop | spine, chest, head, hips | very small motion; do not amplify it in retarget |

### P1 — social and dance (the Extra-3 showcase)

| Type | What it must show | Primary jobs | Secondary / notes |
|------|-------------------|--------------|-------------------|
| Wave hello | One-arm wave, friendly | shoulder_R (or L), upperArm_R, lowerArm_R, hand_R, head, chest | single-arm clips must leave the other arm at rest, not frozen mid-pose |
| Hug | Two-person hug approach + hold (see note) | upperArm_L/R, lowerArm_L/R, hand_L/R, chest, spine, hips, head | see two-person note below; single-character hug-in-place is the fallback |
| Dance — simple / social | Easy social dance, loops | hips, spine, chest, upperLeg_L/R, lowerLeg_L/R, foot_L/R, upperArm_L/R, lowerArm_L/R | start with ONE simple dance; fast or floor-work dances are P2, not first |
| Dance — idle groove | Small dance-in-place groove | hips, chest, head, upperArm_L/R, lowerArm_L/R | low feet risk, good first dance test |
| Laugh | Laughing standing | chest, spine, head, neck | chest/head do the work; keep hips/legs still |
| Nod / shake head yes-no | Yes nod, no shake | head, neck | tiny clips; test face + head together with C |
| Point | Pointing at something | shoulder_R/L, upperArm, lowerArm, hand, head, chest | head must look where the hand points |

### P2 — work, play, and variety (after P0 + P1 work)

| Type | What it must show | Primary jobs | Secondary / notes |
|------|-------------------|--------------|-------------------|
| Work — typing / desk | Sitting, typing | upperArm_L/R, lowerArm_L/R, hand_L/R, head, neck, chest, spine | hands move most; chair match as for sitting |
| Work — carrying | Walking while carrying (arms held) | hips, upperLeg_L/R, lowerLeg_L/R, foot_L/R, upperArm_L/R, lowerArm_L/R, hand_L/R | arms are held, not swinging — different from plain Walk |
| Work — sweeping / cleaning | Standing cleaning motion | spine, chest, upperArm_L/R, lowerArm_L/R, hips | repetitive loop; check lower back does not over-bend |
| Play — jump / happy jump | Small jump in place | hips, upperLeg_L/R, lowerLeg_L/R, foot_L/R, toes_L/R | landing matters; check feet land flat |
| Play — clap | Clapping | upperArm_L/R, lowerArm_L/R, hand_L/R, chest | hands must meet; retarget scale errors show up here first |
| Greet — bow | Small bow | spine, chest, head, neck, hips | slow and small; good head/chest test |
| Sit on floor / cross-legged | Sitting on the floor | hips, upperLeg_L/R, lowerLeg_L/R, foot_L/R, spine | legs fold differently from chair sitting — do not reuse chair clips |
| Stand to walk start / walk stop | Starting and stopping a walk | hips, upperLeg_L/R, lowerLeg_L/R, foot_L/R, spine | transitions stop walk loops from popping at the ends |
| Stretch | Morning stretch, arms up | shoulder_L/R, upperArm_L/R, lowerArm_L/R, spine, chest, head | pairs with the morning schedule block in clock-needs |
| Yawn / tired idle | Tired standing idle | head, neck, chest, spine, upperArm_L/R | pairs with low-energy needs in B; keep it subtle |

Count: 10 P0 + 7 P1 + 10 P2 = 27 types. That is a starter pack, not
a promise that 27 clips are enough for every scene. Add more only
after P0 plays cleanly on one model.

### Two-person note (hug, and any future pair clip)

Mixamo clips are single-character. A hug needs either (a) two
characters playing mirrored single-character hug clips timed together,
or (b) one character playing a hug-in-place clip while the other
stands in the hold pose. Do not claim a Mixamo clip by itself is a
two-person hug. The timing/sync step is real work and is NOT done in
this skeleton task — it is listed here so it is not forgotten.

### What is NOT in this list, on purpose

- No paid clips, no paid packs, no marketplace assets.
- No finger / face motion capture clips — fingers follow Hand (above),
  face comes from MediaPipe in C, not from a Mixamo clip.
- No weapon, fight, or stunt clips — outside the life-sim / social /
  dance scope of Extra-3. (Fighting lives elsewhere in Physique Lab.)
- No clips that need a prop baked into the skeleton (for example a
  clip with a chair or a guitar as a bone). Props are separate objects
  in the scene; a clip that bakes a prop in will break retargeting.

## Retarget checklist (per clip, in order)

Work through this for every clip before it is called "wired up".
Ticking a box without the check does not count.

1. **Source recorded.** Clip type (from the table above), Mixamo
   search term used, date fetched, and the Adobe ID sign-in used
   (user's own account). No clip is fetched by a script here.
2. **Prefix stripped.** Remove any `mixamorig:` prefix before lookup.
   A bone that still has the prefix will silently miss its job.
3. **Spine split.** `Spine` + `Spine1` -> `spine` job, `Spine2` ->
   `chest` job. Never two spine jobs, never Spine2 dropped.
4. **Rest-pose conversion.** Convert world-space deltas from the
   Mixamo T-pose rest to the canonical rest (T-pose, metres, facing
   forward, transforms applied — see the universal skeleton pipeline).
   Check: arms at rest point sideways-down, not twisted; knees bend
   forward, not backwards, on a test frame.
5. **Root motion decision, written down.** In-place loop (strip hips
   travel, keep hips bob) or travelling clip (keep hips travel).
   Walk needs one of each eventually; dance and idle are in-place.
6. **Scale and units.** Metres, Y-up. A clip imported in centimetres
   or Z-up will look right in one viewer and broken in the next —
   check in two places (Blender + web lab, or Blender + Unreal).
7. **Required-bone check.** All required jobs present (see list above).
   Missing Spine/Neck/ToeBase only: hold at rest and note it. Missing
   anything else: clip FAILS, do not ship it with a silent gap.
8. **Foot and floor check.** Feet touch the floor in Walk, Idle, and
   Dance; no sliding feet in Walk; no sinking in Sit and Sleep.
   Watch the whole clip, not just the first second.
9. **Loop check (loops only).** Last frame flows into first frame with
   no pop in hips, feet, or hands. Trim or crossfade, then re-check.
10. **Jiggle separation check.** The clip moves the 21 bone jobs ONLY.
    Jiggle chains (breast, butt, thigh, belly, hair — see C) are driven
    by physics afterwards, never baked into the clip. A clip with
    jiggle baked in will double up with the physics and look wrong.
11. **Phone check.** Play the retargeted clip on the phone-size model
    (lighter mesh, 1K textures per the universal pipeline). If it only
    works on the full-size model, it is not done.
12. **Log it.** Clip type, jobs that moved, root-motion choice, and
    pass/fail per check above, in the model's log — not from memory.

## Machine-readable companion

`A-mixamo-map.json` in this same folder carries the same 21-job map
plus, per clip type, its priority and primary jobs, so a later script
can check a clip against this list without re-reading this document.

## Limits — what this file does NOT claim

- No clip was downloaded, retargeted, or played on a model here.
  Retargeting is checklist + mapping only, until a real clip and a
  real model meet in Blender/Unreal.
- No Mixamo page, price, licence text, or download button was verified
  in this task. Mixamo's own terms at download time govern each clip;
  read them when downloading. Do not assume a clip's licence from
  this list.
- Mixamo sign-in (Adobe ID) is the user's step. If Mixamo asks for it,
  the user signs in; no credential was collected, stored, or used here.
