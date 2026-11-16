# Games and systems we pull from — 2026-11-05

What each reference fills, so we rebuild systems instead of hand-tooling them. Patterns, layouts, timings, and publicly documented designs only. No commercial game files, code, art, meshes, animations, cards, or logos are copied into this repo.

Honey Select 2 is the deepest character maker and scene-posing reference on the list. That is all it fills. Fun, physics, first-person, living schedules, and a god hand come from the rows below.

Related files: `docs/conversation-and-reference-log-2026-11-05.md`, `docs/MASTER-OWED.md`, `docs/game-start-flows.md`, `docs/live-menu-research.md`, `docs/STUDIO-STACK.md`, `docs/island-game-direction.md` (landed on `main` 2026-11-05 as `d2700b0`), `docs/nsfw-games-research/catalog.md` (127 items, landed on `main` as `7164796`).

---

## Living systems wiring status (2026-11-05)

Source-first pass on `feat/source-first-roster-and-dcc` (PR #50 — do not merge). Real wiring in `lab/lab-menus-v6-world.js` + `data/schedules/living-town-schedules.json`. Proof: `/workspace/rt/living-systems/`.

| Source | What we pull | Status | Notes |
|--------|--------------|--------|-------|
| Stardew Valley | Time-keyed schedule tables (startMin → place → activity → clip) | **Wired** | Accelerated clock (`clockScale` 48). `applyScheduleSlot` / `advanceAllSchedules` / `nextScheduleAction`. Thin memory `{t,place,activity}` capped at 24. No LLM. |
| (UI grammar) | Character choose UI | **Wired** | Relaxed glass **people choose-window** (blur 16 / saturate 160 / rgba(10,16,28,0.55) / radius 20 / 48px targets). One tap open, tap again / outside / Esc close. **Not** a GTA hold-button wheel. Focus = camera tween only; separate “Switch to them” embodies. Keeps existing Switch bar. |
| Tomodachi Life | Pick-up / drop / throw + “while you were away” digest | **Wired** | God-mode `pickUpPerson` / `dropPerson` / `throwPerson`. Digest from thin memory (`getAwayDigest`). |
| Townsmen VR / Black & White | God hand + shrink-to-eye-level | **Wired** | Grab / drop / throw / tickle (poke reuse) / freeze pose. `shrinkToEyeLevel` → firstPerson same world, no reload. |
| Shared touch grammar | Tap / drag / flick / hold on existing Jolt/Verlet/poke | **Wired** | Pointer path on canvas; no new physics engine. Hold ~450ms freezes; flick uses lastDelta from grabOrigin. |
| Generative Agents | Thin memory only | **Wired (thin)** | Append `{t,place,activity}`; next-action = next schedule row. No LLM; no AI Town wholesale. |
| Honey Select | Maker / posing only | Unchanged | Not a living-town runtime source. |

## Top 5 to pull from (agreed this session)

These are the highest-leverage systems for a living town you watch as a god, then drop into.

| # | Source | What it fills | How we rebuild it here | Licence / honesty |
|---|---|---|---|---|
| 1 | Stanford Generative Agents / a16z AI Town | Memory and planning so people live real lives instead of looping one idle clip | Schedule + memory + next-action planner (Beehave / LimboAI can drive the tree). The living lobby already cycles real clips; this is the layer *above* the clip | Open code on the list. MIT-family AI Town / published Generative Agents paper. Pull the design, vendor only what the licence allows |
| 2 | Stardew Valley | Schedule tables — a small time-keyed table per person | `time → place → activity → clip` per character. Most directly buildable schedule system | Closed commercial game. Pattern only: data tables, never their characters or dialogue |
| 3 | Tomodachi Life / Living the Dream | Invisible god. Pick someone up and put them down. A daily news digest of what they did while you were away | Default camera is already Invisible God. Still owed: pick-up/drop, and a “while you were away” digest | Closed commercial. Pattern only |
| 4 | Grand Theft Auto V | The swap: relaxed glass people choose-window, camera flies to the other person, people off-screen keep living | Live World v6 already has an in-world Switch bar. Still owed: hold-to-open wheel, fly-across-map camera, true off-screen life (schedules + AI Town), not a paused NPC | Closed commercial. Pattern only |
| 5 | Townsmen VR + Black & White | The touch-god hand: grab, throw, tickle, shrink down to eye level — the bridge from god mode to first person | God-hand gestures on the same touch grammar as first-person grab (below). Shrink-to-eye-level is how Invisible God becomes VE / first-person without a loading screen | Closed commercial. Pattern only |

---

## First-person and physics — one touch grammar, four sources

No single game has the whole thing. Rebuild one grammar from four:

| Source | What we take |
|---|---|
| Half-Life: Alyx | Gravity gloves — flick to pull something to your hand |
| Boneworks / Bonelab | Full-body weight; objects have mass |
| Garry's Mod | Physics gun — hold to freeze and pose |
| Blade & Sorcery | Hands-on melee/grab in first person |

**Our grammar (rebuild in Jolt + XPBD + the existing poke/jiggle path):** tap to touch, drag to grab, flick to throw or pull-to-hand, hold to freeze and pose.

VR Kanojo and VR Paradise stay the VE closeness / look-at references. House Party stays the walk-up-and-interact adult-social reference. Virt-A-Mate stays a systems study only — never their scenes or code.

---

## The ones you were probably forgetting

Your spoken design already named Sims, Tomodachi, Honey Select, GTA-style swap, and VE / first-person. Your pasted roster already had Stardew, Persona, Fortnite, Genshin, Tekken 8, Street Fighter 6, House Party, Skyrim, and the AI Town / Generative Agents *tools*. These five are the usual missing names — none of them were confirmed as “the one” in chat:

| Candidate | Why it might be the missing piece | Already in your lists? |
|---|---|---|
| Black & White | God hand: pick up a person, throw, play, then shrink to their eye level | No |
| Townsmen VR | Touch-god in VR; same family as the hand above | No |
| Second Life | Persistent living world of people you can visit and embody | No |
| inZOI | Modern Unreal life-sim with face and body mocap — closest “new Sims” built like our Unreal lane | Named in our session log; not on the pasted roster |
| Stanford Generative Agents / AI Town | Open-code lives with memory, not just an idle loop | Yes, as tools |
| VRChat | Social VE, VRM, Perfect Sync face | Yes, as VRM / Perfect Sync tools |
| Garry's Mod | Physics gun (freeze and pose) | No |

The one that most completes the design you described — watch as a god, grab someone, then drop to their eyes — is **Black & White + Townsmen VR**. The one that stops the lobby from being “a new idle every few seconds” and makes it feel like a town is **AI Town + Stardew schedules**. Second Life is the persistent-world cousin; inZOI and VRChat overlap Unreal + mocap + social VE you already pointed at.

---

## Full roster you asked us to keep (research lists)

Base: Honey Select 2, Koikatsu Party, VR Kanojo, VR Paradise, Lyra (UE-Only Content never copied into the PWA).

Games: The Witcher 3: Wild Hunt; The Witcher 2: Assassins of Kings; Kingdom Come: Deliverance; Succubus; Mass Effect Legendary Edition; Catherine; BLUE REFLECTION: Second Light; Lust from Beyond; Eternum; Sugar Service; !Omega Factorial Omega: My Dystopian Robot Girlfriend; Harem Hotel; Once in a Lifetime; Lust Harem; Castaway Harem (v0.1 Demo); Summertime Saga; Breeders of the Nephilim; Mirror; HuniePop; HuniePop 2: Double Date; Fear & Hunger 2: Termina; FreshWomen - Season 1; Summer Clover; With Your Coworker; Isekai: Waifu; Love and Sex: Second Base; NSFW Solitaire 69; Sexy Airlines EVO; Lustflame Bonsai; House Party; Skyrim Special Edition; Fortnite; Street Fighter 6; Ghost of Tsushima; Genshin Impact; The Sims 4; Tekken 8; WWE (wrestling games); The Last of Us Part II; Stardew Valley; Persona 5; Tomodachi Life: Living the Dream; HoneySelect2Libido DX; Monster Girl Island: Prologue.

Plus, from this session’s design (not all were on that paste): GTA 5, Cyberpunk 2077, Animal Crossing, Yakuza / Like a Dragon, Half-Life: Alyx, Boneworks / Bonelab, Blade & Sorcery, Garry's Mod, Black & White, Townsmen VR, Second Life, inZOI, VRChat, Fortnite lobby, Genshin character screen.

Tools: Ren'Py, Godot Engine, Jolt Physics, Three.js, OPL2 (Polygon Love 2 replacement), Blender 5.2 LTS, MediaPipe Tasks, ffmpeg, yt-dlp, OpenCV, CMU Motion Capture Database, Kaggle (free GPU — do not upload private blends until Jay approves), mdown (own build), SmutBase (one-file official download, licence recorded), Vercel, GitHub, Wiggle Bones 1.1.2, meshopt / glTF-Transform, Unreal Engine, MPFB, Daz Studio, Diffeomorphic, GNM Studio / FaceCap, MetaHuman, FLAME, VRM / VRChat Perfect Sync, Apple ARKit 52, Live Link Face, Rokoko, Quaternius, Mixamo, Draco, gltfpack, PySceneDetect, KTX2 / Basis Universal, XPBD, SheepIt, AnatomyTOOL, qwenGPU, Google Colab, FDown (fdown.vn), Sketchfab, Aura AI, Prisma 3D, Cobalt, gallery-dl, Playwright, Steam, itch.io, Beehave, LimboAI, Stanford Generative Agents, a16z AI Town, Dialogue Manager, Dialogic 2, Yarn Spinner, Ink, Node.js test runner, Web Audio API, Twine, Piper TTS, Kokoro-82M, Chatterbox, eSpeak NG, Howler.js, gettext.

Lists (discovery only, never scrape past an age gate): LEWDzone.com, fap-nation.com, Steam Adult Only Games curator, The Porn Dude - Best Porn Games 2026, SteamDB Adult Only charts, Steam250 Adult Games Ranking, GG.deals NSFW PS4/PS5 list, G2A, Freesound.org, Pixabay Sound, OpenGameArt, Mixkit, Sonniss GDC bundles.

The 127-item catalog on `main` (`docs/nsfw-games-research/catalog.md`) is the longer research sheet for those titles. This file is the *systems map*: which game fills which hole in *this* game.

---

## Already wired vs still a pattern

| System | State as of 2026-11-05 |
|---|---|
| Invisible God default, left glass rail, 15–30 s real-GLB life cycle | Wired — PR #50 `7d48d2c` |
| In-world body swap (Switch bar) + people choose-window | Wired — Live World v6. Relaxed glass people window (NOT hold-button wheel). Focus = camera fly; Switch = embody. |
| Maker sliders + Adult Studio | Wired — PR #48; GNM+MPFB as a real creator pipeline still a documented path |
| Jolt / Verlet jiggle / XPBD | Wired (living pass) — poke/jiggle + god-hand grab/drop/throw/tickle/freeze on existing path; no new physics engine. Gravity-glove polish still optional. |
| Stardew-style per-model schedule tables | Not wired |
| AI Town memory/planning | Wired (our rebuild) — lab-living-mind.js + v6 ensureMind |
| Tomodachi pick-up/drop + daily digest | Not wired |
| Black & White / Townsmen god hand | Not wired |

## UX + town + reactions + needs (landed 2026-11-05 America/Chicago)

| System | Source pattern (rebuild, never copy) | Wired |
| People left-rail portrait cards | Fortnite/Genshin/Sims/Tomodachi/Persona UI density | Yes — `lab-menus-v6-world.js` |
| Full-town lots + homes | Minecraft/Sims/GTA scale; Skyrim packages | Yes — WORLD_LOTS / TOWN / PERSON_HOMES |
| Personalities + friendships | Sims traits + Bethesda disposition + RDR2 bonds | Yes — PERSON_TRAITS / relatePair / stageFor |
| Living reactions | House Party walk-up; HS2/Koikatsu prefs; HuniePop meters | Yes — interactWith / PERSON_PREFS / REACTION_IDS |
| Consent + Stop on adult beats | Existing v4-life | Yes — adultSetConsent / adultStop on top |
| Parallel needs (no death) | Tomodachi/AC/Bethesda/GTA ambient; player optional | Yes — tickNeedsAutonomy / playerNeedAction |
| Neural minds + dark spiral | Stanford Generative Agents + Project Sid PIANO (patterns) | Yes — lab-living-mind.js / ensureMind |

## Muse paste additions (t41u, patterns only — no file copies)

Extra games/tools named for **pattern research** (mechanics/UX/code patterns only; no Honey Select 2 / Koikatsu / VaM / paid-game asset rips):

**Games (additions):** The Witcher 2, Kingdom Come: Deliverance, Succubus, Mass Effect Legendary Edition, Catherine, BLUE REFLECTION: Second Light, Lust from Beyond, Eternum, Sugar Service, Omega Factorial Omega, Harem Hotel, Once in a Lifetime, Lust Harem, Castaway Harem, Summertime Saga, Breeders of the Nephilim, Mirror, HuniePop / HuniePop 2, Fear & Hunger 2: Termina, FreshWomen, Summer Clover, With Your Coworker, Isekai Waifu / Love and Sex: Second Base, NSFW Solitaire 69, Sexy Airlines EVO, Lustflame Bonsai, House Party, Fortnite, Street Fighter 6, Ghost of Tsushima, Genshin Impact, The Sims 4, Tekken 8, WWE wrestling viewers, The Last of Us Part II, Stardew Valley, Persona 5, Tomodachi Life, HoneySelect2Libido DX (pattern only), Monster Girl Island: Prologue.

**Tools (additions):** Ren'Py, Godot, Jolt Physics, OPL2, MediaPipe Tasks, yt-dlp, OpenCV, CMU MoCap, Kaggle GPU, mdown, SmutBase, Vercel, Wiggle Bones 1.1.2, meshopt/glTF-Transform, Unreal, MPFB, Daz + Diffeomorphic, GNM Studio / FaceCap, MetaHuman, FLAME, VRM Perfect Sync, ARKit 52, Live Link Face, Rokoko, Quaternius, Mixamo, Draco, gltfpack, PySceneDetect, KTX2/Basis, XPBD, SheepIt, AnatomyTOOL, qwenGPU, Colab, FDown, Sketchfab, Aura AI, Prisma 3D, Cobalt, gallery-dl, Playwright, Steam, itch.io, Beehave, LimboAI, Stanford Generative Agents, a16z AI Town, Dialogue Manager / Dialogic 2 / Yarn Spinner / Ink / Twine, Piper TTS / Kokoro-82M / Chatterbox / eSpeak NG, Howler.js, gettext.

**Lists (discovery only):** LEWDzone, fap-nation, Steam Adult curator/charts, The Porn Dude 2026, SteamDB/Steam250 adult, GG.deals NSFW, G2A, Freesound, Pixabay Sound, OpenGameArt, Mixkit, Sonniss GDC.

