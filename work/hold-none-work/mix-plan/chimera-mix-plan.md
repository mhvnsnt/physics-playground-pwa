# Chimera Mix Plan — final mix plan

Plain simple language. Private, consensual, adults-only M-rated sandbox.
Adults only. This plan was NOT pushed to GitHub by the subagent that wrote
it — the parent pushes, and the parent fills in commit IDs afterwards.
Nothing was bought, and no game file, model file, or commercial file was
downloaded for this plan. No live browser, live Editor, live headset, or
live phone test is claimed here unless the test log says so.

## What Chimera is, in one paragraph

Chimera is not a rebuild of any one game. It is Jay's own project that
mixes, in one place: a physics sandbox you poke and throw things in, a
body that reacts with live jiggle and softbody, a character maker with
deep sliders, a studio for posing and saving scenes, a town where people
live a day, a fight system, an open world to walk around in, and — as an
optional extra — VR presence. The phone lab is the test bed; Unreal
(Lyra 5.8) is the full-game lane. Everything below is built on work
already landed, not started over:

- `../audit/` — repo audit, HEAD cac2a132… as given in the task brief.
  154 repos mapped: pull in, pattern only, skipped-files, check first.
- `../lyra/` — Lyra 5.8 Path A plan + skeleton + PWA equivalent menus
  (Layers 0–8, templates first, Lyra Content stays Unreal-only).
- `../hs2-modding/` — HS2/Koikatsu modding rebuilt as original code
  (plugin loader, mod manager, maker, studio, file structure).
- `../chimera/` — Chimera mixing layer (`chimera-lab.js`: worlds combine,
  moveset as data, rival memory, factions, calendar/bonds, needs, creature
  sliders, adult card gate, spring jiggle).
- `../phase1/` — Phase 1 first-run flow: boot → menu → character select
  → tutorial sandbox → first sandbox goal. Phase 1 is NOT called fully
  done until its live-browser sequence passes.
- `../team-lifesim/` — Sims/Tamagotchi life-sim + team/community rules
  (Yarn only, Smart slots, bonds, care, household rules).
- `../tools/` — tools wiring + prototypes (Rapier, MediaPipe map, Yarn
  runner, Smart slots, glTF shrink/validate, IK retarget map).

This plan does not contradict any of those. Where they say "pattern only"
or "still to do", this plan says the same.

## How to read the status words

- **Original code** = Jay's own code, or new original code in this folder
  (`code/`). It can be wired in as it stands.
- **Pattern only** = take the idea, rebuild it in original code. Never
  copy the files. This is the most a commercial title ever gives us.
- **Skipped (files)** = never pull files from that source into Chimera.
  The reason is in the row. A pattern may still be named, but the files
  stay out. Owning a game does not change this: owning a game does not
  transfer ownership of its code, art, or animations, and personal use
  does not make copying them into another project lawful. Rebranding
  them does not change that either. That decline from 2026-11-02 stands.

## Source map — every source in Jay's re-pasted list

### A. Jay's own repos

