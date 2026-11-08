# Mocap Completion — research + 887 pilot + face pieces
## Report to parent, 2026-11-07 ~10:30 (completion agent)

Jay's order, as finally corrected (10:14) and expanded (10:15): MIX EVERYTHING —
layering/stacking + generative AI + all methods, together, to fill in the gaps on
our mocap videos. The four-armed Western Heart fighter was the EXAMPLE Jay used
to explain the technique, not a separate target. Work one piece at a time, with
visual proof every pass. Report to parent only. Nothing delivered to Jay, nothing
pushed.

## 1. The 887 leg pilot — DONE, watched, one minor defect

**What was built (before this report):** `complete_legs.py` — animation layering,
two-bone IK + foot planting, a procedural additive layer under the tracked
torso/face. Per-segment ankle plants (cuts f29/f91/f247/f335/f429). 498/527 frames
completed (f0–28 package shot skipped), 996 knees + 996 ankles. Thigh/shin angles
median 0.0° from straight down (range −11.83° to +9.43°, from hip sway), knee bend
0.0° everywhere — straight standing legs, correct for a standing try-on haul.
Leg length 1.77 × median torso_dy = 0.5597. Completed joints flagged
`*_completed=1`, visibility 0.9, so the retarget (v5, keys legs when both joints'
visibility ≥ 0.5) will take them, and d_norm ≈ 0.64 → stand = 1.0 (fully standing).

**Files:** `~/workspace/video-mocap/complete_legs.py`,
`~/workspace/video-mocap/video887/v887_pose_completed.csv`,
`~/workspace/video-mocap/video887/v887_completion.json`,
`~/workspace/video-mocap/video887/v887_overlay_completed.mp4`
(27,745,728 B, SHA 4241418f…, 527f, 1152×2048, 30 fps),
`~/workspace/video-mocap/video887/make_overlay_completed.py`,
`~/workspace/video-mocap/video887/completed_sheets/` (sheet_c030/c255/c430).

**Watched by me (this report, 45 consecutive frames across 3 sheets):**
- c030 (cow-print, f30–44): completed thighs (orange) run straight down from the
  hips behind the counter, stable in all 15 frames. No flicker, no jumps, no
  chest line, no face zigzag. Face mesh stable.
- c255 (red bandana, f255–269): same — completed thighs stable all 15 frames;
  the one tracked arm (green) is stable too.
- c430 (leopard one-piece, f430–444): completed thighs stable all 15 frames —
  BUT **f430 has only the RIGHT completed thigh; the left one is missing for one
  frame** (row 1, col 1 of the sheet). Minor defect, at a segment start
  (segment starts f429). Needs a one-frame hold/fill before the retarget bake.
- Ankles sit below the frame (y ~1.15–1.21) so only the completed thighs draw
  in-frame. Heels/feet NOT completed — the retarget does not key the foot bone;
  it stays in rest pose, flat on the floor.

**Honest limit:** the completed legs are INFERRED (foot planted, IK from tracked
hips), not tracked — a plausible standing pose, not measured truth. The legs
never move beyond hip sway; they are straight and still. That is the correct
pilot result for a standing clip, and it is exactly what the generative-AI layer
(§3) is for next: natural leg variation instead of straight-down stillness.

**Still owed on 887:** the retarget bake on `v887_pose_completed.csv` (Blender is
busy — the Pond W1 smoothing agent is rendering on it). Fix the f430 one-frame
left-thigh dropout first. Full end-to-end watch of the completed overlay mp4
(sheets watched; the whole mp4 not yet watched in motion).

## 2. The mixed pipeline design

Tracked base (v3 pipeline, MediaPipe) → split by cuts/outfits → three layers,
stacked by bone mask, verified by watching:

1. **Layer 1 — procedural IK + foot planting (deterministic).** Two-bone IK from
   tracked hips, feet planted on the floor, per-segment plants. What the 887
   pilot did. Always the floor: it guarantees planted feet and correct bone
   lengths, never a hallucinated foot slide.
