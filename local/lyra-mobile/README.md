# PhysiqueLabMobile — Lyra-Start, Our-Game-On-Top — Project Skeleton

STATUS: SKELETON + FLOW SPEC ONLY. NOT compiled, NOT run in Unreal Editor, NOT a game binary.
Unreal lane ONLY. Lyra Content is UE-Only. Nothing here is copied into the Physique Lab PWA/web lab.

## What this is
Own game project, modelled on Lyra's PUBLIC project shape (GameInstance/AssetManager startup,
Game Feature plugins, Experience definitions, CommonUI activatable widgets, Enhanced Input),
with Physique Lab on top: Models / Lab / Library / World, character wheel, Fight / Lab /
Life-sim / World modes, plus Lyra's Expanse + Convolution kept as labelled sample modes.

## What this is NOT
- NOT Lyra's game. No Lyra maps, weapons, bots, characters, or UI art are shipped here.
- NOT a runnable Editor build. There are no .uasset / .umap / compiled files in this skeleton.
  WidgetSpecs are JSON data, MapSpecs are JSON data, Source files are skeleton headers/cpp
  with the structure, not a compiled module.
- NOT a PWA copy of Lyra. Lyra Content never goes into the web lab.

## Version decision — OWED BY JAY, blocks all Editor steps
- Option A: use mhvnsnt/Lyra as-is on UE 5.3 (that fork's EngineAssociation is 5.3, and it
  DOES contain Content: Audio, Characters, Environments, Weapons, UI, Input, Effects, etc.).
- Option B: upgrade that Lyra project to 5.8 (Epic upgrade path, unattempted here).
Do NOT mix 5.3 Lyra Content with a 5.8 engine and call it working.
Engine-fork sample copy (mhvnsnt/UnrealEngine/Samples/Games/Lyra/) has Source/Config/Plugins
but NO Content/ — that copy alone is not a playable Lyra game.

## Build steps (Windows Editor, Jay's step)
See lyra-mobile-game-flow.md, "Build steps" section. In short: decide version, open the
matching Windows Editor, create Jay's game as a SEPARATE project from this skeleton (do not
overwrite mhvnsnt/Lyra), create UMG widgets from Content/UI/WidgetSpecs/*.json, maps from
Content/Maps/MapSpecs.json, Game Features from Plugins/GameFeatures/*/FeatureSpec.json,
set startup map + GameInstance/AssetManager + Experiences, then phone-test at Low preset first.

## Files
- PhysiqueLabMobile.uproject — own project file, Lyra-pattern plugins.
- Config/ — DefaultEngine / DefaultGame / DefaultInput, Android + iOS preset defaults.
- Source/PhysiqueLabMobile/ — skeleton module, GameMode, Experience, CharacterWheel.
- Content/UI/WidgetSpecs/ — one JSON spec per screen S00-S17.
- Content/Maps/MapSpecs.json — level list (names, not .umap files).
- Plugins/GameFeatures/*/FeatureSpec.json — Fight, Lab, LifeSim, World, CharacterWheel.

## Standing rules carried into this project
- Physics profiles are NEVER auto-applied. Jay confirms per character in Lab preview.
- No online sign-in required for local World/Fight/Lab/Life-sim play.
- No paid/closed game files. Patterns only, never files.
- Mobile first: touch targets >=48dp, presets Low/Medium/High, local-first, safe areas.
