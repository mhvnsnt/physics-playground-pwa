# Full-Stack Adult / NSFW-Adjacent Systems — 10-System Wiring for Physique Lab

Date: 2026-11-02
Project: Physique Lab (`mhvnsnt/physics-playground-pwa`, PWA v18)
Scope: private, adult-only, personal use. No minors, no non-consensual content,
no real-person likeness published or sold without documented approval for that
person and use. Nothing in this file is a finished game.

## Standing rules for this file

- **No copying, downloading, or redistributing paid game code, paid models,
  textures, or proprietary assets.** No paywall, age-gate, or sign-in bypass.
- **Open code only is pulled in.** Paid/proprietary systems are studied from
  public descriptions and patterns only, then rebuilt in Physique Lab's own
  code from those patterns.
- **A stub is not a finished feature.** Every stub below is marked
  NOT RUN / NOT TESTED until it has been run against a real, legally held file
  and measured in a scene. Do not present a stub as wired-up 100%.
- **Physics is never auto-applied as final.** The intake machine proposes a
  starting profile; the user confirms it per character in a lab preview first.
- **Haptics are opt-in, local, and off by default.** No cloud control without
  explicit, separate approval. No remote control by anyone else.

## The shared Physique Lab contract every system below maps to

All 10 systems, where they are used at all, must land on the same contract —
otherwise one model works and the next one does not, which breaks the
project's universal-system rule.

- **One bone map per rig type, not one forced skeleton per model file.**
  Source rigs kept intact; a small map file translates them.
  Canonical maps already in use: VRM 1.0 humanoid (web/phone),
  Unreal Manny/Quinn via IK Retargeter (Unreal), Mixamo (animation library
  only, retarget pass required), Rigify, MHX/Diffeomorphic (Daz Genesis only).
- **Jiggle chains, exactly these names:** `breast, butt, thigh, belly, hair,
  tail, skirt`. PWA jiggle lab defaults, already in the repo: Verlet rope,
  stiffness 60, damping 1.4, gravity −9.8, size 0.5–2.5.
- **Softbody:** XPBD, stiffness 12, damping 0.12, pressure 0.8, as a
  low-poly proxy cage with a volume target — not a claim that a full
  character mesh is a softbody. Applying softbody to a loaded character is
  NOT VERIFIED yet.
- **Phone version:** hero ≤ 50k tris, 1K textures, LODs. The Wolf model at
  ~1.1M tris is an example of what must be reduced before phone use.
- **Export twice, same map:** FBX to Unreal (IK Retargeter to Manny/Quinn
  once per source rig type), GLB to web/phone (same bone map, Meshopt only).
- **Profile format:** `content/profiles/<character>.json` in the repo are
  build-derived defaults, not measured values. A profile only becomes
  measured after a pendulum/free-decay test and a bounce/impact test.
- **Intake order (the "wired up 100%" checklist for one model):**
  file verified → bare base + rig checked → phone version → bone map +
  profile → moving scene test, measured → user preview confirmation.
  Anything short of that is marked NOT DONE for that step.

## Summary table — wireable vs reference-only

| # | System | Verdict |
|---|--------|---------|
| 1 | Virt-A-Mate (VaM) | REFERENCE ONLY — paid, proprietary; patterns only |
| 2 | Koikatsu Party / Sunshine + BepInEx | PARTLY WIREABLE — game paid; BepInEx + KKAPI open tools only |
| 3 | Honey Select 2 Libido / Unlimited | REFERENCE ONLY — paid, proprietary; patterns only |
| 4 | Daz Studio + Genesis + Diffeomorphic | WIREABLE (bridge + workflow) — app free, bridge GPL; Daz content per-product licence, no model files pulled |
| 5 | Blender + MPFB + Rigify + Wiggle 2 | WIREABLE — open; already partly local |
| 6 | VRoid Studio + VRM | WIREABLE — app free, format open; per-model licence inside each VRM file |
| 7 | Buttplug.io + Lovense SDK | WIREABLE, OPTIONAL, OFF BY DEFAULT — open library + vendor SDK; user-paired local devices only |
| 8 | SmutBase / SFMLab model library | WIREABLE (intake only) — free downloads, per-creator licence per project; no bulk scraping |
| 9 | LoversLab / Nexus modding frameworks | PATTERNS ONLY, PER-PACK CHECK — frameworks and pack formats are patterns; each pack's own licence governs |
| 10 | Vital.sandbox (Godot) + Prismic (Bevy) | WIREABLE AS PATTERNS / PROTOTYPE — both open, neither adult out of the box; Prismic is early and not yet usable |

---

## 1. Virt-A-Mate (VaM) — REFERENCE ONLY

