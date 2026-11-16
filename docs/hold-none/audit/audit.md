# Physique Lab — Repo Audit (all 154 repos)

Plain simple language. Private, adults-only, consensual Physique Lab. This is an audit map, not a push.
Nothing in this file was pushed to GitHub by this audit. The parent pushes.

## How to read this

- **PULL IN** = Jay's own code/tool in that repo. It can be rewired into Physique Lab in original, clean form.
  Even for PULL IN repos, check the licence of any third-party bundle inside before copying it.
- **PATTERN ONLY** = take the idea and rebuild it in original code. Do not copy the files.
- **SKIPPED-FILES** = never pull files from that repo into Physique Lab. The reason is in the row.
  This covers leaked material, commercial game files/code/assets, ROMs, and teardown-extracted material.
- **CHECK FIRST** = this audit did not root-read that repo. Its row uses only its name and description
  from the verified 154-repo search. Do not copy from it until someone root-reads it and checks one file.
- **NOTHING TO PULL** = the repo was read and has nothing usable for Physique Lab (for example, only method notes).

## Method — what was actually checked

- GitHub account verified: mhvnsnt. Search `user:mhvnsnt` returned total 154 (100 + 54 pages).
  The full list is saved in `repos-page1.txt` and `repos-page2.txt` in this folder.
- Root folder listings were read with `get_file_contents` for the priority repos, including:
  Physics-sandbox-playground-, blend-physics-playground, physics-playground-pwa, Bannon,
  TRIPPEDD-Production-studios-, TRIPPEDD-Animation-Studio,
  Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-, scarlett-work-archive,
  madelyn-work-archive, drive-storage, google-drive-repo, Infinity-Fighter, Brutal-Fist,
  wrestling-game, Core-blueprint-game, Core-blueprint-og-prototype-, Dream-Infinite-World,
  pocket-studio, BioMechania, M-Hero-Simulator-, ragdoll-wrestler, Forge3D, western-heart,
  plus 3d-toolkit-archive, animation-research-library, animation-techniques-archive, AshLanev2,
  BlairWitch, Breakbones-hall-of-meat, ConcreteDragon, Combat-RPG-prototype-, font-wizard,
  God-molecule-production-stage, God-Molecule-Show-Studio, Grok-Animation-Project, M.-Engine-,
  texture-customizer, video-fix-tools, vendor-tools, os-harvest, code-doctor, agent-ops,
  URBAN-MAYHEM-, Wrestli6game-3.
- Subfolders were read for the 8 focus repos (see `characters-search.md` and `wolf-rig-search.md`).
- Code searches were run for GRE, Marie, Chica, Yukigatr, wolf, werewolf, kinetic-sandbox and
  patch_controls (see `gre-finding.md`, `characters-search.md`, `wolf-rig-search.md`).
- Releases were NOT verified: `list_releases` / `get_latest_release` are not in the reviewed
  read-only tool set, so they need a parent/root approval (`call-tool`) before anyone can check them.
  Do not claim a release asset exists until that check is done.
- No live browser work was done by this audit. No Steam sign-in was done by this audit.
  The Steam section below uses the previous names-only audit (see Steam section). A fresh live
  Steam check needs a parent browser task, and a Steam Guard code must never be chased by blocking
  this whole job on it.
- Lyra note: there is NO repo named Lyra, NightSkyEngine, SchwarzerblitzEngine, Unity or Unreal in
  this verified 154 list. Lyra appears inside Bannon (`BANNON_LYRA_FULL_INTEGRATION_MATRIX.md`,
  `unreal/` folder) and inside physics-playground-pwa (`local/lyra-5.8/`, `local/lyra-mobile/`,
  `local/lyra-pattern/`). Treat Lyra as a pattern/docs lane inside those repos, not as a separate
  mhvnsnt/Lyra repo in this audit universe.

## Counts (from the 154 list: 114 private, 40 public)

- cn-gigaleak-* repos: 36 — all SKIPPED-FILES.
- teardown-* repos: 11 — all SKIPPED-FILES.
- Other skipped-file / private-personal repos: see table.
- The rest are PULL IN, PATTERN ONLY, or CHECK FIRST (not root-read yet).

## Full table — all 154 repos

