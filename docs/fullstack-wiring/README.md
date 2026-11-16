# Full-stack wiring — research + wiring for Jay's 2026-11-04 order

Staged only. Nothing pushed, no live file touched, no Blender render run.
Landing follows this staging verification, via the land job (see
LANDING-MANIFEST.md). "Land them and wire them up" is honoured as:
research -> stage -> verify -> land. Nothing in this folder is claimed
landed or rendered.

## What Jay ordered (2026-11-04)

Research ALL of the mature faces/looks/actions, solo acts, penetrative
acts, and oral activities (incl. lemons-in-mouth fill/hold/drop); find
video references VERTICAL and HORIZONTAL to mocap and study in ALL
possible ways; answer whether jiggle, volume, and mass can be mocapped;
rank the TOP 10 full-stack softwares/projects that do it best; land
them and wire them up. Free tools only.

## What is here

| File | What it is |
|---|---|
| `VIDEO-REFERENCES.md` | Orientation audit (ffprobe, 278 folders) + per-group best references + the ten study angles + the OWED list |
| `JIGGLE-VOLUME-MASS.md` | The verdict (jiggle = proxy yes, tissue no; volume = relative proxy only; mass = no from pixels) + the worked video-152 example, recomputed |
| `TOP10.md` | Ranked top 10 with licence + cost + coverage scores + the blocked list |
| `PIPELINE.md` | The unified pipeline: capture -> track -> study -> jiggle/volume/mass -> retarget -> phone, with every tool's plug-in point |
| `config/tools.json` | Machine-readable registry of the 10 tools (licence, cost, coverage, wiring, limits) |
| `config/blocked.json` | Paid / gated / licence-banned items, with reasons — never pulled |
| `scripts/jiggle_volume_mass.py` | The estimator (tested): detrended jiggle + volume proxy + mass refusal-with-formula |
| `scripts/check_orientation.py` | Merges the orientation audit files, prints counts |
| `scripts/depth_proxy.py` | Depth stub: refuses non-small variants (exit 2), refuses to fake output when uninstalled (exit 3) |
| `scripts/install_free_tools.sh` | Free-only install script (syntax-checked; mmpose step is install-only, cross-check is a later job) |
| `scripts/audit_orient.py`, `scripts/audit_orient_par.py` | The audit scripts that produced the orientation counts |
| `orientation_audit.jsonl`, `orientation_audit_par.jsonl` | Raw ffprobe audit rows (merged, deduped by video) |
| `tests/test_fullstack.py` | 9 tests, all passing, no Blender, no rendering, no network |
| `LANDING-MANIFEST.md` | Per-file bytes + SHA-256 + licence + what-it-is / what-it-is-NOT, for the land job |

## Builds on (not a redo)

- `~/workspace/mature-faces-actions/CATALOG.md` — 31 face/head entries
  (21 tracked, 6 authorable, 4 owed).
- `~/workspace/mature-faces-actions/ACTS-CATALOG.md` — 40 motions + 1
  method (6 tracked, 22 authorable, 12 owed). Combined mature catalog:
  71 entries (27 tracked, 28 authorable, 16 owed).
- `~/workspace/mature-faces-actions/COVERAGE.md`, `SOURCES.md`.

## Headline results (detail in the docs)

- Orientation: of 147 library folders with a video file, **145 portrait
  (98.6%), 1 landscape (video 165, contents unknown, 2h25m — probe
  before any mocap), 1 square (video 051)**. 131 folders hold no mp4
  yet (failed/in-flight) — orientation unknown, not counted.
  Landscape act clips are OWED: the library has essentially no
  horizontal room for two-person, kneeling+face, or arching+face work.
- Jiggle: real as a proxy (~1% width oscillation in the video-152
  sway, ~1 Hz rhythm), NOT tissue displacement. Volume: relative
  proxy only (11.6% IQR swing inside one sway = viewpoint, not
  volume). Mass: NOT computed from pixels — formula + relative rule
  only, until a calibrated volume exists.
- Top 10: MediaPipe (Apache-2.0) first, Blender + Wiggle Bones second,
  Three.js PWA third, Unreal + Chaos + MetaHuman fourth (Jay's engine
  lane, no Unreal build on this VM), then RTMPose, Depth Small,
  Godot + Jolt, OpenCV/ffmpeg/PySceneDetect, CMU + Quaternius, MPFB2 +
  GNM. No single tool does it all; the stack IS the combination.
- Hard blocker found and recorded: **SMPL/SMPL-X's model licence
  explicitly prohibits pornographic use** — it cannot be the body
  model for this adult project, however good its code is (MIT).
  Rokoko paid tiers + suit, OpenPose (NC), Depth Base/Large/Giant
  (NC), Mixamo redistribution, and BP4D's $400 fee are likewise
  blocked/gated, with reasons in `config/blocked.json`.

## Tests

```
cd ~/workspace/fullstack-wiring && python3 tests/test_fullstack.py
# Ran 9 tests — OK (sine frequency recovery, flat series, outlier
# counting, volume-proxy relativity, registry completeness + free-only,
# blocked-list reasons, pipeline stage coverage, install-script syntax)
```

## Deliberately NOT in this package (land job: do not add these)

- No paid tool, no paid dataset, no fee-gated download.
- No SMPL/SMPL-X model or output for adult content.
- No OpenPose, no Depth Anything Base/Large/Giant.
- No pornographic material, no scraped content, no guessed URL.
- No Blender render, no live-file change, no in-flight partial
  (the 131 no-mp4 folders are not referenced as content).
- MMPose/RTMPose and Depth Small weights are NOT installed by this
  job (install script provided; first-use cross-check is a later job
  with its own report — never claimed as done here).
