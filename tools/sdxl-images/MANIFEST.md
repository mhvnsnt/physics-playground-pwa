# SDXL image pipeline — landing manifest

Staged 2026-11-06 for `mhvnsnt/physics-playground-pwa` (private repo).
Jay's order 2026-11-06 ~01:38: "Nice save that pipeline and tool and
however u did that and land it in the repo and make a version that can
edit images too."

**Do NOT push from here** — the parent handles the push and Jay taps
the approval card. All files below are text (notebooks are JSON),
each well under the 16 MiB push limit.

## Files (repo destination → staged file)

| Repo destination | Size (B) | SHA-256 |
|---|---|---|
| `tools/sdxl-images/README.md` | 9,839 | `fbdc5267fc757221f1bc88b4276ecdffc6c19e131ffef3785a62c0a3bef33fa5` |
| `tools/sdxl-images/TEST-LOG.md` | 7,100 | `4b9d7ac09ef0241c94ef669fb02e4f513daa7a2d23a627d12ad9c60719837898` |
| `tools/sdxl-images/colab_sdxl_images.ipynb` | 9,132 | `1832e6e06faadb8fc4a41befe7b5deff1e64187634ae79d7929b6d344008554d` |
| `tools/sdxl-images/build_colab_sdxl_images.py` | 11,017 | `a45019ba80d17cd5f2bd27e138038a34ec01655460cb42f0136132d543e44c97` |
| `tools/sdxl-images/colab_sdxl_edit.ipynb` | 11,801 | `9c5081aee15be9dc5e97563f9808e89438e2e2822ee4c6ba1e704602ae4147b9` |
| `tools/sdxl-images/build_colab_sdxl_edit.py` | 14,184 | `ebcd3fd8e5c8dcd94821d8b8f89b51af3cb2995d4f7b2ceefc0950245e8af3f5` |

## What is in the package

- **The generation pipeline, saved as built and run:** the Colab SDXL
  notebook + its builder, exactly as they produced the two SFW test
  portraits and the two NSFW pictures Jay saw (prompts, seeds, sizes,
  SHAs, timings and the lost-download story are recorded in TEST-LOG.md).
- **The edit version, new:** SDXL img2img on the same RealVisXL V5.0
  + free Colab T4 — upload a picture, prompt + strength + seed, see
  input vs edited side by side. The download-verify-before-cleanup
  rule is enforced in code (cleanup refuses to run until the operator
  types YES after seeing the file on this machine).
- **Docs:** README.md (method, reproduction table, edit guide, honest
  limits) + TEST-LOG.md (every run with real numbers).

## What is NOT in the package (deliberately)

- No generated pictures (the 4 PNGs stay on this machine under
  `~/workspace/free-gpu-work/sdxl-test/` and `sdxl-nsfw-test/`).
- No model files (the ~7 GB checkpoint downloads from Hugging Face
  at run time; it is never stored here).
- No credentials (sign-in happens in the browser's secure flow).

## Validation status

- Both notebooks: JSON parses, `nbformat.validate` OK, 7 code cells +
  1 markdown cell each, every code cell compiles, AST name-reference
  check clean (no undefined names).
- Both builders: `py_compile` clean; re-running them regenerates the
  staged notebooks byte-identically (verified with `diff`).
- Generation notebook: **proven on GPU** — 4 pictures delivered
  (2 SFW + 2 NSFW, SHAs in TEST-LOG.md).
- Edit notebook: **structure-validated ONLY — no GPU run yet.**
  Colab's free-GPU quota was blocked on 2026-11-06
  ("You cannot currently connect to a GPU due to usage limits"),
  so img2img end to end is unproven. The first real run must be
  observed and its numbers added to TEST-LOG.md before the edit
  notebook is called proven. This is stated plainly in both the
  README and the TEST-LOG — never claim a GPU run it did not get.

## Decisions needed from the parent / Jay

- None on content. Push approval is Jay's tap on the card, as usual.
- After landing, the first edit-notebook GPU run is owed (blocked on
  the Colab quota lifting).
