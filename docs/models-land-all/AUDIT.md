# Land every model — AUDIT (2026-11-06 ~02:00 UTC)

Jay's order (2026-11-06 ~01:55, replying to the live Models screen):
"Change this for every model do that they all land and load from the repo."
Repo: `mhvnsnt/physics-playground-pwa`, main HEAD `a8d580ae` (checked live via
`gh api` tree + `get_file_contents`). Live site at that HEAD still runs the
OLD code — the fix is staged, not landed (see §4).

## Verdict in plain words

**Every model on Jay's list is ALREADY in the repo, and the manifest already
says every one of them is served.** Nothing is missing. The screen Jay
pasted says "Load from this device" because of ONE stale hardcoded list in
the app's old menu code (`lab/lab-boot.js` lines 20–29): it names 7 of the
9 favorites as device-only, from before the favorites landed in the repo
(2026-11-04). The fix for that list is already written and staged
(live-fix batches 1–3) — it only needs Jay's tap on the push card, then a
Vercel redeploy, and every model reads "In the app".

**Qhala is not wired any differently from the rest.** In `content/models.json`
she is served exactly like everyone else (entry exists, no `deviceOnly`,
source `local`). The only thing that ever made her special is that same
hardcoded favorites list, which happens to name her as served. Applying
"Qhala's pattern" to the rest means: set each favorite's `servedName` to
her entry name and her note to "In the app" — which is exactly what staged
batch 2 does for all nine.

## §1 — The root cause (measured, not guessed)

- `content/models.json` (main `a8d580ae`): **52 entries**, one per name on
  Jay's list. **0 entries have `deviceOnly: true`. 0 entries have source
  `terabox`.** 12 entries carry explicit `deviceOnly: false` (the 9
  favorites + Kiriko full, Qhala complete, Astra, Rahkasa, Milking machine);
  the other 40 carry no `deviceOnly` field, which the served rule treats
  as served. Served rule (in `model-viewer.js` + `lab.js`): entry exists
  AND `deviceOnly` is not true AND source is not `terabox` AND `local`
  is not true. **All 52 pass.**
- `content/models-data.js`: **52 entries, identical names in identical
  order to models.json** (verified by parse + compare). In sync. It is
  generated from models.json ("do not hand-edit").
- `model-viewer.js` (the Models tab list): renders each served entry with
  a **"3D" badge** (line 160: `terabox` → TeraBox, `m.local` → Device,
  otherwise → 3D). The roster in Jay's screenshot shows "3D" — those
  already load from the repo. The viewer only shows "Load from this
  device" when `entry.deviceOnly` is true (line 257) — which is true for
  **no** entry.
- The favorites box in Jay's screenshot is the **v1 boot/menu favorites
  box** (`lab/lab-boot.js`, `plFavBox` in the Models panel). Its
  hardcoded table (lines 20–29) reads word-for-word what Jay pasted:
  Adri/Kiriko/Daldri/Conduit/Melanie/Kasumi/Chun-li = `servedName: null`,
  "Load from this device"; Qhala = `servedName: 'Qhala'`, "In the app";
  Jessy 2.0 = "Listed — file loads from device". The bottom card
  ("Kiriko (original) is not served by the app...") is the same v1
  device-load path. **This table is the whole defect.**
- `content/on-disk-models.json` in the repo still calls Lae'zel and
  Jessy "device-only" — it is a stale historical record. It is NOT read
  by the app (no reference in any fetched app file). Not a loading
  blocker; noted for cleanup, not a code change.

## §2 — Per-model table (52/52: GLB in repo + manifest served)

Sizes are the repo blob sizes at main `a8d580ae` (via git tree). Status
LANDED = file in repo + manifest served. "Served file" notes are from
`models.json` notes, not re-measured here.

