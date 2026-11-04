# Unreal Engine + Aura AI — Wiring Plan for Physique Lab

Status at writing: **NOT DONE. NOT WIRED. NOT RUN. NOT SHOWN.**
There is no Unreal project file, no Aura output, and no Unreal/Aura mention
anywhere in `mhvnsnt/physics-playground-pwa` at HEAD
`074a91e7f83b343cffc7d0cba6d7c8093da8cde3` (verified by reading the repo's
app/lab/core code — zero hits for Unreal, Aura, Manny, Quinn, or IK Retargeter).
This plan is the wiring design, not a claim that wiring happened.

## 1. What actually happened with Aura AI (plain, no hiding it)

- 2026-11-02, Aura AI was signed in via Google Sign-In as `fmmg.mars@gmail.com`.
  The account page (`https://app.tryaura.dev/account`) showed: Free Plan,
  expiring Nov 16th, with an Upgrade option. **No purchase was made.**
- Aura version shown on the download page: **1.2.4**, engine/OS set to
  **Unreal Engine – Windows**.
- Install steps shown on that page: run the installer → Unreal Editor →
  Edit → Plugins → enable Aura, restart → launch from the Aura logo button.
- **After sign-in, Aura was NEVER used.** No installer was downloaded, no
  Unreal project was changed, no Aura output was produced, and no Aura work
  was ever shown to Jay. That gap is real, and this plan exists because Jay
  called it out on 2026-11-02.
- Do NOT re-check the Free Plan expiry as if it were still true: the Nov 16
  date comes from the 2026-11-02 sign-in. The account page must be re-read
  before anyone relies on the plan status. (This subagent cannot do live
  browser sign-ins; a browser check is listed as a parent-agent step below.)

## 2. What Jay's Unreal lane actually is (and is not confirmed)

- Engine: **Unreal Engine, most recent version, NOT Unity.** Jay has corrected
  "Unity" to Unreal repeatedly. Do not build for Unity unless he explicitly
  changes this back.
- Most recent Unreal at research time: **UE 5.8** (June 17, 2026 per web search,
  with 5.8.1/5.8.2 patches reported). Verify the exact patch at install time;
  do not hard-code a patch number into the plan as if it were installed.
- Jay's own words (2026-11-02, via parent memory update): he DOES have an
  Unreal Engine product, "it's either called UE or Unreal Engine or UE or
  something like that." That is **NOT** a confirmation that his project is
  NightSkyEngine, Lyra, or SchwarzerblitzEngine, and NOT a `.uproject` name
  or repo name. Treat those three repos as candidates/reference only:
  - NightSkyEngine: Unreal fighting-game framework (reported UE 5.7 in the
    pull-in catalog), GGPO netcode — framework reference only.
  - Lyra: Epic's UE5 starter game — its Manny/Quinn mannequins are already
    the canonical retarget target below; no code pull-in is needed for that.
  - SchwarzerblitzEngine: 2016–2020 engine, Windows-only, DirectX `.x` meshes
    only, assets not redistributable — STUDY ONLY, do not wire it in.
- Until Jay names the project (Question 1 below), no Unreal file can be
  opened, edited, or shown, and no Aura plugin can be pointed at anything.
- UPDATE 2026-11-02 ~16:58 (from parent context, after this plan's first
  draft): Jay's Unreal ENGINE source lane IS confirmed — `mhvnsnt/UnrealEngine`,
  a fork of EpicGames/UnrealEngine, already exists (release branch only,
  verified by a GitHub MCP read of its README, even though the public API
  returned no record for it — Epic-restricted/private fork). Its README
  Linux steps are: fork/clone, run Setup.sh (18+ GiB binaries),
  GenerateProjectFiles, native Linux build. This fork is the engine source,
  NOT a game project: it does not by itself name Jay's game `.uproject`,
  and it is NOT NightSkyEngine, Lyra, or SchwarzerblitzEngine, and it is
  NOT a new fork to create. Question 1 below is therefore narrowed, not
  closed: the engine source is known, the game project still is not.

## 3. How Unreal 5.8 + Aura 1.2.4 + Blender + Physique Lab fit together

One model, three renderers, one bone map, one profile — measured in each,
never copied blindly between engines (scales differ).

```
Blender (author / rig / bake)
  MPFB / Blender Studio base  →  Rigify / Diffeomorphic (Daz Genesis only)
  → Wiggle 2 jiggle chains (blend-physics-playground recipe:
     stiffness ramps 800 → 60, damping 3.0 → 0.4 root → tip, base bone locked)
  → export TWICE, same bone map:
      FBX  → Unreal Engine 5.8
      GLB  → Physique Lab PWA / phone (Meshopt only)
```

### The shared bone map (the part that makes "one animation works for all models" true)

- Do NOT force every model onto the same bones inside its own file. Keep each
  model's own rig, plus one small bone-map file per source rig type.
