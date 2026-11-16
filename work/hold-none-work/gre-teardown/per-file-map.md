# GRE / teardown per-file map — Chimera pull-in

Plain language first. GRE means **game reverse engineering**. Jay confirmed it:
GRE is the repo **mhvnsnt/game-reverse-engineering**, NOT a repo literally
named GRE. This file says, for each file or folder checked, whether it was
pulled in as original Physique Lab material (a), or skipped (b), and why.

Rules used for every row:

- **(a) PULLED / pattern-only** — original research notes, system descriptions,
  patterns, schemas, and templates written in plain, generic terms. No
  commercial game data, names, dialogue, models, animations, textures, audio,
  code, or binaries are copied. A pattern is never a game file.
- **(b) SKIPPED** — anything that IS, or directly contains, a commercial
  game's files, extracted data, decompiled code, ROM, ISO, pak, model,
  texture, animation, or audio; leaked material; or a tool whose only job is
  pulling such files out. Skipped material is never wired into Physique Lab,
  and renaming a commercial character does NOT make its files original.
- **Not read** — named only, not opened. No pull claim is made for it.

## 1. The GRE question — settled with counts

Checked 2026-11-02, signed in as mhvnsnt, GitHub connector, read-only tools:

- `search_repositories` query `user:mhvnsnt` — **total 154 repos**.
- `search_repositories` query `GRE user:mhvnsnt` — **0**. Same for
  `gre user:mhvnsnt`, `GRE in:name user:mhvnsnt` — **0 each**.
- No repo in the 154 list is named GRE, and no root folder or file named
  GRE was found in Bannon, Physics-sandbox-playground-,
  blend-physics-playground, physics-playground-pwa, or
  game-reverse-engineering (root listings read in full for those five).
- `search_code` query `GRE user:mhvnsnt` — **918 hits, all substring noise**:
  Greptile, green, progress, aggression, greeting, aggregate, integrate,
  and similar words. `filename:GRE user:mhvnsnt` — 10 hits, all the same
  substring words in names like Progress and Aggression. `GRE in:path
  user:mhvnsnt` — 20 hits, same noise. None is a GRE project, folder, or file.
- The repo that matches the initials is **mhvnsnt/game-reverse-engineering**,
  description: "Reverse-engineering teardowns for the Western Heart chimera
  build". That is the GRE repo in this report.
- **Branches and releases could NOT be verified with the read-only tools
  available to this subagent.** The connector's `list_branches` tool is not
  in the reviewed read-only set, so it was refused. Everything below was
  read on the default branch only. The parent agent must verify branches
  and releases separately before pushing. No branch name is claimed here.

## 2. GRE repo — mhvnsnt/game-reverse-engineering

### Root docs — pattern-only, pulled as ideas, not as game data

| Path | Class | What it is / what was pulled |
|---|---|---|
| `CHIMERA-BUILD.md` | (a) pattern-only | Five-source chimera idea in plain terms: modern fighting base + retro legacy mode + a living world + wrestling systems + arena travel. Pulled only as the Chimera shape in `README-chimera-pullin.md`: two fighting modes, two eras, own characters only. No game files, no rosters. |
| `PLAYBOOK.md` | (a) pattern-only | Generic research method: inventory first, document everything, map each finding to your own game. Pulled as a generic checklist in the README, not as extraction steps for any one game. |
| `TEARDOWN-STATUS.md` | (a) pattern-only, with a warning | A scoreboard of how far each teardown went. Pulled only as "teardowns are partial, never assume complete". Its counts of extracted commercial files are NOT pulled as assets, and its acquisition notes are NOT followed. |
| `RENAME-MAP.md` | (a) pattern-only, with a warning | A plan to rename commercial characters. Pulled only as the lesson: renaming does not change ownership. No renamed roster is pulled into Chimera. |
| `PULL-LOG.md` | (a) pattern-only | A log format: what, source, licence, where. Pulled as the log format for this map, nothing else. |
| `tekken-model-catalog.md`, `tekken-model-pull-all.md`, `western-heart-asset-catalog.md`, `tekken-missing4-catalog.md` | (b) SKIPPED | Catalogues of commercial character models. A list of someone else's models is not a Chimera asset. Not pulled. |
| `scvi-doa6-acquisition-2026-10-14.md` | (b) SKIPPED | Acquisition notes for commercial games. Not followed, not pulled. |

