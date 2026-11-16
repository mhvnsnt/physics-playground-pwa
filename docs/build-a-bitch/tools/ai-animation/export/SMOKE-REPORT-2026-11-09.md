# Smoke report — 2026-11-09

Both export tools run against the held pipeline data (the mocap index
of 205 retarget entries and the animation-library inventory with its
10 counted clips). This proves the **format path end to end**: index →
library-format delta, and workflow JSON → structural validation. It
does not run any GPU generation — see the named gaps in
`../README.md`.

## 1. Export step — `export_to_library.py`

Command:

```bash
python3 export/export_to_library.py \
    --mocap-index <held>/mocap-library.json \
    --library     <held>/animation-library.json \
    --out         library-delta.json --report export-report.md
```

Result (exit 0):

- Mocap index entries read: **205**
- Exported as library entries: **204** (all `RETARGETED`)
  - By character: Adri 60 · Kiriko (original, SultryRenders) 81 · Lae'zel 63
- Skipped (already in library): **1** — `v001-kiriko`
- Rejected: **0**
- Validation errors: **0**
- Open measurement gaps across exported entries, named per entry:
  `bones` ×204, `duration_s` ×204, `fps` ×204, `loopable` ×204,
  `moving_channels` ×204, `move` ×190 (those 190 carry `motion_type`
  instead). These close only at Stage 4, by measuring each GLB —
  the delta is format-valid, and its entries are not yet countable
  clips. That is the exporter working as specified, not a failure.

## 2. Workflow validation — `validate_workflow.py`

Command:

```bash
python3 export/validate_workflow.py workflows/wan21-14b-i2v-t4.json
```

Result (exit 0): **OK (structural; not a GPU run)**

- Workflow: "Wan 2.1 14B Q5 GGUF — image-to-video on T4 16GB" (name as reported by the validator)
- Nodes: **11** · Links: **14** · Errors: **0** · Warnings: **0**
- Classes: CLIPLoader, CLIPTextEncode, CreateVideo, KSampler,
  LoadImage, SaveVideo, UnetLoaderGGUF, VAEDecode, VAELoader,
  WanImageToVideo — all in the verified registry
- Models reported from `_meta`: the Wan GGUF unet, umt5-xxl text
  encoder, Wan 2.1 VAE (fetch list in `../workflows/README.md`)

## What this smoke does not prove

- No GPU executed the workflow; output quality, VRAM fit at runtime
  and generation time are unmeasured from this tree.
- No `GENERATED` clip exists yet: the generate → track → bake →
  measure → count loop has not been run end to end.