- Canonical targets:
  - Web/phone: **VRM 1.0 humanoid** map (already in the PWA via
    `lab/core/humanoid.js`).
  - Unreal: **Manny/Quinn via Unreal IK Retargeter + IK Rig** — done ONCE per
    source rig type (Rigify, Genesis/MHX, Mixamo, VRM), not once per model.
  - Animation library: **Mixamo** (~2,500 FBX clips, free with Adobe ID)
    is the library, not the skeleton — every clip gets the retarget pass.
  - Blender retarget helper: **Auto-Rig Pro Remap** (~$50, purchase-gated,
    not bought) is the paid helper; the free path is MPFB2 + Rigify + CATS
    (see `tools/blender5/TOOLCHAIN.md`).
- Anthro extra chains (tail, ears, hair, breast, butt, thigh, belly) are
  mapped by hand per character type — they are not in the standard humanoid
  map, and any plan that pretends they are is wrong.

### The shared physics contract

- Jiggle chains, exactly these names, in every engine:
  `breast, butt, thigh, belly, hair, tail, skirt`.
- PWA jiggle lab (already in the repo): Verlet rope, stiffness 60,
  damping 1.4, gravity −9.8, size 0.5–2.5.
- PWA softbody (already in the repo): XPBD, stiffness 12, damping 0.12,
  pressure 0.8 — standalone blob only; character softbody is NOT VERIFIED
  (stub audit item 13).
- Unreal side: **Chaos physics** (cloth + spring/anim dynamics) is the
  Unreal equivalent — it is NOT the same solver as the PWA Verlet rope.
  A profile is only "locked" when the same impulse gives matching measured
  values in at least two engines: frequency ±20%, amplitude ±25%,
  settle ±30% (visual-tests plan tolerances). Tuning by eye in one engine
  and copying numbers to another is explicitly forbidden by the project's
  own wiring plan.
- Profiles live in `content/profiles/<character>.json` in the PWA today as
  build-derived defaults, NOT measured values. The Unreal profile for the
  same character must be derived from the same measured tests, not from
  the PWA defaults.

### Where Aura AI fits (and where it does not)

- Aura is an AI agent **inside Unreal Editor** (plugin, launched from the
  Aura logo button after enabling it in Edit → Plugins and restarting).
  It is NOT a web model generator, NOT a phone app, and NOT a replacement
  for the PWA lab, Blender, or the bone map. Its job in this project is:
  Unreal-side grunt work under Jay's direction — scaffolding Blueprints/
  actors, wiring IK Retargeter assets, setting up Chaos cloth/spring
  chains, and iterating on a scene — inside a real Unreal project.
- Aura does NOT: download models, bypass SmutBase/Sketchfab sign-ins,
  copy paid game code, or run on this Linux VM (see §4).
- Aura output is only "shown" when there is a real artifact: a screenshot
  or video from the Unreal Editor viewport, a saved Unreal asset, or an
  Aura chat log tied to a named project. A download page screenshot is
  not Aura work.

## 4. What can be done on THIS Linux VM vs what REQUIRES Windows / a named project

This VM (from parent context): Linux, 147 GB free disk, 7.7 GB RAM.

### CAN be done here (Linux VM, no Aura, no Windows) — NOT DONE yet, do these first

1. Docs + bone maps: write one bone-map file per source rig type
   (Rigify, Genesis/MHX, Mixamo, VRM → Manny/Quinn + VRM 1.0), as data
   files, not engine code. These land in the repo as docs/data.
2. Blender prep (once Blender is installed here — it is NOT installed yet):
   install Blender 5.2.x per `tools/blender5/README.md` (pull-back from the
   western-heart tools-archive release), run `tools/blender5/funnel_setup.py`
   → `bake_and_export.py` → `validate_gltf.py` on a real file, export
   FBX (Unreal) + GLB (PWA) from the same rig.
3. Profile measurement: run the PWA visual tests (pendulum/free-decay,
   bounce/impact, stretch/recover, contact, multi-frequency) on one real
   character and record the measured profile — this is the input the
   Unreal side must match, not a guess.
4. Unreal Linux editor (POSSIBLE, not attempted, not recommended as the
   first step): Unreal Engine DOES have an official Linux version
   (binary builds via unrealengine.com/en-US/linux, or compile from
   source; UE 5.8 listed for Windows/macOS/Linux). The confirmed source
   lane is Jay's existing fork `mhvnsnt/UnrealEngine` (release branch):
   clone it, run Setup.sh (18+ GiB binaries per its README),
   GenerateProjectFiles, native Linux build. Disk is fine (minimal
   install ~30–40 GB, full editor + starter content often >100 GB, VM
   has 147 GB free), but 7.7 GB RAM is tight for a full editor + a heavy
   character, and this has NOT been attempted. Do not claim "Unreal runs
   here" until an editor launch is actually recorded. Note: building
   the engine from the fork is NOT the same as having Jay's game project
   — a game `.uproject` is still needed (Question 1).
5. Re-check Aura account status via the parent's browser (sign-in already
   exists; no new password in chat): confirm plan, expiry, and whether
   Aura 1.2.4 is still the current version. No download, no purchase.

