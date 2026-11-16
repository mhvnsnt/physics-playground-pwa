# Pond full-body life — industry-standard research (2026-11-08)

Web research only (browser.search + page fetches, 2026-11-08). No Blender,
no downloads of paid items, nothing bought. All prices/versions checked
Nov 2026; where a price could not be verified on a fetched page it is
flagged NOT VERIFIED, not guessed.

Standing rule (Jay, AGENTS.md/SOUL.md): the TOP-LEVEL industry-standard
way, from THEIR source and code — not hand-tooled, not homebrewed, fully
wired up, landed in the repo, from research, never guessing. Our own code
is thin glue only. If something cannot be measured from a real source,
this report says so plainly instead of guessing it.

Context this extends (do not redesign): `FOOT-GROUND-SYSTEM.md` (§2,
full stack L0–L9) and `333-EVEN-BETTER-REPORT.md` (§2 research, §6 R1–R6).
Pond facts carried in: 53 shape keys, plain-English names (not FACS);
Blink is driver-driven (check drivers first — Daldri-clothes lesson);
lab jiggle numbers to measure against are Verlet stiffness 60 /
damping 1.4 (a LAB tuning value, not a published standard — see §3).

## Verdicts up front (one line each)

| # | Item | Top free standard | Verdict |
|---|---|---|---|
| 1 | Elbow pole | Blender IK pole target (GPL, built-in) | WIRE IN — already in Blender; retarget twist correction is thin glue |
| 2 | Finger life | open-source-hands (MIT) + three-mediapipe-rig (MIT) | WIRE IN — joint-angle curl + bone-aim; three-mediapipe-rig is the bone-aim reference |
| 3 | Breast gravity + jiggle | VRM spring bone / UniVRM (MIT) + Wiggle Bones (GPL-3.0) | WIRE IN — Verlet spring bones; DOA Soft Engine is PATTERN ONLY (commercial, no published settings) |
| 4 | Stomach jiggle | Same spring-bone stack + Blender Cloth/Surface Deform (GPL) | WIRE IN — belly = cloth/sim-mesh region, not a bone chain alone |
| 5 | Face expressions | MediaPipe Face Landmarker 52 blendshapes (Apache-2.0) + three-mediapipe-rig face map (MIT) | WIRE IN — name-based semantic map onto Pond's 53 plain-English keys; tongueOut gap noted |
| 6 | Muscle life | BlenRig 6 (GPL, free) + Blender Pose Shape Keys + drivers (GPL) | WIRE IN — corrective shape keys + Mesh Deform; Ziva is DO NOT BUY ($50/mo) |
| 7 | Glute mass deformation + collision | Blender Cloth + Collision + Surface Deform (GPL, our pipeline) + IPMAN loss terms (research, pattern) | WIRE IN for floor/bench; character-vs-character deformation has NO free standard — gap stated plainly |
| 8 | Heartbeat + breathing drivers | Blender NLA additive layers (GPL) + published vital-sign ranges | CONFIRMED numbers; heartbeat amplitude has NO standard value — measure it, do not invent it |

---

## 1. ELBOW POLE — the standard elbow pole-vector method

| Field | Value |
|---|---|
| Top source | Blender IK constraint — Pole Target (Blender Manual / Blender Fundamentals 4.5 LTS, Blender Studio) |
| URL | https://studio.blender.org/training/blender-fundamentals-45-lts/blender_4-5_lts_rigging_constraints/ |
| Licence | GPL (Blender, built-in) |
| Cost | Free ($0) |
| Also checked | UE5 Control Rig Basic Two-Bone IK + pole vector (free with UE, 5% royalty over $1M); Cascadeur elbow/knee pole (Free $0 non-commercial, .casc-only export — PATTERN ONLY, FBX needs Indie $19/mo or $8/mo annual, $96/yr — DO NOT BUY for this) |

How it works: a two-bone IK chain (upper arm → forearm, chain length 2,
target = hand/wrist control) is under-determined in one degree of
freedom — the roll about the shoulder→wrist axis, which is exactly where
the elbow points. The pole target is a separate control object placed
behind the elbow; the IK solver rotates the chain so the middle joint
points at it. Blender's Pole Angle is the angle between the base bone's
local X axis and the line from the IK axis to the pole target (0° when
the pole sits on the base bone's +X axis; −90°/+90° are the common
working values). The rest pose must already have a slight bend toward
the pole direction, or the solver has no bend direction to continue.
UE5 does the same thing with a Pole Vector input on its Two-Bone IK /
`RigUnit_TwoBoneIKSimple` node, driven by a pole-vector control; the
modular-rig failure mode is identical (a straight rest pose makes the
solver pick the wrong bend direction — fix by giving the joint a visible
bend first).

Files/code to wire in vs rebuild:

- **Wire in (already in Blender, no install):** the IK constraint itself
  (`bpy.types.KinematicConstraint`, `pole_target`, `pole_subtarget`,
  `pole_angle`, `chain_count = 2`) on `forearm.L/R` (target = hand
  control) and on `shin.L/R` (pole = knee, forward). Rigify's generated
  `elbow_pole` / `knee_pole` controls are the same mechanism, already
  bundled.
- **Thin glue we write (rebuild the pattern, not the solver):** the
  retarget-side twist correction already designed in FOOT-GROUND-SYSTEM
  §1.4/L8 — keep the v9 forearm aim (wrist target never moves), then add
  a rotation about the shoulder→wrist axis that rolls the elbow toward
  the pole direction (out-back-down for hands-in-front / hands-on-hips;
  knees forward, never backward). Pole direction comes from anatomy +
  pose family, because the 2D track cannot supply it (measured §1.4:
  elbow offset 0.008–0.045 = bend in the depth plane).
