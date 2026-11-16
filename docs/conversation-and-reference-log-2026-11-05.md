# Conversation, landed work, and reference map — 2026-11-05

This file logs what Jay asked for in the 2026-11-05 Physique Lab / NSFW Game Bot session, what actually landed in the repo, and the games, apps, and software we pull from so the game is built from real systems instead of hand-tooled one-offs.

Patterns, layouts, timings, and system ideas only. No Honey Select 2, Koikatsu, Virt-A-Mate, or other commercial game files, meshes, textures, animations, cards, or code are copied into this repo. Original Physique Lab code rebuilds those ideas. Models come from files already collected (SmutBase originals through the site’s own download, one at a time, licence recorded) and from open-licensed tools.

Companion files: `docs/MASTER-OWED.md` (335-item ledger), `docs/game-start-flows.md`, `docs/live-menu-research.md`, `docs/menus-v6-2026-11-03.md`, `docs/STUDIO-STACK.md`, `local/hold-none-hs2/better-than-hs2-koikatsu.md`, `WORKING-METHOD.md`, `AGENTS.md` (source-first pin).

---

## What this game is

A living open world you enter as an invisible / omniscient god (Tomodachi Life style), with a small glass menu on the left and characters living in the world in full view. You can stay unseen, take a real character body, swap bodies the way GTA 5 swaps protagonists, or build your own person (maker + GNM face + MPFB body). Physics, first-person / VE-style presence, poke and jiggle, and studio posing are first-class — not an animation reel you only watch.

Honey Select 2 is the maker and animation-studio reference, not the whole game. HS2 is deep at cards, sliders, poses, timeline, and H-animations. It is weak at first-person embodiment, physics-as-play, character swapping, a town that keeps living under the menus, and “fun” systems that let you walk around, poke, swap, and mess with the world. Those pieces come from the games below.

---

## Games like this — and what we pull from each

### The core mash (the thing people forget is several games, not one)

| Game | Why it is like this | What we pull (pattern only) | Where it shows up here |
|---|---|---|---|
| The Sims 4 | God camera, lots, needs, Create-a-Sim | Sliders on the left, live preview, Live Mode needs, world/lot first | Maker rail, v6 needs, camera modes |
| Tomodachi Life / Tomodachi Life: Living the Dream | Invisible observer; islanders live their own lives | Default start as unseen god; characters keep living while you watch and direct | Invisible God default on the living lobby |
| Honey Select 2 / HoneySelect2 Libido DX | Adult maker + studio | Maker depth, studio pose/camera/lights/timeline, card-as-data — never their assets | Adult Studio, maker sliders, character-card-as-data |
| Koikatsu Party | Same family, even deeper maker/studio | Live preview while editing; Studio add-character then animation, not T-pose-as-life | Maker + studio flow |
| Grand Theft Auto V | Open world + protagonist swap | Pause over a running world; switch Michael/Franklin/Trevor in-place; prologue teaches move/aim/phone/switch/cover/drive | GTA swap bar in Live World v6; pause-over-live-world |
| The Elder Scrolls V: Skyrim Special Edition | First person, open world, physics props | First-person camera, free roam, havok-like object interaction as a system idea | First-person / free-camera modes |
| Cyberpunk 2077 | First-person body, HUD at the edges | Health/stamina, minimap corner, weapon/info at edges — world stays readable | v6 HUD + minimap placement |
| VR Kanojo / VR Paradise | VE-style first-person presence with an adult character | First-person framing, closeness, look-at, not a third-person animation viewer | Target for VE / first-person labs |
| House Party | 3D adult social space with physics and interaction | Walk up, talk, poke, physics on bodies and props | Poke, jiggle, in-world switch |
| Virt-A-Mate (systems study only) | Physics sandbox + scene + look-at + grab | Interaction design, not their code or scenes | Jolt / Verlet / XPBD / look-at rebuild |
| Fortnite (lobby) | Live character on the menu is the same character you play | Lobby idle, same model into play, no reload | Living lobby cycle |
| Genshin Impact | Character screen with the live model and menus beside them | Per-screen idle clips; menus do not replace the character | Left glass rail + live model |
| Street Fighter 6 / Tekken 8 | Live fighter on select | Stance idle, breath/sway; same rig into the fight | Select/idle using real clips |
| InZOI | Newer life-sim direction (Canvas-style creator + living city) | High-end CAS + city that keeps playing | Maker + living-town goal |
| Animal Crossing | Town life under a friendly UI | World stays visible; menus do not kill the scene | Glass menus over a running town |
| Yakuza / Like a Dragon | City you walk, plus side activities | Open-city fun around a main story | Town lots, cafe/house/park/beach/ring/stage |
| Persona 5 | Calendar / social-life layer | Time passing, social needs — not their story or art | v6 clock + needs (own values) |
| VRChat (VRM / Perfect Sync) | Social VE, face and body tracking | VRM humanoid, ARKit 52 blendshapes, spring bones | `docs/STUDIO-STACK.md`, face/tongue path |
| Half-Life: Alyx / Boneworks / Bonelab / Blade & Sorcery | Physics as the toy in first person | Hands, grab, weight, soft/hard contacts | Jolt, XPBD softbody, first-person VE goal |
| The Witcher 3 / Kingdom Come: Deliverance | Third-person open world presence | Camera follow, world density, traversal | Follow-camera mode |
| Mass Effect Legendary Edition | Deep character creator into a squad fantasy | Creator first, then you *are* that person | Start-as-them after maker |
| Monster Girl Island: Prologue | Adult island / talk / romance framing | Island-as-place, not a void studio | Island design docs (pushes still waiting on a card tap) |
| WWE / wrestling games | Body swap and showmanship | Entrance, swap, crowd-facing presentation | Swap + showcase framing |