2. **Layer 2 — generative AI motion completion (learned prior).** Diffusion
   inpainting (MDM / CondMDI, §3) conditioned on the tracked joints, masked to
   ONLY the missing bones. Gives natural variation (weight shift, knee bend)
   where Layer 1 gives straight stillness. Output is a prior sample, not
   measurement — watched in motion, rejected on foot-skate / floor penetration /
   hip detachment.
3. **Layer 3 — bone-masked donor moveset (layered animation).** Where a matching
   motion exists (another character/source), take its clip and layer it onto
   just the missing bones (§4). The tracked original is never edited; the layer
   only writes the masked bones.
4. **Verify (standing rule):** flicker + bone-stability checks, consecutive-frame
   sheets, full overlay watched in motion — then retarget bake, then watch on
   the model. Nothing counts until seen moving.

## 3. Generative AI motion completion — research (child report, verified)

**Bottom line: free tools exist, none works out of the box with zero glue.**
Every tool works in 3D HumanML3D format (22 SMPL joints, 263-dim/frame, 20 fps).
None takes 2D MediaPipe keypoints directly. Unavoidable glue for all of them:
(1) 2D→3D lift of the visible joints (MotionBERT, §5) + MediaPipe-33 →
HumanML3D-22 mapping; (2) resample 30→20 fps, split the 17.6 s clip (MDM-family
caps a sample at 9.8 s — PriorMDM DoubleTake is the exception); (3) split by
outfit (5 cuts in 887), one segment per outfit.

| Tool | Licence | Cost | Verdict |
|---|---|---|---|
| **MDM** (motion-diffusion-model, ICLR 2023, 4,130 stars) — joint-space inpainting, fix torso / regenerate legs, zero-shot | MIT | Free | **Practical pick (verified)**. ~0.4 s/sample on free Colab T4. Shipped `sample.edit` needs a small glue script for our own partial motion. |
| **PriorMDM** (ICLR 2024) — DoubleTake (long motions), fine-tuned joint control | MIT | Free | **Use with MDM** — DoubleTake solves the 17.6 s length. No released all-leg-joints model (root/wrist/single-foot only). |
| **CondMDI** (SIGGRAPH 2024) — trained specifically for partial-joint keyframes (any subset observed at any frames) | **Unverified** | Free if public | **Best fit on merit, conditional** — repo URL + licence could NOT be confirmed. Verify before committing; if not public, drops off. |
| **OmniControl** (ICLR 2024) — control any joint at any time, zero-shot on pretrained MDM | MIT | Free | Fallback if MDM inpainting drifts / foot-skates. |
| **InterControl** (NeurIPS 2024) — ControlNet + IK guidance, per-joint control | MIT | Free | Heavier (BFGS at inference); fallback if OmniControl isn't precise enough. |
| MoMask (CVPR 2024) — masked modeling, best HumanML3D quality (FID 0.045) | MIT | Free | No partial-motion conditioning script shipped — try its free HF demo as a quality reference only. |
| GMD (ICCV 2023) | MIT* (*README says MIT, repo metadata NOASSERTION — confirm) | Free | NOT recommended — controls root trajectory, not leg joints. Wrong granularity. |
| MLD / MotionLCM | MIT / custom non-commercial | Free | No joint-inpainting path out of the box. |
| MaskControl (ICCV 2025) | CC-BY-NC-ND-4.0 | Free to run | NOT recommended — NoDerivatives blocks adapting it into our pipeline. |
| Motion Anything (2025) | Not verified | — | Promising, repo/licence unverified — follow-up check, not a recommendation. |

Shared caveat: SMPL body model + HumanML3D/AMASS data carry their own
non-commercial/research licences on top of each tool's MIT code licence. Fine for
private personal use; re-check before any commercial use. **All costs $0
(open-source + free Colab T4); nothing paid needed or recommended.**

## 4. Layered animation with bone masking — the method + the DXMMII example