### GRE subfolders — top level, plus the folders opened

| Path | Class | Reason / what was pulled |
|---|---|---|
| `teardown/` (10 dirs: firepro, gang-beasts, nioh, pakchunk0, tekken7-steam, tkdata, wrestling-empire, wwe2k19, yakuza-0, yakuza-kiwami) | (b) SKIPPED as data | This is the extracted-data lane. See the three opened dirs below; the other five (gang-beasts, nioh, wrestling-empire, wwe2k19, yakuza-kiwami) were listed by name only, not file-read, and are skipped until individually read. |
| `teardown/tekken7-steam/` incl. `pakchunk0`, `pakchunk0_P`, `pakchunk1`, `tkdata` | (b) SKIPPED | Extracted commercial game packages and move/animation data. Never wired in. |
| `teardown/tkdata/` incl. `dictionary`, `list`, `mothead` | (b) SKIPPED | Extracted move/animation tables from a commercial game. The generic idea "a move is a data row" is pulled as a template; the tables themselves are not. |
| `teardown/firepro/` incl. `data`, `decompiled` | (b) SKIPPED | Extracted and decompiled commercial game data. The Fire Pro system description in the separate teardown repo (section 3) is the pullable part, not this folder. |
| `teardown/yakuza-0/` incl. `raw`, `unpacked`, hash manifests | (b) SKIPPED | Unpacked commercial game data and hash lists. Not pulled. |
| `tekken7/` (`TEKKEN7-ROSTER-MAPPING.md`, `arenas`, `customization`, `king`, `models`, `stages`, `tools`) | (b) data skipped; (a) pattern only | Roster, arenas, models, stages are commercial data — skipped. The generic customization shape (layers a player can swap) is pulled as the layered-parts template. The tools folder was not individually licensed-checked, so no tool is pulled. |
| `tekken3/` (`docs`, `animations`, `models`, `movesets`, `renders`, inventories) | (b) data skipped; (a) pattern only | Models, movesets, textures, renders are commercial data — skipped. Two generic ideas are pulled: a rigid part hierarchy (body built from parts, no skinning) and "animation as data rows". No part counts or model files are copied. |
| `tekken5/` (Devil Within spec docs, `archives`, `data`, `devil-within`, `tools`) | (a) spec pattern only; (b) data skipped | The Devil Within design spec in plain words is pulled only as a generic story-mode shape: stages, bosses, a transform meter, unlocks. Archives, data, and any game files are skipped. |
| `tekken6/` (`decrypted`, `extracted`, `work`) | (b) SKIPPED | Decrypted and extracted commercial game material. Not pulled. Its `TEARDOWN.md` was not used as a source for any template here. |
| `tekken8/models`, `virtua-fighter-5/dural-motion` | (b) SKIPPED | Commercial models and motion data. Not pulled. |
| `soulcalibur/` (`xbox-extract`, `motion-db`, `motion-tracks`, `models`, `skinned-reports`) | (b) data skipped; (a) pattern only | Extracted models, motions, and tracks are skipped. The generic idea "weapon fighters need a weapon slot in the move row" is already covered by the generic move row. |
| `street-fighter-3d-games/extracted`, `sfex-phase1-4` | (b) SKIPPED | Extracted commercial data. Not pulled. |
| `urban-reign/` (`TEARDOWN.md`, `afs_list.py`, iso listings, `dvd000-contents.txt`) | (b) data skipped; (a) pattern only | Audio, iso listings, and file lists are skipped. The generic idea "mission-based fights outside the ring" is pulled as a story-scene trigger shape. |
| `wwf-no-mercy`, `wwe-wrestlemania-xix`, `wrestling-games`, `dead-or-alive`, `western-heart`, `docs`, `models`, `tools`, `tooling`, `toolkit`, `naming`, `dialogue-kit-from-mochiichao-2026-10-29`, `digimon`, `pokemon-*`, `yu-yu-hakusho-dark-tournament` | Not individually read, except where named below | Listed at root only. No pull claim is made for any file in them, except the two Yu Yu Hakusho animation-structure docs, which are (a) pattern-only: a clip described as key parts and a skeleton map are pulled in generic form as the animation clip template. Everything else in these folders is skipped until read. |