- **Pattern only (never copied in):** Cascadeur's pole + AutoPhysics
  (free tier exports `.casc` only), MotionBuilder pole vectors (paid,
  ~$2,300/yr — DO NOT BUY).

---

## 2. FINGER LIFE — finger-bone keys from hand landmarks

| Field | Value |
|---|---|
| Top source (curl method) | open-source-hands — `src/kit/` hand-gesture-kit (~1,600 lines dependency-free TypeScript on MediaPipe Hand Landmarker) |
| URL | https://github.com/abouchedidxcode/open-source-hands |
| Licence | MIT (kit); MediaPipe itself Apache-2.0; model file is Google's official release, unmodified |
| Cost | Free ($0) |
| Top source (bone-aim method) | three-mediapipe-rig — `HandTracker.ts` (`syncFinger` + `lookAt` / `LookAtPoleAxis`), `BoneMapping.ts`, `face-blendshapekeys.md` |
| URL | https://github.com/bandinopla/three-mediapipe-rig |
| Licence | MIT (verified on the repo page, fetched 2026-11-08: "## License — MIT") |
| Cost | Free ($0) |

How it works: MediaPipe Hand Landmarker gives 21 landmarks per hand
(wrist + 4 points per finger: MCP/PIP/DIP/tip; thumb CMC/MCP/IP/tip).
Two complementary, both-sourced methods — use BOTH, they answer
different questions. (a) **Curl from joint angles** (open-source-hands:
"finger curl from joint angles" after OneEuro smoothing; pinch from
Euclidean tip distances, openness from tip spread): the curl of a joint
is the angle between its two adjacent segment vectors (MCP→PIP vs
PIP→DIP, etc.). This is the correct curl signal. The tip-to-MCP
distance ÷ extended-length formula in the v9 report was NOT confirmed
by any fetched source — do not use it for curl; tip distances are only
for pinch (thumb-tip ↔ index-tip) and openness. (b) **Bone-aim mapping**
(three-mediapipe-rig): orient each finger bone toward the next landmark
in its chain via `syncFinger` + the `lookAt` utility with a
`LookAtPoleAxis` (`+x` left hand, `−x` right hand); 3-segment
articulation for all five fingers on both hands (30 finger keys in its
`BoneMap`); palm orientation from wrist + index-base + pinky-base
(palm normal = cross product of wrist→index-MCP × wrist→pinky-MCP).
The tracker's `syncObjects` lerps/slerps toward a "Ghost" target at
`delta * 4` for stability.

Files/code to wire in vs rebuild:

- **Wire in:** open-source-hands `src/kit/` (MIT) — read its curl
  computation and OneEuro smoothing and port the arithmetic to the
  Python retarget (do not paste the TS verbatim into Blender; the
  algorithm is the wire-in, in our own thin glue). three-mediapipe-rig
  `src/tracking/util/lookAt.ts` + `HandTracker.ts` `syncFinger`
  (MIT) — the same: port the look-at + pole-axis math to the retarget's
  quaternion aim (the v9 forearm aim is the same family).
- **Rebuild (thin glue, Pond-specific):** the bone-name map Pond
  `f_index.01/02/03`, `f_middle`, `f_ring`, `f_pinky`, `thumb.01/02/03`
  L/R (all 32 exist in `pond_boots.glb`) → landmark chains
  (thumb CMC/MCP/IP/tip, fingers MCP/PIP/DIP/tip); handedness check
  (subject's left/right, not viewer's); OneEuro on the landmark stream
  before curl (same filter family as the body tracker).
- **Gap:** neither kit ships a Blender/Python finger retarget — the
  Blender-side keying is our glue. No paid tool needed.

---

## 3. BREAST GRAVITY + JIGGLE — how the best games/apps do it

| Field | Value |
|---|---|
| Top source (free, wire-in) | VRM spring bone — `VRMC_springBone` spec + UniVRM `VRMSpringBone.cs` (Verlet spring-bone solver) |
| URL | https://github.com/vrm-c/UniVRM/blob/master/Packages/VRM/Runtime/SpringBone/VRMSpringBone.cs and https://salivity.github.io/gltf/article/how-vrm-spring-bone-physics-works-in-gl-tf |
| Licence | MIT (UniVRM; three-vrm MIT, pixiv Inc.) |
| Cost | Free ($0) |
| Top source (Blender-side, wire-in) | Wiggle Bones v1.1.2 (maintained fork of Wiggle 2, Hans_Xwh) — VERIFIED current version 1.1.2, 7 Sep 2026, Blender 5.0+ |
| URL | https://extensions.blender.org/add-ons/wiggle-bones/ (fetched 2026-11-08; fork of jurassicjordan's fork of Labhatorian's fork of shteeve3d Wiggle 2) |
| Licence | GPL-3.0 |
| Cost | Free ($0) |
| Also checked | UE5 Anim Dynamics node (free with UE; box-approximation spring solver, no Physics Asset, no collision — defaults pin everything, constraints must be opened); MagicaCloth 2 BoneSpring/MeshSpring with a built-in **Breast** preset (Soft/Middle/HardSpring) — PAID Unity Asset Store asset, price NOT verified on any fetched page — DO NOT BUY without a price check; Dynamic Bones (Unity Asset Store, $20, Will Hong) — DO NOT BUY, superseded by free VRChat PhysBones + VRM springs; HS2/Koikatsu: DynamicBone-based, BreastPhysicsController + Butt Physics Editor in the HF Patch (community mods, patterns only — the game itself is commercial) |

