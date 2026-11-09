# GNM Verification — Western Heart's pull vs google/gnm-v3 upstream

**Date:** 2026-11-08 (America/Chicago) · **Type:** read-only verification, no repo changes
**Scope:** Phase-2 verification #1 for Build-A-Bitch — is the GNM already in
`mhvnsnt/western-heart` the real, current, licence-clean google GNM Head v3?

## TL;DR verdict

| Item | Verdict |
|---|---|
| Which PR pulled GNM | **CORRECTION:** PR **#592**, not #125 (see §1) |
| Code identity vs upstream | ✅ **MATCH** — byte-identical to upstream at the pinned commit |
| Version | ✅ **MATCH** — GNM Head **v3.0** (major V3), same as upstream's only release |
| Licence (code) | ✅ **MATCH** — Apache-2.0, licence file blob-identical to upstream |
| Licence (weights) | ✅ **CONFIRMED upstream** — Apache-2.0 covers the weights explicitly |
| Code freshness | ⚠️ **BEHIND** — pinned snapshot is 27 commits behind upstream `main` |
| Weights held by WH | ❌ **NOT HELD** — no `gnm_head.npz` in the repo, none in the local cache |
| Weights fetch path | ❌ **BROKEN** — wire-up points at the wrong HF repo (`google/gnm-3`, 401) |
| Real-weights run | ❌ **NEVER DONE** — WH's own doc admits synthetic-model testing only |

**Bottom line:** the code pull is genuine and licence-clean — build on it.
But GNM has never actually run on real weights in WH: the one file that makes
it a face model (`gnm_head.npz`, 53.3 MB) was never fetched, and the fetch
script as written cannot fetch it. One URL fix + one download + one hash
check (§5) closes the gap. No re-pull of the code is needed for correctness;
a refresh to upstream HEAD is optional (27 commits of upstream fixes).

---

## 1. What Western Heart actually holds

### 1.1 The PR number in the survey is wrong

- **PR #125** (`mhvnsnt/western-heart`) is *"Roster cards + data-driven lock
  state + Zui kitbash example"* (branch `grok/wh-roster-cards`, created
  2026-10-14, **closed unmerged**). It contains no GNM content.
- The actual GNM pull is **PR #592** — *"Creation toolchain: MB-Lab + GNM +
  MPFB2 + job queue (worker 6)"*, head branch
  `worker6/toolchain-mblab-gnm-mpfb2` → `main`, created 2026-10-22T15:50Z,
  **merged 2026-10-22T16:14:06Z**, merge commit
  `6b004f70fc8e040c371e1111f64c036a475f91cc`.
- The branch still exists (tip `805ce441ee8de7ec2a5f6b3f17cb674cbac44acf`)
  and is **byte-identical to what is on `main`** (blob-by-blob diff of the
  `customization/tools/gnm/` tree: 0 differences).

### 1.2 Location and contents (on `main` today)

Path: **`customization/tools/gnm/`** — 35 blobs + WH-authored extras:

- Full upstream GNM Shape package code: `gnm_numpy.py`, `gnm_jax.py`,
  `gnm_pytorch.py`, `gnm_tensorflow.py`, `gnm_base.py`, `gnm_common.py`,
  `gnm_xnp.py`, `gnm_utils.py`, `gnm_data_loader.py`, `gnm_data_schema.py`,
  `gnm_landmarks.py`, `semantic_sampler.py`, `fitting_utils/`,
  `oss_data_loaders/`, `pyproject.toml`, `__init__.py`, etc.
- Model data that ships *inside* the code repo:
  - `data/semantic_sampler/identity_decoder_model.h5` — 1,258,864 B
  - `data/semantic_sampler/expression_decoder_model.h5` — 1,529,040 B
  - `data/landmarks/head_sparse_68.txt` — 2,293 B
  - `data/versions/` — catalog/spec Python files only
    (`gnm_models_catalog.py`, `gnm_specs.py`, `gnm_test_catalog.py`)