**What it is, neutrally:** A Windows PC VR/desktop sandbox for building
scenes with customisable adult characters, morph sliders, physics, poses,
environments, and a plugin system. Community scenes, models, and plugins are
a large part of how it is used. VaMX is a separate paid add-on suite with
its own subscription for some features (public listings show ~$19/month for
its AI-chat tier and a ~$39.99 lifetime-style bundle figure for VaM Creator
+ VaMX in third-party guides — verify at checkout, do not rely on this file
for price).

**Open vs paid:** PAID, PROPRIETARY. Free demo exists; most full features
sit behind paid tiers. No open-source core to pull in.

**Can be pulled in:** NOTHING from VaM itself. No VaM code, scenes, models,
textures, or plugins are copied into Physique Lab.

**Cannot, and why:** VaM and VaMX are commercial products. Pulling their
files would be redistribution of paid assets and a licence breach, and it
would also import a Windows-only, high-GPU Unity-style workflow that does
not fit a phone PWA anyway.

**What IS taken — patterns only, rebuilt in our own code:**
- Morph-slider taxonomy: body sliders, face sliders, and per-part physics
  settings stored as named parameters, not baked into the mesh.
- Scene-as-data: a scene is a list of characters + poses + environment +
  plugin settings, saved as a small record and reloaded — the same pattern
  Physique Lab already uses for profiles and movesets.
- Plugin/atom pattern: one character = one object, with named slots for
  physics chains, expressions, and props. Physique Lab's equivalent is one
  character JSON + one bone map + named jiggle chains.
- Haptics sync pattern: a physics event (contact, motion amplitude) maps
  to a capped haptic level. The actual haptics code comes from system 7,
  not from VaM.

**Wiring step into Physique Lab:**
- PWA: no VaM code. Add a "scene record" (characters, poses, environment)
  in the existing profile format. NOT DONE.
- Blender: no VaM code. Morph sliders are implemented as MPFB targets /
  Blender shape keys (system 5). NOT DONE.
- Unreal: no VaM code. Morphs become Unreal morph targets; physics
  becomes Chaos softbody/spring chains on the same bone map. NOT DONE.

---

## 2. Koikatsu Party / Sunshine — PARTLY WIREABLE (open mod tools only)

**What it is, neutrally:** Illusion's anime-style character-studio games
(Unity). The studio mode lets a user pose characters, set expressions,
and build scenes. Koikatsu Sunshine is the later title; Koikatsu Party is
the Steam version of the original.

**Open vs paid:** GAME PAID, PROPRIETARY. The modding tools around it are
open: **BepInEx** (open-source Unity plugin loader, bepinex.org,
GitHub `BepInEx/BepInEx`) and **KKAPI/ECAPI** (open modding API for
Koikatsu/Emotion Creators, GitHub `Kokaiinum/KKAPI`), which abstracts
save/load hooks, runtime UI, and plugin registration. BepInEx v5 is the
version KKAPI targets for Koikatsu; ECAPI targets BepInEx v5 as well.

**Can be pulled in:** BepInEx and KKAPI themselves (open code, their own
licences — check the repo licence file at pull time), and the *pattern*
they demonstrate: a plugin loader + a small API for (a) registering
sliders, (b) hooking save/load, (c) adding runtime UI, (d) driving bone
modifiers (Koikatsu's BonemodX/KKSABMX pattern: extra sliders that move
bones, not just blendshapes).

**Cannot, and why:** The games, their character cards, meshes, textures,
and paid DLC cannot be pulled in. HF Patch / sideloader packs are
community bundles for a paid game — they are not a licence to redistribute
game content, and they are Windows/Unity-specific, so they do not run in
a phone PWA or in Unreal without a full rebuild.

**What IS taken — patterns, rebuilt in our own code:**
- Slider registry: every slider has an id, a range, a default, and a
  target (bone, blendshape, or physics value). This is exactly the shape
  Physique Lab's profile + shape-key system should use.
- Save/load hook: a character file is data + slider values, and loading
  it reapplies the values in order. Physique Lab's local save/load should
  work the same way.
- Bone-modifier sliders: a slider that scales/moves a bone chain (for
  example a hip/thigh chain) is a first-class slider, not a hack.

**Wiring step into Physique Lab:**
- PWA: implement a slider registry in the existing profile JSON
  (`slider_id, target, min, max, default`). NOT DONE.
- Blender: bone-modifier sliders are implemented as Rigify bone drivers
  / shape keys, never by editing another game's files. NOT DONE.
- Unreal: slider values become Unreal morph-target / control-rig inputs
  on the Manny/Quinn retarget. NOT DONE.
- NOTE: Physique Lab is Unreal-first, not Unity. BepInEx is a Unity
  pattern only. It is not installed into Unreal, and it is not a
  dependency of the PWA. It informs the design; it is not wired as a
  runtime dependency.

---

## 3. Honey Select 2 Libido / Unlimited — REFERENCE ONLY

