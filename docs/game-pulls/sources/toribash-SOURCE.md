# Toribash / Toribash Next — SOURCE
- Status: PULLED (spec data) — joint model + replay format documented from the game's own community spec.
- What: 20-joint state model (IDs, names, states 1 extend / 2 contract / 3 hold / 4 relax, separate L/R grips), NEWGAME rule fields (gravity, dismember/fracture thresholds, turn frames), replay (.rpl) event structure.
- From: Toribash Community forum, "Replay File Specification" post (forum.toribash.com) + Toribash 5.60 Lua notes (official Steam news). Mod Maker (.tbm) and Lua API are official game features.
- Route/license: official mod + Lua route inside a free-to-play game the boss owns on Steam. Game code proprietary — nothing extracted; the spec data is published documentation.
- Wiring: ../wiring/toribash-joint-map.json → body-physics.js drill slot + jiggle-engine chains.
- Follow-up (needs signed-in browser, parent to run): browse his Toribash Workshop/mod pages for community .tbm mods to study as drill presets.
