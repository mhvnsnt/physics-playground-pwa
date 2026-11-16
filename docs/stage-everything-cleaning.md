# Stage everything — cleaning recommendation: DO NOT CLEAN LOCAL DISK YET

**Decision: DO NOT CLEAN local disk yet.** Reason: 464 binary files totalling about 4.91 GB (plus two Blender installs) are NOT remotely staged by any verified route. Deleting them now would lose the only copies of original downloads, phone GLBs, and Blender installs.

## What IS safe to clean (only after Jay confirms, and only these)

- Browser profile/cache in .hatch-browser/ (~856 MB) — not user work, not staged, not needed for the repo. Still do NOT delete in this job; it is listed here for Jay's separate go-ahead.
- Nothing else is declared safe in this job.

## What is NOT safe to clean, item by item

- browser_downloads/ (original downloads) — NOT remotely staged. Keep until Release/TeraBox staging is verified.
- real-model-demo-v2/ blends + GLBs — NOT remotely staged. Keep.
- hold-none-work/phone-glbs/ + all-models-work/phone-glbs/ — NOT remotely staged (served menu is device-only for a reason). Keep.
- local-models/primaries/ — NOT remotely staged. Keep.
- blender/ tarball + pieces + extracted install — NOT remotely staged. Keep all three until one remote copy is verified; pieces and tarball are duplicates of each other, extracted install is the running copy — do NOT delete the running copy before a remote copy exists.
- kiriko-here-work/ Blender 4.2.3 + render frames — sibling Kiriko render job still running; do NOT clean while that job is unfinished.
- kiriko-here.png (1.1 MB, in-chat Kiriko image) — binary, NOT repo-staged. Keep until Jay has it in chat / a Release copy exists.

## What IS verified in the repo after this job

- The three new text docs in this push (inventory, binary-status, cleaning), verified by repo read-back (see parent report for new HEAD and file SHAs).
- Earlier text/code/docs landings remain as reported in their own jobs; they are NOT re-verified file-by-file in this job, and this doc does not claim otherwise.

## Next steps to make cleaning safe

1. Jay signs into TeraBox in person, or a Release is created — upload the 25 Blender pieces + tarball, plus the model binaries (or at least the original downloads + phone GLBs).
2. Parent agent reads back the remote listing / release assets and confirms sizes/SHAs match this inventory.
3. Only then, with Jay's go-ahead, delete local copies item by item, starting with exact duplicates (Blender tarball vs pieces vs extracted install, and duplicate astra_animated.glb in real-model-demo/ vs real-model-demo-v2/).

