# PULL-100% INVENTORY — Lane G, 2026-11-22

Owner order (2026-11-16 ~09:30 EST, voice call): "GET all of it — everything
named in the taxonomy. MetaHuman, DAZ Studio, Character Creator, VRoid,
MakeHuman, FACS, blendshapes, Audio2Face, all of it — go get the actual SOURCE
CODE and FILES wherever they are and wire them up. SexLab, LoversLab — pull
100%. ALL modding frameworks, completely. ALL top sextech, 100%."

This file is the per-item inventory for that order. It does NOT re-survey
what `REALISM-STACK.md` §§1–9 already verified on 2026-11-16 — it classifies
each named item against the repo as it stands on main (2026-11-22) and records
what this lane pulled, what is already in, and what is honestly not pulled
and why. Licence never gates pulling (LICENCE-NOT-A-GATE); it is logged
honestly next to the item. Closed/paid items are NOT brought as a purchase
list — their path is clean-room study of public docs/behavior + building OUR
OWN version in original code, logged as the follow-up.

Status key: `already-in` (in the repo on main) · `pulled-this-lane` ·
`open-unpulled` (public source exists; not pulled — reason given) ·
`closed` (no public source; free or paid binary only) · `gated` (public
source exists but access needs an account/link the agent does not have) ·
`study-only` (source visible but licence forbids vendoring).

## A. Character creators / digital humans

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| MetaHuman (Creator + Animator) | closed | https://www.metahuman.com/ | Epic / UE EULA (free with UE) | — (not in repo) | Photoreal head spec; UE-only, port is the work, not a pull |
| MetaHuman DNA Calibration Library | gated | https://github.com/EpicGames/MetaHuman-DNA-Calibration | Custom Epic licence (source included) | — | DNA (.dna) read/edit: joints, meshes, blendshapes, LODs — the MetaHuman→our-rig bridge. OWED: Epic-linked GitHub access; this lane got HTTP 403 (Epic org forbids fine-grained PATs with lifetime >366 days). Parent/owner action to fix token or link account. |
| DAZ Studio | closed (free binary) | https://www.daz3d.com/daz_studio | Proprietary, free download; content under DAZ EULA | — | Genesis figures/morphs; the bridge is import_daz (below) |
| Diffeomorphic import_daz | open-unpulled | https://github.com/Diffeomorphic/import_daz | NOASSERTION via API; independent probe reads blender_manifest.toml as GPL-2.0-or-later | — (surveyed REALISM-STACK §6 #1) | .duf/.dsf → Blender shape keys + actions, no Daz Studio needed. Follow-up: dedicated pull lane P2 (repo ~9 MB, file count not measured this lane). |
| Character Creator (CC4/CC5) | closed (paid) | https://www.reallusion.com/character-creator/ | Proprietary; CC5 $299 Standard / $479 Deluxe (2026-11-22 check) | — | Photo→rigged character (Headshot 2 / AccuFACE). Clean-room follow-up: photo→rig pipeline study, build our own. |
| VRoid Studio | closed (free binary) | https://vroid.com/en/studio | Proprietary, free; models you create are yours incl. commercial | — | Anime-style characters; export is VRM only. Open side is VRM (below). |
| VRM format + UniVRM | open-unpulled | https://github.com/vrm-c/UniVRM | MIT (UniVRM) | — | VRM load/export in Unity; the VRM interchange for VRoid→VRChat→us. Follow-up: dedicated pull lane (UniVRM ~95 MB). |
| three-vrm (VRM loader for three.js) | open-unpulled | https://github.com/pixiv/three-vrm | MIT | — | VRM directly in the PWA's three.js stack. Follow-up: dedicated pull lane (~127 MB). |
| MakeHuman / MPFB2 | already-in (assets) | https://github.com/makehumancommunity/mpfb2 | Assets CC0 1.0; add-on code GPL-3.0+ (code deliberately OUT OF SCOPE per docs/build-a-bitch/MPFB2-LICENCE-LOG.md — offline Blender tool, not shipped) | Assets pulled per-asset; log at docs/build-a-bitch/MPFB2-LICENCE-LOG.md | Parametric human base + macro/detail targets incl. faceunits01 ARKit expression targets. |