**What it is, neutrally:** Illusion's realistic-style character-studio
games (Unity, 2020; Libido DX is the expanded edition). Deep character
creation, personalities/expressions, studio posing, and animated scenes.
Public listings put the DX edition around $69.99 on Steam in some regions
and around ¥7,800 for the Libido DLC in Japan — verify at checkout.

**Open vs paid:** PAID, PROPRIETARY. No open-source core to pull in.

**Can be pulled in:** NOTHING from the game itself. No cards, meshes,
textures, animations, or DLC are copied.

**Cannot, and why:** Same as VaM: commercial game content, licence breach
if redistributed, and a Unity/Windows workflow that does not transfer to
a phone PWA or Unreal without a rebuild.

**What IS taken — patterns only, rebuilt in our own code:**
- Character-card-as-data pattern: a character is a small data file
  (sliders + personality/expression presets + outfit) plus a base mesh.
  Physique Lab's equivalent is MPFB slider presets + a profile JSON.
- Expression presets: named expression combinations built from the same
  face sliders (the face-spectrum plan already in the workspace uses
  FACS + ARKit 52 as the shared slider set — HS2's preset idea maps onto
  that, it does not replace it).
- Studio pose library: named poses stored as bone transforms, reusable
  across characters through the shared bone map. Physique Lab's
  equivalent is the Western Heart moveset + Mixamo retarget library.

**Wiring step into Physique Lab:**
- PWA: named pose presets in the existing moveset format. NOT DONE.
- Blender: expression presets as shape-key combinations. NOT DONE.
- Unreal: poses as retargeted animation assets. NOT DONE.

---

## 4. Daz Studio + Genesis + Diffeomorphic — WIREABLE (bridge + workflow)

**What it is, neutrally:** Daz Studio is a free, proprietary character
assembly app (Windows/macOS). Genesis 8/8.1 and Genesis 9 are its base
figures; Starter Essentials packs have been shown free with a Studio
download / base membership. Diffeomorphic is a free, open Blender add-on
that imports Daz figures into Blender with morphs, materials, and rig
options (Rigify or MHX).

**Open vs paid:** MIXED, and the split matters.
- Daz Studio app: free download, proprietary EULA.
- Diffeomorphic code: GPL-2.0-or-later (from prior research; re-check
  the repo licence at pull time).
- Daz content: Standard Daz EULA per product. Renders can generally be
  sold; a distributed game/interactive product needs an **Interactive
  Licence per product** (and must not ship native Daz formats or allow
  extraction). A private, non-distributed test does not clear publishing.
  The optional 3D-printing licence (~$50 shown in prior research) is NOT
  a game licence.

