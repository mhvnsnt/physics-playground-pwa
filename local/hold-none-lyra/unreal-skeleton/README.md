# Unreal skeleton — SKELETON ONLY, NOT A CONVERTED PROJECT

This folder will NOT open as a game. It has no Content/, no Binaries/,
no Lyra source, by design. It is the shape to check against the real
project in a real UE 5.8 Editor.

DO NOT copy `PhysiqueLab.uproject` over a Lyra project and call it upgraded.
Use Path A (`../lyra-5.8-path-a-plan.md`):
1. Keep `mhvnsnt/Lyra` 5.3 untouched, tagged `lyra-5.3-keep`.
2. Get a FRESH 5.8 Lyra from Fab / Launcher in a NEW folder (Fab claim
   still owed by Jay — NOT done on this Linux VM, NOT claimed here).
3. Open that fresh sample in the UE 5.8 Editor, compile, smoke-test.
4. Add our Game Features one at a time, in `GameFeatures.json` order.

Licence: Lyra content is UE-Only Content, licensed for use only with
Unreal Engine-based products. It stays in Unreal. It is NOT copied into
the PWA — the PWA menus are original pattern work in `../pwa-equivalent-ui/`.

Target-file notes (from the earlier runbook, to apply in the Editor, not here):
- `DefaultBuildSettings = BuildSettingsVersion.V7;`
- `IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;`
in both game and editor target files, under the 5.8 sample's own target names.