## 3. The ten teardown-* repos — research-built docs, pulled as patterns

Each repo has the same four files: `README.md`, `TEARDOWN.md`,
`TRANSFER-MAP.md`, `WIRING-PLAN.md`. All four were read for all ten repos.
Their grades, as stated in their own READMEs, are:

| Repo | Grade in its own README | Class | What helped Chimera (generic pattern only) |
|---|---|---|---|
| `teardown-tekken7` | DOCS | (a) | Move as a data row; frame numbers (startup, active, recovery, on-block, on-hit); stance changes; wall and stage interaction as a rule set. This is the fighting core in `chimera-systems.json` and `chimera-templates.js`. Its separate DATA-grade lane in GRE (`teardown/tekken7-steam`, `tkdata`) is (b) and was NOT pulled. |
| `teardown-fire-pro` | DOCS | (a) | Layered parts for a look; ratings (power, speed, stamina, grapple, strike, defence, spirit); one move slot per position; CPU logic that scores legal moves; damage that falls as stamina falls. |
| `teardown-yakuza` | DOCS/systems | (a) | Short authored scenes triggered by place + chapter + flags; fighting styles as modes of one person; a finishing-move economy; businesses as loops (buy, upgrade, earn, spend); jobs as identity; a request board. |
| `teardown-skyrim-se` | DOCS | (a) | Data-driven world: places, encounter zones, skills that grow by use, perk trees as gated choices, radiant quests as filled templates, daily schedules for town characters, five separate standing systems that never read each other (pulled as "do not force one formula on every faction"). |
| `teardown-fallout` | DATA/DOCS (New Vegas) + DOCS (Fallout 3) | (a) | The two-pile reputation model: favour and bad standing never cancel; bands are per-faction tables; disguise means standing belongs to the identity believed; pardons and long memory. Attribute + skill + perk chassis in generic terms. |
| `teardown-shadow-of-war` | DOCS | (a) | Nemesis memory: rivals remember fights, move up a rank when they win, gain a weakness or fear when they lose, and form a hierarchy. Pulled in plain words only; no patent text is copied. |
| `teardown-persona5` | DOCS/DATA | (a) | Calendar as the scarcest resource; day split into slots; deadlines as pressure; bonds that grow by spending time and unlock perks by rank; five social stats as gates; place-based daily life. The script toolchain mentioned there is open-source tooling, not pulled as code. |
| `teardown-spore` | DOCS | (a) | Creature built from a spine plus parts; each part adds an ability tag; animation retargeted from the assembled shape, not from a fixed skeleton; stats derived from parts chosen. |
| `teardown-hgss` | CODE (from a held decompilation) | (a) pattern only, with a warning | Follower presence and a mood engine; world clock and weekly rhythm; broadcast as a system; care sports with records; customisable zones. Only the generic shapes are pulled. No decompiled code, no game names, dialogue, or data tables are pulled. |
| `teardown-bw2` | DOCS (deep) | (a) | Seasons as a world-state axis; living cities with scheduled life; a place that grows from who passes through; a collection organised by place; honours as a census; difficulty and content as keys. |

