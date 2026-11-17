# Honeybebou — Likeness / Model Plan

How to make a good model of Honeybebou — or one that looks like her.
Reference: her public reel frames only (filmstrip.png + key_f01–f07 in this
workdir, going into the PR). No paywall bypass, no contact, no scraping her
other accounts. The reel shows head + shoulders only — the likeness is a
FACE likeness; the body is not visible and is a default until more reference
exists.

## Base pick: TWO tracks (not one)

### Track 1 — the performance, on Adri (THIS lane, already done)
The drive (drive.json) lands on the workhorse Adri GLB because the drive,
the harness, the FSMP/XPBD layers, and the ARKit-52 → Adri mapping all
already exist for Adri. The point of this lane is the PERFORMANCE (the hook
beat + the tongue + the eyes), not the likeness. Adri's face is a different
person's likeness — the proof video shows Adri doing Honeybebou's performance,
not Honeybebou herself. That is stated plainly in the render report.

### Track 2 — the likeness model, on DAZ Genesis 8 Female (separate build)
G8F is the right base for a NEW person, with reasons:
- **Face morphs exist.** G8F has a real morph system (and the W0 Diffeomorphic
  importer, PR #200, is the landed bridge). A likeness is built as face
  morphs from reference — the industry-standard way — not by bone-hacking
  Adri's face, which has 0 morphs served (the 557 shape keys are in the lost
  source blend) and is locked to a different person's likeness.
- **Ecosystem.** G8F has the biggest native pack ecosystem (Kiriko already
  proves it in this pipeline): curly hair packs, face morphs, makeup layers.
- **The Megami precedent.** The graft method (PRs #173–#187) proves the
  pipeline can seat a finished face onto a body; a G8F Honeybebou face
  follows the same pattern (face built, then seated).
- **Cost.** The ARKit-52 → G8F mapping must be built (the Adri mapping does
  not transfer 1:1), and G8F import is gated on the login-gated DAZ base
  (the same unblock as W12/W13). That is the honest price — it is a separate
  lane, not this one.

## Face paint — a makeup/texture layer, not geometry

The paint is a TEXTURE on the face, built from the reel frames:
1. White matte base over the whole face (diffuse map).
2. Pink/orange/purple blended eyeshadow up to the brow + thin hot-pink arched
   lines above the brows.
3. Cyan-blue glossy circle on the nose tip.
4. Hot-pink glossy lips, overlined; orange-red painted smile extensions at
   the corners (final pose).
5. Small blue/teal teardrop dots on each cheek; small black dots at the outer
   eye corners; thin black swirl line from the outer left eye down the cheek.
6. Silver glitter on the lower lids (specular/roughness layer).
Pattern to follow: the Megami face/glam hub (GNM + lash v7/v8) — a texture
overlay on the face UVs, swappable like the glam layer. On G8F, the same
paint goes on the G8F face texture. The paint must be a LAYER (toggleable),
not baked into the skin — she wears it, it is not her skin.

## Hair — curly brown bob + flower clips

- The hair is curly/wavy brown, shoulder-length, with small flower clips
  (pink, orange, yellow). No exact match exists in-repo.
- Path: pull a G8F curly-hair pack via the W0 Diffeomorphic route (the
  ecosystem has many), OR sculpt a curly bob on the Megami afro v2
  (REFIT-FINAL) pattern — the afro is the in-repo curly-hair proof. The
  flower clips are simple accessories (small flower meshes, coloured) —
  trivial to build.
- The HAIR RULE applies: the hair must be coloured and textured — no
  flat-white/flat-grey hair ships.

## Clown collar — a simple prop

- White pleated ruff, fan-shaped, pink inner lining. Not in-repo.
- Build: a procedural radial-pleat mesh (white outside, pink inside),
  the W19 rooms/props pattern. Straightforward — no likeness work needed.

## Teeth — braces

- Metal brackets on upper AND lower front teeth, visible whenever the mouth
  is open. A teeth accessory (small bracket meshes on the teeth) — part of
  the likeness, not optional: without them the open-mouth frames read wrong.

## Proportions

- Face: round-ish, full cheeks, small nose, full lips (the paint exaggerates
  the mouth further). Body: NOT visible in the reel — G8F/Adri default until
  more reference exists. Do not invent a body from one head-and-shoulders
  reel.

## What exists in-repo vs what must be built

EXISTS (this lane / landed):
- The performance drive (drive.json) + tracked/tongue/metrics data.
- ARKit-52 → Adri mapping (mapping.json) + hook harness + FSMP/XPBD tongue
  + W6 hook hands + W5 cleanup pipeline.
- Megami face/glam hub (texture-overlay pattern for the paint layer).
- G8F base (Kiriko) + W0 Diffeomorphic importer + W19 prop pipeline.

MUST BE BUILT (separate lane, after this one):
- Honeybebou face texture (paint layer) from the reel frames.
- G8F face morphs (likeness sculpt) from the reel frames.
- ARKit-52 → G8F mapping (so the performance drives the likeness too).
- Curly-hair asset (G8F pack pull or sculpt on the afro pattern) + flower clips.
- Collar mesh (procedural pleats) + braces (teeth accessory).
- Gate: the DAZ base unblock (login-gated, same as W12/W13) before the G8F
  likeness build can start.

## Reference needed
The 7 key frames + filmstrip already in this workdir are the reference for
the face. No more reference is needed for the face. The body needs no
reference (not visible). If the owner wants a full-body likeness, that needs
a different source — do not invent it from this reel.
