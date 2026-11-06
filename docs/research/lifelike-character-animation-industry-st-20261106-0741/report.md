# Lifelike 3D Character Animation — Industry-Standard Techniques
## For a phone life-sim / physics sandbox with a realistic adult female character (tracked mocap retargets, Blender + Unreal Engine 5, Lyra base)

**Date read:** 2026-11-06. **Confidence:** High for UE5/MetaHuman/TLOU2/Horizon/GTA/RDR2 principles (primary Epic/PlayStation/Guerrilla sources opened live); medium for proprietary adult-game internals (Illusion/Rockstar do not publish internals — inferred from store pages, reviews and mod/plugin docs, flagged where inferred). No live browser verification of a phone build was possible — phone numbers are extrapolations from PC/console costs, flagged as such.

## Summary — the short answer

The best games do **not** rely on mocap alone. The winning stack, repeated across Naughty Dog, Guerrilla, Rockstar, Epic and the adult sandbox leaders, is:

**Clean mocap → correct retarget → motion matching (or a tight state machine on phone) → warping + foot IK → additive/procedural life layers (breath, blink, saccades, gaze, weight-shift) → systemic face (emotion-tagged, not clip-tagged) → spring/cloth secondary physics (cheap pseudo-physics on phone, Chaos cloth only for hero garments) → a behaviour brain (needs + schedule + relationship + attention) that chooses *what* to do, while animation chooses *how*.**

For this project specifically: start from **Lyra + GASP motion matching** as the locomotion base, **do not use a full MetaHuman face on phone** (700–800 joints, ~1 GB stock — use its 52-ARKit/FACS blendshape *standard* on a lighter head), use **KawaiiPhysics-style Verlet spring bones** for hair/breast/buttock/skirt, **Anim Dynamics / Chaos Cloth only where it earns its cost**, and copy **TLOU2's systemic face + RDR2/inZOI's schedule/needs brain + VR Kanojo/VaM's touch→arousal/affection response loop**. The single biggest realism lever is not more mocap — it is **never being still**: layered breath/blink/gaze/micro-sway + a gaze that leads the head, which leads the shoulders.

### Best-example-at-a-glance

| Technique | Best example | Concrete method |
|---|---|---|
| Mocap cleanup/retarget | MotionBuilder / Maya HumanIK (AAA); Auto-Rig Pro in Blender (indie) | Match rest pose, scale hips, lock feet, smooth F-curves in Graph Editor, NLA additive fix layers |
| Locomotion selection | **GASP / Fortnite (UE5 Motion Matching)** | Pose Search DB + Chooser + trajectory query every frame; no hand-authored transitions |
| Phone locomotion | **State machine + BlendSpace + warping** | Cheaper selection (0.008 ms vs 0.25 ms); add Stride/Orientation Warping + Foot Placement + Leg IK |
| Procedural life | **TLOU2 / Horizon** | Controller stack: idle → locomotion → gaze → breath → saccades → blink → head, in that order |
| Systemic face | **TLOU2 Emotional Systematic Facial Animation** | ~20 emotion states, dialogue tagged with emotion, ~40 poses/emotion set, 15,000 poses total |
| Face capture standard | **MetaHuman / ARKit** | 52 blendshapes = FACS Action Units, iPhone TrueDepth 30k dots @ 60 fps via Live Link; Audio2Face for lip sync |
| Secondary physics (phone) | **KawaiiPhysics (UE5 plugin, MIT)** | One AnimNode, Verlet spring-bone chains, fixed bone length, sphere/capsule collision, no PhysX |
| Secondary physics (reference) | **VaM Naturalis (TittyMagic/BootyMagic)** | Joint + soft-mesh physics, mass from volume, Mesh Pressure preserves volume when grabbed |
| Cloth | **Chaos Cloth (UE5) / Stellar Blade** | Full sim for dresses/coats; Anim Dynamics for straps/necklaces; never full cloth on phone for everything |
| Ambient life | **RDR2 / GTA V** | Task schedules + behaviour trees: WalkTo → IdleWithProp → ObserveEvent; work → saloon → sleep |
| Life-sim brain | **inZOI / The Sims / Stardew Valley** | 8 needs, traits/values that drift, schedules by day/season/weather/relationship, friendship hearts |
| Presence / touch | **VR Kanojo** | Zero-distance, hand-tracking touch cheek/hair, skin translucency, eye moisture, breath |
| Adult sandbox | **Virt-A-Mate + Wild Life (UE5)** | Grabbable soft-body, pose/scene editor, 2,500+ animations, physics-driven scenes |
| Keyframe fix-up | **Cascadeur** | AutoPosing (NN from few control points) + AutoPhysics (fixes centre-of-mass/ballistic arcs, keeps timing) |
| Walk | **Richard Williams / Adobe walk-cycle canon** | Contact–Down–Passing–Up, 24 frames / 2 steps/sec, hips lowest at Down, arms opposite legs |

---

## Findings

### 1. Mocap to lifelike: cleanup, retargeting quality, layering, motion matching vs state machines

**What makes a retarget look real vs robotic.** Raw mocap is never shippable. Sources agree on the failure modes: noise/jitter, foot sliding/skating, twisted feet, drifting knees, skewed hips/pelvis, wrong rest-pose (T-pose vs A-pose arm offset), and proportion mismatch (longer legs / different hip width on a female character changes every stride). One guide states cleanup "can be extraordinarily time-consuming, often requiring hours of work for every minute of captured footage" — that is the AAA norm, not sloppiness.
- Source (index): https://encyclopedia.ambient.tech/articles/game_animation_techniques.html
- Source (index): https://rebusfarm.net/blog/how-to-do-motion-capture-in-blender-quick-guide — "twisted feet, drifting knees, and skewed body alignment, often caused by magnetic interference… straightening skewed hips, refining arm bends, stabilizing feet with location locks, removing knee twitches via the Graph Editor, and correcting foot sliding"

**Concrete cleanup pipeline (Blender, for this project):**
1. Import BVH/FBX (Mixamo, Rokoko, MoCap Online, DeepMotion/Rokoko Vision/Move AI video-to-mocap). Scrub the *whole* clip first — "Retargeting will not fix a broken source animation."
   - https://www.foxrenderfarm.com/share/how-to-do-motion-capture-in-blender/
2. Retarget with **Auto-Rig Pro Remap (~$40, Blender Market)** — the indie production standard, with presets for Mixamo/Unreal/VRoid; or Blender's built-in **Retarget extension** (presets for Mixamo, Unreal, Daz, Auto-Rig Pro) / Rigify for the free path; Rokoko Studio Live plugin for live streaming.
   - https://cgiacademyhub.com/blog/motion-capture-blender?lang=en
   - https://mocaponline.com/blogs/mocap-news/blender-motion-capture-guide
3. Align rest poses and scale first: set both source and target to rest pose, scale source so leg tops match, adjust hip bone in Edit Mode — this alone removes most foot slip.
   - https://www.facebook.com/reel/2018534902170224/ (tutorial summary in search results)
4. Fix in this order: hips/pelvis → feet (lock contact frames, "To Floor", foot-roll control) → knees (IK pole) → spine/arms. Smooth erratic F-curves in the Graph Editor (`Key → Smooth Keys`, Smooth modifier); use Motion Paths to spot jitter/spikes at a glance.
   - https://cgiacademyhub.com/blog/motion-capture-blender?lang=en
   - https://github.com/superior-fx/vfx-supervision/blob/HEAD/skills/optical-software-troubleshooting.md
5. **Do fixes on additive NLA layers, never by overwriting the source clip** — stack a correction layer on top so the original performance survives and you can dial the fix to 0–100%.
   - https://rebusfarm.net/blog/how-to-do-motion-capture-in-blender-quick-guide
6. AAA path if budget allows: **Autodesk MotionBuilder** ("purpose-built for mocap: importing, retargeting, editing, exporting large volumes at speed… most efficient for 200+ animations") and **Maya HumanIK**.
   - https://mocaponline.com/blogs/mocap-news/3d-animation-software-comparison

