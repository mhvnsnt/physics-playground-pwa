# Delivery status — what is finished vs broken vs completable free (2026-11-03)

This is a delivery record, not a status claim. Every line below names its
evidence. Anything without a file, checksum, or headed check is OWED.

## Finished (verified)

- **Pipeline itself (this folder).** Docs + scripts, tested 2026-11-03:
  `verify_output.py` (README checksum
  `8e360ba95cfb29ec9d937495cdaa43945936719191ae59cc43e18458989ce68c`),
  `render_sequential.py` (lock acquired, second lock refused exit 1, lock
  released), `qc_animation.py` (no-visual → deliverable False, all gates
  NOT_PASSED; visual-with-note → deliverable True; visual-without-note
  refused exit 2), `website_check.py` on the live-fix staging folder
  (sw cache v46 matches, menu emoji hits 0, exit 0; the one
  `selectModel(0)` line is the pre-existing delete-entry handler, not a
  boot auto-load). Two real bugs were found and fixed during testing
  (lock/unlock argument handling, QC record construction) — the scripts
  were not claimed working before they ran.
- **Repo audit.** Both repos verified via the GitHub connector (see
  repo-audit doc). Physique Lab HEAD `002fb48b…` resolved in full;
  TRIPPEDD HEAD `592d1b89…` + Wizard Gang/Ashes/puppets + characterizer
  retargeting method verified at HEAD.
- **Website menu/Play fix — LIVE, headed-verified 2026-11-03 ~15:22.**
  Fresh tab serves cache v46, bright-SVG menu, no emoji, no broken
  avatar, no Scarlett auto-load; Character Select PASS; Play Qhala PASS
  ("Qhala loaded", 11 meshes, 0 clips, figure rendered on grid floor);
  Models rows tappable, nothing covered, PASS; Settings update check
  PASS. Stale-service-worker warning stands: old tabs/phones may still
  show the old menu until a fresh tab/reload.
- **Earlier landed work (from parent context, not re-verified here):**
  Menus v6 (HEAD 31055491, cache v44), perf merged (e29d9341, cache v45),
  live fix (002fb48b, cache v46), NSFW games catalog + Qhala complete
  docs + Daldri wiring docs (HEAD 461b0c3a), Kiriko deformation 6 areas
  bound True, Daldri wiring, Qhala complete master (head glTF warning
  resolved: duplicate faces 5098/5117).

## Broken / owed (do NOT call done)

- **Website recovery INCOMPLETE — Lab list empty.** After picking Qhala,
  the Lab tab's "Physics labs" list is EMPTY, no lab buttons, so no
  town/world lab could start and no world figures/D-pad were seen.
  Fix Lab list population, then re-check town/world/D-pad. Website
  recovery is not complete until Lab list + world pass.
- **Adri + Jessy walks.** Both CMU v1 walks relabelled CLUMSY (see
  animation-gates doc). Rebuilds owed: full textured, feminine mocap,
  smooth not wobbly, all gates passing + visual inspection.
- **Kiriko walk video.** Keyed (33f, CMU), video NOT rendered (Cycles
  OOM even alone, Workbench EGL abort, sibling job saturated). Retry in
  a quiet window, one frame at a time.
- **Qhala Pass 2 video.** Action exists (144f @24fps), video NOT rendered
  (Cycles 170–250 s/frame under sibling load); staged script exists;
  complete phone GLB export still to verify.
- **Belly-poke redo.** v1 rejected (low quality, front angle, untextured).
  Redo owed: side angle, textured, contact visible, high quality.
- **Measurements, video batches, bare-base proofs (Qhala corrected
  reframe, Adri proof PNG).** Running/owed; renders need a quiet window
  or free GPU (private notebooks only).
- **KTX2 loader + phone texture budgets, meshopt GLB pipeline, LODs,
  full NavMesh pathfinding, real Maker morphs, sound/music.** Owed from
  earlier jobs, not in this pipeline's first build.
- **GitHub App / JIT bridge Admin question.** Open, fail-closed. No
  Admin permission is claimed. GitHub SMS-code sign-in blocked (Jay
  has no fresh code; old codes rejected, never reused).

## Completable free (no purchase)

Everything in this pipeline: Blender, FFmpeg, Python, MediaPipe,
FreeMoCap, TRIPPEDD characterizer method (licence check per file at
pull time), CMU 07_01 (attribution on publication), Kaggle/Colab free
GPU (private only), SheepIt for NON-PRIVATE test renders only (privacy
gate), Vercel Hobby redeploy with `vercel --force` (only with Jay's
go-ahead). No step in this pipeline requires buying a GPU, a rendering
subscription, or commercial mocap software.

## Next actions, in pipeline order

1. Fix Lab list population → headed re-check Lab + world + D-pad.
2. Animation recovery: characterizer-based Adri rebuild → visual QC →
   Jessy → Kiriko video → Qhala walk.
3. Rendering recovery: sequential local renders for the owed videos +
   free-GPU test render (private) + SheepIt non-private test only.
4. Video recovery: Qhala video, belly-poke redo, measurements, batches —
   stage by stage, each with checksum + validation record.
5. Final delivery: verified files, inspected videos, updated status.
   No file, no claim.
