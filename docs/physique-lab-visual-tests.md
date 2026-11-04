# Physique Lab — Secondary-Motion Calibration and Visual-Test Plan

Research only. No GitHub writes, no video downloads, no tests built or passed yet.
Targets: mhvnsnt/physics-playground-pwa (Physique Lab v18, jiggle/softbody labs,
per-fighter physics profiles) and mhvnsnt/blend-physics-playground
(Wiggle 2 jiggle bones, Gravity Collider, Ragdoll). Physics only.

## 1. Industry-standard methods to calibrate against

### 1.1 Spring-damper jiggle bones — Wiggle 2 / Unity Spring Bones / Source jiggle bones
- Model: a point mass at a bone head/tail tied to its rest position by a virtual
  spring. Wiggle 2 uses Verlet integration: damping first
  (`velocity = velocity * (1 - damp * dt)`), then gravity/wind, then
  `position += velocity + F * dt^2`, then chain constraints and collision.
- Key parameters: mass (>0.01, default 1.0), stiffness (default 400 in Wiggle 2;
  0-4 stiffness force in Unity Spring Bones), damping (default 1.0),
  stretch (0-1, 0 = length preserved), gravity multiplier, wind multiplier,
  collision-sphere radius, drag (typically 0.1-0.5 in Spring Bones).
- Chain rule, stiff-base to loose-tip: base bones get high stiffness / low
  stretch, tip bones get low stiffness / higher stretch and lower damping.
  Never tune one value for the whole chain — store a per-bone gradient.
- Source-style variants to know: rigid (rotational only, mass at bone end),
  flexible (mass offset in +Z, springy rod), base-spring (translational only,
  whole bone moves). Each needs angular limits: angle/yaw/pitch constraints
  (typically <= +/-90 deg) and yaw/pitch friction (<=20 in Source docs).
- Sources: https://deepwiki.com/shteeve3d/blender-wiggle-2/4.1-core-physics-system
  https://deepwiki.com/shteeve3d/blender-wiggle-2/3-user-guide
  https://www.wayline.io/blog/jiggle-physics-implementation-guide

### 1.2 Verlet / Position-Based Dynamics (PBD) / XPBD softbody
- Core step: `x_new = x + (x - x_prev) + a * dt^2`. Velocity is implicit in
  position history, which is why it is stable for constraints.
- Then iterate distance constraints (structural, shear, bending) and
  collision constraints. Jacobi solving is order-independent and squishier;
  Gauss-Seidel converges faster but is order-dependent. More substeps =
  stiffer, more stable, more expensive. XPBD adds compliance per constraint
  so stiffness is timestep-independent.
- Sources: https://deepwiki.com/zalo/MathUtilities/2.2-verlet-integration
  https://www.scss.tcd.ie/John.Dingliana/cs7057/cs7057-1314-13-Cloth.pdf

### 1.3 Volume preservation
- A spring lattice alone loses volume: a squashed shape stays flat.
  Fix by measuring signed tetrahedral volume, comparing to rest volume,
  and moving vertices along their normals by the volume error, or by
  pressure / internal springs in cloth, or by a tetrahedral cage with
  co-rotational XPBD in a volumetric solver.
- Measure it directly: `volume_change_pct = 100 * (V - V0) / V0` per frame.
  A good softbody test keeps this small even when squash is large.
- Sources: https://deepwiki.com/zalo/MathUtilities/2.2-verlet-integration
  https://github.com/brianhearn/expert-pack/blob/HEAD/packs/blender-3d/concepts/physics-soft-cloth.md

### 1.4 Collision / gravity colliders
- Use simplified sphere/capsule proxies attached to bones, never the render
  mesh as the collider. On penetration, project the point back to the proxy
  surface. Log penetration depth, not just "it looked OK".
- Blender practice: pin with a Goal / pin vertex group (weight 1 = pinned,
  0 = free), set Collision on the body underneath, enable self-collision
  only after body collision is stable, raise Quality Steps to 10-20 for
  fine contact, bake to disk before rendering, and keep 1 Blender unit = 1 m.
- Source: https://github.com/xliuxjianx/blender-production-skills/blob/HEAD/blender-simulation-effects/references/cloth-production.md

### 1.5 How to measure jiggle from a trajectory (video or sim, same maths)
- Detrend the primary body motion first, then work on the residual
  tip/apex displacement vs time.
- Natural frequency: `omega_n = sqrt(k / m)`, `f_n = omega_n / 2pi`.
  Damped frequency: `omega_d = omega_n * sqrt(1 - zeta^2)`.
  Damping ratio: `zeta = c / (2 * sqrt(m * k))`.
  `zeta < 1` = underdamped/oscillatory, `zeta = 1` = critically damped,
  `zeta > 1` = overdamped, no oscillation.
- From peaks: period `T` = time between successive peaks, `f = 1 / T`;
  amplitude = peak displacement from rest; overshoot
  `Mp = exp(-pi * zeta / sqrt(1 - zeta^2))`; settling time = time until
  the trace stays within +/-5% (state the band, 2% is stricter) of rest.
  For multi-frequency motion, use an FFT on the residual, not peak-picking.
- Calibration rule: fit `f`, `zeta`, and amplitude from the reference
  trajectory, store those as the target profile, then tune `k / c / mass`
  in the sim until the sim's measured `f / zeta / amplitude` match the
  target within the tolerances in Section 2. Do not copy a video frame
  by frame, and do not tune by eye alone.
- Sources: https://eng.libretexts.org/Courses/California_State_Polytechnic_University_Humboldt/Measurements_Instrumentation_and_Controls/Chapter_9%3A_Time_Domain_Specifications
  https://everlastervr.github.io/docs/naturalis/v1_3/physics_parameters/