**Retargeting in UE5 (the Lyra path):** Use **IK Rig + IK Retargeter** — map IK chains for spine/limbs, define root/pelvis, then batch-retarget a whole library at once. Mixamo skeletons need this pass because their hierarchy/naming does not match UE's Epic skeleton.
- https://mocaponline.com/blogs/mocap-news/unreal-engine-5-animation-blueprint
- https://mocaponline.com/blogs/mocap-news/mixamo-alternatives

**Animation layering / additive layers — the core idea.** A body must do several things at once. UE5's model: base layer (locomotion, lower body) + upper-body layer (aim/carry/hold) + additive layers (breathing, recoil, flinch) + procedural layer (head tracking, cloth). Additive animations *add* motion on top of a base instead of replacing it, so breathing continues during walking, a flinch plays in any state, and a hand can reach while legs walk.
- https://www.laser247idnumber.com/how-game-animation-systems-work-behind-the-scenes/ — "Additive animation: Adds motion on top of a base — Breathing, recoil, flinch… Layering avoids authoring every combination."
- https://encyclopedia.ambient.tech/articles/game_animation_techniques.html — "Additive animation layers allow for independent control of specific body parts, enabling a character to maintain a run cycle while independently controlling upper body aiming or head tracking."
- UE5 adds **Linked Anim Layers** (swap a whole AnimGraph section at runtime, e.g. unarmed → holding a cup) — use this for her activity sets.
  - https://mocaponline.com/blogs/mocap-news/unreal-engine-5-animation-blueprint
- Cascadeur 2026.2 independently added the same idea: "Additive Layers… splits a character's motion into separate layers that each hold their own animation data and sum to the finished performance."
  - https://www.awn.com/news/cascadeur-ships-20262-animation-layers-and-3-new-languages

**Motion matching vs state machines — decide by platform, not fashion.**

*Motion matching (best for realism):* every frame, search a database of mocap for the pose whose current pose + future trajectory (positions/facing 20/40/60 frames ahead, foot positions/velocities, hip velocity — the classic 27-dim query) best matches what the player/AI wants. No hand-authored transition per pair of clips; coverage comes from clip count. Epic's implementation: **Pose Search plugin + Pose Search Schema/Database + Chooser Tables + BlendStack**, in **GASP (Game Animation Sample Project, UE 5.4+, 500+ free animations)**. Fortnite switched all 100 Battle Royale characters to it on 3 Dec 2023.
- https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7 (opened live 2026-11-06)
- https://grokipedia.com/page/Motion_Matching
- https://unreal-mmo-dev.com/2024/06/10/devlog-58-how-to-add-the-new-motion-matching-to-our-ue5-project/ — enable `Motion Trajectory` + `Chooser` plugins; create Pose Search Schema per skeleton, then Pose Search Database; Lyra unarmed anims at `content/characters/heroes/mannequin/animations/locomotion/unarmed`.

*State machine + BlendSpace (best for phone):* explicit states (Idle/Walk/Run/Jump/Fall/Land) with transition rules and 1D/2D BlendSpaces (speed/direction). Far cheaper to *select*, far more authoring (every transition must be wired, every start/stop/turn variant made).
- Measured on UE 5.7 (Unreal Insights, single character vs 19-char game): **locomotion selection 0.25 ms/char (motion matching) vs 0.008 ms/char (state machine) — ~31×**; total worker cost 0.50 vs 0.43 ms/char because the state-machine game spent its budget on PoseDriver/ControlRig instead. Game-thread cost 0.14 vs 0.07 ms/char.
  - https://forums.unrealengine.com/t/state-machine-vs-motion-matching-demo-performance-analysis-share/2721152
  - *Phone implication (inference, not measured on phone):* with one heroine on screen, 0.25 ms is affordable on a flagship phone but wasteful on low-end; with several NPCs, state machines win. **Recommendation: motion matching for the heroine on high-end, state machine + warping for crowds/low-end, both sharing the same clip library.**

*Hybrid that ships:* GASP 5.7 itself balances the two — a new locomotion dataset "aim[ing] for a better balance between responsiveness and animation quality while trying to reduce the amount of data required," +400 animations, plus Mover plugin (Simple Spring Walking / Smooth Walking modes) and Smart Objects for NPC sit-downs.
- https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7 (opened live)

**Fix-up tool for either path — Cascadeur (best keyframe/physics fix-up tool):** AutoPosing is a neural network trained on human motion that infers a full-body pose from a handful of dragged control points (wrist/foot); AutoPhysics adjusts your existing keyframes so centre-of-mass and ballistic arcs obey physics *between contacts while leaving your timing intact* (it does not re-simulate the shot into an uneditable result); plus AI inbetweening, ragdoll, Root Motion Tool (diffusion style transfer, 2026.1), UE Live Link. Free tier is full toolset but `.casc` export only; Indie $19/mo or $8/mo annual (<$100k revenue) unlocks FBX/DAE/USD/glTF.
- https://aisotools.com/blog/cascadeur-review-2026
- https://aiquiks.com/ai-tools/cascadeur
- https://gamedevaitools.com/tools/cascadeur/

### 2. Procedural life on top of mocap: breathing, blink, gaze/saccades, micro-movement, idle variation, weight shift, 12 principles

**The controller-stack pattern (best documented architecture).** The USC/ICT character system lists controllers in execution order — copy this order in your AnimBP/Control Rig: 1 World offset, 2 Idle motion, 3 Locomotion (overrides idle), 4 Animation (non-locomotive / upper body), 5 Reach, 6 Grab, 7 Gaze (eyes, head, shoulders, waist), 8 Breathing (chest/diaphragm, mostly independent of skeleton hierarchy), 9–10 Eye saccades (blended with gaze), 11 Blink, 12 Head (nods, shakes, tilts, backchanneling).
- https://lira.epac.to/DOCS-TECH/ICT%20USC%20Publications/Building%20a%20Character%20Animation%20System.pdf

**Breathing — best example: TLOU2.** Six breathing animations, "from small breathing all the way up to exhausted," with characters switching open- to closed-mouth breathing by proximity to an enemy. Implement as: a chest/diaphragm additive (scale/rotate spine_02–04 + clavicles, ~1–2 cm chest rise), rate/depth driven by an exertion/emotion variable (rest ~12–16/min, aroused/exercising faster/deeper, sigh = one long exhale + shoulder drop), never a single loop — vary amplitude with a slow noise.
- https://blog.playstation.com/2020/08/28/the-story-behind-the-last-of-us-part-iis-staggeringly-realistic-in-game-character-facial-animation/ (opened live)

**Blink — numbers that matter.** Resting blink 15–20/min (every 3–5 s), duration 100–400 ms (typically ~150–250 ms), close fast / open slow (close <0.1 s, open ~0.2 s), asymmetric and occasionally double-blink; rate rises with arousal/speaking (31–50/min on TV, 20–26/min speaking) and falls when attention is locked. Blinks cluster at phrase ends / natural breaks — they are conversational punctuation. **Never blink on a fixed timer** — randomise interval (e.g. log-normal, mean 4 s), randomise which eye leads by a few ms, and suppress blinks for a beat when she is staring at the player.
- https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2022.758138/pdf — "blink every 3–5 s (≈12–20/min)… closing <0.1 s, opening ≈0.2 s"
- https://www.mdpi.com/1995-8692/2/2/11 — "Eye blinks occur 10–15 times a minute (once every 4–6 seconds) and last 100–150 ms… Saccadic eye movements occur 2–5 times per second (once every 200–500 ms), last 20–50 ms"
- https://github.com/expertvagabond/thot-pocket/blob/HEAD/RESEARCH.md — blink 15–20/min baseline, 150–250 ms; micro-saccades 0.2–0.5°, 1–2/sec; saccade velocity 300–500°/sec for a 10° jump (linear = robotic)
- Micro-Drive (Daz) shows the same checklist in product form: blink (random intervals, double-blink, asymmetry), breath (chest/abdomen, sighs, holds, shoulder shrug), head sway, gaze, brow, torso sway, hand fidget — all additive, with presets and a random seed for variation.
  - https://heroturko.cz/3d-models/1180269-microdrive-g8-procedural-animation.html

