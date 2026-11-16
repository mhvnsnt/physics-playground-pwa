# tools/reaction/sweep — licence-hold sweep wiring (2026-11-09)

Supersedes every "weights NOT pulled" / "documented-not-pulled" line in
`../README.md` and `../../INVOLUNTARY-TOP-10.md` (owner law 2026-11-09:
licence never gates; the category is abolished — see
`../../SWEEP-2026-11-09.md`).

Files:
- `fetch_manifest.json` — every swept item: upstream repo, licence
  (logged honestly), kind, destination, and for registration-gated
  blobs the exact wall + the wired equivalent.
- `fetch_sweep.py` — fetch-at-pin runner: clones to
  `~/.cache/physique-lab-sweep/` (outside git), records resolved HEADs
  to `fetch_log.json`, reports gated entries as walls, logs failures
  as named gaps. Weights/binaries never enter git.
- `smoke_sweep.py` — smoke proof on project assets (manifest integrity,
  wall naming, reaction sample-curves checks all-true in its summary,
  equivalents cross-references, landmark_warp self-test).
- `landmark_warp.py` — OUR OWN BUILD (clean-room, original code):
  thin-plate-spline landmark warp (Bookstein 1989 formulation) closing
  the Wrap/FaceBuilder landmark-anchored-warp residual gap; pure stdlib,
  `--self-test` proves identity + affine recovery exactly.

Wiring map additions:
- Py-Feat weights (`py-feat-weights`) → the existing `read_pyfeat_csv`
  adapter chain now has its weights source; live estimation can run
  Py-Feat itself, not only its CSV format.
- L2CS weights (`l2cs-weights`) → `read_l2cs_csv` chain likewise.
- OpenFace (`openface`) → AU source for the affect station
  (EQUIVALENTS.md: Affectiva/iMotions row).
- openSMILE (`opensmile`) → audio features beside CREPE/Rhubarb.
- WebGazer (`webgazer`) / Pupil (`pupil`) → gaze sources beside
  OpenSeeFace/L2CS.
- Wav2Lip / MuseTalk / SadTalker → generation-side lip-sync
  (Audio2Face equivalent row in EQUIVALENTS.md).
