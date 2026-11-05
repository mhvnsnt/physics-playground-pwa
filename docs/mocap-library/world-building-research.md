# World-building research — how games use objects, props, environments, and in-world animation

Sources actually fetched 2026-11-04 (public web search results, patterns only — no commercial
code, art, audio, dialogue, or assets copied):
- https://6846c13a5c7fc.site123.me/articles/environment-props-that-move-animating-interactive-3d-props-for-games
- https://rocketbrush.com/blog/what-is-animation-in-video-games-basic-principles
- https://mocaponline.com/blogs/mocap-news/unreal-engine-animation-blueprint-guide
- https://github.com/theheavenlyd3mon/unreal-engine-obsidian/blob/HEAD/UE5_Animation/01_Animation_Blueprint_Blendspaces.md
- https://github.com/theheavenlyd3mon/unreal-engine-obsidian/blob/HEAD/UE5_Animation/02_Animation_Blueprint_State_Machine.md
- https://www.beyondthenorm.org/pick-up-that-can-the-problem-with-interactive-objects/

## 1. Props are three kinds, and games that feel alive keep them distinct
1. **Set dressing** — benches, barrels, plants, clutter. Purely visual; never raycast as
   interactive, never blocks the player with a fake prompt. Cheap, static, instanced.
2. **Interactables** — doors, buttons, pickups, machines, seats. Always signalled the same way
   (highlight/outline/glow when looked at or approached), always does exactly one clear thing,
   always gives feedback (animation + sound + state change) within ~0.2 s of the tap.
   Inconsistency is the classic failure: if some cans can be picked up and identical-looking
   cans cannot, players stop trusting every object (see the beyondthenorm analysis).
3. **Physics objects** — crates, balls, anything the player can push/knock. Small in number,
   clearly physical, and every one of them actually simulates; a "physics" prop that is
   secretly static breaks trust the same way.

Physique Lab rule from this: every object in the town/world gets ONE of these three tags in
its data, and the game only raycasts the interactables list — never the whole scene
(whole-scene raycast was already rejected in the deep-research synthesis for cost and
false hits). A prop that is not tagged interactable never shows a prompt.

## 2. In-world animation is a state machine, not a playlist
Unreal Animation Blueprints are the industry-standard pattern, and it ports directly to a
Three.js/JS runtime as data (not as Unreal code):
- **States:** Idle, Locomotion (blend space: speed + direction), Interact (one-shot),
  React (poke/flinch/jiggle response), Sit/Lie (for furniture/beds), Social (dance/emote).
- **Transitions:** explicit conditions + blend times. Locomotion 0.15–0.25 s,
  snappy reactions 0.1 s, smooth social transitions 0.3–0.5 s. Entering a clip on the
  wrong foot (left foot forward vs right) causes a visible pop — mitigate with blend time
  and, where available, pose matching (pick the clip frame closest to the current pose).
- **Layered blending:** lower body does locomotion while upper body does the interact/social
  layer, via a bone mask. This is exactly how a character can walk to a bench and sit, or
  keep walking while waving — and it is how our mocap clips should be consumed: a full-body
  clip is the base layer; face/arms can be layered on top from a second clip (lip/face
  clips from video 131, arm-heavy clips from dance videos) without re-baking the whole body.
- **Clip boundaries:** mocap is captured per state (one idle clip, one walk cycle, one
  interact). Never loop a non-looping clip and never cut a clip mid-gesture; trim to a
  clean loop point (loop-closure check: first frame ≈ last frame) or play it one-shot and
  return to idle.

## 3. Ambient life: the world moves even when the player does nothing
- Looping props: windmill/water/foliage sway, machines cycling, lights flickering — cheap
  looping transforms, baked, not simulated per frame.
- Background characters: NPCs on dwell loops (walk to a spot, idle, emote, walk on) — the
  menus-v6 world already has NPC walk+dwell; mocap clips slot into the dwell states.
- Triggered props: door opens on approach, machine animates on use, prop reacts on poke
  (dent/jiggle response, then settle 0.8–1.2 s with 1–2 overshoots — the belly-poke timing
  from the video study, applied to props as well as bodies).

## 4. Staged wiring for the gameplay build (consumable, not duplicated here)
File: `world-building-wiring.json` in this folder (staged with this library):
- Object taxonomy: `set_dressing | interactable | physics` + `interact_prompt` text,
  `interact_state` (state-machine state it triggers), `feedback` (anim + haptic + sound flag).
- Animation consumption contract: clip metadata fields the runtime needs — `model`,
  `rig_bone_map`, `loop` (true/false + loop_closure_diff), `body_mask` (full/upper/face),
  `blend_in_s`, `blend_out_s`, `root_motion` (in-place vs moving), `quality_tier`.
- Placement rules: interactables within reach radius, never inside building colliders
  (push-out pass runs after placement), one interactable per prompt zone (no overlapping
  prompts), props face the approach path.
- Prop physics: only tagged physics props get a collider + mass; everything else is
  visual-only. Mass/stiffness/damping come from the staged physics profiles, never
  auto-applied live without Jay's preview.

## 5. What this library contributes to world building
- Dance/social clips → NPC dwell + social states (group-dance video 4 is single-pose
  lead-dancer only — flagged, do not use as a crowd clip without re-tracking).
- Stretch/fitness clips → interact states at gym/bench props (sit, stretch, lie).
- Hip/jiggle clips → react-layer jiggle references (proxies only, not tissue data).
- Lip/face clip (131) → face layer for dialogue/interact states (blendshapes, not a
  full-body clip).
- Walk clips (CMU retargets + any walk-classified video clips) → locomotion blend space
  inputs, after loop-closure and foot-slide checks in the test verdicts.
