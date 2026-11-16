# GRE / Western Heart teardown audit — what Jay already has that can lawfully go into Physique Lab

Date: 2026-11-02. Method: full public repo list for `mhvnsnt` (48 repos, via
public GitHub API — this session), GitHub connector direct reads (search
returned 502, a known connector issue — search was NOT relied on), and prior
verified reads recorded in the project. No repo name is invented here.

## 1. The GRE question — answered plainly

**NO repo named GRE, and no repo named for reverse-engineering, teardown, or
extraction, exists in Jay's 48 public repos.** Searched names and descriptions
for `GRE`, `reverse`, `teardown`, `extract` — no match by name. The closest
name/description matches are listed in §4 as NOT WIREABLE, not as GRE repos.

If Jay meant a private repo, a differently-named repo, or a local folder
called GRE, it was not found in this audit and needs its exact name before
any of its contents can be inventoried. Do not assume a GRE repo exists.

## 2. Repos found and inventoried (in scope)

### A. mhvnsnt/Western-Heart — https://github.com/mhvnsnt/Western-Heart
Own fighting-game project. Prior verified inventory (repo tree + file reads
in this project, plus the Physique Lab v18 import):
- `lab/skeleton/canonical_skeleton.json` (WH-Canonical-22) + `retarget_maps.json`
  (mixamo49, rigify13, tekken3_rigid27) — WIREABLE as data. Already the basis
  of `local/pullin/wh-canonical-map.json` (landed commit 25904d3).
- `lab/game/scripts/move_table.gd` — Godot move table, 60 fps frame data,
  source of the 2,079 Western Heart moves already converted into Physique
  Lab's moveset lab. WIREABLE as data/spec (move names, frame data, state
  transitions), re-implemented in the PWA — NOT copied as Godot code verbatim
  into the web lab.
- Face: 20-param face-morph manifest + presets, runtime 10-morph driver
  (`faceRig.js`, auto-blink, `setExpression`), photo-to-fighter STUB backends
  only. WIREABLE as spec/data; the stub backends are NOT a live service and
  must not be presented as one.
- 8 shipped GLBs already in Physique Lab `examples/` (Scarlett, Madelyn, Pond,
  Ryusan, Tobi, Menajerii, Megami, Chatur) with profiles + movesets. These
  are already in the repo — this audit does not re-land them.
- FLAG — Tekken lineage: the repo description says "Tekken 7 base + Tekken 3
  legacy". Any file in Western-Heart that is actually Bandai Namco's Tekken
  code, meshes, textures, or animations is NOT WIREABLE, even though it sits
  in Jay's repo. The items above (skeleton JSON, retarget maps, move-table
  data as re-implemented, face manifest) are Jay's own data/spec and are the
  only Western-Heart items cleared here. Any Tekken-derived asset file found
  during a future in-file pass must be flagged and excluded, not copied.

### B. mhvnsnt/blend-physics-playground — https://github.com/mhvnsnt/blend-physics-playground
Own Blender physics playground. Direct read this session (README, SHA
e7f4b3b):
- `addons/wiggle_2_ultimate.py` — Wiggle 2 jiggle-bone addon (spring physics
  per bone). WIREABLE as a Blender tool (install from disk, as its README
  says). Note from prior runs: the addon (bl_info: Blender 4.0) prints
  KeyError traces on enable in Blender 5.2 — values verified, simulation
  NOT verified in 5.2. Fallback is Blender 4.x, to be recorded when tested.
- `addons/SOURCE.md` — where every tool came from + newer alternatives.
  WIREABLE as provenance documentation.
- `scripts/setup_jiggle_bones.py` — auto-configures jiggle physics on
  selected bone chains (stiff base, loose tip: 800→60 stiffness,
  3.0→0.4 damping, base locked). WIREABLE — already the documented recipe
  in pull-in 1–6 and in `docs/pullin-blender-wiggle2-run.md`.
- `scripts/build_demo_scene.py` — headless demo scene builder (5-bone chain).
  WIREABLE as a test harness, not as a character.

### C. mhvnsnt/physics-playground-pwa (Physique Lab) — https://github.com/mhvnsnt/physics-playground-pwa
Own project, the landing target itself. Direct read this session (README):
12 labs (inspect, jiggle, softbody, fluid, ragdoll, face, morph, rig,
moveset, fight, funnel, autonomic), 8 models in `examples/`, gesture demo
(stand-in only, bannered), device-only local-model loader (IndexedDB, never
uploaded, never committed by the app). Everything here is Jay's own PWA code
and is already the base — wiring in this task means ADDING docs/data to it,
not re-copying its labs. Its stub audit (28 items, landed 2487206) and the
pull-in 1–6 landing (25904d3) and finish-everything run 1 (2b191ab) are the
baseline this task builds on, not new findings.

