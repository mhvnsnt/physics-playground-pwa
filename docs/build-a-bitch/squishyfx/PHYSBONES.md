# PhysBones in preset schema v1 — L4 (CEILING-completion, 2026-11-17)

Go-ahead item #11 / finding C-40. The PhysBones parameter model, copied
verbatim (field names + ranges) into preset schema v1 — the same
`squishyfx-native-preset/v1` string, extended with a top-level `physbones`
key in each model's preset (the W7/W8/W9 precedent: `collision`, `tongue`,
`fsmp`). No second schema, no v2.

## Source (public behaviour only)

VRChat Creator docs, "PhysBones":
https://creators.vrchat.com/common-components/physbones/ (read 2026-11-17).
PhysBones is a **free native VRChat SDK component** (VRCPhysBone, v1.0;
v1.1 adds SquishyBones stretch/squish) — not a paid product. Our
implementation is original JavaScript in `lab/core/jiggle-engine.js`
(clean-room, no VRChat code, no SDK, no Dynamic Bones). All VALUES in the
presets are our own per-model tuning derived from the preset's measured
zones (stiffness/damping) and collision capsules (p25 estimator); only the
parameter NAMES and RANGES below are VRChat's.

## The parameter model (verbatim)

### VRCPhysBone — Transforms
| Field | Values | Meaning |
|---|---|---|
| `rootTransform` | bone name | Transform where the chain begins. |
| `ignoreTransforms` | list of bone names | Transforms (and their children) the component ignores. |
| `ignoreOtherPhysBones` | bool (default true) | Ignore other PhysBones beneath this one in the hierarchy. |
| `endpointPosition` | [x,y,z] | Creates extra bones at each chain endpoint. Non-zero required for a single bone, or a root with only direct children. |
| `multiChildType` | Ignore / First / Average | Behaviour of the root when multiple chains exist. Ignore: root does not move (use for hair). First: root forms one chain with the first child chain. Average: root motion is the average of all chains. |

### VRCPhysBone — Forces
| Field | Range | Meaning |
|---|---|---|
| `integrationType` | Simplified / Advanced | Math used to simulate the chain. Simplified is more stable; Advanced is more reactive. |
| `pull` | 0–1 | Force returning bones to their rest position. Positive Pull is required for Gravity to move bones toward the gravity direction (v1.1). |
| `spring` | 0–1 | Wobble while returning to rest. Simplified only. |
| `momentum` | 0–1 | Wobble while returning to rest. Advanced only (same description, slightly different effect). |
| `stiffness` | 0–1 | How much bones try to stay at their current orientation (v1.1: a ratio keeping the previous orientation). Advanced only. |
| `gravity` | 0–1 | Gravity applied. Positive pulls down, negative pulls up. v1.1: a ratio of how far bones rotate when at rest. |
| `gravityFalloff` | 0–1 | Gravity removed while at the rest position. 1.0 = no gravity at rest at all; full gravity at 90° from rest. Only when gravity ≠ 0. |
| `immobileType` | All Motion (default) / World (experimental) | How Immobile is calculated. All Motion damps any motion from the root's parent. World damps only positional locomotion; animation/IK still affect bones. |
| `immobile` | 0–1 | Reduces the effect movement has on bones. |

Most settings accept per-chain curves in VRChat; our presets use constants
(curves are a documented future extension, not silently approximated).

### VRCPhysBone — Limits
| Field | Range | Meaning |
|---|---|---|
| `limitType` | None / Angle / Hinge / Polar | Angular limit per bone. Limits are far more performant than colliders. |
| `maxAngle` | 0–180° | Cone (Angle) or plane slice (Hinge): maximum angle from rest. |
| `maxPitch` | 0–180° | Polar: maximum pitch. |
| `maxYaw` | 0–90° | Polar: maximum yaw. |
| `rotation` | pitch/yaw/roll 0–360° | Orientation of the limit. |

VRChat guidance: prefer Angle over Polar when pitch and yaw ranges are
similar (Polar has a non-zero performance cost; avoid >64 Polar limits).

### VRCPhysBone — Collision
| Field | Values | Meaning |
|---|---|---|
| `radius` | 0–9,999,999 (m) | Collision radius around each bone. Also the grabbing radius. |
| `allowCollision` | True / False / Other | True: collide with global colliders (incl. player hands). False: only the listed colliders. Other: filtered by avatar/world. |
| `colliders` | list of collider names | Colliders that specifically collide with these bones. |