How it works: the industry standard, from Mai Shiranui (1992) through
Dead or Alive (1996) to today, is **spring bones** — extra bones in the
soft area that lag behind the parent animation and spring back. One
joint per breast moves both as a unit; more joints = more independent
wobble at more cost. The solver is Verlet integration: each frame the
bone tail keeps its inertia × (1 − drag), is pulled toward its rest
direction by stiffness, pulled down by gravity, kept at bone length,
and pushed out of sphere/capsule colliders. DOA's Soft Engine (DOA5:
Last Round, PS4/Xbox One) is a dedicated secondary physics engine for
breasts that also compresses/deforms — but it is a **commercial game's
proprietary engine: PATTERN ONLY, never copied in, and it publishes no
settings**. The DOA Xtreme 3 lotion discussion is the clearest public
statement of the two knobs: gel = damping (less damping = longer
oscillation), lotion = stiffness (less stiffness = springs bend farther
under gravity). No game publishes per-part stiffness/damping/gravity
numbers — any "breast stiffness = X" quoted as a standard would be
invented, so this report does not invent one.

Real, sourced settings (the numbers that actually exist):

- **VRM / UniVRM defaults** (`VRMSpringBone.cs`, fetched): stiffness
  force 1.0 (range 0–4, start 0.5–1.5 and raise iteratively), drag force
  0.4 (range 0–1; typical 0.1–0.5), gravity power 0 for most VRoid hair
  (breasts need gravity > 0 — gravity direction (0,−1,0)), hit radius
  0.02. VRoid hair commonly uses stiffness 0.4–0.8, drag 0.4.
- **Wiggle Bones** (Blender): per-bone Mass / Stiffness / Damp +
  gravity, collision support, pinning, one-click "Bake Wiggle" to
  keyframes with preroll + loop options. Page caveat, quoted: "still
  experimental and might not work perfectly."
- **Lab numbers to measure against:** Verlet stiffness 60 / damping 1.4
  are OUR lab's tuning values on a different scale (not VRM's 0–4 /
  0–1 scale) — they are a calibration target for the pilot, not a
  published standard. The pilot must report Wiggle/VRM settings AND the
  lab-scale equivalents side by side, measured by watching, not by
  converting scales on paper.
- **UE Anim Dynamics:** per-node Bound Bone + Box Extents + Local Joint
  Offset; linear/angular constraint springs; spherical Inner/Outer
  limits as pseudo-collision; Chain mode is much more expensive and
  needs tuning to avoid flailing (solver iterations pre ≈ 4× post).

Files/code to wire in vs rebuild:

- **Wire in:** Wiggle Bones from Blender Extensions (install via
  Edit › Preferences › Extensions, search "Wiggle Bones") — enable
  wiggle on chest bones, set per-bone stiffness/damping, bake to
  keyframes. UniVRM `VRMSpringBone.cs` (MIT) — read its Verlet step as
  the reference implementation for any glue-side spring math; do not
  re-derive the integrator by hand.
- **Rebuild (thin glue):** breast bone chains on Pond's own rig (her
  own bones only — never another character's rig); gravity direction
  per pose (lying = gravity along the body, not world-down — the W1
  lying case needs this or the breasts hang the wrong way); collision
  spheres on the torso so the breasts do not sink into the chest.
- **Pattern only:** DOA Soft Engine, HS2/Koikatsu DynamicBone setups,
  MagicaCloth Breast preset values.

---

## 4. STOMACH JIGGLE — soft-tissue belly physics

| Field | Value |
|---|---|
| Top source | Blender Cloth + Surface Deform (our own deformation pipeline) + Wiggle Bones spring bones (§3) |
| URL | https://docs.blender.org/manual/en/latest/physics/cloth/ (Blender Manual) and https://extensions.blender.org/add-ons/wiggle-bones/ |
| Licence | GPL (Blender built-in) / GPL-3.0 (Wiggle Bones) |
| Cost | Free ($0) |
| Also checked | Blender Soft Body (GPL, built-in — "designed primarily for adding secondary motion… like jiggle for body parts"; Goal stiffness/damping, edge Pull 0.5 = latex / 0.9 = sweater / 0.999 = leather, Push, Damp max 50); MagicaCloth MeshSpring Breast preset pattern (paid, see §3); Flesh Dynamics (Unity, itch.io — paid, price not stated on the fetched page — DO NOT BUY, pattern only: painted soft regions, volume-preserving deformation, impact spread, two-way Rigidbody interaction) |

How it works: the belly is NOT a bone chain — it is a soft-tissue
REGION, so it needs a mesh sim, not (only) springs. The standard
Blender method, demonstrated in the widely-shared belly-jiggle
workflow and identical to our own deformation pipeline: select the
belly vertices → vertex group (`belly`) → separate into a sim object
→ close the boundary (Grid Fill) → Cloth physics on the separated
piece → Surface Deform on the original body targeting the cloth object,
bound to the `belly` group. Poking the belly (or the body moving) then
wobbles the region and settles. The same stack with a `glutes` /
`breast` / `thigh` group is the general soft-tissue method. Spring
bones (§3) handle the bone-level follow-through on top; cloth handles
the surface wobble. Blender's own Soft Body manual says the same
thing in reverse: use a Lattice or Curve Guide soft body instead of the
object itself where possible, and keep vertex distribution even with
enough vertices for collisions.

