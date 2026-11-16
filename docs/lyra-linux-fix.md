# Lyra on Linux — the fix, and the exact blocker

Date: 2026-11-02. Status: RESEARCH + PREP ONLY. No Lyra Content downloaded, no Editor run, no full Lyra game built. Nothing copied from a paid game. Nothing pushed to GitHub by this task.

## The fork — CONFIRMED, do not re-create it

- Fork: `mhvnsnt/UnrealEngine`, a fork of `EpicGames/UnrealEngine`, release branch.
- Verified via the GitHub App (MCP) on 2026-11-02, fork ref `5c8218317fef6a696c1220fe597635fee1ba96d4`:
  - `Samples/Games/Lyra/Lyra.uproject` — EXISTS, 5,695 bytes, modules `LyraGame` (Runtime) + `LyraEditor` (Editor), `EngineAssociation` empty (version follows the release branch, not pinned in the file).
  - `Samples/Games/Lyra/README.md` — EXISTS, and says it in plain words: when downloading Lyra source from git, the content folders are NOT included; download the content from the Unreal Marketplace through the Epic Games Launcher, then copy the `Content` folder (and any other folders named `Content`) into the project.
  - `Samples/Games/Lyra/Config/DefaultEngine.ini` — EXISTS.
  - `Samples/Games/Lyra/Source/LyraGame/LyraGame.Build.cs` — EXISTS (`class LyraGame : ModuleRules`).
  - `Samples/Games/Lyra/` directory listing — Build, Config, Lyra.uproject, Platforms, Plugins, README, Source. **No `Content/` directory is listed.**
- What did NOT exist: `EpicGames/LyraStarterGame` as a GitHub repo (404 via MCP) and `Samples/Games/Lyra/LyraStarterGame.uproject` (that filename is wrong — the real file is `Lyra.uproject`).
- Direct unauthenticated `git clone https://github.com/mhvnsnt/UnrealEngine.git` FAILS on this VM (`could not read Username`) because this fork is Epic-restricted/private — it is reachable through the GitHub App, not through an anonymous clone. Do not treat that clone failure as "the fork does not exist".

## Lyra verdict

- **Lyra code: PRESENT** in the fork, under `Samples/Games/Lyra/` (Source, Config, Plugins, Build, Platforms, .uproject).
- **Lyra Content: ABSENT in the engine-fork sample copy** — no `Content/` in `mhvnsnt/UnrealEngine/Samples/Games/Lyra/`, by Epic's own design (see its README above). Lyra Content is maps, characters, weapons, UI art — the part that makes Lyra actually playable.
- **CORRECTION / ADDENDUM, verified 2026-11-02 after the first verdict:** Jay ALSO has a standalone Lyra project repo, `mhvnsnt/Lyra` (public fork, ref `6ad14d62…`), and that repo DOES have Content. Verified: `Lyra.uproject` with `EngineAssociation: "5.3"`, README ("Lyra Starter Game… Expanse (team deathmatch) and Convolution (control point)… Manny and Quinn… UE-Only Content - Licensed for Use Only with Unreal Engine-based Products"), and `Content/` containing Audio, Characters, Environments, Weapons, UI, Input, Effects, GameplayEffects, System, Tools, Legal, Localization, plus `B_LyraGameInstance.uasset` and `B_LyraGameMode.uasset`. So the Content problem is solved by pointing at `mhvnsnt/Lyra` (UE 5.3), NOT by downloading Content into the engine-fork sample. That also explains the phone trouble: Lyra is a UE sample project, not a phone app.
- **Licence consequence of that correction:** Lyra Content is UE-Only. It stays inside Unreal Engine-based products only. It is NEVER copied into the Physique Lab PWA/web lab. The PWA in this task uses Western Heart GLBs, not Lyra assets.
- **Version consequence:** `mhvnsnt/Lyra` is UE 5.3, while the engine fork's release branch is the current release (5.8 in the parent's plan). Jay's decision, not assumed here: (a) use `mhvnsnt/Lyra` as-is with a UE 5.3 engine, or (b) upgrade that Lyra project to 5.8 (Epic's upgrade path, NOT attempted here). Do not mix the 5.3 Lyra Content with a 5.8 engine and call it working.
- **Editor runnable on this Linux VM: NO, not yet.** Blockers, both real: (1) no Unreal Editor build at all here — a Linux source build needs Setup.sh (18+ GiB binaries) + GenerateProjectFiles + a native compile, possible on disk (147 GB free) but tight on RAM (7.7 GB) and NOT attempted here; (2) the Lyra project itself has not been opened in any Editor in this task. Aura is a separate blocker: Aura 1.2.4 has no Linux installer (Windows/macOS only).

## The legitimate Linux route (no mirror, no bypass)

Epic Launcher does not run on Linux. The two legitimate routes are:

### Route A — Legendary CLI (Linux, open source, own-account only)

