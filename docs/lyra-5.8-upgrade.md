# Lyra 5.3 → UE 5.8 upgrade — industry-standard runbook

**Status, plainly: PREP ONLY. NOT CONVERTED. NO EDITOR RUN HERE.**
This file is a runbook and checklist. The actual conversion has NOT been done
on this Linux VM: there is no Unreal Editor build here, no Epic sign-in was
attempted, and no engine was downloaded (18+ GiB source, RAM-tight at 7.7 GB).
The conversion needs a Windows machine (or macOS) with UE 5.8 installed in
the Editor. What is in `~/workspace/lyra-5.8-skeleton/` is a skeleton only —
it is NOT a converted Lyra project, and it will not open as a game until the
steps below are run in a real Editor with real Lyra 5.8 Content.

No Lyra Content was copied into the PWA/web lab. Lyra Content is UE-Only:
"Licensed for Use Only with Unreal Engine-based Products" (mhvnsnt/Lyra
README). This upgrade lives in the Unreal lane only.

## 1. Short answer: is there an easy one-click way?

**No.** There is a standard, mostly-automatic Editor step, but it is not
one-click, and it is not safe on your only copy:

- The Editor *does* offer an automatic conversion for assets when you open
  an older project in a newer Editor.
- C++ code, plugins, deprecated APIs, and Lyra's own core changes do NOT
  fix themselves. They need manual fixes, a compile, and a test pass.
- Epic's own migration guide says: use **Open a Copy**, not Convert In
  Place. Convert In Place rewrites your only copy, and Epic warns it "may
  not work as expected and may lead to data corruption and data loss."
  Once a project is saved in a newer version, it cannot be opened in the
  older version again.

So the easy-sounding button exists, but the industry-standard way is:
**copy first, convert the copy, fix the compile, test, and keep the 5.3
original untouched as your rollback.**

## 2. What you already have — verified from mhvnsnt/Lyra

Source: `mhvnsnt/Lyra`, branch `main`, read 2026-11-02 via GitHub.

- `Lyra.uproject`: `FileVersion: 3`, **`EngineAssociation: "5.3"`**,
  Category `Samples`, Description "Sample starter game for Unreal Engine 5"
  (from `Config/DefaultGame.ini`: `ProjectID=DDADB8BA44377B304677A6AEE0CA15E6`,
  `ProjectName=Lyra`).
- Modules: `LyraGame` (Runtime, Default, AdditionalDependencies:
  DeveloperSettings, Engine) and `LyraEditor` (Editor, Default).
- Front end (from `Config/DefaultEngine.ini`):
  `GameEngine=/Script/LyraGame.LyraGameEngine`,
  `GameViewportClientClassName=/Script/LyraGame.LyraGameViewportClient`,
  `AssetManagerClassName=/Script/LyraGame.LyraAssetManager`,
  `LocalPlayerClassName=/Script/LyraGame.LyraLocalPlayer`,
  `GameUserSettingsClassName=/Script/LyraGame.LyraSettingsLocal`,
  `GameInstanceClass=/Game/B_LyraGameInstance.B_LyraGameInstance_C`,
  `GlobalDefaultGameMode=/Game/B_LyraGameMode.B_LyraGameMode_C`,
  `GameDefaultMap=/Game/System/FrontEnd/Maps/L_LyraFrontEnd.L_LyraFrontEnd`,
  `EditorStartupMap=/Game/System/DefaultEditorMap/L_DefaultEditorOverview.L_DefaultEditorOverview`.
- Input (from `Config/DefaultInput.ini`): Enhanced Input already in use
  (`DefaultPlayerInputClass=/Script/EnhancedInput.EnhancedPlayerInput`,
  `DefaultInputComponentClass=/Script/LyraGame.LyraInputComponent`),
  `DefaultTouchInterface=None` — this is one of the mobile items to set
  deliberately in 5.8, not left at None if the phone build is wanted.
