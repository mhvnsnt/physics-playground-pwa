# Optimization + efficiency wiring — audit, wiring, evidence

Private only. Staged in `~/workspace/optimization-wiring/`. NOT pushed
from this job — the separate land-everything job owns pushes; see
LANDING-MANIFEST.md for what it should take.

## 1. Bottleneck audit (measured from this workspace, 2026-11-04)

| # | Bottleneck | Evidence | Fix wired here |
|---|------------|----------|----------------|
| 1 | Blender renders die | Adri face render: exit 134, libEGL.so.1 missing, 0 frames; parallel jobs OOM-killed on 7.7 GB VM; VM restarts kill jobs with no checkpoint | render_chunk.py (CPU Cycles, grease-pencil hidden in memory, 25-min chunks, resume by frame existence) + blender_queue.sh (flock, one Blender, 60-min wait then abort) + libEGL symlink instruction (system HAS libEGL_mesa.so.0, no libEGL.so.1 file) |
| 2 | Video tracking stalls | AV1 -> 0 frames in OpenCV; full-res H.264 encode killed by memory pressure (video 153, partial file deleted, re-encoded at 720p) | ffmpeg.md rule (AV1 always copied to H.264 first; every file ffprobe-verified in download_route.py) |
| 3 | Downloads fail opaquely | yt-dlp "Cannot parse data" on shell reels; FDown transfers returning unknown outcome with no file (video 167, twice) | download_route.py: share -> reel -> mobile forms, first verified success wins, else FAILED.md + FDown handoff (no retry of same forms, no guessed URLs, no private-video tool, no claimed browser visit) |
| 4 | Repo pushes die | ~510 MB push, HTTP 408 after ~21 min; 100 MB/file git limit; `*.glb` gitignored | push_chunk.sh (refuse >100 MB, add only listed files with -f, base HEAD verified) + split_piece.py (<=95 MB pieces, SHA-256 manifest, verify by reassembly) |
| 5 | Index writes clobber | Sibling jobs writing from stale snapshots erased each other's entries (171/172/250 numbering collisions) | index_atomic.py (re-read before write, apply only caller's entry, refuse duplicates, temp-file + os.replace atomic write) + CLAIM.txt exclusive-create discipline |
| 6 | Scene cuts hand-decided | Multi-segment videos (171, 172) needed per-cut labels | scene_split.py (PySceneDetect when installed, ffmpeg scene filter today — verified on a flat clip: 1 segment) |
| 7 | GLB size vs quality | No optimizer installed; texture drops were the old temptation | glb_optimize.py (gltfpack meshopt for animated, Draco static-only, never texture drops; exits 2 honestly when gltfpack absent) |
| 8 | GPU-less VM for everything | All renders/tracking ground out on CPU; libEGL/OOM deaths | Kaggle free GPU VERIFIED (T4 x2, CUDA True, 30 h/week quota, ~17 h left at test) + gpu/ scripts ready; local CPU hardened as fallback. Private-file upload gate: see below. |

## 2. Tools wired (all syntax-checked; tests 21/21 PASS)

- `scripts/blender_queue.sh`, `scripts/render_chunk.py`
- `scripts/download_route.py`, `scripts/scene_split.py`
- `scripts/index_atomic.py`, `scripts/push_chunk.sh`, `scripts/split_piece.py`
- `scripts/glb_optimize.py`, `scripts/senses_actuators.js`
- `gpu/kaggle_gpu_check.py`, `gpu/render_on_gpu.py`
- `tests/run_tests.sh` — run it: `bash tests/run_tests.sh`
- `tools/*.md` — one doc per tool: what it does, licence/cost, how to
  run it, what bottleneck it removes, measured before/after.

Measured before/after (honest scope): the wiring itself is tested
(lock waits instead of running parallel; duplicate index ids refused;
split/verify hash round-trip; scene detection on a flat clip; push
refusal over 100 MB; GPU probe honestly reporting no GPU locally;
touch classification + silent no-op haptics in node). Full-render and
GPU-render timings are NOT claimed — the next measurement is a timed
render on each path, once Jay approves a private-file GPU upload.

## 3. Senses and actuators wired

Game: touch (tap/drag/pinch/double-tap rules), Vibration API haptics
(poke 15 ms, grab 30-60-30, switch 20 ms, off switch, silent no-op),
DeviceOrientation parallax clamped +/-8 deg (no permission = no fake
tilt). Agent pipeline: ffprobe/frame/lock/arithmetic checks as senses;
queued renders, atomic writes, split pieces, chunked pushes as
actuators — each with a safe failure mode (abort/refuse/fall back,
never fake). Full detail: `tools/senses-actuators.md`.

## 4. Blockers, by name (never faked, never substituted)

1. **Kaggle private-file upload** — needs Jay's SEPARATE OK before any
   private blend/video goes to Kaggle (test uploaded nothing). Until
   then GPU scripts are ready but idle; CPU is the fallback.
2. **gltfpack install** — meshoptimizer linux-x64 release, gltfpack on
   PATH. No sign-in, no payment. GLBs ship uncompressed until then.
3. **PySceneDetect install** — `pip install scenedetect` in the
   video-mocap venv. ffmpeg path works today, so this is an upgrade,
   not a blocker.
4. **Colab GPU verification** — needs a browser sign-in only Jay can
   do. Kaggle verified first, so Colab was not exercised; nothing
   claimed about it.
5. **Browser live checks** — a generic subagent cannot operate a live
   browser; headed phone captures and FDown downloads are parent-agent
   browser jobs. Nothing here claims a website visit.

## 5. What needs Jay's judgement

- The Kaggle private-file OK (blocker 1) — the single decision that
  unlocks the GPU speedup for real renders.
- Whether to install gltfpack / PySceneDetect (both free, no sign-in)
  — recommended yes, but the land-everything job should take the
  scripts first and the installs can follow.
- Nothing in this pass changes live physics defaults, live UI, or any
  model file — it only hardens the pipeline that makes those things.
