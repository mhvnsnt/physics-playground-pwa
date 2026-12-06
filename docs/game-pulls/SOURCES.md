# Game pulls — sources & credits (2026-12-05)

The total-pull job pulled real code/data from the boss's own library
and the open-source world into `game-pulls/` on disk; this folder
carries the wiring files it produced into the repo, with credit.
Full index: the pull job's `INDEX.md` (79 MB total on disk; only the
small wiring files live in the repo — the pulled code stays on disk
and is the reference, not a vendored dependency).

## Pulled code (reference on disk, license as noted)
- **three-vrm** — github.com/pixiv/three-vrm, MIT, HEAD 6282b176.
  Reference implementation for `lab/core/vrm-springbone.js`; field
  shapes verified against its springbone + limit type packages.
- **Overgrowth source** — Wolfire's official open-source repo,
  Apache-2.0, HEAD 245fe482 (code only; game data stays commercial).
  Active-ragdoll rules in `overgrowth-active-ragdoll-rules.md`.
- **rapier.js** — github.com/dimforge/rapier.js, Apache-2.0,
  HEAD 9f638c53. The repo already vendors @dimforge/rapier3d-compat
  (see lab/core/rapier-loader.js); this pull is the bindings source
  the bridge work tests against.
- **mmd-parser** — github.com/takahirox/mmd-parser, MIT,
  HEAD f1b77f19. Parser reference for `lab/core/pmx-fsmp-adapter.js`.

## Spec / design data (no game files copied)
- **Toribash** — joint model + replay spec from the published
  community specification (forum.toribash.com). `toribash-joint-map.json`.
- **Gang Beasts** — study-only (closed game, boss owns it on Steam);
  `gang-beasts-grip-targets.json` is our own design targets, labelled.
- **Fire Pro / WWE 2K / TEKKEN** — study-only; editor/package/frame-data
  structure merged into `content/movesets/taxonomy.json`. No moves,
  clips, or data files taken from any of the three games.
