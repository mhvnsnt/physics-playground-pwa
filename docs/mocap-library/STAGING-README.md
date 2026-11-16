# Mocap index + CSVs + animation clips — STAGED for routing

Staged 2026-11-15 by the video-mocap landing worker (land job).
Source: `~/workspace/video-mocap` (52G). Coordinator routes this to
`mhvnsnt/physics-playground-pwa` (or elsewhere); this worker did NOT push.

## What is here

- `mocap-manifest.json` + `mocap-videos.csv` — full inventory: 947 video
  dirs, 677 with a raw mp4 (6.01 GB total raw), 99 top-100 ranked (all have
  raw + URL), 35 raw videos with NO recorded URL (cannot be re-fetched —
  highest risk), 242 FAILED dirs (no video downloaded). Every file hashed
  (SHA-256), URLs from motion-notes / links*.json / batch summaries /
  per-video info.json / FAILED.md + CLAIM.txt. Rank source:
  `index/top100-work-top100.json` (canonical top-100).
- `videoNNN/*.csv` (2,934 files, 2.05 GB) — all mocap CSVs, original
  directory structure kept.
- `retarget/*.glb` + `retarget-361-375/*.glb` (244 files, 12.23 GB) — the
  retargeted animation clips.
- `index/` (52 files) — URL sources (motion-notes.json, links*.json, batch
  results, fb-batch summaries, Miss Anjela chunks), retarget logs,
  build_library.py, and the canonical top-100 ranking files.
- `venv-rebuild-records/` — pip freeze + pyvenv.cfg for the three deleted
  venvs (venv 63 pkgs, yolo-venv 46, .tracker-venv 20; all PyPI-only,
  rebuildable). Venvs deleted 2026-11-15, ~2.9 GB freed (verified exclusive
  extents via filefrag first).

## Storage note — READ BEFORE DELETING ANYTHING

Staged copies are **reflink-shared** with the originals (plain `cp` on this
btrfs fs shares extents — verified: identical physical offsets, `shared`
flags, `df` unchanged at 54G avail while staging 14G logical). That means:

- Staging cost ~0 quota. Good.
- **Deleting an original while its staged copy exists frees NOTHING** — the
  staged copy keeps the extents alive. Delete staged copies first if the
  goal is headroom.
- `cp --reflink=always` does NOT work here (FICLONE blocked, EPERM);
  `shutil.copyfile`/sendfile writes REAL data (first attempt wrote ~8 GB
  real before quota hit — cleaned up). Use plain `cp` and verify with
  `df` + `filefrag`.

## Git eligibility (for the router)

- CSVs + JSONs + MDs: git-able (small files; 2.05 GB total CSVs is a lot
  for one repo — route in batches or to releases).
- GLBs: **many are 89–104 MB; GitHub blob limit is 100 MB** — files over
  100 MB CANNOT land in git at all. Those (and arguably all 12.23 GB)
  belong as release assets (e.g. clouddog-storage), not in the repo.
- Raw videos: landing as release assets in `mhvnsnt/clouddog-storage`,
  release `clouddog-mocap-20261115`, top-100 first — see
  `/tmp/landing/logs/video-mocap-log.md` for per-video status.

## Duplicates / special cases

- video44/v44.mp4 == video173/v173.mp4 byte-identical (SHA-256 25d35c55…);
  keep video173 (rank 35), video44 dropped from the ranking.
- video386 == video372 duplicate (keep 372, rank 5).
- 35 raw videos have no recorded URL — they can only survive via the
  release-asset landing; never delete one until its asset is verified.