| # | Model | Repo GLB path | Size (B) | Manifest | Status |
|---|---|---|---|---|---|
| 1 | Adri | examples/adri/Adri.glb | 85,331,312 | served, deviceOnly:false | LANDED (see §3: better file exists, blocked) |
| 2 | Kiriko | examples/kiriko/Kiriko.glb | 27,063,092 | served, deviceOnly:false | LANDED (see §3) |
| 3 | Qhala | examples/qhala/Qhala.glb | 3,531,852 | served | LANDED (parked — do not touch) |
| 4 | Daldri | examples/daldri/Daldri.glb | 31,740,268 | served, deviceOnly:false | LANDED |
| 5 | Conduit | examples/conduit/Conduit.glb | 44,804,972 | served, deviceOnly:false | LANDED (working version; finished 100% version still owed per notes) |
| 6 | Melanie Hazelton | examples/melanie/Melanie.glb | 80,391,596 | served, deviceOnly:false | LANDED (working version; finished 100% version still owed per notes) |
| 7 | Jessy 2.0 | examples/jessy/jessy_phone.glb | 15,701,368 | served | LANDED (7 actions, all 0 frames) |
| 8 | Kasumi | examples/kasumi/Kasumi.glb | 45,008,308 | served, deviceOnly:false | LANDED (working version; morphs not baked per notes) |
| 9 | Chun-li Summer | examples/chunli-summer/ChunliSummer.glb | 18,728,556 | served, deviceOnly:false | LANDED (working version; morphs not baked per notes) |
| 10 | Scarlett | examples/scarlett/Scarlett.glb | 19,910,992 | served | LANDED |
| 11 | Madelyn | examples/madelyn/Madelyn.glb | 3,827,096 | served | LANDED |
| 12 | Pond | examples/pond/Pond.glb | 11,763,020 | served | LANDED — boots version already in repo (SHA matches pond_boots.glb, §3) |
| 13 | Ryusan | examples/ryusan/Ryusan.glb | 2,121,260 | served | LANDED (0 embedded textures in file — WH fix lane baking; refresh pending per notes) |
| 14 | Tobi | examples/tobi/Tobi.glb | 4,119,856 | served | LANDED |
| 15 | Menajerii | examples/menajerii/Menajerii.glb | 13,896,480 | served | LANDED (0 embedded textures in file — WH fix lane baking; refresh pending per notes) |
| 16 | Megami | examples/megami/Megami.glb | 19,511,148 | served | LANDED |
| 17 | Chatur | examples/chatur/Chatur.glb | 2,361,776 | served | LANDED |
| 18 | Lae'zel | examples/laezel/laezel_real.glb | 4,756,452 | served | LANDED (real clip frames 1–501, demo excerpt 1–150) |
| 19 | Yeah!-Chan (gal) | examples/yeahgal/yeahgal_phone.glb | 4,818,840 | served | LANDED (12-frame action only) |
| 20 | Spooki | examples/spooki/spooki_phone.glb | 2,706,916 | served | LANDED (0 actions) |
| 21 | Halloween toys (HTST) | examples/props/htst_variant2_phone.glb | 14,503,888 | served | LANDED |
| 22 | Overwatch themed plugs (OWTBP) | examples/props/owtbp_phone.glb | 3,364,816 | served | LANDED |
| 23 | Speculum | examples/props/speculum_phone.glb | 208,928 | served | LANDED |
| 24 | Fusta | examples/props/fusta_phone.glb | 215,720 | served | LANDED |
| 25 | CandyShop candycorn | examples/props/candycorn_phone.glb | 6,560 | served | LANDED |
| 26 | Cum Geometry v3 | examples/props/cum_geometry_phone.glb | 95,532 | served | LANDED |
| 27 | UAL Mannequin (Quaternius) | content/animations/ual_standard.glb | 6,671,104 | served | LANDED (46 clips) |
| 28 | KayKit Knight | content/animations/kaykit_knight.glb | 3,659,532 | served | LANDED (76 clips) |
| 29 | Business Man (Quaternius) | content/animations/business_man.glb | 1,529,248 | served | LANDED (24 clips) |
| 30 | Essi | examples/essi/Essi.glb | 12,701,728 | served | LANDED |
| 31 | Poppy | examples/poppy/Poppy.glb | 11,290,196 | served | LANDED |
| 32 | O'rn | examples/orn/Orn.glb | 20,017,256 | served | LANDED |
| 33 | MrSmith | examples/mrsmith/MrSmith.glb | 10,661,612 | served | LANDED |
| 34 | KirillVolkov | examples/kirillvolkov/KirillVolkov.glb | 7,741,220 | served | LANDED |
| 35 | Baigo | examples/baigo/Baigo.glb | 6,794,744 | served | LANDED |
| 36 | Lestya | examples/lestya/Lestya.glb | 3,785,300 | served | LANDED |
| 37 | BioFemale | examples/biofemale/BioFemale.glb | 10,248,792 | served | LANDED |
| 38 | Succubus | examples/succubus/Succubus.glb | 12,078,648 | served | LANDED |
| 39 | Piranha Plant | examples/piranha-plant/PiranhaPlant.glb | 20,382,992 | served | LANDED |
| 40 | GoldenThumbs | examples/goldenthumbs/goldenthumbs_phone_clip.glb | 876,948 | served | LANDED |
| 41 | Studio Female | examples/studio-female/studio_female_clip.glb | 3,531,488 | served | LANDED |
| 42 | Build-A-Bod Female | examples/buildabod/buildabod_phone_clip.glb | 1,682,040 | served | LANDED |
| 43 | Wolf womens | examples/wolf-womens/wolf_womens_phone.glb | 3,342,616 | served | LANDED (skinned clip still owed per notes) |
| 44 | Wolf werewolf | examples/wolf-werewolf/wolf_werewolf_phone.glb | 6,650,388 | served | LANDED |
| 45 | Yeah boy | examples/yeahboy/yeahboy_phone.glb | 5,439,332 | served | LANDED |
| 46 | Town square lot | examples/environments/town-square-lot.glb | 83,720 | served | LANDED (environment, not a character) |
| 47 | AnalHook | examples/props/AnalHook_phone.glb | 47,460 | served | LANDED |
| 48 | Kiriko full | examples/kiriko/Kiriko_full.glb | 39,333,284 | served, deviceOnly:false | LANDED (see §3) |
| 49 | Qhala complete | examples/qhala/Qhala_complete.glb | 30,880,812 | served, deviceOnly:false | LANDED (parked — do not touch) |
| 50 | Astra | examples/astra/Astra.glb | 29,632,116 | served, deviceOnly:false | LANDED (see §3: fixed file exists, textures blocked) |
| 51 | Rahkasa | examples/rahkasa/Rahkasa.glb | 51,012,464 | served, deviceOnly:false | LANDED |
| 52 | Milking machine v1.03 | examples/props/milking_machine_v1.03.glb | 26,242,976 | served, deviceOnly:false | LANDED (prop, not a character) |