**Eye gaze and saccades — best example: TLOU2 + Horizon.** In TLOU2, a designer-placed "look at target" (Ellie aiming at a painting) + *animated small eye darts (saccades) inside facial idles* = the impression of thought. In Horizon, "eyes lead, then head, then shoulders" and pupils converge on depth; Aloy's eyes dart around the environment, she looks away when lying, swallows, blinks.
- https://blog.playstation.com/2020/08/28/the-story-behind-the-last-of-us-part-iis-staggeringly-realistic-in-game-character-facial-animation/ (opened live)
- https://wintercyclingcongress2016.org — Horizon summary (secondary source, treat as anecdotal): "eyes lead the movement, followed by the head, then the shoulders. That is Human Movement 101"
- Practical recipe: gaze target (player camera / object / point of interest) → eyes snap (saccade, 300–500°/s, 2–3/sec in conversation, triangular scan of face: left eye → right eye → mouth, 2–4 Hz) → head follows with a lag and only if the angle exceeds ~15–20° → shoulders/waist only for large turns. Eyelids track eyeball pitch (lid follows gaze up/down). Eye-contact rule: comfortable single lock averages **3.3 s** (Binetti 2016, N=498); break every 3–5 s with a glance away, then return — a locked stare reads as dead/creepy, never breaking reads as a doll.
  - https://github.com/expertvagabond/thot-pocket/blob/HEAD/RESEARCH.md

**Micro-movements / idle variation.** Never loop one idle. Use: (a) 3–5 idle variants (weight on left leg, right leg, arms crossed, hand on hip, stretching) cross-faded by a timer + mood; (b) continuous low-amplitude noise on spine/head/hands (postural drift, not a sine — use layered Perlin / autoregressive noise so it never repeats); (c) occasional one-shot variations (hair tuck, scratch, sigh, look around, shift weight) scheduled as *separate* events, not on every cycle — "A blink on every short cycle can become repetitive. Schedule it as a separate variation."
- https://www.framesprite.com/guides/sprite-idle-blink-breathing-animation-variants
- https://github.com/dasilva333/airi/blob/HEAD/docs/design-live2d-autoregressive-motion.md — "Repetitive Idle Fatigue… the human eye rapidly identifies the loop boundary"; solution is continuous non-repeating stochastic postural drift + breathing + eye-dart dynamics, replacing finite loops.
- Unity Animation Rigging equivalent (same idea in UE Control Rig): Multi-Aim Constraint for head/eye tracking, Multi-Parent for idle sway, animate Rig-layer *weights* to blend behaviours in/out.
  - https://blog.arrietty.ca/crafting-believable-npcs-unitys-animation-rigging-unveiled/

**Weight shift.** The tell of a real body: centre of mass is always moving between feet. In a walk (see §5) the pelvis traces a slight S-curve and drops at each Down pose; standing, she shifts weight every few seconds (hip sway, one knee softens, opposite shoulder drops). Cascadeur's AutoPhysics exists precisely because "weightless is the most common failure mode in indie work… the error is in physics you can feel but not name" — run it over any hand-made idle/transition.
- https://aisotools.com/blog/cascadeur-review-2026

**Disney's 12 principles applied to games (Johnston & Thomas, *The Illusion of Life*, 1981).** The list: Squash & Stretch, Anticipation, Staging, Straight Ahead vs Pose-to-Pose, Follow Through & Overlapping Action, Slow In & Slow Out, Arcs, Secondary Action, Timing, Exaggeration, Solid Drawing, Appeal.
- https://www.fantasticcartoon.com/twelve-principles/
- https://qdstaff.com/the-12-principles-of-animation/
- Game mapping (concrete, not vague):
  - *Anticipation:* crouch/lean-back before a jump, inhale + glance before speaking, hand lifts before a touch response — telegraphs intent so the player can read her.
  - *Follow-through / overlapping:* hair, breasts, skirt, arms keep moving after the torso stops; arms stop slightly after legs in a run; head lags the torso by a few frames.
  - *Slow in/out:* ease into/out of every pose change; a head turn that starts and ends at constant speed looks robotic.
  - *Arcs:* hands/feet/head travel on curved paths (IK legs are linear — add arcs by hand in-between, per Cave Academy walk tutorial).
    - https://caveacademy.com/wiki/post-production-shots/animation/animation-training/introduction-to-animation-course/animating-a-walk-cycle/
  - *Secondary action:* whistling/humming while walking, fiddling with a sleeve while listening — supports, never competes with, the main action.
  - *Squash & stretch (restrained for realism):* use on soft tissue / landing (knees bend, spine compresses on land, chest expands on inhale) — not cartoon squash of the whole body.
  - *Timing / exaggeration:* push poses ~10–20% past real life so they read on a phone screen; a real walk at 24 frames/2 steps/sec, a tired walk slower with longer Down, a happy walk bouncier.
  - *Staging / appeal:* keep her face and hands readable — the player looks at eyes and hands first; don't hide a reaction behind her back.

### 3. Face: FACS, blendshapes/morphs, lip sync, eye tracking, emotion-driven expressions

**FACS → blendshapes (the standard).** FACS (Ekman & Friesen, 1978) maps muscle activations to Action Units. The industry interchange is **Apple ARKit: 52 blendshape coefficients, each ∈ [0,1], linearly blended onto a neutral mesh** (`x = x0 + Σ wi·Bi`), mapped 1:1 to FACS AUs. MetaHuman uses the same 52 as semantic Rig Logic inputs, so a performance recorded in 2023 plays identically on a 2026 character.
- https://www.realtime-avatars.com/learn/metahuman
- https://medium.com/@Jamesroha/metahuman-5-6-5-7-pipeline-reference-170d302b078e — "The 52 ARKit blendshape channels are mapped one-to-one as semantic inputs… ARKit-compatible facial rigs [are] the common interoperability baseline"; face skeleton ~700–800 joints; "Full Rig — joints + blendshapes. Higher quality, higher cost."

**Best systemic example — TLOU2 (copy this, not a clip library).** Gameplay faces are *not* facial capture — they are systemic. Animator Keith Paciello sculpted from 7 universal emotions (joy, sadness, fear, anger, surprise, disgust, contempt), dialogue lines were tagged with an emotion, and the system picks an expression from **~20 emotional states for any of 25 key characters**, blending seamlessly between them and between cinematic and gameplay. **~40 poses per emotion set × 15–20 sets ≈ 15,000 hand-sculpted poses.** Breathing and eye movements are interlinked with the same triggers (script beats, dialogue, encounters, ambient moments). The lesson: *tag the line/moment with an emotion + intensity, let the face solve itself* — do not hand-key every line.
- https://blog.playstation.com/2020/08/28/the-story-behind-the-last-of-us-part-iis-staggeringly-realistic-in-game-character-facial-animation/ (opened live)
- Corroborated: https://www.vg247.com/the-last-of-us-part-2-facial-animations — "all of the gameplay (not cinematic) facial animations are systemic. It's not facial capture… Lines of dialogue are tagged with an emotion from a large list, and the char displays the emotion while saying the line, seamlessly."

**Co-activation (why a smile can look fake).** A true (Duchenne) smile co-activates orbicularis oculi (eye crinkles) + zygomaticus major (mouth corners) in calibrated ratios; a mouth-only smile reads as forced. Build *emotion presets* as multi-AU bundles (e.g. happy = cheek raise + eye crinkle + lip-corner pull + slight jaw relax), not single sliders. MetaHuman Performance Director notes the same point.
- https://github.com/drc1985/metahuman_performance_director_v2/blob/HEAD/README.md

**Lip sync — three tiers:**
1. *Best quality:* **MetaHuman Animator** — 4D solver from iPhone video + depth, retargets an actor onto any MetaHuman. Or **Live Link Face** (iPhone TrueDepth, 30,000 IR dots → 52 weights @ 60 fps).
   - https://www.realtime-avatars.com/learn/metahuman
