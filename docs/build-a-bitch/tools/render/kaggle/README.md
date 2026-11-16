# Kaggle GPU route

Production Cycles rendering belongs on a GPU. This folder is the stack's
dispatch lane to the owner's Kaggle account (GPU quota 30 h/week, T4-class):

- `kaggle_render.py` — the kernel. Downloads the same pinned Blender as
  `../blender-pin.json` and verifies its SHA-256 before running, renders the
  scene (attached as a Kaggle dataset) with Cycles on the GPU in resumable
  chunks, and leaves the frames + `render_state.json` as kernel output.
- `dispatch.sh <dataset-slug> [start] [end]` — pushes the kernel with the
  `kaggle` CLI (must already be OAuth-logged-in on this machine; see the
  Kaggle auth note in the workspace TOOLS.md — named OAuth tokens only,
  never a fresh legacy key).

Pull the finished frames back with `kaggle kernels output ...` and assemble
+ verify locally with `../assemble.py`.

Honest expectations: a kernel start is minutes, not seconds, and sessions
cap at ~12 h. Use local EEVEE for drafts and layout checks; spend GPU hours
on final Cycles frames only.
