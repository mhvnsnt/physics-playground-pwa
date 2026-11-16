# Render stack — Physique Lab's own video renderer

Owner requirement (2026-11-09): this repo must be able to produce
high-quality videos **fast, from inside the repo**, without depending on
outside workers. This folder is that stack: a pinned Blender, two render
tiers, chunked/resumable rendering, verified assembly, and a GPU dispatch
route for production-length work.

## Layout

```
tools/render/
  blender-pin.json     the pinned Blender: version, official URL, SHA-256
  bootstrap.sh         fetch + hash-verify + unpack Blender into vendor/
  render.py            chunked, resumable frame renderer (both tiers)
  assemble.py          ffmpeg assembly + ffprobe verification of outputs
  scenes/
    make_smoke_scene.py  builds the neutral smoke scene (primitives only)
  kaggle/              GPU route: kernel + dispatch (see kaggle/README.md)
  proof/               committed smoke outputs + measured timings
  vendor/              the fetched Blender (gitignored — never committed)
```

## Why the binary is not in the repo

Committing a ~280 MB binary is not the industry pattern and would bloat
every clone. The pattern is: **pin the exact version, pin its SHA-256,
fetch it with a script, refuse to run on a hash mismatch.** The pin
(`blender-pin.json`) was taken from a download whose MD5 matches the value
Blender publishes for the file in its own `blender-4.0.2.md5` checksum
listing. A second copy also lives in the owner's tools archive (GitHub
release `tools-archive-2026-10-31` on `mhvnsnt/western-heart`) as a fallback
source. Blender is GPLv3 software.

## Quick start

```bash
cd docs/build-a-bitch/tools/render
./bootstrap.sh                      # once: fetch + verify + unpack Blender
python3 render.py --scene path/to/scene.blend --tier eevee \
    --out out/draft --start 1 --end 96 --xvfb
python3 assemble.py --frames out/draft --fps 24 --out out/draft.mp4
```

On the owner's VM, Blender needs a virtual display: pass `--xvfb` to
`render.py` (it wraps Blender in `xvfb-run -a env -u PYTHONPATH`, the
combination this VM requires) or run the whole command under `xvfb-run`.

## The two tiers

| Tier | Engine | Settings | Use it for |
|---|---|---|---|
| `eevee` | EEVEE | 64 TAA samples | drafts, layout, animation checks (fast on any GL-capable host; on this VM it runs on software GL — see measured timings) |
| `cycles` | Cycles | 128 samples + denoising, GPU (OPTIX/CUDA) when visible, else CPU | final quality — the frames that ship |

Same scene, same frame range: pick the tier, nothing else changes.

## Resumable by design

`render.py` renders in chunks (default 8 frames) and writes
`render_state.json` after every chunk. A frame that already exists as a
valid PNG is never re-rendered. Kill the run, lose the machine, hit a
quota — re-running the same command picks up at the first missing frame.
No restart-from-zero, ever.

## Assembly is verified, not trusted

`assemble.py` encodes with ffmpeg (libx264, yuv420p, faststart) and then
probes the result with ffprobe: codec, dimensions, fps and the **exact
frame count** must match the rendered sequence or the command fails. A
video is done when the probe says so, not when the renderer says so.

## Production speed: the Kaggle route

Local CPU Cycles is the slow lane. For production-length final renders,
`kaggle/` dispatches the same pinned Blender to the owner's Kaggle GPU
(T4-class, 30 h/week account quota), chunked the same way, frames pulled
back and assembled locally with the same `assemble.py` verification. See
`kaggle/README.md`.

## Smoke proof (measured, not promised)

`./smoke_test.sh` builds a neutral primitives scene (no characters),
renders 24 frames at 640×360 through **both** tiers, assembles and
ffprobe-verifies both MP4s, and writes the timings to `proof/timings.json`.
Measured on the owner's VM (shared 1.5 vCPU, no GPU) on 2026-11-09:

| Tier | Frames | Render time (sum of chunks) | Per frame |
|---|---|---|---|
| EEVEE draft | 24 | 1412.9 s | 58.9 s |
| Cycles final (CPU) | 24 | 5055.4 s | 210.6 s |

Outputs: `proof/smoke_eevee.mp4`, `proof/smoke_cycles.mp4`,
`proof/timings.json`. Cycles on the Kaggle GPU is the production number
that matters for long work; the CPU figure above is the honest local floor.
