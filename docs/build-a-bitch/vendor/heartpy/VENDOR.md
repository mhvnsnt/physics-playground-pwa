# Vendored: HeartPy 1.2.7 (heart-rate / HRV analysis)

- **Upstream:** github.com/paulvangentcom/heartrate_analysis_python (package `heartpy`)
- **Pinned:** git commit `ef48d23b73d216cf81c558ad427cd938a5d2f319`; distribution: PyPI sdist `heartpy-1.2.7.tar.gz`, sha256 `01f154f330b7d221f79b7378fb6519e3647573c4274627f29f99bb569d74491e` (hash-verified in full against PyPI before extraction).
- **Licence verdict (primary text): MIT** — `LICENSE` (vendored): (c) 2021 Paul van Gent.
- **Role in the involuntary stack:** the analysis half of the cardiac joint: HeartPy extracts BPM / HRV measures from ECG (recorded, or simulated by the vendored NeuroKit2), and the pipeline maps HR through heart-rate reserve into its arousal gain (`tools/reaction/adapters.py:hr_to_arousal`). It is also the cross-check that the physiology curves the pipeline targets are the ones a standard HR toolkit measures.
- **Checks:** all modules pass `ast.parse`; LIVE PROOF 2026-11-08: HeartPy, imported from this vendored copy, processed the vendored NeuroKit2's simulated 120 bpm ECG and reported **120.1 bpm**.
- **Status: VENDORED + WIRED (live cross-component proof above).**

## Files vendored byte-identical (sha256)

- `LICENSE` -- c4d7de2014392a2e8aa00398e155a6ddbf5311951a6d51fb3489be9d5fe9f936 (1070 B)
- `README.md` -- 151c14bef4e0397befad6befdc904a14fe798367248079771fa7731c05223594 (7720 B)
- `heartpy/__init__.py` -- fec8d3b35a23c08a1515445bfbb6c41004539f3afa5766141aa53030d94ebfd8 (1194 B)
- `heartpy/analysis.py` -- 33953ba8c9d1229996557442873cd8aa0e98115b0fb0b2fd57d2ce4382a5f4dc (29311 B)
- `heartpy/config.py` -- 2698d7f42870ccccc47c3829b5af494e62b4e77cbb0462efb1c6bd5a1b91b3f2 (6171 B)
- `heartpy/datautils.py` -- 3c6177031db947eb6f9335d5199512001d46bf4d9b7f7e13016bf855a49a5ead (15451 B)
- `heartpy/exceptions.py` -- 6e003a4cea2cafe373c6a1a0539ed052eb9b3de0ba4233a326b391f218025f0c (574 B)
- `heartpy/filtering.py` -- d0bb29c8c2f9c660f7628071b205388230704b4369bfea4c047342125cb040a1 (15714 B)
- `heartpy/heartpy.py` -- 48a4a21b06faf2e43887516e5b46c4430b465be8dd14334660ad60e999983d7d (28537 B)
- `heartpy/peakdetection.py` -- d941102c8f8604e85d8cf88d4bdf59a837d313fd5941855037c86de150752d09 (17093 B)
- `heartpy/preprocessing.py` -- 29c157d40c21cc97ca5bbca410bf23113172ff1c188dd6cee6666aff39dafdf3 (15602 B)
- `heartpy/visualizeutils.py` -- 41032ca5da828c72aa73c9337aeb4cde6af71ce6f124eee4e307673f4179cabf (12622 B)
