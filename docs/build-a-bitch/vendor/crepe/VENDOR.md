# Vendored: CREPE 0.0.16 (monophonic pitch tracking)

- **Upstream:** github.com/marl/crepe
- **Pinned:** git commit `c9b71ce61491454125a0693f584f7244f29d9884`; distribution: PyPI sdist `crepe-0.0.16.tar.gz`, sha256 `521c80a062a6e5ca52c5e1077e1bf59d89e46811ee2298b5a8153e9736d29631` (hash-verified in full against PyPI before extraction).
- **Licence verdict (primary text): MIT** — `LICENSE` in the sdist (vendored).
- **Weights: NOT vendored (fetch at pin).** CREPE's model files (~110 MB of .h5 across capacity variants) live in the upstream git repo, not in the sdist; fetch the `crepe/` model files from the pinned commit if the bake runs CREPE itself. The repo licence is MIT, so this is a size decision, not a licence block.
- **Role in the involuntary stack:** vocal pitch (f0) contours of reference audio — the involuntary-vocalisation joint. Rising pitch / voicing breaks are the audio-side trace of breath-control loss; `tools/reaction/adapters.py:read_crepe_f0_csv` consumes CREPE's CSV (time, frequency, confidence) into `inv_vocalPitchHz` / `inv_voicing`, which the pipeline couples to jaw micro-motion.
- **Parse check:** all vendored modules pass `ast.parse`.
- **Status: VENDORED (code) + FORMAT-WIRED; model files fetch-at-pin.**

## Files vendored byte-identical (sha256)

- `LICENSE` -- 72b2e8b7b1f8f21b667eb241275d4b57cb504d17c0fc624421ec306ef4edc4ac (1079 B)
- `README.md` -- f404c392b604aa2e15360670c9d06b9d073287ec99474b090ee6d48dc0c89d55 (8291 B)
- `crepe/__init__.py` -- 97440fe889048fb8b05fbf3908b54ac861359d53cc775ede893d8d450af07567 (100 B)
- `crepe/__main__.py` -- 05149ced4d8f91296f3a934dfac6f9f5e57e4ae3911aa86ad58270a84a675a13 (102 B)
- `crepe/cli.py` -- 9cecfcbee219be7d435390513f5f6c699b2b869744e10fa298899fe66c90cd33 (7872 B)
- `crepe/core.py` -- 975e78914afa852803c0629d048deaebeebe8162686d2f0aefc965726f117931 (13677 B)
- `crepe/version.py` -- 51298516d8f50cf20b9f981f23e388115d167f5ebc018d038c9d42b16716ec61 (19 B)
