# L5a close-out report — mocap hardening (2026-11-17)

Lane L5a (CEILING-COMPLETION), successor lane L5a4 landing.
Repo: mhvnsnt/physics-playground-pwa. Base: main `2153d361` (PR #240).

## What this PR closes

- **C-31 — SmoothNet first run: CLOSED.** Bake-off RAN on both clips with the
  AIST-VIBE-3D checkpoint (11,103,523 B, sha256
  `e466a6a697709a0b1c8644467f99de3b2923b09a8d889316b5c25a7daa297635`,
  re-verified 2026-11-17). Verdict: SmoothNet wins jerk on 10/10 signals but
  loses amplitude on 9/10 — it over-flattens. Pipeline stays One Euro +
  plant-aware SavGol; SmoothNet only for ankR-class cases where amplitude
  loss is acceptable. Landed records:
  `docs/build-a-bitch/tools/mocap-cleanup/proof/waddle_body_solve.json.bakeoff.json`
  and `.../lafan1_walk1_body_solve.json.bakeoff.json`, plus the updated
  `adapters/SMOOTHNET.md` (status RAN, both tables, supersedes the old
  doc-only 2026-11-16 table, whose numbers were never backed by a landed
  JSON). Waddle (188f @ 29.97, raw MediaPipe world landmarks): SmoothNet
  jerk root 0.11 / ankL 18.4 / ankR 20.6 / kneeL 9.8 / kneeR 11.0, retention
  0.442 / 0.811 / 0.918 / 0.803 / 0.884. LAFAN1 walk (180f @ 30): jerk
  6.5 / 24.2 / 25.7 / 16.4 / 17.9, retention 0.366 / 0.831 / 0.836 /
  0.808 / 0.815.
- **C-32 — retarget AMP default OFF: CLOSED.** `tools/roster/retarget_inject.py`:
  `--amp` / `--allow-secondary` opt-in flags; default is now primaries-only,
  no amplification, no invented secondaries. Regression test
  `tools/roster/test_retarget_inject_noamp_default.py` (synthetic GLBs):
  DEFAULT 20 channels primaries-only, secondary=0, head 1.000 deg;
  `--amp` head 2.800 deg; `--allow-secondary` 31 channels / 11 secondaries.
  CONTROL: the old file FAILS the same test (default 31 channels,
  11 secondaries, head 2.800 deg — defect reproduced).
- **Go-ahead #7 — Rokoko Blender addon: CLOSED (verified under Blender 4.0.2).**
  `tools/blender/rokoko-studio-live-blender/` — 63/63 files, 2,508,809 B,
  upstream Rokoko/rokoko-studio-live-blender master @ `a0741767`, release
  1.4.4, LGPL-3.0. Verification record
  `tools/blender/ROKOKO-VERIFY-20261117.json` (pass: true): addon enables,
  operators `rsl.build_bone_list` / `retarget_animation` / `receiver_start` /
  `detect_actor_bones` registered; Build Bone List 19/19 pairs correct;
  Retarget Animation FINISHED, target action "SourceSwing Retarget",
  79 fcurves, 76 moving, frames 1–24. Honest limits: live Studio stream NOT
  verified (no Studio/account in this lane — receiver operator registered
  only); first install attempt from bare `__init__.py` copies only that file
  — ZIP install is the official flow (recorded in `verify_rokoko_addon.py`).
- **Go-ahead #18 — MoMask: PORT LANDED, first-run execution PENDING (not in
  this PR).** `tools/mocap/` ports Bannon's `text_to_clip.py`,
  `video_to_clip.py`, `setup_motion_models.sh` (verbatim logic, port headers,
  Bannon @ `c1fba777ae32f8c5b7d19cde95d85fab828e8490`) plus the new seeded
  wrapper `momask_first_run.py` and `README.md`; reference clips
  `content/animations/momask/reference/GEN_JAB|GEN_HOOK|GEN_RUN_FWD.json`.
  The first run itself is NOT in this PR: the 2026-11-17 run was OOM-killed
  at ~3.2 GB available memory (pid 45714, no BVH output — the log's trailing
  `MOMASK-FIRST-RUN-DONE` echo runs regardless and is misleading). Memory
  has stayed below the ~3.5 GB re-run gate since (1.4–2.4 GB available while
  sibling lanes render). The re-run is armed and will land as a follow-up PR
  with the W5 gate + proof video (Blender + Rokoko retarget onto Megami).
  Ready state verified 2026-11-17: CLIP ViT-B/32 weights good
  (353,976,522 B, sha256
  `40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af` — do NOT
  re-download); MoMask upstream clone + `checkpoints/t2m` weights present;
  torchvision stub REQUIRED (torchvision 0.29.2 incompatible with torch
  2.15, nms op missing — plain `import clip` crashes); torch 2.15.0+cpu in
  venv; deps check `MOMASK-DEPS-OK`.

## Licences (logged honestly; licence is not a gate)

SmoothNet Apache-2.0 (code + checkpoint). Rokoko addon LGPL-3.0.
MoMask MIT; HumanML3D/AMASS data licences apply to the weights and the
generated motion's training data. Bannon port files carry their source
headers. No paid product is vendored — capability is built our way.

## Payload

84 files (this report included): 81 new, 2 updated (`adapters/SMOOTHNET.md`,
`tools/roster/retarget_inject.py` — both diffed against live main before
landing; nothing already on main was re-PR'd identically). Full sha256
manifest was verified against main after merge (see lane checkpoint).
