# Landing manifest — full-stack wiring package (STAGED, not yet landed)

Staging verification for the land job. Landing follows this staging
verification, per the staged-then-land rule: the land job takes ONLY
the files below, verifies each SHA-256 after checkout, and lands them
as docs/scripts under the repo's docs + tools layout (exact repo paths
are the land job's call — this manifest pins content, not destination).
Nothing in this package is claimed landed until the land job reports
its commit. Nothing here was rendered in Blender, and no live file was
touched by this job.

Source folder: `~/workspace/fullstack-wiring/`
Total: 16 files, 98,866 bytes (all text/code — no video, no binaries,
no model files, so no split-piece handling is needed).

Licence note for the whole package: all files below are own work
(research docs, own code, ffprobe output rows) written for this
project. Third-party tools themselves are NOT bundled here — only
their names, licences, and install wiring (config/tools.json,
scripts/install_free_tools.sh). Each third-party licence must be
re-checked at pull time; terms change.

## Files to land

| File | Bytes | SHA-256 | What it is |
|---|---|---|---|
| VIDEO-REFERENCES.md | 10926 | b30a3181293620b340f2a394dd917cd9184a11dedbe85a6bee208d802151743a | Orientation audit + per-group references + OWED list |
| JIGGLE-VOLUME-MASS.md | 8091 | e7235ec5d374945bfa3375f8a24eb52db5e14e198fe1fa57b2eb4944b2a5af63 | Jiggle/volume/mass verdict + video-152 worked example |
| TOP10.md | 8195 | 2fcfa568505a2b229b43d3c238cd4e686dc70477f484f8722c731d40c69c1dfd | Ranked top 10, licence+cost, blocked list |
| PIPELINE.md | 7555 | eef29ecdc3b0428e3a8daa0e3a4daf99f122caf102835c9e3a1e3b07c4dc6ba3 | Unified pipeline, tool plug-in points, standing limits |
| README.md | 5269 | 014fdab6514284c00f6708a4dd197a1b2043bb32fbd25274a04d7cf73d8f112c | Package readme + headline results |
| config/tools.json | 10119 | 40eb5c4fabe0b34c75bb4307ffef24c92b4abd22da3a2ac69c25fbeeeb115eeb | Top-10 registry: licence, cost, coverage, wiring, limits |
| config/blocked.json | 3282 | e36081254b203228ea9fbfbda9b23f1a207f8b054c47454395d6b4aacfe107b5 | Paid/gated/licence-banned items with reasons |
| scripts/jiggle_volume_mass.py | 5879 | 348537373d0ff096587ecf36dd8bf9e1781aed3d98ac15c9c18cc5abb1efbd43 | Jiggle + volume-proxy estimator, mass refusal-with-formula |
| scripts/check_orientation.py | 1632 | 21b20fbb560a9bedbc1744f47ff1ba98fed76e587dcd82460c5e595d123ae2fd | Orientation audit merger + counts |
| scripts/depth_proxy.py | 1815 | e2e8ae06ec3eca6881695a0d5577de468d1160cbd9e5d0c2a0814602666920d6 | Depth wiring: refuses non-small variants, refuses to fake output |
| scripts/install_free_tools.sh | 2600 | 048b52bb50b56a161774acf80ff6cbb0349c42687870b12f4836ed6366152de0 | Free-only install script; mmpose step install-only |
| scripts/audit_orient.py | 1599 | cdc75734f4bcd7d931edc9fc243b116d8c9d695253495050eabe1ca19eff0729 | Sequential ffprobe orientation audit (evidence) |
| scripts/audit_orient_par.py | 1968 | 2f216df85531ca2267117ca3af44097156a4d6873ca5e6df171691879763b713 | Parallel ffprobe orientation audit (evidence) |
| orientation_audit.jsonl | 17891 | 8358450fbdc65b15964a3498c5a5a4a49fa0cc78e9f9f58bcd7f27b49011e02c | Orientation rows, sequential run |
| orientation_audit_par.jsonl | 8447 | 8cbda123f5efbd83b20442d3913489e2cd58ed061c74ccdfb41e98daa1a2cd87 | Orientation rows, parallel run |
| tests/test_fullstack.py | 3598 | 7b347e7b1a066bda6906563ca69b67886b8e1981ae0192dca3c24f3dc44ba2ea | Package tests: 9 tests passing, no Blender, no rendering, no network |

## What this package is NOT (do not add at landing)

- NOT a Blender render, NOT a video file, NOT a mocap CSV, NOT a model
  file. No .blend, .glb, .mp4, or .task file is in this package.
- NOT a paid tool, NOT a paid dataset, NOT a fee-gated download.
- NOT SMPL/SMPL-X (model licence bans pornographic use — blocked),
  NOT OpenPose (NC licence), NOT Depth Anything Base/Large/Giant
  (CC-BY-NC-4.0), NOT Rokoko paid tiers/hardware, NOT Mixamo clips
  (use-only, not redistributable), NOT BP4D ($400 fee, not approved),
  NOT CK+/DISFA (gated — pull only if an agreement allows).
- NOT an installed MMPose/RTMPose or Depth Small weights download:
  the install script is staged, the install + cross-check is a later
  job with its own report. Never mark those as installed from this
  manifest.
- NOT a claim that any video was newly downloaded or tracked by this
  job: the orientation audit reads existing files only (ffprobe),
  and the video-152 worked example recomputes existing CSVs only.
- NOT a mass figure: JIGGLE-VOLUME-MASS.md and
  scripts/jiggle_volume_mass.py deliberately refuse kilogram figures
  without a calibrated volume. Do not "complete" them with one.
- NOT the 131 no-mp4 folders: they are failed/in-flight folders with
  no video file, listed in the audit as unknown orientation — they
  are not content and must not be referenced as references.

## Verification performed by this job (land job: re-verify, do not trust)

- `python3 tests/test_fullstack.py` — 9 tests, OK (no Blender, no
  rendering, no network).
- `python3 scripts/jiggle_volume_mass.py <video152 body_params> --lo 70
  --hi 209 --fps 30` — runs clean; hip width residual std 2.74 px
  (~1.0%), dominant 0.93 Hz; hip-centre residual std 0.0007, 1.55 Hz;
  volume-proxy median 57,817 px^2, IQR/median 11.63%; mass NOT COMPUTED.
- `python3 scripts/check_orientation.py` — 278 folders seen, 147 with
  a file: 145 portrait, 1 landscape (video 165), 1 square (video 051);
  131 folders with no mp4 (orientation unknown).
- `bash -n scripts/install_free_tools.sh` — syntax OK.
- `scripts/depth_proxy.py --model depth-anything-v2-small` — exit 3
  (not installed, no faked output). `--model depth-anything-v2-large`
  — exit 2 (refused, NC licence). Both guards behave as designed.
- One early jiggle computation in this job was WRONG (NaN handling
  let mask glitches through differently) and was caught by
  cross-checking against the raw series, fixed with a counted
  median/MAD outlier rule, and re-run — the numbers in
  JIGGLE-VOLUME-MASS.md are the fixed run's numbers. The fix is
  recorded here so a re-check that finds the old numbers in shell
  history does not mistake them for the result.
