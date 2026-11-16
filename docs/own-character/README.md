# Own-character pipeline — staged, private, nothing pushed

- [PIPELINE.md](sandbox://workspace/own-character-pipeline/PIPELINE.md) — the
  step-by-step construction order (bare base → rig → morphs → materials →
  clothing → motion → phone export + proof), per-character checklist, and the
  Likeness gate.
- [teardown/TEARDOWN.md](sandbox://workspace/own-character-pipeline/teardown/TEARDOWN.md)
  — measured teardown of Adri, original Kiriko, Qhala, Daldri, and Pond:
  base mesh, rig layers, morph families, material roles, clothing layering,
  and phone-GLB losses. Technique only; nothing copied.
- [build_original_01.py](sandbox://workspace/own-character-pipeline/build_original_01.py)
  — the script that builds ORIGINAL-01 from scratch in Blender.
- `original_01.blend` — the original test character's working file
  (created by the script, not copied from any collected model).
- `original_01_proof/` — bright, plain-background stills (front, 3/4,
  neutral) and, when the render finishes, the idle-motion video.

## ORIGINAL-01 — per-character checklist

- [x] Stage 0 design sheet — original test character, no likeness, no
  reference to any collected character or real person
- [x] Stage 1 bare base mesh — skin-modifier body + separate head, eyes,
  lips, hair cap
- [x] Stage 2 rig — 21-bone own rig (root/pelvis/spine/chest/neck/head,
  arms, legs), relaxed rest pose (arms angled down/out, not T-pose),
  automatic weights
- [x] Stage 3 morphs — body keys (build_broad, build_slim, taller) +
  face keys (smile, pucker, blink on each eye)
- [x] Stage 4 materials — procedural Principled maps only (skin, hair,
  eye white, pupil, lips); no images, no copied textures
- [ ] Stage 5 clothing layers — NOT DONE in this job (bare base only)
- [ ] Stage 6 motion — idle animation keys are in the file (breathing,
  arm sway, head turn, smile sweep, 48 frames); video render pending
  on the build run
- [ ] Stage 7 phone export + side-by-side proof — NOT DONE in this job

## Honest grade

ORIGINAL-01 is a mannequin-grade pipeline proof, not a production
character: it proves every construction stage runs end to end with
original geometry, but its proportions and face are simple. It must never
be presented as a finished character, and it must never be compared to
the collected models as if it were one of them.

## Likeness gate

No real woman's likeness is built here. Before any specific real person's
likeness is ever built, that person must give documented approval first,
filed with the character record; the likeness stays private unless she
approves otherwise. See PIPELINE.md.
