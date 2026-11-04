# Physique Lab — Lyra-pattern game-project shape (PREP ONLY)

NOT a built Unreal project. NOT Lyra's game. No Lyra Content, maps, weapons, or
characters are included here, and no Unreal Editor has opened this project.

Layout mirrors Lyra's public structure as a pattern only:
- `PhysiqueLab.uproject` — modules PhysiqueLabGame (Runtime) + PhysiqueLabEditor (Editor), GameFeatures/ModularGameplay/EnhancedInput/CommonUI/Mass/StateTree/SmartObjects enabled.
- `Config/DefaultEngine.ini` — startup skeleton; AssetManager/GameInstance classes are set in-editor, not guessed here.
- `Source/PhysiqueLabGame/` — module layout note (GameMode, Experience manager, Game Feature policy) to be created in-editor.
- `Content/` — EMPTY on purpose. It is filled only by the legitimate Lyra Content route (Legendary or Launcher, see ../lyra-linux-fix.md) or by Jay's own content — never by a third-party mirror.
- IK retarget: see ../finish-everything/unreal/ik-retarget-map.json (PREP ONLY) — once per rig type to Manny/Quinn, extra chains hand-mapped per character.

Blockers: (1) Jay's Epic claim + Legendary auth for Lyra Content, (2) Unreal Editor build (Linux source build RAM-tight, unattempted; or Windows machine), (3) Aura is Windows/macOS only.
