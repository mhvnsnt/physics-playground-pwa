# 10 tools to pull in and wire up — free first, plain words

Research only. Nothing was bought, nothing was installed, no paid code
was copied. Order to wire them in: rig in Blender → bake the bounce in
Blender → export the model → check and shrink it for the phone → test
on a real phone → share the same motion with Unreal.

## 1. Rigify — Blender's built-in rig maker — FREE
What it is: place a simple stick-figure template on a character, press
Generate, and Blender builds the full control rig (arms, legs, spine,
hands, IK/FK controls).
Why it helps here: most of Jay's models already arrive Rigify-based, and
it is the common rig language for the 21-job bone map. Once generated,
the rig keeps working without Rigify, so the exported model stays clean
for the phone app and for Unreal.
First step: in Blender 5.2, turn Rigify on, add a Human meta-rig, move
its bones to match the body, press Generate Rig, then weight-paint only
the `DEF-` bones.
Check first: Rigify shipping inside Blender 5.2 itself was NOT VERIFIED
from a 5.2-specific page — confirm it appears in 5.2 before relying on it.
Source: https://docs.blender.org/manual/en/2.81/addons/rigging/rigify.html

## 2. Wiggle 2 — Blender bounce/spring-bone add-on — FREE
What it is: makes chosen bones wobble like springs. Set stiffness,
damping, mass and gravity per chain, play it, and it adds the secondary
bounce. It can bake that bounce into real keyframes.
Why it helps here: this is the Blender-side prototype for the breast,
butt, thigh, belly, hair and tail bounce chains. Bake to keyframes
before export, so the phone app does not need the add-on at all — the
model just plays the baked motion, and Rapier (tool 9) handles touch on top.
First step: install the single `wiggle_2.py` file, enable Wiggle on the
armature, tune ONE test chain only (one tail or hair chain), bake to
keyframes on a copy of the file — never over a master file.
Check first: Blender 5.2 compatibility is NOT VERIFIED (sources confirm
Blender 3.0+, and a community fork for 4.2). Test on a copy first.
Sources: https://github.com/shteeve3d/blender-wiggle-2/releases

## 3. Diffeomorphic DAZ Importer (+ MHX Runtime + retargeter) — FREE
What it is: brings Daz Genesis characters (Genesis 8/8.1/9) into Blender
properly — body shapes, morphs, skin weights and rigs — instead of a
flat export that loses the shape controls. Its retargeter also moves
motion onto those rigs, and it can convert to Rigify.
Why it helps here: the Diffeomorphic-based models in the stack come
through this path, and it feeds Rigify and the 21-job bone map.
First step: install the importer, point it at the Daz library, Easy
Import one Genesis test figure, convert to Rigify, export a small model
to prove morphs + rig survive before touching a hero model.
Check first: a stable released 5.2 build is NOT VERIFIED (version 5.1.0
covers Blender 3.0–5.1; a 5.2 API-change fix was merged in July 2026).
Use the development build for 5.2 and test on one figure first.
Source: https://diffeomorphic.blogspot.com/2024/08/blender-extensions-and-gpl.html

## 4. glTF-Transform — the careful model shrink-and-fix tool — FREE (MIT)
What it is: a command-line toolkit that cleans up a model file — removes
duplicates and unused data, resizes textures, and squeezes the mesh with
Draco or Meshopt compression — without changing how it looks.
Why it helps here: Blender exports are phone-hostile (big textures,
uncompressed geometry). This is the scriptable step between Blender and
the phone app. Prefer Meshopt: it compresses geometry, morphs and
animation together; Draco is geometry-only and better for static props.
Keep the master file untouched; only ship the transformed copy.
First step: `gltf-transform optimize input.glb output.glb
--texture-compress webp` on a copy, then load the output in the app and
check bones, morphs and animations still play.
Catch: if you use Meshopt output, the app must call
`GLTFLoader.setMeshoptDecoder` before loading; Draco output needs
`DRACOLoader`. Shipping a compressed file without its decoder fails silently.
Source: https://github.com/donmccurdy/glTF-Transform

## 5. Khronos glTF Validator — "is this model file actually legal?" — FREE
What it is: the official checker from the people who define the glTF
format. Hand it a model file and it reports errors, warnings and file
stats (sizes, draw calls, texture issues) as a report.
Why it helps here: it catches exports that look fine in Blender but
break in the phone app or Unreal — bad data, broken references, wrong
textures. Run it after every Blender export and after every compression
step, so a bad file never reaches the phone.
First step: run it on one current app model, fix every error (warnings
can wait), and only then run tools 4 and 6 on it.
Catch: it checks the file format, not whether the rig looks right — a
file can pass and still have a broken bone map. Always pair it with a
visual play test.
Source: https://github.com/emackey/glTF-Validator

## 6. gltfpack (meshoptimizer) — the one-shot phone squeezer — FREE (MIT)
What it is: a small, fast program that makes a model file much smaller
and faster to load in one pass — simplifies meshes, squeezes geometry,
reorders data for the graphics chip, resamples animations, and can
squash textures into KTX2.
Why it helps here: this is the phone-size finisher, especially for the
heavy hero models. Its `-si` flag makes a lower-triangle phone version
(for example `-si 0.5` for about half the triangles) and `-tc` handles
KTX2 textures. Keep node names (`-kn`) so the 21-job bone map still matches.
First step: on a COPY of a validated model, run
`gltfpack -i input.glb -o phone.glb -cc -tc -kn`, then load `phone.glb`
in the app and compare it side-by-side with the master.
Catch: never run both simplifiers — pick gltfpack OR glTF-Transform's
simplify for a given file, never both in a row, and never mix gltfpack
Meshopt output with glTF-Transform Draco. Do not simplify a rigged hero
mesh blindly: it can damage skin weights, so test the phone version in
a pose, not just in T-pose.
Source: https://npm.io/package/gltfpack