| Repo | Public/private | Verdict | What it is / mechanic that could help | Must NOT be copied |
|---|---|---|---|---|
| mhvnsnt/3d-toolkit-archive | private | PULL IN — own tool | tools/, io/, pipeline.py, wrappers/, TOOLKIT.md — 3D toolkit archive | Archive: verify each tool still works before wiring it |
| mhvnsnt/agent-memory | private | SKIPPED — private/personal | Private backup of Ashes' MEMORY.md (agent memory) - restore source of truth | See skipped reason |
| mhvnsnt/agent-ops | public | SKIPPED — not relevant to Physique Lab play | checkpoints/, lanes/, merge-ops/ — agent operations | Agent ops, not game mechanics; do not wire agent instructions into the game |
| mhvnsnt/animation-research-library | private | PATTERN ONLY | CATALOG.md, TECHNIQUES.md, catalog.json, tools/ — legal PD/CC animation research library (per description) | Research notes only; a technique note is not a licence for a specific clip |
| mhvnsnt/animation-techniques-archive | private | PATTERN ONLY | ANIMATION-PLAYBOOK.md, PIPELINE-CHECKLIST.md, templates/, tools/ | Do NOT pull cn-leak-study/ or steal-like-artist/ subfolders — excluded material |
| mhvnsnt/AshLane-prototype | public | SKIPPED — retired prototype | Retired; active work moved to AshLanev2 (per description) | Do not pull; reference only |
| mhvnsnt/AshLanev2 | private | PATTERN ONLY | src/, tools/, assets/, ANIMATION_SOURCES.md — show/game prototype | Show work; animation-source notes may help, show assets may not |
| mhvnsnt/atlas | private | SKIPPED — private/personal | A living map of Marquis Deshaun Whitacre — verified ontologies, identity systems, life patterns, and planning. Private. | See skipped reason |
| mhvnsnt/Bannon | private | PULL IN — own code only | imports/kinetic-sandbox/patch_controls.js (controls panel), imports/kinetic-sandbox-v2, tools/mocap_ingester, tools/taunts, bannon_blender_rig.py, unreal/Source/BannonCore, native C++ core, CharacterForge.ts, CombatAI.ts, MatchDirector.ts | Do NOT pull: box3d-0.1.0 is a third-party sample lib (keep as dependency, not as own code), claude-plugins/harness vendor bundles, any teardown/federation models, book text is story not a model |
| mhvnsnt/BioMechania | public | PULL IN — own code | src/, base-game/, godot/, server/, roster/, tools/, scripts/ — biomechanics game structure | Check third_party/ per-file before copying anything from it |
| mhvnsnt/BlairWitch | private | PULL IN — own tool | src/, editor/, tools/ — 2D puppet rig/sheet creator | 2D puppet patterns; not a 3D Physique Lab model source |
| mhvnsnt/blend-physics-playground | private | PULL IN — own code | Blender jiggle/softbody/ragdoll labs; addons wiggle2, ragdoll-kitten, blenrig, daz-importer, vrm-addon; scripts/setup_jiggle_bones.py, build_scarlett_stage.py; scenes/scarlett_playground.blend | Do not copy Daz/Quaternius example content into Physique Lab without its own licence check; scripts only, re-check example models |
| mhvnsnt/box-orphans | private | CHECK FIRST — not root-read in this audit | Box orphan backups 2026-10-14 (no-remote repos and loose folders) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/box-storage | private | CHECK FIRST — not root-read in this audit | Grok Bot box disk offload: old renders, frames, playtest captures (private) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/Breakbones-hall-of-meat | public | PULL IN — own code | src/ — hall-of-meat game prototype | Prototype only |
| mhvnsnt/Brutal-Fist | private | PATTERN ONLY + own code | src/, app/, animation_bridge/, docs/ — PS1-style fighter structure | Do NOT pull BannonSource / SchwarzerblitzEngine bundles inside it without a per-file check; they may be other projects' code |
| mhvnsnt/brutalfist11 | private | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversion | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversion12 | private | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversion9 | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversioneight | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversionfive | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversionfour | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversionseven | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversionsix | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversionten | private | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversiontenpointfive | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversionthree | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/brutalfistgrokversiontwo | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/cape-jones | public | CHECK FIRST — not root-read in this audit | Cape Jones show repo (Space Ghost -> CAPE JONES, proprietary rename) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/chimera-emulator-hub | private | CHECK FIRST — not root-read in this audit | Universal emulator hub - one library, all games, playable from phone. EmulatorJS + native Android. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/chimera-rom-nomercy | private | SKIPPED-FILES | WWF No Mercy N64 ROM for Chimera Emulator Hub (jsDelivr CORS) | See skipped reason |
| mhvnsnt/chimera-roms | private | SKIPPED-FILES | Chunked game ROMs for Chimera Emulator Hub (CORS-enabled via jsDelivr) | See skipped reason |
| mhvnsnt/CloudDog-Muse-Storage-Disc-Assistant | public | CHECK FIRST — not root-read in this audit | Makes space for muses (and other AI agents) bullshit | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/clouddog-storage | private | CHECK FIRST — not root-read in this audit | CloudDog 24/7 daemon bulk store: verified file mirrors cleared off local disk (releases named clouddog-YYYYMMDD) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/cn-gigaleak-adventure-time | private | SKIPPED-FILES | CN Gigaleak archive: adventure-time production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-bakugan | private | SKIPPED-FILES | CN Gigaleak archive: bakugan production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-billy-mandy | private | SKIPPED-FILES | CN Gigaleak archive: billy-mandy production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-bonus-non-cn | public | SKIPPED-FILES | CN Gigaleak bonus non-CN material: Nickelodeon, Disney, Club Penguin, Care Bears, Rick & Morty (owner-approved) | See skipped reason |
| mhvnsnt/cn-gigaleak-camp-lazlo | private | SKIPPED-FILES | CN Gigaleak archive: camp-lazlo production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-cartoon-vault | private | SKIPPED-FILES | CN Gigaleak archive: cartoon-vault production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-chowder | private | SKIPPED-FILES | Chowder donor repo for the Mochiichao show: production research, background/texture systems, environment + prop kit (construction-kit rule applies: no characters/names/logos carried into productions). | See skipped reason |
| mhvnsnt/cn-gigaleak-cow-and-chicken | private | SKIPPED-FILES | CN Gigaleak archive: cow-and-chicken production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-cow-chicken | private | SKIPPED-FILES | CN Gigaleak archive: cow-chicken production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-dexters-lab | private | SKIPPED-FILES | CN Gigaleak archive: dexters-lab production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-documents-archive | private | SKIPPED-FILES | Private vault: Documents.zip raw slices (2GB assets) from the TorBox cached torrent, for verified reassembly. | See skipped reason |
| mhvnsnt/cn-gigaleak-duck-dodgers | private | SKIPPED-FILES | CN Gigaleak archive: duck-dodgers production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-ed-edd-n-eddy | private | SKIPPED-FILES | CN Gigaleak archive: ed-edd-n-eddy production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-fosters | private | SKIPPED-FILES | CN Gigaleak archive: fosters production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-fosters-home | private | SKIPPED-FILES | CN Gigaleak archive: fosters-home production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-grim-adventures | private | SKIPPED-FILES | CN Gigaleak archive: grim-adventures production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-gumball | private | SKIPPED-FILES | CN Gigaleak archive: Amazing World of Gumball production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-gym-partner | private | SKIPPED-FILES | CN Gigaleak archive: gym-partner production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-i-am-weasel | private | SKIPPED-FILES | CN Gigaleak - I Am Weasel production files (TorBox Documents.zip extraction) | See skipped reason |
| mhvnsnt/cn-gigaleak-johnny-bravo | private | SKIPPED-FILES | CN Gigaleak archive: johnny-bravo production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-johnny-test | private | SKIPPED-FILES | CN Gigaleak archive: johnny-test production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-kids-next-door | private | SKIPPED-FILES | CN Gigaleak archive: kids-next-door production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-looney-tunes | private | SKIPPED-FILES | CN Gigaleak archive: looney-tunes production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-mgm-shorts | private | SKIPPED-FILES | CN Gigaleak: MGM Shorts production materials | See skipped reason |
| mhvnsnt/cn-gigaleak-my-gym-partner | private | SKIPPED-FILES | CN Gigaleak archive: my-gym-partner production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-ok-ko | private | SKIPPED-FILES | CN Gigaleak: OK KO! Let's Be Heroes production materials | See skipped reason |
| mhvnsnt/cn-gigaleak-pink-panther | private | SKIPPED-FILES | CN Gigaleak archive: pink-panther production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-powerpuff-girls | private | SKIPPED-FILES | CN Gigaleak archive: powerpuff-girls production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-powerpuff-girls-special | private | SKIPPED-FILES | CN gigaleak: Powerpuff Girls Special production archive (cow-chicken IA item) | See skipped reason |
| mhvnsnt/cn-gigaleak-regular-show | private | SKIPPED-FILES | CN Gigaleak archive: regular-show production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-robot-chicken | private | SKIPPED-FILES | CN Gigaleak archive: robot-chicken production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-scooby-doo | private | SKIPPED-FILES | CN Gigaleak archive: scooby-doo production materials (study only, private) | See skipped reason |
| mhvnsnt/cn-gigaleak-scooby-doo-mystery-inc | private | SKIPPED-FILES | CN Gigaleak archive: scooby-doo-mystery-inc production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-space-ghost | private | SKIPPED-FILES | CN Gigaleak archive: space-ghost production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-teen-titans | private | SKIPPED-FILES | CN Gigaleak archive: teen-titans production materials (study only) | See skipped reason |
| mhvnsnt/cn-gigaleak-wabbit | private | SKIPPED-FILES | CN Gigaleak archive: wabbit production materials (study only) | See skipped reason |
| mhvnsnt/code-doctor | public | SKIPPED — not relevant | docs/, index.html — fixed-price fix service page | Not a Physique Lab mechanic |
| mhvnsnt/CODEDUMMY | private | CHECK FIRST — not root-read in this audit | Ai code learning app | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/CODEDUMMY- | private | CHECK FIRST — not root-read in this audit | Learn to code | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/Combat-RPG-prototype- | public | PULL IN — own code | app/, docs/ — combat RPG prototype | Prototype only |
| mhvnsnt/concrete-dragon-launch-archive | private | CHECK FIRST — not root-read in this audit | Archive: concrete-dragon-launch work (backed up 2026-10-15) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/ConcreteDragon | public | PULL IN — own code | game-3d/, game/, assets/, tools/ — mobile street brawler, tap combat, ragdoll KOs | Own code only; check assets/ per-file |
| mhvnsnt/Core-blueprint-game | private | PULL IN — own code | src/, app/ — core blueprint game structure | Check workspace/ before copying |
| mhvnsnt/Core-blueprint-og-prototype- | private | PATTERN ONLY | First core blueprint prototype — earlier version of the above | Prefer Core-blueprint-game over this prototype; do not merge both blindly |
| mhvnsnt/def-jam-fight-for-ny | public | SKIPPED-FILES | Def Jam: Fight for NY ISO | See skipped reason |
| mhvnsnt/disney-tva-bbb-pulls | private | SKIPPED-FILES / PATTERN ONLY | Production-study reference pulls: Disney TVA pitch/show bibles + Big Buck Bunny (CC-BY) production files. Study the craft, never copy the work. | See skipped reason |
| mhvnsnt/dispossessory-case | private | SKIPPED — private/personal | Private case file for Whitacre v. Law (26DV-0118) — Dooly County GA dispossessory appeal. Everything a lawyer needs: case facts, timeline, damages, documents inventory, owner's statement. NEVER PUBLIC. | See skipped reason |
| mhvnsnt/doa4 | private | SKIPPED-FILES | DOA4 (Xbox 360) teardown working dir: extraction reports, carved models, tools, ISO pieces | See skipped reason |
| mhvnsnt/Dream-Infinite-World | private | PULL IN — own code | src/ — infinite-world engine structure | World-gen patterns only until a file is individually read |
| mhvnsnt/drive-storage | private | PULL IN — own files only, CHECK EACH FILE | models/ (50 GLBs, own wrestler/props), animations/ (100+ FBX fight/dance), audio/ voice, tools/watermark-removal, docs/DRIVE-STORAGE-INDEX.md | Do NOT pull: john_cena_svr_2006_-_ps2.glb, wwe2k22_announcer_desk.glb, wwe_wrestling_ring.glb — commercial-game-derived names; treat as skipped files, patterns only. FBX clips: use only if own or Mixamo/CC0-licensed; origin not proven by filename alone |
| mhvnsnt/finish-gate | private | CHECK FIRST — not root-read in this audit | EP01 (Mochiichao show Episode 1) finish-gate: governed proof gates, calibration, evidence. Staged 2026-10-30 from the local-only original so no work is held on local disk. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/font-wizard | public | PULL IN — own tool, low priority | api/, pipeline/, fonts/ — custom font foundry | Fonts only; not a physics mechanic |
| mhvnsnt/Forge3D | public | PULL IN — own tool | forge3d/, web/, tools/, configs/ — open-source 3D character generation pipeline (per its description) | Generated output still needs a per-model adult/consent/licence check before it enters Physique Lab |
| mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator- | private | PULL IN — own code | SoftFunnel.tsx per-vertex mass-spring, HardCylinder.tsx, src/hooks/useVolumetricBulge.ts, useAutonomicSystem.ts; already ported in PWA lab/lab-funnel.js | Funnel/rod wording only — the PWA port is the usable form; no clinical detail in user-facing text |
| mhvnsnt/GAME-Emulator | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/game-reverse-engineering | private | SKIPPED-FILES | Reverse-engineering teardowns for the Western Heart chimera build (No Mercy, WMXIX, Tekken, etc.) | See skipped reason |
| mhvnsnt/genex-archive | private | CHECK FIRST — not root-read in this audit | Archive: genex work (backed up 2026-10-15) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/God-Mode-OS | private | CHECK FIRST — not root-read in this audit | My new os, fully custom | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/God-Mode-OS-D3MN | private | CHECK FIRST — not root-read in this audit | New os by m os | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/God-Mode-OS-D3MN-V2 | private | CHECK FIRST — not root-read in this audit | Remix daemon branch 2 | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/God-molecule-production-stage | private | PATTERN ONLY | src/, tools/ — animation/Blender tooling stage | Tool patterns only |
| mhvnsnt/God-Molecule-Show-Studio | public | PATTERN ONLY | src/, tools/, ai-body-replace/, production_conversations/ — show studio pipeline | Show production, not Physique Lab models; do not pull show character files |
| mhvnsnt/Goodville-Show | public | CHECK FIRST — not root-read in this audit | Goodville animated series - gag family inside TRIPPEDD EP01 | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/google-drive-repo | private | SKIPPED-FILES for CN-Gigaleak; docs only otherwise | docs/NO-DATA-LOSS-RULES.md only usable item found at root/docs | Do NOT pull anything from CN-Gigaleak/ — excluded material |
| mhvnsnt/Grok-Animation-Project | private | PATTERN ONLY | docs/, pipeline/ — animation production hub notes | Notes only; no code files at root beyond README/docs/pipeline |
| mhvnsnt/homefront | private | SKIPPED — private/personal | Private war room: Dooly County house & land legal defense + money battle fund (Orion Enterprises LLC) | See skipped reason |
| mhvnsnt/Infinity-Fighter | private | PULL IN — own code, CHECK FIRST | src/, app/ — 3D physics combat prototype structure | Same patch/refactor script caution as M-Hero; rewrite clean |
| mhvnsnt/johnny-test-parody | public | CHECK FIRST — not root-read in this audit | Johnny Test but the tests are on Johnny himself. A parody repository of dubious scientific experiments. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/M-Hero-Simulator- | public | PULL IN — own code, CHECK FIRST | patch_* scripts for camera, joystick, haptics, flight, open-world, rapier, animation — hero-sim systems | Patch scripts are fix/patch scripts, not a clean library; pull the idea + rewrite clean, do not paste patch scripts verbatim |
| mhvnsnt/M-OS-Daywalker-private | private | CHECK FIRST — not root-read in this audit | Private copy of mfluidmusic/M-OS-Daywalker | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/M.-Engine- | public | SKIPPED — not a game mechanic (agent/engine docs) | app/, docs/, mission matrices — agent autonomy matrices | Do not wire agent-instruction matrices into Physique Lab |
| mhvnsnt/madelyn-work-archive | private | NOTHING TO PULL — empty of models | Root only AGENTS.md + WORKING-METHOD.md; 2 commits, both method statements only | Nothing to copy; do not invent a Madelyn model from the repo name |
| mhvnsnt/Mochiichao-Crystal-Version-2d | private | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/Mochiichao-Diamond-Version-2d--mirror | private | CHECK FIRST — not root-read in this audit | Private mirror of mfluidmusic/Mochiichao-Diamond-Version-2d- (backup) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/Mochiichao-Diamond-Version-2d-fresh-start | public | CHECK FIRST — not root-read in this audit | Cleaned-history copy of Mochiichao-Diamond-Version-2d-fresh-start (dialogue-kit removed) — Stage B build 2026-10-29, pre-swap. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/mochiichao-staging-vault | private | CHECK FIRST — not root-read in this audit | Private binary staging vault - split-part archives + manifests for Mochiichao production piles cleared off local disk. See STAGING-REGISTRY.md. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/money-machine-hq | private | CHECK FIRST — not root-read in this audit | Money HQ: working AI service demos, offers, plan, research | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/Moneymachine-private | private | CHECK FIRST — not root-read in this audit | Private copy of mfluidmusic/Moneymachine | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/mystery-coast-ghosted | public | CHECK FIRST — not root-read in this audit | Mystery Coast: Ghosted — TRIPPEDD show. Scooby-Doo + Space Ghost Coast to Coast + ATHF. A mystery team too lazy to solve mysteries. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/os-harvest | private | PULL IN — own tool | integrations/, API_LEDGER.md — free API integrations | API patterns only |
| mhvnsnt/physics-playground-pwa | private | PULL IN — this is Physique Lab's home base | lab/lab-touch.js, lab-jiggle.js, lab-softbody.js, lab-ragdoll.js, lab-funnel.js, lab-morph.js, lab-glbimport.js, lab-exertion.js, lab-bulge.js, lab-moveset.js, lab-face.js, lab-capture.js, lab-save.js; content/models.json, props, scenes, drills | Do not push model binaries to a public repo; phone GLBs stay local/device-only per existing rule |
| mhvnsnt/Physics-sandbox-playground- | private | PULL IN — own code | Jolt/Rapier-style throw, toss, knock over, stretch; src/physics, src/interaction, src/character; unreal-plugin/PhysicsSandboxBridge | Do not copy any third-party test assets blindly; check licences in third-party/ |
| mhvnsnt/pocket-studio | private | PULL IN — own tool | tools/, game-dev/, libs/, asset-index.json, UI-RESEARCH.md, ANIMATION-REFERENCE.md — mobile production hub + animation reference | Do not pull .videos-backup/ or projects/ show assets without a per-file check |
| mhvnsnt/pokebw2-private-reference | private | SKIPPED-FILES | Private reference mirror for the pokebw2 Black 2 decomp submodule (commit e522642) used by Mochiichao research. Not for public distribution; public Mochiichao repo receives only sanitized, non-Pokemon-name/cry/dialogue/town-name/logo data. | See skipped reason |
| mhvnsnt/pokemon-code-study | private | SKIPPED-FILES | Private study archive of public Pokemon decompilation/disassembly code (pret + community), staged from local clones on 2026-10-27. Study/reverse-engineering reference only - all-rights-reserved material handled as private, never redistributed publicly. | See skipped reason |
| mhvnsnt/ragdoll-wrestler | public | PULL IN — own code | app.js, model-viewer.js, touch demos, drills, 3D model viewer — same family as PWA | Re-use code, not any third-party model it may reference |
| mhvnsnt/samurai-jack-repo | private | SKIPPED-FILES / PATTERN ONLY | Samurai Jack / Primal study archive - construction kit: wordless-storytelling craft, episode structure + transcripts, Tartakovsky method, EP01 tone reference (private study repo) | See skipped reason |
| mhvnsnt/scarlett-work-archive | private | NOTHING TO PULL — empty of models | Root only AGENTS.md + WORKING-METHOD.md; 2 commits, both method statements only | Nothing to copy; do not invent a Scarlett model from the repo name |
| mhvnsnt/SMOKE-MIRROR-S- | private | CHECK FIRST — not root-read in this audit | Turn on the lights... | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/steal-like-artist-archive | private | SKIPPED-FILES / PATTERN ONLY | Study archive: game leaks and pull-in materials for reverse-engineering (study only, never redistribute) | See skipped reason |
| mhvnsnt/teardown-bw2 | private | SKIPPED-FILES | Teardown: Pokemon Black 2/White 2 (pret pokeblack) - systems extraction + transfer map for Mochiichao | See skipped reason |
| mhvnsnt/teardown-fallout | private | SKIPPED-FILES | Teardown: Fallout New Vegas + Fallout 3 - honor/faction/quest systems extraction for Mochiichao | See skipped reason |
| mhvnsnt/teardown-fire-pro | private | SKIPPED-FILES | Teardown: Fire Pro Wrestling World - wrestling sim construction for Off the Top Rope | See skipped reason |
| mhvnsnt/teardown-hgss | private | SKIPPED-FILES | Teardown: Pokemon HeartGold/SoulSilver (pret pokeheartgold) - systems extraction + transfer map for Mochiichao | See skipped reason |
| mhvnsnt/teardown-persona5 | private | SKIPPED-FILES | Teardown: Persona 5 - UI dialect, calendar, social systems extraction for Mochiichao | See skipped reason |
| mhvnsnt/teardown-reference-library | private | SKIPPED-FILES | Private staging of public modding tools, decompilations and open-source study code for the Mochiichao teardown programme. Study reference only; all-rights-reserved material never redistributed publicly. | See skipped reason |
| mhvnsnt/teardown-shadow-of-war | private | SKIPPED-FILES | Teardown: Shadow of War - Nemesis system extraction for Mochiichao living world | See skipped reason |
| mhvnsnt/teardown-skyrim-se | private | SKIPPED-FILES | Teardown: Skyrim Special Edition - open-world + RPG layer extraction for Mochiichao | See skipped reason |
| mhvnsnt/teardown-spore | private | SKIPPED-FILES | Teardown: Spore - creature creator construction kit for Mochiichao species/creature mode | See skipped reason |
| mhvnsnt/teardown-tekken7 | private | SKIPPED-FILES | Teardown: Tekken 7 - fighting systems extraction for Western Heart / Pantera | See skipped reason |
| mhvnsnt/teardown-yakuza | private | SKIPPED-FILES | Teardown: Yakuza 0/Kiwami - living-city systems extraction for Mochiichao | See skipped reason |
| mhvnsnt/Tekken3Recompiled-private | private | SKIPPED-FILES | Private copy of BrutalfistbaseofTekken3Recompiled (full history) | See skipped reason |
| mhvnsnt/texture-customizer | public | PULL IN — own tool | app.js, manifest.json — texture customizer PWA | UI/texture patterns |
| mhvnsnt/theyard | public | CHECK FIRST — not root-read in this audit |  | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/toon-mash-studio-archive | private | CHECK FIRST — not root-read in this audit | Archive: toon mash studio work (backed up 2026-10-15) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/torbox-range-runner | public | CHECK FIRST — not root-read in this audit | Range-extraction runner: streams byte slices of a remote zip straight to GitHub releases. Code only, no data. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/TRIPPEDD-Animation-Studio | private | PULL IN — own pipeline | retarget/, render/, post/, catalog/, manifests/, studio_assets.py, fetch_assets.py, render_shot.py — animation/retarget pipeline | Do not pull _reference_only/ files into Physique Lab without a per-file licence check |
| mhvnsnt/TRIPPEDD-Production-studios- | private | PULL IN — own pipeline | production/, tools/, ai-body-replace/, docs/BUILD-MAP-FREE-VERSIONS.md (Marie hit is only a substring in this doc — see characters-search.md) | Do not pull any show character files that are not cleared as original; pipeline patterns only until a file is individually cleared |
| mhvnsnt/ts-spaces-archive | private | CHECK FIRST — not root-read in this audit | Archive: ts-spaces work (backed up 2026-10-15) | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/URBAN-MAYHEM- | private | PATTERN ONLY | Game/, Scripts/, Godot/, UrbanMayhem.uproject, SOURCE_HARVEST.md — Unreal/Godot RPG-FPS structure | Do NOT pull ThirdParty/ or SOURCE_HARVEST material without per-file licence checks |
| mhvnsnt/vendor-tools | public | PULL IN — own tool, CHECK FIRST | cascadeur/ — vendor tool bundle | Check Cascadeur's own licence before wiring; vendor binary is not own code |
| mhvnsnt/video-fix-tools | public | PULL IN — own tool | ai-body-replace/ — open-source animation/video fix pipeline | Video tools only; not a model source |
| mhvnsnt/western-heart | public | PATTERN ONLY | game/, lab/, moveset-library/, anims/, arenas/, stages/, customization/, roster/ — fighting-game structure, moveset and arena patterns | Do NOT pull teardown/ dir, any Tekken/WWF/WWE-derived models, or chimera base assets; its own description says Tekken 7 base + Tekken 3 legacy |
| mhvnsnt/wizard-gang-storage | private | CHECK FIRST — not root-read in this audit | Second-copy archive of Wizard Gang production assets (voice, masters manifests, docs). Large video lives in B2; this repo holds everything under GitHub file limits. | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/wizard-gang-voice-pipe | private | CHECK FIRST — not root-read in this audit | Private voice render pipeline for Wizard Gang — GitHub Actions runs Chatterbox TTS on free runners | Do not copy until root + one file is read and its licence is checked |
| mhvnsnt/wrestlemania-xix-mod | public | SKIPPED-FILES | WrestleMania XIX modding project | See skipped reason |
| mhvnsnt/Wrestli6game-3 | public | PULL IN — own code, CHECK FIRST | src/, docs/ — Sovereign Striker wrestling prototype | Prototype only |
| mhvnsnt/wrestling-game | private | PATTERN ONLY + own code only | docs/, moves/, tools/ — wrestling move structure and docs | Do NOT pull models/ or teardown/ — its own description says models come from a teardown federation (WWF No Mercy, WrestleMania XIX, Def Jam) |
| mhvnsnt/wwe-wrestler-models | private | SKIPPED-FILES | Wrestler models reverse-engineered from WWF No Mercy (N64) and WWE WrestleMania XIX (GameCube) — for the Western Heart chimera build | See skipped reason |