### REQUIRES Jay's Windows machine and/or a named Unreal project — BLOCKED

1. **Aura 1.2.4 install.** Aura's official docs list ONLY Unreal Engine –
   Windows, Unreal Engine – Windows (Fab), and Unreal Engine – macOS.
   There is NO Linux installer for the main Aura app. Aura Autopilot
   (open-source playtester) is also listed Windows/macOS only. So the
   Aura plugin lane cannot run on this Linux VM at all, even if Unreal
   Linux itself is installed here.
2. **Unreal Editor + Aura plugin enable + Aura logo launch.** Steps from
   the Aura download page: run installer → Editor → Edit → Plugins →
   enable Aura → restart → launch from Aura logo. Every one of those
   steps needs a Windows (or macOS) Unreal Editor with a real project open.
3. **Headset test.** Real VR test needs a headset on that Windows machine
   (or a phone VR viewer for the PWA side, which is a different test).
   The PWA gyro/cardboard/WebXR-check demo is not a headset test.
4. **Any edit to Jay's Unreal project.** Impossible without its name/path
   (Question 1). Guessing NightSkyEngine/Lyra/SchwarzerblitzEngine as
   "his project" would be inventing it.

## 5. Windows runbook (to execute the moment the 2 questions are answered)

On Jay's Windows machine, in order, with proof at each step:

1. Confirm the Unreal project: open the named `.uproject` in Unreal
   Engine 5.8 (install/verify that exact version first; record the patch).
2. Download Aura 1.2.4 (Unreal – Windows) from the Aura account page
   (signed in as `fmmg.mars@gmail.com`; re-confirm plan status first).
   No purchase unless Jay separately approves an upgrade — Free Plan only
   until then.
3. Run the installer → open the project → Edit → Plugins → enable Aura
   → restart the editor → confirm the Aura logo button appears.
4. First Aura task (small, provable): ask Aura to scaffold the IK
   Retargeter setup for ONE source rig type (Rigify first, or whichever
   rig the first test model uses) targeting Manny/Quinn, and to report
   the assets it created. Screenshot/video the editor viewport.
5. Import the FBX exported in §4 step 2 for the same test model
   (Kiriko test-first, then Adri, Qhala, per the existing plan).
   Apply the IK Retargeter, play one Mixamo clip, and record the
   viewport video — that video is the first real "Aura + Unreal" proof.
6. Set up ONE Chaos jiggle chain (breast first, matching the PWA chain
   name), run the same impulse test as the PWA, and record frequency /
   amplitude / settle. Compare against the PWA measured profile within
   the §3 tolerances before calling the profile "locked".
7. Land the proof in the repo: the runbook notes + the measured profile
   + a link/embedding note for the video (video files themselves follow
   the repo's media rules — do not silently push large binaries).
   Only after steps 4–6 is any Unreal/Aura step marked DONE.

## 6. The 2 questions Jay must answer to unblock the Windows side

**Question 1 — What is your Unreal GAME project called? (Engine source already known)**
Jay's engine fork `mhvnsnt/UnrealEngine` (release branch) is confirmed and
does NOT need to be created again. What is still missing is the GAME
project: its exact name, repo name, or `.uproject` file. Is the game a
separate repo/project that uses that engine fork, or is it meant to live
inside the fork? "UE" / "Unreal Engine" alone is not enough to open it,
and it has NOT been confirmed as NightSkyEngine, Lyra, or
SchwarzerblitzEngine. One game-project name (or one file path) unblocks
every Unreal edit; without it, the Unreal lane stays at docs + Blender
prep + engine-fork build only.

**Question 2 — Which Windows machine runs Unreal + Aura, and may Aura be installed there?**
Aura 1.2.4 is Unreal–Windows (or macOS) only — there is no Linux installer
for the main Aura app, so it cannot run on this Linux VM. Which Windows
machine should run Unreal Engine 5.8 + Aura 1.2.4, and do you approve
installing Aura there under your existing Google sign-in
(`fmmg.mars@gmail.com`, Free Plan — re-confirm expiry on the account page
before relying on it, no purchase unless you separately approve it)?
If the answer is "no Windows machine", then the honest scope is: Unreal
Linux editor here is possible on disk but tight on RAM and unattempted,
and the Aura plugin lane stays blocked — the PWA + Blender lanes carry
the project until a Windows/macOS machine is available.

## 7. What "wired 100%" means for Unreal/Aura (so it cannot be faked)

- NOT wired: a plan file, a download page screenshot, a signed-in account
  page, or a docs page that says "Unreal" in it. All of those already exist
  or are in this plan, and none of them is wiring.
- WIRED means, in order: named project opened in UE 5.8 → Aura 1.2.4
  installed + enabled + launched from the logo button → IK Retargeter
  asset for one rig type → one real FBX model imported → one Mixamo clip
  playing on it → one Chaos jiggle chain measured against the PWA profile
  within tolerance → viewport video shown to Jay → runbook + profile
  landed in the repo. Anything short of that chain is marked NOT DONE
  for that step, in plain language, in the repo docs.
