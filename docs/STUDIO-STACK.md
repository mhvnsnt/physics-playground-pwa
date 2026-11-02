# Studio Stack — industry pull-ins for the posing / morphing / interaction sandbox

The Lab is a simulation-style character viewer + interaction sandbox
(posing, morphing, secondary physics, timeline). This doc accounts for the
10 industry-standard systems pulled in for that job: what each is, its
license/status, and whether it is **wired now** in the PWA or a
**documented path** (and why). Nothing below is silently dropped — every
item is one or the other.

| # | System | License / status | State |
|---|--------|------------------|-------|
| 1 | VRM humanoid / expression / spring-bone standard | VRM spec royalty-free (VRM Consortium); UniVRM + @pixiv/three-vrm MIT | **Wired as data/spec** — see below |
| 2 | FABRIK IK + IK/FK blend + AutoPhysics COM (Cascadeur-style) | FABRIK: Aristidou et al., published algorithm; Cascadeur itself commercial/closed | **Wired (pattern)** |
| 3 | Theatre.js studio timeline UX | Apache-2.0 | **Pattern adopted** (Timeline-lite) |
| 4 | MediaPipe Pose / BlazePose mocap input | Apache-2.0 | Documented path |
| 5 | BVH mocap + retargeting (CMU Mocap DB) | CMU database: free for all uses per CMU terms | Documented path (map wired) |
| 6 | Spring Bone secondary physics (VRM spring bone) | Part of the VRM spec (royalty-free) | **Aligned** with Jiggle lab |
| 7 | Daz Studio / Poser morph-dial system | Commercial products; the *dial UX pattern* is generic | **Wired (pattern)** — Morph Studio |
| 8 | Virt-A-Mate interaction design | Closed source, commercial | Systems study only — open equivalents wired |
| 9 | lil-gui / Tweakpane inspector pattern | lil-gui MIT; Tweakpane MIT | **Pattern adopted** (Lab.ui) |
| 10 | MMD VMD pose/dance files | VMD format from the MikuMikuDance ecosystem (freeware, community spec) | Documented path (map wired) |

## 1. VRM standard as data — `lab/core/humanoid.js` (wired)
@pixiv/three-vrm is ESM; this PWA is UMD vanilla with no build step, so the
library is not vendored. What *is* wired is the standard itself: the full
VRM humanoid bone set (hips…upperChest, eyes, jaw, all finger bones) as
canonical names, an expression-preset table in the VRM shape
(happy/angry/sad/relaxed/blink + aa/ih/ou/ee/oh visemes, stored as ARKit
channel weights so the Face lab speaks the same language), and a resolver
that maps MPFB-template, Rigify/BlenRig (DEF-), Mixamo and VRM (J_Bip_)
bone names onto the canonical set. Spine/chest/upperChest are assigned by
chain depth; deform bones outrank control bones (ORG-/MCH-/c_/tweak/_ik).
The VRM Add-on for Blender is already vendored in the sibling
blend-physics-playground repo, so models can be authored to the same map.
Consumers today: Rig lab (Mirror Pose, chain building), Morph Studio
(bone-scale fallback), Timeline ghost. If the PWA ever gains a build step,
@pixiv/three-vrm drops in behind this same canonical table.

## 2. FABRIK + AutoPhysics COM (wired)
`lab/core/rig.js` `fabrik()` implements Forward And Backward Reaching IK
with a pole pass (elbow/knee keeps its rest bend direction). The Rig lab
uses it for hand/foot handle dragging on both arm and leg chains, with a
per-chain IK/FK toggle (FK = rotation sliders from rest — the Cascadeur
IK/FK blend idea, discrete per chain rather than a blend weight) and
elbow/knee pinning. Pin limit, honestly: a pinned joint holds its *rest*
position and only the segment beyond it follows the handle; pinning a
joint anywhere in space needs the chain solved around a fixed interior
point, which the two-bone solver doesn't do.
The View pack's COM marker is the Cascadeur AutoPhysics takeaway: COM
approximated as the mean of bone world positions, drawn as a ground disc +
plumb line, green while inside the feet support box (±5 cm tolerance),
red outside it. It is an approximation — real COM needs per-segment mass
distribution the GLBs don't carry.