Real, sourced settings:

- **Blender Cloth (belly region):** quality steps, vertex mass,
  bending stiffness, internal springs, pressure, collision settings —
  per the Blender 5.2 belly workflow; no single canonical number set
  exists, so the pilot tunes by watching and records the exact values
  used. **Surface Deform:** Falloff 4.000, Strength 1.00 (our proven
  pipeline values — keep them).
- **Blender Soft Body:** Goal stiffness (low = weak springs, more
  flexible; high = tight), Goal damping (higher = less jiggle), edge
  Pull/Push/Damp as above.
- **What NOT to do:** the BlenderArtists consensus on mesh squishing
  is blunt — shape keys + frame-by-frame correction are the only
  reliable Blender-native answers for contact squish, and true
  muscle/fat-accurate deformation needs underlying anatomy (muscles,
  bones, tendons) that a surface sim does not have. Report the limit
  honestly; do not promise Ziva-level tissue.

Files/code to wire in vs rebuild:

- **Wire in:** Blender's own Cloth + Soft Body + Surface Deform +
  Collision modifiers (GPL, already in Blender 5.2); Wiggle Bones
  (§3) for the bone-level settle on top.
- **Rebuild (thin glue):** the per-region vertex groups (`belly`,
  `glutes`, `breast_L/R`, `thigh_L/R`) on Pond's own mesh; the
  Collision hand/prop → Cloth sim mesh → Surface Deform chain per
  region (the pipeline already proven for deformation, extended to
  more regions); bake the sim to keys so it travels to the game.

---

## 5. FACE EXPRESSIONS — 53 shape keys from tracked face data

| Field | Value |
|---|---|
| Top source | MediaPipe Face Landmarker — 52 blendshape categories (ARKit standard) + 478 landmarks (468 face + 10 iris, refine_landmarks=True) |
| URL | https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker and https://github.com/bandinopla/three-mediapipe-rig/blob/HEAD/face-blendshapekeys.md |
| Licence | Apache-2.0 (MediaPipe) |
| Cost | Free ($0) |
| Top source (mapping) | three-mediapipe-rig `FaceTracker` + `face-blendshapekeys.md` — blendshape names ARE the ARKit names; face mesh must be named `face*`, keys not found are ignored |
| URL | https://github.com/bandinopla/three-mediapipe-rig |
| Licence | MIT (verified, fetched 2026-11-08) |
| Cost | Free ($0) |
| Also checked | Ready Player Me avatar pipeline (DeepWiki): `updateBlendShapes()` traverses the scene, matches `morphTargetDictionary` names to the 52 scores, swaps Left/Right when flipped; GNM face puppet (`face_mapping.py`): pose matrix → head joint, blendshapes → region-masked semantic bases, mouth decoupled from eyes/brows |

How it works: Face Landmarker outputs 52 blendshape scores in [0,1]
per frame plus a 4×4 facial transformation matrix (head pose). The
standard mapping is **by name, never by index** — the order happens to
be `_neutral` then alphabetical but nothing guarantees it across model
versions. Left/Right are the SUBJECT's left/right (ARKit convention),
not the viewer's; on a mirrored preview the subject's left eye appears
on the right of the image, so flip L/R when the source is mirrored.
The 52 categories (from `face-blendshapekeys.md`, fetched): brow
(browDownLeft/Right, browInnerUp, browOuterUpLeft/Right), eyes
(eyeBlinkLeft/Right, eyeLookDown/In/Out/Up Left/Right, eyeSquint,
eyeWide), nose (noseSneer), cheeks (cheekPuff, cheekSquint), jaw
(jawForward/Left/Open/Right), mouth (mouthClose, mouthDimple,
mouthFrown, mouthFunnel, mouthLeft/Right, mouthLowerDown, mouthPress,
mouthPucker, mouthRollLower/Upper, mouthShrugLower/Upper, mouthSmile,
mouthStretch, mouthUpperUp), tongue (tongueOut).

Pond's keys are plain-English, not FACS — the standard way to map them:

1. **Probe first (measured, not guessed):** Pond's 53 keys were
   surveyed 2026-11-08 (cleanest set in the roster); the 2026-11-04
   probe measured only `Blink` (7.7 cm displacement) and
   `eyes-blink-happy` (2.7 cm). The `eyes-look-*` iris displacement
   measurement is still OWED — do not guess whether the sideways
   glance is rest pose or a keyed value.
2. **Name-based semantic map (thin glue table):** build a mapping
   table ARKit name → Pond key name(s), one row per key, by (a) exact
   name match where it exists, (b) semantic match where Pond's
   plain-English name means the same action (e.g. ARKit
   `mouthSmileLeft/Right` → Pond's smile keys; `eyeBlinkLeft/Right` →
   `Blink` L/R if split, else one `Blink` driven by max(L,R)),
   (c) combination where one ARKit action needs two Pond keys, and
   (d) UNMAPPED where Pond has no equivalent — recorded, not forced.
   three-mediapipe-rig's rule applies: keys not found are ignored, so
   a partial map degrades gracefully.
