# 4. Retarget plan — IK Rig + IK Retargeter, and the female locomotion dataset (STAGED)

**Status: STAGED.** No IK Rig, IK Retargeter, or retargeted clip has been
made in this stage. No Blender was started (BLENDER-LOCK is held by the
v151 anus-fix agent). This is the plan the Editor + Blender passes follow.

**Plain words:** retargeting is teaching her body to copy movement that
was made for a different body. GASP's walks were made for the UE
mannequin; our tracked videos are of real women. Both have to be fitted
onto our heroine's body without stretching her out of shape.

## Rule that already exists (do not redo it)

From `~/workspace/lyra-pattern/IK-Retarget-Map.md` + `finish-everything/unreal/ik-retarget-map.json`
(schema `physique-lab.unreal-ik-retarget/1`):

- **One IK Rig + IK Retargeter per SOURCE RIG TYPE, not per model:**
  Rigify, Genesis (Diffeomorphic), Mixamo, VRM 1.0 → Manny/Quinn.
- **Extra chains** (tail, ears, hair, breast, butt, thigh, belly) are NOT
  Manny/Quinn bones — map them by hand per character, never force them
  onto Manny bones.
- No retarget asset has been created in-editor yet. That is still true.

`retarget-map-heroine.json` in this package extends that map with the
three heroines' actual rigs (Adri 727, Kiriko Genesis 246, Pond 224) and
the chain lists to hand-map. It is a STAGED draft — the Editor pass
confirms every chain against the real skeletons.

## Step 1 — GASP mannequin → heroine skeleton (in the Editor)

1. Import the heroine skeletal mesh (from the FBX export of her Blender
   file — see step 2 for which file per model) into the UE project.
2. Create an **IK Rig** for the GASP mannequin skeleton (source) and one
   for the heroine skeleton (target). In each IK Rig, define the IK
   chains: spine, head, left/right arm (shoulder → hand), left/right leg
   (hip → foot), plus pelvis/root. Set the retarget root/pelvis
   correctly — a wrong root is the single most common cause of floating
   or sinking feet.
3. Create an **IK Retargeter** (source mannequin IK Rig → target heroine
   IK Rig). Map chain by chain. For the extra chains (breast, butt,
   hair, thigh, belly), hand-map per character per the rule above, or
   leave them unmapped in this pass and drive them with spring physics
   in stage 4 — never map a breast chain onto a spine bone to "make it
   fit".
4. **Batch-retarget the GASP locomotion set** (walk, run, idle, turn,
   start, stop) onto the heroine skeleton. Watch the results on HER
   body: check hip height, foot contact, arm swing. Fix the IK Rig
   (chain lengths, pelvis offset) — do not fix it by editing the
   retargeted clips one by one.
5. Record per-heroine: retargeter asset name, chain mapping, any chain
   left unmapped and why.

## Step 2 — Our tracked mocap → heroine clips (Blender first, then UE)

Chain (already exists, this stage does not reinvent it):

```
tracked CSVs (pose 33 + face 52 + hands, on disk)
  → Blender bake (scripts/retarget_top15.py, 2D-plane proxy, 30 fps,
    source frame + 1, visibility gate ≥ 0.5)
  → .blend + action per clip (out/v<clip>-<model>.blend + .json)
  → FBX export of the action on the heroine rig
  → UE import → IK Retargeter onto the canonical heroine skeleton
  → Motion Extractor (foot speed/height curves)
  → Pose Search Database (see 03-)
```

**Known limits of the current bake (stated plainly, from
`models-do-top15/STATUS.md` — do not hide them):**

- The 2D-proxy method has **NO yaw/facing channel**: the model faces the
  camera while the source woman turns. The lean split (full side bend +
  half twist) is the only turn hint. A turn clip baked this way is a
  proxy, not a full 3D match — the database must know it, and real
  3D turns (from a future 3D track or hand-made turn set) replace it.
- **Limb axes are per-model and measured, not guessed:** Pond arms 0 /
  legs 2; Kiriko arms 2 / legs 2 (swapped vs Pond); spine lean 2 /
  bend 0. Adri's axes are UNMEASURED — probe them the same way before
  her bakes.
- **Constraint overrides must be muted at bake/render:** Pond IK
  (forearm/shin/foot), Kiriko 258 COPY_TRANSFORMS / STRETCH_TO
  overrides — or the solver cancels the bake and the body stays
  T-posed. Recorded in the bake JSON as `ik_constraints_muted` /
  `override_constraints_muted`.
- **Fingers are NOT keyed** (hands CSVs exist, finger bones are not
  driven). No clip may be described as having fully retargeted fingers.
- **Face axis is per-model:** Pond jaw axis 0 positive opens; Kiriko
  face axis 0 (axis 1 is pure twist). Face keys are a separate pass
  from body retarget and do not go in the locomotion database.

## Step 3 — The cleanup bar (every clip, before it enters the database)

From the research report §1. No clip enters the Pose Search database
until it passes all of these:

1. **Rest-pose align + hip scale first.** Both source and target to
   rest pose; scale the source so leg tops match; adjust the hip bone
   in Edit Mode. This alone removes most foot slip.
