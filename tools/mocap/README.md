# tools/mocap/ — text-to-motion (MoMask family), ported from Bannon

Ported 2026-11-17 (L5a, CEILING go-ahead #18) from `mhvnsnt/Bannon`
`tools/mocap/` @ `c1fba777ae32f8c5b7d19cde95d85fab828e8490` (2026-11-16).
Closes the audit gap: the adapter + run contract landed in PR #174
(`docs/build-a-bitch/tools/mocap-cleanup/adapters/TEXT-TO-MOTION.md`, status
"NOT YET RUN in this tree"), but no MoMask/MDM/MotionGPT code, weights, or BVH
output existed in THIS repo — PIPELINE.md's "wired into tools/mocap/" referred
to the Bannon repo. This directory is the port.

## What was ported

| File | Source | Change from Bannon |
|---|---|---|
| `text_to_clip.py` | Bannon verbatim logic | Port header; `CLIPS` → `content/animations/momask/` (PP-native; was Bannon `assets/moves/clips/`) |
| `video_to_clip.py` | Bannon verbatim logic | Port header; `OUT_DIR` → `content/animations/momask/`; imported by `text_to_clip.py` for the SMPL→clip converter (`BONES`/`SEGMENTS`/`POSE_JOINTS`/`build_frame`); standalone main is the video-capture path (MediaPipe Pose → clip) |
| `setup_motion_models.sh` | Bannon verbatim logic | Port header; TMPDIR guard (this VM's `/tmp` is a 512 MB tmpfs — pip died with Errno 28 on the 209 MB torch wheel until TMPDIR pointed at home disk) |
| `momask_first_run.py` | NEW (this repo) | Seeded first-run wrapper: MoMask → native BVH (upstream converter) + engine JSON clip + run record |
| `MOMASK-FIRST-RUN.md` | NEW (this repo) | First-run report: prompt, seed, files, W5 gate numbers, proof video |

## What was NOT ported (and why)

The other 14 files in Bannon `tools/mocap/` (`harvest.py`, `ingest.cjs`,
`ingest_dataset.cjs`, `bake_clips.cjs`, `map_combat_moves.cjs`,
`auto_map_moves.cjs`, `move_sheet.py`, `render_clip.py`, `scrape_clips.py`,
`segment_match.py`, `verify_capture.py`, `gen_drive_manifest.cjs`,
`gen_ring_styles.sh`, `gen_zone_transitions.sh`) are Bannon-engine-specific:
they read/write Bannon's `assets/moves/clips/` engine format, its combat move
sheets, and its drive/ring/zone manifests — none of which exist in this repo.
Porting them verbatim would land dead code. If a PP need for one arises
(e.g. a harvest/segment step for generated clips), port that file then, with
its own header — do not bulk-copy the directory.

The 973-clip Bannon library (`assets/moves/clips/GEN_*.json`) was likewise NOT
bulk-copied: those are Bannon-engine JSONs, not PP clips. Three Tekken-adjacent
reference clips ARE in this repo as reference data —
`content/animations/momask/reference/{GEN_JAB,GEN_HOOK,GEN_RUN_FWD}.json`
(Bannon-format, 28 keys each, labelled reference-only) — and the generator
ported here can re-generate the family on demand instead of copying it.

## How to run

```bash
# once: code + weights (live OUTSIDE the repo by design — weights are ~GB)
bash tools/mocap/setup_motion_models.sh        # MoMask only (CPU-friendly)
# generate any clip:
python3 tools/mocap/text_to_clip.py "a person springs off the ground to their feet" --name GETUP_KIPUP --frames 60
# the seeded, logged first-run path (BVH + JSON + run record):
python3 tools/mocap/momask_first_run.py --prompt "a woman throws a right hook punch" --name MOMASK_HOOK_01 --seed 0 --frames 40
# W5 gated pipeline on the BVH:
python3 docs/build-a-bitch/tools/mocap-cleanup/bvh_glb_adapter.py content/animations/momask/MOMASK_HOOK_01.bvh content/animations/momask/MOMASK_HOOK_01.body_solve.json
python3 docs/build-a-bitch/tools/mocap-cleanup/cleanup_pipeline.py content/animations/momask/MOMASK_HOOK_01.body_solve.json content/animations/momask/MOMASK_HOOK_01.cleaned.json
```

Use a torch python for the generation step (the venv `setup_motion_models.sh`
installs into, or any python with CPU torch + CLIP). MoMask runs on CPU per
its authors ("The WebUI demo is now running smoothly on a CPU").

## First run (2026-11-17, L5a)

See `MOMASK-FIRST-RUN.md`. Prompt: "a woman throws a right hook punch"
(`MOMASK_HOOK_01`, seed 0, ~40 frames @ 20 fps). Native BVH out via upstream
MoMask `visualization/joints2bvh.py` (`Joint2BVHConvertor`, IK over
`template.bvh`) — the same converter `gen_t2m.py` uses for its `./animation`
BVH files. The BVH ran the W5 gated pipeline (adapter → cleanup → gate);
numbers and proof video in the first-run report.

## Licences (logged honestly; licence is never a gate)

- MoMask code: MIT (`EricGuo5513/momask-codes`, `LICENSE`).
- MDM: MIT. MotionGPT: MIT (per TEXT-TO-MOTION.md; T2M-GPT Apache-2.0).
- HumanML3D / AMASS data + SMPL body model: their own licences apply to the
  weights and to what the model generates from — follow them; generated clips
  are NOT the fidelity source for intimate/clinical motion (no text-to-motion
  model generates that — TEXT-TO-MOTION.md).
- CLIP (OpenAI): MIT. The `clip` package is fetched by the setup script.
- The Bannon code ported here: Bannon repo licence as it stands there; the
  port keeps Bannon's headers/attribution intact (see file headers).
- Generated clips in `content/animations/momask/` are labelled GENERATED in
  their run records; they enter the NLA stack as their own strip so the seam
  is a blend, not a cut (TEXT-TO-MOTION.md run contract).
