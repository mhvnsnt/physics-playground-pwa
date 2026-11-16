# Pond boots landing — DONE, live at v55

- Base verified before touching: main HEAD `213b771` (v54, 52 entries).
- GLB commit: `e49aef1f8ae4c46b2155fabc9c2dff8d79e69d1f` — ONLY `examples/pond/Pond.glb`
  replaced: 7,053,488 B (old, bare feet + wedge) → 11,763,020 B (boots build),
  SHA-256 `212050a6bfdc3552b5d013492046faa316e9865e3ae7dc15a61042b2a21c8bd1`,
  new git blob `d8990b6ea14f37696bfcac8a9324f6cfce341736`. Old file NOT kept alongside.
  No .blend files added.
- Code commit: `aec809ac7e8a2bed5c29a17ea3c9429971b9c265` — ONLY 3 files:
  `sw.js` (cache v54 → v55, header note), `content/models.json` and
  `content/models-data.js` (Pond notes: 52-bone → 224-bone original rig,
  boots-corrected 2026-11-04, 10 images, 8 meshes, rig-mapping warning).
  Full diff vs base: exactly 4 files, 4 insertions / 4 deletions (+ binary swap).
- Push: `213b771..aec809a` to main, confirmed via GitHub API.
- Live Vercel verification (after deploy lag; first check still showed v54):
  sw.js serves `physics-playground-v55`; `examples/pond/Pond.glb` serves
  Content-Length `11763020`; models-data serves 52 entries with the updated
  Pond notes; Pond is served, not device-only.

Method notes (for the record):
- Full clone failed twice on this network (TLS disconnect on ~600 MB tree);
  used a `--filter=blob:none --depth 1 --no-checkout` partial clone, then
  built both commits with plumbing (`hash-object`, `mktree --missing`,
  `commit-tree`) on temp trees, because `git status`/`git add` in a
  --no-checkout clone shows the whole tree as deleted and a naive commit
  would have committed deletions. The pushed diff proves only the 4
  intended files changed.
- `git read-tree HEAD` failed repeatedly on a promisor fetch (connection
  reset on one tree object); the mktree chain avoided it.

Caveat carried (not fixed by this push):
- The game side must use the 224-bone original rig mapping for Pond, not
  the old 52-bone mapping (old profile/moveset were written for 52 bones).
  In-game Pond is NOT claimed fully wired until a headed check shows Pond
  loading and moving on the new rig.