**Can be pulled in:** Diffeomorphic itself (GPL code, installed as a
Blender add-on, not redistributed as part of Physique Lab's code);
the workflow (morphs BEFORE Rigify, face morphs as shape keys, then
Rigify + weight test); and, only if legally owned and only for private
use, a user's own Genesis Starter Essentials figures through that bridge.

**Cannot, and why:** No Daz model files are pulled into this workspace or
into any repo by this task. The prior Daz login was rejected, so no Daz
account, download, or install is claimed here. Paid Daz products are not
bought, and no Daz content is shipped in a public or distributed build
without its Interactive Licence. Daz Studio is Windows/macOS desktop
software — it does not run on this Linux VM (Wine reports are
unsupported and inconsistent; Daz Studio 6 did not run under Wine in
2025 reports).

**Wiring step into Physique Lab:**
- Blender: install Diffeomorphic → import owned Genesis figure →
  apply morphs → convert face morphs to shape keys → Rigify →
  weight test → add jiggle chains one at a time → export FBX/GLB
  with the bone map. NOT DONE (blocked on the Daz login decision).
- PWA: the exported GLB uses the same bone map and jiggle chains as
  every other model. NOT DONE.
- Unreal: FBX via IK Retargeter to Manny/Quinn; Daz morphs become
  Unreal morph targets. NOT DONE.
- Lane decision from prior research: start Genesis 8/8.1 (biggest
  library; most SmutBase Genesis models are G8). Genesis 9 is a second
  lane only.

---

## 5. Blender + MPFB + Rigify + Wiggle 2 — WIREABLE (open, partly local)

**What it is, neutrally:** Blender is the free, open 3D app (GPL).
MPFB (MakeHuman Plugin For Blender) generates a human from sliders on a
fixed-topology base (13,380 body vertices), with Rigify, GameEngine,
CMU, or Mixamo rig options. Rigify is Blender's own rigging system.
Wiggle 2 / Wiggle Bones is a free (GPL) jiggle-bone add-on; the
blend-physics-playground repo already has a Wiggle setup script
(`scripts/setup_jiggle_bones.py`).

**Open vs paid:** OPEN.
- MPFB code: GPL-3.0-or-later. MPFB bundled assets (base mesh, targets,
  rigs, poses, expressions): CC0 1.0. MPFB output: the MakeHuman team's
  position is that output contains no program logic, so output made from
  CC0 assets carries no restriction. Community/asset packs mix CC0 and
  CC-BY — check per pack.
- Blender: GPL. Rigify: GPL (ships with Blender).
- Wiggle Bones: GPL (free add-on listing).

**Can be pulled in:** All of it. MPFB system assets (268 MB zip) are
already verified locally in `~/workspace/local-models/primaries/` from
prior work. This is the make-your-own lane and the fallback when no
downloaded model fits a look.

**Cannot, and why:** Nothing in this system is blocked — the limits are
practical, not legal: MPFB has no shipped facial rig (face morphs are
authored separately); baking shape keys is one-way (sliders stop working
after baking); and Blender is not installed on this VM yet, so no MPFB
generation, Wiggle run, or bake is claimed here.

**Wiring step into Physique Lab — the beginner order from prior research:**
1. MPFB first: 3 slider characters → rig one → 5 face + 5 body shape
   keys at 0 / 0.5 / 1.0 → one measured jiggle chain.
2. Sliders one at a time, front AND side, values written down.
   Body-type differences ARE slider combinations, recorded under the
   project's own names.
3. Clean / T-A-pose → Rigify + weight test → physics one chain at a
   time, never stacked.
4. Phone version (hero ≤ 50k tris, 1K textures, same skeleton) →
   export FBX to Unreal + GLB to web/phone with the same bone map.
5. Measured tests: pendulum/free-decay, bounce/impact squash,
   stretch/recover to 120%, contact/no-clipping, multi-frequency chains.

**Minimal integration note (NOT RUN — Blender is not installed here):**

```python
# Blender headless stub — MPFB + Wiggle 2 intake, NOT RUN
# 1. Install MPFB 2 + Wiggle 2 as Blender extensions.
# 2. Generate an MPFB human, apply a named slider preset from a JSON file.
# 3. Generate a Rigify rig, run a weight test, then add Wiggle 2 bones
#    ONLY to the chains listed in jiggle-chains.json (see companion files).
# 4. Export GLB (phone) and FBX (Unreal) with the same bone map.
# 5. Do NOT bake shape keys until the slider preset is saved — baking is one-way.
# STATUS: NOT RUN. Blender 5.2 LTS is the target version; no install exists yet.
```

---

## 6. VRoid Studio + VRM — WIREABLE (phone/web/VR characters)

**What it is, neutrally:** VRoid Studio (pixiv) is a free anime-style
character creator (Windows/macOS) that exports VRM. VRM is an open
humanoid avatar format built on glTF 2.0 (VRM 1.0 spec, September 2022,
stewarded by the VRM Consortium). A VRM file carries the mesh, a
standard humanoid bone set, named expressions, spring-bone physics for
hair/clothes, and licence terms embedded in the file itself.

**Open vs paid:** MIXED, and the per-file licence is the rule.
- VRoid Studio app: free to use. Models you create in it are yours to
  use, and you set their terms per model — but pixiv's own base meshes
  and preset items remain pixiv's copyright, licensed for wide use, and
  are NOT CC0. You may not build a character-creator app out of VRoid
  meshes/textures without a separate pixiv licence.
- VRM format: free for anyone to use. Each VRM model's licence is set
  by its creator inside the file (commercial use, credit, redistribution,
  and adult/violent-use flags) — defaults are the most protective option.
  A permissive repo licence does NOT clear a bundled model; read the
  file's own licence fields.
- VRoid Hub models: each model's own terms govern. Paid BOOTH models
  are not pulled in.

**Can be pulled in:** VRoid Studio itself (free); VRM 1.0 as Physique
Lab's web/phone humanoid map; VRM spring-bone data as a *source* for
Physique Lab jiggle chains (spring-bone root → chain, stiffness/damping
→ starting profile, then measured and user-confirmed); and VRM
expressions as a source for the ARKit-52 face slider set.

**Cannot, and why:** No VRoid Hub / BOOTH model is pulled in without
reading its embedded licence, and no VRoid base mesh is used to build a
competing character-creator app. VRM spring bones do not survive an
FBX export — they are dropped — so the Unreal lane must rebuild those
chains as Chaos/spring chains on the retargeted skeleton, not expect
them to arrive in the FBX.

**Wiring step into Physique Lab:**
- PWA: load VRM 1.0 directly (glTF + humanoid map + spring bones).
  Spring-bone chains map to Physique Lab chains by name
  (hair → hair, skirt/cloth → skirt, etc.). See companion file
  `vrm-spring-to-jiggle.js` — STUB, NOT RUN.
- Blender: VRM add-on (Blender Extensions) → import → convert to
  Rigify if a Blender rig is needed → export GLB/FBX with the bone map.
  NOT DONE.
- Unreal: VRM → Blender → FBX → IK Retargeter to Manny/Quinn;
  spring chains rebuilt as physics chains. NOT DONE.

**Minimal integration note (STUB, NOT RUN):**

```js
// vrm-spring-to-jiggle.js — mapping stub, NOT RUN
// Input: a VRM 1.0 file's springBone list (root bone, stiffness, drag).
// Output: Physique Lab jiggle-chain entries, one per spring group.
// Rules: (1) read the VRM file's own licence fields first; if the file
// forbids this use, stop. (2) Map by bone name via the VRM humanoid map
// in physique-bone-map.json, never by assuming a bone index.
// (3) These are STARTING values only — measure pendulum + bounce, then
// the user confirms the profile in preview before it sticks.
// STATUS: STUB ONLY. No VRM file has been run through this yet.
```

---

## 7. Buttplug.io + Lovense SDK — WIREABLE, OPTIONAL, OFF BY DEFAULT

**What it is, neutrally:** Buttplug.io is an open-source library and
application suite (Intiface) for controlling intimate haptic hardware
from a computer — Bluetooth/USB devices from many brands, including
Lovense, via one local protocol. Lovense also publishes its own SDKs
(Android, iOS, Windows, and a server/local LAN API via Lovense Connect)
with a developer token.

**Open vs paid:** OPEN LIBRARY + VENDOR SDK.
- Buttplug: open source (Rust core, C#, JS/WASM bindings; v1 slimmed
  to a core Rust implementation). Intiface is the user-facing app line.
- Lovense SDK: free to use with a developer token from Lovense's
  developer dashboard; the hardware itself is a separate purchase and
  is NOT bought by this task.
- Third-party wrappers (for example community MCP servers) are NOT
  pulled in — only the official Buttplug library and the official
  Lovense SDK docs are used as sources.

**Can be pulled in:** The Buttplug client pattern (local WebSocket to a
local Intiface engine, device discovery, capped intensity commands)
and the Lovense local-API pattern (Lovense Connect on the same LAN /
same machine, POST to its local command endpoint). Both are local-only
by design in this wiring.

**Cannot, and why:** No cloud/remote control, no control by anyone other
than the device's owner, no always-on haptics, and no haptics without
an explicit opt-in toggle in the lab. A server API that routes through
a vendor's servers is NOT used unless the user separately approves it
for a specific use — the default is local only. No device is assumed to
exist; if no device is paired, the layer is a no-op.

**Wiring step into Physique Lab:**
- PWA: an opt-in haptics module, OFF by default, with a visible off
  switch, a hard intensity cap, and a per-event mapping only from the
  lab's own physics (for example, jiggle-chain amplitude 0–1 → capped
  intensity 0–0.5, with a sudden-event limit). The module must fail
  silently to off if no local engine/device is present. See companion
  file `haptics-optin.js` — STUB, NOT RUN, NO DEVICE TESTED.