2. *Best no-actor:* **NVIDIA Audio2Face** — neural net maps speech audio → 72 blendshapes in real time (NV 46 Pose / ARKit 51 Pose templates), streamed to UE via Live Link; excellent lip sync, weak on head/body and on upper-face nuance unless you add it. MetaHuman 5.6+ audio-driven animation adds inferred upper-face + head motion and manual emotion overrides (Anger/Happy/Sad/Surprise/Fear/Disgust).
   - https://www.realtime-avatars.com/learn/metahuman
   - https://arxiv.org/html/2506.13477v1 — Audio2Face "extracts frame-level emotional parameters… represented as blendshape weights or facial action unit (FAU) activations"
   - https://medium.com/@Jamesroha/metahuman-5-6-5-7-pipeline-reference-170d302b078e
   - Practical warning from a live UE project: "when the twins speak, the lipsync is accurate but the rest of the face stays too quiet. Real speech carries into cheeks, brows, micro head motion, emphasis nods" — solution adopted was A2F as base layer + procedural blink/gaze + a small *additive* layer for emphasis nods/brow (stage directions like (nods)/(raising an eyebrow) parsed into blendshape/head deltas with a soft sine envelope, once per line).
     - https://forums.unrealengine.com/t/making-metahuman-speech-feel-alive-beyond-the-lips-tips-for-blending-a2f-lipsync-with-facial/head-motion/2742206
3. *Cheapest (phone-safe):* phoneme → viseme mapping (jawOpen, mouthSmile/Pucker/Funnel etc.) driven by TTS phoneme timings; add a jaw + lip layer only, keep the rest systemic. This is what to ship first on phone.