### D. mhvnsnt/Lyra — https://github.com/mhvnsnt/Lyra (found in the public list, licence-limited)
Epic's UE5 sample game, Jay's fork. Direct read this session (README, SHA
41d2e270): Lyra Starter Game, UE5, Expanse (team deathmatch) + Convolution
(control point), Manny and Quinn mannequins sharing the MetaHuman core
skeleton hierarchy, EOS cross-play. Licence line, verbatim from the README:
"UE-Only Content - Licensed for Use Only with Unreal Engine-based Products".
- WIREABLE — but ONLY into the Unreal lane: Lyra project shape, movement
  base, Manny/Quinn retarget pattern, game modes as patterns, for an
  Unreal-Engine-based product. See `~/workspace/lyra-linux-fix.md`: Lyra
  code is PRESENT in `mhvnsnt/UnrealEngine` under `Samples/Games/Lyra/`
  (Source, Config, Lyra.uproject); Lyra Content/ is ABSENT from GitHub by
  Epic's design and must come from Epic Launcher / Fab (Legendary CLI on
  Linux, or a one-time Windows/macOS download).
- NOT WIREABLE into the PWA/web lab: Lyra Content, characters, maps, or
  code copied into Physique Lab's web code would breach the UE-Only licence.
  The PWA uses Lyra's PATTERNS (movement, retarget) via the canonical bone
  map, never its Content.

## 3. Other own repos seen in the public list (not inventoried in depth here)

These appeared in the 48-repo list and are relevant, but were NOT the
in-scope three and were not file-read in this task — do not cite them as
audited. Follow-up audit only, with the same wireable / NOT wireable split:
- `mhvnsnt/ragdoll-wrestler` — physics playground variant (touch demos,
  drills, 3D model viewer). Prior inventory: Hammer touch, buildRagdoll,
  Jiggle Tower, drills — already used as patterns in pull-in 1–6.
- `mhvnsnt/M-Hero-Simulator-` — hero sim / fighter / open-world sandbox.
  Prior inventory: BalancePolish, FootPlantIK, GrappleMatrix (600 ms joint),
  JointMotors — re-implemented helpers only, ~50 patch scripts NOT copied.
- `mhvnsnt/NightSkyEngine` — fighting game framework in Unreal Engine.
  Unreal lane only, patterns/framework, no engine code pulled into the PWA.
- `mhvnsnt/ConcreteDragon` — mobile street brawler (Orion Enterprises
  assets, partial read only in a prior task). Concept only until a full
  clone + licence check; assets are NOT assumed wireable.
- `mhvnsnt/BioMechania`, `mhvnsnt/Breakbones-hall-of-meat` — names only in
  this audit; no contents inventoried, no wireable claim made.

## 4. NOT WIREABLE — found in the public list, excluded with reasons

| Repo | Why NOT wireable |
|---|---|
| `mhvnsnt/def-jam-fight-for-ny` ("Def Jam: Fight for NY ISO") | Proprietary commercial game (ISO). Owning a copy does not transfer its code/assets. Never copy its binaries, meshes, textures, or animations into Physique Lab. Patterns from playing it are the only lawful use. |
| `mhvnsnt/wrestlemania-xix-mod` ("WrestleMania XIX modding project") | Proprietary commercial game (WWE/WrestleMania). Same rule: modding inside that game with its own tools is a different activity from extracting its files into Physique Lab. Not wired. |
| `mhvnsnt/cn-gigaleak-bonus-non-cn` ("CN Gigaleak bonus non-CN material: Nickelodeon, Disney, Club Penguin, Care Bears, Rick & Morty (owner-approved)") | Leaked-material claim, with an "owner-approved" note that was NOT independently verified in this audit. Do not pull, copy, or rely on it. Flagged, not wired, not investigated further here. |
| `mhvnsnt/torbox-range-runner` ("Range-extraction runner: streams byte slices of a remote zip straight to GitHub releases. Code only, no data.") | An extraction tool, not teardown content. Its code alone does not make extracted third-party data lawful, and it must not be used to pull game/model data into Physique Lab. Not wired as content. |
| Any third-party commercial game's code, binaries, meshes, textures, or animations, wherever found in any repo above (including any Tekken-derived file in Western-Heart) | Owning a game, or having its files in a repo, does not transfer ownership. Personal, non-commercial, non-published use does not make copying them into another project lawful, and rebranding them as "proprietary to our stuff" does not change that. Patterns + public docs + official mod tools inside the original game + own-build equivalents only. |
| Paid/closed animation sources (Virt-A-Mate, Koikatsu game files, Honey Select 2, LoversLab/Nexus packs) | Patterns only (morph sliders, physics chains, tag-based packs), never their files. A teardown of these would be copying and is excluded by design. |

