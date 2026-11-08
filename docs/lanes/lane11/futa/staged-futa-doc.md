# Lae'zel FUTA mode — STAGED doc (for the parent push; this lane sets NO flag)

Status: IN PROGRESS — do NOT set `futaAvailable` true from this doc alone.
The flag may be set only after the real FUTA phone GLB is measured (see below).

## Source (verified, original untouched)

- Zip: `browser_downloads/sess-730209713/browser-download-20261103T170939.668976213Z-6-Laezel_FUTA.zip`
- Size: 458,556,332 B on disk. SHA-256:
  `e3039ea93a14e947dd83257dfa221428a460c78b0f91134659888d5ce4fbcb06`
  (matches the page hash recorded 2026-11-03; the female file was NOT
  re-downloaded for this chain).
- Zip contents: exactly one file, `Lae'zel FUTA.blend`, 803,533,573 B,
  extracted to `lane11-work/futa/extract/` (working copy only).
- Creator/licence (from the 2026-11-03 download record): creator
  MuscleWomanEnjoyer, CC BY-NC-ND 4.0, page
  `https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d7/`.
  Private use only; model files never into a public repo.

## Chain (in order; each step recorded, nothing substituted)

1. Extract — DONE (above).
2. Bone map — PENDING: own FUTA rig only (name/bone count/skin weights
   measured from the FUTA blend itself). The female rig is NEVER substituted
   and called the FUTA rig. First inspect attempt was OOM-killed (exit 137)
   under sibling VM load; retry in a quieter window, -t 1.
3. Phone GLB — PENDING (baked NLA, 9 AUTHORED clips, force-sampled).
4. Textured Pass 1 — PENDING (bright, plain background, Cycles 8, simplify 1).
5. Motion Pass 2 — PENDING (same 9-clip set as the other characters,
   AUTHORED, loop-clean, relaxed arms).
6. Staged docs — THIS FILE. Parent sets `futaAvailable` true only after the
   real FUTA GLB is measured (animations, joints, textures, size) and the
   Pass 1 + motion video are verified.

## Mode rule (unchanged)

Female stays the DEFAULT. FUTA is a switchable mode only, reversible,
private use only. Nothing in this lane changes the female default.