## Steam — patterns only (previous names-only audit, NOT a fresh live check)

This audit did NOT do a fresh live Steam check and did NOT sign in to Steam. No Steam Guard code
was requested or used, and this job was not blocked waiting for one.

Previous verified fact (names only, signed in as vil3m, All Games 85, no downloads/extractions):
of the 10 games named — GTA V, RDR2, Sims 4, Cyberpunk 2077, Watch Dogs Legion, Saints Row,
Yakuza Like a Dragon, Fallout 4, Skyrim SE, inZOI — only Skyrim SE was owned in that library.
The library also had Red Dead Online, Yakuza 0 / Kiwami / Kiwami 2, Fallout 3 GOTY and
Fallout Shelter. Those are different titles and were NOT counted as the named games.

What can help Physique Lab, as PATTERNS ONLY (rebuild in original code, never extract game files):
- Skyrim SE: open-world life patterns, daily routine / needs, town NPC schedules, first-person
  and third-person camera habits, mod/Workshop pattern of user-made content kept separate from
  the base game. Never copy Skyrim meshes, textures, animations, scripts or code.
- Sims-style life-sim pattern (from the named list, not from an owned copy): needs, mood,
  relationships, house/room building, daily clock. Rebuild as original Physique Lab life-sim code.
- Yakuza-style living-city pattern: shops, streets, side activities, heat/combo feel in combat.
  Rebuild the feel, never the assets.
