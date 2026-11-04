# Chimera scope — final report (per source)

Plain simple language. Private hobby project on Lyra (Unreal 5.8).
Adults only, consensual, private use only.
Nothing here was pushed to GitHub by this job — the parent pushes.
No model file, no game file, no ROM, no leaked file, and no teardown
file is in any file delivered by this job.

## The scope, in one paragraph

Jay's Chimera is NOT a rebuild of any one game. It is his own project that
MIXES bits and pieces from many worlds: a town system here, a fight system
there, a studio, a physics lab, a creature creator — all in one Lyra project,
with the phone lab as the test bed. This job pulls in everything that helps
in that sense: systems, mechanics, templates, and original code. Where a
source only helps as an IDEA, it is marked pattern-only. Where a source
would mean copying someone else's game, it is marked skipped, with the reason.
"100% wired" here means: everything that CAN be wired without Blender,
without the Unreal Editor, and without a phone is wired and tested in this
job. The Blender / Unreal / phone steps are listed as still to do — claiming
more would be faking it.

## Correction first: what "GRE" is

GRE is NOT a repo named GRE. There is no repo named GRE in Jay's 154-repo
list. GRE = **mhvnsnt/game-reverse-engineering** (C#, private): "Reverse-
engineering teardowns for the Western Heart chimera build (No Mercy, WMXIX,
Tekken, etc.)". The earlier audit marked it SKIPPED-FILES, and this job
keeps that verdict for its FILES. What this job takes from it is only the
SYSTEMS it was studying (fight systems, wrestling systems, arena structure)
— rebuilt as original data and code below. No file from that repo was read,
copied, or downloaded in this job.

## Test build + deployable build (read this first)

- **Test link (temporary, expires 2026-11-05 02:29 UTC):**
  https://muse.ai/files/1410076598863301/948946534702596/x5ay0z4j4psbjku1eeoa90fb/chimera-test-build.html
  Anyone with this link can open it until it expires. It is a test link for
  Jay, not a public release. It holds no model file, no game file, and no
  explicit content — just the systems demo (world mixing, jiggle dots,
  moveset, rival memory, day/bonds/needs/factions, creature sliders).
- **Deployable build (permanent, in this workspace):**
  `chimera-test-build.html` in this folder — a single HTML file, no build
  step, no server code, no external files, no CDN. Open it in any browser
  or serve it statically from the private repo. It is generated from the
  tested source by `build-chimera-test.js`, so it cannot drift from the
  tested code (the build script checks all 14 UI ids and syntax-checks the
  inlined JS, and fails if either check fails).
- **Lyra deploy path (still to do, in the Editor):** the existing skeleton
  `../lyra/unreal-skeleton/PhysiqueLab.uproject` (EngineAssociation 5.8,
  features PL_Core, PL_CharacterWheel, PL_Lab, PL_World, PL_LifeSim,
  PL_Fight, PL_Physics) is the shape of the real deployable game. Map:
  PL_World <- town/wilds, PL_LifeSim <- calendar/bonds/needs/factions,
  PL_Fight <- arena/moveset/rival-memory, PL_Lab + PL_Physics <- lab
  jiggle/touch, PL_CharacterWheel <- studio/creature creator.
  No Lyra project was opened, built, or packaged in this job (no Editor
  on this VM) — that step needs a Windows/cloud Editor.
- **Push status, plainly:** this subagent did NOT push to GitHub. The files
  in this folder are ready for the parent to push to the PRIVATE repo only.
  Never push them to a public repo, and never add model files to any repo.

## What was wired in this job (new, original code, tested)

| Piece | File | Test proof |
|---|---|---|
| World mixing (pick town/arena/studio/lab/wilds, systems + spots combine, no duplicates) | `chimera-lab.js` -> `createMix()` | 8/8 tests pass (see test log) |
| Moveset as data (id, name, startup/active/recovery frames, damage) | `chimera-lab.js` -> `validateMoveset()` | Good data passes; duplicate ids, bad frames, negative damage fail |
| Rival memory (results -> streak -> tag: heated / respected-rival / dominant) | `chimera-lab.js` -> `RivalMemory` | 2 losses -> heated; 3 wins -> respected-rival |
| Factions + honour (standing: hostile/wary/neutral/friendly/allied) | `chimera-lab.js` -> `Factions` | All five bands crossed in tests |
| Calendar + social bonds (weekday cycle, 10 points = 1 rank, max rank 10) | `chimera-lab.js` -> `Calendar` | Day 7 = Sunday; 25 points = rank 2; capped at 100/rank 10 |
| Needs + clock (energy/hunger/mood drain per hour, warnings under 25) | `chimera-lab.js` -> `tickNeeds()` | 5 hours: 50 -> 30/20/40; clamps at 0; all 3 warnings fire |
| Creature creator sliders (body/limbs/tail/ears/bulk, clamped 0-100) | `chimera-lab.js` -> `createCreature()` | 999 -> 100, -5 -> 0, missing -> 50 |
| Character card gate (name + adultsOnly: true required, else rejected) | `chimera-lab.js` -> `validateCharacterCard()` | Missing flag rejected; missing name rejected |
| Spring jiggle point (same math as the tools prototype) | `chimera-lab.js` -> `SpringPoint` | Poke settles under 0.05 after 600 steps, stays finite |
| Single-file test build generated from the tested source | `build-chimera-test.js` -> `chimera-test-build.html` | 14,144 bytes, 14 UI ids present, inlined JS syntax OK |

## Per-source report: wired / pattern-only / skipped

### A. The Chimera sources themselves

| Source | Verdict | Bits/pieces taken | Skipped / not taken |
|---|---|---|---|
| mhvnsnt/game-reverse-engineering (GRE) — "teardowns for the Western Heart chimera build (No Mercy, WMXIX, Tekken, etc.)" | PATTERN ONLY (files: SKIPPED) | Systems studied there, as ideas: fighting systems, wrestling systems, arena structure -> rebuilt as moveset-as-data + rival memory + arena world in `chimera-lab.js` | Every file in the repo: no teardown file, no decompiled code, no extracted model, no game code was read, copied, or downloaded here |
| mhvnsnt/western-heart (public) — "WESTERN HEART — Chimera-built fighting game. Tekken 7 base + Tekken 3 legacy + Eastern Mind soul + wrestling systems" | PATTERN ONLY | The Chimera IDEA itself (mix fighting + wrestling + soul/world systems in one game); moveset-library / arenas / stages as DATA shapes (move -> frames -> effect; arena as data) | Its `teardown/` dir; any Tekken-derived model, move, or base; any Tekken 7 base code. The "Tekken 7 base" part is NOT carried into Physique Lab — Physique Lab's base is Lyra 5.8, not Tekken |
| mhvnsnt/wwe-wrestler-models — "Wrestler models reverse-engineered from WWF No Mercy (N64) and WWE WrestleMania XIX (GameCube)" | SKIPPED-FILES | Nothing | All wrestler models. Reverse-engineered models from commercial games are never pulled, even for private use in a new project |
| mhvnsnt/chimera-emulator-hub — "Universal emulator hub — one library, all games, playable from phone. EmulatorJS + native Android" | PATTERN ONLY (emulator + ROM parts: SKIPPED) | The hub IDEA only: one library, playable on a phone -> the test build is one file that opens on a phone browser, no install | EmulatorJS integration, any emulator core, any ROM loading, any game library feature |
| mhvnsnt/chimera-rom-nomercy, mhvnsnt/chimera-roms | SKIPPED-FILES | Nothing | All ROMs, chunked or not, whatever the delivery method (jsDelivr or otherwise) |

### B. The 11 teardown repos (all SKIPPED-FILES for their contents)

Each row below takes ONLY the system idea named in its own description,
rebuilt as original data/code. No file from any of these repos was used.

| Teardown repo | System idea -> what it became here | Status |
|---|---|---|
| teardown-tekken7 (fighting systems, Western Heart / Pantera) | Fight feel as numbers: startup/active/recovery frames + damage -> `validateMoveset()`; frame-data thinking for every move | Pattern only |
| teardown-fire-pro (wrestling sim construction, "Off the Top Rope") | Wrestler as DATA: style + stats + moveset, built from parts, not from a real wrestler -> arena world + moveset data shape | Pattern only |
| teardown-shadow-of-war (Nemesis system, living world) | Rivals remember results and change how they act -> `RivalMemory` (streak -> tag). No orc, no Nemesis code, no game system copied | Pattern only |
| teardown-persona5 (UI dialect, calendar, social systems) | Calendar days + weekday + social bonds that rank up -> `Calendar` (day/weekday/bond/rank) | Pattern only |
| teardown-yakuza (living-city systems, Yakuza 0/Kiwami) | A town where people keep schedules and places have uses -> town world + smart slots (chair/counter/stage) from the tools layer; town life-sim numbers in `tickNeeds()` | Pattern only |
| teardown-skyrim-se (open-world + RPG layer) | Open world as chunks/places + RPG layer as flags/quests -> wilds world + `Factions` flags; quest = flag + standing, not a copied quest | Pattern only |
| teardown-fallout (Fallout New Vegas + 3: honor/faction/quest systems) | Honour points -> standing bands (hostile to allied) + per-faction flags -> `Factions` | Pattern only |
| teardown-spore (creature creator construction kit, species/creature mode) | Creator as sliders that build a body from parts -> `createCreature()` (body/limbs/tail/ears/bulk, clamped) | Pattern only |
| teardown-hgss (HeartGold/SoulSilver systems + transfer map) | "Transfer map" IDEA: a map that says how a thing from world A becomes a thing in world B -> `retarget-maps.json` (Mixamo/Manny/VRM) in the tools folder, and `createMix()` combining worlds | Pattern only |
| teardown-bw2 (Black 2/White 2 systems + transfer map) | Same transfer-map idea as above; version-to-version carry-over as DATA mapping, not file transfer | Pattern only |
| teardown-reference-library ("private staging of public modding tools, decompilations and open-source study code... all-rights-reserved material never redistributed publicly") | Nothing new — its own description says study reference only | SKIPPED-FILES. Decompilations stay study-only; no decompiled code is in this job, and "study only" is not a licence to reuse |

### C. Steam games (the 10 named games) — PATTERNS ONLY, never files

Ownership note, kept honest: Jay says he owns all 10 (user-stated, not
independently verified here). An earlier names-only library check found only
Skyrim SE in one Steam library, and Jay clarified some are disc-owned and
some are in Steam. It does not change anything here: owned or not, no game
file is pulled from any of them. No Steam sign-in, no download, no extraction
was done in this job, and no Steam Guard code was requested or used.

| Game | Pattern -> where it lives now |
|---|---|
| GTA V / RDR2 | Ragdoll fall feel; open-world roaming -> phone Rapier feel (tools) + wilds/town worlds here. No Rockstar file, animation, or map |
| Sims 4 | Needs/mood/house loop -> `tickNeeds()` + town life-sim |
| Cyberpunk 2077 | Customiser sliders -> maker sliders (HS2 maker) + creature sliders here |
| Watch Dogs Legion / Saints Row | Phone-as-tool (the phone IS the interface) -> the whole phone-lab approach; test build opens on a phone |
| Yakuza: Like a Dragon | Living city, jobs, bonds -> town world + calendar/bonds (same family as teardown-yakuza above) |
| Fallout 4 | Faction flags, settlements as places with uses -> `Factions` + smart slots |
| Skyrim SE | Open world + RPG layer -> wilds world + flags (same family as teardown-skyrim-se) |
| inZOI | Photo/creator mode -> studio world (posing + camera + scene save, HS2 studio) |

### D. Jay's own repos and tools — WIRED (original rebuilds, tested)

| Source | Wired here / already wired in tools/ |
|---|---|
| physics-playground-pwa (PWA lab) | Touch/tap/orbit/poke, jiggle/softbody/ragdoll/morph/bulge labs, GLB import/inspect/rig/save flow, life-sim clock/needs, video viewer — the phone-lab base this Chimera build sits on. Own code, already in the workspace |
| Physics-sandbox-playground- | Throw/toss/knock-over/stretch + Jolt/Rapier-backed physics patterns -> Rapier test in tools (ball rests at 0.4999); interaction + character rig/pose/runtime shapes -> chimera worlds/slots |
| blend-physics-playground | Blender jiggle/softbody/ragdoll labs + jiggle-bone script shape -> tools/blender scripts (prototype, Blender run still to do); Wiggle 2 / ragdoll-kitten / blenrig / daz-importer / vrm-addon listed, each needs its own licence + 5.2 check before use |
| Bannon | Controls panel shape, mocap validate-then-retarget order, combat AI + match director shapes, customiser forge->preview->save flow -> tools prototypes P2/P3 + arena/rival shapes here. Patch scripts rewritten, never pasted; book/story lines never pulled |
| M-Hero-Simulator- | Camera/joystick/haptics/flight/open-world patch IDEAS (rewritten, never pasted) -> touch + camera + open-world flags in the mix |
| ragdoll-wrestler | Touch demos + model viewer layout -> phone viewer flow |
| TRIPPEDD-Animation-Studio | Retarget -> render -> post pipeline + manifest per shot -> tools prototype-pipeline (steps named, real render/encode still to wire) |
| TRIPPEDD-Production-studios- | Production pipeline + free-version build map (patterns only; show characters not cleared) |
| pocket-studio | Mobile production hub + asset index + animation reference workflow -> phone-lab organisation; `.videos-backup/` and show projects NOT pulled |
| Forge3D | Local + free-API character generation behind one interface (pattern); generated output still needs per-model adult/consent/licence check |
| BioMechania | Biomechanics game structure (roster/systems/server shapes); `third_party/` checked per-file before anything is copied from it |
| 3d-toolkit-archive | Toolkit wrapper pattern (one interface, many tools); archive tools re-tested before wiring |
| western-heart / wrestling-game moveset + arena data | Moveset as data + arena as data (see section A; teardown dirs excluded) |
| HS2/Koikatsu system (local rebuild, not duplicated) | BepInEx-style plugin loader, KKAPI-style shared base, Sideloader zipmod + manifest, maker cards, studio poses -> `../hs2-modding/` (11/11 tests pass, re-run in the tools job). This Chimera job adds only an adapter test proving a Physique Lab pack loads through that manager — it does not copy HS2 code into this folder |

### E. Other modding communities — PATTERN ONLY (from the tools job)

BepInEx/MelonLoader/Harmony (loader + hook shapes), RE-UE4SS/BPModLoaderMod
(one folder + manifest + load order for Unreal mods), Mixamo (bone map +
clip library idea, no clip downloaded), SmutBase/Open3DLab/SFMLab (licence-
per-project rule, hand downloads only, no scraping), Blender community
(Rigify/Wiggle 2/Diffeomorphic/MPFB/MakeWalk), VRM 1.0 humanoid map,
Thunderstore/Nexus (versioned packs + conflict reporting). Full per-community
rows: `../tools/communities-pullin.md`. Nothing from any of these was
downloaded as a file in either job.

## What was skipped, all in one place (do not re-add without a new decision)

- All teardown-repo FILES, all GRE-repo FILES, all decompiled code.
- All ROMs and all emulator game-loading features.
- All wrestler models reverse-engineered from No Mercy / WrestleMania XIX.
- All Tekken-derived bases, moves, models, and code (including anything
  described as a "Tekken 7 base").
- All commercial game files/code/assets/binaries from the Steam 10 and from
  any other commercial game, owned or not, disc or digital.
- All leaked / gigaleak material (36 cn-gigaleak repos in the audit).
- All repack builds, all bulk scraping, all gate bypasses.
- All Daz/Quaternius example models in blend-physics-playground without
  their own licence check; all drive-storage clips by filename alone.
- All private/personal repos (agent memory, identity maps, backups) — not
  game material.
- Non-consensual material, minors, graphic violent/clinically explicit
  detail — out of scope for the whole project, not just this file.

## What "100%" does and does not cover (honest boundary)

Covered and tested in this job: the Chimera mixing layer, all systems data
shapes above, the single-file test build, and the mapping to Lyra features.
NOT covered (needs a machine this VM is not): Blender 5.2 runs (Rigify /
Wiggle 2 / Diffeomorphic), Unreal Editor 5.8 runs (IK Rig + Retargeter,
Smart Objects + StateTree, packaging a Lyra build), real-phone tests
(tap/orbit/poke at 60 fps, MediaPipe camera loop), Mixamo clip downloads
with licences read, and any Aura AI run. Those are the next five steps,
in that order, and none of them is claimed as done here.

## Files delivered (for the parent to push to the PRIVATE repo only)

- `chimera-scope.md` — this file.
- `chimera-lab.js` — the mixing layer (tested source).
- `chimera-lab.test.js` — 8 tests, all passing.
- `build-chimera-test.js` — generates the test build from the tested source.
- `chimera-test-build.html` — the deployable single-file test build.
- `chimera-test-log.md` — the run log for this job.
