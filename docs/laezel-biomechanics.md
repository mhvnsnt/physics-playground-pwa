# Lae'zel — biomechanics systems (own-build, private lab only)

## Texture — still blocked for real textures, procedural fallback only
- Checked again this job: Lae'zel.zip on disk is 357,197,367 B and contains
  ONLY `Lae'zel.blend`. No texture folder, no separate texture pack listed
  on the same SmutBase page (that page lists only Laezel.zip and
  Laezel_FUTA.zip; the FUTA zip is NOT wired, awaiting Jay's choice).
- Local inventory: no other Lae'zel texture source found.
- Result: **real textures remain BLOCKED, not repaired, not faked.**
- Fallback in the demo: "Procedural skin" = an own-built colour
  (#c98a6b) + roughness shader, with wetness roughness 0.6 -> 0.02 and a
  flush emissive tint scaled by engorgement. It is labelled PROCEDURAL
  in the demo. Clay (grey, roughness 0.9) is the other mode.
- Never present procedural clay/colour as her real textures.

## Insides / organs — own-build proxies, NOT scans, NOT game files
Cutaway / X-ray view toggle only, OFF by default, normal view unchanged.
Each proxy is a simple ellipsoid (or disc for pelvic floor), anchored to
a verified Lae'zel GLB bone, with a volume proxy and a deformation response.
Volumes are 4/3*pi*a*b*c from the listed radii (model-space, relative).

| Organ proxy | Anchor bone | Radii | Volume proxy | Function (system level) | Deformation |
|---|---|---|---|---|---|
| heart | chestUpper | 0.09, 0.11, 0.08 | 0.00332 | pulse source | heartPulse x 0.08 |
| lung_L | chestLower | 0.10, 0.16, 0.08 | 0.00536 | breath volume | breath |
| lung_R | chestLower | 0.10, 0.16, 0.08 | 0.00536 | breath volume | breath |
| liver | abdomenUpper | 0.13, 0.07, 0.09 | 0.00343 | volume proxy | small pulse + breath |
| stomach | abdomenUpper | 0.09, 0.07, 0.07 | 0.00185 | volume proxy | breath |
| intestines | abdomenLower | 0.14, 0.10, 0.09 | 0.00528 | volume proxy | small pulse + engorgement |
| bladder | pelvis | 0.07, 0.06, 0.06 | 0.00106 | fluid volume proxy | fluid volume S |
| uterus_ovaries | pelvis | 0.06, 0.05, 0.05 | 0.00063 | pelvic organ proxy | pelvicPulse |
| pelvic_floor | pelvis | 0.12, 0.03, 0.10 (disc) | 0.00151 | pelvic floor muscle group | pelvicPulse x 1.2 |

## Biomechanics / fluids / pulse — system parameters
All parameters are simulation tunables, stated at system level. Heart and
breath ranges are general adult resting ranges from public knowledge,
not a clinical measurement of any person.

- State machine (reused, unchanged): saturation S, dS/dt = -0.10*S +
  0.50*I*(1-S), clamped 0..1. Heat H = 37 + 3.5*S^2, 37..40.5 C.
- Heartbeat: resting range 60-100 bpm in general; this system uses
  72 bpm at S=0 rising to 100 bpm at S=1. Pulse wave is a systolic-style
  peak, travelling: chest delay 0 s, pelvic delay 0.18 s.
- Breath: resting range 12-20/min in general; this system uses
  14/min at S=0 rising to 18/min at S=1.
- Pelvic response: engorgement = S (blood-flow proxy, 0..1). Pelvic pulse
  amplitude = 0.02 + 0.06*S, plus a slow pelvic-floor contraction rhythm
  at 0.8 Hz, scaled by S (full above S=0.3). This drives tissue swelling
  (scale), colour/flush, and temperature (via heat) parameters — it is
  a system model, not a medical claim.
- Body fluids: fluid volume proxy = S (0..1, unitless), viscosity 0.6
  (tunable), flow = volume * (0.5 + 0.5*pulse). Surface wetness reuses
  friend-ideas: roughness 0.6 -> 0.02, clearcoat 0 -> amount, where
  amount = S * clamp((heat-37)/3, 0, 1).
- Mesh deformation: XPBD softbody (12 / 0.12 / 0.8) + Verlet jiggle
  (stiffness 60, damping 1.4, gravity -9.8) already in the lab, now fed
  by: chest scale = 1 + breath*2 + heartPulse*0.015; belly scale =
  1 + breath*1.5 + S*0.01; pelvic scale = 1 + pelvicPulse. Jiggle chains
  in GLB: Pectoral L/R, Butt L/R, abdomenLower/Upper, ThighBend L/R,
  Tail0-15.
- Reactions: poke/touch -> impulse 1.0 -> jiggle decay, plus pulse /
  flush / wetness changes over time (see measured results below).

## Measured results (Node test, this job — not just code names)
- 10 s at input 0.8, dt 0.016: S 0.0064 -> 0.7352 at ~5 s -> 0.7947 at
  10 s (steady state for input 0.8 is 0.80, so this matches the formula).
- At 10 s: heat 39.21 C, heart 94.3 bpm, breath 17.18/min, engorgement
  0.7947, fluid volume 0.7947, flow 0.3974, wetness amount 0.5856,
  roughness 0.2604, clearcoat 0.5856.
- Over 20 s at input 0.8: pelvic pulse range -0.0080..0.0735,
  chest scale 0.9640..1.0503, belly scale 0.9810..1.0350.
- Poke decay: impulse 1.0 -> <0.01 in 3.30 s at damping 1.4.
- Heart pulse peak over ~1 beat: 1.000 (peak of the pulse wave).
- Test file: local/laezel-biomechanics/laezel-biomechanics.test.mjs —
  ALL TESTS PASS in this job.

## What is real, what is own-build, what is NOT verified
- REAL: Lae'zel body GLB, embedded clip (frames 1-150 of 1-501), 21-job
  bone map, jiggle chain bone names in the GLB.
- OWN-BUILD PROXY: all 9 organs, heartbeat/pelvic/fluid parameters,
  procedural skin colour, deformation overlays.
- CLAY / PROCEDURAL: render is clay by default; procedural skin is NOT
  real textures.
- NOT live-verified: phone test, live-browser poke (code present, live
  test pending), Jay per-character profile confirmation. Profile stays
  DRAFT until Jay confirms in preview — never auto-applied as final.
- NOT in repo: GLB/blend/rar/texture/video files. Text/code/docs/
  profiles only, per snapshot-push limits.