### Other titles already on our research lists (pull systems, not files)

The Witcher 2; Catherine; BLUE REFLECTION: Second Light; Lust from Beyond; Eternum; Sugar Service; Harem Hotel; Once in a Lifetime; Lust Harem; Summertime Saga; Breeders of the Nephilim; HuniePop / HuniePop 2; Fear & Hunger 2: Termina; FreshWomen; Summer Clover; With Your Coworker; Isekai: Waifu; Love and Sex: Second Base; NSFW Solitaire 69; Sexy Airlines EVO; Lustflame Bonsai; Ghost of Tsushima; The Last of Us Part II; Stardew Valley; The Sims 4 (already above); Fortnite (already above). Also Lyra (Unreal sample) for boot → menu → mode → wait-until-loaded — never copy Lyra Content into the PWA (UE-Only licence).

---

## Apps and software we pull from (not hand-tooled replacements)

### Engines and runtime

| Tool | Why | State in this project |
|---|---|---|
| Three.js | Web 3D world and character viewer | Wired (Live World v6 + labs) |
| Jolt Physics | Real rigid-body physics | Wired / in stack |
| XPBD | Soft-body / cloth-like contacts | In physics labs; more auto-cage still owed |
| Godot Engine | Open game runtime reference | Documented path |
| Unreal Engine 5 + Lyra | Industry shooter/UI/sample lane | Project files + 5.8 association landed; Editor source-build blocked on disk/RAM; Lyra Content stays outside the PWA |
| Ren'Py | VN/dialogue flow reference | Pattern |
| OPL2 (Polygon Love 2 replacement) | Own adult-runtime lane | Named in the tool list; do not treat as shipped until wired |
| Node.js `node:test` | Tests for menus and studio | `lab/menus-v6.test.mjs` (78 passed on 2026-11-05) |

### Character creation (GNM + MPFB + maker)

| Tool | Why | State |
|---|---|---|
| MPFB (MakeHuman for Blender) | Open body generation, not a Daz rip | Documented path; add-on was not installed on the box at session time |
| GNM Studio / FaceCap | Face capture into blendshapes | Documented path |
| FLAME | Academic face model | Documented path |
| Apple ARKit 52 / Live Link Face / VRM Perfect Sync | Industry face channels | Face labs + STUDIO-STACK |
| Daz Studio + Diffeomorphic | Morph-dial pattern; Daz files only if owned | Pattern only unless a file Jay owns is on disk |
| MetaHuman | High-end creator reference | Pattern only |
| Honey Select 2 / Koikatsu maker (ideas) | Slider depth, categories | Rebuilt in own maker (`local/hold-none-hs2/character-maker/`) |
| Build-A-Bod Female (our file) | In-repo body starting point | `examples/buildabod/`; in the living-lobby cycle |