| Source | Status | Chimera system it feeds | What is NOT pulled |
|---|---|---|---|
| Physics-sandbox-playground- | Original code (own) | Physics sandbox: throw, toss, knock over, stretch; Jolt/Rapier-backed feel; interaction + character rig/pose/runtime shapes | Any file in its `third-party/` without a licence check |
| blend-physics-playground | Original code (scripts only) | Blender jiggle/softbody/ragdoll labs; jiggle-bone setup order; cloth/softbody/rigidbody split | Daz/Quaternius example models without their own licence check |
| physics-playground-pwa (Physique Lab home base) | Original code (own) | Phone lab: touch/tap/orbit/poke, jiggle, softbody, ragdoll, morph, bulge, exertion, GLB import/inspect/rig/save, life-sim clock/needs, video viewer | Model binaries into a public repo (phone GLBs stay local/device-only) |
| Funnel-and-rod-fully-interactive-physics-biomechanics-simulator- | Original code (own, PWA port is the usable form) | Biomechanics lab: soft part as mass-spring to rest pose, firm part as collider with push-out + grip; bulge hook; profile numbers feed Build 8 | Clinical detail in user-facing text; the React original was one locked scene — the sandbox port is what is used |
| scarlett / madelyn work archives | Nothing to pull (from the repos themselves) | Nothing — audit found only method statements at the roots, no models. Do NOT invent a model from a repo name | Any model claimed to come from these repos |
| drive-storage | Original code, check each file | Own GLB models/props (per-file check), animation clip NAMES as a motion menu, voice/audio tools | Three commercial-game-named GLBs (skipped files, patterns only); any FBX clip whose origin/licence is not proven own/Mixamo/CC0 — a filename proves nothing |
| google-drive-repo | Docs only | `docs/NO-DATA-LOSS-RULES.md` — no-data-loss rules for the pipeline | Everything under its CN-Gigaleak area (skipped, leaked material) |

### B. Illusion titles — all pattern only or skipped, never files