## B. Face / FACS / speech-to-face

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| FACS (Ekman system) | closed (manual) + open implementations | https://www.paulekman.com/ (manual, paid — price not verified, do not quote) | Manual is paid/proprietary | Implementations surveyed in REALISM-STACK §2 | AU definitions. Open implementations: OpenFace (AU extractor, licence NOASSERTION), AUBlendNet (MIT code; weights Baidu-only, unverified), AU_BS_model (no licence shown). No single pullable FACS source exists. |
| Audio2Face-3D SDK | open-unpulled | https://github.com/NVIDIA/Audio2Face-3D-SDK | SDK MIT; training Apache-2.0; models NVIDIA Open Model Licence | — (surveyed §2 #3 / §5 #8) | Speech → 52 ARKit blendshapes + jaw/tongue/eyes, faster than real time. 436 tree entries — dedicated pull lane. Needs HF account + licence accept + CUDA 12.8 / TensorRT; T4 unproven. |
| OpenFaceFX | open-unpulled | https://github.com/OpenFaceFX/OpenFaceFX | MIT | — (surveyed §2 #1) | Audio+transcript → visemes → ARKit tracks; glTF/VRM/Live2D export; the face interchange HUB. 287 tree entries — dedicated pull lane. |
| three-mediapipe-rig | open-unpulled | https://github.com/bandinopla/three-mediapipe-rig | NOT VERIFIED via API (REALISM-STACK §2 #2 says MIT — read the LICENSE file before pulling) | — (vendor/mediapipe/ holds the MediaPipe runtime only: face_landmarker.task + vision bundle) | Live webcam → 52 ARKit blendshapes → morphs in three.js; RigRecorder → GLB export. 135 tree entries — dedicated pull lane after licence read. |

## C. Adult-specific systems

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| SexLab (framework) | gated | https://www.loverslab.com/ (framework distribution) | Framework licence NOT verified on fetched pages (REALISM-STACK §6 #4) | — | Skyrim adult animation framework. Packs need LoversLab account + per-author permission. |
| SexLab P+ Scene Builder | open-unpulled | https://github.com/SLP-Community/SexLab-Scene-Builder | Apache-2.0 | — (surveyed §6 #4) | Authors .slsb.json scene packs; SLSB/SLAL/FNIS export. The two-actor scene registry model for our scene format. 116 tree entries — dedicated pull lane. |
| LoversLab | closed | https://www.loverslab.com/ | Site terms; account + per-author permission | — | Mod distribution; no public source to pull. |
| WickedWhims | study-only | https://github.com/TURBODRIVER/WickedWhims (assets: Animations, CAS Parts, String Tables, Translations, Video) · https://www.wickedwhimsmod.com/ | NO licence file (all rights reserved by default); mod free, early-access via Patreon | — (not in repo) | Sims 4 adult framework + animation API. Do NOT vendor (no licence). Clean-room: study its animation API / attraction / pregnancy systems from public docs and build our own. |
| OStim (+ OSA) | open-unpulled | https://gitgud.io/orochi/mods/skyrim/OStim | GPL-3.0-or-later | — (surveyed; earlier lane hit 429 on fetch) | Skyrim adult animation framework; Papyrus API (OsexIntegrationMain). GitLab-hosted — dedicated archive lane (gh API does not cover GitLab). |
| VaM Timeline (AcidBubbles) | open-unpulled | https://github.com/acidbubbles/vam-timeline | GPL-3.0 | — (surveyed §6 #2) | .vap JSON keyframe format — the only open parseable adult animation system. Dedicated pull lane. |
| Koikatsu / Honey Select 2 tooling (HSPlugins, AnimationLoader, KK-HF_Patch) | open-unpulled | https://github.com/IllusionMods/HSPlugins (MIT) · https://github.com/IllusionMods/AnimationLoader (GPL-3.0) · https://github.com/ManlyMarco/KK-HF_Patch (GPL-3.0) | As listed | — (surveyed §6 #3) | Largest open Unity adult-animation tooling; in-Studio Timeline + custom animation loader. Game itself is a paid purchase; clips need skeleton retarget (Illusion rig ≠ Genesis/Mixamo). |
| MagicaCloth | closed (paid Unity asset) | https://magicasoft.jp/en/system-overview-2/ | Proprietary; price not verified on fetched page | — (surveyed §6 #5) | BoneSpring soft-body reference. Concept port only: re-implement spring params in three.js. |
| VaM Naturalis + BodyLanguage | gated | https://everlastervr.github.io/docs/naturalis/v1_3/ · https://github.com/cheesywheesy/BodyLanguage/wiki/ | NOT verified on fetched pages | — (surveyed §6 #6) | Soft-physics sliders + reaction state machine. Parameter study only (needs paid VaM base + Hub). |
| Captain Hardcore | closed (commercial) | https://antizerogames.itch.io/captain-hardcore-demo | Proprietary; full version Patreon/Steam $39.99 (2026-11-16) | — (surveyed §6 #7) | Free demo is reference/study only. Confirms Genesis 8 as the shared interchange generation. |

