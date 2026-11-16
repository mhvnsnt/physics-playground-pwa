// vrm-spring-to-jiggle.js — mapping STUB, NOT RUN.
// Input: a VRM 1.0 file's springBone list (root bone, stiffness, drag).
// Output: Physique Lab jiggle-chain entries, one per spring group.
// Rules:
//  1. Read the VRM file's own licence fields first; if the file forbids
//     this use, stop. A permissive repo licence does not clear a model.
//  2. Map by bone name via physique-bone-map.json, never by bone index.
//  3. These are STARTING values only — measure pendulum + bounce, then
//     the user confirms the profile in preview before it sticks.
//  4. VRM spring bones do NOT survive FBX export; Unreal must rebuild
//     these chains on the retargeted skeleton.
// STATUS: STUB ONLY. No VRM file has been run through this yet.
export function vrmSpringToJiggle(springGroups) {
  if (!Array.isArray(springGroups)) return [];
  return springGroups.map((g) => ({
    chain: g.name || g.rootBone || "unknown",
    rootBone: g.rootBone || null,
    startingStiffness: 60,
    startingDamping: 1.4,
    sourceStiffness: g.stiffness ?? null,
    sourceDrag: g.drag ?? null,
    measured: false,
    userConfirmed: false,
  }));
}
