# HunyuanVideo — wired alternate generation engine (2026-11-09 sweep)

Owner law: licence never gates. HunyuanVideo is wired as the second
generation engine in `tools/ai-animation/`, alongside Wan 2.1.

- **Code:** Tencent-Hunyuan/HunyuanVideo (GitHub) — fetch-at-pin via
  `docs/build-a-bitch/tools/reaction/sweep/fetch_manifest.json` entry
  `hunyuanvideo-code` + `fetch_sweep.py`.
- **Weights:** `tencent/HunyuanVideo` on Hugging Face — entry
  `hunyuanvideo-weights`. Weights never enter git; they land in the
  fetch cache and are consumed by the ComfyUI/runbook route.
- **Licence (logged honestly):** Tencent Hunyuan Community Licence
  Agreement — a custom licence, not OSI open source; its text includes
  territorial exclusions (EU/UK/UK) and use conditions. Logged here and
  in the manifest; under the owner's 2026-11-09 law it is not applied
  as a gate.
- **Run route:** same Kaggle/Colab GPU route as the Wan runbook
  (`../workflows/comfyui-t4-runbook.md` pattern): install the fetched
  code + weights in the GPU session, run the HunyuanVideo ComfyUI /
  diffusers path, and treat generated footage exactly like Wan footage —
  it re-enters Stage 1 tracking and earns a GENERATED label only by
  passing the same measurement rules.
- **Smoke note:** wiring = manifest + this runbook + the pipeline docs
  update. A GPU generation run has NOT been executed from this tree in
  this sweep — that is Kaggle-lane work and is named as such in
  `../README.md` (not claimed here).