## D. Modding frameworks

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| BepInEx | open-unpulled | https://github.com/BepInEx/BepInEx | LGPL-2.1 | — | Unity mod loader (plugin framework). 216 tree entries — dedicated pull lane. |
| MelonLoader | open-unpulled | https://github.com/LavaGang/MelonLoader | Apache-2.0 | — | Unity mod loader. ~558 MB repo — dedicated pull lane. |
| BodySlide + Outfit Studio | open-unpulled | https://github.com/ousnius/BodySlide-and-Outfit-Studio | GPL-3.0 | — | Slider-based body/outfit fitting + mesh conversion for Bethesda games — the body-shape fitting model for our fitter. 1,547 tree entries — dedicated pull lane. |
| SKSE (Skyrim Script Extender) | study-only | https://github.com/ianpatt/skse64 · https://skse.silverlock.org/ | NOASSERTION; licence forbids redistribution and publishing own builds (Nexus FAQ + project terms) | — | Script extender pattern (runtime injection + plugin ABI + Papyrus surface). Do NOT vendor. Pullable alternative: CommonLibSSE-NG (MIT, reverse-engineered Skyrim library). |
| Nemesis (Project New Reign) | open-unpulled | https://github.com/ShikyoKira/Project-New-Reign---Nemesis-Main | GPL-3.0 | — | Behavior/animation patcher (FNIS successor). ARCHIVED — being rewritten from scratch; no release since Jan 2025. ~282 MB — dedicated pull lane, and note the community has moved to Pandora Behaviour Engine. |
| REDmod (Cyberpunk 2077) | closed (free DLC) | https://www.cyberpunk.net/en/modding (official tooling) · Steam DLC 2060310 | Proprietary; free DLC on Steam/GOG/Epic | — | Official mod framework (archives, tweaks, sounds, animations, scripts). No public source. Clean-room: study its mod format/docs. NOTE: Cyberpunk 2077 is a game — any game-teardown pull under this item must check archive.org FIRST (live, files inspected); this lane pulled no game files. |
| CET (Cyber Engine Tweaks) | open-unpulled | https://github.com/yamashi/CyberEngineTweaks | GPL-3.0 | — | Lua scripting + console + overlay for REDengine. ~100 MB — dedicated pull lane. |
| BG3 Script Extender (Norbyte) | study-only | https://github.com/Norbyte/bg3se | Commons Clause v1.0 (no-sell) on top of the base licence — source visible, NOT open source | — | Lua scripting + LSLib/.pak tooling for BG3. Do NOT vendor without a licence read by a follow-up lane. |
| VRChat SDK | closed (free) | https://vrchat.com/ (via VRChat Creator Companion) | Proprietary; free download | — | Avatar/world upload pipeline. Open side is VRM/UniVRM (above). |