3. **Gaze is NOT raw iris position:** correct gaze = iris offset
   relative to the eye corners MINUS head pose (from the 4×4 matrix).
   Shortcut already in the tracker: `eyeLookUp/Down/In/Out` scores
   drive eye-look keys or eye-bone rotation directly, no iris geometry
   needed. Games do look-target + Aim constraint on eye bones, head
   follows with a clamped angle (never the "Exorcist" over-rotation);
   *The Last of Us Part II* combines designer look-at targets with
   animated saccades on top of eye-aim.
4. **Blink / saccade numbers (sourced, see §5a):** blink 12–15/min at
   rest, 100–150 ms closed (3–5 frames at 30 fps), full cycle ~300 ms;
   saccades 10–100 ms for <20° jumps, fixation 100–200 ms between
   saccades; eyes lead the head by ~40 ms; a blink often fires on a
   gaze shift. Interval must be RANDOMISED (2–6 s, e.g. 2.2–6.5 s) —
   fixed-interval blinking reads doll-like. 333 needs NO blink (source
   does not blink in 3.4 s) — adding one would be inventing.

**Gap, stated plainly:** MediaPipe's 52 categories are NOT exactly
ARKit's 52. The HackCMU2026 handoff measured it from the model dump:
`_neutral` is MediaPipe's own and is NOT a morph target (never send it
to the rig); the other 51 are exactly ARKit's names — but ARKit's
`tongueOut` is ABSENT, so if Pond has a tongue key, nothing in this
pipeline will ever drive it. That is a 51-drivable-coefficient pipeline,
not 52. Also: Pond's keys are driver-driven (check drivers FIRST —
plain value sets may be silently overwritten, Daldri-clothes lesson).

Files/code to wire in vs rebuild:

- **Wire in:** MediaPipe Face Landmarker (Apache-2.0) — already the
  tracker; three-mediapipe-rig `FaceTracker` + `face-blendshapekeys.md`
  (MIT) — the name list and the ignore-if-absent rule.
- **Rebuild (thin glue):** the Pond semantic map table (ARKit →
  Pond key, with gain per key — Pond keys are not calibrated to
  ARKit 0–1, so each mapped key needs a measured gain from the
  displacement probe); median-3 + drop-first-after-gap filtering
  (already in v9 for the face channels); the look-key iris
  displacement probe (owed).

### 5a. Blink / saccade sources (for the procedural layer)

- Blink 12–15/min, vision blocked ~100–150 ms: Irwin & Robinson,
  "Perceiving a Continuous Visual World Across Voluntary Eye Blinks"
  (J. Exp. Psychol., citing Stern, Walrath & Goldstein 1984; Riggs,
  Volkmann & Moore 1981) — https://www.researchgate.net/publication/303889701_Perceiving_a_Continuous_Visual_World_Across_Voluntary_Eye_Blinks
- Relaxed blink rate 12–19/min, duration 100–400 ms: Merino et al.,
  BioMed Eng OnLine (2015) 14:48 — https://link.springer.com/content/pdf/10.1186/s12938-015-0046-0.pdf
- Saccade 10–100 ms (<20°), fixation 100–200 ms between saccades:
  same Merino et al. source. Blink interval 2–10 s, ~17/min lab
  average: Wikipedia "Blinking" — https://en.wikipedia.org/wiki/Blinking

---

## 6. MUSCLE LIFE — muscle deformation / secondary motion, full body

| Field | Value |
|---|---|
| Top source (free, wire-in) | BlenRig 6 — auto-rig + Mesh Deform cage/lattices + muscle-style deformation, film-quality rig used in Blender Open Movies |
| URL | https://github.com/jpbouza/BlenRig and https://studio.blender.org/blog/blenrig-blenrig-public-release/ |
| Licence | GPL (Blender Studio: "available as GPL software in a public GIT repository") |
| Cost | Free ($0; Superhive lists $1.00 as a store placeholder — the GitHub release is free) |
| Top source (Blender-native method) | Blender Pose Shape Keys extension + Shape Key Drivers (Blender Manual) — corrective shape keys driven by bone rotation |
| URL | https://studio.blender.org/tools/addons/pose_shape_keys and https://docs.blender.org/manual/en/latest/animation/drivers/workflow_examples.html |
| Licence | GPL (Blender) |
| Cost | Free ($0) |
| DO NOT BUY | Ziva VFX — $50/month (SourceForge comparison, fetched) — FEM muscle/fat/skin sim (StVK, NeoHookean, co-rotational, anisotropic), Anatomy Transfer. Paid, Maya-only, DO NOT BUY. |
| DO NOT BUY | X-Muscle System 4.0 — $39.97 (Superhive, fetched) — muscle/fat/tissue flex + jiggle + bulge. Paid, DO NOT BUY unless a specific gap forces a re-check with Jay. |
| Also checked | Maya Muscle system (paid, Maya-only — pattern only: smart/self/multi-object collisions); Dynamic Skinning (GPL-3.0-or-later, free — velocity-driven lag/oscillation/settle, BUT its own page states "no bake yet for a reproducible final render" — viewport preview only, NOT the render pipeline); UE muscle deformation (UE5 Chaos / muscle systems — free with UE, pattern only for the Blender pipeline) |

