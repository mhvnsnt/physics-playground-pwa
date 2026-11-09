# GNM fitter wiring (tools/gnm)

The vendored XR Blocks GNM fitter (`docs/build-a-bitch/vendor/xrblocks-gnm/`,
PR #71) is **wired** as of 2026-11-09: the model container it loads is
generated from our verified weights, a headless fit entry point runs its
own solves, and a matched-camera gate scores the result. This implements
ARCHITECTURE §5 items 4 (container) and 7 (proving-case fit + gate).

## Pieces

| File | What it is |
|---|---|
| `export_gnm_web.py` | Generates `gnm_head_web.bin` + `gnm_head_uvs.bin` (GNMW containers) from the verified `gnm_head.npz`. Adapted from upstream `xrblocks/assets-gnm/tools/export_gnm_web.py` (Apache-2.0); scope changes are documented in its docstring. |
| `fit_from_landmarks.mjs` | Headless fit entry point. Imports the vendored `GNMModel.js` / `FaceFit.js` unmodified and composes them the way `GNMFaceFitter.fitImage` does: `fitIdentity` per neutral frame → averaged identity; `FaceRetargeter` (identity locked, still-image region budgets) per expression frame → expression sets kept separate from identity, each also shipped as a delta against the subject's neutral-baseline solve. |
| `matched_camera_gate.py` | Renders fitted vs template heads through the matched cameras and scores them with the pilot-2 lane's gate math (similarity alignment on fixed anchors; error as % of reference face width; pass ≤ 3%). Cameras, references, and region sets are documented in its docstring. |
| `assets/` | Local container output (git-ignored — see below). |

## The container is generated, not committed

`gnm_head_web.bin` is 35.3 MB — too large for git. Regenerate it locally;
the exporter aborts unless the weights hash to the verified value:

```bash
# weights: google/gnm-v3 (Apache-2.0), see GNM-VERIFICATION-2026-11-08.md
# landmarks file: google/GNM repo, gnm/shape/data/landmarks/head_sparse_68.txt
# (pinned commit 5cf11d785a38a83597e64ad0b6d15950bcd6b390)
python3 export_gnm_web.py \
  --npz=/path/to/gnm_head.npz \
  --landmarks=/path/to/head_sparse_68.txt \
  --out_dir=assets \
  --expect-sha256=61d78bbfb4ad8e0b38495804a4caef3214d3df00f8c3f68761e63b41ce3747eb
```

Expected output (2026-11-09 reference run):

- `gnm_head_web.bin` — 35,334,576 bytes, sha256
  `d5cdab3d6907df665f97d7503594cf3cb0216d8bc491cb68138e6bce2b53ca10`
- `gnm_head_uvs.bin` — 396,732 bytes, sha256
  `5c396e14fb429e794b2d520377b392426e70c24af8c3fd4adb2475f02b83cb9a`

Verification performed on the reference run: the container's 16 non-UV
sections are byte-length- and dtype-identical to Google's own published
`gnm_head_web.bin` (xrblocks/assets-gnm); the vendored `GNMModel.js` loads
it (17,821 verts / 4 joints / 253 identity / 383 expression / 18,437 render
verts); its neutral forward pass equals the npz template exactly and a
random-coefficient forward pass matches the raw-npz float forward to
max 0.18 mm (the int8 quantization envelope).

**Not generated: `gnm_samplers_web.bin`.** The semantic sampler's CVAE
decoder weights (.h5) are not part of the gnm-v3 weights release we hold,
and the fitter does not use the sampler. If the sampler is ever wired, its
decoders must be pulled and licence-checked separately — do not treat this
folder as evidence they were.

## Run the proving-case fit

Inputs are pre-tracked MediaPipe frames (478 landmarks/frame), the same
`angel_track.json` format the measurement engine produces:

```bash
node fit_from_landmarks.mjs \
  --container=assets/gnm_head_web.bin \
  --track=/path/to/angel_track.json \
  --identity-frames=f0002.png,f0004.png \
  --expression-frames=detail_457_f002.png:smile_full,f0012.png:smile_upper_lip,482_f003.png:three_quarter \
  --subject=angel-fernandez \
  --out=../../proving-case/gnm-fit/angel-fernandez-gnm-params-v1.json
```

## Run the gate

Needs the MediaPipe EGL environment this VM requires (the pilot lane's
`run_mp.sh` pattern: `LD_LIBRARY_PATH` at an EGL root, surfaceless
platform) and a `face_landmarker.task` (the copy self-hosted in
`docs/build-a-bitch/vendor/mediapipe-tasks-vision/`, PR #72):

```bash
python3 matched_camera_gate.py \
  --container=assets/gnm_head_web.bin \
  --params=../../proving-case/gnm-fit/angel-fernandez-gnm-params-v1.json \
  --track=/path/to/angel_track.json \
  --identity=/path/to/angel_identity.json \
  --ref-images=/path/to/angel_frames_dir \
  --model=/path/to/face_landmarker.task \
  --out=../../proving-case/gnm-fit
```

Current proving-case results live in
`docs/build-a-bitch/proving-case/gnm-fit/GATE-REPORT.md`.