**Eye tracking in the face rig.** Eyes are separate bones/meshes with their own look-at; eyelids are driven by eyeball pitch; add convergence (pupils turn inward for near targets — the player at "zero distance"), pupil dilation with arousal/light, and wetness/highlight (VR Kanojo's "moisture in her eyes" is a shader, not animation — specular + meniscus highlight).
- https://store.steampowered.com/app/2954880/VR%E5%A5%B3%E5%8F%8B_VRKanojo/
- Horizon (secondary): "pupils actually track depth… eyes lead, head, then shoulders."

**Phone note:** a full MetaHuman (LOD0: 24–60k head triangles, ~700–800 joints, 710 FACS-driven blendshapes, ~1 GB stock) is not a phone heroine. Use the *standard* (52 ARKit weights) on a reduced head rig + wrinkle normal maps driven by the same weights, and LOD the face aggressively at distance.
- https://medium.com/@Jamesroha/metahuman-5-6-5-7-pipeline-reference-170d302b078e

### 4. Secondary motion physics: breast/buttock/hair/cloth jiggle, spring vs cloth sim

**The spectrum (cheap → expensive):**
1. **Jiggle/spring bones (cheapest, best for phone).** Extra "soft" bones parented to chest/spine/pelvis; each is a spring-mass-damper (stiffness = how fast it returns, damping = how long it oscillates, mass/gravity = how far it sags). They lag behind the body and settle. "One joint in the chest often means both breasts move as a single unit. More joints = more independent wobble (and more processing cost)."
   - https://boobypillows.com/blog/history-culture/video-games-breasts-jiggle-physics
   - https://www.wayline.io/blog/jiggle-physics-implementation-guide — "The core of jiggle physics is the spring-mass system… Integrate [it] with skeletal animation, where the base animation drives the overall movement, and the jiggle physics adds secondary motion."
   - Real tissue is *not* water balloons: it is held by skin/Cooper's ligaments and moves *with* the body, in 3 axes (vertical/lateral/transverse), less than games usually show. Tune for *small, quick, heavily damped* motion — the "floating" look is the classic failure (too loose / too little damping).
     - https://boobypillows.com/blog/history-culture/video-games-breasts-jiggle-physics
2. **UE built-in: Anim Dynamics.** A low-cost AnimGraph node: chains of dynamic bones with per-chain spring targets (linear/angular springs, configurable constants), wind support, no full physics scene. Use for hair strands, ponytail, necklace, skirt hem, breast/buttock helper bones.
   - https://www.unrealengine.com/blog/unreal-engine-4-11-released — Anim Dynamics chains, spring targets, wind.
   - Stellar Blade modding guide: "AnimDynamics is a low-performance physics solver for secondary animation, while cloth simulation simulate[s] fabric… AnimDynamics is useful for items like necklaces or wires, while cloth systems are used for more complex, deformable objects like clothing."
     - https://github-wiki-see.page/m/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Physic
3. **Best phone pick: KawaiiPhysics (UE 5.3–5.8, MIT, free).** A single `KawaiiPhysics` AnimNode using Verlet integration + XPBD constraints; "allows you to easily and cutely animate things that sway, such as hair, skirts, and breasts"; keeps bone lengths fixed (never stretches/collapses), PhysX-free/light, sphere/capsule/plane collisions adjustable in viewport, BoneConstraint to stop skirts clipping legs, SyncBone to sync animated legs into the sim, runtime control from Blueprint/C++ (wind gusts, per-bone multipliers). This is the direct UE equivalent of Unity/VRM SpringBone.
   - https://github.com/pafuhana1213/kawaiiphysics/blob/HEAD/README.md (opened live 2026-11-06)
   - https://deepwiki.com/pafuhana1213/KawaiiPhysics
4. **Reference for *correct* soft-body (not phone-cheap): VaM Naturalis.** Two layers — *joint physics* (spring joints + colliders + morphs) and *soft physics* (a deformable mesh). Sliders: Softness (per layer), Quickness (how fast tissue responds), Mass (auto-calculated from estimated breast/glute volume). Advanced: Local Distortion Physics (fat spring stiffens as skin compresses), Depth Physics (stiffens as skin is pushed toward centre), **Mesh Pressure** (internal pressure expands the mesh when pushed in — "prevents the mesh from losing volume when grabbed"), Collider Friction (skin gets more slippery with gloss). This is the benchmark for *grab* response: when a hand presses in, the tissue should deform locally, resist more as it compresses, and not lose volume.
   - https://everlastervr.github.io/docs/naturalis/v1_3/ (opened live)
   - VaM itself: "hyper-realistic physics to simulate breast firmness, muscles and genitals… every touch will excite your virtual partner" (marketing, but the Naturalis docs above are the technical substance).
     - https://vamx.itch.io/vamx
5. **Cloth sim (expensive, selective).** Chaos Cloth (UE5 successor to APEX/NvCloth) simulates fabric as a mass-spring mesh with collision (backstop distance, thickness, gravity/damping in the Cloth Config asset). Use only for hero garments (loose dress, oversized shirt, long skirt) and only where the camera is close; bake or use skinned "fake cloth" (spring bones on the hem) elsewhere. MetaHuman clothing clipping is fixed by tuning the same config + the body's Physics Asset capsules.
   - https://forums.unrealengine.com/t/how-do-i-add-animations-to-metahuman-and-tweak-cloth-fitting/2841210
   - GTA 6 (per ex-Rockstar animator Mike York, via secondary report): "dense secondary bones in soft tissue that react to momentum and gravity in real time inside the RAGE engine, often paired with cloth simulation" — i.e. AAA now does *both*: dense spring bones for flesh + cloth for garments.
     - https://boobypillows.com/blog/history-culture/video-games-breasts-jiggle-physics

**Tuning recipe for this character (synthesis of the above):** breast bones: 2 chains (left/right, 2 bones each) + 1 centre helper; stiffness high, damping high (settle in ~0.3–0.5 s), small angle limit (cone ~15–25°); buttock: 2 chains, stiffer, mostly vertical/lateral; hair: 3–5 chains (ponytail = 3–4 bones, bangs = 1), looser, more lag; skirt/dress hem: KawaiiPhysics ring + BoneConstraint to thigh distance. Drive a *global arousal/exertion multiplier* (breathing harder → more chest motion) and a *clothing multiplier* (bra/supportive top = stiffer/damped; loose top = freer). Always add colliders (torso capsule, thigh capsules) or the sim will clip through the body on a sit/crouch.

### 5. Locomotion: natural walks, arm swing, hip sway, foot planting with IK, ground contact, turns, transitions, start/stop

**The walk cycle (the canon).** Four poses per step, mirrored: **Contact** (heel strikes first, legs widest, shoulders/hips tilt toward leading leg) → **Down/Recoil** (weight transfers, knee bends, body lowest, spine flexes) → **Passing** (free leg passes standing leg, hips/shoulders counter-rotate, centre of gravity lowest before rising) → **Up/High point** (push off toes, body highest, trailing leg swings forward). Full cycle 24 frames at 24 fps = 2 steps/sec for a natural walk; centre of gravity traces a slight S-curve side-to-side.
- https://www.adobe.com/in/creativecloud/roc/blog/video/animation-walk-cycle.html
- https://animationexplainers.com/walk-cycle-animation/ — "At 24 frames per second, a natural walk takes about 12 frames per step… If the weight shift, arm swing and head bob don't line up, the character looks like she's floating or limping, even if each body part is right on its own."
- https://spotlightfx.com/blog/walk-cycle-animation-beginners-guide-to-creating-realistic-movement

**Female-gait specifics (apply on top of the canon, do not invent a separate walk):** narrower step width, more hip sway (pelvis rotates ~8–10° vs ~5° male, and lateral sway is larger), elbows slightly out, smaller arm swing amplitude, more vertical bob is *not* wanted — keep bob small and smooth, heel strike softer, toe-off more pointed. All of this is best captured from a female performer in mocap rather than keyframed — that is the point of tracked retargets. Vary by mood: tired = slower, longer Down, less arm swing, forward lean; happy/flirty = bouncier Up, more hip sway, head higher; shy = smaller steps, arms closer to body.

**Foot planting / ground contact — the #1 giveaway.** A planted foot must stay *fixed in world space* until lift-off; any slide reads instantly as fake. Three layers in UE5, in AnimGraph order (order matters):
1. **Distance Matching** (Animation Locomotion Library) — syncs playback speed to actual capsule distance travelled, so starts/stops/lands don't slide.
2. **Orientation Warping** — rotates lower body toward travel direction, counter-rotates spine (tapered list) so she keeps facing the player/camera.
3. **Stride Warping** — scales foot spacing: `StrideScale = LocomotionSpeed / RootMotionSpeed`.
4. **Foot Placement** — locks feet when source foot speed/height is low (per-foot speed curves baked with Motion Extractor), traces each foot to the ground, drops the pelvis so the planted foot reaches.
5. **Leg IK** — *after* warping, pins FK legs to the IK foot positions.
- https://github.com/johan-p/unreal-claude-template/blob/HEAD/.claude/skills/ue-anim-warping-locomotion/SKILL.md — "Feet slide because capsule speed ≠ animation speed → Stride Warping (continuous) or Distance Matching (starts/stops/lands)… Feet float/clip on slopes and stairs → Foot Placement + Leg IK… Leg IK goes AFTER warping"
- GASP 5.7 adds a dedicated **Footplacement Control Rig node** as the first step toward UAF.
  - https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7 (opened live)
- In Blender, the same problem is fixed manually (see §1): lock contact frames, "To Floor", foot-roll.
  - https://cgiacademyhub.com/blog/motion-capture-blender?lang=en

**Turns.** Never rotate the capsule and the mesh together instantly. Real turns: eyes → head → shoulders → hips → feet (a step-turn / pivot step). UE tools: **Orientation Warping + turn-in-place** (a small mocap set: 45°/90°/180° left/right, in place), **Steering** node, and in motion matching the trajectory query naturally picks a pivot clip if your database contains turns — *so capture turns, don't just capture straight walks*. Add a planted-pivot: one foot stays, the other steps around.
- MoveIt! locomotion system lists the same checklist as a product: Turn in Place, Orientation Warping, Speed Warping, Pivoting, Procedural Foot IK and Floor Orientation.
  - https://www.unrealengine.com/marketplace/ja/product/moveit-locomotion-system?sessionInvalidated=true

**Transitions / start-stop.** The hardest 0.5 s in locomotion. Needs, in the database or state machine: idle→walk (weight shift + first step, ~0.3–0.4 s), walk→idle (settle step + weight shift + exhale, *not* a freeze), walk→run, run→stop (2–3 braking steps, torso leans back then settles, hair/breast follow-through), plus **Motion Warping** for montages that must land on a target (sit on a chair, step to a counter — warp the root to the chair). GASP's Smart Object level shows NPCs sitting on benches from multiple approach angles — copy that for her chair/bed/sofa interactions.
- https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7 (opened live)
- https://github.com/johan-p/unreal-claude-template/blob/HEAD/.claude/skills/ue-anim-warping-locomotion/SKILL.md — "Montage must land exactly on a ledge/target → Motion Warping (warp targets)"

**Slope/uneven ground.** Foot Placement + Leg IK (per-foot ground trace, pelvis drop). Slope Warping is explicitly "still in development, don't trust a project to its functionality" — ship Foot Placement + Leg IK instead.
- https://github.com/johan-p/unreal-claude-template/blob/HEAD/.claude/skills/ue-anim-warping-locomotion/references/warping-node-reference.md

### 6. Interaction and response systems: touch/poke, gaze tracking the player, emotion states, attention/awareness, routines, needs/schedules/relationships, ambient life

**Touch / poke — the response loop (best examples: VR Kanojo, VaM, Honey Select 2).**
- *VR Kanojo* (Illusion, Steam): "Put down the controllers and touch her with your 'bare hands' — PC hand tracking… Gently touch her cheek, stroke her hair"; "zero-distance" presence, "from the translucency of her skin and the moisture in her eyes, to the faint sense of her gentle breath… even when you get as close as 0 cm." Scenes: living room / bathroom / kitchen, she tidies a bookshelf, you pull her close, wash her, kiss. The design lesson: **touch is a *location + pressure + duration* input, not a button** — a light cheek touch → glance + smile + lean-in; a hair stroke → eyes close briefly + head tilt; a poke → flinch + look at the hand + giggle/annoyance depending on affection.
  - https://store.steampowered.com/app/2954880/VR%E5%A5%B3%E5%8F%8B_VRKanojo/
- *Virt-A-Mate:* grabbable soft-body (see §4 Naturalis), hand/finger tracking, "every touch will excite your virtual partner" — the response is *graded* by touch (location, firmness, rhythm), not binary, and accumulates into an arousal/affection state that changes breathing, face, and vocalisation.
  - https://vamx.itch.io/vamx
- *Honey Select 2* (Illusion): flagship character-creator + scene studio; "build anyone, then direct the scene"; characters "respond to user interaction, and over time relationships change based on choices and behavior" (secondary summary); VR via community mods; Studio Mode for posing scenes.
  - https://adult-visual-novel.com/en/guides/vr/
  - https://seductiveai.app/blog/best-sex-simulator-games/
- **Implement as:** a touch map (head/hair, cheek, shoulder, arm, hand, waist, hip, breast, buttock — each with a sensitivity + a "welcome" value that scales with affection/mood/context); on touch: (1) *immediate* local reaction — head/eyes snap to the hand (gaze, §2), local spring-bone impulse (see §4), a micro-flinch or lean-in; (2) *emotional* reaction — face preset (surprise → pleasure / annoyance / shyness) + a vocal/breath change (gasp, giggle, sigh); (3) *state* change — affection/arousal ±, and a short *memory* ("she remembers you poked her while she was reading — next time she swats your hand away playfully"). On phone, the "hand" is a touch-drag on screen: map screen drag to a 3D ray, show a soft hand/ripple cursor, and use press-duration as pressure. Never make a touch do nothing — a non-reaction is the fastest way to break presence.

**Gaze tracking the player.** Her eyes/head should find the camera when the player is near/idle, track it as it moves, and break away naturally (§2: 3.3 s locks). Add *attention priority*: player > moving object > sound > idle scan. When the player touches her, gaze goes to the touch point first, then to the player's face. When she is focused on a task (reading, cooking), gaze stays on the task and only flicks to the player on a sound/touch — that *selective* attention is what reads as awareness.
- Unity rigging guide (same principle in UE Control Rig): "An NPC whose gaze follows the player… appears more engaged… head tracking target switches to the player [on approach]."
  - https://blog.arrietty.ca/crafting-believable-npcs-unitys-animation-rigging-unveiled/

**Emotional response states.** Copy TLOU2's architecture at small scale: a single `Emotion` variable (enum + intensity 0–1 + decay) driving face (§3), breath rate, posture (shoulders up = tense, open chest = relaxed), idle choice, and dialogue/gesture choice. States to ship first: neutral, happy, shy/embarrassed, annoyed, tired, aroused, sad, surprised, playful. Transitions are *blended* over 0.3–0.8 s, never snapped; a state can be *masked* (she smiles while annoyed — mouth smiles, eyes don't — the Duchenne distinction in §3). Triggers: touch, gifts, compliments, being ignored, time of day, needs (§ below), random micro-events.