- Fallout-style faction/reputation and quest-flag pattern: simple flags that change what
  characters say and do. Original code only.
- GTA/RDR-style open-world pattern: wanted/heat, driving/walking switch, ragdoll fall feel.
  Ragdoll feel only — no copied physics code or assets.
- Cyberpunk-style character-customiser pattern: sliders, presets, mirror/preview room.
  Original UI only.
- Saints Row / Watch Dogs-style gadget and phone pattern: phone as the in-game tool.
  This fits Physique Lab as a phone app already.
- inZOI-style life-sim creator pattern: photo mode, creator tools, sharing presets (not files).
- Workshop pattern in general: keep user content in a separate folder, with its own licence
  note, never mixed into the base game files.

A fresh Steam library names check, if Jay wants one, needs a parent browser task. It would still
be names only — no downloads, no extractions, no game files.

## Usable sources outside the 154 (best usable sources only)

These are NOT in the 154 repos, so nothing here claims a file was downloaded:
- Jay's own 8 focus repos + Bannon + TRIPPEDD (above).
- Mixamo clips, CC0 clips, and Jay's own clips — use only clips whose licence is actually
  Mixamo/CC0/own. A filename alone does not prove a licence.
- Steam animation/mechanic PATTERNS rebuilt as original keyframes (above) — never extracted
  Steam game files.
