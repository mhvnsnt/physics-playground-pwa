# qwenGPU — pulled in, wired up 100% (as far as this VM allows)

Plain version: qwenGPU is an experimental trick where a small
SIMT graphics chip is built directly into the weights of a language
model, so the model itself can run real CUDA programs, exactly,
instead of guessing the answer. It is research, not a fast runtime:
about 10–15 tokens per second on Apple silicon in the author's runs.

Source article (read 2026-11-03):
https://www.marktechpost.com/2026/11/01/qwengpu-simt-gpu-compiled-into-qwen3-5-2b-weights-runs-cuda/

Exact repo found via that article's GitHub link (not guessed):
https://github.com/vixhal-baraiya/qwenGPU
- Author: Vixhal (@TheVixhal)
- Commit checked out locally: e2695f6a0a818ebc68e2e14b6b990eddf04c51b3
  ("Demo: power-on sweep, larger chat text, lighter GIF")
- Repo state at read time: public, main branch, 7 commits, 77 stars,
  11 forks, 0 releases, created 2026-11-01
- Code licence: MIT. A checkpoint built with `qgpu.merge` is a
  modified Qwen3.5 model, so its weights fall under Qwen's Apache-2.0
  licence. No prebuilt checkpoint is published.

## What it is, measured from the repo (not from the article alone)

- Base model: Qwen3.5-2B, 24 layers, plus 45 compiled GPU layers
  in front of it = 69 layers total. Context 262,144 tokens.
- The GPU: a 4-lane SIMT machine, 15 registers per lane
  (16 rows per lane in the state, one always reads zero),
  a 4-stage pipeline, a 32-block program ROM, 126 words of
  global memory. Built only from Qwen3.5's own layer types:
  Gated DeltaNet linear attention and SwiGLU MLPs.
- How state works: in the circuit's heads the gate is held open
  and the write strength is 1, every key is one-hot, so each
  update overwrites exactly one row and a one-hot query reads it
  back. Each row is a memory cell. That state holds the program
  ROM, the registers, and global memory.
- What it supports: integer arithmetic, comparisons and
  predicates, divergent branches, loops, global and shared
  memory, `atomicAdd`, `__syncthreads()`, warp shuffles.
  Data type: 32-bit integers, two's complement, wrapping on
  overflow. No floating point. At most 128 threads per launch,
  in blocks of up to 32. Program size: 32 machine blocks.
- A launch, step by step: the host (not the model) compiles
  CUDA to PTX with clang, lowers PTX to machine blocks
  (`qgpu/lower.py`), and feeds program + inputs as tokens.
  Then the model writes the launch itself: each `EXEC(b, w)`
  token runs block `b` for warp `w` in one forward pass,
  `VAL` tokens carry register results, memory writes return
  as `MEM` records, until an end-of-launch token. The host
  reads results from the model's recurrent state and computes
  none of them. With `--check`, each launch is replayed on a
  reference interpreter and the model's tokens must match it
  exactly.
- The chat: two modes. Normal — Qwen writes arithmetic as an
  expression (`[1, 2, 3] @ [4, 5, 6]`) and each operation runs
  as a ready-made CUDA kernel from `kernels/`. Advanced —
  Qwen writes the CUDA kernel itself, guided by the qgpu CUDA
  reference (`docs/qgpu-cuda.md`) in its system prompt.
- Repo layout (verified by file listing): `qgpu/circuit/`
  (the GPU as transformer layers), `qgpu/ptx.py` + `qgpu/lower.py`
  (PTX parser / lowering driver), `qgpu/sim.py` + `qgpu/driver.py`
  (reference SIMT interpreter), `qgpu/merge.py` + `qgpu/overlay.py`
  (building a merged checkpoint), `qgpu/runtime.py` (launching
  a kernel and reading results back), `qgpu/cuda.py` +
  `qgpu/calc.py` (advanced / normal modes), `qgpu/bridge.py` +
  `qgpu/tui.py` + `qgpu/monitor.py` (chat / terminal app /
  GPU panel), `kernels/` (CUDA library + PTX tests),
  `docs/qgpu-cuda.md`, `tests/` (circuit, driver, runtime,
  kernel and app tests). Code size: `qgpu/*.py` + `qgpu/circuit/`
  = 6,333 lines. Kernel sources: 588 lines of `.cu` total.