**Attention / awareness.** She should react to things she *wasn't* told to react to: a loud sound → head snap + startle; the player leaving the room → glance at the door, then return to her task after a beat; the player staring → she notices, looks back, comments. This is a lightweight perception system: a stimulus (position + type + loudness) → attention score → if it beats her current focus, gaze/head + a one-shot reaction. GTA V's chaos system is the reference: "Fire a gun near a crowd… Every NPC drops their current task instantly — some run, some scream, some pull out phones."
- https://outscal.com/web-story/gta-v-civilian-ai-system

**Routines / daily life-sim behaviour — the brain.**
- *GTA V:* invisible task schedules; each civilian runs lightweight behaviour trees with stackable goals ("WalkTo → IdleWithProp → ObserveEvent"), area-based trigger zones (beach = joggers/yoga, downtown = suits/phone calls), time-based scheduling (night = bar-goers, sleepers). "They'll complete entire sequences: buy coffee, drink it, throw the cup, sit down. It looks spontaneous but follows a hidden script."
  - https://outscal.com/web-story/gta-v-civilian-ai-system
- *RDR2:* the gold standard for a *single* NPC's day — a farmhand leaves his room 8:00 AM, walks to the sheep yards, works (moving feed/planks) until ~6 PM, saloon 9:35–10:15 PM, home and asleep by 12:15 AM; camp members keep chores/meals/evening gatherings that change by time and weather; stores open/shut on timetables.
  - https://fictionhorizon.com/games-with-npc-schedules-youll-actually-notice/
  - https://www.ofzenandcomputing.com/wp-json/wp/v2/posts/95199 — "I once followed an NPC for 20 minutes, watching them complete their workday, visit the saloon, get into a drunken argument, and stumble home. This wasn't a scripted mission — just the game's systems creating emergent storytelling."