- `LICENSE.google-gnm` — 12,823 B (see §3)
- `UPSTREAM-COMMIT.txt` — pins upstream commit
  `5cf11d785a38a83597e64ad0b6d15950bcd6b390`
- `README.upstream.md` — upstream ecosystem README, verbatim
- WH-authored: `README.md` (upstream shape README), `WH-INTEGRATION.md`,
  `wh_gnm_wireup.py` (fetch-weights / list-sliders / export-glb tooling)

**Deliberately not copied from upstream** (slim pull): all `*_test.py` files,
the `visualization/` package, `demos/`, `assets/`, and
`data/textures/edgeflow_bw_4k.png`. Acceptable for a runtime pull; noted so
nobody expects the upstream test suite to be present.

**The weights are NOT in the repo.** There is no `.npz` anywhere under
`customization/tools/gnm/` — no `data/versions/v3_0/` directory at all.
By WH's design (`WH-INTEGRATION.md`) the weights are fetched at setup time
to `~/.cache/wh-gnm/v3_0/gnm_head.npz`. That cache **does not exist on this
VM** (`~/.cache/wh-gnm/` absent), and `WH-INTEGRATION.md` itself states the
wire-up was *"built and tested against the documented .npz field layout
(verified via synthetic-model round-trip)"* — i.e. **real weights have never
been run**.

### 1.3 Version as held

`data/versions/gnm_specs.py` (upstream file, blob-matched):

- `GNMVersion.V3_0 = '3.0'`, `GNMMajorVersion.V3 = '3'`, variant `head` only.

Parameter counts (upstream `gnm/shape/README.md`, matches the survey):
**253 identity** (170 head + 3 eyeball + 80 teeth) and **383 expression**
(100 left eye + 100 right eye + 150 lower face + 32 tongue + 1 iris),
template of 17,821 vertices.

---

## 2. Upstream facts (primary sources)

GNM is split across **two** upstream homes — this is where the confusion
came from:

### 2.1 Code: `google/GNM` on GitHub

- URL: https://github.com/google/GNM
  (**not** `google/gnm-v3` — that name 404s on GitHub)
- Description: "An open ecosystem of parametric human models and perception
  stacks, starting with GNM Head." Created 2026-03-23, default branch `main`,
  GitHub licence detection: **Apache-2.0**. No tags, no GitHub releases —
  versioning is by the model version (v3.0), not repo releases.
- Current `main` HEAD: `3ec07cb539150e52fdc547d0c636f662e2aa2649`
  (2026-11-05, "Flip shading normal for back-facing triangles…").
- WH's pinned commit `5cf11d785a38a83597e64ad0b6d15950bcd6b390`
  (2026-10-12, "Keep all mesh data consistent when pruning GNM vertices")
  **exists upstream**; upstream `main` is **27 commits ahead** of it,
  0 behind (GitHub compare API).
- Upstream's own `gnm/shape/data/versions/` folder also contains **no**
  `.npz` — upstream distributes weights only via CDN
  (`GNM.from_remote(...)` → Hugging Face Hub / Kaggle Models). WH holding
  no weights in-repo mirrors upstream's own layout.

### 2.2 Weights: `google/gnm-v3` on Hugging Face

- URL: https://huggingface.co/google/gnm-v3
- HF API facts: `private: false`, **`gated: false`**, card licence
  `apache-2.0`, created 2026-09-01, last modified 2026-09-02, current
  revision `c01e90d298d82301f9fd18f54806be751775cb7c`.
- Files:
  - `v3_0/gnm_head.npz` — **53,328,601 bytes** (~53.3 MB / 50.9 MiB),
    SHA-256 **`61d78bbfb4ad8e0b38495804a4caef3214d3df00f8c3f68761e63b41ce3747eb`**
    (HF LFS oid, cross-confirmed by the in-repo `v3_0/checksums.sha256`,
    whose entire contents are that hash + filename).
  - `README.md`, `v3_0/README.md`, `v3_0/checksums.sha256`, `.gitattributes`
