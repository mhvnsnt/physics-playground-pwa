// PhysiqueLabExperience — SKELETON HEADER, not compiled.
// An Experience is Lyra's configurable Game Mode/State (public docs):
//   Default Pawn Data + Experience Action Sets (HUD extension, component injection).
// Our Experiences (see S04, and Plugins/GameFeatures/*/FeatureSpec.json):
//   EXP_World, EXP_Fight, EXP_Lab, EXP_LifeSim, EXP_Expanse_LyraSample, EXP_Convolution_LyraSample.
// Each Experience lists: Pawn Data, Action Sets, default map (see Maps/MapSpecs.json),
// HUD layout (see WidgetSpecs W_HUD_*.json), and whether it needs online (only Lyra samples
// may need EOS; our four modes are local-first, no sign-in required).
// Loading is asynchronous. Gameplay starts ONLY on OnExperienceLoaded.
