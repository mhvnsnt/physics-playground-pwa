# MAKE-OWN GUIDE — beginner level, in plain words
Private use only. Adult characters only. No files in a public repo.
This guide is for ORIGINAL characters and generic body-type practice.
A real-person character is a private client project only, with that person's documented approval for that specific use — this guide does not assume approval, and no named real person's likeness is built here.

## Before you start — what is actually true on this machine
- Blender is NOT installed on this VM (checked 2026-11-02: `blender: command not found`). So every Blender step below is a real step to do once Blender is installed — it has NOT been run or tested here yet. Do not call it done until you run it in Blender and see the character move.
- What IS here, verified: MPFB system assets zip (268 MB), Blender Studio Human Base Meshes zip (49 MB), GoldenThumbs feminine base .blend (596 KB), all in `local-models/primaries/`, not in a public repo.
- Tripo 3D is a sketch tool, not a finished character tool. Use it to get a shape idea fast, then rebuild that shape on a clean base below. Tripo on its own does not reliably give a production rig, clean joint weights, a talking face, or a light phone version.
- One shared rule for every character, bought or made: one bone map, one set of named physics chains, one profile file with the same numbers in Blender, Unreal, and the web lab. If you change the bone names, the animations and the physics break — fix the map, do not make a second different rig.

## Step 1 — Pick a free base (do not start from a blank screen)
Pick ONE, in this order for a beginner:
1. MPFB (MakeHuman for Blender) — best first pick. Free, CC0 core mesh. It has sliders for the whole body, a fixed mesh layout so shape changes do not break the UVs or weights, and rig choices including a Rigify-style rig.
2. Blender Studio Human Base Meshes — free, CC0, female meshes included. No rig, so you add Rigify in Step 4.
3. GoldenThumbs feminine base — free, CC0, curvy, headless. Good for practising body shape, but you must add a head and a rig.
4. Daz Genesis 8/9 via Diffeomorphic — only if the Daz base is already owned legally. Import the morphs BEFORE you add Rigify, or the morphs will not line up. Daz content licensing for game/interactive use is messy — check it per product, and do not commit Daz model files to a public repo.
5. A Tripo mesh — import it only as a shape reference to copy with sliders on one of the bases above, not as the final rigged character.

## Step 2 — Shape the body with sliders, not by pulling random points
Work in this order, one slider at a time, and write each value down:
- Overall: height, weight, muscle, proportions.
- Then: shoulder width, waist width, hip width, chest size, belly depth, thigh width, upper-arm width, leg length, neck length.
- After every change, look from the FRONT and from the SIDE. A shape that looks right from the front can clip or look wrong from the side.
- Never change the number of mesh points in the middle of shaping. If you do, shape keys, weights, and textures break.

Body types are slider combinations, not different meshes. These are YOUR OWN project preset names, not creator labels, unless a bought model's page uses the same words:
- Slim-thick (your preset name): smaller waist, wider hips and thighs, moderate overall weight.
- Exaggerated thick (your preset name): push hip, thigh, and chest sliders further, then run the clipping test in Step 6 at each step — if parts pass through each other, back that slider off.
- BBW / plus-size (your preset name, unless a page says it): wider waist, wider belly, wider arms and thighs, higher overall weight.
- Thick in all the right places (your preset name): wider hips and thighs with a smaller waist, moderate belly.
Save each combination as a named preset file with its slider numbers, so you can rebuild the exact same body later. That preset list is how "different body types" becomes repeatable instead of guesswork.

## Step 3 — Shape the face the same way
Face sliders, one at a time: face width, jaw width, cheek fullness, nose width and length, eye size and spacing, brow height, lip fullness, chin shape.
Keep the face on the SAME mesh as the body, so head and body move together.
For talking and expression, add face shape keys using the ARKit 52 slider set (brow, eye, cheek, jaw, mouth, nose, tongue sliders). MPFB's expression tool is built around ARKit face units. Test each face slider at 0, 0.5, and 1.0, and test the exaggerated range (past 1.0) only on sculpted keys, with a clipping test — never multiply every slider past 1.0 blindly, or lips pass through teeth and eyelids pass through eyeballs.

