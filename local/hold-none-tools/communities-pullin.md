# Communities pull-in — Physique Lab

Plain simple language. Private, adults-only, consensual Physique Lab.
Nothing here was pushed to GitHub by this job — the parent pushes.

## Method (so no one over-claims this)

- Public web search + search-result text only. No live browser, no sign-in,
  no account, no download of any game file, model file, or clip in this job.
- "Pulled" below means: original Physique Lab code in this folder that uses
  the community's PATTERN. It never means "their files are in here".
- "Pattern only" means: the idea is written down for a later clean rebuild.
- "Skipped" means: do not pull, with the reason stated.
- For every model or clip from any community: read its licence page at
  download time, download by hand one by one, keep it private, and never
  put model files into a public repo. No bulk scraping — the Open3DLab
  network's own report of a bulk crawler taking 145.5 GB in October 2026
  (ignoring robots.txt and creator licences) is exactly what NOT to do.

## 1. HS2 / Koikatsu modding — BUILT ON, not duplicated

Status: **Built on the existing local rebuild. Do NOT duplicate it.**
The local rebuild lives in `../hs2-modding/` and is NOT copied into this
folder. This job only adds an adapter test proving the two systems work
together (see `yarn-smart-mediapipe.test.js`, "hs2 build-on" test).

| Piece | Pattern taken | What exists locally | Physique Lab use |
|---|---|---|---|
| BepInEx (plugin loader) | Load plugins from a folder, order them, keep one bad plugin from breaking the app | `../hs2-modding/plugin-loader.js` (register, loadAfter order, enable/disable, safe failure) | Same loader shape for Physique Lab packs; a failing pack logs an error and the app keeps running |
| KKAPI (modding API) | One shared API that plugins build on, so they don't fight each other | Same loader + maker/studio modules as the shared base | Physique Lab's own shared base: maker + studio + mod manager, not a copy of KKAPI code |
| Sideloader (.zipmod) | Mods as zip files + a manifest, loaded without touching core files; missing-mod errors when a card needs a mod that isn't there | `../hs2-modding/mod-manager.js` (scan folders + zipmod manifests, conflict report naming the shared file + winner, update check that only REPORTS newer versions and never downloads) | Physique Lab packs: folder or zipmod + manifest; conflicts reported, never silently overwritten |
| Character maker | Sliders with clamps, locked vs unlocked clothing, a portable character card | `../hs2-modding/character-maker/` (maker.js, schema.json, maker-ui.html) | Physique Lab cards (`physique-lab-card-v1`); non-Lab cards rejected on load |
| Studio (posing/scenes) | Pose templates + part overrides, camera/light, scene save/load | `../hs2-modding/studio/` (studio.js, pose-templates.json) | Physique Lab studio scenes; template + override, not a baked pose |
| HF Patch / BetterRepack idea | A standard pack so cards work for everyone | Pattern only | A standard Physique Lab starter pack so shared cards don't hit "missing mod" errors |

Existing HS2 tests still pass here (11 pass, 0 fail, re-run 2026-11-02).
What was NOT pulled from HS2/Koikatsu: the commercial game itself, any
game file, any character card from the game, and any game-specific plugin
that only makes sense inside that game (for example demosaic/uncensor
plugins — skipped, they modify a commercial game and are not a Physique Lab
tool).

## 2. Other Unity / BepInEx modding — PATTERN ONLY

| Source | Pattern taken | Status / reason |
|---|---|---|
| BepInEx 5 (Mono) | Drop in a loader, run the game once to generate config, plugins as assemblies in `plugins/`, log in `LogOutput.log` | Pattern only. Physique Lab is not a Unity game being patched — the loader SHAPE is what was reused (see HS2 loader above). BepInEx 6 (IL2CPP) needs interop assemblies generated on first run; that cost applies to any IL2CPP target and is why the phone lab stays loader-free |
| MelonLoader (alternative Unity loader) | Same idea, different folder (`Mods/`) | Pattern only — noted as an alternative, not wired. Pick one loader shape, not two |
| Harmony patching (prefix/postfix) | Patch a method at runtime without editing the game's files | Pattern only — in Physique Lab terms: hooks (`onCharacterLoad` etc.) in the plugin loader, not binary patching |
| UnityExplorer (in-game inspector) | Inspect live objects + a console while the game runs | Pattern only — the phone lab equivalent is the inspect lab (load a GLB, list bones/meshes, check the rig) before anything ships |
| Thunderstore / Nexus Mods (mod sites) | Versioned packs, load order, dependency + conflict reporting, update checks that don't auto-install | Pattern only — already the shape of `../hs2-modding/mod-manager.js`. No pack was downloaded from either site here |