- Licence lines from the HF model card (verbatim):
  - Front-matter: `license: apache-2.0`
  - *"The model is released under the **Apache 2.0 permissive license**,
    suitable for both academic research and commercial applications."*
  - *"## License — This project and model weights are licensed under the
    [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0)."*
    ← this sentence is the explicit weights coverage.
- Also mirrored on Kaggle Models as `google/gnm-v3` (per the model card).
  A third-party mirror page showed a *different* hash
  (`ec412eb8…`) in a release table; the authoritative HF LFS oid and the
  in-repo `checksums.sha256` agree on `61d78bbf…`, so the mirror table is
  treated as stale/unreliable. Kaggle's own hash was not independently
  verified (Kaggle API needs account auth) — use HF as the source.

### 2.3 The repo WH's script points at does not exist

`https://huggingface.co/google/gnm-3` returns **401 Unauthorized** (HF's
response for a nonexistent/private repo). There is no `google/gnm-3`.
The correct id is `google/gnm-v3`, and it is **public and ungated** today —
no HF token or access grant is needed, contrary to WH's docs.

---

## 3. MATCH / MISMATCH per item

| # | Item | WH holds | Upstream truth | Verdict |
|---|---|---|---|---|
| 1 | Provenance PR | Survey said PR #125 | GNM landed via **PR #592** (merged 2026-10-22, merge `6b004f70`); #125 is an unrelated roster-cards PR | ⚠️ **Survey citation wrong; pull itself real** |
| 2 | Code files | 29 upstream code/data blobs under `customization/tools/gnm/` | Same blobs at `google/GNM` @ `5cf11d7…` | ✅ **MATCH — 29/29 git blob SHAs identical, 0 mismatches** (incl. both semantic-sampler `.h5` files) |
| 3 | Licence file | `LICENSE.google-gnm`, 12,823 B, blob `4a7b3523e1405d867e2fc65e3d58c3346b565236` | `google/GNM` `LICENSE`, 12,823 B, blob `4a7b3523e1405d867e2fc65e3d58c3346b565236` | ✅ **MATCH — byte-identical Apache-2.0 full text** |
| 4 | Version pin | `UPSTREAM-COMMIT.txt` = `5cf11d7…`; specs say v3.0 / major V3 / head | Commit exists upstream (2026-10-12); v3.0 is upstream's only GNM Head release | ✅ **MATCH** |
| 5 | Freshness | Snapshot @ 2026-10-12 commit | Upstream `main` @ `3ec07cb5…` (2026-11-05), **27 commits ahead** | ⚠️ **BEHIND** — no functional version change (still v3.0 weights), but 27 upstream fixes not in WH |
| 6 | Param counts | Specs/catalog consistent with 253 identity + 383 expression | Upstream README: 253 (170+3+80) / 383 (100+100+150+32+1) | ✅ **MATCH** |
| 7 | Weights file | **Absent** — no `gnm_head.npz` in repo or in `~/.cache/wh-gnm/` | `google/gnm-v3` → `v3_0/gnm_head.npz`, 53,328,601 B, SHA-256 `61d78bbf…47eb` | ❌ **NOT HELD** |
| 8 | Weights licence | WH docs call weights "gated" | HF card: `gated: false`, `license: apache-2.0`, "project **and model weights** are licensed under Apache 2.0" | ✅ **Licence CONFIRMED clean** / ⚠️ WH's "gated" claim is **wrong today** |
| 9 | Fetch path | `wh_gnm_wireup.py`: `WEIGHTS_URL = https://huggingface.co/google/gnm-3/resolve/main/v3_0/gnm_head.npz`; `WH-INTEGRATION.md` repeats `google/gnm-3` + "401 without an authorized account" | Real repo is `google/gnm-v3`, public; `google/gnm-3` → 401 (nonexistent) | ❌ **BROKEN — fetch-weights can never succeed as written** |
| 10 | End-to-end proof | WH-INTEGRATION.md: tested via "synthetic-model round-trip" only | Real-weights run requires the .npz from item 7 | ❌ **UNPROVEN with real weights** |

