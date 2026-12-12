# Overgrowth — SOURCE
- Status: PULLED (open-source code, sparse) — src/ = README, LICENSE, Source/ (16 MB), HEAD 245fe4828631c84c0023d29d1525f5716ccb6106.
- What: Wolfire's official open-source release of the full game code (C++/CMake), incl. the character core: Source/Objects/riggedobject.* (physics-driven rigged character) and movementobject.* (its controller).
- From: github.com/WolfireGames/overgrowth (official repo).
- Route/license: Apache-2.0 for code (LICENSE in pull; Wolfire announcement 2022-04-21). Art/levels/data are NOT open and were NOT pulled — they come from his owned Steam copy only, inside that game's route.
- Wiring: ../wiring/overgrowth-active-ragdoll-rules.md → body-physics.js (always-on puppet/ragdoll blend rule).