### VRCPhysBoneCollider
| Field | Values | Meaning |
|---|---|---|
| `shape` | Sphere / Capsule / Plane | Collision shape. Global Collision only on Sphere/Capsule. |
| `radius` | m | Size extending from the origin. |
| `height` | m | Capsule height along Y, including half-spheres. Capsule only. |
| `position` / `rotation` | offset from the root transform | Collider placement. |
| `insideBounds` | bool | Contain bones within the bounds instead of keeping them out. |
| `bonesAsSphere` | bool | Treat PhysBone collision radii as spheres on the bone position rather than capsules along the bone. |
| `globalCollision` | True / False / Other | Whether other PhysBones may use this collider. Avatars: max 4 global colliders. |

Standard colliders (Avatar Descriptor): head, torso, hands L/R, feet L/R,
fingers L/R — set up automatically unless customised.

### VRCPhysBone — Stretch & Squish (SquishyBones, v1.1)
| Field | Range | Meaning |
|---|---|---|
| `stretchMotion` | 0–1 | How much motion affects stretch/squish. 0 = only grabbing/collisions stretch or squish. |
| `maxStretch` | multiple of rest length | Maximum stretch. |
| `maxSquish` | 0–1 (multiple of rest length) | Maximum shrink. |

### VRCPhysBone — Grab & Pose
| Field | Values | Meaning |
|---|---|---|
| `allowGrabbing` | bool (self/other filter on avatars) | Players may grab the bones. |
| `allowPosing` | bool | Players may pose the bones after grabbing. |
| `grabMovement` | 0–1 | 0 = bones use pull & spring to reach the grabbed position; 1 = bones move to it immediately. |
| `snapToHand` | bool | A grabbed bone snaps to the grabbing bone. |

### VRCPhysBone — Options
| Field | Meaning |
|---|---|
| `parameter` | Prefix exposing animator parameters: `{parameter}_IsGrabbed` [Bool], `{parameter}_IsPosed` [Bool], `{parameter}_Angle` [Float 0–1], `{parameter}_Stretch` [Float 0–1], `{parameter}_Squish` [Float 0–1]. Our engine exposes the same five readouts via `getPhysboneState(chainId)`. |
| `isAnimated` | Bone transforms may be animated; rest positions update per frame. Must be on for any animated bone in the chain. |
| `resetWhenDisabled` | Bones reset to default position when the component disables. |

### Hard limits (VRChat)
- One PhysBone component: max **256 transforms** (root + children).
- Maximum bounds box 10×10×10 m for touch/grab detection.
- Do not set humanoid bones (hip, spine, chest, neck, head, limbs) as
  PhysBone roots on VRChat avatars — duplicate the bone and re-parent.
  Our thigh chains root on the DEF thigh with `isAnimated` on; the caution
  is logged on each such chain, and the chain stays (this engine is not a
  VRChat avatar upload).

## How the engine maps the model (own-build)

`lab/core/jiggle-engine.js`, `applyPhysbonesProfile(preset)`:
- `pull` → constraint iterations (faster return to rest).
- `spring` (Simplified) / `momentum` (Advanced) → velocity retention (wobble).
- `stiffness` (Advanced) → extra velocity damping (hold orientation).
- `gravity` → gravity scale; `gravityFalloff` → per-segment gravity scaled
  by the angle from rest (full at 90°, as specified).
- `immobile` → root-motion inheritance damped by (1 − immobile). The
  engine has no separate locomotion channel, so Immobile Type World is a
  recorded approximation (same root delta as All Motion).
- Limits → per-segment direction clamps (cone / hinge plane + cone /
  polar pitch+yaw), preserving segment length.
- Colliders → sphere/capsule/plane push-out after the constraint passes
  (contact wins over length for the step; lengths recover over following
  steps). Collider centres are bone-anchored (bone world position + offset);
  capsule axes are world +Y at rest (recorded approximation).
- Stretch/squish → per-segment dynamic rest-length factor `lenF`, driven by
  axial motion (× `stretchMotion`) and by held tension (grab/collision),
  clamped to [`maxSquish`, `maxStretch`], leaking back to 1.0 at rest.
  Readouts mirror `{parameter}_Stretch` / `_Squish` / `_Angle`.
- Grab & pose → `grab(chainId, point, movement)`, `pose(chainId)`,
  `releaseGrab`, `releasePose`; the grabbed point is pinned during the
  constraint passes.

## What is NOT copied

VRChat's SDK code, Dynamic Bones (paid Unity asset, replaced by PhysBones),
any avatar, any preset values from VRChat's samples. The parameter model
above is public documentation; the numbers in the presets are ours.

## Tests

`lab/core/jiggle-engine.physbones.test.mjs` — 35 checks, node, no browser:
back-compat, stretch/squish + clamps, stretchMotion 0, Angle/Hinge/Polar
limits, sphere/capsule/plane colliders, grab & pose, gravity falloff,
immobile, normalize clamps, profile matching by rootTransform.
Results: `lab/core/jiggle-engine.physbones.test.results.json`.
