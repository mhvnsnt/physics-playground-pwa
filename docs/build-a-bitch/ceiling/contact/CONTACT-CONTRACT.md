# Universal Contact — Per-Model Collision Asset Contract (contact/v1)

Owner law (2026-11-17 ~19:19 EST, UNIVERSAL CONTACT LAW, standing law):
a GENERAL system, all models, every clip — when any part of the body touches
any other part it touches and stops/bounces, NEVER phases through. Hands never
phase through skin, no body part ever phases through another. He should never
have to say it again; it is obvious anatomy.

This contract turns that law into a versioned, per-model asset: a collider
set, a contact-pair table, solver settings, and an acceptance bar measured
per frame. One system for all models, not a per-clip hack.

- Contract version: `contact/v1`
- Location: `docs/build-a-bitch/ceiling/contact/` (sibling of `w8w9/`, `w10/`
  — the established ceiling pattern, no new root)
- Solver base: W8/W9 XPBD core (PR #209/#210), `docs/build-a-bitch/ceiling/w8w9/`
- Preset binding: the per-model asset is the `contact` block added to the
  model's preset (`docs/build-a-bitch/squishyfx/presets/<model>.json`,
  schema `squishyfx-native-preset/v1`, extended ADDITIVELY — same file format,
  no second schema). The full asset (colliders + pairs + measures) lives here
  in `contact/`; the preset carries the summary + pointers.
- Proof model: Adri (owner FINAL SPLIT 2026-11-17 ~19:25 EST — all mechanics
  proven ON ADRI; the new G8F Honeybebou model gets the full stack too).
  Adri's tongue stays pink — nothing in this contract touches tongue colour.

## 1. Collider taxonomy

Every collider is one of four kinds. The kind decides what "contact" means
and which measurement applies.

| Kind | Examples | Geometry | Contact rule |
|---|---|---|---|
| RIGID | upper/lower teeth (real mesh tris), lip capsules (W8, r=2.5 mm) | exact triangles / capsule segments | capsule-vs-surface clearance ≥ bar; NO lattice to absorb it — a negative clearance IS a visible clip |
| LATTICE SKIN | cheek ROI (233 verts / 600 tris per side), FSMP cheek lattice (38 virtual bones, 122 patch verts) | LBS-skinned mesh + lattice | the lattice drags the skin WITH the finger; kinematic clearance vs the LBS surface is the DEMAND on the lattice, not a defect. The defect is the lattice RESIDUAL, judged on the render (own-eyes) + patch drag measures |
| SOFT (tet) | tongue tet mesh (1,130 nodes / 4,530 tets, Adri) | tet + SDF | tongue-vs-teeth/lips per the tongue lane (TONGUE-REPORT.md): kinematic touch is expected; XPBD projection residual vs the bar |
| BODY CAPSULES | W8/W9 14 body capsules (p25 estimator, preset `collision` block) | capsules on bone pairs | self-collision via xpbd-skin.mjs; filtered pairs (parent/child, same-limb neighbours, arms-across-chest at rest) generate NO contact by design |

Finger colliders (measured from the mesh, preset p25 philosophy — core p25
radii, never hand-tuned): index seg radii 10.53 / 8.84 / 5.26 mm
(.01/.02/.03), tip 25.5 mm past the .03 joint along the .02→.03 axis;
middle 10.11 / 8.49 / 6.19; ring 9.39 / 8.07 / 4.55; pinky 8.23 / 7.23 /
3.99; thumb 15.82 / 10.39 / 6.94, tip 32.7 mm. Left hand mirrors the right
(measured separately, same method). NOTE: seg3 uses a UNIFORM core radius
(5.26 mm for the index); the real fingertip tapers toward the nail, so
worst-case depths at the very tip may overstate by ~1–2 mm. A tapered
capsule is a named improvement, not a silent correction.

## 2. Contact-pair table

Every pair that can touch, tested. `M` = measurement (exact segment-triangle
/ segment-segment distance in world space, minus radii), `bar` = acceptance.

| Pair | Kind | M | Bar |
|---|---|---|---|
| finger seg × upper teeth | RIGID | exact seg-tri vs real tris | ≥ −0.2 mm |
| finger seg × lower teeth | RIGID | exact seg-tri vs real tris (jaw-rotated) | ≥ −0.2 mm |
| finger seg × upper lip capsule | RIGID | seg-seg minus (r_finger + 2.5 mm) | ≥ −0.2 mm |
| finger seg × lower lip capsule | RIGID | seg-seg minus (r_finger + 2.5 mm) | ≥ −0.2 mm |
| finger seg × cheek ROI (own side) | LATTICE | exact seg-tri vs LBS cheek | demand on lattice (report, no bar) |
| finger seg × tongue bone spheres | SOFT | seg-point minus (r_finger + bone radius) | ≥ −0.2 mm (bone-envelope scale) |
| tongue nodes × teeth / lips | SOFT | SDF / exact closest-point (W8) | ≥ −0.2 mm post-projection |
| body capsule × body capsule | BODY | xpbd-skin.mjs | per W8/W9 (filter pairs excluded) |
| fingertip × lip corner | ENGAGEMENT | centre-to-centre distance (no radii) | reported (hook plant quality) |