## 3. Unreal modding (RE-UE4SS and friends) — PATTERN ONLY

| Source | Pattern taken | Status / reason |
|---|---|---|
| RE-UE4SS (Unreal Engine 4/5 Scripting System) | Inject Lua / Blueprint / C++ mods at runtime; live console reload; object inspector + dumper | Pattern only. Physique Lab's Unreal side is its OWN project (Lyra 5.8 base), not a mod injected into someone else's game — so the reusable part is the mod SHAPE, not the injector |
| BPModLoaderMod (Blueprint mods) | Mods as `.pak` files in a `LogicMods` folder, an optional `config.lua` naming the Blueprint actor (`ModActor`), a load-order list | Pattern only — this is the cleanest Unreal mod shape found: a folder + a manifest + a load order. Physique Lab's own Unreal features should follow the same shape (one feature = one folder + one manifest) instead of one giant content dump |
| Hogwarts Legacy / Palworld / Voices of the Void modding wikis | Same UE4SS trio (Blueprint, Lua, C++), per-game configs, version-specific signatures | Pattern only — and a warning carried over: UE4SS configs are per-game and per-engine-version (a 5.7 config does not just work on 5.8). Budget a re-check on every engine upgrade |
| Unreal MCP / AI-assistant bridges | An assistant driving the Editor through a bridge plugin | Pattern only — Aura AI (tools-wiring.md row 15) is the version of this Jay already has; no bridge was installed or tested here |

Skipped here: any "mod" that is really extracted game content, any
per-game UE4SS config copied from another game, and any tool whose job is
dumping a commercial game's assets. Patterns only, never their files.

## 4. Blender community — PATTERN + READY SCRIPTS (Blender step still to do)