**Missing from the repo: none. Missing from the manifest: none.**
(Repo also holds ~30 further GLBs — toy set, extra props, `content/props/`
furniture — not on Jay's list and not in `models.json`; out of scope.)

## §3 — Better files on disk (replacements, all BLOCKED — not staged as payload)

These are real files, measured, with exact blockers. None is copied into
`stage/` as a pushable file: three exceed GitHub's 100 MB per-file limit
(a split served GLB cannot load in the app), and the fourth has a known
texture blocker. Staging them as payload would fake progress. They are
inventoried in `stage/MANIFEST.md` with SHAs + repo destinations + the
exact next step each.

| File on disk | Size (B) | SHA-256 | Would replace | Blocker (exact) |
|---|---|---|---|---|
| `favorites-source-fix/exports/Adri_phone.glb` | 129,039,208 | `bd6ea62854787f69cd10f2c123f48bf38e3caae9e7bd6f4101263715f5231f2f` | `examples/adri/Adri.glb` (85,331,312 B, 1 frozen clip) | **Oversize**: 129 MB > GitHub 100 MB per-file limit — cannot push as one file. **Motion defects** (HOLD2): Adri 301 left forearm pinned + right thigh jumpy (atan2/clamp), arms TWIST on local Y instead of swinging — v2 re-bake + map/axis diagnosis owed, then a phone-size (<100 MB) export. Adri coordinator owns it. |
| `favorites-source-fix/exports/Kiriko_phone.glb` | 134,085,044 | `87625198734d8a2fe2757afcc45dc413e22bbfe91c3bee794ce773357dd17eb7` | `examples/kiriko/Kiriko.glb` (27,063,092 B, 0 anims) | **Oversize**: 134 MB > 100 MB limit. Kiriko 5b (v2 clip + jiggle bake) deferred behind the v151 agent; phone-size (<100 MB) export owed after that. |
| `favorites-source-fix/exports/Adri_motion.glb` | 122,815,804 | `b9839ab2aa2086859ef9441ebaea9dc141fa42ae99815cde0010d70d79b42850` | — (motion file, not a phone model) | **Oversize**: 122 MB > 100 MB limit. Motion proof file for the Adri coordinator; not a served-model replacement. |
| `no-regen-work/kiriko_phone_full.glb` | 140,996,100 | `fbfafda2fbcb235f9e97a17349012e91be3e896ef174accd814cb0043bbd8ddf` | `examples/kiriko/Kiriko_full.glb` (39,333,284 B) | **Oversize**: 141 MB > 100 MB limit. **Unverified** vs the served file — no side-by-side check recorded (no-regen original-first check exists for the pipeline, not a served-file comparison). Needs phone-size export + side-by-side verify vs served `Kiriko_full.glb`. |
| `all-models-fix/astra/astra_fixed.glb` | 30,316,956 | `d18f015a6b620e9c56271692f5234829ff64ff0f4a05c06c8d395b6a1260b479` | `examples/astra/Astra.glb` (29,632,116 B; ships a foreign `TOBI_u_1_2_WHtimed` animation + 1 image) | **Textures BLOCKED** (per `FIX-REPORT.md` header): restores original meshes/rigs/morphs (241 morph targets, 3 skins) but the texture fix is blocked. Next step: resolve the texture block, then side-by-side verify vs served `Astra.glb`. Size is fine (30 MB). |
| `missing-favorites-work/qhala/qhala_phone.glb` (67,346,196 B, SHA `5e0b7a26…`) and `qhala_phone_fixed.glb` (29,317,240 B, SHA `87919ff3…`) | — | — | `examples/qhala/Qhala.glb` / `Qhala_complete.glb` | **Qhala is PARKED.** Her v153 lane owns her files. Recorded only — no staging, no push. |
| `pond-boots-work/pond_boots.glb` | 11,763,020 | git hash `d8990b6e…` | `examples/pond/Pond.glb` | **Already landed.** Local git hash-object == repo blob SHA `d8990b6ea14f37696bfcac8a9324f6cfce341736`. Nothing to stage; Pond coordinator's verify step confirms. |

On-disk GLB sweep (excluding retarget-library files `video-mocap/retarget*`,
local repo checkouts, and test/source files) found no other roster-model
phone GLB. The ~90 Adri retarget GLBs are per-video animation-library
files, not app models.

## §4 — The wiring change (staged diff — nothing pushed)

**No `models.json` / `models-data.js` change is needed.** Both already list
all 52 as served and are in sync. The fix is code-only, and it is already
staged in `~/workspace/live-fix/land/` (live-fix batches 1–3, SHAs
re-verified 2026-11-06 — all six match `LAND-STATUS.md` exactly):

| Batch | Files (staged) | What it fixes for this order |
|---|---|---|
| 1 — world | `lab/lab-menus-v6-world.js` (SHA `e00a0124…`), `lab/lab.js` (`cf4e29e4…`) | Featured roster repointed to served files; swap/clock/NPC tick; Talk/Act/Gift |
| 2 — menu/boot | `lab/lab-boot.js` (`96238d70…`), `lab/lab-mainmenu-v2.js` (`8f948a63…`) | **THE fix for Jay's screenshot**: v1 FAVORITES table corrected — all nine favorites `servedName` set + note "In the app" (verified in the staged file, lines 35–43); v2 derives served from `models.json` at runtime; v1 favorites box removed when v2 builds; Adri default (was Qhala) |
| 3 — viewer | `model-viewer.js` (`a8dde0ba…`), `styles.css` (`6f64cd75…`) | Tap-to-poke pulse, honest "No clip" Pause, vertical scrolling 52-model list |

Do NOT duplicate these files into `models-land-all/stage/` — they live in
`~/workspace/live-fix/land/` with their own push procedure
(`LAND-STATUS.md`: push in order 1→2→3, re-verify HEAD before each,
approval card per push).

**What landing batches 1–3 changes on the live site:** the favorites box
reads "In the app" for all nine favorites; tapping one loads her served
GLB from the repo; the roster keeps its "3D" served rows; Play never
dead-ends at a file picker. The parent still owes the headed live
playthrough proof after landing (load → swap → poke/orbit/zoom →
Talk/Act/Gift/Studio → Play → world alive).

## §5 — HELD Grokbot branch GLBs (Jay's call — do NOT push)

Measured live: Grokbot branch `feat/source-first-roster-and-dcc` vs main
`a8d580ae` — **31 GLBs differ (9 branch-only + 22 modified)**. The earlier
count of 28 was from pull-in time; the branch has moved since. These are
the UAL-clip-injected versions (the patch disclosed only in a side JSON,
not the PR body or catalog — the #50 flag). Pushing any of them would
overwrite main's files with Grokbot's injected-clip versions. **Held.**

Branch-only (9):
`examples/adri/Adri_study_phone.glb`, `examples/adri/Adri_walk_phone.glb`,
`examples/kiriko/Kiriko_study_phone.glb`, `examples/kiriko/Kiriko_study_v5.glb`,
`examples/kiriko/Kiriko_walk_phone.glb`, `examples/pond/Pond_study_phone.glb`,
`examples/pond/Pond_ual_phone.glb`, `examples/pond/Pond_walk_phone.glb`,
`examples/qhala/Qhala_ual_phone.glb`

Modified vs main (22 — 21 are the documented UAL-patch set, 1 unaccounted):
`examples/adri/Adri.glb`, `examples/biofemale/BioFemale.glb`,
`examples/chatur/Chatur.glb`, `examples/chunli-summer/ChunliSummer.glb`,
`examples/conduit/Conduit.glb`, `examples/daldri/Daldri.glb`,
`examples/essi/Essi.glb`, `examples/jessy/jessy_phone.glb`,
`examples/kasumi/Kasumi.glb`, `examples/kiriko/Kiriko.glb`,
`examples/kiriko/Kiriko_full.glb`, `examples/kirillvolkov/KirillVolkov.glb`,
`examples/madelyn/Madelyn.glb`, `examples/megami/Megami.glb`,
`examples/menajerii/Menajerii.glb`, `examples/mrsmith/MrSmith.glb`,
`examples/orn/Orn.glb`, `examples/poppy/Poppy.glb`,
`examples/rahkasa/Rahkasa.glb`, `examples/scarlett/Scarlett.glb`,
`examples/succubus/Succubus.glb`,
`examples/wolf-werewolf/wolf_werewolf_phone.glb`

## §6 — What can be pushed now vs what needs Jay

**Can be pushed now (parent runs it, Jay taps the card per push):**
live-fix batches 1–3 (6 files, §4). That is the whole "load from the
repo" fix for Jay's screenshot. No GLB payload is needed — all 52 are
already in the repo.

**Needs Jay (decisions, not work):**
- Push-card taps for batches 1–3 (three approvals; batch 1 already
  expired untapped twice — do not start a push unless Jay is present).
- The 31 held Grokbot GLBs (§5): land, hold, or drop — his call.
- Whether the oversize source-fix files (Adri/Kiriko phone) should be
  re-exported under 100 MB as served replacements once their motion
  is proven (Adri coordinator owns the call).

**Blocked on other work (exact next step each):**
- Adri_phone.glb / Kiriko_phone.glb → Adri coordinator: v2 motion fix +
  proof video + phone-size (<100 MB) export.
- kiriko_phone_full.glb → phone-size export + side-by-side vs served
  `Kiriko_full.glb`.
- astra_fixed.glb → resolve the texture block, then side-by-side vs
  served `Astra.glb`.
- Ryusan / Menajerii (0 embedded textures in served files) → WH fix
  lane texture bake + refresh (noted in models.json; not this job).
- Conduit / Melanie / Kasumi / Chun-li "working versions" → finished
  100% versions still owed per models.json notes.

## Method note

Measured from real bytes: repo tree via `gh api` (recursive, main
`a8d580ae`), `models.json` + `models-data.js` parsed and compared,
staged land files re-hashed, Pond verified by `git hash-object` vs repo
blob SHA, branch diff via tree SHA comparison, on-disk GLBs inventoried
by `find` + `sha256sum`. Nothing was pushed, nothing on the live site
was touched, the v151 work and Qhala were not touched, no long job was
killed.