- Blender: no haptics. Blender only produces the physics amplitude
  curves that the PWA module could read.
- Unreal: same opt-in module pattern via the local engine only, if
  ever built. NOT DONE.

**Minimal integration note (STUB, NOT RUN, NO DEVICE TESTED):**

```js
// haptics-optin.js — opt-in local haptics stub, NOT RUN
// DEFAULT: enabled = false. No device is touched unless the user
// turns this on in the lab AND a local device is already paired.
// Mapping: physicsAmplitude (0..1, from a named jiggle chain) ->
// intensity = min(physicsAmplitude, 0.5) — hard cap, never full power
// from a physics spike. Sudden events are rate-limited.
// Transport: local only (local Intiface engine / local Lovense Connect).
// Cloud/server APIs are NOT used. If the local engine is absent, no-op.
// STATUS: STUB ONLY. No hardware, no Intiface engine, and no Lovense
// device has been connected or tested in this task.
```

---

## 8. SmutBase / SFMLab model library — WIREABLE (intake only)

**What it is, neutrally:** The Open3DLab network: SFMLab (2014, Source
Filmmaker models), SmutBase (2016, adult-only), Open3DLab (2020, general).
Community sites for free 3D resources (Blender, FBX, Maya, 3ds Max
files). Creators choose a licence per project; the uploader-picked
licence is not moderator-verified.

**Open vs paid:** FREE DOWNLOADS, PER-CREATOR LICENCE. Not a single
licence: projects carry CC BY, CC BY-NC, CC BY-NC-ND, CC BY-NC-SA,
CC BY-SA, Beerware, CC0, and others. Many are non-commercial only.
The sites' terms forbid scraping; a recent operator post (October 2026)
reports a third-party crawler taking 145 GB across the network in
violation of robots.txt and licences — that behaviour is the opposite
of this project's intake rule.

**Can be pulled in:** Individual project files, one at a time, through
the site's own download buttons, with the project's licence, creator,
Blender version, and file size recorded in the collection manifest.
This is already the subject of the project's other download tasks;
this file only defines how SmutBase plugs into the intake machine.