Pairs NOT in the table are UNTESTED, not passing. A pair is added to the
table only with a measurement behind it.

## 3. Acceptance bar

- RIGID pairs: clearance ≥ −0.2 mm on EVERY frame of the test clip
  (the bar the tongue lane failed: residual −0.49…−1.22 mm).
  Measured per frame, reported as min / p5 / median / frames<0 per pair.
- LATTICE pairs: no numeric bar on the kinematic number. The bar is the
  RENDER: own-eyes check of the whole proof video — the finger presses the
  skin and the skin follows it; no visible phasing. Patch drag + corner drag
  are the supporting numbers.
- A "PASS" without the agent's own-eyes check of the whole video is not
  a pass.

## 4. Solver settings (W8/W9, reused — not re-invented)

- Core: `xpbd-core.mjs` (XPBDWorld, SDFGrid, exact closest-point),
  `xpbd-skin.mjs` (CapsuleCollider with advected friction anchors,
  buildSkinWorld), `xpbd-tongue.mjs`.
- Contacts LAST, twice per substep; 8 substeps; 1 iteration; edge
  stiffness 0.6; anchor stiffness 0.02; capsule friction mu 0.8 (lip
  capsules mu 0.15); teeth SDF 3 mm grid, jaw-bucketed 0.05 rad.
- Self-collision ON, self-exclusion = 1-ring neighbours.
- Projection rule (demonstrated by this lane): push the penetrating
  segment out along the contact normal by the penetration depth, iterating
  until all rigid clearances ≥ 0. Coupled constraints (teeth + lip violated
  on the same frame) MUST be solved jointly — a naive sequential
  Gauss-Seidel ping-pongs between them (4 frames in the testbed needed the
  full 30 iterations; one frame's teeth clearance dipped while clearing
  the lip). Use the landed xpbd-core joint solve, not a naive loop.
- Finger capsules are driven by the IK target (wrist/palm/curls); the
  projection corrects the fingertip particle positions, which the harness
  must feed back into the hand target — a projection that only moves the
  render mesh and not the driving joints is not contact, it is a cover-up.

## 5. Required gates (inside the contract, credited)