- Free/open animation libraries — only libraries whose licence page was actually read at
  download time.

## What is still open (parent to decide)

1. Releases/release assets in scarlett/madelyn/drive-storage/google-drive-repo: NOT verified
   (needs `call-tool` approval). Until then, treat releases as unchecked, not as empty and not as full.
2. CHECK FIRST repos: root-read them before any pull-in.
3. drive-storage FBX clips: check each clip's licence/origin before wiring it in.
4. Marie / Chica / Yukigatr models: NOT FOUND (see `characters-search.md`). Do not wire
   placeholders as if they were real models.
5. Rigged Wolf: NOT FOUND (see `wolf-rig-search.md`). The two measured GLBs are static.
6. No file in this folder was pushed to GitHub by this audit.

## Templates — build on top of these (Jay's template priority, replaces game-animation chasing)

Full game animation files are NOT chased. Instead, original templates live in `templates/`:
- `templates/README-templates.md` — index and rules.
- `templates/animation-key-templates.json` + `animation-key-templates.md` — 6 short clips
  in keys and parts: idle-breath (2.4 s loop), walk (1.0 s, 2 steps), jab (0.5 s one-shot,
  startup/active/recover), hip-sway (1.6 s loop), bounce-jiggle-test (1.2 s loop, tuning clip),
  sit-to-stand (1.2 s one-shot). Joint chains: hips→spine→chest→neck→head, arms, legs,
  plus jiggle parts (chest/belly/hips) with stiffness/damping/delay. Loops start = end.
