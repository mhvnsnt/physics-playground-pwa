// CharacterWheelSubsystem — SKELETON HEADER, not compiled. Own code, GTA wheel PATTERN only.
// From character-wheel-living-world.md §3 + flow S06/S10:
// - Open: hold wheel button 250ms, or Models menu. Drag/tilt to slice, release to switch.
// - Switch flow: save outgoing character (position, facing, pose, activity, place, needs,
//   relationships, profile name, jiggle_confirmed) -> camera fly ~0.8s (0.3s fade if far)
//   -> control transfers -> outgoing character AI takes over immediately.
// - Roster save schema: physique-lab.roster-save/1 (whole roster, one file).
// - Missing model: row greyed out, "Model file missing", no switch, no crash.
// - Physics rule: selection NEVER auto-confirms a profile. jiggle_confirmed stays false
//   until Jay confirms in Lab preview.
// - NPC tick: near 2x/s, far 1x/5s; needs/positions still advance off-screen.