### Animation, mocap, export

| Tool | Why | State |
|---|---|---|
| Blender 5.2 LTS | Official DCC for inspect / export / retarget / proof renders | Official parts staged; assembler in `tools/blender5/`; CPU-device workaround after EGL abort |
| Mixamo / Quaternius | Open/retargetable motion | In-repo clips (`content/animations/`, `examples/quaternius/`) |
| CMU Motion Capture Database | Open mocap | `content/mocap/`, BVH files |
| UAL `Idle_Loop` (`content/animations/ual_standard.glb`) | Real idle used on frozen files | Injected onto 21 characters, 2026-11-05 |
| Rokoko | Live mocap reference | Documented path |
| Wiggle Bones | Secondary jiggle in DCC | Named in tool list |
| meshopt / glTF-Transform / gltfpack / Draco / KTX2 | Ship-ready GLB compression | Kiriko.glb is meshopt; Kiriko_full is not |
| MediaPipe Tasks, OpenCV, ffmpeg, yt-dlp | Video / pose study | Existing video-study and downloader labs |
| SheepIt, Google Colab, Kaggle, qwenGPU | Farm/GPU — Kaggle upload of private blends is **not approved** | Blocked until Jay says yes |

### Dialogue, AI towns, audio

Beehave, LimboAI, Stanford Generative Agents, a16z AI Town, Dialogue Manager, Dialogic 2, Yarn Spinner, Ink, Twine, Piper TTS, Kokoro-82M, Chatterbox, eSpeak NG, Howler.js, Web Audio API, gettext, Freesound / Pixabay / OpenGameArt / Mixkit / Sonniss (licence-clean audio only).

---

## This session — everything said, and what was done

All times are America/Chicago. Work landed on branch `feat/source-first-roster-and-dcc` unless noted. PRs stay open; nothing was merged to main.

### What Jay said (in order)

1. Fix the NSFW / adult path on physics-playground-pwa. Make it Honey Select 2 DX class or better: character creation, animation, and physics, starting from the first player experience, using teardown already in the repo — never copied commercial assets.
2. The assistant’s name is NSFW Game Bot.
3. Stop working dumb/lazy: too much hand-tooling. Use real games, real data, and industry-standard DCC/app files. SmutBase models should come from their base blends and should work; models are not “the bug.”
4. Muse’s T-pose guard (Qhala rejected, Adri/Kiriko “pass” but frozen, breathing fakes life, Qhala marked not playable with an Adri fallback) is wrong. Pin a source-first method and force that instead.
5. Real game source files and industry-standard software/app files — not hand-tooled stand-ins.
6. Qhala, Adri, Kiriko (“Kimiko” was a name slip — the file is Kiriko), Pond, and a couple others look pretty good; look at the actual files, don’t guess, show work. Wire Blender, Unreal, and Lyra from what we have and from real research.
7. There are way more models than ~38 named character folders.
8. Western Heart fighters are **not** the missing-model set. Muse collected more SmutBase models that are not in Western Heart.
9. Use what is already in the repo first while the rest comes in. Do not start parallel SmutBase downloads.
10. Some models have way more bones than earlier counts. PR #50 is real (not a draft), along with #49 (source-first) and #48 (Adult Studio). Recheck two clashes file-by-file: “Qhala, 226 bones, real motion” vs a T-pose on a 1,463-bone rig; “Kiriko has no clips” vs an audit that found one frozen clip. Then put real mocap on frozen files, each on its own rig, no fake breathing.
11. The full owed sweep is 335 items, 321 still open, 14 resolved. 221 videos (148 genuine downloads — browser / FDown / Jay sends the file; no CLI route left), 33 models, 30 landings, 25 decisions that need Jay, 302 unowned. Toybox 13 are already exported and staged (landing + proof owed, not first exports). Video index: 418 entries, 271 tracked, 147 failed. The list should live in the repo where we can see it. Complete it so the game feels finished, not prototyped.
12. From the main menu, and while walking menus through to game start, see characters and the world in full view. Swap to a new model living their life every 3 to 15 seconds. Menus small, left, glass, barely in the way, still readable and easy. Default start as omniscient / invisible god (Tomodachi). Or choose a body from our models, or start as that character, or build one (GNM + MPFB + maker). GTA 5-style swap. Wire this from real game code and files already asked for — not a new prototype.
13. What games are like this, and what we can pull from (games, apps, software) so we are not hand-tooling? Honey Select looks like all animations and not enough fun, physics, or first-person / VE. Character swapping and other high-level systems should be pulled in and wired. Document this whole conversation and all work in the repo — log everything said and done.