---

## 4. What this means for Build-A-Bitch

- The Phase-1 survey's headline stands: **GNM Head v3 is a genuine
  FLAME replacement, Apache-2.0 for code AND weights** — now verified
  against primary sources (licence file blob hash + HF card text), not
  secondary write-ups.
- WH does **not** need a GNM re-pull to have legitimate code: what's on
  `main` is bit-for-bit upstream at its pinned commit.
- WH **cannot currently run GNM at all**: no weights on disk, and the
  one-command fetch is broken. Every downstream Phase-2/3 step
  (expression-separated identity fitting, matched-camera gate) is blocked
  on §5 step 1–3 only — a small fix, not a re-pull.

## 5. Exact fix / re-pull steps needed

1. **Fix the weights URL** (2 files on WH `main`, when a fix PR is
   authorized — not done here, this report is read-only):
   - `customization/tools/gnm/wh_gnm_wireup.py`: change
     `WEIGHTS_URL` to
     `https://huggingface.co/google/gnm-v3/resolve/main/v3_0/gnm_head.npz`
     and drop the "gated / needs token" notes (repo is public,
     `gated: false`; keep `--token` as an optional no-op).
   - `customization/tools/gnm/WH-INTEGRATION.md`: replace `google/gnm-3`
     with `google/gnm-v3` and remove the "Weights are gated (401…)" limit.
2. **Fetch the weights** (no account needed):
   `python3 wh_gnm_wireup.py fetch-weights` → lands at
   `~/.cache/wh-gnm/v3_0/gnm_head.npz`. Direct equivalent:
   `curl -L https://huggingface.co/google/gnm-v3/resolve/main/v3_0/gnm_head.npz`
3. **Verify before first use** (hard gate):
   file size must be **53,328,601 B** and
   `sha256sum gnm_head.npz` must equal
   `61d78bbfb4ad8e0b38495804a4caef3214d3df00f8c3f68761e63b41ce3747eb`.
   Any other hash = do not use; re-download from HF (not from mirrors —
   at least one mirror publishes a conflicting hash, `ec412eb8…`).
4. **First real-weights proof run:** `wh_gnm_wireup.py list-sliders` and
   one `export-glb` against the verified .npz, replacing the
   synthetic-round-trip claim in `WH-INTEGRATION.md` with the real result.
5. **Optional code refresh** (not required for licence/version
   correctness): re-copy `gnm/shape/` from `google/GNM` `main`
   (`3ec07cb539150e52fdc547d0c636f662e2aa2649`) over
   `customization/tools/gnm/`, preserving WH's extras (`WH-INTEGRATION.md`,
   `wh_gnm_wireup.py`, `LICENSE.google-gnm`, `README.upstream.md`),
   update `UPSTREAM-COMMIT.txt`, and re-run the blob-diff from §3 item 2
   to prove the new snapshot is again byte-identical.
6. **Correct the survey citation:** the GNM pull is PR **#592**
   (branch `worker6/toolchain-mblab-gnm-mpfb2`, merged 2026-10-22),
   not PR #125.

## Sources

- WH PR #125 — https://github.com/mhvnsnt/western-heart/pull/125
- WH PR #592 — https://github.com/mhvnsnt/western-heart/pull/592
- WH GNM tree (main) — `customization/tools/gnm/` in
  https://github.com/mhvnsnt/western-heart
- Upstream code — https://github.com/google/GNM
  (pinned commit `5cf11d785a38a83597e64ad0b6d15950bcd6b390`;
  HEAD `3ec07cb539150e52fdc547d0c636f662e2aa2649`)
- Upstream weights — https://huggingface.co/google/gnm-v3
  (file `v3_0/gnm_head.npz`; `v3_0/checksums.sha256`)
- GNM Head technical report — https://arxiv.org/abs/2607.23687