## Step 4 — Add the rig (the bones)
Use Rigify, which is built into Blender:
1. Put the character in a T-pose or A-pose, feet on the ground, facing the same way every time.
2. Place the Rigify bones inside the body: hips, spine, chest, neck, head, shoulders, upper arms, lower arms, hands, upper legs, lower legs, feet, toes.
3. Generate the control rig, then paint the weights: each point on the skin follows the nearest bone or bones, with a smooth blend at shoulders, hips, elbows, and knees.
4. Test: bend every joint to its limit and look for pinching or collapsing. Fix the weights — do not just add more bones.
5. Write down the bone map for this character: your bone name = standard job (hips, spine, chest, and so on, as in the project's universal skeleton file). Every animation and every physics chain uses that map.

## Step 5 — Add physics, one chain at a time, never stacked
Chains, named exactly the same on every character: chest, hip, thigh, belly, hair, tail/ears if the character has them.
For each chain, write into the shared profile: stiffness, damping, mass, and stretch limit. Change ONE chain, test it with a walk, measure how fast it settles, then add the next chain.
- In Blender for preview: Wiggle 2 / Bone Physics, or a MustardUI jiggle cage — pick ONE jiggle system per chain, never two at once.
- In Unreal: one spring/softbody system per chain, using the same profile numbers.
- In the web lab: the same profile numbers again.
- Collision is ALWAYS simple shapes: capsules and spheres placed on bones, for body parts AND for props. Never use the pretty render mesh for collision — that is slow, and it clips.
- Soft body rule: the soft shape is a simple low-point cage under the skin that keeps its volume (squash and come back), and the pretty skin follows the cage. That is what makes squash look real instead of flat.

## Step 6 — Make the lighter phone version
1. Copy the finished character. Do NOT rebuild it.
2. Shrink it to the phone budget: hero character 50,000 triangles or less, 1K textures (512–1K for small parts), fewer texture files where possible.
3. Keep the SAME skeleton and the SAME bone names, and the same shape-key names where possible.
4. Test the phone version with the same animation. If it breaks, the bone map changed — fix that, do not make a second different rig.

## Step 7 — Export twice, from the same Blender file
- FBX for Unreal: skeleton, baked keyframes (animation frozen into the file, not live jiggle), 1K textures.
- GLB for the web/phone lab: same skeleton, same bone map, Meshopt compression if already used — do not add a second compressor.
- In Unreal, run the IK Retargeter to the Manny/Quinn mannequin skeleton ONCE per source rig type, then reuse that retargeter for every character and animation on that rig type.

## Step 8 — Test before calling it done
Walk, jump, bounce, dance. Measure, do not guess: bounce speed, settle time, squash and volume return, no clipping through the body, face sliders hitting their targets. Save the profile with the character. A still picture is NOT a pass.

## Simple prop version — the same idea, smaller
A hand-held prop that does not bend:
1. Start from basic shapes in Blender: cylinder for a handle, sphere for a round end, torus (a doughnut shape) for a ring. Scale, do not sculpt freehand at first.
2. Round the edges with a bevel (a small angled cut that softens a hard edge), then smooth the shading so it does not look blocky.
3. If the prop needs to bend (a flexible shape), give it a simple bone chain down its length — 3 to 5 bones, same jiggle-chain idea as a body chain, stiffness/damping in the profile.
4. Give it a simple collision shape: one capsule or one sphere that roughly matches the prop, placed on its bone or centre. Never the render mesh.
5. Make a phone version the same way: fewer points, 1K texture or no texture, same bone names.
6. Export GLB for web and FBX for Unreal, same as a character, and test it held in a hand: does it stay in the hand, does it clip, does it bounce right when dropped?

## Practice order (easiest first)
1. One MPFB character, sliders only, exported as GLB — proves you understand the base.
2. Rig that character with Rigify, pose it, fix hip/shoulder weights, export FBX.
3. Add 5 face sliders and 5 body sliders by hand, test at 0, 0.5, 1.0.
4. Add ONE jiggle chain, walk test, measure settle time, then add the rest.
5. Rebuild one Tripo mesh's proportions on an MPFB base, side by side. Keep the MPFB version as the game character.