- Related work, as stated in the article and README:
  Qwenputer (Divyansh Agrawal, MIT) — a 32-bit RISC-V CPU
  compiled into Qwen3.5-4B, 11 layers, used here as a library
  (the transformer compiler). Percepta (March 2026) — a
  WebAssembly interpreter built into a transformer with 2D
  attention heads.

## Numbers — all self-reported by the author, not re-measured here

- Every launch exact under `--check` replay.
- Reference interpreter matched a real NVIDIA Tesla T4 on
  49 of 49 test kernels.
- Text drift: merged model's next-token distribution within
  a KL of about 7e-4 of the original Qwen3.5-2B.
- Normal mode: 20 of 24 sampled chat questions answered with
  GPU-computed numbers.
- Advanced mode: 4 of 5 vector/matrix questions correct on
  the first try (dot product, matrix product, squared length,
  vector addition). The README warns a 2B model's CUDA is
  still unreliable; use normal mode for answers you rely on.
- Demo in the article: dot product [1,2,3] @ [4,5,6] = 32,
  written by the model in 47 tokens.
- Speed: 10–15 tokens per second on Apple MPS, bf16.
  This is a research demo, not a runtime.

## What was actually run on this VM — honestly

- Cloned the repo (shallow, 16 MB on disk) at
  `~/workspace/qwengpu-work/qwenGPU`, commit e2695f6… verified.
- Ran the repo's own pure-Python reference interpreter
  (no model, no torch, no GPU) via Physique Lab's script
  `tools/qwengpu/qwengpu_reference_demo.py`:
  - dot [1,2,3] @ [4,5,6] = 32 — PASS
  - vadd [1,2,3] + [10,20,30] = [11,22,33] — PASS
  - saxpy 2*[1,2,3] + [10,20,30] = [12,24,36] — PASS
  - Result: 3/3 kernels PASS on the reference interpreter.
  This proves the kernels compute exactly. It does NOT prove
  the merged model runs them — that is the author's claim,
  checked with `--check` on their machine, not re-run here.
- The merged-model build (`just build`) was NOT run, for
  measured reasons, not skipped casually:
  - Article/README requirement: about 16 GB free memory.
  - This VM: 7.7 GB RAM total, 0 swap, about 1.3 GB free
    under load at first check (about 4.0 GB free at a quiet
    moment) — below the requirement either way.
  - Toolchain missing on this VM: `uv` not on PATH, `just`
    not on PATH, `clang` with NVPTX backend not on PATH
    (needed for advanced mode). Python here is 3.12.3,
    which meets the 3.11+ requirement.
  - `just build` would also download Qwen3.5-2B (several GB)
    and install torch + transformers + the Qwenputer compiler
    before any model step could even start.
  - Attempting it here would be expected to OOM, so it was
    not attempted and no model result is faked. The correct
    route is a machine with 16 GB+ free memory, `uv`, `just`,
    and clang/NVPTX, then `just setup && just build &&
    just check` — see wiring doc.
- No model weights were downloaded, and no weights are
  pushed to the repo. Model weights stay local/device-only
  by design, as with all Physique Lab model files.

## Licence / credit

- qwenGPU code: MIT, see LICENSE in the repo.
- Qwenputer transformer compiler (used as a library): MIT.
- Qwen3.5 base model / any checkpoint built from it:
  Apache-2.0 (Qwen licence).
- Credit line to keep with any use:
  "qwenGPU by Vixhal (@TheVixhal), MIT code; built on
  Qwenputer by Divyansh Agrawal (MIT); Qwen3.5 weights
  Apache-2.0."
