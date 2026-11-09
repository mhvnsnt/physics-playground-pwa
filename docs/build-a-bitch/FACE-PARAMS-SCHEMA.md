# face-params/v1 — schema

The interchange format between the measurement engine, the identity UI,
and (next step) the parametric fitter. Produced by
`tools/build-a-bitch/engine/params.py` from `track.py` output.

```json
{
  "schema": "face-params/v1",
  "frames_used": ["f0002.png"],
  "frames_skipped": {"f0001.png": "smile"},
  "mean_pitch_deg": 0.0,
  "iod_px": 0.0,
  "params": { "global.face_width_cheek": 2.0598, "...": 0.0 },
  "mean_shape": [[0.0, 0.0, 0.0]]
}
```

- All `params` values are in inter-ocular (iris-centre distance) units,
  pitch-corrected, averaged over the gated neutral frames by 3D
  similarity (Procrustes) alignment. Verticals are kept, not discarded.
- The gate rejects smiling (`mouthSmile > 0.32`), jaw-open, blinking, and
  off-pose (yaw > 12°, pitch outside −22°..18°) frames; every rejection is
  recorded in `frames_skipped` with its reason. A result built from few
  frames says so in `frames_used` — it is never dressed up.
- Parameter names are grouped: `global.*`, `brows.*`, `eyes.*`, `nose.*`,
  `lips.*`, `jaw.*`, `cheeks.*` — the same groups the identity UI exposes
  as slider sections, and the same names the western-heart creation suite
  uses for the shared format (this file is the dual-home contract).
- `mean_shape` is the aligned 478-point mean landmark set in pixels, kept
  so the fitter can work from geometry, not just ratios.