- Anatomy-direction gate (Stream B, PR #240 — CONSUMED, not rebuilt):
  knee heel-behind / elbow wrist-forward, verified by stills. A contact
  asset on a model whose limbs bend the wrong way is invalid.
- Driver-correctness gate: the clip's drivers must move the geometry they
  claim to move. Known latent defect (Lane 4, 2026-11-17): the v3
  `mouthLowerDown` driver moves the lower lip BACKWARD, not down
  (lipLowerMiddle's parent lowerFaceRig is rotated ~67° about X; parent −y
  in head space is (0,+0.388,−0.922) — UP and BACK). A contact measurement
  on a clip whose lower lip is in the wrong place measures the wrong mouth.
- Clip-authority rule: the DEJITTERED clip is authoritative (the harness
  renders it). The raw pre-dejitter clip's arm is off by up to 29 mm
  (f60 wrist x −1.333 raw vs −0.898 cleaned — a jitter spike). Measuring
  the raw clip measures a clip nobody renders.
- Gape-proxy caveat: a clip whose `jawOpen` is the composite gape proxy
  (v2 drive: median 0.92) does NOT place the lower teeth where the true
  jaw would (true jaw mean 0.033, max 0.602 @f156). Lower-teeth numbers on
  such a clip are flagged CONTAMINATED, not failed. The authoritative jaw
  is `jawOpen_mp` (Lane 4 clip-twohand.json).

## 6. Measurement protocol

- Evaluator: `eval_finger.py` (this lane, workdir — to be landed with the
  asset): replicates poseArm (wrist/palm/curls, both hands — L via the
  geometric head-sagittal conjugation R′=M·R·M, Lane 4 iteration-2) +
  mouth-channel drivers + corr, all in world (three) space.
- Cross-check before trusting a run: wristW + headQ + eyeMid vs the
  harness's own measures at f0 and f60 (must match to ~1 mm / exactly).
  The 391f testbed cross-checks EXACT (wristW 0.02 mm, headQ exact,
  eyeMid exact).
- Validations that must hold on every run: rest world vs W10 anchors
  ≤0.001 mm; rest skin-matrix |M−I| ≤1e-5; LBS rest max err ≤0.001 mm;
  qmul norm self-test PASS (see §8).
- Report per pair: min / p5 / median / frames<0 over the hook beat, plus
  the frame list of every failure. No sampling, no hiding.
- Proof video: the whole clip watched own-eyes before any PASS claim.

## 7. First proof — the two-hand hook on Adri (measured)

Test clips (all Adri, all 30 fps):
- (a) v3 hook-test testbed, dejittered, 391f, beat [144,356] — the
  measurement clip. Finger evaluator + projection demo.
- (b) v2 Honeybebou drive, 216f, beat [0,156] — the rendered proof video
  (PR #254). Single right arm; composite-gape jaw (see §5 caveat).
- (c) Lane 4 two-hand clip (`clip-twohand.json`, frozen build), 216f,
  beat [0,156] — THE two-hand hook proof clip; `jawOpen_mp` (true jaw);
  tip–corner median R 2.7 mm / L 2.8 mm (Lane 4 profile3, .03-joint metric).

Results — rigid pairs (bar ≥ −0.2 mm):

| Clip | Pair | Frames<0 / beat | Worst (mm) | Verdict |
|---|---|---|---|---|
| (a) testbed 391f | R index3 : teeth_upper | 13/213 | −4.81 @f175 | FAIL |
| (a) testbed 391f | R index3 : lip_upper | 4/213 | −2.56 @f293 | FAIL |
| (a) testbed 391f | R index3 : teeth_lower | 0/213 | +4.09 min | PASS |
| (a) testbed 391f | R index3 : lip_lower | 0/213 | +8.27 min | PASS |
| (a) testbed 391f | R index3 : tongue (4 bones) | 0/158 | +2.44 min | PASS |
| (b) v2 drive 216f | R index3 : teeth_upper | 4/157 | −3.93 @f0 | FAIL |
| (b) v2 drive 216f | R index3 : teeth_lower | 35/157 | −5.26 pinned | CONTAMINATED (gape proxy, §5) |
| (b) v2 drive 216f | R index3 : lip_upper/lower | 0/157 | +16.94 / +3.58 min | PASS |
| (c) two-hand 216f | R index3 : teeth_upper | 22/157 | −3.19 | FAIL |
| (c) two-hand 216f | R index3 : lip_upper | 9/157 | −1.22 | FAIL |
| (c) two-hand 216f | R index3 : teeth_lower/lip_lower | 0/157 | +2.33 / +0.21 min | PASS |
| (c) two-hand 216f | L index3 : teeth_upper | 39/157 | −4.85 | FAIL |
| (c) two-hand 216f | L index3 : lip_upper | 13/157 | −3.76 | FAIL |
| (c) two-hand 216f | L index3 : lip_lower | 3/157 | −1.26 | FAIL |
| (c) two-hand 216f | L index3 : teeth_lower | 0/157 | +2.44 min | PASS |

Results — lattice pairs (demand on the lattice, no bar):
- (a) R index3:cheek 165/213f pinned −5.26; R index2:cheek 124/213f worst
  −8.84; R thumb3:cheek 190/213f pinned −6.94.
- (b) R index3:cheek 100/157f pinned −5.26; R index2:cheek 152/157f worst
  −8.84; R index1:cheek 151/157f worst −10.53 (the whole index finger
  presses the cheek in the v2 drive — the finger lies along the cheek,
  not just the tip).
- (c) R index3:cheek 154/157f pinned −5.26; L index3:cheek 154/157f
  pinned −5.35; R thumb3:cheek 79/157f; L thumb3:cheek 156/157f pinned
  −6.91. Both hands press their cheeks through the whole beat.
- The f210 hit analysis: the fingertip segment pierces exactly ONE cheek
  triangle — the nasolabial crease fold (lipNasolabialCrease.R /
  nasolabialMiddle.R). The finger presses INTO the mouth-corner crease —
  the intended contact. The cheek ROI conflates the outer cheek with the
  crease fold; a future revision should split them (outer-cheek vs
  crease-fold contact classes).

Results — XPBD projection (iterative push-out on the fingertip segment,
rigid translation of both endpoints — the correction the solver must apply):
- (a) testbed: all 16 bad rigid (frame, seg) targets project to residual
  ≥ −0.00 mm — PASSES the bar. Max fingertip correction 6.44 mm @f174
  (range 0.08–6.44 mm). Cheek clearance barely moves (worst −5.26 → −4.26
  — the push is outward).
- (c) two-hand: all 86 bad rigid (frame, seg) targets project to residual
  ≥ −0.00 mm — PASSES the bar. Max fingertip correction 4.76 mm (range
  0.08–4.76 mm). 10 frames needed the full 30 iterations (teeth+lip both
  violated — coupled constraints; same Gauss-Seidel ping-pong as the
  testbed, same remedy: use the landed xpbd-core joint solve).
- (b) v2 drive: projection not run (clip superseded by (c) for the proof;
  teeth_lower numbers contaminated — see §5).

Own-eyes (v2 side-by-side, 216f, watched whole filmstrip + full-size
f130/216): the right index finger hooks the right mouth corner, the corner
stretches laterally, the cheek deforms around the finger (lattice drag
working), tongue out PINK. No finger-through-cheek visible; no
finger-through-teeth visible at this camera/resolution — the measured
teeth/lip clips (≤4.8 mm) are sub-visible at this angle but real in the
geometry. LIMIT: the v2 video is the 216f time-warped drive, not the 391f
testbed frames measured in (a) — same gesture, different arm solve.

## 8. Findings carried forward (not hidden)

- `eval_tongue.py` (tongue lane) carries a qmul typo: z-component reads
  `az*bx` instead of `az*bw` (lines 25–26). Norm test: qmul of unit quats
  gives |q|=1.0089; scipy cross-check disagrees in z only. Cost measured:
  jaw rotation differs up to 0.618° vs bone_matrices.json; posed
  lower-teeth verts differ up to ~0.25 mm. The tongue lane's headline
  numbers (clip-added +42 pairs, −3.87 mm node penetration) are robust to
  this scale, but the discrepancy is recorded here, not hidden. The landed
  JS XPBD core is unaffected (no quat multiply there — verified by grep).
  This evaluator carries a qmul norm self-test assert on every run.
- Matrix-vs-quaternion rest-world lesson: extracting world quats from
  world matrices fails here (accumulated non-unit scale ~1e-7/node shears
  the matrix; column-normalisation left singular values
  [1.001167, 1.001167, 1.0], det 1.0023). Rest world quats must be composed
  from quaternions only.
- LBS rest validation is vacuous if skin matrices are identity — the real
  check is max |jointWorld @ invBind − I| (3e-6 here).
- Harness `idxTip` = the .03 JOINT position, not the fingertip (the tip
  extends 25.5 mm past it). Do not compare them directly. Engagement is
  reported BOTH ways: joint–corner (Lane 4: R 2.7 / L 2.8 mm median on
  the two-hand clip) and extended-tip–corner (this lane: R 25.74 / L
  25.68 mm median — the tip sits ~23 mm past the corner along the lip,
  i.e. the finger lies along the lip line at the corner, not poked into
  the mouth).
- /tmp is 94% full (other lanes' scratch — not ours to delete). Scratch
  output goes to the lane workdir, not /tmp. Headless Chrome for Testing
  verified present and used to rasterise the proof SVGs for own-eyes
  checks (system matplotlib is broken against NumPy 2.5.4 — charts are
  pure-Python SVG).

## 9. Asset format (contact/v1 JSON)

A per-model asset is one JSON file:
`docs/build-a-bitch/ceiling/contact/<model>-contact.json`, plus a `contact`
block in the model's preset pointing at it. Fields:

```json
{
  "schema": "contact/v1",
  "model": "adri",
  "law": "UNIVERSAL CONTACT (owner 2026-11-17)",
  "colliders": {
    "fingers": { "index": {"r_m": [0.01053, 0.00884, 0.00526], "tip_m": 0.0255}, "...": {} },
    "lips": { "radius_m": 0.0025, "module": "docs/build-a-bitch/ceiling/w8w9/xpbd-tongue.mjs" },
    "teeth": { "asset": "docs/build-a-bitch/ceiling/w8w9/adri-mouth.json" },
    "cheek_roi": { "verts": 233, "tris": 600, "per_side": true },
    "body": { "preset_block": "collision", "capsules": 14 }
  },
  "pairs": [ {"a": "finger.index.seg3", "b": "teeth.upper", "kind": "RIGID", "bar_mm": -0.2, "measure": "exact seg-tri"} ],
  "solver": { "core": "docs/build-a-bitch/ceiling/w8w9/xpbd-core.mjs", "substeps": 8, "contacts_last_twice": true },
  "gates": ["anatomy-direction (Stream B PR #240)", "driver-correctness", "clip-authority (dejittered)"],
  "measures": { "<clip>": { "beat": [0, 156], "pairs": { "index3:teeth_upper": {"min_mm": -3.19, "frames_lt_0": 22} } } },
  "projection": { "residual_mm": 0.0, "max_correction_mm": 6.44 },
  "status": "MEASURED — rigid fails open, projection clears (testbed); two-hand projection TBD",
  "known_gaps": ["fingertip taper (uniform core radius overstates tip depths ~1-2 mm)", "cheek ROI conflates outer cheek + crease fold", "tongue SDF invalid on the hook clip (W10 probe sdfValid=false)"]
}
```

## 10. Rollout

See `ROLLOUT.md` in this directory. Order: Adri (done — this asset),
Kiriko, Vielra, Mae Okyra, Megami. Per-model: what exists vs what must be
built, test clip (walk + slap + hook), and the gate each model must pass.