Legendary (`legendary-gl`, https://github.com/derrod/legendary) is an open-source command-line client for the Epic Games Store. It downloads ONLY content the user already owns or has claimed for free. It is not a piracy tool and it cannot get Lyra if Jay has not claimed it.

Exact steps, in order (run on this Linux VM, Epic sign-in is Jay's step). Note: `legendary-gl` is NOT installed on this VM yet (checked 2026-11-02: pip3 present, legendary-gl not found) — step 1 is a fresh install, no Epic auth has been attempted here:

1. Install Legendary:
   ```
   pip install legendary-gl
   # or: download the latest release binary from the Legendary GitHub releases page
   ```
2. Authenticate with Jay's own Epic account (do NOT ask for a password in chat; the browser/Epic sign-in flow is Jay's step):
   ```
   legendary auth
   ```
   This opens a browser, Jay signs into Epic, and pastes back the authorization code Legendary shows. If Epic asks for a verification code, stop and report exactly what it asked — do not try another account.
3. List owned Unreal content and find Lyra:
   ```
   legendary list --include-ue | grep -i lyra
   ```
   Note the exact App name, e.g. `Lyra_5.8` if a 5.8 build exists, otherwise the matching version for the fork's release branch. Do NOT assume `Lyra_5.8` exists — use the version the list actually shows.
4. Claim Lyra first if it is not in the list: Jay signs into Epic / Fab on the web, claims the free "Lyra Starter Game" for the matching engine version, then re-runs the list step.
5. Download it:
   ```
   legendary install <App name from step 3>
   # e.g. legendary install Lyra_5.8  — only if that exact App name was listed
   ```
6. Copy Content into the fork's Lyra project:
   ```
   cp -r <legendary install dir>/Content <fork>/Samples/Games/Lyra/Content
   # plus any other folders named Content from the downloaded project
   ```
7. Only then is Lyra complete: Source + Config (from the fork) + Content (from Epic, via Legendary). Until step 6 finishes, every claim must stay "Lyra code present, Content missing".

### Route B — One-time Windows/macOS Launcher download (the fallback)

1. On a Windows or macOS machine with the Epic Games Launcher, sign into the same Epic account, claim Lyra Starter Game (free) for the matching engine version, Create Project.
2. Copy that project's `Content/` folder (and any other `Content/` folders) to `Samples/Games/Lyra/Content/` in the fork.
3. That is the same end state as Route A. It is the fallback if Legendary auth fails on Linux.

### Do NOT use

- Third-party Lyra mirrors (e.g. Bulkhead's Lyra_5_4 fork found in web search): their own notes say content folders are NOT included, so they do not solve the Content problem, and their licence/origin for a re-uploaded Epic sample is unclear. Excluded as a source.
- Any "Lyra download" site, torrent, or repack: not Epic, not Jay's library, excluded.

## Exact blocker — what Jay must do

With the `mhvnsnt/Lyra` correction, the Legendary route is now the FALLBACK, not the only route:

1. **Decide the version: use `mhvnsnt/Lyra` as-is on UE 5.3, or upgrade it to 5.8.** That decision is Jay's — it was not made here.
2. If the engine-fork sample copy is used instead of `mhvnsnt/Lyra`: sign into Epic / Fab and claim Lyra Starter Game (free) if it is not already in his library, for the engine version matching the fork's release branch, then authorise Legendary on this VM or do the one-time Launcher download on Windows/macOS (Route B) and hand over the Content folder. No password in chat, no bypass, no other account.
3. Until an Editor actually opens a Lyra project (either repo, matching engine version), the honest status is: **Lyra code present, Lyra Content present in `mhvnsnt/Lyra` (5.3) but absent in the engine-fork sample, Lyra game not built, Editor not run here.**

## Lyra-pattern game-project shape (own project, not Lyra's game)

Built in `~/workspace/lyra-pattern/` (prep only, not an Unreal build):

- `PhysiqueLab.uproject` — own project skeleton, modelled on Lyra.uproject's plugin list (GameplayAbilities, GameFeatures, ModularGameplay, EnhancedInput, CommonUI patterns) but with Jay's game name, no Lyra shooter modules, no Lyra maps/weapons/characters shipped as Jay's game.
- `Config/DefaultEngine.ini` — skeleton: GameInstance/AssetManager startup pattern, Game Feature plugins enabled, Enhanced Input, no Lyra content paths (those resolve only after Content lands).
- `Source/PhysiqueLabGame/` layout — module + GameMode + Experience-manager pattern notes, mirroring Lyra's public structure (GameInstance, AssetManager, GameMode, ExperienceManagerComponent, GameFeaturePolicy) as a pattern, not copied Lyra code.
- `IK-Retarget-Map.md` — Manny/Quinn retarget, once per rig type (Rigify, Genesis, Mixamo, VRM), extra chains (tail, ears, hair, breast, butt, thigh, belly) hand-mapped per character, never forced onto Manny bones. Data file already in the project: `finish-everything/unreal/ik-retarget-map.json` (schema physique-lab.unreal-ik-retarget/1, PREP ONLY).
- **Not built:** no compiled Editor, no IK Rig / IK Retargeter asset created in-editor, no Chaos test, no Aura output, no Lyra Content, no Lyra maps/weapons/characters in Jay's project.

## What "100%" means for this item, honestly

- DONE here: fork verified, Lyra code location verified, Content absence verified from the fork's own README and directory listing, legitimate Linux route written step-by-step, own game-project shape written, retarget map referenced.
- NOT DONE: Lyra Content download (needs Jay's Epic claim + auth), Unreal Editor Linux build (needs Setup.sh + compile, RAM-tight, unattempted), Lyra game run, Aura install (Windows/macOS only).
- Do NOT claim "Lyra is wired 100%" until Content is present AND the Editor opens the project AND a Lyra-pattern level runs. Until then, this item is PARTIAL with a named blocker.