- *Stardew Valley (the cleanest implementable model):* schedules loaded by day-of-week / season / weather / special events / relationship status; NPC follows a path to a destination, performs an end-of-route behaviour, has contextual dialogue; friendship 0–2500 points (10 hearts × 250), gained by talking/gifts/events, lost by neglect/hated gifts; dating at ≥8 hearts (bouquet), engagement at 10 (Mermaid's Pendant), marriage 3 days later; married NPCs help on the farm / make breakfast.
  - https://deepwiki.com/veywrn/StardewValley/3.4-npc-system
- *inZOI (UE5, closest to this project's tech):* 8 needs — hunger, hygiene, toilet, fun, social, energy, sleep, recognition; personality = traits (18, can shift if she repeatedly acts against them) + characteristics (16) + values (10, drift by what she actually does) + preferences (likes/dislikes) + Desired Life/ambitions; Smart Zoi (on-device Mistral NeMo Minitron, NVIDIA ACE) generates inner thoughts, daily schedules, autonomous decisions from 400+ mental elements; karma system (actions → reputation → how others react).
  - https://inzoitips.com/wiki/game/what-is-inzoi/
  - https://thegameswiki.com/inzoi/wiki/inzoi-game-overview
  - https://www.allkeyshop.com/blog/pixel-sundays-inzoi-news-k/
- *The Sims formula (the genre definition):* character creator + home/build + needs/routines + relationships/family + household management + emergent storytelling ("somebody ignored a command, started a fire, fell in love with the wrong person").
  - https://www.g2a.com/news/games-like/games-like-the-sims/?internalsource=g2a.com_buyer.guides_product.page_%2Fde%2Feuro-truck-simulator-2-steam-key-global-i10000006437010
- **Implement as (for one heroine):** a *need* vector (hunger, energy, hygiene, fun, social/affection, comfort, arousal) decaying over time; a *schedule* (wake → breakfast → activity → lunch → activity → dinner → wind-down → sleep, with weekday/weekend variants and weather variants); a *utility scorer* that picks the next activity from (need deficit × personality weight × time-of-day fit × player presence); a *relationship* vector (affection, trust, familiarity, arousal) that gates which activities/reactions are available; and *memory* (a short log of recent player actions that biases the scorer and dialogue). She must do things *when the player is not watching* — the schedule runs on game time, and the player can *catch* her mid-routine.

### 7. What the best references do — per-title cheat sheet

| Reference | What to steal | What *not* to copy |
|---|---|---|
| **TLOU2 (Naughty Dog)** | Systemic face (§3), look-at + saccades, 6-stage breathing, melee/emotion sets that switch to "exhausted" after effort | AAA hand-sculpted 15k poses — replicate the *system*, not the pose count |
| **Horizon Forbidden West (Guerrilla)** | Full performance capture (face+body+hands simultaneously) for dialogue, eyes-lead-head-lead-shoulders, micro-expressions (blink, swallow, look away when lying), skin/eye shaders | Decima motion matching is proprietary; use GASP instead |
| **GTA V / RDR2 (Rockstar)** | Task schedules, behaviour trees, area/time zones, chaos response, NPCs with a full day you can follow | Proprietary RAGE/Euphoria; the *design* (schedules + interruption) is portable, the engine is not |
| **MetaHuman + GASP (Epic)** | 52-ARKit/FACS standard, Live Link Face, Audio2Face, Pose Search motion matching, Mover, Footplacement Control Rig | Full MetaHuman on phone; full Chaos cloth everywhere |
| **Cascadeur (Nekki)** | AutoPosing, AutoPhysics, AI inbetweening for hand-made clips | Not a mocap cleaner for hundreds of clips; use MotionBuilder/Blender for bulk |
| **Honey Select 2 / Koikatsu (Illusion)** | Best-in-class character creator, Studio Mode (pose/scene/camera authoring), relationship-gated responses, huge mod/UGC ecosystem | Anime stylisation, no systemic life-sim brain; HS2 is not a realism reference for face/body |
| **VR Kanojo (Illusion)** | Zero-distance presence, hand-tracking touch, skin/eye shaders, breath, "she is *there*" | Short, linear, no free-roam life-sim; presence tricks are the lesson, not the content |
| **Virt-A-Mate (+ vamX / Naturalis)** | Grabbable soft-body (§4), VR/desktop sandbox, scene/pose authoring, voice-command control ("Change clothes… Dance for me… Touch your breasts") | Desktop/VR-first, heavy CPU/GPU (soft-body off = big perf win); UI complexity is a warning |
| **Wild Life (Adeptus Steve, UE5)** | UE5 flagship adult sandbox: physics-driven animation, free-roam scene editor, 2,500+ animations, pose/camera/partner direction | 9 years in development, story thin, ~$10/mo Patreon for current UE5 build; don't scope like this solo |
| **inZOI (Krafton, UE5)** | UE5 life-sim at scale: 8 needs, 400+ mental elements, Smart Zoi on-device LLM, karma, active jobs | Requires RTX 3060+ for Smart Zoi; on phone, replace LLM with utility + dialogue templates |
| **Stardew / Sims** | Schedules, hearts, gifts, routines that persist across sessions | 2D/pixel or stylised — take the *systems*, not the art |

- Wild Life: https://adult-visual-novel.com/en/sex-simulator-games/ ("Built in Unreal Engine 5 with high-end character models, physics-driven animations, and a free-roam scene editor… The standard everyone else is benchmarked against"); https://thepornmaster.com/reviews/wild-life ("2,500+ animations… Unreal Engine (current build on UE5, with Nanite and World Partition)")
- Horizon mocap: https://www.guerrilla-games.com/read/guerrilla-spotlight-Michel-Lefevre — "adjust the motion capture… to make it more expressive… details range from facial expressions (blinks, mouth shapes) to stronger gestures, body poses, movement of the hands/fingers, slower/faster timing, adjusting the eyes to have proper eye contact"
- VaM voice commands: https://sxvr.com/vamxuserguide/

### 8. Concrete list — things she can DO and ways she can RESPOND

*Drawn from the references above; each item names the source system it copies. "DO" = autonomous or player-directed activities; "RESPOND" = reactions to the player/world. Prioritise the ★ items — they deliver the most aliveness per animation.*

#### A. Daily routine (RDR2 / inZOI / Stardew — she lives even when unwatched)
- ★ Wake up (stretch, yawn, rub eyes, sit up slowly — anticipation + follow-through), make bed, shower/bath, brush hair, get dressed (choose outfit by weather/mood — a *choice* the player can notice and comment on)
- ★ Breakfast: walk to kitchen, pour coffee/tea, sit, eat, drink (GTA's buy-coffee-drink-throw-cup-sit sequence, at home), wash up
- Work/hobby blocks: read a book (page turns, occasional sigh, hair tuck), work on laptop, paint/draw, play an instrument, exercise (yoga/stretching — a full mocap set that also showcases secondary physics), garden/water plants
- ★ Housework with props: tidy bookshelf (VR Kanojo's scene), fold laundry, sweep, wipe a table — prop interaction (reach/grab, §2 controller stack) is what makes a room feel used
- Nap / wind-down: curl on sofa, scroll phone, watch TV (reactions to what's on screen — laugh, gasp)
- ★ Evening: cook dinner (chop/stir/taste — taste = face + sound), eat, bath/shower, change into sleepwear, brush teeth, sleep (breathing slows, occasional murmur/roll over)
- Weather/time variants: shiver when cold, shield eyes in sun, yawn when tired, hurry when late — Horizon-style environmental reactions

#### B. Social / relationship (Stardew hearts / inZOI / Sims)
- Greet the player differently by time apart ("you're back!" vs a sleepy nod), by affection level, and by what she was doing (she finishes her sentence before turning)
- ★ Conversation: listen (nods, backchanneling "mm-hm", eyebrow raises), speak (lip sync + emphasis nods + hand gestures), laugh (full-body: shoulders shake, head back), be shy (look away, hair tuck, smile with eyes down)
- Gifts: receive (surprise → delight → hug / kiss on cheek), remember likes/dislikes, display a gift in the room
- ★ Dates / shared activities: cook together, dance (slow dance = close-proximity locomotion + hand placement), watch a film together (lean on shoulder), walk together (she matches *your* pace — stride warping in reverse)
- Jealousy / missing you: if ignored, she seeks attention (waves, calls your name, stands in your path); if neglected for days, affection decays and greetings cool — Stardew's decay rule
- Milestones (gated by affection/trust): hold hands → hug → kiss → cuddle in bed → sleep together — each a *new* animation set + a new idle (she sleeps facing you)

#### C. Touch & poke responses (VR Kanojo / VaM / Honey Select 2) — graded, not binary
- ★ Head/hair: stroke hair → eyes close, head tilts into hand, soft sigh; ruffle hair → laugh + swat hand away playfully
- Cheek: light touch → glance at hand, smile, lean in; poke cheek → puff cheek / giggle / poke back
- Shoulder/arm: tap → turn head toward you; squeeze → relax shoulder, lean
- Hand: hold → fingers interlace (finger IK), squeeze back; tickle palm → flinch + laugh
- Waist/hip: hug from behind → startle then melt (anticipation: inhale, then relax); tickle → squirm, laugh, push away
- ★ Breast/buttock: soft press → local soft-body deformation (Naturalis Mesh Pressure, §4) + breath catch + face (surprise → pleasure/shyness by affection/mood) + gaze to you; too rough / wrong moment → annoyed face, hand pushes yours away, affection −, she remembers it
- ★ Poke anywhere while busy: she pauses, looks at you, sighs or smiles depending on mood — *never* no reaction; the reaction *type* is the personality
- Kiss: lean-in anticipation (eyes close *before* contact, head tilt), response intensity by arousal/affection, after: dazed smile, lip touch, breath change

#### D. Ambient / attention / awareness (GTA V / RDR2)
- ★ Notice the player entering: glance up, smile, return to task — or drop everything if affection is high
- React to sounds: doorbell, phone ringing, thunder — head snap, startle, investigate (walk to window/door)
- Follow a moving object with her eyes (a bird, the player's hand) — eyes-lead-head (§2)
- ★ Get bored / tired / hungry *visibly*: stomach rumble + hand on belly, yawning + rubbing eyes, sighing — the need system (§6) must be *readable* on the body, not just a UI bar
- Idle play when alone: hum, dance a little while cooking, talk to herself, stretch, check herself in a mirror (a mirror scene is a cheap, high-impact "she is a person" moment)

#### E. Movement & play (locomotion / sandbox)
- ★ Walk/run with mood (see §5), sit/stand/lie transitions from any approach angle (GASP Smart Objects), climb stairs, crouch to pick something up, reach a high shelf (stretch + on-tiptoe)
- Dance (a full mocap set — the single best showcase for hair/breast/cloth physics), spin, jump, splash in water
- ★ Physics sandbox play: poke her and watch her wobble (spring bones), push her gently (she stumbles a step and recovers — a small motion-matching "stumble" clip), dress-up (outfit changes re-tune cloth/spring settings), pose her in a photo mode (Honey Select Studio / Wild Life editor, phone-sized: pose + camera + lighting presets)
- Exercise: yoga, stretching, jogging in place — breathing + sweat (shader) + tired face after

#### F. What makes it *feel* alive — the checklist to test against
1. She is never perfectly still (breath + blink + sway + gaze, §2).
2. Her eyes arrive before her head, her head before her shoulders (§2/§5).
3. Every touch gets a graded reaction within ~100–200 ms (local) and an emotional reaction within ~0.5 s (§6).
4. She has a day you can follow without her (§6, RDR2 test: follow her for 20 minutes — does she *do* a day?).
5. Her face, breath, posture and idle all agree on one emotion at any moment (§3).
6. Her feet never slide and her weight always shifts (§5).
7. Her soft tissue settles *after* she stops, and deforms *when* you press (§4).
8. She remembers the last few things you did (§6, memory).

---

## Recommended build order for this project (phone, Lyra + GASP)

1. **Week 1–2:** Lyra base + GASP locomotion (state machine first, motion matching behind a quality switch) + warping/Foot Placement/Leg IK. One female mocap walk/idle/turn set, retargeted in Blender (Auto-Rig Pro) and cleaned for foot slide.
2. **Week 3:** Procedural life layer (breath/blink/saccade/gaze/head in Control Rig, in the §2 order) + 3 idle variants + weight-shift. This alone is the biggest perceived-lifeness jump.
3. **Week 4:** Systemic face — 52-ARKit blendshapes, 7 base emotions + ~10 composite states, dialogue tagged with emotion, viseme lip sync (Audio2Face later, on PC only).
4. **Week 5:** Secondary physics — KawaiiPhysics for hair/breast/buttock/skirt; Chaos Cloth for *one* hero dress only; colliders on torso/thighs.
5. **Week 6:** Touch map + graded response + gaze-to-player + emotion state machine.
6. **Week 7+:** Needs/schedule/relationship brain (utility scorer, Stardew-style hearts, inZOI-style 8 needs) + routine activities (cook/read/bath/sleep) + Smart Object sit/lie points. Add Cascadeur for any hand-made transition that feels weightless.

**Phone performance guardrails (from the costs above):** motion-matching selection ~0.25 ms/char vs state machine ~0.008 ms/char — gate motion matching to High quality; KawaiiPhysics is PhysX-free and light, Chaos Cloth is not — one cloth garment max on phone; full MetaHuman face is not a phone asset — use its blendshape *standard* on a lighter rig.

## Could not verify / open questions
- **Honey Select 2 / Koikatsu internals:** Illusion (closed Aug 2023; Illgames handles distribution) publishes no interaction/response system docs. Touch→response behaviour above is inferred from store/review descriptions, not from source code or a design doc.
- **GTA V / RDR2 internals:** Rockstar publishes no AI source. Task/behaviour-tree descriptions are from secondary analyses (Outscal, community NPC-follow videos); the exact task names are illustrative.
- **VR Kanojo hand-tracking latency / exact touch thresholds:** Steam page describes the feature, not its tuning numbers.
- **Phone benchmarks:** no phone measurement of GASP motion matching, KawaiiPhysics, or Chaos Cloth for this exact character was found. The 0.25/0.008 ms figures are PC (UE 5.7, Unreal Insights). Budget on device before committing to motion matching on low-end phones.
- **Horizon "eyes lead / convergence" details:** the Guerrilla spotlight confirms mocap adjustment and eye-contact work; the precise look-at/convergence implementation is from a secondary summary and should be treated as design guidance, not a quoted spec.
- **Lyra + GASP merge:** the devlog path for Lyra animations is documented, but a clean Lyra→GASP merge for a *female* heroine (different skeleton proportions) still needs a retarget pass and a female locomotion dataset — GASP's default dataset is male-presenting.

## Sources
All read 2026-11-06. `verified live` = page opened and read in full; `index` = search-result text.

- **Motion matching / GASP (verified live):** https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7
- **State machine vs motion matching cost (index):** https://forums.unrealengine.com/t/state-machine-vs-motion-matching-demo-performance-analysis-share/2721152
- **Motion matching + Lyra setup (index):** https://unreal-mmo-dev.com/2024/06/10/devlog-58-how-to-add-the-new-motion-matching-to-our-ue5-project/
- **Motion matching principles (index):** https://grokipedia.com/page/Motion_Matching
- **UE5 AnimBP / IK Retargeter / Linked Layers (index):** https://mocaponline.com/blogs/mocap-news/unreal-engine-5-animation-blueprint
- **Blender mocap cleanup / Auto-Rig Pro (index):** https://cgiacademyhub.com/blog/motion-capture-blender?lang=en ; https://mocaponline.com/blogs/mocap-news/blender-motion-capture-guide ; https://www.foxrenderfarm.com/share/how-to-do-motion-capture-in-blender/ ; https://rebusfarm.net/blog/how-to-do-motion-capture-in-blender-quick-guide
- **Mocap cleanup cost / MotionBuilder (index):** https://encyclopedia.ambient.tech/articles/game_animation_techniques.html ; https://mocaponline.com/blogs/mocap-news/3d-animation-software-comparison
- **Animation layers / additive (index):** https://www.laser247idnumber.com/how-game-animation-systems-work-behind-the-scenes/
- **TLOU2 systemic face (verified live):** https://blog.playstation.com/2020/08/28/the-story-behind-the-last-of-us-part-iis-staggeringly-realistic-in-game-character-facial-animation/
- **TLOU2 systemic face corroboration (index):** https://www.vg247.com/the-last-of-us-part-2-facial-animations
- **MetaHuman / ARKit / FACS (index):** https://www.realtime-avatars.com/learn/metahuman ; https://medium.com/@Jamesroha/metahuman-5-6-5-7-pipeline-reference-170d302b078e
- **Audio2Face / lip sync (index):** https://arxiv.org/html/2506.13477v1 ; https://forums.unrealengine.com/t/making-metahuman-speech-feel-alive-beyond-the-lips-tips-for-blending-a2f-lipsync-with-facial/head-motion/2742206
- **Blink / saccade science (index):** https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2022.758138/pdf ; https://www.mdpi.com/1995-8692/2/2/11 ; https://github.com/expertvagabond/thot-pocket/blob/HEAD/RESEARCH.md
- **Procedural controller stack (index):** https://lira.epac.to/DOCS-TECH/ICT%20USC%20Publications/Building%20a%20Character%20Animation%20System.pdf
- **Micro-movement / idle (index):** https://heroturko.cz/3d-models/1180269-microdrive-g8-procedural-animation.html ; https://www.framesprite.com/guides/sprite-idle-blink-breathing-animation-variants ; https://blog.arrietty.ca/crafting-believable-npcs-unitys-animation-rigging-unveiled/ ; https://github.com/dasilva333/airi/blob/HEAD/docs/design-live2d-autoregressive-motion.md
- **Horizon mocap / eye contact (index):** https://www.guerrilla-games.com/read/guerrilla-spotlight-Michel-Lefevre
- **KawaiiPhysics (verified live):** https://github.com/pafuhana1213/kawaiiphysics/blob/HEAD/README.md
- **VaM Naturalis soft-body (verified live):** https://everlastervr.github.io/docs/naturalis/v1_3/
- **Jiggle / spring-mass (index):** https://boobypillows.com/blog/history-culture/video-games-breasts-jiggle-physics ; https://www.wayline.io/blog/jiggle-physics-implementation-guide
- **Anim Dynamics / Chaos Cloth (index):** https://www.unrealengine.com/blog/unreal-engine-4-11-released ; https://github-wiki-see.page/m/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Physic ; https://forums.unrealengine.com/t/how-do-i-add-animations-to-metahuman-and-tweak-cloth-fitting/2841210
- **Walk cycle (index):** https://www.adobe.com/in/creativecloud/roc/blog/video/animation-walk-cycle.html ; https://animationexplainers.com/walk-cycle-animation/ ; https://spotlightfx.com/blog/walk-cycle-animation-beginners-guide-to-creating-realistic-movement ; https://caveacademy.com/wiki/post-production-shots/animation/animation-training/introduction-to-animation-course/animating-a-walk-cycle/
- **Warping / foot placement (index):** https://github.com/johan-p/unreal-claude-template/blob/HEAD/.claude/skills/ue-anim-warping-locomotion/SKILL.md ; https://github.com/johan-p/unreal-claude-template/blob/HEAD/.claude/skills/ue-anim-warping-locomotion/references/warping-node-reference.md
- **GTA V ambient AI (index):** https://outscal.com/web-story/gta-v-civilian-ai-system
- **RDR2 routines (index):** https://fictionhorizon.com/games-with-npc-schedules-youll-actually-notice/ ; https://www.ofzenandcomputing.com/wp-json/wp/v2/posts/95199
- **inZOI needs / Smart Zoi (index):** https://inzoitips.com/wiki/game/what-is-inzoi/ ; https://thegameswiki.com/inzoi/wiki/inzoi-game-overview ; https://www.allkeyshop.com/blog/pixel-sundays-inzoi-news-k/
- **Stardew schedules / hearts (index):** https://deepwiki.com/veywrn/StardewValley/3.4-npc-system
- **Sims formula (index):** https://www.g2a.com/news/games-like/games-like-the-sims/?internalsource=g2a.com_buyer.guides_product.page_%2Fde%2Feuro-truck-simulator-2-steam-key-global-i10000006437010
- **VR Kanojo (index):** https://store.steampowered.com/app/2954880/VR%E5%A5%B3%E5%8F%8B_VRKanojo/
- **Honey Select 2 / Koikatsu / VaM (index):** https://adult-visual-novel.com/en/sex-simulator-games/ ; https://adult-visual-novel.com/en/guides/vr/ ; https://seductiveai.app/blog/best-sex-simulator-games/ ; https://vamx.itch.io/vamx ; https://sxvr.com/vamxuserguide/
- **Wild Life UE5 (index):** https://thepornmaster.com/reviews/wild-life
- **Cascadeur (index):** https://aisotools.com/blog/cascadeur-review-2026 ; https://aiquiks.com/ai-tools/cascadeur ; https://gamedevaitools.com/tools/cascadeur/ ; https://www.awn.com/news/cascadeur-ships-20262-animation-layers-and-3-new-languages
- **12 principles (index):** https://www.fantasticcartoon.com/twelve-principles/ ; https://qdstaff.com/the-12-principles-of-animation/
