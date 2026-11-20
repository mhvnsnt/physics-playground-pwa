# Vendored: OpenFace 2.2.0 — LICENCE FILES ONLY (Bucket C)

- **Package:** `OpenFace` 2.2.0 — `TadasBaltrusaitis/OpenFace`, HEAD `3d4b5cf8d96138be42bed229447f36cbb09a5a29`.
- **Licence: ACADEMIC / NON-PROFIT NONCOMMERCIAL RESEARCH USE ONLY — Bucket C.** `OpenFace-license.txt` + `Copyright.txt` read verbatim and vendored here. No distribution, copy, or sublicense; derivatives owned by the licensor; commercial licence via CMU Flintbox. **DO NOT vendor OpenFace code or models. This folder holds licence files ONLY plus an inventory of the AU predictor files that exist upstream.**
- **Files + sha256:**
  - `AU_PREDICTORS.txt` — 8,760 B — `a079da29afdbe009511b08cedecfd70750cdd622ca88c77bc71cd35e6c4b7966`
  - `Copyright.txt` — 3,910 B — `8ebff91fda1d689f445264e37246afc56465b8beef2a316bf5d8516d7fb76e6e`
  - `OpenFace-license.txt` — 7,450 B — `36c3769073a6d4abc55c28d7265aa68ade9f5add076cd5f08972f92c9438b608`
- **AU predictor inventory (`AU_PREDICTORS.txt`, 127 lines):** the 2.2.0 tree ships AU predictors under `lib/local/FaceAnalyser/AU_predictors/` (same licence) — `svm_combined/*.dat` (static + dynamic SVMs for AUs 1, 2, 4, 5, 6, 7, 9, 10, 12, 14, 15, 17, 20, 23, 25, 26, 28, 45), `svm_disfa/`, plus `AU_all_best.txt` / `AU_all_static.txt` / `AU_DISFA_best.txt` / `AU_DISFA_static.txt` and the PDM files. There is NO `AU_BS_model` file in the 2.2.0 tree. The inventory is a file LIST, not the files themselves — the `.dat` models are NOT in this repo.
- **Harness-only pull:** any use of OpenFace runs against a local upstream checkout / the Windows release binaries (`OpenFace_2.2.0_win_x64.zip` — releases are Windows binaries only) OUTSIDE this repo. The harness in `docs/build-a-bitch/face-tools/` documents the invocation; nothing here executes OpenFace.
- **NOT vendored (by licence):** all C++ source, all `.dat` models, all executables, all sample videos.
- **Role:** reference AU (Action Unit) ground truth for facial-expression / blendshape validation — the AU set OpenFace predicts is the cross-check for the MediaPipe + 3DDFA blendshape outputs.
- **Status: VENDORED (licence + inventory only), NOT WIRED, by design.**
