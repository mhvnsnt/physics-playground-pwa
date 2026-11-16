# Working models showcase — honest inventory, 2026-11-03

**Headline first: NO character has a full animation set yet.**
The best sets are original Kiriko (3 items) and Lae'zel (1 REAL clip, excerpt only).
"Working" here means: textured render + phone GLB + at least one motion video
actually on disk. Anything less is in the partial / downloaded-only lists below,
never promoted to "working".

## Animation library — re-counted from the files, not from memory

- **10 counted clips, 9 characters** in `animation-library-work/library.json`
  (unchanged from the last landing — it was NOT re-inflated).
- By source: 8 AUTHORED root-bob idles, 1 RETARGETED, 1 REAL.
- AUTHORED_LIFE demo videos (Adri, Jessy, Kiriko) are **demo videos, not
  library entries** — they are listed per character below, not added to the
  library count.
- The Adri walk-fix job has frames only, no walk video yet, and is NOT counted.
- Pose CSVs from tracked videos are tracking data, NOT playable clips.

## WORKING MODELS — with a video

### 1. Adri
- Textured render: yes — [adri_pass1.png](sandbox://workspace/fullbody-demos/adri/adri_pass1.png) (1080×1080, Cycles)
- Motion video: yes — [adri_pass2_motion.mp4](sandbox://workspace/fullbody-demos/adri/adri_pass2_motion.mp4) (480×480, 3.1 s, 31 frames at 10 fps)
- Phone GLB: yes, 85,331,312 B — body-only, no hair/clothes. Renders used the
  original blend, NOT this GLB.
- Live mini in app: no (not proven yet).
- Animation set (2 items, NOT a full set):
  - AUTHORED_LIFE demo — full-body authored poses, arm raise, leg step, head
    turn, pectoral jiggle lag/settle keys (31 sampled frames).
  - AUTHORED_idle_60 — idle breathing bob, root bone only (60 frames, 24 fps,
    2.5 s, loopable).
- Portraits: card + full 5-pose set (stand / sit / lean / dance / lie).
- Honest limit: source blend has 0 actions. Jiggle is lag/settle keys, NOT a
  Wiggle Bones bake yet.

### 2. Jessy 2.0
- Textured render: yes — [jessy_pass1.png](sandbox://workspace/fullbody-demos/jessy/jessy_pass1.png) (1080×1080, Cycles)
- Motion video: yes — [jessy_pass2_motion.mp4](sandbox://workspace/fullbody-demos/jessy/jessy_pass2_motion.mp4) (480×480, 3.1 s, 31 frames at 10 fps)
- Phone GLB: yes, 15,701,368 B — REJECTED for posing (Rigify FK does not move
  the mesh; torso rotation tore clothing). Motion frames were rendered from
  the original blend, NOT this GLB.
- Live mini in app: no.
- Animation set (2 items, NOT a full set):
  - AUTHORED_LIFE demo — arm raise, leg step, head turn, breast/butt jiggle
    keys (31 sampled frames).
  - AUTHORED 7-frame wave sequence — relaxed → wave → mirror wave → relaxed
    (used in the live-menu composite, looped ×2).
- Portraits: card + full 5-pose set.
- Honest limit: source blend has 7 actions, all 0 frames. The library has NO
  counted clip for Jessy (phone GLB holds only 4 single-key sphere prop
  actions). 1 skin normal map is missing from the source (author's local
  path, not packed); skin is slightly less detailed, render is still textured.

### 3. Kiriko — original (SultryRenders, NOT curvy)
- Textured render: yes — [kiriko_pass1_fullblend.png](sandbox://workspace/fullbody-demos/kiriko/kiriko_pass1_fullblend.png) (1080×1080, Cycles)
- Motion video: yes — [kiriko_pass2_motion.mp4](sandbox://workspace/fullbody-demos/kiriko/kiriko_pass2_motion.mp4) (480×480, 3.1 s, 31 frames at 10 fps)
- Phone GLB: yes — kiriko_phone_textured.glb, 39,333,284 B (canonical textured).
- Live mini in app: no.
- Animation set (3 items — the fullest set on disk, still NOT a full set):
  - AUTHORED_LIFE demo — arm/elbow/knee bends, head turn, finger curl,
    pectoral jiggle keys (31 sampled frames).
  - RETARGETED_v01_kiriko — spine stretch from video 1 (432 frames, 15 fps,
    28.8 s, NOT loop-clean — looping would jump). Spine/chest/neck/head +
    hips/legs only, 11 moving channels; arms stay near rest pose. NOT full-body.
  - AUTHORED_idle_60 — idle breathing bob, root bone only (60 frames, 24 fps,
    2.5 s, loopable).
- Portraits: card + full 5-pose set.
- Also on disk, NOT motion: kiriko_pass1_fullblend_orbit.mp4 (48 frames,
  camera orbit only, model static).

### 4. Lae'zel — female (default)
- Textured render: yes, as a STILL only — laezel_textured.png from the
  original blend (rest/A-pose, fill-lit, textures downscaled to 1024 px for RAM).
- Motion video: yes, but CLAY — [laezel_pass2_realclip.mp4](sandbox://workspace/fullbody-demos/laezel/laezel_pass2_realclip.mp4) (480×480, 3.2 s, 16 sampled frames, 1–151 step 10, at 5 fps)
- Phone GLB: yes, 4,756,452 B — 0 textures, CLAY, not a textured showcase.
- Live mini in app: no.
- Animation set (1 item):
  - BG3 Female Rig.001|Scene, REAL — the ONLY real clip on disk (150 frames
    in the phone GLB, 30 fps, 5.0 s, loopable). Full source clip is 1–501;
    frames 151–501 are NOT in the phone GLB and are NOT counted.
- Portraits: card only (no 5-pose set).
- Honest limit: textured frame and clay motion clip must NEVER be mixed.
  Textured MOTION is still owed.

### 5. Qhala — PARTIAL, counted here only as "textured + phone, no video"
- Textured render: yes — [qhala_pass1_fixed.png](sandbox://workspace/missing-favorites-work/qhala/qhala_pass1_fixed.png) (720×960, Cycles 128 samples, fixed 2026-11-03)
- Motion video: OWED — none exists. Original has 0 actions; motion will be
  AUTHORED only.
- Phone GLB: yes — [qhala_phone_fixed.glb](sandbox://workspace/missing-favorites-work/qhala/qhala_phone_fixed.glb) (29,317,240 B, fixed; eyes are flat colours, head glTF warning NOT resolved, headed viewer check still owed).
- Live mini in app: no.
- Animation set: none.
- Portraits: card + full 5-pose set (stills, not a motion set).
- Still owed: Pass 2 motion, bone map/profile, live mini.

## Composite video (not a per-character live mini)

[live-menu-fixed-motion.mp4](sandbox://workspace/live-menu-fixed-demo/live-menu-fixed-motion.mp4) — 720×720, 6.1 s, 61 frames at 10 fps:
Kiriko textured AUTHORED (31 frames) + Jessy textured AUTHORED (7 frames
looped ×2) + Lae'zel CLAY phone copy REAL clip (16 frames, amber-labelled).
This is a composite demo. No in-app live mini is proven yet (menus v4 running,
deploy blocked).

## NOT YET A FULL SET — partial models

| Model | What exists | Next step owed |
|---|---|---|
| Astra | Phone GLB + AUTHORED root-bob idle only; no motion video | Full-pack re-download WITH textures (44/45 images missing; blend renders pure black on this VM) → Pass 1 → motion video. astra-demo.mp4 was NOT verified as character motion here and is NOT counted. |
| GoldenThumbs base | Phone GLB + AUTHORED root-bob idle only; no motion video | Pass 1 → motion video. Card shows an unrigged 0-bone base with no head — source state, not the rigged character. |
| Build-A-Bod Female | Phone GLB + AUTHORED root-bob idle only; no motion video | Pass 1 → motion video. 0 materials is source state, not a break. |
| Studio Female | Fixed phone GLB (2,959,828 B, 1 skin / 706 joints) only; no clip, no video | Fresh pose pass + Pass 1 + Pass 2. |
| Wolf (werewolf) | Phone GLB + AUTHORED root-bob idle only; no video | Rig rebuild (source GLB has 0 skins/0 joints; no source .blend) → Pass 1 → motion video. |
| Wolf (women's) | Phone GLB only; no clip (bob file has no skinned rig), no video | Fresh Rigify fit + weight cleanup (werewolf-rig reuse REJECTED at 12.1%) → Pass 1 → motion video. |
| Ann | Phone GLB + AUTHORED root-bob idle only; no video | Decode 'rig_fist' (1455 channels, unverified) before counting it; then Pass 1 → motion video. |
| Rahkasa | Phone GLB + AUTHORED root-bob idle only; no video | Pass 1 → motion video. |
| Scarlett (served) | Served GLB (1,111 joints PASS); no video | Decode Action.001 (20 channels, unverified) before counting; clean portrait re-render (card is DISTORTED on import — do not use as a clean portrait) → motion video. |
| Madelyn (served) | Served GLB (522 joints PASS); no video | Pass 1 → motion video; single-canvas demo proof owed. |
| Pond (served) | Served GLB; no video | Pass 1 → motion video; single-canvas demo proof owed. |
| Ryusan, Tobi, Menajerii, Megami, Chatur (served) | Served source GLBs; no video, no cards | Re-export check for Ryusan/Tobi CMU135_04_boxing (tracks did not parse — UNCOUNTED); Menajerii needs a textured source (served 0 images); then Pass 1 → motion video each. |

## DOWNLOADED ONLY — no video, no wiring yet

- **Daldri 2.02** — .blend on disk (108,735,384 B). Full wiring chain running
  separately: load as-is → Pass 1 → Pass 2 → phone GLB → live mini.
- **Conduit (Apex)** — .rar on disk (540,977,380 B). Extract → Pass 1 → Pass 2 →
  phone GLB → live mini.
- **Melanie Hazelton** — .blend on disk (355,661,664 B). Load → Pass 1 → Pass 2 →
  phone GLB → live mini.
- **Kasumi (DOA)** — .blend on disk (350,636,704 B). Load → Pass 1 → Pass 2 →
  phone GLB → live mini.
- **Chun-li Summer** — .rar on disk (482,206,622 B). Extract → Pass 1 → Pass 2 →
  phone GLB → live mini. Summer only, never substitute Thick.
- **Lae'zel — FUTA mode** — .zip on disk (458,556,332 B). Extract → bone map →
  phone GLB → Pass 1 → Pass 2 → set futaAvailable true. Female stays default;
  FUTA is a switchable mode only.

## Appendix — not the main roster, for completeness only

- yeahboy: only finished guy on disk; phone GLB 5,439,332 B, 74 joints,
  texture NOT confirmed; no motion video. Existing guys only, NO new males.
- yeahgal: phone GLB on disk; AnonRigAction tracks did not parse — UNCOUNTED;
  no motion video.
- Spooki: phone GLB, 284 joints, 2,706,916 B; no motion video.
- candycorn: phone GLB, 0 bones, complete as a prop-like figure; no motion video.

## How the parent should deliver this in chat

One model at a time, name + video attached in chat (not a viewer link),
starting with Adri, Jessy, original Kiriko, then Lae'zel with its clay caveat
stated in the same message, then Qhala's fixed still with "motion owed" stated.
Partial and downloaded-only models are named in the list above, with their
video marked OWED — never attach another character's video for them.
