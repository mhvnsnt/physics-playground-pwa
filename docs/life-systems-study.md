# Bringing a character to life — deep study, system level only

Adults only, consensual adult framing only, private only. No graphic sexual
detail in this doc or in code. Parameters and labels only.

## 1. What "alive" actually is (not a pose)
A still pose reads as dead even with perfect hair/texture/eyes. Life is
continuous, layered, never perfectly still:
- **Breath:** chest/abdomen rise-fall, 14 breaths/min at rest, up to 18/min
  under exertion (general adult range 12-20). Small, always on, never zero.
- **Idle sway / weight shift:** hips shift side to side, knees soften, spine
  curves, arms hang and swing slightly. Feet stay planted; weight moves.
- **Blink / gaze:** blink every 3-6 s, eyelids close fast, open slower.
  Gaze moves in short jumps (saccades) to a target, holds, moves on. Eyes
  lead the head, head follows, body follows last.
- **Micro-motion:** fingers relax/curl a little, shoulders drop on exhale,
  hair and cloth keep moving after the body stops (follow-through, lag).
- **Secondary motion / jiggle:** soft parts do NOT move with the bone.
  They lag behind, overshoot, settle. Verlet rope + XPBD softbody in
  Physique Lab: stiffness 60, damping 1.4, gravity -9.8; softbody
  12 / 0.12 / 0.8. Wiggle Bones 1.1.2 in Blender 5.2 is the bake route
  (original Wiggle 2 fails in 5.2 at `Bone.select`).
- **Foot placement:** feet plant, lift, place; toes bend on push-off,
  heel lifts first. No sliding feet, no floating feet.
- **Expression spectrum:** neutral -> smile -> soft smile -> grin -> laugh;
  blush/flush; brows up/down; eyes wide / half-closed / up / closed;
  mouth open / pout / surprise; gaze toward / away. One intensity
  slider 0-1 per expression, blended, never snapped on/off.
- **Touch response:** poke = impulse into a jiggle chain, lag then settle
  (measured draft: impulse 1.0 -> <0.01 in 3.30 s at damping 1.4).
  Touch target labels only (shoulder/arm/waist/hand, etc.).

## 2. Adult mature directions, system level only
- **Intensity slider 0-1, with decay / return to neutral.** Every
  mature expression/state is a parameter, not a fixed pose. When input
  stops, intensity decays back toward neutral; it never sticks at max.
- **Saturation / heat / heartbeat / breath (Lae'zel biomechanics, measured):**
  saturation S, dS/dt = -0.10*S + 0.50*I*(1-S), clamped 0-1;
  heat = 37 + 3.5*S^2 (37-40.5 C); heart 72 bpm at S=0 -> 100 bpm at S=1;
  breath 14/min -> 18/min; pelvic pulse amplitude 0.02 + 0.06*S,
  pelvic-floor rhythm 0.8 Hz scaled by S; fluids volume = S, viscosity 0.6,
  wetness = material roughness 0.6 -> 0.02. These are numbers driving
  material/bone parameters, not descriptions.
- **Stimulation type -> expression mapping, system level:** different
  input types map to different expression channels (eyes, brows, mouth,
  cheeks, breath rate, heart rate, jiggle amplitude). Mapping table
  lives in code as channel weights, not as narrative.
- **Interaction poses, neutral labels:** approach, greet, hold hands,
  embrace, hug, cuddle, sit together, lie together, lean in, turn toward,
  dance, pose, hold, guide, follow, lead, mirror, sit beside, rest head
  on shoulder, interlace fingers, gentle touch, intimate touch (system
  label). Consent parameter: given / paused / withdrawn / not set.
  Stop / pause / resume always available. Comfort 0-1, affection 0-1,
  arousal 0-1 (named parameters only).
- **Sitting / lying / leaning:** hips, knees, spine and head chains
  carry these; feet/knees contact the floor/bench, hands support or rest.

## 3. Pipeline: how a clip becomes a living character
1. **Pass 1 — showcase (T-pose allowed, first time only):** full
   hair/texture/eyes/features on, lights, fitted camera. Proves the
   file is whole.
2. **Pass 2 — motion:** real clip first (Lae'zel Scene 1-501;
   video mocap 1-14 pose CSVs retargeted via the 21-job universal bone
   map, rotations for all bones, location only for root/hip, baked to
   DEF, labelled RETARGETED), AUTHORED loops labelled AUTHORED where
   no real clip exists. No stuck T-pose after Pass 1.
3. **Life layers, always on top of the clip:** breath, blink, gaze,
   idle sway, jiggle lag/settle, hair/cloth follow-through.
4. **Phone copy:** phone GLB = DEF + skin + baked clip only, textured,
   meshopt/Draco optional, morphs off unless the morph test GLB is
   used (414 body targets, +116% size — too big for default phone).

## 4. Every bone active — how it is proved
Pose test moves each chain and measures mesh movement, it does not
just list bones:
- shoulder -> upper arm -> forearm -> hand -> fingers (all finger
  segments, thumb included)
- thigh -> shin -> foot -> toes
- spine -> chest -> neck -> head -> jaw / eyes / brows / eyelids
- hips / pelvis, collar, twist bones, tail / ears where the model has them
A bone counts as active only if keyframing it moves the skinned mesh
or a jiggle chain. Bones with no geometry on that base (e.g. face-detail
bones on a 1,220-vert base) are reported as empty, not claimed active.
