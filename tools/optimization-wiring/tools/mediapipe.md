# MediaPipe Tasks 1.2.0

- What it does: pose (33 landmarks), face mesh (478) + 52 blendshapes,
  eyes/lips, hands (2x21) — the tracker behind every video mocap.
- Licence/cost: free, open-source (Apache 2.0). No purchase.
- Measured: version 1.2.0 in `~/workspace/video-mocap/venv/` (working
  combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + that venv's
  python).
- Known limits (kept, not re-decided): blendshape output has NO tongue
  column — tongue is visible in footage but never tracked or faked;
  values are 2D estimates, never cm, never ARKit/Rokoko claims.
- Wiring in this pass: none changed — the tracker itself is not the
  bottleneck; the bottlenecks around it are (AV1 copies, memory-killed
  encodes, index clobbers), each wired by its own script here.
- Before/after: no change claimed for the tracker; the pipeline around
  it is what got faster and safer.