### What landed

| Item | Where | Notes |
|---|---|---|
| Adult Studio player-first slice | [PR #48](https://github.com/mhvnsnt/physics-playground-pwa/pull/48) | Studio path was calling `openLabWorld` only; vertical slice + honest NOT DONE |
| Source-first method pinned | [PR #49](https://github.com/mhvnsnt/physics-playground-pwa/pull/49) | `AGENTS.md`, `WORKING-METHOD.md`, `SOUL.md` — no T-pose-guard “unplayable”, no silent Adri fallback, no breathing-only dummy |
| Roster measured from real GLB bytes; Blender 5.2 + Unreal 5.8 lane | [PR #50](https://github.com/mhvnsnt/physics-playground-pwa/pull/50) commit `761f847` | `docs/roster-truth-2026-11-05.*`, `tools/roster/measure_glb.py`, `docs/BLENDER5-STACK.md`, `docs/UNREAL-LYRA-LANE.md` |
| File-by-file Qhala / Kiriko / extra-skin bone counts | Session measurements, then catalog notes | See “File truth” below |
| Real UAL idle on frozen/no-clip GLBs | PR #50 commit `8b544eb` | 21 files, own rigs, `Idle_Loop__retarget_ual`, 2.5 s; 20/20 body bones; HAS_REAL_MOTION with 17 moving skin joints. Visual frames checked for Adri, Kiriko_full, Daldri, Megami (arms-down idle). Werewolf frames too dark to judge. Baigo + Madelyn matched on paper but renders stayed T-pose — **not** put in the lobby cycle. Spooki custom rig unmatched. Wolf women’s file has no skin. Lestya + Tobi clip times corrupted, untouched. `Qhala_complete.glb` not overwritten |
| MASTER-OWED ledger in the repo | PR #50 commit `c39352e`, `docs/MASTER-OWED.md` | 335 items; Jay’s attached sweep, now visible in-repo |
| Living lobby / left glass rail | PR #50 commit `7d48d2c` | `lab/lab-menus-v6-world.js` and friends. Invisible God default. 26-character `LIFE_ROSTER`, delay uniform 15–30 s, one GLB + named clip at a time, then unload. Left rail ~260–320px (`min(28vw,320px)`). Actions: Continue as Invisible God, Choose a character, Start as this character, Create your own, Studio, Settings/Save. Main menu stale “device-only” flags flipped for files that are on disk. `lab/menus-v6.test.mjs`: 78 passed, 0 failed (re-run 2026-11-05). Distant town extras are still colored capsule stand-ins until their own file is focused |
| This conversation + reference map | This file | Asked for in the same session |

PRs #48, #49, and #50 are open (not drafts). #50 is based on #49 — merge #49 first if merging.

### File truth (the clashes Jay asked to check)

**Qhala is two files, plus a wording mix-up.**

- `examples/qhala/Qhala.glb` (~3.5 MB): 1,463 unique `qhala_rig` joints, **no clips**. This matches a T-pose measurement on a 1,463-bone rig.
- `examples/qhala/Qhala_complete.glb` (~30.9 MB): two armatures — `qhala_rig` (1,463) + `cobra_girl_metarig` (774) = **2,237** unique skin joints. Clip `QHala_AUTHORED_LIFE_v01` (~6 s) moves **230** joints on `qhala_rig` (0 on the cobra rig). The old “226 bones, real motion” number was how many bones move in that clip, not how many bones she has. The clip can still *look* near T-pose in the arms (an earlier audit saw ~88.8–105.4° upper-arm angle and max ~4.6° arm rotation). Many bones moving and “arms look like a T-pose” can both be true. Do not claim the T-pose look is fixed. Catalog `select_file` points at the complete file. The complete file was not overwritten. Blender 5.2 can crash on its shapekey-weight animation.

**Kiriko’s two repo GLBs had no `animations` list** (not even a frozen clip) before `8b544eb`. Both now have `Idle_Loop__retarget_ual`. 246 joints each. `Kiriko.glb` is meshopt-compressed; `Kiriko_full.glb` is not. An audit that saw “one frozen clip” was a different file (the original blend is documented as Genesis 246 + a 624-bone Rigify control rig). The ledger’s “mesh not bound to skin / Mask + panty missing / eye texture” re-export from the original blend is still owed if that original is located. Original favorites blends (`Adrii_v5.2.blend`, Kiriko Blacked, `qhala_FIXED.blend`, `Daldri_Final_2.02.blend`) were **not** found on this box during the session.

**Extra skins were undercounted earlier** (hair / second armatures, not a second character): Rahkasa 1,109 (not 975); Conduit 688 (not 663); Chun-li Summer 684; Jessy 630; Melanie 491; Essi 542; Qhala complete 2,237 (not 1,463).

### Honest leftovers (do not tick these as done)

- Favorites source-fix from originals (Adri hair + two materials; Kiriko bind/meshes/eyes/morphs; Qhala 4096 textures, brow/lash/eye morphs, glow maps) — originals not on this box.
- Full animation sets (walk, sit, lean, dance, lie, interaction) — an idle is not a full set.
- Distant lobby NPCs are still capsules.
- 13 Toybox toys are already in `examples/toys/` as phone GLBs; landing + handling-motion proof + Coke label textures still owed.
- 10 SmutBase environments: 0 on disk, URLs not recovered — do not invent them. Lake is unanswered (character, environment, or place?).
- 221 open video items; 148 need browser / FDown / Jay sending a file.
- Island and lust package pushes wait on Jay’s approval card. 25 `decision-*` items need Jay (belly-poke A vs B, PR #19/#20, ORIGINAL-02, face-tongue Live Link on his iPhone, and the rest — see `docs/MASTER-OWED.md`).
- Unreal Editor itself is blocked (no source build; disk/RAM).
- Kaggle upload of private blends is not approved.

---

## How to use this file

When building a feature, pick the row above for that feature and rebuild the system in our code, using in-repo files first. If a commercial game is named, measure menus, layout, timing, and player feel — then write original Physique Lab code. Never drop their characters, logos, dialogue, art, meshes, or animation files into the repo.

---

## Muse, 2026-11-05 ~08:51 America/Chicago — said vs landed

Muse said they would read this branch’s handoff (measured roster, source-first method, Blender and Unreal lanes), then push every staged package in order: island, lust, the god-mode design, the sent-URLs list, the owed list, and the Grokbot reconciliation, each verified after it lands. Nothing would be merged: PRs #48, #49, and #50 stay open, and the #50 question about patched files stays open.

Muse also said two docs were written and staged: a games-like-this map (later “34 games and 32 tools”) and a four-day work log that lists “32 decisions still open.”

### What is actually on `main` as of this note

Verified by reading `origin/main` (not claimed from chat):

| Commit | What landed | Kind |
|---|---|---|
| `d2700b0` | `docs/island-game-direction.md` — island game direction v0.1 | Docs only, text only |
| `7164796` | `docs/nsfw-games-research/catalog.md` + `catalog.json` — 127-item NSFW games research catalog | Docs only, text only |

Not found on `origin/main` or on `feat/source-first-roster-and-dcc` at the time of this note:

- The 34-game / 32-tool “games like this” systems map Muse described (the Top 5 + forgotten-candidates write-up)
- The four-day work log with “32 decisions still open”
- Lust research package
- God-mode design package (as its own landing)
- Sent-URLs list landing
- A separate “Grokbot reconciliation” package

`docs/MASTER-OWED.md` lists **25** `decision-*` items that need Jay, not 32. Do not silently rename that count. The owed list on this branch is `c39352e` (`docs/MASTER-OWED.md`).

Our PRs were not merged.

### Muse’s Top 5 and forgotten names (recorded here, rebuilt in `docs/games-we-pull-from-2026-11-05.md`)

1. Stanford Generative Agents / AI Town — open-code memory and planning.
2. Stardew Valley — time-keyed schedule tables.
3. Tomodachi Life: Living the Dream — invisible god, pick up/drop, daily digest.
4. GTA 5 — hold-button swap wheel, flying camera, off-screen life.
5. Townsmen VR + Black & White — god hand (grab, throw, tickle, shrink to eye level).

First-person physics grammar: Half-Life: Alyx gravity gloves + Boneworks weight + Garry's Mod physics gun + Blade & Sorcery. Tap / drag / flick / hold.

Forgotten candidates Muse named (unconfirmed which one Jay meant): Second Life, VRChat, inZOI, Black & White, AI Town.

## Living systems land (2026-11-05, America/Chicago)

Jay: keep wiring living-town systems from the locked research map into physics-playground-pwa on `feat/source-first-roster-and-dcc` (PR #50 — do not merge).

User correction (binding): character swap is **not** a GTA hold-button wheel. Build a relaxed glass **people choose-window** (one tap open/close; Focus flies camera; separate Switch embodies). Keep Switch bar.

Landed this pass:
- `data/schedules/living-town-schedules.json` — Stardew-style tables for LIFE_ROSTER (~26), clockScale 48, memoryCap 24.
- `lab/lab-menus-v6-world.js` — schedules + thin memory, people window UI, pick-up/drop/throw/tickle/freeze, shrinkToEyeLevel, away digest, shared pointer grammar, boot controls.
- `lab/menus-v6.test.mjs` — 109 passed / 0 failed (prior suite + living systems).
- `sw.js` — cache bump v57 → v58; schedule JSON in shell list.
- Proof: `/workspace/rt/living-systems/` (SVG frames, HTML dump, proof-state.json, test-output). Full headed lobby screenshot not available on this box; static UI dump used instead.

Not done / next: wire schedule clip names to real animation clips when assets exist; richer digest from more life events; optional fetch of schedules JSON over embedded defaults; do not merge #48/#49/#50; do not overwrite Qhala_complete.glb.

## t25 neural minds + dark spiral (2026-11-05 America/Chicago)
- Stanford Generative Agents memory/retrieve/reflect/plan rebuilt in `lab/lab-living-mind.js` (deterministic scorer, no LLM required).
- PIANO parallel modules pattern from Project Sid / Altera.
- Dark spiral states (withdrawn→broken-down); player optional rescue; never babysit-or-die.
- Landed with UX/town/react/needs on feat/source-first-roster-and-dcc.

## t41u — Muse 20% rebuttal + favorites/phone UAL (2026-11-05 ~11:30 America/Chicago)

Jay asked to finish better than Muse’s “20%” paste using existing source. Status doc: `docs/muse-20pct-vs-repo-truth-2026-11-05.md`.

- Schedules/needs/memory/god/VIEW/toys already in repo — Muse out of date.
- Qhala: `retarget_inject` DEF-bip_* map fix → `examples/qhala/Qhala_ual_phone.glb` (Idle/Dance/Walk, ~3.4 MiB). Featured clip Dance. Complete untouched.
- Pond: `examples/pond/Pond_ual_phone.glb` Idle+Walk.
- Adri hair still MASTER-OWED (complete blend/rar off-box; CF on SmutBase).
- No PR merge; UAL on 23 example GLBs wired via FEATURED list + schedules.

## t42u — Allowed sources + ViewerCamera tighten (2026-11-05 ~11:33 America/Chicago)

Jay: professional work from allowed sources only. Skip SmutBase until desktop traffic routing. No HS2/Koikatsu/VaM/Lyra Content rips.

- `docs/allowed-sources-licenses-2026-11-05.md` — origin+license table (three.js MIT, UAL CC0, Generative Agents design, Funnel/Physics-sandbox Jay-owned, meshopt, etc.).
- `lab/core/viewer-camera.js` tightened: Prisma/WWE/OrbitControls grammar — Shift/MMB/RMB pan, pinch dolly, Shift/Alt+wheel crane/truck, double-click reset, keys 1–4 presets, film labels Crane/Truck/Dolly, softer preset ease.
- SmutBase/Adrii still blocked pending Jay Route-traffic; not attempted this pass.
