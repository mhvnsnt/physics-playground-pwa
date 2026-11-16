# Stage everything — inventory and verification (before any local cleaning)

Jay order 2026-11-02 ~22:53 CST: stage everything in the repo and verify it is all there BEFORE cleaning local disk.
This job does NOT clean or delete any local file. Cleaning is a separate step after Jay sees this verified list.

## What 'staged in the repo' can and cannot mean here

- Snapshot push (the connector route used for this repo) accepts ONLY UTF-8 text files, at most 2,000 files and 16 MiB total per snapshot. It rejects binaries wholesale — tested 2026-11-02: Blender piece part00 rejected as 'not UTF-8'.
- Therefore: text/code/docs/JSON/Markdown CAN be staged in the repo. Binaries (GLB, blend, rar, zip, tar.xz, pieces, PNG, MP4, FBX) CANNOT be staged by snapshot push, even in 15 MiB pieces.
- Binary staging routes are, in order: (1) GitHub Release asset — one file, no splitting needed, NOT yet created for this repo; (2) TeraBox upload — needs Jay signed in in person in a browser, NOT yet completed; (3) Git LFS — NOT established in this repo. None of those is claimed as done in this job.
- Local disk: workspace measured 9.3 GB (du), disk 150 GB total, 142 GB free. Cleaning is NOT urgent and MUST NOT happen until binaries are remotely staged by a route above.

## Local inventory — top directories (measured 2026-11-03, file-walk totals)

| Directory | Bytes | Files | Notes |
|---|---|---|---|
| blender | 2420.12 MB | 6441 | Blender 5.2.0 install + tarball + 25 staging pieces + smoke test (duplicates tarball/pieces/extracted) |
| kiriko-here-work | 2264.74 MB | 5693 | Blender 4.2.3 install + tarball + Kiriko render frames/scripts (sibling Kiriko render job) |
| real-model-demo-v2 | 1391.77 MB | 132 | Lae'zel, Adri, Kiriko, Build-A-Bod blends + GLBs + demo pages |
| five-other-v2 | 1347.17 MB | 9052 | Includes godot.zip and other tool binaries — see binary list |
| browser_downloads | 1149.77 MB | 25 | Original downloads: Lae'zel zip, Kiriko rar, Adri rar, Jessy, Wolf, etc. |
| .hatch-browser | 855.55 MB | 5673 | Browser profile/cache — NOT user work, do not stage, safe to ignore for repo purposes |
| hold-none-work | 462.91 MB | 459 | Phone GLBs + held-back repaired blends |
| local-models | 316.61 MB | 3 | Primaries: MPFB zip, Blender Studio zip, GoldenThumbs blend |
| all-models-work | 124.45 MB | 15 | Phone GLBs for served menu models |
| real-model-demo | 70.93 MB | 37 |  |
| five-other | 63.44 MB | 4209 |  |
| kiriko-viewer | 57.95 MB | 1 |  |
| finish-everything | 31.00 MB | 24 |  |
| blender-top3-work | 13.96 MB | 22 |  |
| laezel-biomech | 12.14 MB | 5 |  |
| laezel-wire-100 | 6.06 MB | 4 |  |
| ranking-proof | 6.05 MB | 1 |  |
| onboarding_tour | 2.81 MB | 4 |  |
| agents | 2.24 MB | 95 |  |
| user | 1.18 MB | 13 |  |
| proactivity | 0.81 MB | 20 |  |
| self_improvement | 0.42 MB | 18 |  |
| landing-stage2 | 0.31 MB | 24 |  |
| landing-stage1 | 0.28 MB | 83 |  |
| feed | 0.23 MB | 3 |  |
| landing-all | 0.21 MB | 9 |  |

Binary files found outside Blender install trees: 464, total 4684.83 MB. Full list is in docs/stage-everything-binary-status.md.

## Text files staged in this job

- docs/stage-everything-inventory.md — this file
- docs/stage-everything-binary-status.md — full binary list with route/status per item
- docs/stage-everything-cleaning.md — item-by-item cleaning recommendation (DO NOT CLEAN YET for binaries)

Text/code/docs already landed in earlier jobs (not re-pushed here, to avoid divergence): ranking docs, Lae'zel wiring/bone-map/profile, Lae'zel biomechanics, Blender original-first pipeline + Original Viewer lab, deployable-build Lae'zel Biomechanics lab (cache v21), Blender install + staging manifest docs. Those landings were verified back in their own jobs with commit SHAs; this job verifies only the three new files below, by repo read-back.

