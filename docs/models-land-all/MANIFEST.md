# Models land-all — STAGE MANIFEST (2026-11-06)

Repo: `mhvnsnt/physics-playground-pwa`, main HEAD `a8d580ae`.
Full audit: `../AUDIT.md`. **Nothing in this manifest is pushed by this
task — the parent handles pushes, Jay taps the approval card.**

## Finding that shapes this manifest

**No GLB payload needs staging: all 52 models on Jay's list are already
in the repo with manifest entries served.** The "load from the repo" fix
is code-only (live-fix batches 1–3, §2 below). What IS staged here is the
inventory of better files on disk that would REPLACE served files — each
with its SHA, repo destination, and the exact blocker that keeps it from
being pushed. No GLB bytes are copied into `stage/`: the files already
live in their work dirs, and copying 400+ MB would only duplicate disk.
A split served GLB cannot load in the app, so oversize files are NOT
split-staged as payload.

## §1 — Replacement candidates (inventory only — all BLOCKED)

| # | File on disk (source of truth — do not copy) | Size (B) | SHA-256 | Repo destination | Blocker + exact next step |
|---|---|---|---|---|---|
| 1 | `~/workspace/favorites-source-fix/exports/Adri_phone.glb` | 129,039,208 | `bd6ea62854787f69cd10f2c123f48bf38e3caae9e7bd6f4101263715f5231f2f` | `examples/adri/Adri.glb` | Oversize (>100 MB git limit) + motion defects (Adri 301 forearm pinned, thigh jumpy, arm TWIST). Next: Adri coordinator v2 re-bake + map/axis diagnosis + proof video, then phone-size (<100 MB) export. |
| 2 | `~/workspace/favorites-source-fix/exports/Kiriko_phone.glb` | 134,085,044 | `87625198734d8a2fe2757afcc45dc413e22bbfe91c3bee794ce773357dd17eb7` | `examples/kiriko/Kiriko.glb` | Oversize (>100 MB) + Kiriko 5b deferred behind v151. Next: v2 clip + jiggle bake, then phone-size (<100 MB) export. |
| 3 | `~/workspace/favorites-source-fix/exports/Adri_motion.glb` | 122,815,804 | `b9839ab2aa2086859ef9441ebaea9dc141fa42ae99815cde0010d70d79b42850` | — (motion file, not a model) | Oversize (>100 MB). Adri coordinator's motion proof file; not a served-model replacement. |
| 4 | `~/workspace/no-regen-work/kiriko_phone_full.glb` | 140,996,100 | `fbfafda2fbcb235f9e97a17349012e91be3e896ef174accd814cb0043bbd8ddf` | `examples/kiriko/Kiriko_full.glb` | Oversize (>100 MB) + unverified vs served file. Next: phone-size export + side-by-side verify vs served `Kiriko_full.glb`. |
| 5 | `~/workspace/all-models-fix/astra/astra_fixed.glb` | 30,316,956 | `d18f015a6b620e9c56271692f5234829ff64ff0f4a05c06c8d395b6a1260b479` | `examples/astra/Astra.glb` | Textures BLOCKED (per FIX-REPORT.md). Size is fine. Next: resolve texture block, then side-by-side verify vs served `Astra.glb`. |
| 6 | `~/workspace/pond-boots-work/pond_boots.glb` | 11,763,020 | git hash `d8990b6e…` (= repo blob SHA) | `examples/pond/Pond.glb` | **Already landed** — identical to the repo file. Nothing to do. |
| 7 | `~/workspace/missing-favorites-work/qhala/qhala_phone.glb` (67,346,196 B, SHA `5e0b7a26…`) + `qhala_phone_fixed.glb` (29,317,240 B, SHA `87919ff3…`) | — | — | `examples/qhala/Qhala.glb` | **Qhala PARKED.** Recorded only. Her v153 lane owns her files. |

## §2 — The wiring payload (already staged — DO NOT duplicate here)

The fix for Jay's screenshot is live-fix batches 1–3 in
`~/workspace/live-fix/land/` (procedure + per-batch messages in
`~/workspace/live-fix/LAND-STATUS.md`). SHAs re-verified 2026-11-06:

| Batch | Repo path | SHA-256 |
|---|---|---|
| 1 | `lab/lab-menus-v6-world.js` | `e00a012485a55880cfbe4e477a15873519e6d2079089b3c9a6d74284cbccc797` |
| 1 | `lab/lab.js` | `cf4e29e4ce7c7a8f04a0364f9a3169715e56704a4f123997088868624bb66b16` |
| 2 | `lab/lab-boot.js` | `96238d70aca710e063de72a7bd804fb9e6f1a3b1d0f6c5a22e20cc69cef2c54b` |
| 2 | `lab/lab-mainmenu-v2.js` | `8f948a63f0652f7875d983d9496edd03930abee81257af6e1357912e530fb46c` |
| 3 | `model-viewer.js` | `a8dde0bad289bf596f69f652ef23de745fd4de62b0f46a539d9ee58f6c0f6255` |
| 3 | `styles.css` | `6f64cd75031c7ab7b7fff781df230634c67d3dc0d78a41b4a049b98b6c29a0d7` |

Batch 2 is the one that changes the favorites box: all nine favorites
get `servedName` + "In the app" (verified in the staged file, lines
35–43). No `models.json` / `models-data.js` change is needed — both
already list all 52 as served and are in sync.

## §3 — HELD (do NOT push)

31 Grokbot branch GLBs (9 branch-only + 22 modified vs main) — full list
in `../AUDIT.md` §5. Jay's call. Pushing any of them overwrites main's
files with UAL-clip-injected versions.

## §4 — Push order for the parent

1. Live-fix batch 1 → verify by remote read-back → batch 2 → verify →
   batch 3 → verify (re-verify HEAD `a8d580ae` before each; approval card
   per push — Jay must be present to tap; batch 1 already expired
   untapped twice).
2. Headed live playthrough proof after all three (Models tab: every
   favorite "In the app", tap loads served GLB; menu Play; world alive).
3. Replacement candidates (§1) only when their blockers clear — each
   needs its own push + verification; never bundle a blocked file with
   the wiring batches.
