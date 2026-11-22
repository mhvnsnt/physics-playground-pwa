# SOURCE — Motion-Matching (+ Learned Motion Matching)

- **Upstream:** https://github.com/orangeduck/Motion-Matching
- **Pinned commit:** `57b7250e0d34a4e456a34d47e24c2f05fdcc711e` (main HEAD, verified 2026-11-22 via gh api)
- **Licence:** MIT (LICENSE file vendored in this directory)
- **Pulled:** 2026-11-22, Lane G (PULL-WORKING-COMPLETE), code + resources
  whole EXCEPT four prebuilt data files (see below).
- **Files (33):** `.gitignore`, `LICENSE`, `Makefile`, `README.md`,
  `array.h`, `character.h`, `common.h`, `controller.cpp`, `database.h`,
  `lmm.h`, `nnet.h`, `quat.h`, `shell.html`, `spring.h`, `vec.h`,
  `wasm-server.py`, and `resources/` (`bvh.py`, `character.bin`,
  `character.fs`, `character.vs`, `checkerboard.fs`, `checkerboard.vs`,
  `decompressor.bin`, `generate_database.py`,
  `quat.py`, `simulation_run.bin`,
  `simulation_walk.bin`, `stepper.bin`, `train_common.py`,
  `train_decompressor.py`, `train_projector.py`, `train_stepper.py`,
  `tquat.py`, `txform.py`) — byte-identical to upstream at the pinned
  commit (created blob SHA equals upstream blob SHA for every file;
  verified by sha256 readback from main after merge).
- **Excluded, with reason (4 prebuilt data files, all regenerable):**
  `resources/database.bin` (64 MB prebuilt LAFAN1 motion database),
  `resources/features.bin` (5.7 MB), `resources/latent.bin` (6.8 MB),
  `resources/projector.bin` (3.3 MB). All four are trained-model / derived
  data artifacts, regenerable via the pulled `resources/train_*.py` +
  `resources/generate_database.py` from LAFAN1 data already in this repo
  under `content/animations/lafan1/`. They were NOT left out by choice:
  the Git Data API blob POST resets (HTTP/2 stream error) twice each,
  serial and parallel, for payloads above ~1.3 MB through this egress
  (`stepper.bin`, 1.29 MB, landed on serial retry — the ceiling sits
  between 1.29 MB and 3.3 MB). A large-file lane (release asset /
  git-lfs, or a browser upload) can add the prebuilt files later; nothing
  in the code depends on the prebuilt copies being present at pull time.
- **What it is:** Motion Matching + Learned Motion Matching in one small
  C++ demo, with a web (WASM) demo. Industry-standard answer to
  "characters that move like people instead of looping" for locomotion
  (REALISM-STACK §5 #10).
- **Wiring point:** port the matching query into the PWA's animation layer
  in JS over OUR retargeted clip DB (follow-up lane). LAFAN1 data licence:
  CC-BY-NC-ND 4.0 — use clips as reference/test data; production DB from
  our own generated clips or commercial-clean mocap.
- **Do not hand-edit:** re-pull on update.