**The method (industry standard).** In Unreal: a **Layered Blend per Bone** node.
Base Pose = the tracked/original moveset. Blend Pose 0 = the second moveset
(extra-arm motion / donor clip / completion layer). Mode = **Blend Mask** (not
Branch Filter — a branch filter from a root bone drags in unwanted children; the
mask gives per-bone control). Set weight **1.0 on exactly the masked bones,
0.0 on everything else, including the parent spine bone.** Use **override**
(the node's default) when the base has no keys on those bones — there is nothing
to add to; additive needs a clean reference pose and would double any base pose.
The original moveset file is never edited: bones at weight 0 are evaluated from
the base pose alone, so the layer cannot break it. Gate the layer's blend weight
from the character's state machine and blend it over ~0.4–0.5 s so limbs don't
pop. In Blender (no such node): the equivalent is a **per-bone F-curve merge** —
keep the base action untouched, paste only the masked bones' F-curves into the
action (Graph Editor / NLA, one strip per chain).

**Applied to our mocap fill-in:** base = tracked joints (weight 1 everywhere
tracked); layer = IK legs / MDM-generated legs / donor moveset, masked to ONLY
the missing bone chain. Same principle as the DXMMII example, per missing chain.

**The four-armed example — DXMMII, IDENTIFIED (child report, from the live
Western Heart repo).** DXMMII is the four-armed fighter: patchwork X-eyed,
tongue-out, crash-test-dummy DJ, Mokujin base (Tekken's mimic dummy). "Not one
of the nine. The remix." Canon (CANON.md, mhvnsnt/western-heart): arms
retractable — four arms OUT is gyro brawler, arms IN is human Tekken style,
arms FLOATING detached is its own thing. Pronoun flag: canon says **it/its**
(Jay said "her" — use it/its in anything shown to Jay). Files in repo: model
`game/assets/models/dxmmii.glb` (389,936 B); movesets `dxmmii.json`
(84,873 B) and `dxmmii-patchwork.json` (110,427 B) — **both two-armed Tekken-base
data** (`tekken_base: Mokujin`, `t3_source: Jin`), no extra-arm keys — exactly
Jay's description. Limb-system build at `tools/limb-system/dxmmii/`. Rig:
Rigify, Blender 4.0.2, `DXMMII_rig`, **774 bones**. **Extra-arm bones the layer
must drive:** left `DEF-upper_arm.x.L → DEF-forearm.x.L → DEF-hand.x.L`, right
`DEF-upper_arm.x.R → DEF-forearm.x.R → DEF-hand.x.R`, parented UNCONNECTED to
`spine.003` (chest), socketed at spine.003.head + (±0.34, −0.26, +0.10).
Main arms (`DEF-upper_arm.L/.R` etc.) stay on the base — do NOT touch with the
layer. Constraints: FK is the verified path (all arm-DEF constraints muted);
**IK on the extra arms is broken** (Rigify's `.x.` infix breaks MCH naming) —
any layered moveset must be FK keys on the six extra-arm DEF bones. A 5-state
machine per extra arm is already built (attached/retracting/hidden/growing/
detached-floating, f1–300 @24fps); a procedural gyro set is already baked.

**Honest finding: no free four-armed moveset library exists.** MK Shokan
animation (Goro/Kintaro/Sheeva) lives only inside commercial MK games. Workable
route: a two-armed clip retargeted/mapped onto the extra chains — Mixamo (free
with Adobe ID, royalty-free incl. games, may not resell raw files), CMU MoCap DB
(2,605 trials, free for all uses incl. commercial, credit required), RancidMilk
CMU conversion (itch.io, same CMU terms), Quaternius Universal Animation Library
1 & 2 (**CC0**, 120+/130+ clips) — retarget onto the six extra DEF bones with a
phase offset or mirror so the pairs don't move identically (lower pair =
sweeps/lows, upper pair = overheads). AMASS is research-only (non-commercial,
registration). **Study-only, do NOT pull:** Goro MK Onslaught FBX (fan
conversion of a commercial rip), Goro statue scan (unrigged anatomy ref only),
MK9 Goro/Kintaro .mdl (commercial game files). **Nothing was downloaded in this
task — research only.**

**Scope note:** Western Heart's playable game today is web Three.js, not Unreal
(the audit found no Unreal/C++ project files; the UE4 "Chimera" strand is design
docs only). So the UE node above is the design for the UE direction; in the
current web build the same mask is applied in code (per-bone weights) or baked
in Blender first via the F-curve merge. **Still owed:** check whether the shipped
`dxmmii.glb` actually contains the `.x.` extra-arm bones (not parsed in this
task).

## 5. 2D→3D lifting + single-view reconstruction — research (child report)

**Plain answer: no free tool does this well for 887.** A free, SMPL-free lifter
can give plausible standing legs conditioned on hips/torso. It cannot give
*true* legs — no leg information exists in any frame.

| Rank | Tool | Verdict |
|---|---|---|
| 1 — use first | **MotionBERT** (pose head only) — ICCV 2023, 1,463 stars, code **Apache 2.0**, free | Only lifter *designed* for missing joints (masked pretraining: random joint/frame masks). 37.2 mm MPJPE on Human3.6M. Light, Colab T4/CPU, 243-frame windows (527f = 3 sliding windows). Legs still invented — treat as prior, pin feet, validate in motion. |
| 2 — cross-check | **MotionAGFormer-S/B** (WACV 2024), code **Apache 2.0**, free | SMPL-free, similar accuracy, no mask pretraining. Compare vs MotionBERT; disagreement = uncertainty. |
| 3 — technically strong, **licence-blocked** | WHAM, HMR 2.0, TRACE | Image-based, best plausible legs — **but all require the SMPL model file, whose licence bans pornographic use.** Do NOT download SMPL for this project (see below). |
| 4 | VideoPose3D (CVPR 2019, archived) | CC BY-NC, no occlusion handling. Last. |
| 5 — wrong tool | TripoSG / Tripo3D hosted | Static mesh from ONE image only. No skeleton, no pose, no motion. TripoSG is MIT + free, but the output type is wrong for mocap. |

**SMPL / SMPL-X licence — confirmed verbatim 2026-11-07** (smpl.is.tue.mpg.de/modellicense.html;
SMPL-X licence on GitHub): permitted only for non-commercial scientific research /
education / artistic projects; **"The Software may not be used for pornographic
purposes or to generate pornographic material whether commercial or not."**
"Front-end only — estimate pose, don't ship the mesh" does NOT permit it: the ban
attaches to *use of the Software*, not to shipping the mesh; a private adult game /
adult mocap library is none of the permitted purposes; extracting only joint angles
does not cure it; the MIT/Apache code licences do not override the model licence;
the SMPL file itself must be downloaded under those terms for all three tools.
**Even a paid licence does not fix it:** the Meshcapade commercial sublicense
§2.2 also bans generating pornographic material. If Jay wants SMPL-based tools, he
needs a separate clearance expressly covering this adult use — none of the free or
paid routes found provides one. (Licence-text reading, not legal advice.)
Caveat on the lifters' weights: code is Apache/MIT/CC BY-NC, but released
checkpoints were trained on Human3.6M (academic, non-commercial) — fine for
private non-commercial research, not cleared for commercial use without retraining.

## 6. Face pieces, one at a time — 887, 497, 496 (measured by me from the v3 CSVs)

Measured from `vNNN_eyes_lips.csv` (MediaPipe face blendshapes + eye/lip geometry).
"Big jump" = frame-to-frame change > 0.3 in a 0..1 signal.

### Eyes
- **887** (face detected 512/527, 97%): eye-open median L 0.230 / R 0.223, no big
  jumps — eyes open and steady. **Blinks are real:** both eyes blink together at
  f210 and f498 (eyeBlink L/R jump together). Two blinks in 17.6 s is few vs the
  15–20/min real rate, but she is posing with eyes open — not a defect, a fact.
  Minor flag: right-eye-only jumps at f179 and f353 (no matching left jump) —
  possible one-eye squint/wink or tracker noise on one eye.
- **497** (face in eyes_lips 44/253 — the gate counts 144 face-mesh frames; the
  eyes_lips CSV only counts frames with the full eye+lip set): eye-open median
  ~0.22, blinks peak 0.61–0.63, no big jumps. Eyes fine where detected; the gap
  is face *coverage* (17% full-set), not eye quality.
- **496** (face 142/253, 56%): **blinks are clean and synced** — both eyes >0.5
  together at f41–44 and f75–78 (4-frame blinks, both eyes in sync = genuine
  blinks). Eyes PASS.

### Mouth
- **887:** pucker median 0.573, max 0.884 — a sustained slight pout, matches her
  look. Smile peaks 0.83/0.80. Pucker jumps at f101, f179, f337 — f337 is 2
  frames after the f335 cut (real expression change at the outfit change), f101
  is 10 frames after the f91 cut, f179 coincides with the right-eye jump (a
  pout+blink moment). These read as **real expression changes, not flicker**.
  Mouth PASS.
- **497:** pucker median 0.920, max 0.979 — strong sustained pout. Smile 0.000 —
  she never smiles in the detected frames. Mouth is a pout, consistently.
- **496:** pucker median 0.033 but max 0.983 with **9 big jumps clustered
  f90–140** — the lip-pucker channel **flickers/snaps while she is jumping**.
  That is a real defect: the pucker signal is unstable in the jumping window,
  not a real expression. Needs the cleaning/smoothing pass before any retarget
  uses it. Mouth: FLAG.

### Jaw
- **887:** jaw_open median 0.001, max 0.012; jawOpen blendshape max 0.095 — the
  jaw essentially never opens. Correct: she doesn't talk in this clip. **Jaw is
  NOT a missing piece on 887 — it's a closed mouth.**
- **497:** jaw_open max 0.003, jawOpen max 0.010 — never opens.
- **496:** jaw_open max 0.002, jawOpen max 0.009 — never opens.
- Jaw is closed on all three clean-pass clips. No jaw work is owed on these
  clips; jaw motion will matter on talking clips (e.g. 482, 503) instead.

## 7. What is still missing / next steps (in order)

1. **887 retarget bake** on `v887_pose_completed.csv` — blocked on Blender (the
   Pond W1 smoothing agent is rendering). Fix the f430 one-frame left-thigh
   dropout first, then bake, then watch the baked model in motion.
2. **MDM glue (the generative layer):** build the 2D→3D lift (MotionBERT pose
   head) + MediaPipe→HumanML3D mapping + 30→20 fps resample + per-outfit split,
   run MDM inpainting on one 887 segment on the free Colab T4, and watch the
   legs in motion vs the IK pilot (straight vs natural). Verify CondMDI's repo
   + licence first — if public, it becomes the #1 pick.
3. **496 pucker flicker:** clean/smooth the lip-pucker channel in the f90–140
   jumping window (same smoothing family as the Pond W1 pilot — standard filter,
   not hand-built).
4. **DXMMII GLB bone check:** parse the shipped `dxmmii.glb` for the `.x.`
   extra-arm bones before any retarget is attempted.
5. **Full-motion watch** of `v887_overlay_completed.mp4` end to end (sheets
   watched; whole mp4 not yet).
6. **No SMPL download** for this project unless Jay obtains clearance expressly
   covering adult use — the free and paid licences both ban it.

## 8. Copy limit — honoured

No commercial game code/models/art/audio/logos/dialogue copied. Goro/MK files
are study-only references, never pulled. Tools are used as tools (MDM, MotionBERT,
Mixamo/CMU/Quaternius clips are free-licensed sources, not game rips). DXMMII's
own repo files (its bible, rig docs, movesets) are Jay's own project files.