## E. AI behavior / voice

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| Inworld AI | closed (cloud) | https://inworld.ai/pricing | Proprietary; pay-as-you-go voice | — (surveyed §5 #14) | Pivoted 2025 from NPC Character Engine to voice-AI infra (TTS/STT/LLM router). Voice pipe ONLY, with our brain (#1 smallville-agents) deciding. Do NOT brief as NPC behavior engine — that product is gone. |
| Convai | closed (cloud) | https://convai.com/ | Proprietary; free tier 100 interactions/mo, 1 concurrent session (prototype-only) | — (surveyed §5 #9) | Hosted NPC dialogue + NeuroSync 60fps lip-sync; only verified three.js path (convai-web-sdk). Prototype tier only — not shippable at scale on free. |
| smallville-agents (brain, local LLM) | open-unpulled | https://github.com/andres-villavicencio-dev/smallville-agents | Licence NOT verified via API (null) | — (surveyed §5 #1, TOP PICK for the brain) | Stanford generative-agents loop on local small models via Ollama; no OpenAI key. ~222 MB, licence unverified — verify licence, then dedicated pull lane. |

## F. Teledildonics / haptics

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| Lovense (SDKs + APIs) | open-unpulled (licence) | https://github.com/lovense (Windows/Android/iOS SDKs, Cam-Solutions, lovense-developer docs) · https://developer.lovense.com/ | NOASSERTION on the repos checked — no licence file found; use under Lovense developer terms | — | Toy control: LAN Game Mode API, Server/Socket API, Cam Kit. Needs developer token from the Lovense dashboard (OWED if wired — owner/dev-account action). Do NOT vendor SDK code until its licence is read. |
| Kiiroo (FeelConnect) | gated | https://www.kiiroo.com/ (FeelConnect API; in Buttplug index) | Proprietary API | — | Toy control via FeelConnect; no public SDK repo found 2026-11-22. Open path is Buttplug (below). |
| Buttplug.io (open haptics standard) | open-unpulled | https://github.com/buttplugio/buttplug | BSD-3-Clause (LICENSE text read 2026-11-22; API reports NOASSERTION) | — | The open standard aggregating Lovense, Kiiroo, Handy, Vorze etc. — one local, no-cloud control layer. 908 tree entries — dedicated pull lane. |

## G. NSFW AI image / video + creator economy

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| NSFW AI image/video (category) | open-unpulled (category) | No single upstream. Open stack: ComfyUI + SDXL / Flux base models + ControlNet + Wan 2.1/2.2 image-to-video | Varies per model (verify per pinned version) | — | AI influencer / adult-content production pipeline. Dedicated lane to pin exact versions + licences. Closed alternative noted, not pulled: Grok Spicy Mode (xAI, paid subscription). |
| Patreon | closed (platform) / public API | https://docs.patreon.com/ (API v2, OAuth) · https://github.com/patreon/patreon-php | API terms; official libs open source | — | Creator payouts + gated content. Integration path is the public OAuth API, not a source pull. OWED if wired: creator account + client registration (owner sign-in). |
| SubscribeStar | closed | https://www.subscribestar.com/ | Proprietary; no public API found (2026-11-22 search) | — | Creator payouts. No integration path without owner account work. |
| OnlyFans | closed | https://onlyfans.com/ | Proprietary; no public API found (2026-11-22 search) | — | Creator payouts. No integration path without owner account work. |

## H. Pulled whole by this lane (2026-11-22)

