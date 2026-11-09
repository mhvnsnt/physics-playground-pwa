# Vendored: pymovements 0.28.0 (gaze event detection)

- **Upstream:** github.com/pymovements/pymovements
- **Pinned:** git commit `7d7cd37e2eb067ea24ce7e4c633fb8546293a458`; distribution: PyPI wheel `pymovements-0.28.0-py3-none-any.whl`, sha256 `4600f990173faeb9cccfdfc4da627ac81981eca6f1d4c511056294a5b96054ff` (hash-verified in full against PyPI before extraction). The vendored tree is the wheel's `pymovements/` package directory, byte-identical: 139 files, 1,247,544 B (98 modules + 40 dataset-definition YAMLs + LICENSE).
- **Licence verdict (primary text): MIT** — `LICENSE` (vendored): (c) 2022 The pymovements Project Authors, standard MIT grant.
- **Role in the involuntary stack:** the gaze-event layer of the bake: fixation / saccade / blink detection (I-VT, I-DT, microsaccade and HMM detectors) over tracked gaze series — the measured event statistics (saccade rates, fixation durations, blink timing) that calibrate the reaction pipeline's procedural saccade/blink drivers. `tools/reaction/adapters.py:read_pymovements_events` consumes its event exports.
- **Per-file hashes:** the full 139-file tree is verified by the wheel hash above (re-extract the pinned wheel and diff — the strongest check). The wiring-critical files are listed individually below.
- **Checks:** all 98 modules pass `ast.parse`. Live import additionally needs its polars/statsmodels dependency set (bake environment); not installed in the proof shell, so import is recorded as bake-env work, parse as proven.
- **Status: VENDORED + FORMAT-WIRED.**

## Wiring-critical files, vendored byte-identical (sha256)

- `LICENSE` -- 33b56ec9775a9064f0d5b7faa991037c3ec14437bf945cd8b17382efbd7ee396 (1075 B)
- `pymovements/__init__.py` -- 67f57dc1e8b1b7ac5f0ea7c0ae022ea12ecaafe5eeb1fc69a1d33d86177666be (3959 B)
- `pymovements/events/__init__.py` -- 6801fcd2767109a8093c25d22f32c4e66e7cc4587d4522b98d9c6e9fbf2c0fef (1983 B)
- `pymovements/events/events.py` -- 250d906807b517c6264079d3f16196ee1a439e0033aae077d9ce3db67fa99144 (44438 B)
- `pymovements/events/precomputed.py` -- 7a213f7abc50fb5f013d75adbaea3745115304fe7f40532b9219aac389e80c5c (1567 B)
- `pymovements/events/detection/__init__.py` -- d28a99e40624bde7525166bb77004ca69e378f768081c42d35621a178425df91 (2129 B)
- `pymovements/events/detection/blink.py` -- c5aec61d47594ba118a6181c74ebc7aa2c585eac9a25c849e73469e54dd08dd6 (12121 B)
- `pymovements/events/detection/fill.py` -- 7b691336f919a9db09f01d16f214582fe04439ce2b3bd989a8d9c0d8d5afc02a (4573 B)
- `pymovements/events/detection/idt.py` -- e75df3191ca8ac83514513b88550d52bbdc8d9a0b7d22b53808d6df00abc4683 (15775 B)
- `pymovements/events/detection/ihmm.py` -- 5b9dbc18abb4b268b52a20d3550cd61d48cfdd3289bb6685daa3b19834d02ca7 (50718 B)
- `pymovements/events/detection/ivt.py` -- 531f345f29aa05619107dd20588fcd9d775dea2cddc1a0d51594c3de310e92a4 (12482 B)
- `pymovements/events/detection/library.py` -- 8884f374c2bb65907f5af646dc8d8f44868be4d780ae49d3c00407b43464e6a3 (3070 B)
- `pymovements/events/detection/microsaccades.py` -- dbdeb069b5526bc410e4ea1ae8cfc31ecb50b4c4f86c9b24b4727a46adb057c2 (15586 B)
- `pymovements/events/detection/out_of_screen.py` -- 58869a570a822be877b314c1a40445883f61f4bf76f0227f4c12b792d4408977 (5705 B)
- `pymovements/events/_utils/_filters.py` -- f707e7c482649f3bc9e413a6659d18381a7602588681fb52b5c0d5cd8d5ebfe1 (3944 B)
- `pymovements/transforms/pos2vel.py` -- c9fffd0959214a677dbfad500d65e4f8d81325fb3b67a34f8b51891caeda29d1 (5754 B)
- `pymovements/transforms/pix2deg.py` -- 906b6cbfde995d03013de55c2ed0c10127c3f9e9399a534e67219dfd7f8c3c2a (4451 B)
- `pymovements/transforms/deg2pix.py` -- 58e7eebe3e16c3593172d22f404f48648adb1b85caf928007fb84c3dc2dc9271 (4453 B)
- `pymovements/measure/events/measures.py` -- 09d57af8ad5d7fc02f7fb6aeb475ebcb0a394c70ff59ff51aeda00b03103b93d (2012 B)
- `pymovements/measure/samples/measures.py` -- f7faaddf2a63c6c26960a2505bd8f6b3a076697451326ae04e411333a775e0ac (28891 B)
