# DELTA REPORT — Adri waddle v2 (squishyymama reel recreation)

Tolerances stated up front, with verdicts: sway ±15% of source — MARGINAL MISS frontal
(+18% vs the study's 6.6 cm; mechanism: the plant-hold fixes the feet, so hip-over-feet sway
runs larger than the track's own ankle-relative number, whose ankles drift with the hips);
bounce ±20% — PASS;
roll frontal ±25% — PASS (−22%); wrist positional RMS ≤ 6 cm — MISS, decomposed below (the miss
is the segment-proportion term of a direction-based solve, quantified, not a tracking failure);
tissue differential ≥ 2.2 cm vs study 2.88 cm — PASS on the port's band test (3.55 cm at Adri
geometry); tissue lag 15–25% of step cycle (80–133 ms) — MISS (measured 433 ms; it is a property
of the repo's own STAR parameters, reported per the brief's no-retune rule).

## Pelvis curves (p5–p95 travel)

- Sway, frontal (the study's definition: hip centre over the ankle midpoint, detrended): render **7.8 cm**; source track 6.0 cm; study **6.6 cm**.
  (Her absolute stage travel in the window is 23.4 cm — a smooth repositioning ramp as
  she turns in, not sway; comparing stage travel to the study number would be a category error.)
- Bounce: applied whole-clip **6.0 cm** (study 6.1); frontal 3.9 cm (study 3.9).
- Roll, frontal: solved **8.4°** vs image ground truth **10.7°** (study 10.0°). Raw world landmarks read 3.8° here — the vertical
  (leg-span) calibration recovers most of it; the residual ≈ −22% is tracker smoothing.
- Yaw sweep solved: -214°..0° (source −182° total sweep).

## Per-phase pelvis travel (p5–p95, sway detrended)

| phase | frames | sway render (cm) | sway source (cm) | bounce applied (cm) | roll solved (°) |
|---|---|---|---|---|---|
| profile-entry | f0–40 | 3.3 | 2.1 | 4.6 | 5.6 |
| frontal | f41–82 | 8.0 | 6.2 | 2.0 | 7.1 |
| turn-out | f83–116 | 14.8 | 7.3 | 2.6 | 12.3 |
| point | f117–171 | 9.6 | 3.8 | 2.0 | 10.9 |
| recovery | f172–187 | 15.7 | 9.4 | 0.7 | 10.3 |

## FK residuals (solved joint vs tracked reference, vis ≥ 0.5)

| joint | frames | RMS (cm) | p95 (cm) |
|---|---|---|---|
| wristL | 146 | 26.0 | 31.0 |
| wristR | 101 | 10.8 | 21.7 |
| kneeL | 135 | 7.5 | 10.4 |
| kneeR | 96 | 12.6 | 17.6 |
| ankleL (plant) | 111 | 12.2 | 21.4 |
| ankleL (lift) | 26 | 0.0 | 0.0 |
| ankleR (plant) | 80 | 4.5 | 9.6 |
| ankleR (lift) | 41 | 0.0 | 0.0 |

Proportion decomposition (why wrist/knee positional residuals are large): the solve is
direction-based — it reproduces the tracked limb DIRECTIONS on Adri's skeleton. A positional
residual therefore contains |source segment − Adri segment| accumulated along the chain:
- Source (solve space): upper arm L 0.177 / R 0.272 m; forearm L 0.162 / R 0.129 m; thigh L 0.488 / R 0.393 m; shin L 0.434 / R 0.481 m.
- Adri: upper arm 0.26 m, forearm 0.261 m, thigh 0.469 m, shin 0.432 m.
Caveat: the track does not hold its own segment lengths consistently (upper arm L 0.177 vs R
0.272 m — the far-side depth estimates collapse), so the decomposition is an order-of-magnitude
account, not an exact budget. The robust statement: the solve applies the tracked DIRECTIONS
verbatim, so none of the wrist residual is direction error; it is chain-length mismatch plus
track noise, and it is largest exactly where the track is weakest (right side).
The wrist is the chain end, so it accumulates both arm segments' differences plus the hand's
rigid rest offset (the tracked wrist point is the hand's base; Adri's hand joint sits at her
own wrist). The ankle during LIFT is exact by construction (analytic IK onto the tracked
target; residual ≈ 0 µm — it proves reachability, not accuracy). The ankle during PLANT
measures held-vs-tracked distance: the suppressed shuffle PLUS pivot travel — during the
long turn-phase plants the body rotates over the foot and the tracked ankle joint travels
in an arc the joint-hold does not reproduce (the foot's yaw follows the pelvis, its joint
stays). That is the plant model's known simplification, bounded by the numbers above
(L plant p95 21 cm occurs inside the f48–106 turn plant).

## Soft tissue (Physics PR #12 port)

- Port band test at Adri's cheek geometry (tissue.test.js, repo formulation): per-side travel **1.78 cm**, L/R differential **3.55 cm p2p** — inside the repo band
  (≥1.4 / ≥2.8 cm) and above the study's 2.88 cm differential. At the repo's own test geometry
  the port reproduces the repo test exactly (side 1.52 cm, differential 3.04 cm).
- Phase lag, measured in the same test (cross-correlation + sin/cos fit agree): **433 ms** = 41% of the 1.064 s sway cycle. The tips are ~78% inertially decoupled at 0.94 Hz
  under the STAR parameters. Against the study's spring-derived 15–25%-of-step-cycle target
  (80–133 ms) this is a MISS — a property of the repo parameters (PR #12 tuned them on offset
  amplitudes, never on phase). Per the brief it is reported, not retuned: changing the
  parameters would break the port's fidelity to the wired system.
- In-render surface offsets: per-side lateral travel 4.66 cm p2p; lateral differential 0.95 cm; vertical differential 4.35 cm p2p
  (roll drives the cheeks mostly vertically at this geometry; lateral sway drive is small).

## Named limitations (not hidden, not tuned away)

- Pelvis pitch is not observable from pose landmarks (no sacrum point); the solve carries an
  estimated share of the tracked torso lean (measured range ≈ −2..+1° after vertical
  calibration — effectively neutral). Her profile-phase anterior tilt is under-represented.
- Chest twist under-reads during the turn (the tracker's world shoulder line is partially
  canonicalised): at f50 the solved chest yaw lags the pelvis by ~15° while the reel shows
  the chest leading. Tracker property; no gain applied.
- Head roll relative to the chest is unmeasured (ear line collapses in profile); head yaw/
  pitch are tracked and clamped to anatomical neck limits (±65° yaw — 58 frames sit at the
  limit during her look-back; −30/+40° pitch).
- Heel raises before toe-off are not captured by the ankle-excursion lift rule (the ankle
  joint stays low while the heel lifts, e.g. reel f50); feet read flatter than the source in
  the frames just before a lift.
- Plant model holds the ankle JOINT, not the contact patch: pivot travel during long turn
  plants is the largest single FK term (see decomposition).
- Far-side (her right) arm/knee tracks are weak (elbow R interpolated on 96/188 frames);
  residuals are visibility-gated and the right wrist is the least certain channel.
- Finger curl comes from the pose tracker's coarse hand points (wrist→tip distances, clip
  p10–p90 scaling); it separates fist from point at the beats but is not a mocap-grade track.
- Cheek weight shares are selection-band dependent (this solve's band, measured from the
  GLB at build time: spine 0.327 / thigh-chain 0.673).
- Framing: subject scale, hip height and horizontal centre (reel median hip fraction 0.460)
  matched to the reel's measurements. The reel's camera is a low wide phone lens; the render
  uses a level 40° camera — perspective character differs.