For all ten: TRANSFER-MAP and WIRING-PLAN files were read only to confirm
the pattern and to check for anything identity-bearing. Their transfers
target other projects (Western Heart, Mochiichao); Chimera takes the
generic shape, not the destination project's names or content. No
commercial names, dialogue, town names, creature names, or data tables
from any of these repos appear in the Chimera templates.

## 4. Other reverse-engineering repos

| Repo / path | Class | Reason |
|---|---|---|
| `mhvnsnt/doa4` — `README.md`, `EXTRACTION-REPORT.md`, `MODELS-ANIMATIONS.md`, `ENCRYPTION-ANALYSIS.md`, `asset_list.txt` | (a) description level only | Reports describing that models and animations were carved, and how formats are shaped, in generic terms. The animation clip template (key parts + skeleton) takes its generic shape from this kind of report. |
| `mhvnsnt/doa4` — `default_pe.bin` (23 MB), `carved_models/` (`chrone`, `chrtwo`, `chrthree`, `mot`, `stg`), `heads/part_*.head`, ISO pieces, download scripts, `tools/afs_extract.py`, `tools/carve_models.py`, `tools/extract_iso.py` | (b) SKIPPED | An executable binary, carved commercial models and animations, ISO pieces, and tools whose job is extracting them. Never wired in. |
| `mhvnsnt/wwe-wrestler-models` — `README.md`, `docs/NO-DATA-LOSS-RULES.md` | (a) pattern only | Process notes. No model is pulled. |
| `mhvnsnt/wwe-wrestler-models` — `no-mercy/models`, `wmxix/wrestlers`, `wmxix/EXTRACTION-MANIFEST.txt`, `tools/` | (b) SKIPPED | Wrestler models reverse-engineered from commercial wrestling games. Skipped in full. |
| `mhvnsnt/wrestling-game` — `docs/` (`WRESTLING-ANIMATION-PIPELINE.md`, `RENDER-ORIENTATION.md`, `RULES.md`, `NO-DATA-LOSS-RULES.md`) | (a) pattern only | Generic pipeline shape: model in a neutral pose, then animate, then test. No model or move from this repo is pulled. |
| `mhvnsnt/wrestling-game` — `models/`, `moves/`, `teardown/` (incl. Def Jam, WMXIX, WWE 2K, No Mercy), `DEF-JAM-PULL-PLAN.md` | (b) SKIPPED | Commercial wrestler models, moves, and animation packs, plus a pull plan for a commercial game. Skipped in full. |
| `mhvnsnt/wrestlemania-xix-mod` — `docs/FORMAT-RESEARCH.md` and other `docs/*.md` research notes | (a) description level only | Format research in plain words. No asset, mod, or model from `assets/`, `mods/`, `teardown/`, or `testbed/` is pulled; those folders were listed, not used. |
| `mhvnsnt/Tekken3Recompiled-private` — `README.md`, `MODDING.md`, `Outfit-Slots.md` | (a) pattern only for outfit slots; (b) code skipped | Outfit slots as a generic idea (a character has numbered outfit slots) is pulled. The recompiled game code itself is not wired into Chimera; it needs the original game and is a rebuild of a commercial game, not a Chimera system. |
| `mhvnsnt/def-jam-fight-for-ny`, `mhvnsnt/chimera-roms`, `mhvnsnt/chimera-rom-nomercy` | (b) SKIPPED by description | A commercial game ISO and ROM collections. Not opened for content, not pulled. |
| `mhvnsnt/cn-gigaleak-*` (about 30 repos, e.g. my-gym-partner, johnny-bravo, duck-dodgers, wabbit, grim-adventures, cow-and-chicken, ed-edd-n-eddy, regular-show, pink-panther, camp-lazlo, scooby-doo, adventure-time, gumball, robot-chicken, chowder, kids-next-door, teen-titans, fosters-home, dexters-lab, powerpuff-girls, looney-tunes, bakugan, i-am-weasel, documents-archive, billy-mandy, cartoon-vault, johnny-test, space-ghost, powerpuff-girls-special, fosters) | (b) SKIPPED | Leaked production material, by their own descriptions. Not opened, not pulled, not relied on. The "owner-approved" note on one of them was not independently verified and is not treated as permission. |
| `mhvnsnt/pokemon-code-study`, `mhvnsnt/pokebw2-private-reference` | (b) SKIPPED as files; (a) pattern only | Decompilation study archives. Their files are not pulled. Only the generic shapes already listed under teardown-hgss / teardown-bw2 are used. |
| `mhvnsnt/teardown-reference-library` (`AtlusFileSystemLibrary`, `Exant64-CWESADX`, `NostalgiaNinja-CWEModding`, `Sapphire645-DQB2IslandEditor`, `X-Hax-sa2-mod-loader`, `cheahjs-palworld-save-tools`, `edopro`, `tamafi`, `tamalib`) | Not pulled | Third-party tools and modding code staged for study. Listed only. No tool is wired into Chimera without its own licence check, which was not done here. |
| `mhvnsnt/steal-like-artist-archive` | Not pulled | Study archive by description. Root only, not used as a source. |
| `mhvnsnt/animation-techniques-archive` (`ANIMATION-PLAYBOOK.md`, `PIPELINE-CHECKLIST.md`, `3D-CROSSOVER.md`, `templates/`, `tools/`, `cn-leak-study/`, `steal-like-artist/`) | (a) pattern only for the playbook shape; (b) leak study skipped | The generic animation pipeline checklist shape (pose, test, retarget, check) matches the Chimera animation template. The `cn-leak-study` folder is skipped, and no template file from this repo is copied verbatim. |
| `mhvnsnt/western-heart`, `mhvnsnt/Bannon`, `mhvnsnt/Physics-sandbox-playground-`, `mhvnsnt/blend-physics-playground`, `mhvnsnt/physics-playground-pwa` | Out of GRE scope, except for the GRE check | Roots read for the GRE hunt: no GRE folder or file in any of them. Their own systems were already audited in earlier work and are not re-claimed here. |

