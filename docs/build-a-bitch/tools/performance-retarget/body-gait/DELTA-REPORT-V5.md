# DELTA REPORT — Adri waddle v5 (physics restored, gains removed)

Proving case: squishyymama leg-day waddle reel (188 frames, 29.97 fps)
on Adri. V5 answers the owner's verdicts on v4 (2026-11-09
~20:32–20:35 CST): *"Why is the animations breaking worse than
before?"* and *"u broke the gravity and physics of the body and u
just guessed and hand tooled everything."*

## 0. The owner's charge, answered directly — why v4 broke worse

He is right about the mechanism, and here is the split he asked for,
in plain language first.

**What in v4 was real physics:** her measured body masses (breast
2.60/2.35 kg from her mesh volume × published density; cheek mass
from the repo mass law); the tissue integrator itself (real point
masses on springs/dampers, integrated in world space — it reproduces
its analytic transfer functions in tests); and the underlying drive
data (MediaPipe world landmarks, which audit A had verified against
the reel to 0–11% on every channel).

**What in v4 was guessed and hand-tooled — the gain staging:**

1. **DRIVE_GAIN 1.4 / GIR 1.0 / G_roll 0.85** — three scalars chosen
   by a grid search whose score was *cheek tissue numbers*. They
   were fitted to a delta table, not measured from anything. The
   gain was applied by scaling rotation vectors about a rolling
   median — on a clip where the pelvis rotates 180°, that stage
   corrupted the turn itself: the shipped drive's yaw swings to
   +58° / −253° and lands at −150° where the tracked drive lands
   at −183°. Whole-clip roll p2p ballooned to 105° (tracked: 14°).
2. **Image-roll injection** — v4 replaced the solved pelvis roll
   with a roll series computed from the 2D image hip line. Measured
   in v5: that series' phase at the gait frequency is 112° away
   from the solved roll and correlates at 0.197 — it is contaminated
   by her turning (yaw foreshortening), so v4 injected a
   wrong-phase roll and then amplified it. Its amplitude statistic
   (10.4°) coincidentally matched the study's, which is why it
   looked plausible in the fit.
3. **Giration injection** from hip-span foreshortening, whose
   detrended series contains branch errors up to 110° — injected
   unclipped.
4. **The breast re-fit** — v4 discarded the published Cai 2018
   constants at her measured mass *because they missed a target
   band*, and grid-fit fn/ζ (1.92 Hz / 0.55) to hit that band. That
   is tuning by definition. (The band itself came from the study's
   spring spec; fitting the springs to it while calling the result
   "the drag tail, killed" was the hand-tooling.)
5. **The fit grid scored roll from the wrong matrix element**
   (−asin of U_x instead of L_y), believed the ship point's roll
   was 16.1° (render measured 19.6°), and its error function
   contained **no roll term at all**. The grid could not see the
   damage it was buying.

**Why the body broke while the tissue numbers improved:** the
tissue points ride the pelvis frame directly, so a thrashing pelvis
frame makes *tissue offsets* bigger (better table numbers) — while
the limbs' targets (wrist/knee/ankle, from the tracked solve) stay
in the un-thrashed frame. Shoulders and hips moved with the
corrupted frame, targets didn't: two-bone IK hit reach clamps and
pole flips, and at the point beat (~3.5 s, arm extended, turn yaw
fastest) the legs twisted and crossed at the root. The v4 report
*recorded* those FK regressions (wristL 9.0 cm, knees 11.8/14.7 cm)
and shipped anyway, labelling them another lane's scope. That
process failure — visible breakage filed as a footnote — is the
real answer to "why is it breaking worse": each pass pushed more
fitted drive through the same solve to buy tissue numbers, and the
solve paid for it in the body.

**V5's rule, per the owner's escalation:** derive, don't tune. The
drive ships as the audited tracked data, verbatim (zero gain
scalars anywhere). Tissue parameters ship traceable to a
measurement, a published constant, or a labelled derived envelope —
the full provenance table is §2. Numbers that come out below the
old targets are reported as physics outcomes, not tuned away.

## 1. Solver decision (attribute-the-defect discipline)

The brief for this pass said: if the solve cannot hold the audited
drive, replace it with the industry-standard stack. The evidence
says the solve was never the failing stage:

- `pose4.js` is **diff-verified identical** to `pose3.js` in every
  solve line (only tissue-parameter source and a warm-up pass
  changed). The same solver, fed the audited drive in v3, produced
  FK wristL ≈ 0.0 cm, knees 4.5/8.6 cm, and stills the parent
  eyeballed as whole — and v5's f0105 reproduces v3's f0105 read
  exactly. The stage that changed between v3 (held) and v4 (broke)
  is the drive, so the fix lands at the drive stage.
- The repo's industry stack (tools/render: pinned Blender 4.0.2,
  hash-verified bootstrap) was evaluated: it is a *renderer*; the
  repos hold no Blender/Unreal IK-retarget for this custom DEF rig,
  and the two-bone analytic IK pose3/4/5 uses *is* the standard
  game-engine limb solver (target + pole, character's own segment
  lengths). Replacing a solver that demonstrably holds the drive
  would not have fixed a single v4 defect — all four trace to the
  drive/parameter stage. Documented here as the required
  evaluation; if a future drive again exceeds what this solver
  holds, the Blender constraint route is the named successor.

