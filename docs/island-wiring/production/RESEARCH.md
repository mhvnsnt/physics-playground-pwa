# Production — research note (island game, Group 2)

Staged only. No Blender was run in this job (one-Blender-at-a-time rule).

## 1. Best-in-class reference per system

### 1a. Quest / narrative tooling — ink (inkle) + Yarn Spinner + Ren'Py
**How ink works (measured):** a flow language of knots and stitches with
choices, diverts, tunnels, threads, lists, and variables. The runtime is a
simple API: the game asks for the next line of text and the list of choices;
lines can also be instructions (trigger an animation, move the camera), and
the game can watch variables and run callbacks when they change. `inkjs` is
the TypeScript runtime that runs the same stories in a browser. Localization
has no native solution — the standard pattern is to use the returned string
as a lookup key in a translation JSON file. Used in production (inkle's own
games; 4.8k stars).
**How Yarn Spinner works (measured):** dialogue-tree language (`title:`,
`---`, `===`, `<<jump>>`, `<<set>>`, commands, variables, functions),
first-class Unity package, VSCode extension. Used in Night in the Woods,
A Short Hike, DREDGE, Venba. Commands fire game logic; dialogue lines drive
the rest.
**How Ren'Py works (measured):** a scripting language over Python
(`label start:`, `scene`, `show`, `with`, `menu:`, `jump:`), built for visual
novels, free and open source, with save/load, rollback, and dialogue
auto-advance built in; 8.x added HTML5/WebAssembly export (beta).
**What we wired:** our own JSON quest format (`quests.json`) that mirrors
the node/choice/condition/effect shape of ink and Yarn Spinner — nodes with
a speaker, a string-table key, choices with conditions and effects, gotos —
but as plain data, with no ink/Yarn code vendored. Four slice-1 quests are
staged (Adri ×2, Kiriko ×1, Qhala ×1), all draft status.

### 1b. Localization-ready text pipeline — gettext pattern + key-based JSON
**How the standard works:** no display text lives in code or in quest data.
Every string is a key in a table; the English file is the source; each
translation is a second file with the same keys; a missing key falls back to
English and is reported (never silently shown as a key). Placeholders
(`{name}`, `{area}`, `{count}`) are filled by the game and may be reordered
by translators but never dropped. Context notes travel with each string so
translators keep the tone. This is the gettext/ink-JSON pattern, rebuilt in
our own JSON.
**What we wired:** `strings.en.json` (locale `en`, every quest/UI/stage
string as a key with text + translator context + placeholder rules). The
production test validates that every quest textKey exists and every
placeholder is documented. No translation file exists yet — OWED (see
WIRED.md).

### 1c. Testing / CI — node:test + GitHub Actions (the repo's existing shape)
**How it works here:** the repo's CI runs Node 20; our staged tests use
`node --test` (built in, no dependency) so they run locally (Node v24.22.1
on this VM) and in CI unchanged. Every staged module in this job ships with
its test in the same folder, and every test asserts against measured data
(characters.json, retarget-plans.json, ACTS-CATALOG counts) rather than
invented numbers. **What exists already (REUSED):** `~/workspace/toolchain-wireup/tests/`
(studio-v1 tests), `~/workspace/optimization-wiring/tests/run_tests.sh`,
`~/workspace/gameplay-build/tests/gameplay.test.cjs`,
`~/workspace/facs-wiring/tests/test_facs_map.py`. **What we wired:** four
new test files, 32 tests total across Group 2 (see MANIFEST-group2.md).

### 1d. Performance budgets (phone-first) — glTF Transform + gltfpack + KTX2
**How the standard pipeline works (measured):** every GLB goes through an
optimizer before it ships. `gltf-transform optimize` (MIT) = dedup + prune +
Draco or meshopt geometry compression + texture compression; `gltfpack -cc`
(MIT) = aggressive meshopt compression, quantize, instancing, simplify.
Draco (Apache-2.0) compresses geometry 5–10× but decodes slowly on load
(~50–200 ms CPU); meshopt (MIT) compresses geometry AND animation, decodes
in ~3–5 ms, and is the modern default for animated characters — never both
on one primitive. KTX2/Basis (`KHR_texture_basisu`) keeps textures GPU-
compressed: a 2048² PNG decompresses to ~16 MB in VRAM, KTX2 stays ~4 MB
(4–8× saving); use ETC1S for colour, UASTC for normal maps. WebP/AVIF only
shrink download size, not VRAM. Budgets that hold up on mid-range phones:
a few MB per model, textures ≤ 2048², tens of thousands of triangles per
hero asset, draw calls (meshes × materials) in the low hundreds per scene,
DPR capped at 2. A raw 40 MB GLB typically becomes 4–8 MB with Draco + KTX2.
**What exists already (REUSED):** `~/workspace/optimization-wiring/scripts/glb_optimize.py`
(meshopt default for animated characters, Draco for static props only,
exits 2 with the install command if gltfpack is missing — never writes a
fake "optimized" file), `split_piece.py` / `push_chunk.sh` (split oversize
files under git's per-file limit, verified by reassembly hash),
`blender_queue.sh` (one Blender at a time, flock + 60-min wait).
**What we wired:** `budgets.md` (per-asset budgets) + `budget_check.mjs`
(validates the budgets against the measured inventory). **Result, measured:**
52 characters total 745.9 MB; 24 over the 8 MB target, 16 over the 15 MB
hard ceiling, 30 fail at least one check; slice-1 scene (Adri 81.4 +
Kiriko 25.8 + Qhala 3.4 MB) = 110.6 MB vs a 30 MB scene target. Slimming is
OWED, not done — the checker proves it instead of hiding it.

## 2. Top-10 tools / patterns for THIS system

| # | Tool / pattern | What it does here | Licence | Cost |
|---|---|---|---|---|
| 1 | ink / inkjs (inkle) | Reference for quest node/choice/variable shape | MIT | Free |
| 2 | Yarn Spinner (Secret Lab) | Reference for dialogue-tree format + commands | MIT | Free |
| 3 | Ren'Py | Reference for VN scripting + save/rollback patterns | MIT | Free |
| 4 | Twine (Harlowe/SugarCube) | Prototype unlock chains as a passage graph before wiring | GPL-3.0 | Free |
| 5 | gettext / key-based JSON string tables | Localization pattern (keys + fallback + context) | Pattern (own JSON) | Free |
| 6 | glTF Transform CLI (`@gltf-transform/cli`) | GLB optimizer: dedup/prune/meshopt/Draco/KTX2 | MIT | Free |
| 7 | gltfpack / meshoptimizer | Aggressive meshopt compression for animated characters | MIT | Free |
| 8 | Draco (Google) | Geometry codec for static props (never with meshopt on one primitive) | Apache-2.0 | Free |
| 9 | KTX-Software (`toktx`) + Basis Universal | KTX2 GPU-compressed textures (ETC1S colour / UASTC normals) | Apache-2.0 | Free |
| 10 | node:test (built-in) + GitHub Actions | Tests + CI, no new dependency | Node.js licence (MIT) | Free |

Nothing paid. Items 6–9 are REUSED via `optimization-wiring/scripts/glb_optimize.py`;
none were installed or run in this job (no Blender, no re-optimization run).
