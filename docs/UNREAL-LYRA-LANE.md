# Unreal + Lyra lane — status 2026-11-05 (verified, not assumed)

## Verified facts (GitHub API, 2026-11-05)
- `mhvnsnt/UnrealEngine` — private fork of EpicGames/UnrealEngine, branch `release`, `Engine/Build/Build.version` = **5.8.2**. Has `Samples/Games/Lyra` (Build, Config, Source, Plugins, Platforms) **without Content**.
- `mhvnsnt/Lyra` — public fork of johnlogostini/Lyra, `Lyra.uproject` EngineAssociation **5.3**, **with Content**. Commit 6ad14d6 (Oct 27, 2026, 12:46 PM CDT).
- Cloned for Unreal-only use to `/workspace/unreal/Lyra-5.3-UE-only` (outside this repo; 2,816 .uasset + 3 .umap). Lyra Content is UE-Only and is never copied into the PWA.

## Do not mix versions
- **Lyra sample (5.3 content):** open `/workspace/unreal/Lyra-5.3-UE-only/Lyra.uproject` with a UE **5.3** editor. Opening it in 5.8 is an engine upgrade, not "working" — follow `local/lyra-pattern/lyra-5.8-upgrade.md` in a copy.
- **Our game (PhysiqueLabMobile, 5.8):** `local/lyra-mobile/PhysiqueLabMobile.uproject` (EngineAssociation now `5.8`). Added this pass: `Source/PhysiqueLabMobile.Target.cs`, `Source/PhysiqueLabMobileEditor.Target.cs`, both `Build.cs`, and real `IMPLEMENT_PRIMARY_GAME_MODULE` / editor module `.cpp`. Not compiled yet.
  1. Build engine from `mhvnsnt/UnrealEngine@release` (Setup.sh → GenerateProjectFiles.sh → `make UnrealEditor`), or install UE 5.8 from Epic Launcher on Windows.
  2. Right-click the .uproject → Generate project files → build `PhysiqueLabMobileEditor`.
  3. Import characters: `UnrealEditor PhysiqueLabMobile.uproject -run=pythonscript -script="Scripts/import_physique_glb.py <glb>..."` (stock Interchange glTF import, each character keeps its own skeleton).
  4. Retarget to Manny/Quinn with IK Rig + IK Retargeter using `docs/ik-retarget-map.json` (once per rig type; extra chains hand-mapped).

## Pipeline wiring
Original .blend → official **Blender 5.2.0 LTS** (`source tools/blender5/blender_path.sh`; sha256 96f6c181…c48 verified) → `tools/blender5/original_first_check.py` → `bake_and_export.py` GLB → (a) PWA `examples/<name>/` + `content/models.json`, (b) Unreal via `import_physique_glb.py`.

## BLOCKED (real reasons)
- **No Unreal Editor on this box.** No UE build exists; the Linux box has ~12 GB free disk and 15 GB RAM after this pass — a UE 5.8 source build needs well over 100 GB and much more RAM. Needs Jay's Windows machine/Launcher or a bigger build host. Nothing here claims an Editor has opened these projects.
- 5.3 Lyra content vs 5.8 engine: Jay picks — run Lyra on 5.3, or upgrade a copy to 5.8.
