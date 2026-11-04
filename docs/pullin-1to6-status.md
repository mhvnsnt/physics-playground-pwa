# Pull-in items 1–6 — status, 2026-11-02

Source: docs/physics-sandbox-kinetic-pullin.md in mhvnsnt/physics-playground-pwa,
commit 074a91e. NOT pushed to GitHub by this task — landing list is at the
bottom, for the main agent with its own approvals.

Definition used here, strictly: DONE* = working code/doc delivered in
~/workspace/pullin-1to6/ AND passing a real test run in this task (Node,
or Blender headless where stated). DONE* does NOT mean merged into the
repo's served lab, phone-tested, or tested on a real downloaded model —
those three integration steps are listed separately for every item, and
until they happen the item is NOT "wired 100%" end-to-end. No item below
is presented as fully wired end-to-end.

## 1. Phone touch layer — DONE* (code + Node test), integration NOT DONE

Evidence: [lab-touch.js](sandbox://workspace/pullin-1to6/lab-touch.js),
[lab-touch.test.js](sandbox://workspace/pullin-1to6/lab-touch.test.js).
Test run, Node: ALL lab-touch tests passed — single tap fires after the
320 ms double-tap window, double-tap cancels the pending single tap,
press-hold fires at 500 ms, press cancelled by movement, pinch scale
1.50, swipe left fires, jiggle handler maps tap -> poke and claims
single-pointer only. Two real bugs were found and fixed by the tests
(press-release firing on a quick tap; -0 impulse value).
Adaptation, not a copy: ragdoll-wrestler app.js 308-493 semantics
(320 ms manual double-tap, pinch + separate 2-finger pan, 120 ms
pointer trail, press released on pointerup/cancel) re-implemented in
vanilla Pointer Events, no Hammer.js dependency.
OrbitControls split, per lab/lab.js claim model: OrbitControls keeps
1-finger rotate, pinch dolly, 2-finger pan; this module claims only
tap / double-tap / press / swipe for the jiggle lab first.
NOT DONE: merged into repo lab/lab.js, tested on a real phone, tested
against a real jiggle chain in the Three.js lab. The gesture demo
(lab/gesture-vr-demo.html, already landed) uses the same names and
thresholds on a canvas stand-in, which is NOT this integration.

## 2. Funnel/rod extension — DONE* (phone panel + physics test), rendered scene NOT DONE

Evidence: [funnel-rod-sim.js](sandbox://workspace/pullin-1to6/funnel-rod-sim.js),
[funnel-rod-sim.test.js](sandbox://workspace/pullin-1to6/funnel-rod-sim.test.js).
No re-port: funnel/rod is already in the repo at lab/lab-funnel.js
(SoftFunnel + HardCylinder rod, gravity fall + floor bounce -0.4,
friction 0.8, aperture ring dilating with contact, spawn/gravity/
rod-radius/rod-softness controls already in buildControls). This item
adds a phone-first panel calling those EXISTING functions, plus an
aperture readout the stock panel does not show as a number.
Test run, Node: rod falls, bounces 3 times, settles at y=0.350
(radius); zero gravity leaves the rod in place; funnel vertex returns
1.0 -> 0.677 over 100 s at repo defaults.
REAL FINDING: the repo funnel spring is very slow / heavily damped
(stiffness 0.15, damping 0.85 per step) — a full return takes well over
100 s. The phone UI should surface a stiffness control (it does) and
the user should expect slow funnel recovery at the default, not a
snappy spring.
NOT DONE: rendered Three.js funnel lab run on a phone (no browser
binary on this Linux VM), rod + funnel verified moving in the rendered
lab UI. The Node sim verifies the physics math, not the rendered scene.

## 3. Ragdoll helpers — DONE* (code + Node test on procedural ragdoll), real-model test NOT DONE

Evidence: [lab-ragdoll-helpers.js](sandbox://workspace/pullin-1to6/lab-ragdoll-helpers.js),
[lab-ragdoll-helpers.test.js](sandbox://workspace/pullin-1to6/lab-ragdoll-helpers.test.js).
Re-implemented from M-Hero-Simulator concepts only (BalancePolish.ts,
FootPlantIK.ts) — no M-Hero code copied verbatim, no patch scripts,
no game.ts, no Rapier world assumed. Dual adapter: Rapier-style bodies
(applyImpulse/linvel) OR verlet point masses (the form
lab-ragdoll.js already uses).
Test run, Node: COM drift 0.5 triggers stagger with pelvis impulse
(-40, 20, 0) and torque (0, 0, -20); grounded fighter does not stagger;
drift under 0.3 does not stagger; slow foot slide gripped (-0.4 at
friction 0.8), fast slide (2.0) left alone over the grip limit.
NOT DONE: tested on a real model. The test ragdoll is procedural
point masses. Note from the parent's stub audit (2026-11-02): the
Western Heart six GLBs ARE in the repo under examples/ — that corrects
an earlier "not retrieved" claim, but those GLBs were NOT loaded or
tested in this task, so no real-model ragdoll claim is made here.
The repo's lab-ragdoll.js already collapses Scarlett/Madelyn themselves
per its header; these helpers are an addition to that lab, not a
replacement for it.

## 4. Retarget map — DONE (data + resolver test)

Evidence: [wh-canonical-map.json](sandbox://workspace/pullin-1to6/wh-canonical-map.json),
[wh-canonical-map.test.js](sandbox://workspace/pullin-1to6/wh-canonical-map.test.js).
Data only, from western-heart lab/skeleton/canonical_skeleton.json
(WH-Canonical-22, 22 bones) + lab/skeleton/retarget_maps.json
(mixamo49, rigify13, tekken3_rigid27). No Godot code copied.
Test run, Node: Mixamo49 resolves all 15 rig-check bones,
mixamorig:Spine2 -> Chest; Rigify13 resolves 13 bones with the 4
missing bones (LeftForeArm, LeftHand, RightForeArm, RightHand)
explicitly flagged, not silently dropped; all 21 Physique Lab
universal jobs map to WH-Canonical-22 bones.
NOT DONE: applied to a real model file in the repo. Data verified,
application waits on a loaded model.

## 5. Blender lane — PARTIAL (recipe run, values verified; simulation NOT verified)

Evidence: [blender-wiggle2-run.md](sandbox://workspace/pullin-1to6/blender-wiggle2-run.md).
Blender used: ~/workspace/blender/blender-5.2.0-linux-x64/blender,
Blender 5.2.0 LTS, headless. Recipe:
blend-physics-playground scripts/setup_jiggle_bones.py.
Run result: test armature tail_01..tail_05, SETUP_OK, values read back
800.0/3.00, 677.9/2.35, 499.5/1.70, 290.9/1.05, 60.0/0.40 — the exact
800 -> 60 stiffness and 3.0 -> 0.4 damping ramp.
NOT DONE: Wiggle 2 simulation motion (timeline scrub / baked keyframes
/ tip swing) — the addon (bl_info: Blender 4.0) printed KeyError traces
for wiggle_gravity / wiggle_chain on enable in 5.2, so set values do
NOT prove the simulation runs in 5.2. Gravity Collider: documented
step only, NOT run in this task. No real model: test armature only.
Next step: scrub/bake one chain in Blender 5.2, and if the tip does not
swing, fall back to Blender 4.x for the Wiggle 2 step.

## 6. Unreal lane — DONE (reference doc, by design REFERENCE ONLY)

Evidence: [unreal-retarget-reference.md](sandbox://workspace/pullin-1to6/unreal-retarget-reference.md).
NightSkyEngine / Lyra ONLY as retarget + framework references.
Manny/Quinn bone table (21 jobs, from the universal skeleton map),
IK Rig + IK Retargeter per source rig type, extra chains (tail, ears,
hair, breast, butt, thigh, belly) explicitly NOT Manny/Quinn bones,
GGPO/framework patterns from NightSkyEngine, Lyra starter-project
pattern, SchwarzerblitzEngine STUDY ONLY.
NOT DONE, by design: no engine code pulled in, no .uproject created,
no Unreal Editor run, no Aura AI work. Aura is Windows/macOS only;
Unreal source is mhvnsnt/UnrealEngine (existing fork, release branch).

## Landing list for the main agent (do NOT push from this task)

Repo: mhvnsnt/physics-playground-pwa. All are NEW files, none overwrite
a served lab file. Do NOT bump sw.js, do NOT put these in lab/ or
content/ as served code until the integration steps above are done
(phone test, real-model test, repo lab merge).

- ~/workspace/pullin-1to6/lab-touch.js -> local/pullin/lab-touch.js
- ~/workspace/pullin-1to6/lab-touch.test.js -> local/pullin/lab-touch.test.js
- ~/workspace/pullin-1to6/funnel-rod-sim.js -> local/pullin/funnel-rod-sim.js
- ~/workspace/pullin-1to6/funnel-rod-sim.test.js -> local/pullin/funnel-rod-sim.test.js
- ~/workspace/pullin-1to6/lab-ragdoll-helpers.js -> local/pullin/lab-ragdoll-helpers.js
- ~/workspace/pullin-1to6/lab-ragdoll-helpers.test.js -> local/pullin/lab-ragdoll-helpers.test.js
- ~/workspace/pullin-1to6/wh-canonical-map.json -> local/pullin/wh-canonical-map.json
- ~/workspace/pullin-1to6/wh-canonical-map.test.js -> local/pullin/wh-canonical-map.test.js
- ~/workspace/pullin-1to6/blender-wiggle2-run.md -> docs/pullin-blender-wiggle2-run.md
- ~/workspace/pullin-1to6/unreal-retarget-reference.md -> docs/pullin-unreal-retarget-reference.md
- ~/workspace/pullin-1to6-status.md -> docs/pullin-1to6-status.md

Explicitly NOT landed / NOT copied: any file from /tmp/pullin clones,
any .fbx/.glb/.blend model file, any Godot file, any Unreal engine
file, any M-Hero patch script, any Quaternius body, any video, cookie,
or key. The Wiggle 2 addon file itself is NOT landed (it lives in
blend-physics-playground already); only the run report is landed.
