# Lyra 5.8 upgrade skeleton — SKELETON ONLY, NOT A CONVERTED PROJECT

This folder is NOT a converted Lyra project. It will NOT open as a game.
It is the shape of the upgraded .uproject + Config changes to apply in a
real UE 5.8 Editor, following ~/workspace/lyra-5.8-upgrade.md.

What is real here:
- EngineAssociation changed 5.3 -> "5.8"
- The full 5.3 plugin list from mhvnsnt/Lyra, carried over, with the
  5.8 notes (Windows-only plugins kept Windows-only, disabled plugins
  kept disabled)
- Config change notes for the Online Services 5.6 replacement and the
  5.8 build settings

What is NOT here, by design:
- No Lyra Content/ (UE-Only, must come from Fab/Launcher for 5.8)
- No compiled Binaries/, no converted .uasset files
- No Source/*.cpp/.h from Lyra (those come from the fresh 5.8 Lyra
  sample or from the converted copy, after the compiler log is fixed)

Do NOT copy this skeleton over mhvnsnt/Lyra and call it upgraded.
Use Path A in the runbook: blank 5.8 Lyra from Fab + your game layer
on top. Use Path B only if the 5.3 fork has custom game code worth
preserving, and then only on a COPY.