How it works: there is NO free, open, drop-in FEM muscle simulator
for Blender — that is the honest gap, and Ziva/X-Muscle exist precisely
because of it. The free industry-standard method is **corrective shape
keys + Mesh Deform**, which is what BlenRig 6 ships: a Mesh Deform cage
(the most advanced deformation technique in Blender for organic
models, per BlenRig) drives the skin, lattices add volume control, and
pose-driven corrective shape keys add the muscle bulge / skin slide
that bones alone cannot do. The Blender-native workflow (Manual,
"Shape Key Drivers"): pose the armature so the problem is visible →
sculpt the corrected shape as a shape key on top of the armature
deformation (Edit Mode Display + Cage Editing on) → add a driver on
the key's Value from the bone's rotation (direct mapping, or
rotational difference to a target bone) → the key activates smoothly
as the pose is entered. The Pose Shape Keys extension automates the
bookkeeping: pose → keyframe it → add a Pose Shape Key entry → sculpt
→ "Auto-initialize Driver" builds the driver from the detected bone
transforms. A bicep bulge is the textbook example (sculpt the bulge,
drive it from the elbow/forearm bone rotation); a neck muscle on head
turn is the extension's own example.

Files/code to wire in vs rebuild:

- **Wire in:** BlenRig 6 from GitHub (GPL) — study its Mesh Deform
  cage + lattice + corrective-key workflow; do NOT re-rig Pond with
  BlenRig (own-rig rule: Pond keeps her own 224-bone rig — BlenRig is
  the deformation PATTERN and its cage technique, not a replacement
  rig). Blender Pose Shape Keys extension (GPL, Blender Studio) —
  install and use for the corrective keys.
- **Rebuild (thin glue):** Pond-specific corrective keys, sculpted on
  HER mesh, driven by HER bones: bicep/tricep bulge on elbow bend,
  thigh/calf on knee bend, shoulder on arm raise, glute/hip on hip
  flexion, belly on spine bend. Each key gets a driver + a measured
  activation range; each is verified by watching, not by assuming the
  bulge amount.
- **Gap, stated plainly:** no free tool gives Ziva-style true FEM
  muscle sliding/volume preservation in Blender. The corrective-key +
  Mesh Deform stack is the top FREE standard, and it is a sculpted
  approximation, not a simulation. If Jay ever wants true FEM, that is
  a Ziva ($50/mo) or Houdini decision, not a free-tool decision — and
  it is NOT approved here.

---

## 7. GLUTE MASS DEFORMATION + COLLISION — flattening/spreading on contact

| Field | Value |
|---|---|
| Top source (floor/bench contact) | Blender Cloth + Collision + Surface Deform (our deformation pipeline) + IPMAN loss terms (research pattern) |
| URL | https://docs.blender.org/manual/en/latest/physics/cloth/ and https://arxiv.org/abs/2303.18246 (IPMAN, Tripathi et al., CVPR 2023, Max Planck) |
| Licence | GPL (Blender) / research paper, code+data for research at https://ipman.is.tue.mpg.de |
| Cost | Free ($0) |
| Also checked | Blender Soft Body + Collision (GPL — Goal stiffness/damping, self-collision); Cinevva plane constraint (free blog implementation — clamp to plane + 0.025 thickness offset, kill downward velocity, damp sliding γ = 8 s⁻¹); Flesh Dynamics (Unity, paid, price not stated — DO NOT BUY, pattern only); PMX/MMD soft bodies (Bullet soft-body, TriMesh/Rope — mainstream MMD never fully supported them; pattern only) |

How it works — floor/bench contact (the solvable part): this is our
existing deformation pipeline rotated to a new region. (1) **Surface
detection:** the contact surface is already known from the ground
layer (FOOT-GROUND-SYSTEM L0/L4 — floor level from p95 heel y, step-top
from shoulder median, bench at knee height / 36 cm in lab studies);
the glute contact plane is that surface, not a raycast at sim time —
raycast-down (UE5 Control Rig foot placement) is the runtime pattern,
fitted-plane is ours. (2) **Collision objects:** the floor plane /
bench box / step box get Blender Collision physics (thickness +
damping); the glute region is a duplicated sim mesh with Cloth, bound
back to the original body by Surface Deform (Falloff 4.0, Strength 1.0).
(3) **Pressure-based deformation:** IPMAN's loss terms are the design
to copy — a pressure heatmap over the body inferred from penetration
depth (deeper penetration = higher pressure), centre of pressure (CoP)
from the heatmap, centre of mass (CoM) from per-part volume, a ground
contact loss (reward vertices near the plane, penalise vertices below
it — its L_push/L_pull terms), and a stability loss pulling CoM toward
CoP. In Blender terms: the cloth sim's collision pushes the glute
verts out of the floor/bench, the pressure proxy is penetration depth,
and the settle is the Cinevva clamp (plane + 0.025 thickness offset,
kill downward velocity on contact, damp sliding). The visual result is
flattening (verts stop at the plane) + spreading (cloth pressure /
volume preservation pushes the region sideways) — the same squash
that the BlenderArtists thread describes as "shape keys +
frame-by-frame correction" being the only fully reliable Blender
answer, with cloth as the reasonable automated approximation.

How it works — character-vs-character contact (the gap): **there is
NO free industry standard for two skinned characters deforming each
other's soft tissue on contact, and no game ships one as a standard
system.** What exists: (a) rigid-body colliders on bones (MMD PMX
rigid bodies, VRM `VRMC_node_collider` sphere/capsule colliders,
UE Physics Asset bodies) — these PREVENT interpenetration of the
rigs, they do not deform flesh; (b) paid Unity assets (Flesh
Dynamics — painted soft regions + volume-preserving deformation +
two-way Rigidbody interaction, price not stated, DO NOT BUY) that do
it as a bespoke GPU vertex-deformation pass; (c) the BlenderArtists
consensus that bi-directional soft-body interaction "is notoriously
difficult to set up" and produces strange behaviour when soft bodies
actually collide. Games handle character-vs-character contact by
avoiding it: animation is authored so bodies do not interpenetrate,
colliders push whole bodies apart, and any "squish" is a hand-keyed
corrective shape key fired by a contact event — not a live sim.
**Say it plainly: for Pond-vs-other-model contact, the standard is
corrective shape keys driven by a contact event (distance/proximity
between named bones/verts crossing a threshold), NOT a live
two-body soft sim.** That is buildable with our own glue; a live
two-body FEM sim is the gap, and no free tool closes it.

