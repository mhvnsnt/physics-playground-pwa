# Overgrowth — active ragdoll rules (from the pulled open source)

**Pulled:** `game-pulls/overgrowth/src` — Wolfire's official open-source repo (Apache-2.0, code only; game data stays commercial and the boss owns a copy). Sparse pull: README/LICENSE + `Source/` (16 MB). The character core is `Source/Objects/riggedobject.*` (the rigged, physics-driven character) and `Source/Objects/movementobject.*` (the controller that walks/fights it) — start there, not in the engine folders.

## The rules worth wiring into our stack

1. **One object is both puppet and ragdoll.** Overgrowth doesn't switch between an "animated mode" and a "ragdoll mode" — the rigged object is always physics-driven and the controller applies forces/torques to move it. Our equivalent: `body-physics.js` already runs one always-on layer; the rule to adopt is *never* a hard animated/ragdoll switch — blend weights, not modes. (This matches how our Western Heart fighters' clips + chains already coexist.)
2. **Control = joint torques toward target poses.** The movement object steers by driving joints, so a character can be knocked off-pose and recover continuously. Our Toribash drill map (`toribash-joint-map.json`) uses the same idea; Overgrowth is the proof it works at full-game scale, in real time, with combat.
3. **Impacts change the controller's state, not the skeleton's ownership.** Hit hard → the controller loosens (our "relax" state), balance targets widen, recovery takes time. Wire-up: a hit-force input to the drill/pose layer that temporarily scales chain stiffness down — our measured caps already bound how far it can go.
4. **Animation is a target generator, not a player.** Clips propose poses; physics disposes. Our mocap slot already sits in that position in the step order — keep it there.

## What to read in the pulled code (in order)
- `Source/Objects/riggedobject.h/.cpp` — how the rig is built and simulated.
- `Source/Objects/movementobject.h/.cpp` — the controller: locomotion, combat, recovery.
- Then `Source/Game/` for how levels talk to characters.

**License note:** Apache-2.0 for the code (LICENSE in the pull). Assets/levels are NOT in this pull and are not open — do not fetch them from the repo; they come from his owned copy if ever needed, inside that game's own mod route.