- `Source/LyraGame/` folders: AbilitySystem, Animation, Audio, Camera,
  Character, Cosmetics, Development, Equipment, Feedback, GameFeatures,
  GameModes, Hotfix, Input, Interaction, Inventory, Messages, Performance,
  Physics, Player, Replays, Settings, System, Teams, Tests, UI, Weapons,
  plus `LyraGame.Build.cs`, `LyraGameModule.cpp`, `LyraGameplayTags.*`,
  `LyraLogChannels.*`.
- Local `Plugins/` (source plugins shipped with the project, recompiled
  against the new engine — they are not binary-only): AsyncMixin,
  CommonGame, CommonLoadingScreen, CommonUser, GameFeatures, GameSettings,
  GameSubtitles, GameplayMessageRouter, LyraExampleContent, LyraExtTool,
  ModularGameplayActors, PocketWorlds, UIExtension.

### Plugin list: 5.3 (verified) → 5.8 (what to do with each)

Enabled in 5.3, keep enabled and recompile in 5.8 unless noted:
ActorPalette, AESGCMHandlerComponent, DTLSHandlerComponent,
GameplayAbilities, Gauntlet, CommonLoadingScreen, CommonConversation,
GameFeatures, ModularGameplay, ModularGameplayActors, EnhancedInput,
Volumetrics, DataRegistry, ReplicationGraph, SignificanceManager, Niagara,
Water, CommonUI, ControlFlows, GameSettings, CommonUser, CommonGame,
GameSubtitles, PocketWorlds, UIExtension, AsyncMixin, Metasound,
OnlineFramework, OnlineSubsystemEOS, OnlineServicesEOS,
OnlineServicesNull, OnlineServicesOSSAdapter, OnlineSubsystemSteam,
GameplayMessageRouter, SteamSockets, AssetReferenceRestrictions,
ModelingToolsEditorMode, GeometryScripting, AnimationLocomotionLibrary,
AudioModulation, AudioGameplayVolume, AudioGameplay, SoundUtilities,
AnimationWarping, MovieRenderPipeline, MoviePipelineMaskRenderPass,
AssetSearch, GameplayInsights, Spatialization, ShooterCore, ShooterMaps,
TopDownArena, FunctionalTestingEditor, ShooterExplorer, ShooterTests,
GameplayInteractions, SmartObjects, ContextualAnimation,
GameplayBehaviorSmartObjects, GameplayStateTree, GameplayBehaviors.

Windows-only in 5.3, keep Windows-only: D3DExternalGPUStatistics,
WinDualShock.

Disabled in 5.3, leave disabled unless you need that platform:
MagicLeap, MagicLeapMedia, MagicLeapPassableWorld, OpenXREyeTracker,
OpenXRHandTracking, OpenXRHMD, SteamVR, GearVR, LuminPlatformFeatures
(Lumin only), MLSDK, ResonanceAudio, RuntimePhysXCooking.

5.8 actions on the list:
- For every local plugin in `Plugins/`, update its `.uplugin`
  `EngineVersion` field to 5.8. Blueprint/content-only plugins load after
  that edit; C++ plugins still need a real compile against 5.8 — editing
  the manifest alone does not fix a binary-only plugin.
- For any third-party plugin not in this list, get its 5.8 build first.
  Do not carry a 5.3-only binary plugin into 5.8 and hope.
- Check the 5.8 plugin list in the Editor's Plugins window after the
  first open: any plugin the Editor reports as missing, renamed, or
  merged into the engine is a fix-it item, not something to ignore.

## 3. What 5.8 access Jay already has

No new purchase, no new sign-in, and no download was attempted here.
Access routes, in order of preference for this project:

1. **Epic Games Launcher, binary UE 5.8 (Windows/macOS) — preferred.**
   Install UE 5.8 from the Launcher library. UE 5.8 released 2026-06-17;
   hotfixes 5.8.1 / 5.8.2 / 5.8.3 / 5.8.4 followed. Pick one 5.8.x patch
   and standardise on it; do not mix patch versions between team machines.