## 5. Steam library — NOT audited here

Steam sign-in, library listing, and any Steam game inventory require a live
browser task with Jay's Steam login — generic subagents cannot operate a
live browser. No Steam game is claimed found, owned, or wireable in this
audit. The parent agent must delegate the Steam browser check separately;
do not treat disc-owned games (Jay: some of the 10 named games are disc,
not Steam) as Steam-library games.

## 6. What this task wires in (animation library)

From `~/workspace/nsfw-physics-animation-library.md` (list-only, no downloads,
no paid/closed-game files copied, physics-only descriptions):
- Doc: `docs/nsfw-physics-animation-library.md` — full sourced list
  (SmutBase 12 animation-capable rows, embedded clip lists NOT verified;
  Sketchfab 8 rows, download blocked on sign-in; Mixamo 14 reaction bases,
  search terms not guaranteed filenames; other open sources), prototype →
  real table (9 rows), own-build reaction spec (15 clips), blockers.
- Data: `local/animation/reaction-clips.json` (schema
  `physique-lab.reaction-clips/1`, valid JSON checked) — R01–R15, each with
  trigger → primary motion (21 canonical jobs) → secondary physics motion
  (chains breast/butt/thigh/belly/hair/tail/skirt + XPBD squash) → measurable
  test (freq ±20%, amp ±25%, settle ±30%, hard fails listed). Build order
  R01–R10 first, then R11–R15. SPEC ONLY — no clip has a test log on a real
  model yet.
- Data: `local/animation/prototype-real-table.md` — the 9-row prototype →
  real table as a landing file.
- NOT wired in this task: any model file, any game file, any animation clip
  file, any served lab file. No `lab/` overwrite, no `sw.js` bump. A clip is
  NOT wired until its test log exists and Jay confirms its profile in a lab
  preview first (profiles are never auto-applied).

## 7. Counts

- Repos inventoried in depth: 3 in scope (Western-Heart, blend-physics-
  playground, physics-playground-pwa) + 1 licence-limited (Lyra) = 4.
- GRE repos found: 0.
- Wireable items (counted from §2, distinct systems/data, not files):
  Western-Heart 4 (canonical skeleton + retarget maps, move-table data as
  re-implemented, face manifest/spec, shipped GLB profiles/movesets already
  in Physique Lab) + blend-physics-playground 4 (Wiggle 2 addon, SOURCE.md,
  setup_jiggle_bones recipe, demo-scene builder) + Physique Lab itself as
  base (labs, bone map, gesture, funnel/rod — already landed, counted as
  base not new) + Lyra Unreal-lane pattern 1 (project shape / movement /
  Manny-Quinn retarget, Unreal-only) = 9 wireable systems, plus the
  animation library doc + 2 data files in §6.
- NOT wireable items: 5 rows in §4 (Def Jam, WrestleMania, CN Gigaleak,
  torbox-range-runner as content, any third-party commercial game file
  wherever found) + paid/closed animation sources as a category + Lyra
  Content into the PWA = 7 NOT wireable entries.
- Steam: 0 audited (browser task required, see §5).

## 8. Landing list (for the parent agent, NOT pushed by this task)

New files only, no deletions, no served `lab/` overwrite, no `sw.js` bump:
- `~/workspace/landing-animation/docs/nsfw-physics-animation-library.md` → `docs/nsfw-physics-animation-library.md`
- `~/workspace/landing-animation/local/animation/reaction-clips.json` → `local/animation/reaction-clips.json`
- `~/workspace/landing-animation/local/animation/prototype-real-table.md` → `local/animation/prototype-real-table.md`
- `~/workspace/gre-westernheart-audit.md` → `docs/gre-westernheart-audit.md` (audit file itself, optional — parent may keep it workspace-only)

Staging dir: `~/workspace/landing-animation/` (docs/ + local/animation/).
Sync record: parent to create on confirmed push, as with prior landings.