| Source | Pattern taken | Status |
|---|---|---|
| Rigify | Meta-rig -> Generate -> DEF-bone skinning | Ready script shape (`blender/rigify-jiggle-setup.py`); Blender run still to do |
| Wiggle 2 | Jiggle bones with stiffness/damping on the rig | Ready script shape; 5.2 compat + property names still to confirm in Blender |
| Diffeomorphic (DAZ -> Blender, MHX/Rigify conversion) | Import, then convert the rig before adding morphs (morphs can't be added after a rig conversion) | Name table + check tested (`blender/mhx-rig-check.py`); add-on install + import still to do |
| MakeHuman / MHX2 + MakeWalk | MHX2 export/import between MakeHuman and Blender; MakeWalk retargets BVH mocap to MHX/Rigify rigs with a bone map (`.trg` file) | Pattern only — the bone-map idea is exactly what `retarget-maps.json` already does for Mixamo/Manny/VRM. No MakeHuman build was run here |
| MPFB (MakeHuman for Blender) | Generate a thick/custom body in Blender from parameters, CC0 system assets | Pattern + note: a 268 MB MPFB system-assets zip was already downloaded locally in an earlier job (not in this folder, not a public repo). MPFB generation itself was NOT run in this job — it needs Blender |
| Blender Retarget extension (5.0+) | Retarget inside Blender with presets for Mixamo, Unreal and other rigs | Pattern only, not tested (no Blender here). This is the Blender-side alternative to doing every retarget in Unreal |

## 5. Mixamo + free mocap communities — PATTERN + MAP ONLY

| Source | Pattern taken | Status |
|---|---|---|
| Mixamo | Free auto-rig + ~2,500-clip library (locomotion, combat, dance, sport), royalty-free per its FAQ | Map tested (`retarget-maps.json`, 21/21 core bones); no clip downloaded here; licence re-read at download; humanoids only |
| MoCap Online / other free mocap packs | FBX packs on the mannequin skeleton, retargeted via IK Retargeter | Pattern only — a pack's page saying "works in UE5" is not a licence; read the pack licence, and check whether the pack is UE4-skeleton (needs retarget) or UE5-skeleton (direct) |
| Video-to-motion tools (same Mixamo skeleton output) | Film a performance, get it back on Mixamo-named bones, so it retargets like a Mixamo clip | Pattern only — this is the same slot MediaPipe fills in tools-wiring.md row 12 (capture -> validate -> retarget). No video-to-motion service was used here |

## 6. SmutBase / Open3DLab / SFMLab — PATTERN + LICENCE RULES ONLY

| Fact (from the network's own FAQ, via search) | Physique Lab rule that follows |
|---|---|
| Open3DLab network: SFMLab (2014, Source Filmmaker), SmutBase (2016, adult-only), Open3DLab (2020, general). Files free to download; creators pick a licence per project | Download by hand, one project at a time, and read THAT project's licence — "free to download" is not "free to do anything with" |
| Creators choose per-project licences (CC BY, CC BY-NC, CC BY-NC-ND, CC BY-NC-SA seen on SmutBase pages in earlier checks) | Private, personal, non-published use only for this project. NC/ND terms are reported, not ignored; nothing from here goes into a public repo, ever |
| Explicit content only on SmutBase and (marked) SFMLab | Adults-only handling throughout: no model, preview, or file from here is shared outside this private project |
| Bulk scraping harms the sites (October 2026 report: 145.5 GB taken by one crawler, ignoring robots.txt and licences, slowing free downloads for everyone) | No scraping, no bulk download, no crawler — hand downloads only, at human speed |

No SmutBase/SFMLab/Open3DLab file was downloaded in this job. Model choices
from those sites live in the model work (not this tools job), with their
licences recorded per project at download time.

## 7. VRM / avatar communities — MAP ONLY

| Source | Pattern taken | Status |
|---|---|---|
| VRM 1.0 humanoid | One standard humanoid bone map, so avatars from any VRM tool share bone names | Map already in `retarget-maps.json` (VRM_1.0_humanoid, same 21 core bones). No VRM file imported here |
| VRChat avatar community (as a pattern source) | Avatars as: rig + expressions + physics bones (spring bones) + performance budget | Pattern only — Physique Lab's jiggle chains (breast, butt, belly, hair, tail) are the same IDEA as spring bones, implemented with its own spring code (P1), not copied from any avatar |

Skipped: any avatar file, world file, or shader from these communities.
The map is reusable; other people's avatars are not.

## 8. Steam Workshop + commercial-game modding — PATTERNS ONLY, NEVER FILES

Usable patterns (rebuilt as original code/keys, from earlier work):
Skyrim-style life/routine/camera + Workshop separation (mods separate from
core files); Sims-style needs/mood/house; Yakuza-style living city;
Fallout-style faction flags; GTA/RDR-style ragdoll fall feel;
Cyberpunk-style customiser sliders; Saints Row/Watch Dogs-style phone-as-tool;
inZOI-style photo/creator mode.

Never: a commercial game's meshes, textures, animations, scripts, code,
binaries, or Workshop files in Physique Lab — owned or not, disc or Steam.
The same applies to Nexus/Thunderstore uploads that repackage game content.

## 9. What was NOT pulled from any community (explicit skip list)

- Commercial game files, code, assets, repack builds, ROMs — never.
- Leaked / gigaleak material — never.
- Teardown-extracted material — never.
- Demosaic/uncensor plugins for commercial games — game-specific, skipped.
- Any "mod pack" whose contents are other creators' models with no licence
  shown — licence first, or it stays out.
- Any bulk scrape, crawler, or gate bypass — never, for any site above.
- Non-consensual material, minors, graphic violent/clinically explicit
  detail — out of scope for this whole project, not just this file.