## 5. Steam games — not verified by this job

No Steam check was done by this subagent. A live browser task with Jay's
Steam login would be needed to list a Steam library, and generic subagents
cannot operate a live browser. So:

- No Steam game is claimed as owned, installed, or verified here.
- No Steam game file was pulled, downloaded, or wired in.
- The patterns above come from the public-documentation teardown docs
  only, not from any Steam install.
- If the parent wants a Steam library check, it must be delegated as a
  separate live-browser task. Do not treat a teardown README's own note
  about a PC install as this job's verification.

## 6. What was actually wired (workspace files, NOT pushed)

| File in this folder | What it is |
|---|---|
| `chimera-systems.json` | Original schemas and invented examples: move row, grapple slot, layered parts, ratings + CPU, calendar + bonds, Nemesis memory, radiant quest, two-pile reputation, creature parts, living town schedule, story scene trigger, animation clip. |
| `chimera-templates.js` | Original dependency-free code for those schemas: frame totals and verdicts, grapple lookup, CPU pick, reputation band, Nemesis update, calendar booking, quest filling, creature abilities. Syntax-checked with Node (see README). |
| `chimera-lab.html` | A plain standalone demo page that loads `chimera-templates.js` and tries each system with invented example data. No server, no game file, no download needed to open it locally. |
| `README-chimera-pullin.md` | Plain-language pull-in report: what helped, what was pattern-only, what was skipped, and what is still unverified. |
| `per-file-map.md` | This file. |

**Not done by this job, stated plainly:** nothing was pushed to GitHub
(the parent pushes and verifies commits); there is no deployable build
and no test link from this job (a link only exists after the parent
pushes and deploys); no phone test, no real-model test, and no
retargeted animation test was done; branches and releases were not
verified (see section 1); GRE folders that were listed by name only
were not pulled.