| Source | Status | Chimera system it feeds | Skipped / limit |
|---|---|---|---|
| Honey Select 2 (HS2) | Pattern only | Maker sliders + presets; layered skin shader (colour, roughness, subsurface, normal, gloss); spring-chain physics profiles | Game, game files, character cards, textures, animations, code — all skipped |
| Koikatsu (+ Koikatsu Sunshine, same family, separate title row) | Pattern only | Same maker/shader/physics templates, plus face preset + body preset mixed separately, accessories by attach point | Same as HS2: no game files, cards, or code. Sunshine is not merged into Koikatsu blindly — it gets its own pattern row if a difference is ever needed |
| AI-Shoujo | Pattern only | Daily-behaviour pattern for life-sim characters: a schedule, small daily acts, a companion who keeps a routine | Game files, characters, code — skipped. It is a commercial Illusion title like the rest |
| Room Girl / Honey Come (room + life titles) | Pattern only | Home/room life: a home with rooms, a day spent in rooms, needs met in rooms (kitchen, lounge, bedroom) | Game files, rooms, characters, scripts — skipped. Ownership not proven, and it would not change the file rule anyway |
| VR Kanojo / VR Paradise | Pattern only | VR interaction template: point with a ray, grab with grip, teleport or smooth walk (player's choice), comfort toggles, seated mode, stop gesture | Game files, scenes, characters, animations, scripts — skipped. VR here is an optional lab view, never required to play |

### C. The full Illusion modding guide, item by item

| Guide item | Status | What Chimera takes | What Chimera does NOT take |
|---|---|---|---|
| BepInEx (plugin loader) | Pattern → original code | Load plugins from a folder, order them, keep one bad plugin from breaking the app (`code/modding-adapter.js`, built on `hs2-modding/plugin-loader.js`) | BepInEx binaries, any game-specific plugin, binary patching of a game |
| KKAPI / HS2API (shared modding API) | Pattern, partly original code | One small, named hook list so maker, studio, and physics code do not fight (`onCharacterLoad`-style hooks) | KKAPI/HS2API code, a full KKAPI-sized surface (still open — see hs2 gap list) |
| Sideloader (zipmod overlays) | Pattern → original code | Mods as a folder or zip + manifest, overlays only, base files never overwritten, conflict report naming the file and the winner | Sideloader code, any zipmod contents, unpacking a zip on the phone (this version lists zips, it does not unpack them) |
| UncensorSelector | Skipped | Nothing — it is a game-specific demosaic/uncensor plugin for a commercial game | The plugin, its code, its purpose in Chimera. There is no Chimera equivalent: Chimera's own models are built bare-skinned for physics by design, not uncensored from a game |
| ClothingUnlocker | Pattern only | Unlock rules in the maker: locked vs unlocked clothing, cross-combine (any unlocked piece in its own slot, whatever set it came from) | The plugin, any game's locked outfits or unlock code |
| Subtitles | Pattern only | Dialogue display + accessibility captions in Yarn dialogue and studio scenes (line shown, speaker named, choice readable) | Any game's subtitle files or code |
| KKManager (mod manager) | Pattern → original code | Scan the mods folder, list everything, check versions against a user-supplied catalogue, REPORT updates | Downloading, auto-install, repack mirrors. Installing an update is a separate, user-confirmed step from a source Jay approves himself |
| File structure (mods / plugins / chara) | Original code | `mods/` overlays, `plugins/` modules, `chara/` original cards (`physique-lab-card-v1`), `studio/scenes/` scenes — see `hs2-modding/file-structure.md` | HS2/Koikatsu card formats. Chimera cards are original and incompatible by design, both ways |
| IllusionMods GitHub (community hub) | Pattern only | The hub IDEA: versioned packs, docs, load order, conflict reporting — the shape the Chimera mod manager already follows | Any repo file, mod, or pack from the hub without its own per-file licence check; hub membership is not a licence |
| Better Repack hub | Skipped | Nothing | The hub, its builds, its downloads. Repack mirrors are never a source for Chimera |
| HF-Patch (all-in-one patcher) | Skipped (files); pattern only at most | The STARTER PACK idea only: one standard Chimera starter pack so shared cards do not hit "missing mod" errors | The patch, any game file, any repack build. HF-Patch patches a commercial game Jay may or may not own — that is a separate, user-confirmed step for his own owned game only, if he ever asks for it. Ownership is not assumed here |
| Better Repack (full game builds) | Skipped, forbidden by the task | Nothing | Full game builds, downloads, installs. No repack build was downloaded for this plan |
| Discords (community servers) | Skipped (files) | Discussion pattern only: people asking, answering, sharing knowledge | Any Discord-only file, pack, link, or gated content. If it only exists behind a Discord gate, it is not verified and it is not pulled in |

### D. Other sources named in the list

| Source | Status | Chimera system |
|---|---|---|
| Steam games (GTA V, RDR2, Sims 4, Cyberpunk 2077, Watch Dogs Legion, Saints Row, Yakuza Like a Dragon, Fallout 4, Skyrim SE, inZOI) | Patterns only | See the audit Steam section: ragdoll fall feel, needs/mood/house, living city, faction flags, customiser sliders, phone-as-tool, photo/creator mode — all rebuilt as original keys/code. Jay says he owns all 10 (user-stated, not independently verified); an earlier names-only library check found only Skyrim SE in one Steam library, and Jay clarified some are disc-owned. Either way, no game file is pulled |
| Teardown / GRE / gigaleak / ROM repos (from the audit) | Skipped (files), patterns at most | System ideas only (fight frames, wrestling data shapes, Nemesis-style rival memory, calendar/bonds, living city, creature sliders, transfer-map idea) — rebuilt in `chimera-lab.js`. No teardown file, decompiled code, leaked file, or ROM is ever pulled |
| SmutBase / Open3DLab / SFMLab | Per-project licence, hand downloads only | Approved adult models, with the creator's licence recorded per project, private use only, never into a public repo. No scraping, no bulk download (the network's own October 2026 report of a 145.5 GB bulk crawler is exactly what NOT to do) |
| Daz Genesis via Diffeomorphic | Skipped until ownership is proven item by item | Pipeline + shader approach only (import → morphs as shape keys → rig conversion). No Daz file, morph name list, or import is claimed here |

## How the systems mix — not just a list

One Chimera session, in order, shows the mix better than a list does:

1. **Boot → menu → character select (Phase 1).** The wheel (Lyra
   `PL_CharacterWheel`, PWA wheel view) picks a character card
   (`physique-lab-card-v1`, adultsOnly gate). The card carries slider
   numbers, not a model file.