### 1.6 What a per-fighter profile must store
`stiffness_base, stiffness_tip, damping_base, damping_tip, mass,
stretch_max, max_angle_deg, collider_radius, volume_target,
substeps, drive_coupling` — not a single "softness" slider. Two profiles
that differ only in one slider cannot reproduce different frequencies
and different damping at the same time.

## 2. Shared test harness (run locally, show progress)

- Fixed timestep, 60 fps capture, same start pose, same impulse, 3 repeats.
- Debug view in the PWA lab: trajectory trace, displacement-vs-time graph
  with peak markers, collider proxies visible on demand, and a numbers
  panel. In Blender: bake first, then render the same camera.
- Log per run as JSON/CSV: `test_id, profile, fps, dt, substeps, k, c, mass,
  f_measured_hz, amplitude, zeta_est, settling_time_s, overshoot_pct,
  max_stretch_pct, volume_change_pct, max_penetration, clipping_frames`.
- Pass/fail is relative to the target profile first, plus hard fails that
  fail any test: simulation explosion/NaN, perpetual oscillation >5 s,
  clipping through a collider, or volume loss that never recovers.
  Starter tolerances, to be replaced by video-derived targets:
  frequency within +/-20%, amplitude within +/-25%, settling time
  within +/-30%.

## 3. The five visual tests

### Test 1 — Pendulum / free-decay jiggle
- Setup: a neutral 5-bone chain (or a softbody tip), displaced once and
  released, no further drive. In Blender, Wiggle 2 with the stiff-base to
  loose-tip gradient; in the PWA, the same chain in the jiggle lab.
- User sees: the chain swings, overshoots, and settles, with the tip trace
  drawn and peaks marked.
- Logged: `f_measured_hz, amplitude, zeta_est, settling_time_s, overshoot_pct`,
  number of visible oscillations.
- Pass: 2-4 visible oscillations for a soft profile (firm: 1-2, heavily
  damped: 0-1), settling within the profile target +/-30%, no drift from
  rest after settling, no perpetual motion. Fail: 0 oscillations when the
  profile is meant to jiggle, or oscillation still >5% of peak after 5 s.

### Test 2 — Bounce / impact and squash
- Setup: drop a soft sphere (or a character landing from a small jump)
  onto a flat floor collider at a fixed height.
- User sees: squash on impact, bulge sideways, rebound, then settle.
- Logged: squash ratio (min height / rest height), rebound height ratio
  (rebound peak / drop height), contact time, `volume_change_pct` at max
  squash and at rest, bounce count.
- Pass: volume change at max squash within +/-10% for a volumetric body
  (tighter, +/-5%, for a firm body), rebound ratio in the profile band,
  returns to rest height within +/-5%, zero penetration below the floor.
  Fail: shape stays flat, volume collapses, or the body tunnels through
  the floor at 60 fps.

### Test 3 — Stretch and recover
- Setup: pull the tip to 120% of rest length (or apply a known stretch
  impulse), hold 0.25 s, release.
- User sees: the chain/body stretches, snaps back, overshoots slightly,
  then settles at rest length.
- Logged: `max_stretch_pct, recovery_time_s, overshoot_pct`,
  final length error pct.
- Pass: final length within +/-5% of rest, overshoot <15% for a firm
  profile and <30% for a soft profile, recovery time within target
  +/-30%. Fail: permanent elongation >5%, or stretch that never recovers
  because stretch was left at 1.0 with no restoring stiffness.

### Test 4 — Contact / collision (no clipping)
- Setup: drag a soft body slowly across a body proxy (sphere/capsule
  collider), then press it against a ground plane and slide it.
  Show proxies in debug view.
- User sees: the surface deforms around the proxy, slides without
  sinking in, and separates cleanly.
- Logged: `max_penetration, clipping_frames, contact_frames`,
  push-out distance, proxy radius used.
- Pass: zero frames with penetration beyond the collider margin
  (use 1-2 mm at character scale as the margin, scaled to the model),
  no self-intersection that persists after separation.
  Fail: any visible clipping, tunneling at speed, or a render mesh
  used as its own collider.

### Test 5 — Multi-frequency / independent chains
- Setup: two chains (or left/right equivalents) driven by the same body
  motion, with different stiffness/damping profiles. Do not lock them
  to the same phase.
- User sees: the two chains move at visibly different rates and phases —
  one settles while the other is still oscillating — with separate
  displacement graphs.
- Logged: FFT peak frequency per chain, amplitude per chain,
  phase difference in degrees, amplitude ratio vs profile ratio.
- Pass: two distinct FFT peaks, phase difference not locked at 0 deg
  for the whole run, amplitude ratio within +/-25% of the profile
  ratio, and amplitude capped by the angle limit when drive frequency
  approaches the natural frequency (no resonance blow-up).
  Fail: both chains in lockstep, a single FFT peak where two were
  specified, or amplitude growing unbounded near resonance.

## 4. What to show the user as progress
1. A short clip or live PWA view of Tests 1-2 side by side: before profile
   vs after profile, with the numbers panel visible.
2. The JSON log for that run, so "better" is a number, not an impression.
3. The next calibration target: the `f / zeta / amplitude` triple from
   the next reference video, before tuning starts — so the user can see
   the target the sim is being tuned to match.

## 5. Gaps / things not yet verified
- No repo files were read in this research pass, so the exact PWA lab
  file paths and the exact Blender demo scene path must be confirmed
  by the main agent before wiring these tests in.
- Frequency/amplitude bands above are starter tolerances for local
  testing, not a claim about any specific reference video — replace
  them with video-derived targets once a reference trajectory is
  measured.
- No video was downloaded, analysed, or described here.
