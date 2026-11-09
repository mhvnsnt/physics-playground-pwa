# Vendored: Rhubarb Lip Sync (licence + output contract; binary fetch-at-pin)

- **Upstream:** github.com/DanielSWolf/rhubarb-lip-sync
- **Pinned commit:** `9b9573cd21b253c9ba58739bbd1aa0b50b991bff`
- **Licence verdict (primary text, `LICENSE.md` vendored in full): MIT** for Rhubarb itself, and its own licence file audits every third-party dependency as "MIT license, a BSD license, or a similar permissive license" (Boost BSL, CMU Sphinx acoustic model BSD-2-style, PocketSphinx BSD, etc.). It also states the output rule the pipeline relies on: "the resulting lip sync data belongs to you alone."
- **What is vendored:** `LICENSE.md` only. Rhubarb is a compiled C++ tool (~120 MB source tree with vendored dependencies); per this stack's slim-pull pattern for compiled tools, the source and the release binaries are **fetch-at-pin** (GitHub releases at the pinned commit) rather than copied into the repo.
- **Role in the involuntary stack:** the mouth-shape joint for vocalisation: Rhubarb turns an audio take into timed mouth-shape cues (A–H + X, TSV or JSON); `tools/reaction/adapters.py` maps those shapes into jaw/mouth channels, so involuntary vocal sound (gasps, cries, speech collapse) gets timed mouth motion in the same channel vocabulary as everything else.
- **Status: LICENCE VENDORED + FORMAT-WIRED (adapters for both its TSV and JSON outputs, tested); tool binary fetch-at-pin for the bake.**

## Files vendored byte-identical (sha256)

- `LICENSE.md` -- c9a10d99959990ec6802c5e2d519fb23665affa7ba32abbdea5b251ee5f93af6 (27808 B)
