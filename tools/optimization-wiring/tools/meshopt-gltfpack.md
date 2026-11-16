# meshopt / gltfpack — NOT INSTALLED (script refuses to fake it)

- What it does (when installed): meshopt compression + quantization for
  GLBs — the default for ANIMATED characters. Draco is geometry-only,
  static props only, never both on one primitive. Neither touches
  textures or frame rate; textures are never dropped to shrink.
- Licence/cost: free, open-source (MIT). No purchase.
- Measured: `gltfpack` and `meshoptimizer` are NOT on PATH on this VM.
- Wiring: `scripts/glb_optimize.py` runs gltfpack (`-cc`, plus `-c` for
  Draco static props only) when present, and exits 2 with the install
  instruction when absent — it never writes a fake "optimized" file.
- Blocker (by name): gltfpack install — download the meshoptimizer
  linux-x64 release and put gltfpack on PATH. No sign-in, no payment.
  Until then, GLBs ship uncompressed from Blender's glTF exporter and
  the size cost is recorded, not hidden.
