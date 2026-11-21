# Somnia humanoid roll — FULL STUDY
Source: Facebook reel 1165662746147182 (Techniahqrobot Ghainon, posted 2026-11-20). Video: 716x1274, 30 fps, 2671 frames, 89.05 s, sha256 80c50505ff2645f611f50e5932fd352cd128bcffbdaf76ceec4dda7980e54626. Saved on release somnia-roll-study-20261121 (pull-back verified exact).
Watched: full 2 fps pass (178 frames) + dense 10 fps passes on the two live rolls (skeleton 9–15 s, shell 18.5–21.5 s).

## 1. WHAT THE VIDEO IS
A narrated explainer (Techniahqrobot voiceover), not raw footage throughout. The robot is Somnia Robotics' humanoid, shown in two versions of the SAME roll: a white mesh human-shaped exterior (female form, exaggerated breasts and buttocks) and the exposed mechanical skeleton, often split-screen. The move: prone (stomach) → supine (back). The video frames it as step 2 of a 4-step fall recovery: Fall → Rotate → Position limbs → Stand up. Only the rotation is shown.

## 2. THE ROLL, MEASURED
Two live rolls timed at full rate:
- SKELETON roll (9–15 s window): setup 9.0–12.0 s (arm sweep, leg lift, leg swings over and plants); POWER STROKE 12.0–12.2 s (one leg swings up vertical, plants as a push-off lever); main rotation 12.2–14.0 s (torso twists ~90° onto its side, arm plants, body rolls); settle 14.0–15.0 s (supine, limbs reposition). Main 180° rotation ≈ 2.0 s.
- SHELL roll (18.5–21.5 s window): blur/fastest motion ~18.6 s; side-lying ~19.0 s; supine ~20.5 s; settled prone ~21.2 s. Main rotation ≈ 1.9–2.2 s, avg ≈ 90–95°/s, peak much faster (motion-blur frames).
- Inset roll #1 (3.5–6.5 s): same move in a small window, ≈ 2 s screen time, consistent with the live timings.

## 3. HOW THE ROLL WORKS (the mechanics, frame by frame)
(a) IT IS SEGMENTED, NOT A LOG-ROLL. Order: limb swing initiates (arm sweep across, then a leg swings over) → torso twists → hips rotate LAST. Shoulders lead hips by ~0.3–0.5 s; the waist carries a visible twist through the whole rotation. The roll is a wave travelling head→hips, not a rigid body rotating.
(b) THE LEG SWING IS THE POWER STROKE. One leg lifts high, swings over the body line, and plants vertical as a push-off lever. The skeleton shots make this explicit; in the shell version the same leg is visible driving the rotation under the mesh.
(c) GROUND CONTACT IS CONTINUOUS AND MULTI-POINT. The contact patch ROLLS along the body: hand → forearm → shoulder → ribcage → hip → thigh → knee. The body is never airborne and never pivots on a single point. The video's own diagram (21–30 s) draws the contact polygon: hand + knee + foot dots connected by dashed lines, moving as the body rotates.
(d) THE SHELL DEFORMS AT CONTACT. The mesh exterior compresses and wrinkles on the contact side (buttock/thigh flatten against the mat, mesh folds visible at 18.7–19.6 s close-ups); the breast forms shift with gravity as the torso rotates (20–20.5 s). The shell is a soft layer over a rigid skeleton — it does NOT drive the motion, it RESISTS it. The narration names the cost: thickness / flexibility / resistance → joint mobility + energy consumption.
(e) SHELL vs SKELETON, SAME MOVE, TWO READINGS. Skeleton shows the mechanism: joint torques, the leg swing as power stroke, the planted leg as lever. Shell shows the consequence: soft-tissue deformation, friction, the body appearing to flow over the floor. The shell version reads slower/heavier — that is the shell's resistance, not a different move.
(f) FALL RECOVERY FRAMING. Badges on screen: Fall → Rotate → Position limbs → Stand up. The roll is step 2. The video is explicit that steps 1, 3, 4 are NOT shown here.

## 4. WHAT THE VIDEO DOES NOT ESTABLISH (its own honesty flags)
- Autonomous vs pre-programmed: NOT established. The narrator asks it outright ("Autonomous? / Pre-programmed?" badges at 76–81 s).
- Full recovery: NOT shown. No stand-up, no different surfaces, no unassisted run. The narrator's closing ask is exactly that.
- Single flat mat only. No friction variation, no slope, no obstacle.
So the demonstrated bar is: a repeatable prone→supine rotation on a flat mat with full ground contact — not autonomous fall recovery anywhere.

## 5. THE LEVEL BAR, AND WHERE WE ARE (Adri + top five)
Our closest existing pieces: the waddle (pelvis sway/roll + glute differential, but STANDING, never floor); XPBD 3/3 cleft physics (contact projection, but body-INTERNAL only); the universal contact law (body-part vs body-part, never body-vs-floor); SquishyFX/FSMP jiggle (deformation in AIR, never against a surface).
What this video's bar requires that we do NOT have at all:
1. FLOOR AS A COLLIDER. No clip of ours has ever had the body touch the floor — no ground-contact system exists. The roll needs continuous multi-point contact with a contact polygon that moves along the body. Gap: whole system, not an increment.
2. SHOULDER-LEADS-HIPS TWIST SEQUENCING. Our mocap retargets (LAFAN1) are upright locomotion; no rolling motion, no waist-twist wave. The roll's timing signature is shoulders ~0.3–0.5 s ahead of hips.
3. CONTACT-DRIVEN SHELL DEFORMATION. Our soft-body deforms in air (jiggle, hook stretch). It has never wrinkled/compressed against an external surface. The Somnia shell wrinkling at the buttock/thigh contact is the exact phenomenon our SquishyFX would need to produce — against a floor, not in free space.
4. JOINT TORQUE THROUGH A ROLL. We have no torque model; the skeleton's planted-leg lever + leg-swing power stroke is the mechanism our rigs would need to express.
5. SHELL-AS-RESISTANCE. Our models treat the exterior as the visual layer; here the exterior is a physical load (thickness/flexibility/resistance → mobility + energy). That is a modelling distinction, not just a visual one.
Honest score: on the five items above we are at 0/5 as systems. The waddle proves we can do pelvis roll and glute deformation in the air; nothing proves floor contact, rolling, or contact wrinkling. The bar is "body rolls on the floor and the floor pushes back visibly" — we have not attempted that motion once.

## 6. KEY FRAMES (2 fps pass over the release video; frame fNNNN ~ (N-1)*0.5 s)
Frames live in this folder as contact_s1–s6.png (full-video sheets) and dense_shell.png / dense_skel_a.png / dense_skel_b.png (dense roll sheets); the video is on release somnia-roll-study-20261121.
- f0001–f0007: shell prone rear view (the start pose).
- f0008–f0013: inset shell roll (the move, small window).
- f0031–f0037: skeleton top-down, Shoulders/Torso/Hips/Legs labels.
- f0056–f0059: contact-point diagram (green dots + dashed polygon).
- f0074–f0079: shell legs close-up, mesh wrinkling at contact.
- f0110–f0116: shell supine, Fall → Rotate → Position limbs → Stand up badges.
- Dense: dense/skel_091–096 (leg swing power stroke), dense/shell_007–034 (shell side-lying, mesh compression).