2. **Fab — Lyra Starter Game for 5.8.** Epic's own learning page (Oct 2026)
   says Lyra "supports Unreal Engine versions 5.0 through 5.8", with
   Expanse and Convolution, scalability from mobile to high-end PC, and
   cross-play via Epic Online Services. This is the cleanest source for a
   5.8 Lyra: claim/add it in Fab, create the project from it, and you get
   the 5.8 Lyra Content that GitHub source builds deliberately do not
   include. Whether it is already claimed in Jay's Fab library is NOT
   verified here — that is Jay's sign-in step, never a password in chat.
3. **Source — mhvnsnt/UnrealEngine fork, `release` branch.** The fork's
   `release` branch always tracks the current official release; at the
   last check that was 5.8. Confirm the branch/version file at conversion
   time — do not assume it, and do not re-create the fork (it already
   exists). Source build on Linux: `Setup.sh` (18+ GiB binaries) +
   compile; disk is fine (147 GB free) but 7.7 GB RAM is tight, and it was
   NOT attempted. Note: Lyra *code* lives under
   `Samples/Games/Lyra/` in this fork, but Lyra *Content/* is NOT in
   GitHub by Epic's design — it must still come from route 1/2 above.
4. **Legendary CLI (Linux fallback, own Epic account only).** Open-source
   Epic client: `legendary auth` → `legendary list --include-ue` →
   `legendary install Lyra_<version>`. It only downloads content the user
   owns or has claimed free. It is not a piracy tool, and it does not
   replace the Launcher for the Editor itself.
5. **Aura AI on 5.8:** Aura 1.2.4 is Windows/macOS only (no Linux
   installer). On Windows it supports UE 5.4–5.8; on macOS (Apple Silicon)
   UE 5.7–5.8 only. So a 5.8 Windows Editor is the Aura-compatible target.
   Aura does not do the Lyra conversion by itself — the Editor conversion
   below is still the step.

## 4. The industry-standard upgrade path — step by step

### Path A (recommended for this fork): fresh 5.8 Lyra + merge your game

Use this if `mhvnsnt/Lyra` is essentially stock Lyra (no large custom
game code of your own inside LyraGame yet). It avoids five version jumps
of accumulated breakage:

1. Keep `mhvnsnt/Lyra` (5.3) untouched. Tag/branch it, e.g. `lyra-5.3-keep`.
2. In the Launcher/Fab, create a **new, blank Lyra Starter Game project
   on UE 5.8** in a different folder. This is your `lyra-main-5.8`:
   blank, no changes, only official Epic 5.8 Lyra.
3. Put your game work in a separate layer on top of it (the X157
   three-branch pattern used by Lyra developers): `lyra-main` (blank
   Epic Lyra) → `lyra-custom` (minimal required changes only, e.g.
   `LYRAGAME_API` exports) → `your-game` (your `.uproject` changes, your
   Game Feature Plugins, your content). Change Lyra Core as little as
   possible — every custom change is a merge you must redo next upgrade.
4. Migrate your own content (not Epic's) from the 5.3 project into the
   5.8 project with the Editor's Migrate tool, one Game Feature at a
   time, testing after each.
5. Run the test pass in §6. Only then retire the 5.3 copy from active
   use (never delete it — it is the rollback).

### Path B (only if the 5.3 fork has custom game code worth preserving):
convert the copy, one version at a time if possible

Epic forum guidance for multi-version jumps: upgrading one version at a
time is generally safer than jumping several versions at once, because
you can fix each version's breakage separately. For 5.3 → 5.8 that is
5.3 → 5.4 → 5.5 → 5.6 → 5.7 → 5.8, which is slow — which is exactly why
Path A is recommended for a stock fork.

If you still choose Path B, the per-step loop is:

1. Commit everything. Clean working tree. New branch, e.g.
   `feature/ue58-migration`. Never upgrade on `main`.
2. Copy the whole project folder to a new folder. This copy is the only
   thing the new Editor ever touches.
3. Delete generated caches from the copy: `Binaries/`, `Intermediate/`,
   `Saved/`, `.vs/`, `*.sln`. Do not delete `Content/`, `Config/`,
   `Source/`, or the `.uproject`.
4. Right-click the copy's `.uproject` → **Switch Unreal Engine version…**
   → pick the UE 5.8 install (browse with `...` if it is not listed) →
   **Generate Visual Studio project files**.
5. Open the copy in the UE 5.8 Editor. When prompted, choose **Open a
   Copy** if the Editor offers it again — never Convert In Place on an
   original. The Editor updates `EngineAssociation` to `"5.8"`, migrates
   assets, and re-saves binary assets (first open is slow; this re-save
   is required and is why you cannot go back to 5.3 afterwards).
6. Compile. Fix every error before touching content. Work through the
   checklist in §5, oldest version first.
7. Open and re-save the maps and Blueprints you actually ship (FrontEnd,
   Expanse, Convolution, your game maps). Re-save is not optional for
   binary assets after an engine update.
8. Re-cook for your targets (Windows, then Android/iOS for the mobile
   build). A full re-cook is expected — 5.8 changed the cook incremental
   version, which invalidates old packages.
9. Run the test pass in §6. If it fails and cannot be fixed in a day,
   stop, keep the 5.3 original, and fall back to Path A.

## 5. Breaking-change checklist, 5.3 → 5.8

Read the release notes for each version in order. The items below are
the ones that hit Lyra-style C++ projects hardest. Items marked
[VERIFY IN EDITOR] must be confirmed by the compile log, not assumed
from this list — this list is a checklist, not a proof.

### 5.3 → 5.4
- GameplayEffect settings moved into GE Components in 5.3
  (`UTargetTagsGameplayEffectComponent`, `UImmunityGameplayEffectComponent`,
  etc.). Any Lyra ability still setting those values the old way needs
  the component form.
- Array bool-shrink overloads added: `Arr.Pop(false)`,
  `RemoveAt(i, 1, false)`, `SetNum(n, false)` — later versions warn on
  these; fix to `EAllowShrinking::No` when warned.
- Mover plugin arrives as experimental. Do NOT switch Lyra movement
  from CharacterMovementComponent to Mover during the upgrade — that is
  a separate project decision, and Lyra's movement is CMC-based.
- `IWYUSupport`: `bEnforceIWYU = true` in Build.cs is the old form;
  the current form is `IWYUSupport = IWYUSupport.Full` (since 5.2).

### 5.4 → 5.5
- **GAS: `EGameplayAbilityInstancingPolicy::NonInstanced` REMOVED.**
  Use `InstancedPerActor`. Any Lyra ability using NonInstanced will not
  compile — this is a must-fix, not a warning.
- Direct `AbilityTags` access deprecated: use `GetAssetTags()` /
  `SetAssetTags()` in the constructor.
- Net replication setters: direct `NetUpdateFrequency = X`,
  `MinNetUpdateFrequency = X`, `NetCullDistanceSquared = X` replaced by
  `SetNetUpdateFrequency()` / `SetMinNetUpdateFrequency()` /
  `SetNetCullDistanceSquared()` (plus getters).
- Online session: `OnSessionParticipantsChanged` (deprecated in 5.2)
  removed in 5.5 → `OnSessionParticipantJoined` /
  `OnSessionParticipantLeft`. Hits any custom session code; Lyra's
  CommonUser/OnlineServices path must be checked.
- Online Services (OSSv2) config: `bUseOnlineServicesV2` deprecated in
  5.5 (see 5.6 entry below for the replacement). Lyra is Epic's OSSv2
  example via CommonUser, so this config is Lyra-relevant, not generic.

### 5.5 → 5.6
- Online Services config replacement takes effect: comment out
  `bUseOnlineServicesV2` and use
  `[/Script/Engine.OnlineEngineInterface]`
  `ClassName=/Script/OnlineSubsystemUtils.OnlineServicesEngineInterfaceImpl`.
  [VERIFY IN EDITOR against the 5.8 log warning text.]
- Plugin manifests: `WhitelistPlatforms` → `PlatformAllowList` (seen in
  OSS plugin upgrades for 5.6; check any Lyra plugin `.uplugin` still
  using the old key). `DriverClassName` parameters require the `/Script/`
  prefix from 5.6 on.
- Bool array overloads now warn for game code — fix to
  `EAllowShrinking::No`.
- Lyra-specific community reports for 5.6: AI animations breaking into
  T-pose sliding on child classes — test AI/anim Blueprints explicitly
  in §6, do not assume locomotion survives untouched.

### 5.6 → 5.7
- Replication (Iris): `AActor::BeginReplication()` / `EndReplication()`
  overrides → `OnReplicationStartedForIris` / `OnStopReplicationForIris` /
  `FillReplicationParams`. Lyra uses Iris (see `DefaultEngine.ini`
  Iris filter configs), so check any custom replication overrides.
- GAS: direct `StackingType` access deprecated → `GetStackingType()`;
  replicated loose-tag containers deprecated → `AddLooseGameplayTag(Tag,
  Count, EGameplayTagReplicationState::...)`.
- `FindObject<T>(Outer, Name, true)` / `StaticFindObject(..., bExactClass)`
  → `EFindObjectFlags::ExactClass`.
- Lyra-specific community report for 5.7: input aim sensitivity broken
  after upgrade — test aim sensitivity explicitly in §6.
- C++ target files: update `DefaultBuildSettings` toward the current
  version at each step; do not leave a 5.3-era Target.cs in a 5.8 build.

### 5.7 → 5.8 (the final step)
- **Build files (must-fix for a clean 5.8 compile):**
  `DefaultBuildSettings = BuildSettingsVersion.V7;`
  `IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;`
  in both `[Project]Target.cs` and `[Project]Editor.Target.cs`.
- **Toolchain:** newer MSVC toolset required for C++ projects on
  Windows; install the exact VC++ Redistributables Epic ships with the
  5.8 installer, and use Visual Studio 17.10+. C++20 is the default;
  format strings are compile-time checked in 5.8 — fix any bad format
  string the compiler now rejects.
- **Input:** Raw Input plugin DEPRECATED in favour of the Game Input
  for Windows plugin; Enhanced Input "combo trigger" DEPRECATED
  (reported unreliable, can corrupt mapping contexts — avoid it);
  `FInputDeviceScope` DEPRECATED → thread-safe `FInputDeviceRegistry`.
  Lyra already uses Enhanced Input, so the combo-trigger and
  device-scope items are the ones to grep for, not a legacy-input rewrite.
- **Removed deprecated APIs:** 5.8 removes several long-deprecated APIs
  (e.g. `TExternalMutex`/`FExternalMutex`, `FRefCountBase`,
  `FThreadSafeRefCountedObject`, and other previously-marked-deprecated
  symbols). Any Lyra/custom code still calling a deprecated symbol from
  5.3–5.7 will now fail to compile or link — the compiler message names
  the replacement; follow it, do not suppress it.
- **Legacy input:** `BindAxis` / `BindAction(FName, ...)` and project
  Action/Axis mappings have been deprecated since 5.1. Lyra 5.3 already
  uses Enhanced Input, but any custom code still on legacy bindings
  must move to `UInputAction` + `UInputMappingContext` +
  `UEnhancedInputComponent::BindAction`.
- **Other long-standing deprecations that become errors if still used:**
  `IsPendingKill()` / `MarkPendingKill()` → `IsValid()` /
  `MarkAsGarbage()`; `FindObject<T>(ANY_PACKAGE, Name)` →
  `FindFirstObject<T>(Name, EFindFirstObjectOptions::NativeFirst)` or a
  full path; `GetLastTickGameTime` deprecated in 5.8.
- **5.8 is the last planned UE5 major release** (June 2026; 5.9 held only
  as an option, UE6 targets Early Access end of 2027). Upgrading to 5.8
  is therefore the last UE5 upgrade this project should need — fix the
  deprecation warnings during this upgrade instead of carrying them
  into a future UE6 migration.
- **Mobile in 5.8:** Epic highlights mobile workflow enhancements,
  Android onboarding/setup improvements, and a lighter Lumen for
  60 fps targets. These are gains to test, not automatic wins — re-profile
  the Android build after the upgrade (§6).

### Lyra-specific, every version
- Change Lyra Core as little as possible. Each custom Lyra change is a
  merge cost at the next upgrade (X157 three-branch method, §4 Path A).
- Re-save assets after every engine-version step. Skipping re-saves
  causes long Editor startup and stale-asset bugs that look like
  upgrade breakage but are not.
- CommonUI: Lyra's UI uses CommonUI activatable widget stacks and
  `GetDesiredInputConfig()` — do not reintroduce manual `SetInputMode*`
  calls during the upgrade.
- Modular Gameplay / Game Features: Lyra experiences are Game Feature
  Plugins. A Game Feature that fails to load in 5.8 blocks its whole
  experience — check the Game Features log first if a mode does not start.

## 6. Test pass — the upgrade is not done until all of these pass

1. Project opens in UE 5.8 Editor with no fatal errors; `EngineAssociation`
   reads `"5.8"`.
2. Full C++ compile succeeds with no errors (warnings logged and fixed
   or explicitly accepted, not ignored silently).
3. FrontEnd map opens: `L_LyraFrontEnd`, main menu, settings, mode select.
4. Expanse (team deathmatch) plays start to finish: spawn, move, shoot,
   score, end-of-match, return to menu.
5. Convolution (control point) plays start to finish on the same list.
6. Input: keyboard/mouse, gamepad, and — for the mobile build — touch:
   virtual joystick, action buttons, aim sensitivity (the reported 5.7
   regression area), and the mobile settings presets.
7. AI / locomotion: no T-pose sliding on child classes (the reported
   5.6 Lyra issue area).
8. Online: EOS session create/join in a local test, or a documented
   decision to test online later with a reason — not a silent skip.
9. Cook + package for Windows, then for Android (mobile target):
   package succeeds, game launches on the target, no missing Content.
10. Performance spot-check on the mobile target vs the 5.3 build's
    known numbers (if none exist, record the 5.8 numbers as the new
    baseline — do not claim "faster" without numbers).

## 7. Rollback

- The 5.3 original is never overwritten. If the 5.8 copy fails its test
  pass, development continues on 5.3 and Path A (fresh 5.8 Lyra + merge)
  is tried instead.
- Git: keep `lyra-5.3-keep` (or the 5.3 tag) until the 5.8 build has
  passed §6 and shipped at least one internal test build. Deleting the
  5.3 copy before that point removes the only known-good version.
- Binary assets saved in 5.8 cannot be opened in 5.3. Never copy a
  5.8-saved `.uasset` back into the 5.3 project.

## 8. What still needs a Windows Editor (not done here)

1. Install UE 5.8 (Launcher) + claim Lyra Starter Game in Fab if not
   already in Jay's library (Jay's Epic sign-in step).
2. Path A: create the blank 5.8 Lyra project, or Path B: copy + convert
   the 5.3 fork, following §4.
3. Fix the §5 compile errors, in version order, with the compiler log
   as the authority — this checklist does not replace that log.
4. Re-save assets, re-cook, run the §6 test pass, including Expanse,
   Convolution, aim sensitivity, AI locomotion, and the Android/mobile
   package.
5. Only after §6 passes: decide whether Aura 1.2.4 is installed on that
   same Windows machine (Aura supports UE 5.4–5.8 on Windows) and run
   the first Aura task on the 5.8 project.

## Sources used

- Epic Unreal Engine 5 Migration Guide (via mirror of Epic docs):
  "Open a Copy" workflow, "Convert in-place ... may lead to data
  corruption and data loss", "Once you update a project to a newer
  version ... you won't be able to open it in an older version."
  https://github.com/reduxst/ue5.6-markdown-docs/blob/HEAD/What's_New/Unreal%20Engine%205%20Migration%20Guide.md
- Epic Developer Community, "Process of upgrading projects":
  "open ... select your existing project ... click Open ... We
  recommend that you choose 'Open a copy.'", "upgrading one Engine
  version at a time ... is generally safer", skim release notes per
  version. https://forums.unrealengine.com/t/process-of-upgrading-projects/59987
- Epic Developer Community, "Upgrading to the Latest Engine Release"
  (Lyra example): install the new engine, download/install the new
  Lyra Starter Game sample matching the new engine to a different
  directory for comparison, compile, fix deprecation warnings.
  https://forums.unrealengine.com/t/upgrading-to-the-latest-engine-release/1602313
- X157 Dev Notes, "Upgrading the Lyra Core in your Existing Lyra Game":
  three-branch method (blank lyra-main, minimal lyra-xist, your game),
  change Lyra Core as little as possible, re-save assets on engine
  update. https://x157.github.io/UE5/LyraStarterGame/Upgrading-Lyra-Core/
- X157 Dev Notes, Online Services: `bUseOnlineServicesV2` deprecated
  in 5.5, replaced in 5.6 by
  `ClassName=/Script/OnlineSubsystemUtils.OnlineServicesEngineInterfaceImpl`.
  https://x157.github.io/UE5/OnlineServices/
- 5.7 → 5.8 migration notes: BuildSettingsVersion V7,
  IncludeOrderVersion Unreal5_8, newer MSVC toolset, purge Binaries/
  Intermediate/Saved/.vs/*.sln, Switch Unreal Engine version, Generate
  Visual Studio project files, clean working tree + migration branch.
  https://jakubpradeniak.com/posts/dev-notes/migrating-unreal-engine-5-8-cpp-project/
- 5.7 → 5.8 practical guide: "no hard breaking changes" for 5.7→5.8
  alone, deprecation warnings + newer MSVC, plugin `.uplugin`
  EngineVersion edit works for Blueprint/content plugins but not for
  binary-only C++ plugins, "Do not upgrade in place."
  https://www.strayspark.studio/blog/unreal-engine-5-7-to-5-8-upgrade-guide-2026
- UE 5.0–5.8 version notes (API table): NonInstanced removed 5.5,
  AbilityTags deprecated 5.5, StackingType deprecated 5.7, Net setters
  5.5, EAllowShrinking 5.4/5.6, legacy input deprecated 5.1, C++20 +
  compile-time format strings 5.8, GE Components 5.3.
  https://github.com/officialveron9-dotcom/claude-gamedev-skills/blob/HEAD/plugins/unreal-engine/skills/ue5-version-notes/SKILL.md
- UE 5.8 API deep search (from Epic 5.8 release notes): Raw Input
  deprecated → Game Input for Windows, Enhanced Input combo trigger
  deprecated, FInputDeviceScope → FInputDeviceRegistry, Game Input
  redistributable packaging.
  https://github.com/theheavenlyd3mon/unreal-engine-obsidian/blob/HEAD/Research/UE58_API_DeepSearch.md
- Epic learning, Oct 2026: Lyra "supports Unreal Engine versions 5.0
  through 5.8", Expanse + Convolution, mobile-to-PC scalability, EOS
  cross-play; UE 5.8 mobile workflow enhancements.
  https://www.unrealengine.com/learning/octobers-epic-learning-content-mobile-development-in-unreal-engine
- Ludus README: Lyra Content not in GitHub source, must come from
  Launcher/Fab; Launcher does not run on Linux.
  https://github.com/jpvelasco/ludus/blob/HEAD/README.md
- UE 5.8 release timing: 2026-06-17, last planned UE5 major release,
  hotfixes to 5.8.4 (Oct 2026) — via search results for 5.8 release
  notes and version history, cross-checked across sources above.
