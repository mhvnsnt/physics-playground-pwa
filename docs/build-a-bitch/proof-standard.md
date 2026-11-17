# Proof Standard — Build-A-Bitch line

**Status:** binding on every lane from 2026-11-16 (owner correction ~20:44 EST).
**Harness:** `docs/build-a-bitch/proof-harness/shoot_proof.py`
**History:** the W17 proof videos shipped grey, 640×480 @ 6 fps, heads cropped,
figures tiny, served Megami exploded — and were presented without anyone
looking at them. This standard exists so that never happens again.

## 1. Textures ON — always
- A proof render shows the models' **real embedded image textures**.
  A grey untextured render is not a proof, whatever else is right.
- Harness mode: Blender Workbench `color_type = TEXTURE` (default).
  EEVEE is available (`--engine eevee`) for GPU lanes; measured on the
  GPU-less VM, EEVEE costs 53.7 s/frame vs 6.3 s under Workbench TEXTURE
  at 1280×720 with no texture gain. Never ship `MATERIAL` / clay again.
- The harness reports the textured-material count per section
  (`textured_materials` in `shoot.json`); a section with 0 textured
  materials fails the gate.

## 2. Full figure in frame
- Head to feet, head never cropped, figure fills the frame.
- Camera distance rules of thumb are NOT a fit guarantee: at 1.7× height
  with a 50 mm lens the vertical coverage is only ~1.40 m for a 1.72 m
  figure, so the head was still cropped in the 720p test frame.
- The harness enforces this with a **framing gate**: every target point
  (posed bone union across the take for walks; joint chain for joints)
  is projected into camera space and the camera is moved away until all
  points sit inside the [0.06, 0.94] frame margins. The gate result
  (start/final distance, iterations, pass) is recorded in `shoot.json`.
- Camera lessons carried forward from the W17 re-shoots: walk camera on
  the model's facing side; joints camera front + on the joint's own side,
  pivot = the child bone's head at rest, knee in side profile (the fold
  goes backward and hides behind the thigh from the front); hand camera
  0.45 m, front + hand's own side, re-aimed at the posed hand every frame
  (the hook take moves the hand ~0.33 m — a static camera films empty
  space); armature picked from `fans.json`, never "first armature"
  (Mae's FaceitRig pick filmed a black hand segment).

## 3. Resolution, frame rate, lighting
- **1280×720 minimum, 24 fps minimum.** 640×480 @ 6 fps output is dead.
- Segments: walk 48f + knee 12f (0/60/90/full × 3 holds) + elbow 9f
  (0/45/90 × 3 holds) + hand 12f (hook take, tracked) ≈ 3.4 s per video.
- Three-point lighting (key sun + fill area + rim area) in the scene;
  neutral grey world background (0.45) — **no black void** unless the
  shot calls for it. Under Workbench the scene lights are inert and
  studio lighting applies; under EEVEE the rig is live.

## 4. Body unobstructed (owner rule 2026-11-16 ~20:46 EST)
- A proof shot must show the BODY UNOBSTRUCTED. Where clothes cover the
  zone being proven, shoot that segment **garment-hidden** so the
  deformation is actually visible. A clothed-over proof of a covered zone
  is not a proof — same as the standing join rule.
- The harness hides the covering garment meshes for the zone segment only
  and restores them after; the hide is recorded in `shoot.json`
  (current map: Da'Ree `GoddessDress`, Vielra `maid set1` for knees).
- Garment-hiding is for proof-shot visibility only. It does NOT substitute
  for a real repair (e.g. the served-Megami morph explosion is a defect,
  not a clothing issue).

## 5. Clean frame
- No harness junk in frame. The harness deletes Rigify custom-shape
  helpers (`cs_cube_solid`, `cs_cube_solid_offset`, `cs_user_*`,
  `Icosphere`) from the render scene only, and reports everything it
  removed in `shoot.json`. A mesh over 100k verts is deleted ONLY when
  it has no armature modifier AND no material slots (throwaway strand
  junk has neither). A bare size cut is WRONG: it deleted Kiriko's real
  217,796-vert hair mesh and her proof rendered bald — real model parts
  carry materials and survive.
- The two stray grey cubes + line in Mae's W17 proof were exactly these
  helpers left in the scene.

## 6. Parent own-eyes gate
- A lane's "PASS" without parent own-eyes is not a pass. The parent looks
  at every re-rendered proof (named frames per video) before it reaches
  the owner.
- Every proof video goes to `~/workspace/your_files/` under a NEW unique
  filename (never overwrite the old proof). Per-video report: what was
  wrong, what changed, new numbers, frames to look at.
- If a shot is genuinely blocked, report the exact blocker — never
  present it as done. (Held as of this writing: the served-Megami
  re-shoot is a separate follow-up lane now that the P1 morph repair has
  landed (PR #225); Mae + v25 knees wait on the DEF-shin
  re-point in the knee-fix lane; v25 is fine-tuning reference only, never
  the Megami proof model.)

## 7. What NOT to do
- Never re-render a proof at lower quality to save time. Never present a
  diagnostic plot (stick figure, graph) as a model proof. Never claim a
  fix without a before/after frame comparison made with your own eyes.
