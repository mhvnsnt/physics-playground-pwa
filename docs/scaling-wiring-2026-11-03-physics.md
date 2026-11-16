# Soft Body & Motion — summary

This lab lets you play with soft wobble, cloth, hair, fluids, soft tissue, movement blending, motion matching, motion-capture retargeting, and arm/leg/foot placement using numbers and simple previews only, with no model needed. Jiggle means how much something wobbles and settles, and all the live defaults are kept exactly as they were.

## Controls

- Soft body: cloth pinned edge, cloth free hem, hair spring, fluid amount, fluid thickness, fluid flow, soft-tissue amount, soft-tissue pressure, plus a preview-numbers readout. Live defaults shown: jiggle stiffness 60, damping 1.4, gravity -9.8; soft-tissue stiffness 12, damping 0.12, pressure 0.8.
- Movement blending: speed (walk to run) and direction (left step to right step) sliders with a mix readout that always adds up to 100%.
- Motion matching: a picker of label-only clips (Idle, Walk, Run, Step left, Step right) with a "Find nearest clip" button and readout, plus the visible rule that on thin clip data, state machine + warping beats motion matching (per Epic's own guidance).
- Motion-capture retargeting: BVH size slider in cm with the 0.01 cm-to-metres conversion shown, a 21-job bone map list, "Clean foot slide", "Clean jitter", and "Check loop" buttons with readouts.
- Arms, legs and feet: reach-target sideways and height sliders, shoulder (limit 0–170 degrees) and elbow (limit 0–145 degrees) angle readouts, and "Plant feet", "Sit (plant both feet)", and "Fall and land on feet" buttons that update the readouts.

## Tests

10 tests passed, 0 failed (`node --test scaling-physics.test.js`): exact defaults, BVH 100 cm → 1 m, two-bone IK reaching a target and honestly reporting an out-of-reach target, blend weights summing to 1, nearest-clip choice, loop check needing pose and velocity, retarget location only on root/hip, cloth/hair/fluid/soft-tissue/foot-plant behaviour, and the lab registering with a plain-DOM fallback when Lab.ui is missing.

## Not done

- No push to GitHub, no phone test, and no model or clip file is claimed — clips here are label records only, and the IK preview is joint-angle maths, not a rendered character.
- The full on-screen rendering of `buildControls` was not exercised in the Node test (its stub document is minimal); only its shape and the pure logic were tested there, so a live Lab load should still be eyeballed once the parent wires this file into the PWA loader.
- Wiring this file into the main PWA loader/index was out of scope for this folder-only task and is still owed by the parent step.