**Cannot, and why:** No bulk scraping, no crawler, no bypass of any
download limit or gate, no re-upload of another creator's files, and
no treating a creator licence as cleared for a use it forbids. A
CC BY-NC-ND file, for example, is not cleared for a commercial or
derivative build. Private, non-published use is the project's stated
scope; publishing or selling reopens every licence question per file.

**Wiring step into Physique Lab (the intake machine):**
1. Record project URL, creator, licence, Blender version, file name,
   and size in the manifest BEFORE downloading.
2. Download through the site's own button; verify size (and hash where
   the site provides one) on disk.
3. Run the shared intake checklist: bare base + rig checked, phone
   version, bone map, starting profile, moving scene test, user preview.
4. If any step fails, the model stays NOT DONE for that step — it is
   not counted as wired because its file exists on disk.

**Minimal integration note (manifest entry, NOT a download):**

```json
{
  "project_url": "https://smutba.se/project/<id>/",
  "creator": "<as shown on the page>",
  "license": "<as shown on the page, e.g. CC BY-NC-ND 4.0>",
  "blender_version": "<as shown on the page>",
  "file_name": "<as downloaded>",
  "file_size_mb": 0,
  "verified_on_disk": false,
  "bare_base_checked": false,
  "rig_checked": false,
  "phone_version": false,
  "bone_map": null,
  "profile": null,
  "scene_test_passed": false,
  "user_preview_confirmed": false
}
```

---

## 9. LoversLab / Nexus modding frameworks — PATTERNS ONLY, PER-PACK CHECK

**What it is, neutrally:** LoversLab is a community forum/site for adult
mods for many games (frameworks such as AAF — Advanced Animation
Framework for Fallout 4 — plus animation packs, body mods, and pose
packs). Nexus Mods is a general mod host that also hosts adult-flagged
mods behind an account/age gate, with per-mod permissions set by each
author. WickedWhims (Sims 4, via LoversLab) is an example of a
framework-style adult mod: a core mod plus animation packs.

**Open vs paid:** MIXED, PER PACK. Frameworks and many packs are free;
each pack's own page sets its permissions (some forbid redistribution,
some forbid use outside their game, some require the base game). Nexus
and LoversLab cannot be automated — LoversLab in particular requires a
free account and manual download, and several guides note that its
files cannot be pulled by a mod manager.

**Can be pulled in:** The framework *patterns* only:
- Framework + packs: a small core that plays animations from any number
  of packs, selected by tags (AAF's theme/tag pattern: a pack's
  animations carry tags, and a scene picks by tag, not by file name).
- Pose/animation pack format: a pack is a list of clips, each with a
  name, a tag set, a required skeleton, and a loop/transition note.
- Body-mod pattern: a body mod is a mesh + weights that must match the
  skeleton the animations were made for, or alignment breaks — which is
  why Physique Lab retargets everything through the shared bone map
  instead of assuming a pack fits a model.

**Cannot, and why:** No game mod, animation pack, body mesh, or texture
from LoversLab or Nexus is pulled into Physique Lab by this task. Most
packs are made for a specific paid game and a specific body/skeleton;
using them outside that game, or redistributing them, would breach the
author's permissions and would not fit Physique Lab's rigs without a
rebuild anyway. No account, age gate, or download limit is bypassed.

**Wiring step into Physique Lab:**
- PWA: adopt the tag-based pack format for the moveset library:
  `clip_id, tags[], required_bone_map, loop, transition`. Western Heart's
  2,079 moves and Mixamo clips are then just packs in that format.
  NOT DONE.
- Blender: animation packs arrive as retargeted FBX/BVH through the
  bone map, never as a game mod file. NOT DONE.
- Unreal: tagged clips become Unreal animation assets on the
  Manny/Quinn retarget. NOT DONE.

---

## 10. Vital.sandbox (Godot) + Prismic (Bevy) — WIREABLE AS PATTERNS / PROTOTYPE

**What they are, neutrally:**
- **Vital.sandbox** (ov-studio, `Vital.sandbox` on GitHub, vital-sandbox.com):
  an open-source, high-performance sandbox built on Godot, powered by
  C++17 and Lua. Lua controls rendering, networking, physics (Godot
  physics: rigid, static, character, vehicle bodies, raycasts, triggers),
  audio, and asset streaming, with per-resource Lua sandboxes and a
  multiplayer stack (ENet, physics-body sync). No licensing fees or
  royalties per its own site; check the repo licence at pull time.
- **Prismic** (Codeberg `prismic/prismic`): a decentralised, federated,
  open-source social VR sandbox built with Bevy (Rust, ECS) and
  ActivityPub. Its own README warns it is **still early in development
  and not yet in a usable state** — most described features are planned
  or only partially implemented. Licence: mostly LGPL 3.0-or-later,
  some parts dual MIT + Apache 2.0.