2. **Maker.** Sliders change the body. Build 1 turns those same numbers
   into a physics profile (thicker → softer spring), so the maker and
   the physics lab can never disagree about the body.
3. **Lab.** Tap to poke, drag to orbit, pinch to zoom (phone-first).
   The spring jiggle, softbody, cloth, and ragdoll layers sit on top of
   each other in that order (Lyra Layer 4): static pose first, then
   jiggle, then cloth, then ragdoll, then tap/push response last,
   because it needs the rest stable. A bad profile falls back to a
   safe default instead of breaking the model.
4. **Studio.** The same character, the same skeleton, posed from
   templates (idle, walk, wave, dance, fight moves — keys and parts,
   loops start = end). A scene saves as `physique-lab-scene-v1`.
5. **Town + life-sim.** The character lives a day: clock → schedule →
   needs → Smart slots (a chair knows it can be sat on) → bonds →
   save. Yarn dialogue reports variable changes; the life-sim host
   turns each one into a single need change, once per event, so a
   chat can never push a need past 100 or count a meal twice.
6. **Fight.** Moves are data (startup/active/recovery, damage, ragdoll
   flag). A rival remembers results (rival memory), a faction
   remembers standing (hostile → allied), a group remembers belonging
   (Build 6). A fight, a talk, and a shared meal all feed the same
   town, they are not three separate games.
7. **Open world.** Town, arena, studio, lab, and wilds are worlds in a
   mix (`createMix` / `worldMix`): systems + spots combine, no
   duplicates. Walk from town to wilds without changing games.
8. **VR presence (optional).** The same lab scene, in WebXR on the
   phone or OpenXR on a headset, with comfort rules and a stop button
   that always works. VR is a view onto Chimera, never a requirement
   to play it, and never the only way to do anything.
9. **Capture back in.** Film a movement (MediaPipe pose, or Live Link
   Face for the face), validate it BEFORE retargeting, retarget it
   onto the universal skeleton, save it as a template, play it in the
   studio, use it as a fight move. The chain is a loop, not a line.

The spine that holds the mix together is small, and every system reads
the same shapes: one universal skeleton (21 core bones), one card
format, one scene format, one physics profile shape, one dialogue
shape, one Smart-slot shape. A pose made in the studio works in a
fight because both use the same skeleton. A dialogue line works in
town because both use the same host mapping. That shared spine is the
mix; without it, Chimera would be eight apps in a trench coat.

## Wiring order (kept from Lyra Layers 0–8 + Phase 1)

Layer 0 core frame + templates → Layer 1 character wheel + roster →
Layer 2 lab (models, skins, poses) → Layer 3 animations from templates
→ Layer 4 physics (jiggle, softbody, cloth, ragdoll, interaction) →
Layer 5 world + town (life-sim) → Layer 6 fight → Layer 7 capture +
extras (MediaPipe, video viewer, photo mode) → Layer 8 phone packaging
+ performance (touch set deliberately, body-mesh-only phone path where
the full model is too heavy — said honestly, not hidden). Each layer is
tested on one real model before it rolls out to all. Phase 1's first-run
flow sits on top of Layers 0–2: boot → menu → select → tutorial sandbox
→ first sandbox goal.

## What this plan deliberately does NOT do

- No game file, repack build, ROM, leaked file, teardown file, or
  Discord-gated file, from any source, for any reason, in any lane.
- No model file into a public repo. Ever. Model files stay local /
  device-only, with the creator licence recorded per model.
- No purchase, no sign-in chased, no Steam Guard code chased, no
  Adobe sign-in done here, no Discord join done here.
- No claim that Blender, Unreal Editor, a headset, or a phone test
  happened on this VM. Those are listed as still to do, with the exact
  machine and step each one needs, in `docs/chimera-pullin-10-20.md`.
- No non-consensual material, no minors, no graphic violent or
  clinically explicit detail — out of scope for the whole project.