Files/code to wire in vs rebuild:

- **Wire in:** Blender Cloth + Collision + Surface Deform (GPL,
  already the pipeline); IPMAN paper + project page (research, pattern
  — its loss terms, not its SMPL-X body model, which is licence-blocked
  for this project); Cinevva plane-constraint settle (free blog code,
  pattern).
- **Rebuild (thin glue):** `glutes` vertex group + sim mesh (same
  recipe as §4's `belly`); floor/bench/step Collision objects placed
  from `ground.json`; a contact-event driver (proximity between glute
  verts and the other model's named collision bones → corrective
  shape-key value) for character-vs-character; bake everything to keys.
- **Gap:** live two-body soft-tissue sim — no free top tool exists.

---

## 8. HEARTBEAT + BREATHING DRIVERS — additive NLA layers

| Field | Value |
|---|---|
| Top source | Blender NLA editor — additive `breathing` Action (chest/spine bones only), strip blend COMBINE (rotations; plain ADD misbehaves on quaternions) |
| URL | https://docs.blender.org/manual/en/latest/animation/armatures/ (Blender Manual, NLA) |
| Licence | GPL (Blender, built-in) |
| Cost | Free ($0) |
| Also checked | UE additive animation layers / Unity Animation Rigging additive layers (same pattern, engine-side); Ready Player Me breathing guide; OpenFaceFX procedural breath (~0.25 Hz + per-clip jitter + random phase); Unreal Fest 2026 GEICO Gecko case (shoulder+chest additive breathing loop "disproportionately impactful for its low authoring cost") |

How it works: breathing and heartbeat are SMALL additive motions
layered on top of whatever the body is already doing — never baked
into the base retarget. One NLA strip per driver (`breathing`,
`heartbeat`), each containing only the bones it moves, pushed above
the base action with blend COMBINE. The strip's rate comes from
measured physiology; its amplitude comes from MEASURED source video
(chest rise in pixels/landmarks) — never a fixed invented amplitude.
Heartbeat is a chest-wall micro-motion, not a visible chest heave: it
rides on the breathing strip as a faster, much smaller additive layer,
and its only honest visible channel is a subtle chest/skin pulse —
anything bigger would be a cartoon, not a heartbeat.

Confirmed numbers (sourced, not guessed):

- **Breathing, rest:** 12–20 breaths/min (normal adult resting range;
  relaxed 12–16; average resting 14–18). 15/min = 0.25 Hz = one 4 s
  cycle = 120 frames at 30 fps. Sources: Niva Bupa / AHA-cited ranges
  (https://www.nivabupa.com/health-wellness-articles/what-is-the-normal-respiratory-rate-and-how-to-measure-it.html),
  Wikipedia respiratory-rate summary (12–16 typical, 12–20 normal
  range). Higher when active/exerted — measure the source clip's
  actual rate, do not assume 15.
- **Heartbeat, rest:** 60–100 bpm (AHA normal resting range; 72 bpm
  typical; athletes 40–60). 72 bpm = 1.2 Hz = one beat every 0.83 s =
  25 frames at 30 fps. Source: same vital-signs references above.
  (Note: the often-quoted "one breath per four heartbeats" rule of
  thumb gives ~20 breaths/min at 80 bpm — it is a teaching
  approximation, not a measurement; use the measured ranges above.)
- **Breathing amplitude:** NO standard number exists. It must be
  MEASURED from the source video. Any fixed amplitude would be
  invented — the v9 report already states this, and this research
  confirms it: no fetched source gives a chest-rise amplitude.
- **Heartbeat amplitude:** NO standard number exists either. There is
  no published "chest displacement per heartbeat" for animation use.
  It is subtle by definition (a resting heartbeat is not visible as
  chest motion at normal viewing distance) — the pilot must measure
  the smallest visible pulse from the source (if any is visible at
  all) and use that, or label the heartbeat layer as a micro-motion
  felt in close-up only. Do NOT invent a millimetre value.

Files/code to wire in vs rebuild:

- **Wire in:** Blender's own NLA editor (GPL, already wired in) —
  no add-on needed. Same pattern as the blink/idle-sway additive
  strips (FOOT-GROUND-SYSTEM L9 R1/R4).
- **Rebuild (thin glue):** the `breathing` Action (chest/spine bones,
  sine at the measured rate, amplitude from the source chest-rise
  measurement); the `heartbeat` Action (chest bones only, 1.2 Hz,
  amplitude = measured-or-minimal, labelled as such); the NLA strip
  stack order (base → breathing → heartbeat → blink/gaze), each
  COMBINE, each independently enable-able so Jay can watch with and
  without each layer.

---

## Cross-cutting: what to wire in first (Pond pilot order)

1. **Elbow pole twist correction** (§1) — defect #1, already designed;
   Blender IK pole target is the verification rig.
2. **Finger keys** (§2) — joint-angle curl (open-source-hands) + bone-aim
   (three-mediapipe-rig); biggest remaining "dead" read in 333.
3. **Breathing + heartbeat NLA strips** (§8) — cheapest aliveness win;
   rates confirmed, amplitudes measured from source.
4. **Wiggle Bones on chest + hair** (§3) — v1.1.2 verified, GPL-3.0,
   install from Blender Extensions; bake to keyframes.
5. **Belly + glute cloth regions** (§§4, 7) — extend the proven
   deformation pipeline by vertex group; floor/bench contact first,
   character-vs-character as corrective keys on a contact event.
6. **Face semantic map** (§5) — probe the look keys first (owed),
   then build the ARKit → Pond table; tongueOut gap recorded.
7. **Muscle corrective keys** (§6) — BlenRig-cage pattern + Pose Shape
   Keys; one muscle group at a time, watched per group.

## DO NOT BUY list (from this research)

| Tool | Price (verified) | Why not |
|---|---|---|
| Ziva VFX | $50/month | FEM muscle sim; Maya-only; paid |
| X-Muscle System 4.0 | $39.97 (Superhive) | Muscle/tissue add-on; paid |
| Dynamic Bones (Unity) | $20 (Asset Store) | Superseded by free VRM springs / PhysBones |
| Cascadeur Indie (for FBX export) | $19/mo or $8/mo annual ($96/yr) | Free tier is .casc-only; pattern only |
| MagicaCloth 2 | Price NOT verified on fetched pages | Paid Unity asset; Breast preset is pattern only until priced |
| MotionBuilder | ~$2,300/yr | Paid; pattern only |
| Flesh Dynamics (Unity) | Price NOT verified | Paid; pattern only |
| SpringFX | $15 (prior research, not re-verified) | Paid; not approved |

## Sources fetched (2026-11-08)

- Blender Fundamentals 4.5 LTS — Constraints (Pole Target):
  https://studio.blender.org/training/blender-fundamentals-45-lts/blender_4-5_lts_rigging_constraints/
- Blender Artists — pole-vector bind-pose guide + clean pole-vector
  generator script: https://blenderartists.org/t/generate-clean-pole-vectors/1632534
- open-source-hands: https://github.com/abouchedidxcode/open-source-hands (MIT)
- three-mediapipe-rig: https://github.com/bandinopla/three-mediapipe-rig (MIT, fetched)
  + face-blendshapekeys.md: https://github.com/bandinopla/three-mediapipe-rig/blob/HEAD/face-blendshapekeys.md
- Wiggle Bones (Blender Extensions, v1.1.2, 7 Sep 2026, GPL-3.0, fetched):
  https://extensions.blender.org/add-ons/wiggle-bones/
- UniVRM VRMSpringBone.cs: https://github.com/vrm-c/UniVRM/blob/master/Packages/VRM/Runtime/SpringBone/VRMSpringBone.cs
- VRM spring-bone explainer: https://salivity.github.io/gltf/article/how-vrm-spring-bone-physics-works-in-gl-tf
- UE Anim Dynamics / SpringBone docs: https://docs.unrealengine.com/4.26/en-US/API/Runtime/AnimGraphRuntime/BoneControllers/FAnimNode_SpringBone
- MagicaCloth BoneSpring/MeshSpring guides (Breast preset):
  https://magicasoft.jp/en/magicaclothbonespringstart-2/ and https://magicasoft.jp/en/magicaclothmeshspringstart-2/
- DOA Soft Engine (pattern only): https://tvtropes.org/pmwiki/pmwiki.php/Videogame/DeadOrAlive and https://boobypillows.com/blog/history-culture/video-games-breasts-jiggle-physics
- Blender Soft Body manual: https://docs.blender.org/manual/en/latest/physics/soft_body/introduction.html
- BlenderArtists mesh squishing thread: https://blenderartists.org/t/mesh-physical-interactions-squishing-etc/1476777
- IPMAN (CVPR 2023): https://arxiv.org/abs/2303.18246 — project: https://ipman.is.tue.mpg.de
- BlenRig 6: https://github.com/jpbouza/BlenRig and https://studio.blender.org/blog/blenrig-blenrig-public-release/
- Pose Shape Keys: https://studio.blender.org/tools/addons/pose_shape_keys
- Shape Key Drivers (Blender Manual): https://docs.blender.org/manual/en/latest/animation/drivers/workflow_examples.html
- X-Muscle FAQ/price: https://superhivemarket.com/products/x-muscle-system/faq
- Blink (Irwin & Robinson): https://www.researchgate.net/publication/303889701_Perceiving_a_Continuous_Visual_World_Across_Voluntary_Eye_Blinks
- Blink/saccade (Merino et al. 2015): https://link.springer.com/content/pdf/10.1186/s12938-015-0046-0.pdf
- Vital signs (breathing 12–20/min, heart 60–100 bpm): https://www.nivabupa.com/health-wellness-articles/what-is-the-normal-respiratory-rate-and-how-to-measure-it.html
- Cascadeur pricing (checked Sep–Nov 2026): https://cascadeur.com/plans (via https://useaiforx.com/tool/cascadeur/ and https://aisotools.com/blog/cascadeur-review-2026)
- Flesh Dynamics (pattern only, paid): https://frostpunchgames.itch.io/flesh-dynamics
- MediaPipe Face Landmarker: https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker
- HackCMU2026 ARKit-parity note (51 drivable + _neutral, tongueOut absent):
  https://github.com/xinyichan04/hackcmu2026/blob/HEAD/AVATAR3D-HANDOFF.md