**Open vs paid:** BOTH OPEN. Neither is adult out of the box. Neither
is a source of adult models, textures, or animations.

**Can be pulled in:** Open code and patterns from both:
- Vital.sandbox: the Lua-sandboxed scripting pattern (untrusted/user
  scripts run in an isolated environment, not with host access); the
  physics-body sync pattern (a body is a networked object with position,
  velocity, and collision, synced by the server); and the asset-streaming
  pattern (hash-verified assets streamed on demand, not bundled).
- Prismic: the Bevy ECS pattern (a jiggle chain as a Component, a
  physics step as a System, a character as an Entity with components);
  the federated/world pattern (worlds and avatars as data that can move
  between servers); and its `prism-ik` inverse-kinematics library
  pattern (IK as a small, separate library, not baked into a character).

**Cannot, and why:** Prismic cannot be "wired up 100%" today — its own
README says it is not yet usable. Vital.sandbox is a general sandbox,
not a character/physics lab, so its avatar, morph, and jiggle systems
would have to be built, not imported. Neither project supplies adult
content, and neither is used to launder another game's content.

**Wiring step into Physique Lab:**
- PWA (Vital pattern): user scripts / custom labs run in an isolated
  sandbox with no host access; physics bodies sync as data records.
  NOT DONE.
- Blender/Unreal (Prismic pattern): jiggle chains as data components
  (chain name, root bone, stiffness, damping) driven by one physics
  system, not per-model code. This is the same design as Physique Lab's
  profile + chain system, so Prismic's pattern validates it rather
  than replacing it. NOT DONE.
- Godot/Bevy lanes: these are prototype/study lanes only. Physique
  Lab's main lanes remain the phone PWA, Blender, and Unreal. A Godot
  or Bevy build is NOT claimed as wired, and no Godot/Bevy project is
  created by this file.

**Minimal integration note (pattern stub, NOT RUN):**

```lua
-- Vital.sandbox-style Lua pattern (concept only, NOT RUN)
-- A physics body is data: { id, position, velocity, collision_shape }
-- The server syncs bodies; the client never trusts a client-side body
-- position without a server check. User scripts run in an isolated
-- Lua environment with no host access.
-- STATUS: PATTERN ONLY. No Vital.sandbox code has been run here.
```

```rust
// Prismic/Bevy-style ECS pattern (concept only, NOT RUN)
// struct JiggleChain { root_bone: String, stiffness: f32, damping: f32 }
// A single physics system steps every JiggleChain component the same way.
// STATUS: PATTERN ONLY. Prismic itself is early and not yet usable.
```

---

## What is NOT in this file, on purpose

- No VaM, Koikatsu, or Honey Select game files, cards, scenes, or DLC.
- No Daz model files (login blocked; see system 4).
- No LoversLab / Nexus pack files.
- No VRoid Hub / BOOTH model files.
- No haptics hardware, tokens, or developer credentials.
- No prices relied on for a purchase — every price above is a public
  listing to verify at checkout, and nothing is bought by this task.

## Landing list — files for `mhvnsnt/physics-playground-pwa` (Physique Lab)

**The main agent does the repo landing with its own approvals. This
subagent does NOT push.** The following files, in `~/workspace/`, are
the complete set this task produced, and the proposed repo paths are
suggestions for the main agent to approve or change:

| Workspace file (this task) | Proposed repo path | Contents |
|---|---|---|
| `~/workspace/fullstack-adult-10-wiring.md` | `docs/fullstack-adult-10-wiring.md` | This file: all 10 systems, wireable vs reference-only, wiring steps |
| `~/workspace/fullstack-adult-10/physique-bone-map.json` | `local/fullstack/bone-map.json` | Shared bone-map example: VRM 1.0 / Rigify / Mixamo → Physique Lab names (STUB, NOT RUN) |
| `~/workspace/fullstack-adult-10/jiggle-chains.json` | `local/fullstack/jiggle-chains.json` | Named jiggle chains + PWA defaults (STUB values = repo defaults, NOT measured) |
| `~/workspace/fullstack-adult-10/vrm-spring-to-jiggle.js` | `local/fullstack/vrm-spring-to-jiggle.js` | VRM spring-bone → jiggle-chain mapping stub (NOT RUN) |
| `~/workspace/fullstack-adult-10/haptics-optin.js` | `local/fullstack/haptics-optin.js` | Opt-in, local-only, capped haptics stub, OFF by default (NOT RUN, NO DEVICE TESTED) |