- `templates/life-sim-template.json` — needs, mood, 20-minute day clock, town schedule.
- `templates/dialogue-template.json` — greet/talk/gift/leave tree with flags; words left
  blank for Jay's own lines.
- `templates/combat-moveset-template.json` — moves as data (startup/active/recover,
  ragdoll flag). Copy a move, change one timing + one pose = a new move.
- `templates/system-templates.md` — touch/poke, jiggle/softbody, funnel/rod, customiser,
  town/life-sim, dialogue, combat, phone-as-tool — structures to build Jay's own code from.
- `templates/lab-template-touch-jiggle.js` — starter PWA lab code (tap 320 ms, hold 500 ms,
  42 px claim radius, spring poke). Syntax-checked.

All templates are original text (JSON/Markdown/JS) — safe to push. No game file, Steam file,
leaked file, or teardown file was used to write them, and no Steam Guard code was needed.

## Sexiest 3D adult list — per-item report (Jay's new usable list)

Full report: `sexiest-3d-adult-usable-list.md` in this folder. Pattern templates:
`templates/adult-3d-pattern-templates.md` (character creator, skin shading, VR touch,
physics presets — all original, no game files).

Short version:
- SmutBase/Diffeomorphic models: PULLED IN, already in progress — no new download here.
- Honey Select 2, Koikatsu, VR Kanojo, VR Paradise, Steam VR titles: PATTERN ONLY, files SKIPPED.
  No download, extraction, copying, or purchase by this audit.
- Honey Select physics mods: PATTERN ONLY, files SKIPPED until a specific mod's open licence is proven.
- Daz Genesis via Diffeomorphic: CONDITIONAL — SKIPPED until Jay proves legal ownership item by item.
  Ownership is NOT assumed. Daz renders: pattern only (look/shading), not a model source.
- Free physics/animation libraries: PULLED IN only after the licence page is actually read
  (wiggle2/ragdoll-kitten/jiggle-bone script already in blend-physics-playground; Mixamo/CC0/own clips).