Three real solver bugs *were* found and fixed in `pose5.js`:
(a) **shin aim bug** — legs aimed the shin at the *unclamped* ankle
target while the knee was solved for the reach-clamped target
(arms used the clamped point; legs didn't): on over-reach frames
the shin direction disagreed with the knee geometry. (b) **pole
singularity guard** — near-straight limbs (bend height < 2 cm)
reuse the previous frame's pole direction instead of a numerically
unstable fresh perpendicular (frame-to-frame knee/elbow side
flips). (c) **cheek carrier shares per side** — v≤4 applied the
left cheek's measured skin-weight shares to both sides; pose5 uses
each side's own. (For Adri the shares measure identical —
0.327/0.673 both sides — so (c) is exactness, not a numeric change;
it matters for asymmetric characters under PER-CHARACTER-FIT.)

## 2. Parameter provenance — every knob, classified

| parameter | value | class | source |
|---|---|---|---|
| drive (all channels) | anim2 verbatim | MEASURED | MediaPipe world landmarks → solve.py; audit A: 0–11% vs reel |
| breast mass L / R | 2.597 / 2.348 kg | MEASURED | her GLB ellipsoid volumes 2.749 / 2.485 L × 945 kg/m³ |
| breast density 945 kg/m³ | — | PUBLISHED | Scurr-group breast literature |
| breast k / c | 73.5 N/m / 1.83 N·s/m | PUBLISHED | Cai 2018 — the only published breast spring constants |
| breast contact k / c | 658 / 2.07 | PUBLISHED | Cai 2018, support direction, one-sided |
| breast carrier share | 0.663 | MEASURED | skin weights in her GLB |
| cheek mass / side | 2.3025 kg | DERIVED | repo mass law (de Leva fractions, STAR fat profile) |
| cheek fn / ζ (k 335.1, c 30.28) | 1.92 Hz / 0.545 | DERIVED | v3 fit inside the research envelope (gain 1.20–1.45, lagZ 80–133 ms). **No published gluteal constants exist** — frozen from v3, NOT re-tuned in v4/v5 |
| cheek gravityScale | 1.48 | DERIVED | Physics-repo sag law (1 + 0.45·fat + 0.15·muscle), PR #12 |
| maxOffset 0.16 m | both pairs | ASSUMPTION | runaway guard (tissue3 design) |
| breast sagCap 0.5 m | — | ASSUMPTION | guard only; true sag at her mass on Cai k is 0.347 m, so the lift cap must exceed it or every frame bakes in a false droop |

No other parameters exist in the v5 pipeline. `tissue5.test.js`
verifies the integrator reproduces the analytic phasors for both
parameter sets per side (ALL PASS; the v3/v4 suites also still
pass from the landed tree).

## 3. Tier 1 — visual integrity gates (ship gates, all PASS)

| gate | v5 | reference | v4 |
|---|---|---|---|
| roll frontal p2p | **8.3°** | image GT 10.7° — UNDER, never beyond source | 19.6° (beyond) |
| yaw sweep | **−183°** | study −182° | −150° |
| bounce p2p | **6.0 cm** | study 6.1 cm | 6.0 |
| FK wrist L RMS | **0.0 cm** | tracked target | 9.0 |
| FK wrist R RMS | 0.0 cm | | 0.0 |
| FK knee L / R RMS | 5.1 / 8.7 cm | v3 class 4.5 / 8.6 (tracked targets vs her segment lengths) | 11.8 / 14.7 |
| plant-ankle drift | 2.37 / 2.83 cm per frame | identical in v3/v4 — a property of the tracked ankle data during plant flags, not introduced by any solve | 2.43 / 2.82 |

Eyeball gate (this lane, stills from the shipped render):
**1.5 s** — body whole, legs straight/uncrossed, feet on the disc.
**3.5 s (point beat)** — upright profile, legs straight and
uncrossed, feet planted together; the side-by-side at 3.5 s shows
the render matching the source's actual pose (hand up at face in
profile). V4's overhead arm and root-crossed legs at this frame
were drive corruption — the tracked wrist target never went
overhead (v5 wrist RMS 0.0 = on target). **5.5 s** — clean turn
pose, swing foot lifted as tracked. Gate PASS before full render,
per the owner's ordering.

## 4. The four v4 defects — verdicts