**Do NOT land:** any paid game file, any Daz model file, any LoversLab /
Nexus pack file, any VRoid Hub / BOOTH model file, any credential or
developer token, any preview image copied into a repo, any file from
systems 1 or 3 (reference-only — there is nothing to land from them
except this document's pattern notes).

**Landing order (suggested, main agent to confirm):**
1. This wiring doc first, as documentation only.
2. The four stub files under `local/` (not under the PWA's served
   `content/` or `lab/` folders) so no stub is served as a finished lab.
3. Nothing is wired into `lab/lab.js`, `sw.js`, or any served lab until
   a stub has been run, measured, and user-confirmed — a cache bump
   (v18 → v19) is NOT part of this landing.

## Status summary (honest)

- Wiring doc: DONE (this file).
- Open code actually installed or run by this task: NONE. Blender is
  not installed on this VM, no Daz account is available, no haptics
  hardware is connected, and no game/mod file was downloaded.
- Wireable systems with a real next step: 5 (Blender/MPFB), 6 (VRM),
  4 (Diffeomorphic workflow, once the login decision is made),
  7 (haptics, once a local device is paired and explicitly opted in),
  8 (SmutBase intake, via the project's other download tasks).
- Reference/pattern-only systems: 1 (VaM), 3 (Honey Select 2),
  9 (LoversLab/Nexus packs), 10-Prismic (early, not usable yet),
  2-game itself (only BepInEx/KKAPI tools are open).
- Next step that unblocks the most: install Blender, run the MPFB +
  Rigify + Wiggle 2 stub on one own-built character, measure one jiggle
  chain, and get the user's preview confirmation. That is the first
  real "wired" proof; everything else in this file is preparation for it.

---

## Player-first Adult Studio vertical slice (landed 2026-11-05)

**Status: PLAYABLE vertical slice in served files — not a finished HS2 clone.**

### Why the NSFW / adult game path did not work for players (diagnosis)

1. **Studio / Maker was a dead end.** Main Menu v2 `pl2-m-studio` and
   `lab-boot.js` Studio both dumped the player into the Lab tab / Lab world
   (`openLabWorld` / `goTab('tab-lab')`) with no character studio, no live
   jiggle, and no maker. Same as "Open Lab world".
2. **`scalingadult` / `scalingstudio` are number/UI labs.** They work without
   a 3D model. Useful controls; not a playable character studio.
3. **Favorites were almost all device-only.** Default pick was Kiriko
   (not in the repo). Play explained the failure, but first-run Studio felt
   broken.
4. **`local/hold-none-hs2` maker/studio were not in the served PWA.** Card and
   pose logic lived under hold-none and were never loaded by `index.html` /
   PerfLoad.
5. **Real physics labs (jiggle / softbody) existed but were not the Studio
   entry.** A player had to know to open Lab → Jiggle Bones after loading a
   model by hand.
6. **Gameplay modules** under `lab/gameplay-*.js` are logic APIs / stubs, not
   a finished Three.js adult game loop.

### What is now playable (this slice)

| Step | What happens |
|------|----------------|
| Open app → **Studio / Maker** | Calls `PhysicsLab.openAdultStudio({ character: 'Madelyn' })` |
| Character on screen | Prefers served **Madelyn** (≈3.7 MB, measured jiggle chains); Scarlett fallback |
| Touch physics | Shared `lab/core/jiggle-engine.js` Verlet ropes, profile defaults, tap-to-poke |
| Maker sliders | `content/studio/maker-schema.json` + `lab/core/studio-card.js` card-as-data |
| Expressions | `content/studio/expression-presets.json` via humanoid channel names |
| Poses | `content/studio/pose-library.json` through `HumanoidCore.resolve` + smoothstep blend |
| Idle | Embedded GLB clip if present; else procedural breath/sway driving jiggle |

Served files: `lab/lab-adult-studio.js`, `lab/core/jiggle-engine.js`,
`lab/core/studio-card.js`, `content/studio/*`, menu wiring in
`lab/lab-mainmenu-v2.js` + `lab/lab-boot.js`, PerfLoad group `studio`,
SW cache **physics-playground-v57**.

### Still NOT DONE (honest)

- Clothing unlock / cross-combine catalogue UI on a live mesh
- Softbody XPBD cage auto-applied to the live character (engine exists)
- Full `AnimationRuntime` / `Inertializer` / `PoseBlender` port from
  Physics-sandbox-playground- (only a smoothstep pose blend shipped)
- Device-only favorites (Adri, Kiriko, …) until their GLBs land under the
  25 MB GitHub web-upload cap via a credentialed push
- `scalingadult` Relationships & Scenes remaining a separate number lab
- Haptics (stay opt-in, local, OFF by default — not prioritized)

### How to preview locally

```bash
cd physics-playground-pwa
python3 -m http.server 8765
# open http://localhost:8765/ → Tap to start → Studio / Maker
# or Lab tab → Adult Studio
node --test tests/adult-studio.test.mjs
```

HS2 / Libido DX / Koikatsu / VaM remain **REFERENCE ONLY**. No game code,
cards, meshes, textures, animations, or DLC were copied.
