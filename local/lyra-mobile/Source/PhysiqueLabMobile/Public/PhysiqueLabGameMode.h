// PhysiqueLabGameMode — SKELETON HEADER, not compiled.
// Pattern: Lyra GameMode + Experience Manager Component pattern (public docs).
// - GameMode does NOT hard-code rules. Rules come from the Experience Definition
//   selected in S04 (World / Fight / Lab / Life-sim / Expanse / Convolution).
// - OnExperienceLoaded is the ONLY gate to gameplay start (flow S01/S08).
// - Pawn Data comes from the Experience (Lyra modes: Manny/Quinn; our modes: roster
//   character via canonical bone map, once per rig type, extra chains hand-mapped).
// - Teams: only for Expanse/Convolution. World/Fight/Lab/Life-sim skip teams (flow S07).