| Item | Status | Upstream URL | Licence | Location in repo | What it unblocks |
|---|---|---|---|---|---|
| WebGL-Fluid-Simulation (Pavel Dobryakov) | pulled-this-lane | https://github.com/PavelDoGreat/WebGL-Fluid-Simulation @ a2d292931f19d9b3b9f564e23e6c32729d2121c3 | MIT | vendor/webgl-fluid-simulation/ (13 files; .DS_Store excluded as OS metadata, logged) | The ONLY true real-time in-browser fluid layer (GPU Navier-Stokes, pointer splats). Live 2D fluid layer for the fluids stack (REALISM-STACK §3 #3). |
| Motion-Matching (+ Learned Motion Matching, orangeduck) | pulled-this-lane (code + resources except four regenerable prebuilt data files) | https://github.com/orangeduck/Motion-Matching @ 57b7250e0d34a4e456a34d47e24c2f05fdcc711e | MIT | tools/motion-matching/ (33 files) | Industry-standard locomotion: characters that move like people instead of looping. Excluded: resources/database.bin (64 MB), resources/features.bin (5.7 MB), resources/latent.bin (6.8 MB), resources/projector.bin (3.3 MB) — prebuilt learned-model/data artifacts, regenerable via the pulled resources/train_*.py + generate_database.py from LAFAN1 data already in content/animations/lafan1/; the Git Data API blob POST resets twice each for payloads above ~1.3 MB through this egress (stepper.bin, 1.29 MB, landed on serial retry). A large-file lane (release/git-lfs) can add the prebuilt files later. |

## I. Already in the repo before this lane (do not re-pull)

| Item | Location in repo |
|---|---|
| three.js r147 + loaders + fflate + meshopt decoder | vendor/three/ (SOURCES.md) |
| Jolt physics (WASM) | vendor/jolt/ |
| Rapier physics | vendor/rapier/ |
| MediaPipe Face Landmarker runtime | vendor/mediapipe/ (face_landmarker.task + vision bundle) |
| matter-js, hammer.js, lil-gui, marked, three-mesh-bvh, zzfx | vendor/ |
| MoMask text-to-motion scripts | tools/mocap/ (momask_first_run.py, text_to_clip.py, video_to_clip.py) |
| LAFAN1 clips (retargeted, Kiriko) + MoMask clips | content/animations/lafan1/ , content/animations/momask/ |
| MPFB2 CC0 assets (per-asset pull) | per MPFB2-LICENCE-LOG.md |
| Real rooms (5 of 6 film rooms as GLBs) | docs/build-a-bitch/realism-stack/rooms/ |

## J. Owed / needs the owner (exact questions)

1. **MetaHuman DNA Calibration access** — the Epic GitHub repo 403s our token (Epic org forbids fine-grained PATs with lifetime >366 days). Fix the token lifetime, or link the Epic account to GitHub — whose Epic account / who does the linking?
2. **Lovense developer token** — wiring toy control needs a developer token from the Lovense dashboard. Create under whose account?
3. **Patreon API client** — wiring payouts/gated content needs a Patreon creator account + registered OAuth client. Whose creator account?
4. **Character Creator ($299) / paid tools** — NOT purchased and NOT in any purchase list per the paid-tool law; the path is clean-room study + build our own. Owner call only if he wants the paid tool itself bought.
5. **Dedicated pull lanes** — the open-but-unpulled items above (OpenFaceFX 287 files, SexLab Scene Builder 116, BepInEx 216, BodySlide 1,547, Audio2Face-3D-SDK 436, three-mediapipe-rig 135, UniVRM/three-vrm, CET, MelonLoader, Nemesis, Buttplug 908, OStim via GitLab, import_daz) each need a pull lane with a subtree/release route — per-file Git Data API is the wrong tool at that size. No owner decision needed; coordinator to schedule.

## K. Belongs to other chats (logged, not poached)

- **Western Heart / game lanes**: REDmod, CET, BG3 Script Extender, VRChat SDK as game-modding frameworks are also Western Heart material — this inventory covers them for PP/BAB only; any Western Heart use is those lanes' call.
- **Dream Girl / Cape Jones / Pokemon Arena / Bannon**: nothing in this inventory was pulled for those projects; the two pulls (fluid sim, motion matching) land in PP only.
- **PRs not touched**: #246 / #290 / #293 (owner merge call), #241, open PRs #41–50 and #20 — none touched by this lane.

---
*Lane G, PULL-WORKING-COMPLETE program, 2026-11-22. Upstream HEAD SHAs verified
via gh api on 2026-11-22. Licence verdicts are as returned by the GitHub API
or read from the file itself on that date; "NOT VERIFIED" means exactly that.*