1. **R cheek asymmetry — cause measured; the old score was the
   defect's other half.** Carrier shares: identical per side
   (0.327/0.673). Springs: shared. Anchors: NOT symmetric in the
   reel's own motion — at 0.94 Hz her bounce and roll arrive at the
   R anchor in anti-phase and cancel (anchor-Y amp L 3.06 vs
   R 1.14 cm on the v4 drive; L 1.58 vs R 0.56 on the audited
   drive), while L's add constructively. The delta table scored
   each side against a *vertical-only* transfer prediction, which
   is meaningless for R when its vertical drive cancels — the
   point is being driven by the full 3D anchor motion (roll/lift
   coupling), exactly as physics says it should. V5 does not buy
   R's row back with an asymmetric gain (that is the staging the
   owner banned). Rendered outcome under audited drive + physics:
   R offset p2p 1.70 cm vs L 1.46 (R moves *more* in raw travel —
   the "asymmetry" lives in the phase reference, not in missing
   motion). Status: **closed as a misdiagnosis, with the
   amplitude/phase facts on the record**; per-side Y-referenced
   lag for R @0.94 remains not-measurable (anchor-Y cancellation),
   stated, not averaged away.
2. **Roll overshoot — CLOSED as overshoot.** 19.6° → 8.3°, i.e.
   below the source's 10.7°, satisfying the owner's visual gate
   (never beyond source). Against the stricter ±15% band it now
   misses on the LOW side (−22%): the world-landmark reconstruction
   under-reads roll, and the only per-frame image alternative
   measures phase-contaminated (corr 0.197). Status: **overshoot
   closed; residual under-read named**, accepted over re-injecting
   a contaminated series or a phase-true-but-fitted gain.
3. **Turn under-rotation — CLOSED.** Yaw sweep −150° → **−183°**
   (study −182°); the whole trajectory again follows the tracked
   solve (no more +58°/−253° median-rotvec excursions). Cause was
   the v4 gain stage, removed, not re-tuned.
4. **FK regressions at the point beat — CLOSED.** Wrist L
   9.0 → 0.0 cm RMS; knees 11.8/14.7 → 5.1/8.7 (≈ v3's 4.5/8.6,
   the residual being tracked-target vs her-own-segment-length
   geometry, present in every version). The 3.5 s still (§3) is
   the visual proof. Root cause was the corrupted drive moving
   shoulders/hips away from unmodified targets; the pose5 shin-aim
   and pole-guard fixes harden the solver against the residual
   over-reach frames.

## 5. Tier 2 — physics outcomes (descriptive, nothing fitted to them)

- **Cheeks:** rendered offsets under the audited drive are the
  v3 outcomes to the centimetre (p2p L 1.46 / R 1.70 cm) —
  expected: same drive, same frozen DERIVED parameters. L/R
  differential **0.80 cm**. V4's 2.72 cm was bought with the gains
  itemised in §0; with them removed, this is the honest number.
  The real lever for more differential is *drive data quality*
  (the world-landmark reconstruction under-reads the roll that
  drives the differential — see defect 2), not another gain: a
  future pass with a stronger tracker (the repo's tracked-reel
  stack) re-opens this honestly.
- **Breasts:** Cai physics at her measured masses predicts a
  near-resonant, late response (fn 0.85/0.89 Hz vs the 0.94 Hz
  gait; analytic lagZ ≈ 436/378 ms @0.94, Z/Y ≈ 4.5/6.0 — R, the
  lighter side, responds *larger* because its fn sits nearer the
  drive frequency; `tissue5.test.js` checks the sim reproduces
  this ordering). Rendered: offset p2p L 6.28 / R 9.28 cm,
  phasor amps @0.94 L 0.93 / R 1.46 cm (chest-anchor vertical
  amplitude is small; the resonance shows in phase, not in a
  huge travel). V4's tidy in-band breast row (lagZ 104/130 ms)
  was the tuned fit of §0 item 4 — v5 withdraws it and reports
  what the published constants give. The reel's breast motion is
  garment-covered and below the optical-flow floor, so no
  measured target exists to check either version against; the
  owner's v3 complaint ("too late and dragging") and the Cai
  prediction point the same direction, and the honest statement
  is that for a 2.5 kg breast the published stiffness *is* slow —
  any faster response would have to be tuned, and tuning is what
  was banned.

## 6. What v5 does NOT claim

- Roll amplitude is under the image GT by 22% (defect 2) — the
  render never exceeds the source, and the gap is a tracker
  limitation, named.
- Cheek differential (0.80 cm) remains far from the v2 study band
  (3.55 cm) — reachable in v4 only through body-breaking gains;
  v5 leaves it open with its real cause (drive under-read) named.
- Adri still renders bald (her GLB ships no hair); render camera
  level/40° vs the reel's low wide phone lens — carried from v3,
  unchanged.
- Hand-to-face phasing in the point beat remains collision-system
  scope (owner's universal contact order), not this module.

Proof: `adri-waddle-sidebyside-v5-20261109.mp4` (reel | render |
6-row telemetry: sway, roll, bounce, yaw, cheek offset +
differential, breast offset) and `adri-waddle-v5-solo-20261109.mp4`,
188 frames @ 29.97 fps, H.264, ffprobe-verified. Pipeline:
`src/build_anim5.py` (drive = audited data, zero gains) →
`src/pose5.js` + `src/tissue5.js` / `params/tissue5.json` →
`src/render5.js` → `src/compose5.py`; scoring `src/delta5.py`
(full numbers in `params/delta5.json`).
