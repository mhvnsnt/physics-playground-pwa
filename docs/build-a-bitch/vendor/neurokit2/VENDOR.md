# Vendored: NeuroKit2 0.3.0 (physiology signal engine)

- **Upstream:** github.com/neuropsychology/NeuroKit (package `neurokit2`)
- **Pinned:** git commit `f49ad489fd291d99b22df5dac3ad13951ab9cdef`; distribution pinned harder: PyPI wheel `neurokit2-0.3.0-py3-none-any.whl`, sha256 `05cfa7cbe9ff70ca81e928b25a2ddbb9fa5d986fc80339a1085d8fe97fab27b0` (wheel bytes hash-verified in full against PyPI before extraction). The vendored tree is the wheel's `neurokit2/` package directory, byte-identical: 314 files, 1,915,027 B.
- **Licence verdict (primary text): MIT.** Root `LICENSE` (vendored alongside): "MIT License, Copyright (c) 2020, Dominique Makowski". No non-commercial or research-only terms anywhere in the package.
- **Role in the involuntary stack:** the physiology waveform library of the offline bake — `ecg_simulate` / `rsp_simulate` / `eda_simulate` generate the heart, breathing and electrodermal signals whose rates the reaction pipeline (tools/reaction) targets; `ecg_findpeaks` validates them. Runtime frames stay analytic for determinism; NK2 is the waveform source of truth at bake/validation time.
- **Per-file hashes:** the full 314-file tree is verified by the wheel hash above (re-extract the pinned wheel and diff — the strongest check). The wiring-critical files are listed individually below.
- **Parse/import check:** all 313 vendored modules pass `ast.parse`; LIVE PROOF 2026-11-08: imported from this vendored copy (venv with numpy/scipy/pandas/scikit-learn/pywavelets), `ecg_simulate(10 s, 250 Hz, 120 bpm)` → 2500 samples, 19 R-peaks found; `rsp_simulate` and `eda_simulate` → 2500 samples each.
- **Status: VENDORED + WIRED** — tools/reaction/reaction_pipeline.py imports it (installed or via this vendored path) in `neurokit_waveform_check`, and its self-check reports which source was used.

## Wiring-critical files, vendored byte-identical (sha256)

- `LICENSE` -- 89a0c90cb8331319e1baea34b004fd6121247e89d132c3fcd01c86353aac8733 (1077 B)
- `neurokit2/ecg/__init__.py` -- 75e83ffec6b9b288ff117a0fe5face80aa6c03c96232198cdbb12dbcca4f18a0 (970 B)
- `neurokit2/ecg/ecg_simulate.py` -- 2c4f297c6d3bb7a270e137ee3cfaf16e2fdb61141b9ea3b7226cd5071410f55a (15499 B)
- `neurokit2/ecg/ecg_findpeaks.py` -- f5882278d5506a524415e69b148d4f780472258a13a1c49073000a8b53377488 (65995 B)
- `neurokit2/rsp/__init__.py` -- 0746f120e205c06cd9f338a7cdad3d0e18a0932a8123186996760fc5df71c7ee (1212 B)
- `neurokit2/rsp/rsp_simulate.py` -- 963df9c7c7714f00009d566a6a8924974ac940e8b71d506d0974d6786d7c8744 (14841 B)
- `neurokit2/eda/__init__.py` -- 7a0bcb47bc2b9fa2d608dbc2ca496028c84fe4db98ad403ee284c8249b0e6be4 (885 B)
- `neurokit2/eda/eda_simulate.py` -- 87efc42d22a6e5d3988283864fa982c16d8015389cc4bc1bb59cc50be861c90e (6172 B)
- `neurokit2/signal/__init__.py` -- 8bb3997958ce30fa202493b72813997e4ca1e9f80649b1b88551a36443315385 (2303 B)
- `neurokit2/signal/signal_findpeaks.py` -- 2bb14edb8c8d058aa0edbcb754cc5ed6fa0d6793e79a8cf556684074155ba953 (7404 B)
- `neurokit2/ppg/__init__.py` -- 1f7590cb15e3decbc6b71a9e88fcfbb3f49f949de9e49300b9c11665645e4091 (817 B)
- `neurokit2/ppg/ppg_simulate.py` -- 2730511b205a8aea8a2810548fe67fab1f95e497b1ce46d9d773b4f4a81e3f3c (11163 B)
