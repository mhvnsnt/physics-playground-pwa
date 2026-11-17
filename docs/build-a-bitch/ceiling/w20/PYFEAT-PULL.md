# Py-Feat — pull + verification (L7, 2026-11-17)
Closes C-75 item (9): Py-Feat was mentioned in sweep docs only
(`docs/build-a-bitch/SWEEP-2026-11-09.md`, `EQUIVALENTS.md`,
`INVOLUNTARY-SWEEP-ADDENDUM.md`), never pulled. This doc is the pull.

## Source (verified live via gh api + LICENSE read, 2026-11-17)
- Repo: **cosanlab/py-feat** — "Facial Expression Analysis Toolbox"
  (Computational Social and Affective Neuroscience Lab)
- Default branch: **main**, HEAD commit
  **4ebb4ecade769d02e962d18c5e6704f01045d931**
- Licence: **MIT** — verified by reading the LICENSE file itself
  ("MIT License, Copyright (c) 2022, Jin Hyun Cheong, Tiankang Xie,
  Sophie Byrne, Eshin Jolly, Luke Chang"). The GitHub API returns
  NOASSERTION for this repo; the LICENSE file on main is MIT and governs.
  Pretrained weights and research datasets have SEPARATE terms (see the
  project's licensing guide) — code MIT does not automatically cover weights.
- Size: ~291 MB. Last push 2026-11-12 (actively maintained).
- Paper: Cheong JH et al., "Py-Feat: Python Facial Expression Analysis
  Toolbox", *Affective Science* 2023;4:781–796,
  DOI 10.1007/s42761-023-00191-4. Version 2 released with a new multi-task
  model + `pyfeat-live` standalone app; v1 still supported.
- Site: https://py-feat.org/ (licence page: "original code and documentation
  are MIT-licensed, including commercial use").

## What it is
Detects, preprocesses, analyses, and visualises facial expressions (Action
Units, emotions, facial landmarks) from images and videos. Python 3.8+,
OpenCV / dlib / PyTorch under the hood; `pip install py-feat`; models
auto-download from the Py-Feat HuggingFace Hub on first use.

## How it wires into this repo (no vendored source)
Py-Feat is NOT vendored here (pin + hash make the fetch reproducible — same
convention as the Diffeomorphic pull, PR #200). It is the MEASUREMENT side
of the FACS layer the finding ranks (C-73: "Py-Feat/OpenFace → FACS layer"):
- **Py-Feat (or OpenFace) on performance video → AU intensity traces** →
  **our AU→morph driver tables** (in-repo FACS table,
  `docs/work-archive/facs-wiring/facs_tables.json`; ARKit-52 mappings W15/W16)
  → **the `reflex-arcs.mjs` blush/pupil timing + the face drivers**.
- This closes the C-69 open gap's method half: FACS gives no citable AU
  onset/apex/offset durations in ms — those durations come from MEASURED
  performance, and Py-Feat is the ranked tool to measure them.
- No Py-Feat run was executed in this lane (no performance video was in
  scope); the pull is the verified pin + wiring contract. First run is a
  follow-up lane's job, on a real take.

## Licence (logged honestly; licence is never a gate)
Code + docs MIT (bucket A, shippable-free). Pretrained weights / datasets:
separate terms — check the licensing guide + dataset register before
redistributing weights or training data. No licence conflict for code use.

## Fetch (reproducible)
```
git clone https://github.com/cosanlab/py-feat.git
git -C py-feat rev-parse HEAD   # 4ebb4ecade769d02e962d18c5e6704f01045d931
pip install py-feat            # or: pip install -e . from the clone
```

## Neighbour note — OpenFace (not pulled here, for the record)
OpenFace 2.0 (TadasBaltrusaitis/OpenFace, Baltrusaitis et al. 2018) is the
other ranked FACS-measurement tool (C-75 item 9 names Py-Feat/OpenFace
together; C-10/C-11 cover OpenFace separately). Its models are CMU-owned,
academic/non-profit/non-commercial research only — a narrower licence than
Py-Feat's MIT code. Py-Feat is the first pull because its code licence is
cleaner; OpenFace remains a separate lane's pull.
