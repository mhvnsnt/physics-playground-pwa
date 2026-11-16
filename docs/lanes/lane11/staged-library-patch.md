# Lane 11 — STAGED library patch (for the parent to merge, NOT applied by this lane)

Reason staged, not applied: the shared `animation-library-work/library.json` is also
touched by the walk-fix job (Adri/Kiriko relabels). This lane does not edit it
directly, to avoid a race. The parent merges this patch once the walk-fix job's
edits are in.

## Relabels (Jay 2026-11-03, from the all-models todo)

- Adri `AUTHORED_LIFE` demo → **zombie walk / Frankenstein mummy walk**.
  File kept, entry renamed, NOT counted as her normal walk.
- Kiriko `AUTHORED_LIFE` demo → **inhuman walk**.
  File kept, entry renamed, NOT counted as her normal walk.
- Neither demo is part of the new full sets below. The new `walk` clips are
  freshly authored with relaxed arms swinging opposite the legs, hip sway,
  and authored lag/settle jiggle keys (NOT a Wiggle Bones bake — see per-model
  reports for the exact amplitudes; no jiggle tuning was auto-applied).

## New counted clips (all AUTHORED unless noted; all loop-clean, start = end = rest)

Per character, 9 clips: `idle`, `walk`, `sit`, `lean`, `dance`, `lie`,
`wave`, `reach`, `hands_on_hips` (interaction poses = wave, reach, hands_on_hips).

- Adri: 9 AUTHORED (new). Existing `adri_authored_idle_60` (root-bob only)
  stays listed separately; the new full-body `idle` supersedes it as the set idle.
- Jessy 2.0: 9 AUTHORED (new) — her FIRST counted clips. The old 7-frame wave
  sequence stays as demo material, not a library clip, until a Jessy GLB clip
  is exported and verified (this lane's phone GLB export is that verification).
- Kiriko (original, SultryRenders, NOT curvy): 9 AUTHORED (new), plus the
  existing `kiriko_retarget_v01_spine_stretch` (RETARGETED, 432 frames, NOT
  loop-clean, spine/hips/legs only) and `kiriko_authored_idle_60` (root-bob).
- Lae'zel female (default): 9 AUTHORED (new), plus REAL
  `BG3 Female Rig.001|Scene` FULL range 1–501 (was: 1–151 excerpt in the phone
  GLB only), plus `REAL_JIGGLE` (REAL source + authored jiggle bake, labelled
  REAL+AUTHORED-jiggle, pure REAL kept untouched alongside it).
- Lae'zel FUTA (switchable mode only, female stays default): 9 AUTHORED (new)
  on the FUTA rig only — never the female rig substituted. `futaAvailable`
  must be set true ONLY after the real FUTA GLB is measured (see the FUTA
  report); this lane stages the doc + evidence and sets no repo flag itself.

## Still owed after this lane (honest)

- Qhala: separate complete job — Pass 2 motion, bone map/profile, live mini
  still owed there (fixed Pass 1 + phone GLB already exist). Not duplicated here.
- Live minis in app: NOT proven for any character in this lane (menus/deploy
  blocked elsewhere). Phone GLBs + videos are delivered; in-app live-mini
  proof is owed by the deploy/live-mini work, not claimed here.
- True Wiggle Bones physics bake: NOT done in this lane (addon not installed
  in this Blender; jiggle here is authored lag/settle keys, labelled as such).
- Real mocap retargets for Adri/Kiriko walks: the walk-fix job owns the mocap
  retarget work; this lane's walks are AUTHORED (labelled), and the walk-fix
  retargets replace/extend them when they land.
