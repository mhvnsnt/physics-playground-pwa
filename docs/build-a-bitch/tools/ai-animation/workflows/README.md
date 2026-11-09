# Workflows — ComfyUI graphs the generation stage runs

| File | What it is | Status |
|---|---|---|
| `wan21-14b-i2v-t4.json` | Wan 2.1 14B image-to-video, Q5_K_S GGUF, sized for a 16 GB T4 (480p, ≤81 frames). API-format: POST to ComfyUI `/prompt`. | **Structurally validated** (see below). First GPU run from this tree still pending — named gap in `../README.md`. |
| `comfyui-t4-runbook.md` | Install + model-fetch + run procedure for ComfyUI on a Kaggle/Colab T4, incl. VRAM notes and the API sketch. | Model URLs HEAD/GET-checked 2026-10-16 (cape-jones pull-in). |

Before any workflow is queued on a GPU host, validate it:

```bash
python3 ../export/validate_workflow.py wan21-14b-i2v-t4.json
```

The validator checks structure only: JSON parses, every input link
resolves to a real node, every node class is in the verified-class
registry (classes verified against the vendored ComfyUI-GGUF source
and ComfyUI core sources), and it reports the model files a run
needs from the workflow's `_meta.models`. **A passing validation is
not a GPU run and proves nothing about output** — it proves the graph
is well-formed and queueable.

Models the Wan workflow needs (fetched per the runbook; never in git):
`wan2.1-i2v-14b-480p-Q5_K_S.gguf` (Apache-2.0), 
`umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `wan_2.1_vae.safetensors`.

Not here yet, by name: a ControlNet-conditioned workflow (DWPose
control sequence → generation) and any HunyuanVideo workflow (licence
decision first — see `../LICENSES.md`).