2. **Fix in order:** hips/pelvis → feet (lock contact frames, "To
   Floor", foot-roll control) → knees (IK pole) → spine/arms.
3. **Smooth F-curves** in the Graph Editor (`Key → Smooth Keys`,
   Smooth modifier); use Motion Paths to spot jitter/spikes.
4. **Fixes on ADDITIVE NLA layers, never by overwriting the source
   clip.** Stack a correction layer on top so the original performance
   survives and the fix can be dialled 0–100%. Never bake over the
   source action.
5. **Foot-slide check:** scrub the clip with the feet on the ground —
   a planted foot must stay fixed in world space until lift-off. Any
   slide = back to step 2, not into the database.
6. Scrub the WHOLE clip first: "Retargeting will not fix a broken
   source animation."

## Step 4 — Female locomotion dataset plan (what to capture, from what we have)

`female-locomotion-dataset.csv` is the checkable form. The honest
picture first: **the top 15 give us idle / pose / sway / dance / turn
material, NOT a clean walk-cycle set.** No top-15 clip is a straight
walk. That gap is named below, not hidden.

| Need (locomotion set) | Best source in the top 15 | Frames | What it gives | Caveat (from STATUS.md) |
|---|---|---|---|---|
| Idle + weight shift + sway | 301 Adri posing+sway | 523 | Standing sway, hand down thigh, head tilts | Ankles mostly extrapolated — feet hold rest |
| Idle + sway, hands on hair | 070 Adri hip sway | 259 | Hip sway, hands on hair | Ankles 0% — feet hold rest |
| Hip sway / body roll | 386 Kiriko | 451 | Hip sway, body roll, hands on waist/hips | Ankles 0% (lower legs cropped) |
| Hip sway, bedroom | 333 Pond | 102 | Posing/hip sway, hands on hips | Ankles 100% (rare real feet); face keys start row 29 |
| Turn side → rear + arm overhead | 295 Pond boat posing | 92 | Turns side to rear, looks over shoulder | Right knee 0%, ankles 0%; 2D-proxy has no yaw — lean split only |
| Turn front → rear | 354 Pond pool posing | 533 | Turning front to rear view | Face drops 132 rows (rear view); ankles 0% |
| Turn side → front | 111 Kiriko horror-doll posing | 376 | Side pose turning to face camera | One continuous take (fast camera whip, not a cut); ankles ~3–4% |
| Small dance / in-place moves | 341 Kiriko mirror dance | 1,035 | Posing + small dance, cap adjust | Face drops 218 rows; ankles ~3–4% |
| Dance | 027 Adri doorway dance | 276 | Doorway dance, skirt flare | Ankles 0%; hands drop 79 rows |
| Dance | 098 Adri red-hair dance | 319 | Dancing + posing, hands on hair/head | Ankles 0% |
| Talking + gesture (upper body) | 029 Pond / 139 Adri | 265 / 3,715 | Talking + gesturing; 139 is the longest clip (124 s) | Legs cut below thigh in both — upper-body only |
| Lip-sync + sway (cleanest) | 151 Kiriko mirror posing/pout | 160 | Cleanest clip: everything 160/160, ankles 100% | Face-heavy (lip-suck); small moves, not a walk |
| Face-first (not a body clip) | 136 Kiriko lying | 223 | Lying face/expression, face 223/223 | Body is a lying proxy — do NOT present as standing dance |
| Lip-sync + sway | 034 Pond | 292 | Lip-sync, hands up, gentle hip sway | Cut below knees — lower legs hold rest |
| **Backups (use if a top-15 clip fails)** | 153 (1,917f dance/hip sway/lip-sync), 052 (2,154f front dance + turns) | — | Long workhorses for retarget material | Same per-clip caveats to measure at bake time |

### GAPS — clips that do not exist yet and must be captured (owed, not faked)

These are the holes in the database. Do not pretend the top 15 covers
them:

1. **Straight walk / run cycles** (female performer, full body, feet
   visible, several speeds). The single most important missing set.
   GASP clips fill this on day one (retargeted); our own female walks
   replace them as they are tracked.
2. **Turn-in-place set:** 45° / 90° / 180° left + right, in place, with
   a planted pivot foot (one foot stays, the other steps around).
   Top-15 turns are all turns *while posing*, not clean turn-in-place.
3. **Start / stop set:** idle → walk (weight shift + first step,
   ~0.3–0.4 s), walk → idle (settle step + weight shift + exhale, not
   a freeze), walk → run, run → stop (2–3 braking steps, torso leans
   back then settles). The hardest 0.5 s in locomotion — the database
   needs them or every start/stop will slide or snap.
4. **Stairs / slope set:** only after Foot Placement works on flat
   ground. Do not build slope clips before flat-ground foot lock is
   proven.
5. **Sit / stand / lie transitions from any approach angle** (GASP
   Smart Objects pattern) — stage 6 territory, but the database
   structure (`03-`) should already have a place for them.

**Capture rule for all new material (report §5): capture turns, don't
just capture straight walks.** And capture from a female performer —
female gait (narrower step, more hip sway, smaller arm swing, elbows
slightly out) is best captured, not keyframed onto a male walk.

## Order of work (Blender slot permitting)

1. Bone-check + limb-axis probe for Adri (unmeasured) — before any
   Adri bake.
2. Bake the turn/pose set first (295 done, 151 done, then 333, 354,
   111) — they prove the database's turn coverage.
3. Bake idle/sway set (301, 386, 070, 034).
4. Retarget GASP walk/run/turn/start/stop in the Editor in parallel
   (no Blender needed) — this is what she walks with on day one.
5. New female walk + turn-in-place + start/stop capture (owed — needs
   a tracking pass, not invented here).