## 3. Theatre.js pattern (adopted)
Theatre.js (Apache-2.0) is the reference for studio timeline UX: scrub a
playhead, capture state as keys, play back interpolated. Timeline-lite in
the Rig lab adopts exactly that shape at PWA scale: Capture Key stores the
full bone-quaternion pose at the playhead on a looping timeline (default
4 s), Play slerps quaternions between keys (wrapping last→first), Delete
last key, and a Ghost toggle renders the previous key's skeleton as an
onion-skin line snapshot. Poses (not object properties) are the animated
"sheet" here, which is the part of Theatre's model this sandbox needs.

## 4. MediaPipe Pose / BlazePose (documented path)
Apache-2.0, runs in-browser via WASM/TFJS. Wiring sketch when taken up:
camera getUserMedia → BlazePose 33 landmarks → landmark triplet
(hip/knee/ankle, shoulder/elbow/wrist) → chain target points for the Rig
lab's existing FABRIK drag solver (`lab._test.dragTo` is the same entry
the pointer uses). Blockers that keep it a path, not a toggle: camera
permission UX on the owner's phone, a landmarks→world-space calibration
step, and ~2 MB of model/WASM assets in the offline cache budget. The
humanoid map (item 1) is the retarget target, so no solver work is needed
when this lands.

## 5. BVH mocap + retargeting (documented path, map wired)
The CMU Motion Capture Database BVH files are free for all uses. The
PWA's Moveset lab already plays animation data; a BVH importer would
parse HIERARCHY/MOTION, build the same canonical humanoid map via
`HumanoidCore.classifyCanonical` on BVH joint names (Hips, LeftUpLeg,
LeftArm… map cleanly), and retarget by driving Rig chains or baking to
clips. three r147 ships a BVHLoader in examples — the vendored three
build here doesn't include it, so the loader is the missing piece, not
the mapping.

## 6. Spring Bone alignment (aligned)
VRM spring bones define secondary motion by per-chain stiffness / drag /
gravity parameters. The Jiggle lab already implements spring-damper bone
chains with stiffness/damping/gravity sliders; its parameter names are
kept aligned with the VRM spring-bone vocabulary so a VRM-authored
model's spring settings translate 1:1 by name. Full VRM spring-bone
*file* import waits on item 1's loader path.

## 7. Morph dial system (wired) — Morph Studio
Daz Studio / Poser established the grouped morph-dial UX; Morph Studio
wires that pattern openly: every morph target becomes a dial grouped by
region (face/chest/hips/waist/arms/legs/body/other), with search, star
favorites pinned to the top (persisted), per-group Reset and
Randomize-within-limits, and an overdrive range of −0.5…1.5 (values past
1 extrapolate the delta, the standard Daz behavior). Explicit/anatomical
morphs are never exposed (same FaceCore filter as the Face lab). Shipped
GLBs carry no morph targets (stripped for size — meshopt re-exports keep
them), so the Studio degrades honestly: chest/hips/waist drive bone-scale
equivalents through the humanoid map, and the hint says full morphs need
a morph-bearing re-export.

## 8. Virt-A-Mate (systems study only)
VaM is closed-source and cannot be pulled in; what transfers is its
interaction design, studied at the systems level: per-part physics
toggles, direct control-point manipulation of bodies, and simple/pro
control modes. The open equivalents already in this PWA cover those
systems: per-chain IK/FK + pins and handle dragging (control points),
Jiggle/XPBD/Ragdoll labs (per-system physics toggles), and the Lab
picker's one-lab-one-job layout (simple mode) vs the View pack + Studio
labs (pro mode). No VaM code, assets or formats are used.

## 9. Inspector pattern (adopted)
lil-gui / Tweakpane (both MIT) set the standard for compact property
inspectors: labeled sliders with live value readouts, folders, and
toggles. The PWA's `Lab.ui` (slider/button/row/chip/note) is that pattern
in the app's own vanilla kit — chosen over vendoring lil-gui because
Lab.ui is already touch-sized (48 px targets) and themed with the app;
the pattern credit is recorded here. Every Studio control (View pack,
Morph Studio, Rig chains, Timeline) is built from Lab.ui.

## 10. MMD VMD files (documented path, map wired)
VMD (Vocaloid Motion Data) is the MikuMikuDance pose/dance format —
bone-name keyframes (MMD Japanese bone names) + morph keyframes. A VMD
player would map MMD bone names → canonical humanoid (the map in item 1
plus an MMD name table: センター→hips, 上半身→spine, 頭→head, 左腕→
leftUpperArm, …), then feed poses into the Timeline (item 3) and morphs
into Morph Studio. The timeline + pose-key infrastructure it needs is
now wired; the VMD binary parser and MMD name table are the remaining
work, so this stays a documented path rather than a fake import button.