## 7. Mixamo — free animation library + auto-rigger — FREE (needs a free Adobe ID)
What it is: Adobe's website where you upload a humanoid character, it
builds a skeleton for it automatically, and you download ready-made
motion-captured walks, runs, dances and idles to play on it.
Why it helps here: this is the fastest source of real animations for
physics/interaction testing — far faster than hand-animating. Download
as FBX, retarget in Blender or Unreal onto the 21-job bone map, then
bake/export to the phone app.
First step: upload one already-rigged test character in T-pose, download
one walk and one idle as FBX, and retarget both onto the bone map
before pulling the full batch.
Catch: bipedal humanoids only — tails, quadruped/anthro bodies and
extreme proportions will rig badly or not at all, so anthro models still
need manual rig work. Web app only, no bulk download tool, so pulls are
manual. Sign-in is Mixamo's own normal free Adobe ID sign-in, not a bypass.
Free/royalty-free wording was verified via secondary sources quoting
Adobe's FAQ, not from Adobe's own page in this check.

## 8. Unreal IK Rig + IK Retargeter (built into Unreal Engine 5.8) — FREE with Unreal
What it is: Unreal's built-in way to share one animation between
different-shaped characters. Build a small "IK Rig" for each skeleton
(marking spine, arms, legs, hands), then an "IK Retargeter" maps motion
from a source character onto yours, keeping feet and hands planted.
Why it helps here: this is how the same clips end up on Lyra's
Manny/Quinn AND on Jay's custom models in Unreal 5.8 without
re-animating everything per character. Set the IK Rig up once per
skeleton; retargeting after that is cheap.
First step: in the Lyra project, create an IK Rig for the source and one
for the target model, set pelvis as retarget root, create Spine/Arm/Leg
chains, add a Full Body IK solver, create the IK Retargeter pairing them,
and export one retargeted walk to prove the chain mapping before
batching clips.
Catch: Unreal 5.8-specific behaviour is NOT VERIFIED from an Epic 5.8
doc page in this check, and the Linux VM has no graphics chip — treat
Unreal retargeting as a desktop/Windows-or-GPU-machine step, not a VM step.
For this private, non-selling project, Unreal itself costs $0 under
Epic's terms as summarised in its FAQ (royalty only above $1M lifetime
gross revenue per product) — re-read the terms before any future public release.

## 9. Rapier (JavaScript, @dimforge/rapier3d) — the phone physics engine — FREE (Apache-2.0)
What it is: a fast, modern physics engine that runs in the browser
inside the phone app. It handles rigid bodies, colliders, joints and
springs in real time.
Why it helps here: this is the runtime solver for the phone lab — tap
forces, collision, and joint/spring behaviour that makes the bounce
chains react to touch instead of only playing baked animation. It pairs
with baked Wiggle motion (tool 2): baked motion for the look, Rapier
joints/colliders for live touch response.
First step: add `@dimforge/rapier3d-compat` to the app (the `-compat`
build inlines the WebAssembly so it works without a separate file fetch),
create one Rapier world with a ground collider and one capsule collider
following a single bounce bone, and prove a tap impulse moves it before
wiring all 21 jobs.
Honest limit: Rapier is a rigid-body + joints engine, not a true
soft-body/cloth solver. Soft, squishy body behaviour still needs to be
faked on top of it (spring joints, Verlet chains, or morph blending
driven by Rapier). Do not promise "XPBD softbody" from Rapier alone.
Source: https://rapier.rs/docs/

## 10. scrcpy (+ ADB) — see and drive the real phone from the Linux VM — FREE
What it is: a free program that mirrors an Android phone's screen onto
the computer and lets you click, tap and type into the phone from the
computer's mouse and keyboard, over USB or Wi-Fi. No root and no app
install on the phone are needed.
Why it helps here: Jay's lab is a phone app, and the VM has no graphics
chip — scrcpy is how you actually test tap/rotate/orbit touch, frame
rate and bounce feel on a real phone while watching from the VM screen.
It also records the screen, so a touch test can be captured as the
visual proof Jay asks for.
First step: on the phone, enable Developer Options → USB debugging,
connect by USB, run `adb devices` to accept the trust prompt, then run
`scrcpy` and open the Physique Lab app in the phone's browser to test
tap and rotate live.
Catch: scrcpy mirrors and controls — it does not measure frame rate or
graphics load by itself. Pair it with Chrome remote debugging
(USB + `chrome://inspect`) for frame-rate and memory numbers on the same
phone session. Its licence itself is NOT VERIFIED from the upstream repo
in this check — check the repo LICENSE file before redistributing it.

## Deliberately NOT recommended
- Auto-Rig Pro, Better FBX, Cascadeur Pro and similar paid tools: useful,
  but paid — they break the free-first rule, so they are left out until
  Jay explicitly approves a purchase.
- Any "free download" site for paid models/tools: excluded; every tool
  above is the author's own free/open release or a built-in feature.
- A second softbody engine as a separate solver: Rapier plus baked
  Wiggle plus custom spring chains covers the phone path; adding a
  second solver now would split the 21-job bone map instead of finishing it.
