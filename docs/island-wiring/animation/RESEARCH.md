# Animation — research note (island game, Group 2)

Staged only. System-level: pipelines, drivers, physics parameters.
No commercial game files/code/art copied in.

## 1. Best-in-class reference per system

### 1a. Retarget pipeline — Rokoko Studio Live (Blender) + Quaternius CC0 library
**How it works (measured, public docs):** import the source armature
(BVH/FBX mocap) and the target rigged character into one Blender scene, both
in the same pose (typically T-pose), tick "Automatic Bone Orientation" on
import (it gives bone rolls the retargeter can work with) and "Ignore Leaf
Bones" (no extra `_end` bone at every fingertip). In the Rokoko panel pick
source armature → target armature, press **Build Bone List** — it builds a
source→target bone-pair table automatically — check the pairings by eye
(left arm to left arm), tick **Auto Scale** if the skeletons differ in size,
press **Retarget Animation**, and the motion bakes onto the target rig; then
delete the source armature. If feet sink or hips stay put, the guide says to
try Auto Scale off or switch "Use Pose" to Current. The retargeting feature
is free and needs no premium account (Rokoko's own guide); the plugin is
open source on GitHub and on Blender's official extensions platform.
**What exists already (REUSED, not rebuilt):** our mocap library —
`~/workspace/mocap-library/` — 376 entries (241 tracked, 135 failed,
reconciled 2026-11-05), pipeline `pipeline/build_index.py` v1.0, rerun key
per video (share URL + canonical reel + SHA-256 + pipeline version). Our
retarget clips are 2D-plane proxy retargets (`video-mocap/retarget.py`)
unless noted. **What is owed for this game:** per-character retargets from
the UAL Idle_Loop (Quaternius, CC0) via each character's OWN bone map —
Kiriko (Genesis/Rigify, 246 joints), Daldri (1,046 bones), Jessy (Rigify),
Qhala walk (bip_ bone names must be measured first). See WIRED.md.

### 1b. Idle / breathing / blink drivers — ARKit 52 + FACS, standard game practice
**How it works (measured):** ARKit defines exactly 52 blendshapes, each a
0.0–1.0 weight, driven per frame (typically 60 Hz) and combined additively.
A gold-standard idle is NOT a fixed timer: blink uses a randomized
distribution with occasional double blinks and "blincades" (blinks during a
saccade), closure ~0.1–0.2 s; a three-second idle loop with breathing, a
blink every 3–5 s, and a small weight shift already reads as alive. Resting
breath is 12–16/min; breath rate rises with arousal/exertion. Our own
face work measured the same channels moving in real video (eyeBlink,
eyeSquint, eyeLook, brow, mouth, jaw peak above 0.8 in several videos;
cheekPuff/noseSneer/cheekSquint read 0.0 everywhere — dead channels, never
driven). **Eyelid/blink rule (MEMORY 2026-11-04):** blink comes from real
tracked eyeBlinkLeft/Right channels in the face-tracker CSVs (rate,
duration, double-blinks measured from videos, e.g. 143), not authored
timing invented from scratch; authored fill only where tracked data
genuinely gaps, labelled as authored.
**What we wired:** `stage_expression_map.json` (stage → ARKit targets,
blink/breath rates, idle + jiggle level) and `idle_selector.mjs` (picks the
base idle per character by the fixed rule live-clip → UAL retarget plan →
owed, then layers the stage on top).

### 1c. Expression drivers — FACS (Ekman & Friesen) + ARKit 52
**How it works:** FACS codes visible muscle actions (AU1 inner brow raiser,
AU2 outer brow raiser, AU4 brow lowerer, AU6 cheek raiser, AU25 lips part,
AU32 lip bite, AU19 tongue show…). ARKit 52 is the runtime bridge: each AU
maps to one or more named blendshapes with a weight (our `facs_tables.json`
already maps all of them, with confidence labels direct/approximation).
Example measured in our library: AU1+2 (brow raise) is the most saturated
channel family — 1.00 in video 156, 0.99 in 143/157/162. **What exists
already (REUSED):** `~/workspace/facs-wiring/facs_tables.json` (full AU→
blendshape map), `~/workspace/facs-wiring/facs_map.py` + `build_tables.py`,
`~/workspace/facs-wiring/tests/test_facs_map.py`, `~/workspace/face-tongue-wiring/ark52.json`
(all 52 names/indices), `livelink_receiver.py` (UDP receiver for live
ARKit data), `blink_proof.js`. **What we wired:** the stage→expression
table only — no FACS table was rebuilt.

### 1d. Jiggle / physics — Wiggle Bones (Blender) + XPBD (Macklin/Müller/Chentanez 2016)
**How Wiggle Bones works (measured):** each enabled bone head/tail is a
point mass on a virtual spring (mass–spring–damper). In Pose Mode select
the bones, enable Bone Tail, and they become "wiggly": stiffness (higher =
less wiggle), damping (higher = smoother), gravity, mass, stretch. The
wiggly bone needs a non-wiggly parent. "Bake Wiggle" converts the secondary
motion to keyframes for export to a game engine. Licence GPL-3.0; on
Blender Extensions, refactored for Blender 5.0+. Our toolchain already
verified Wiggle Bones present in Blender 5.2 user add-ons.
**How XPBD works (measured, the paper):** Position-Based Dynamics with
per-constraint compliance — stiffness no longer depends on iteration count
or timestep, so soft bodies with very different stiffnesses (nearly rigid
next to very soft) behave in one scene. Fixed substeps, dt clamped.
**What exists already (REUSED):** `~/workspace/gameplay-build/stage/physics-profiles.json`
— live Verlet jiggle defaults (damping 1.4, gravity −9.8, stiffness 60),
runtime XPBD softbody [12, 0.12, 0.8], poke dent ramp 0.12–0.18 s, press
0.5 s, settle 0.8–1.2 s, per-area dent/fluid/pressure values (belly dent
4–6 cm, breast squash 3–4 cm — PROPOSED, not baked); `~/workspace/deformation-work/`
— the pinned Blender 5.2 pipeline (hand/prop = Collision, body area
duplicated as sim mesh = Cloth, original = Surface Deform target, falloff
4.0, strength 1.0, then Bind) with the Kiriko belly-poke build + video.
**What we wired:** nothing new in physics — the stage map only sets a
jiggle *level* (normal / raised / max) per stage, and the runtime values
stay the reused ones. Wiggle bakes per character remain owed (Adri walk v2
and Jessy walk v2 both still need a Wiggle bake + saved full blend).

## 2. Top-10 tools / patterns for THIS system

| # | Tool / pattern | What it does here | Licence | Cost |
|---|---|---|---|---|
| 1 | Rokoko Studio Live for Blender (retargeting) | Source→target bone-list retarget, Auto Scale, bake | Open source (GitHub); retargeting free, no premium account | Free |
| 2 | Quaternius Universal Animation Library (UAL) | CC0 idle/walk source clips (UAL Idle_Loop is our base idle) | CC0 | Free |
| 3 | Mixamo (Adobe) | Free mocap clip library + auto-rig; source clips only, retargeted in Blender | Free with Adobe ID (clips free to use) | Free |
| 4 | CMU Graphics Lab Motion Capture Database (e.g. 137_38 "Sexy Lady Walk") | Walk source already used for Adri/Jessy walk v2 | Free for all uses; may not resell clips | Free |
| 5 | Blender Rigify (bundled) | Standard rigs the retargeter targets (Kiriko Genesis/Rigify, Jessy Rigify) | GPL (bundled with Blender) | Free |
| 6 | Wiggle Bones (Blender Extensions, GPL-3.0) | Spring jiggle bake for breasts/belly/hair/cloth chains | GPL-3.0 | Free |
| 7 | XPBD (Macklin/Müller/Chentanez 2016, NVIDIA paper) | Runtime soft-body model (compliance per constraint) | Paper (implement in own code) | Free |
| 8 | MediaPipe Face Landmarker (478-mesh) + ARKit 52 | Face tracking source for expressions; our library's CSVs already use it | Apache-2.0 | Free |
| 9 | Auto-Rig Pro Remap (Blender Market, ~$40 one-time) | Visual bone-map retargeting, higher quality than Rokoko on hard skeletons | Paid — NOT bought; listed for completeness, never purchased without Jay | $40 (not bought) |
| 10 | Three.js `AnimationMixer` + `GLTFLoader` (MIT) | Runtime clip playback, crossfade (0.25 s per retarget plan), morph-target driving in the PWA | MIT | Free |

Nothing paid; item 9 is the only paid entry and is explicitly NOT bought.
