# qwenGPU wiring into Physique Lab — how it could help, and what it cannot do yet

Status: WIRED AS DOCS + REFERENCE-INTERPRETER TOOL ONLY.
The merged Qwen3.5-2B model is NOT running in Physique Lab.
Nothing below claims it is.

## The idea, in plain words

Today Physique Lab's physics numbers (jiggle stiffness 60,
damping 1.4, gravity -9.8; XPBD 12 / 0.12 / 0.8; frame data
startup/active/recovery; biomechanics saturation, heat,
heartbeat, breath) are computed by ordinary code — Verlet
rope and XPBD solvers in the lab, Blender bakes offline.
That code is exact and fast, and it stays the runtime.

qwenGPU points at a different future: exact computation
INSIDE a language model, not beside it. If a model could
run a small kernel exactly, then a chat/assistant step that
currently guesses a number ("about 60", "roughly 2 frames")
could instead launch a kernel and return the exact number,
with the execution log (EXEC/VAL/MEM tokens) as proof.
For Physique Lab, the useful kernels are tiny integer ones:

- Dot products and vector adds for bone offsets and
  retarget math (the 21-job universal bone map is rotations
  and a root/hip location — integer-scaled fixed-point
  versions of those are exactly the kind of small kernel
  this GPU can run: 4 lanes, 15 registers, 32 blocks).
- Saxpy / reduce / scan / histogram for summarising a
  pose track: hip-centre oscillation, frame counts,
  per-exercise splits, contact frames.
- Matrix products (up to 4x4 in the calc tool) for
  small transform chains.
- Atomic adds for counting / accumulating across blocks,
  e.g. how many frames a clip spends in a pose.

What it cannot do for Physique Lab today, honestly:
- No floating point. Real jiggle/softbody math is float.
  It would need fixed-point scaling (e.g. x1000) and a
  proof that scaling does not break the result — not done.
- 126 words of global memory, 128 threads max, 32 blocks
  max. A full character rig (246–1,111 bones) does not fit
  in one launch. It fits one small calculation at a time,
  not a whole frame of physics.
- 10–15 tokens per second. At tens to hundreds of tokens
  per launch, one exact number costs seconds. That is a
  research demo, not a 60 fps runtime. Physique Lab's
  Verlet/XPBD labs stay the runtime; qwenGPU would be a
  slow, exact checker, not a replacement.
- The 2B model's own CUDA writing is unreliable
  (4/5 first-try in the author's advanced-mode sample).
  Normal mode (ready-made kernels from `kernels/`) is the
  only mode to rely on, per the README itself.

## Wiring, step by step (what is done, what is next)

DONE in this push:
1. Docs: `docs/qwengpu.md` (what it is, exact repo,
   numbers, what was run) + this wiring doc.
2. Tool: `tools/qwengpu/qwengpu_reference_demo.py`
   — runs qwenGPU's own reference interpreter on dot,
   vadd, saxpy. Verified 3/3 PASS on this VM (see
   qwengpu.md). It refuses to run (exit 2, no fake
   result) if QWENGPU_DIR is not a real checkout.
   Run it with:
   ```
   QWENGPU_DIR=<qwenGPU checkout> \
     python3 tools/qwengpu/qwengpu_reference_demo.py
   ```

NEXT, on a machine that meets the requirements
(16 GB+ free memory, Python 3.11+, uv, just, clang
with NVPTX for advanced mode) — not on this VM:
3. `git clone https://github.com/vixhal-baraiya/qwenGPU`
4. `just setup` (installs torch, transformers, chipformer)
5. `just build` (downloads Qwen3.5-2B, compiles the GPU
   into it: `uv run python -m qgpu.merge models/Qwen3.5-2B
   build/merged-2b`)
6. `just check` (merged_check: Qwen text unchanged,
   kernels exact) — this is the gate. Do not claim a
   model run until `just check` passes on that machine.
7. `just chat` / `uv run python -m qgpu.bridge
   build/merged-2b "What is the sum of 12, 7, 30 and 5?"`
   — normal mode first, advanced mode only after that.
8. Only then, in Physique Lab: add a "Exact check"
   lab step that takes a small integer calculation
   (e.g. a frame-data advantage, a pose-track count),
   runs it through the merged model in normal mode,
   and shows the EXEC/VAL/MEM log beside the ordinary
   solver's answer. If they disagree, the ordinary
   solver wins until the discrepancy is explained —
   the model is the checker, not the authority.

NOT wired, and not claimed:
- No merged checkpoint, no model download, no chat
  integration, no float physics kernel, no per-frame
  use. Those need step 6 to pass first, on suitable
  hardware.

## How this sits with the rest of Physique Lab

- Physics runtime: Verlet jiggle (60 / 1.4 / -9.8) and
  XPBD softbody (12 / 0.12 / 0.8) in the labs — unchanged.
- Animation library: clips are labelled REAL /
  RETARGETED / AUTHORED — unchanged. A qwenGPU exact
  check would be a fourth label ("EXACT-CHECKED") only
  after step 6, never before.
- Anatomy: organ anchors are measured numbers from
  Z-Anatomy / AnatomyTOOL — unchanged. qwenGPU could
  one day check a small anchor calculation exactly;
  it does not replace a measured anchor.
- Licences: qwenGPU MIT, Qwenputer MIT, Qwen3.5
  Apache-2.0. Keep the credit line in qwengpu.md
  with any future use.
