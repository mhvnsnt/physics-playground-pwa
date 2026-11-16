# Other methods and things we will need for Physique Lab
## Research only — nothing in this file is wired yet

**Date:** 2026-11-03
**Ordered by:** Jay, ~13:22, "Research other methods and things like that we will need for what we are building and tell me them all."
**Plain-language rule for this whole file:** every method is explained in everyday words first. The technical name is there so Jay (or a worker) can find it again. Adult/mature content is system numbers only — no graphic detail anywhere in this file.

**What this is NOT:** this is not a build, not a wiring claim, and not a shopping list. Wiring any item below needs Jay's pick for that item, and a licence check at pull time. Paid items are flagged PAID and are never bought without Jay. No commercial game code, model, animation, or art file is copied, and no leaked material is used.

**Already in use, so NOT repeated as "new" (for reference only):** Peanar-style cloth-sim + Surface Deform (Blender, GPL, built into Blender), Verlet/XPBD jiggle numbers, Wiggle Bones 1.1.2 (Blender, GPL-compatible addon), MediaPipe PoseLandmarker (Apache 2.0), Blender 5.2 rigging (GPL), Three.js r147 (MIT), Lyra UE-Only skeleton (Unreal licence, engine only), Godot (MIT), Ren'Py (MIT), Jolt Physics (MIT).

**How to read each table:** `Phone?` = does it run well on a phone in the app (Three.js/WebGL), or is it a Blender/offline-only step? `Blender?` = does it work inside Blender? `In use?` = already wired in Physique Lab today. `Next step` = the first concrete step if Jay picks it.

---

## 1. Deformation — making bodies squash, jiggle, poke, and spring back

Deformation is the whole reason a poke looks alive instead of stiff. The trick in every method below is the same idea: keep a simple, cheap "driver" shape that does the hard physics, and let the pretty, detailed body follow it — or keep the body itself springy with numbers that settle instead of exploding.

| Method | Plain words: what it does | When to use it | Licence / cost | Phone? | Blender? | In use? | Next step |
|---|---|---|---|---|---|---|---|
| Lattice deform | Put the body (or one area) inside a soft box with a few control points. Move the box points, the body bends and squashes smoothly. | Broad, smooth squash and stretch of a whole area — belly, butt, torso — before you need fine detail. | Built into Blender, GPL, free | No — bake it to animation first, then play the baked clip on the phone | Yes | No (planned as a cage option) | Build one lattice per area on Kiriko, bake a poke test, compare with cloth method |
| Mesh Deform cage | Like a lattice, but the cage is a rough copy of the body itself, so it hugs the shape better. Move the cage, the body follows. | When a box lattice is too crude for curvy areas, but you still want one simple driver. | Built into Blender, GPL, free | No — bake first | Yes | No | Make a low-poly cage copy of Kiriko's belly area, bind, poke test |
| Surface Deform (Peanar method, already in use) | The pretty body follows a second, simpler mesh. That second mesh does the cloth simulation, the pretty one copies it. | The main poke/deform method. One area at a time, one vertex group per area. | Built into Blender, GPL, free | No — bake the result to a clip, play clip on phone | Yes | YES — in use | Extend per area per model; see the deformation job running now |
| Cloth physics | Treats a mesh like fabric: it bends, folds, drapes, and reacts to a hand or prop pushing it. | The simulation mesh in the Peanar method, plus clothes, hair, and soft props. | Built into Blender, GPL, free | No — bake first | Yes | YES — as the sim mesh | Tune cloth stiffness/damping per area; record numbers per character |
| Soft Body physics | Treats a mesh like jelly: it wobbles, keeps its volume, and springs back. | Whole soft areas when you want wobble without a separate cloth mesh. Heavier than cloth, use sparingly. | Built into Blender, GPL, free | No — bake first | Yes | No | Test soft-body on a simple sphere, then on one Kiriko area, measure frame cost |
| Collision physics | Makes a hand, prop, or floor solid so it pushes the body instead of passing through it. | Every poke, every prop touch, every floor contact. Without it, deformation looks fake. | Built into Blender, GPL, free | Runtime equivalent: capsule/sphere colliders in code, not Blender's solver | Yes (bake); phone uses code colliders | Partly — Blender collision in tests; phone uses code colliders | Keep both: Blender collision for baked clips, code colliders for live touch |
| Pressure (soft-body pressure) | Inflates a closed mesh like a balloon, so it holds its shape and pushes back. | Keeping a soft area full and round while it is poked, instead of collapsing flat. | Built into Blender, GPL, free | No — bake first | Yes | No | Test pressure on a belly proxy; check it does not blow up at high poke force |
| Armature + corrective shape keys | The bones move the body; extra "fix" shapes kick in at extreme poses (bent elbow, squashed hip) so the skin does not pinch or collapse. | Every rigged character, at elbows, knees, shoulders, hips, and chest. This is basic rig quality, not a luxury. | Built into Blender, GPL, free | Yes — shape keys ship in glTF as morph targets | Yes | Partly — some models have shape keys; corrective drivers not yet systematic | Audit each favorite for missing corrective keys at elbow/knee/hip, add where pinching shows |
| Shrinkwrap | Pulls one surface onto another, like skin hugging a bone, or clothes hugging a body. | Clothes fitting, accessories sitting on skin, and keeping a sim mesh close to the real body. | Built into Blender, GPL, free | No — bake/fit offline | Yes | No | Use for wardrobe fitting (see Section 8) |
| Smooth Corrective | Smooths out pinches after the bones move, without changing the pose. | Quick cleanup after any pose that creases the skin. | Built into Blender, GPL, free | No — bake first | Yes | No | Add after armature in the modifier stack on test models, check it does not wash out detail |
| Laplacian Deform | You pin a few anchor points and drag the rest; the mesh bends smoothly and keeps its local detail. | Hand-shaping a pose or a soft area when you want to drag it with a mouse, not simulate it. | Built into Blender, GPL, free | No | Yes | No | Use for one-off pose fixes, not for live phone play |
| Laplacian Smooth | Gently smooths a noisy surface while keeping its overall shape. | Cleaning up a scanned or rough mesh before rigging. | Built into Blender, GPL, free | No | Yes | No | Only on source cleanup, never on a finished character without a backup |
| Warp | Bends part of a mesh between two control objects, like pulling taffy. | Stylised stretch, tails, and exaggerated squash for cartoon-ish characters. | Built into Blender, GPL, free | No — bake first | Yes | No | Low priority; use only for stylised characters |
| Hook | Attach some mesh points to an empty or bone, so dragging that control drags the skin. | A simple, cheap poke or pull handle for one spot. | Built into Blender, GPL, free | No — bake first | Yes | No | Use as a quick poke handle in Blender tests before building a full sim |
| Cast | Pushes a mesh toward a sphere, cylinder, or box shape. | Rounding out an area, or making a soft area more ball-like. | Built into Blender, GPL, free | No — bake first | Yes | No | Low priority; mostly a shaping tool |
| Simple Deform (twist/bend/taper/stretch) | Twists, bends, tapers, or stretches a mesh along an axis. | Quick shaping and stylised motion; also a cheap way to fake a squash in a baked clip. | Built into Blender, GPL, free | No — bake first | Yes | No | Use in baked clips only |
| Dynamic Paint | Paints a "wet" or "pressed" map where two objects touch, so you can see — and drive — exactly where contact happened. | Showing contact, driving a blush/flush colour, or driving a deformation weight where a hand lands. | Built into Blender, GPL, free | No — bake the painted map | Yes | No | Test dynamic paint as the contact detector for poke reactions |
| Fluid (system parameters only) | Simulates liquid: amount, thickness, spread, drying. In Physique Lab this is numbers and surface parameters only, never a rendered graphic detail. | The fluid parameters already in the physics system (amount, viscosity 0.2–0.9, spread, drying). | Built into Blender, GPL, free | Parameters only, in code | Yes (offline sim) | Partly — parameters exist, rendered particles not done | Keep as parameters; do not render fluid particles until Jay asks for that specific proof |
| XPBD (Extended Position Based Dynamics) | A modern physics recipe: move points, then fix stretch and volume step by step, so cloth and soft bodies stay stable even with big pushes. | The live/on-phone physics target, because it is stable and fast. | Open methods (published papers); Jolt and other open engines implement it, MIT/Apache — check per engine | YES — this is the phone-side solver to build toward | No (Blender uses its own solvers) | Partly — XPBD numbers exist in code (12 / 0.12 / 0.8) | Finish the phone XPBD solver from the physics-rugged code; test with poke input |
| Verlet integration | An older, simple spring recipe: remember where a point was, move it by its speed, pull it back with a spring. Cheap and bouncy. | Jiggle chains (breast, butt, thigh, belly) in baked clips — already the project's jiggle method. | Public method, free | Yes — cheap enough for live jiggle in code | Yes (scripted bake) | YES — jiggle chains | Tune per character; never auto-apply without Jay preview per character |
| Position Based Dynamics (PBD) | The family XPBD comes from: fix positions directly instead of forces, so it rarely explodes. | Cloth, hair, and soft areas in a game engine. | Public method, free | Yes | Via engines | No | Use via Jolt/Unreal, not by hand-coding a new solver |
| FEM soft tissue (Finite Element Method) | Cuts a soft area into tiny blocks and simulates each block squashing, like real flesh. Most realistic, most expensive. | Research reference and offline hero shots only — far too heavy for a phone in real time. | Public method; open implementations vary — check licence per library | NO — too heavy for phone | Offline only, with a library | No | Study only; do not promise FEM on a phone |
| Muscle systems | Bones drive muscle shapes that bulge and slide under the skin. | Realistic arms, legs, and torso when a character flexes or moves hard. | Built into some rigs; standalone systems are often paid — flag before buying | Baked muscle shapes yes; live muscle sim no | With a muscle rig | No | Use muscle *shape keys* (bulge on flex) as the cheap version; live muscle sim is out of scope for phone |
| Skin sliding | Skin slides a little over muscle and bone instead of stretching like rubber. | Making shoulders, elbows, and hips look real in motion. | Technique, free; tools vary | Via corrective keys, yes | Via keys/drivers | No | Add sliding as corrective keys at shoulder/hip; measure, do not guess |
| Spring bones / jiggle bones | Bones with a spring attached, so they lag, overshoot, and settle after the body moves. | Hair, tails, ears, and soft areas in a game engine, live. | Technique, free; Wiggle Bones (Blender) is the bake tool | Yes — in engine code (Unreal spring controllers, Three.js spring code) | Via Wiggle Bones bake | Partly — Wiggle bake proven on a test chain only | Bake per character with Wiggle, preview per character, never auto-apply |
| Volume preservation | A rule, not a tool: when you squash one way, the area bulges another way, so it does not lose volume like a deflating balloon. | Every deformation method above must obey it, or bodies look wrong. | Rule, free | Yes — enforce in solver limits | Yes — enforce in bake | Partly — in physics limits (±10% volume) | Keep as a check on every new deformation test |

**What does NOT help, plainly:** real-time FEM on a phone; live Blender cloth/soft-body inside the phone app (Blender does not run on a phone — bake it); and any "one-click real flesh" addon that promises FEM on mobile — that is marketing, not a phone method.

---

## 2. Animation — making characters move like people, not puppets

| Method | Plain words: what it does | When to use it | Licence / cost | Phone? | Blender? | In use? | Next step |
|---|---|---|---|---|---|---|---|
| Video mocap (what we do now) | Film a person, track their joints frame by frame, and copy that motion onto a character. | Real walks, struts, dances, and gestures from Jay's videos. | Our own pipeline, MediaPipe Apache 2.0, free | Played as baked clips, yes | Yes — retarget in Blender | YES — tracking + 1 retarget so far | Keep going; never call tracking data a playable clip |
| Phone-camera mocap | Use the phone's own camera to track a person's pose live, and drive a character with it. | Live mirror mode, if Jay ever wants it. Needs camera permission and a clear, well-lit view. | MediaPipe / MoveNet, Apache 2.0, free | Yes, with permission | No | No — documented only, not wired | Only if Jay asks; permission wording + on/off first, live tracking second |
| Suit mocap (Rokoko, Xsens, etc.) | A person wears a sensor suit; the suit records exact joint motion. Best quality, highest cost. | Only if Jay ever buys/rents a suit — not needed while video mocap works. | Hardware + software, PAID, prices vary — never buy without Jay | Played as clips, yes | Imports FBX/BVH, yes | No | Do not buy; video mocap is the free route |
| AI pose estimation (2D → 3D) | AI guesses a 3D pose from a flat video, even when a limb is hidden for a moment. | Filling gaps in video mocap, and getting depth from a single camera. | MediaPipe (Apache 2.0), OpenPose (check licence per version), MMPose (Apache 2.0) — check per tool | Played as clips | Yes — as tracked data | Partly — MediaPipe pose only | Test MMPose/OpenPose on one failed video before claiming it fixes tracking |
| Retargeting — bone mapping | Copy motion from one skeleton to another by matching named bones (hips → hips, knee → knee), even when bone counts differ. | Every mocap clip, every Mixamo/CC0 clip, onto every character. | Technique, free; tools: Blender built-in, Auto-Rig Pro Remap (PAID, see Section 3) | Baked clips, yes | Yes | YES — spine/hips/legs on Kiriko v01; arms still owed | Finish arms, then Jessy, Qhala, Adri, in that order |
| IK / FK (Inverse / Forward Kinematics) | IK: move a hand or foot, the arm/leg bends to follow. FK: rotate each joint by hand, the limb follows the chain. | IK for hands/feet on the ground and props; FK for authored, stylised motion. | Built into Blender and engines, free | Yes — in engine | Yes | Yes — limbs are IK-driven on several rigs | Keep IK for feet/hands, FK for authored upper-body where it reads better |
| Root motion | The character's hips/root actually travel through space in the clip, instead of walking in place. | Walks that travel across the town, not treadmill walks. | Technique, free | Yes — in clips | Yes | No | Bake root motion into travel walks; keep a walk-in-place version too |
| Loop cleaning | Make the first and last pose match, and the speed match, so a walk loops without a jump or a hitch. | Every looped idle and walk. A bad loop is instantly visible. | Technique, free | Yes — in clips | Yes | Partly — loop rule exists, not yet applied to all clips | Apply first=last pose AND velocity to every looped clip before calling it done |
| Motion matching | Instead of playing one clip, the engine picks the best next pose from a library by matching where the body is going. | Smooth, responsive game movement in Unreal; heavy to set up, best in Unreal, not in the phone PWA. | Technique, free; Unreal Motion Matching plugin is engine-only | Unreal only, not PWA | No | No | Unreal lane only; do not promise it in the PWA |
| Procedural walk / idle / breath | Build motion from rules: legs step, arms swing opposite, chest breathes on a 4-second loop, weight shifts side to side. | Idles, breathing, and filler motion when no mocap clip fits — and as the base under every clip. | Our own code, free | Yes — cheap, live | Yes — as authored keys | Partly — AUTHORED_LIFE demos exist; they are demos, not finished walks | Keep procedural as the base layer; real mocap on top for hero walks |
| Secondary motion | The soft, lagging motion after the main motion: hair swings after a head turn, soft areas settle after a step. | Everything that makes motion feel alive instead of stiff. | Technique, free | Yes — springs in code | Yes — Wiggle/Verlet bake | Partly — lag/settle keys only in demos | Bake real secondary motion per character; do not fake it with root-bob alone |
| Cloth sim bake | Simulate clothes/hair in Blender, bake the result to the clip, play the baked clip on the phone. | Dresses, skirts, long hair, capes — anything that should flow. | Built into Blender, GPL, free | Baked clips, yes | Yes | No | Bake one skirt/hair test on Jessy or Kiriko before promising flowing clothes |
| Facial mocap / blendshapes | Record a face (camera or markers) and copy it to face sliders; or hand-animate those sliders. | Expressions, talking, reacting. | ARKit blendshape set is an Apple standard (52 shapes); tools vary — check per tool | Yes — morph targets in glTF | Yes — shape keys | Partly — shape keys exist on several models; facial mocap not wired | Build a standard face slider set per character (see below) |
| ARKit-style face sliders (52 shapes) | A standard list of face moves: brow up/down, eye blink, jaw open, mouth smile/frown, cheek puff, tongue out, and so on. | One shared face control set across all characters, so expressions work the same everywhere. | Apple ARKit standard, free to implement as sliders | Yes — morph targets | Yes — shape keys | No — not standardised yet | Map each character's face keys to the 52-slider list; report which sliders each character is missing |
| Lip sync | Match mouth shapes to spoken words, either by hand or with an audio tool. | Talking, voice lines, and sing-along clips. | Tools: Rhubarb Lip Sync (open, check licence), Papagayo (GPL) — check per tool | Baked clips, yes | Yes | No | Only after voice lines exist; lip sync with no audio is wasted work |
| Eye tracking / gaze | Eyes look at a target (camera, another character, a prop) and blink on a natural rhythm, instead of staring blankly. | Life-sim, conversation, and photo mode — eyes sell "alive" more than any other single thing. | Technique, free; phone eye tracking needs camera permission | Yes — gaze code, cheap | Yes — as keys | Partly — gaze/blink parameters exist in physics code | Wire gaze targets (camera, character, prop) + blink 15–20/min into the live mini |
| Blink | Eyelids close briefly, on a natural rhythm, faster when surprised, slower when relaxed. | Every live character, always. | Technique, free | Yes | Yes | Partly — blink verified on Qhala frame 37 | Add blink to every live mini; never ship a live character that never blinks |

**What does NOT help, plainly:** buying a mocap suit while video mocap is still unproven on the failed videos; AI "motion from text" tools that invent a walk with no real reference (they look floaty and wrong, and you cannot fix a bad AI walk by tuning); and lip sync before there is any voice audio to sync to.

---

## 3. Rigging — the skeleton and controls that let a character move

| Method | Plain words: what it does | When to use it | Licence / cost | Phone? | Blender? | In use? | Next step |
|---|---|---|---|---|---|---|---|
| Own rig first (Jay's rule) | Use the rig that came inside the character's own file, not another character's rig. | Always, for every SmutBase/collected model. | Per-model licence, recorded per file | Yes — baked/exported | Yes | YES — rule in force | Keep enforcing; record no-rig files plainly with a next step |
| Rigify (built into Blender) | You place a simple "metarig" of bones, Blender builds a full animator's rig with IK, FK, and controls. | New characters with no rig, and for rebuilding a broken rig. | Built into Blender, GPL, free | Exported deform bones, yes | Yes | YES — several models already use Rigify | Use for no-rig models only; never re-rig a model that already has a good own rig |
| Auto-Rig Pro | A paid addon that auto-places bones, builds a face rig, retargets mocap, and exports to engines. The most complete Blender rigging addon. | Only if Jay buys it later, for fast rigging + retargeting in one tool. | PAID — about $25 Lite / $50 Full on Superhive (2026 listings; GPL licence on the code, but the product is sold) — DO NOT BUY without Jay | Exported rigs, yes | Yes | No | Flag as a future buy only; Rigify covers the same jobs for free, slower |
| Auto-Rig Pro: Quick Rig | Turns an existing skeleton (Mixamo, Daz, VRoid) into an Auto-Rig Pro control rig, keeping its weights. | Only with Auto-Rig Pro bought. | PAID — about $12.50, needs Auto-Rig Pro | Exported rigs, yes | Yes | No | Do not buy separately; it does nothing without Auto-Rig Pro |
| Diffeomorphic Daz Importer | Imports Daz Genesis figures (owned figures only) into Blender with rig, morphs, and materials. | Jay's owned Daz figures, private use only, never redistributed. | GPL v2.0 or later, free (the addon); Daz figures themselves are under Daz's licence, owned figures only | Exported rigs, yes | Yes | YES — install passed; owned-figure blocker removed | Use only for figures Jay owns; never share a Daz product |
| Daz to Blender Bridge (official Daz tool) | Daz's own bridge to Blender, for owned figures. | Alternative to Diffeomorphic for owned figures. | Free tool; Daz figures under Daz licence, owned only | Exported rigs, yes | Yes | No | Try only if Diffeomorphic fails on a specific owned figure |
| MPFB (MakeHuman Plugin for Blender) | Generates a new human body in Blender with sliders for shape, age, and proportions, and a rig. | Generating new base bodies, and the "thick female" base in the primaries list. | CC0 system assets, free | Exported rigs, yes | Yes | Partly — MPFB system assets downloaded (268 MB) | Finish one MPFB thick female generation, rig it, and prove it moves |
| Mixamo (Adobe) | Free auto-rigger for biped humans, plus a large free animation library. | Getting a quick rig + clips for a biped test character. NOT for anthro animals (bipeds only, wings/tails may fail). | Free with an Adobe ID; characters/animations royalty-free for projects including games, but you must NOT resell or share the raw files — re-check the Adobe FAQ at pull time | Baked clips/rigs, yes | Via FBX + community Mixamo Rig extension (GPL) | No | Check FAQ at pull time; use clips only, never Mixamo stock characters as Physique Lab characters (Jay's rule: SmutBase/collected only) |
| Mixamo Rig extension (community) | Rebuilds Adobe's Blender control rig for Mixamo characters, one-click IK rig + bake. | If a Mixamo clip is ever used, this is how it plays nicely in Blender. | GPL, free | Baked, yes | Yes (Blender 4.2–5.4 per community notes) | No | Only if a Mixamo clip is picked |
| Humanoid rigs (standard) | A standard bone layout (hips, spine, chest, head, arms, legs, fingers) shared across characters, so clips retarget cleanly. | Every new rig; the reason retargeting works at all. | Standard, free | Yes | Yes | Partly — varies per model | Map every favorite's bones to a standard list; report the gaps per character |
| Facial rigs | Extra bones and sliders for the face: brows, lids, lips, jaw, tongue, cheeks. | Expressions and lip sync. Without a face rig, a character can move but cannot act. | Built into Rigify/Auto-Rig Pro; hand-built otherwise, free | Morph targets, yes | Yes | Partly — face shape keys exist on several models | Standardise the 52-slider face set (Section 2) per character |
| Corrective drivers | Small rules: "when the elbow bends past 90°, turn on this fix shape by this much." | Fixing pinches automatically, instead of hand-fixing every pose. | Built into Blender, GPL, free | Baked, yes | Yes | No | Add drivers for elbow, knee, shoulder, hip on one character first, prove it, then roll out |
| Weight painting tools | Paint how much each bone pulls each part of the skin, so the skin follows the right bone. | Fixing any rig where the skin pulls wrong (pinched waist, collapsing shoulder). | Built into Blender, GPL, free; Voxel Heat Diffuse Skinning is PAID (~$30) — do not buy without Jay | Baked weights, yes | Yes | Yes — Blender weight tools in use | Use Blender's built-in weight tools; paid voxel tool only if Jay picks it |
| Bone count budget | A rule: keep the deform bones the phone must move under a budget (roughly under 200 for a phone mini, more is fine for a hero character on a good phone, but every extra bone costs speed). | Every phone GLB export. A 1,463-bone rig is fine in Blender and far too heavy to animate live on a phone without pruning to deform bones only. | Rule, free | YES — this is a phone rule | Yes — prune on export | Partly — phone GLBs already prune to deform bones in some cases | Set a per-character phone bone budget and record it in the profile; never ship a full 1,463-bone rig to the phone |

**What does NOT help, plainly:** re-rigging a character that already has a good own rig (it breaks textures, weights, and shape keys for no gain); and buying Auto-Rig Pro while Rigify + the own-rig rule already cover the work.

---

## 4. Rendering and phone performance — making it look good and run fast on a phone

| Method | Plain words: what it does | When to use it | Licence / cost | Phone? | Blender? | In use? | Next step |
|---|---|---|---|---|---|---|---|
| Three.js (WebGL) | The 3D engine inside the phone app (the PWA). Draws the world, characters, and menus in the browser. | The whole phone app. | MIT, free | YES — this is the phone renderer | No (Blender exports to it) | YES | Keep; upgrade only when a new Three.js version is proven stable with our GLBs |
| glTF 2.0 | The file format for phone models: mesh + rig + animation + materials in one file, made for the web. | Every phone model. | Open standard (Khronos), royalty-free | YES | Export from Blender, yes | YES | Keep as the only phone model format |
| Draco compression | Squeezes mesh data much smaller (often 5–10× smaller) so phone models download and load faster. Costs a little CPU to unpack. | Big phone models where download size matters more than unpack speed. | Apache 2.0 (Google Draco), free | Yes, with a decoder | Via exporter, yes | No | Test Draco on one large phone GLB; measure load time vs. unpack time on a phone |
| meshopt compression | Squeezes meshes and animations for fast streaming decode — less squeezing than Draco, much faster to unpack, better for animation. | Phone models with animation, where Draco's unpack cost would stutter playback. | MIT (meshoptimizer), free | Yes, with a decoder | Via exporter, yes | Partly — meshopt phone GLBs already exist for Kiriko | Make meshopt the default phone compression; Draco only where size beats speed |
| KHR_mesh_quantization | Stores mesh numbers in fewer bits (16-bit instead of 32-bit) to shrink files without a separate decoder. | Small extra saving on top of meshopt, with almost no cost. | Open glTF extension, free | Yes | Via exporter, yes | No | Turn on in the phone export preset and check for visible precision loss |
| KTX 2.0 / Basis Universal textures | Squeezes textures into a format the phone's graphics chip can read directly, so textures load faster and use less memory. | Every phone texture over 1024px. | Open (Khronos/Basis), free | Yes | Via texture tools, yes | No | Convert phone textures to KTX 2.0 at 1024px or 2048px max; keep 4096px masters offline only |
| LODs (Levels of Detail) | Several versions of the same model: detailed up close, simple far away. The phone swaps them by distance. | Town crowds, NPCs, and any scene with many characters. | Technique, free | YES — big phone win | Generate in Blender, yes | No | Generate 3 LODs for one NPC type first; prove the swap is invisible at play distance |
| Texture baking | Bake lighting, shadows, and detail from a heavy Blender scene into flat pictures that the phone just pastes on. | Making a phone model look lit and detailed without real-time lights. | Built into Blender, GPL, free | Yes — baked textures are cheap | Yes | Partly — diffuse bakes tried for Qhala eyes (came out black, discarded) | Bake lighting into phone textures for hero characters; keep a no-bake version for comparison |
| Normal maps | A picture that fakes small bumps and wrinkles on a flat surface, so skin and clothes look detailed without extra geometry. | Every phone character — detail without polygons. | Technique, free; maps baked in Blender | Yes | Yes | Partly — some models ship with normal maps; one Jessy map is missing (author's local path) | Bake normal maps for any character missing one; record the missing Jessy map as known, not new |
| PBR materials (Principled) | A standard way to describe skin, cloth, and metal: colour, roughness (shiny vs. dull), and metalness, so it looks the same in Blender and on the phone. | Every material, everywhere. | Standard, free | Yes — glTF PBR | Yes — Principled BSDF | Yes | Keep PBR as the only material standard; convert any non-PBR material on export |
| Toon / cel shading | Flat colours with hard shadow steps, like a cartoon or anime, instead of smooth realistic light. | Stylised characters, if Jay ever wants a cartoon look for a specific character. | Technique, free | Yes — cheap | Yes | No | Only for a stylised character; never as the default look |
| Draw-call budget | A rule: every separate mesh/material is a separate "draw" the phone must do. Fewer draws = faster. Merge meshes and share materials where you can. | Every phone scene. A character with 30 materials will stutter; the same character with 8 will not. | Rule, free | YES — phone rule | Yes — merge on export | No | Count draw calls per phone scene; set a budget (aim under ~50 per scene) and record it |
| Texture size budget | A rule: phone textures at 1024px (or 2048px for a hero), never 4096px, unless the phone proves it can handle it. | Every phone export. | Rule, free | YES — phone rule | Yes — downscale on export | Partly — Qhala phone file already downscales to 2048px | Make 1024/2048px the export preset; keep 4096px masters offline |
| Bone count budget | See Section 3. | Every phone GLB. | Rule, free | YES | Yes | Partly | See Section 3 |
| Occlusion culling / frustum culling | Do not draw what the camera cannot see (behind a wall, behind the camera). | Town scenes with many lots. | Built into Three.js, MIT, free | Yes | No | No | Turn on in the town scene; measure the gain before claiming it |
| Shadows: baked vs. real-time | Baked shadows are painted into textures (cheap, static). Real-time shadows move with the sun (expensive, dynamic). | Baked for the town and rooms; real-time only for the hero character, if the phone handles it. | Technique, free | Baked yes; real-time sparingly | Yes | No | Bake town shadows; test one real-time shadow on a hero character on a phone before keeping it |

**What does NOT help, plainly:** 4096px textures on a phone; a full 1,463-bone rig shipped to the phone; real-time ray tracing on a phone browser; and any "ultra graphics" setting that only works on a desktop GPU.

---

## 5. World and life-sim — the town, the day, and the people in it

| Method | Plain words: what it does | When to use it | Licence / cost | Phone? | Blender? | In use? | Next step |
|---|---|---|---|---|---|---|---|
| Day / night cycle | The sun moves, light changes, lamps come on at night. | The live world, always. | Our own code, free | Yes | No (app-side) | Partly — clock exists in menus v5 | Wire the clock to actual sun/lamp changes in the town scene |
| Weather | Rain, sun, clouds, wind — changes what characters do and how the world looks. | Town life, after day/night works. | Our own code, free | Yes — cheap effects | No | No | Start with rain + sun only; seasons after that |
| Seasons | Spring/summer/autumn/winter change trees, clothes, and activities. | Long-term life-sim depth. | Our own code, free | Yes | No | No | After weather; one season change test first |
| Needs / moods | Hunger, energy, fun, comfort, and mood, as numbers that go up and down and drive what a character wants to do. | Life-sim core. | Our own code, free | Yes | No | Partly — needs exist in menus v4/v5 life-sim | Tune the numbers so needs change slowly and visibly, not in seconds |
| Relationships that remember | Affection, trust, and loyalty as numbers that change slowly, remember what happened, and decay slowly if ignored. | Life-sim core; the difference between a doll and a character. | Our own code, free | Yes | No | Partly — capped scores exist | Make one relationship change visibly over a played day, and prove it saves |
| Jobs / money / skills | Work earns money, money buys rooms and clothes, practice raises skills. | Life-sim progression. | Our own code, free | Yes | No | Partly — job/money patterns exist | Wire one job + one shop purchase end to end, then more |
| Usable homes / rooms | Rooms you can enter, furnish, and use — bed, bath, kitchen, studio — not just pictures of rooms. | Housing, after the town lots work. | Our own code + Blender-built rooms, free | Yes | Rooms built in Blender | No — lots exist as pads, rooms not yet usable | Build one usable room (House 1 interior) and prove you can walk in it |
| Discoverable town map | A map that starts mostly hidden and reveals lots as you visit them. | Exploration and progression. | Our own code, free | Yes | No | Partly — 7 lot pads exist | Add discovery: a lot reveals only after you visit it |
| Generations / ageing | Characters age, grow, and pass things on over long play. | Very long-term life-sim; low priority until the core loop is fun. | Our own code, free | Yes | No | No | Do not build until needs/relationships/jobs are proven fun |
| Pets / companions | Animals that follow, play, and have their own needs. | After human characters work. | Our own code + animal models (SmutBase/collected only) | Yes | Yes — animal rigs | No | Only with a collected animal model; never a game animal |
| Farming / crafting / shop | Grow, make, and sell things. | Life-sim depth, after jobs work. | Our own code, free | Yes | No | No | One craft (one input → one item) first, then a shop |
| Branching dialogue | Conversations where your pick changes what happens next. | Story and relationships. | Our own code; Ren'Py (MIT) is the reference engine for this | Yes | No | No | Write one branching conversation (3 choices, 2 endings) and play it |
| Chained quests / goals | Small tasks that lead to bigger ones, with rewards. | Giving the player something to do besides wandering. | Our own code, free | Yes | No | No | One 3-step quest chain first |
| Photo mode / gallery | Pause the world, move the camera freely, take a picture, and keep it in a gallery. | Showing off characters and rooms; Jay asked for pictures/video proof, so this is also a tool for him. | Our own code, free | Yes | No | No | Build photo mode into the live world: free camera + capture + gallery |
| Maker / studio mode | Sliders and saved whole looks for making and dressing a character. | Character creation and wardrobe. | Our own code; Godot/creator patterns, MIT | Yes | Sliders in Blender for baking | Partly — maker sliders exist as patterns | Wire maker sliders to a real character and a saved look, then wardrobe |
| Fight / movement practice | A safe place to practice moves, timing, and combos. | If combat ever enters the game; not core to life-sim. | Our own code, free | Yes | No | No | Only if Jay asks for combat; do not build it speculatively |
| Driving / travel / vehicles | Cars and fast travel between lots. | Held: Jay said no vehicles yet unless Lyra already has them — Lyra Starter Game has none, so this stays held. | Held | Held | Held | HELD — do not build | Revisit only if Jay lifts the hold or a Lyra vehicle appears |
| World events / holidays | Special days with special activities and decorations. | Life-sim flavour, after the core loop works. | Our own code, free | Yes | No | No | One event (one day, one activity) after seasons |
| NPC AI | Non-player characters with their own schedules, goals, and reactions. | A town that feels alive without Jay driving every character. | Our own code, free | Yes — simple rules | No | Partly — walking NPCs exist in menus v5 | Give NPCs a simple daily schedule (home → cafe → park → home) |
| Pathfinding (NavMesh / A*) | Characters find their own way around obstacles to a target, instead of walking through walls. | NPCs and player characters moving around the town. | Three.js pathfinding (MIT, community), Recast/Detour (open, check licence) — check per library | Yes — simple grid/A* is cheap | No | No | Start with grid A* on the town ground; NavMesh only if the town gets complex |
| Camera systems: orbit / first-person / god / GTA bounce | Orbit: circle around a character. First-person: see through their eyes. God: free flying camera. GTA bounce: the camera swoops to a picked character in the same world, no reload. | Every view in the app. | Our own code, free | Yes | No | YES — all four exist in menus v5 (god ≠ first-person, kept distinct) | Keep; prove with the headed video (still owed) |
| Save / load | Save characters, relationships, rooms, and progress, and load them back exactly. | Everything — without it, no progress matters. | Our own code, free | Yes — local storage first | No | Partly — save/load patterns exist | Prove one full save/load round trip (character + relationship + room) without loss |

---

## 6. Tools and pipelines — the helpers that make the work faster (or do not)

### Blender addons (open first; paid flagged)

| Tool | Plain words | Licence / cost | Fits | Next step |
|---|---|---|---|---|
| Rigify | Built-in rig builder (Section 3). | GPL, free | Blender | Already in use |
| Wiggle Bones 1.1.2 | Bakes springy jiggle onto bones. | GPL-compatible, free | Blender bake → phone clips | Bake per character, preview per character |
| Diffeomorphic | Daz import (Section 3). | GPL, free | Blender | Owned figures only |
| MPFB | Human generator (Section 3). | CC0 assets, free | Blender | Finish one thick female |
| Mixamo Rig (community) | Mixamo control rig in Blender. | GPL, free | Blender | Only if a Mixamo clip is picked |
| Retargeting tools (Blender built-in, Rokoko Studio free tier, Cascadeur) | Copy motion between skeletons. Cascadeur is a standalone animation tool with a free tier and AI-assisted posing — check its current licence before use. | Blender built-in: GPL, free. Rokoko Studio: free tier + paid. Cascadeur: free tier + paid — check at pull time, never buy without Jay | Blender / standalone → clips | Test Blender built-in retarget first; Cascadeur only if it clearly beats it on a test clip |
| Voxel Heat Diffuse Skinning | Re-skins a mesh to any rig with a voxel heat solve — fixes pinched weights fast. | PAID ~$30 — do not buy without Jay | Blender | Only if Blender's own weights keep failing on a specific model |
| Simply Cloth / Simply Soft (community) | Simpler cloth/soft-body setups than Blender's raw physics panels. | Check licence per addon; several are paid — flag before buying | Blender | Only if raw cloth setup keeps failing |
| Faceit / Face Rig tools | Build a face rig from markers. | Several are paid — flag before buying | Blender | Only if hand-built face rigs prove too slow |
| Animation Layers / NLA tools | Layer motion like video tracks: base walk + wave on top, without destroying either. | Blender NLA is built in, GPL, free | Blender | Use NLA for layering (walk + gesture) instead of overwriting clips |

### Engines and frameworks

| Tool | Plain words | Licence / cost | Fits | Next step |
|---|---|---|---|---|
| Unreal Engine + Lyra (UE-Only) | The big desktop/console engine; Lyra is its sample game skeleton. For the Unreal lane only, never Lyra content into the phone app. | Unreal licence (free to start, royalty after a revenue threshold — private use only here, no revenue); Lyra is UE-Only | Unreal lane, not PWA | Keep as a skeleton/spec lane; no Unreal Editor run claimed until a machine with 16 GB RAM + GPU exists |
| Godot Engine | A free, open game engine, lighter than Unreal, good for 2D and 3D prototypes. | MIT, free | Standalone games, prototypes | Use as a template base for systems (Section: template bases), not as a replacement for the PWA |
| Ren'Py | A free engine for visual novels and life-sim dialogue. | MIT, free | Dialogue/life-sim reference | Use its dialogue/choice patterns as a template; do not port the whole engine into the PWA |
| Jolt Physics | A fast, open physics engine for games (rigid bodies, characters, vehicles). | MIT, free | Unreal/Godot/native; not directly in a browser PWA | Use in the Unreal lane; for the PWA, use the XPBD code (Section 1) |
| Three.js | The phone app's 3D engine. | MIT, free | PWA | Already in use |
| Babylon.js | An alternative web 3D engine, heavier than Three.js, with more built-in game tools. | Apache 2.0, free | PWA alternative | Only if Three.js hits a limit Babylon clearly solves; do not switch speculatively |
| PlayCanvas | A web game engine with an editor, for browser games. | MIT, free | Browser games | Only as a reference; the PWA stays framework-free per Jay's build |

### AI tools — what actually helps, and what does not

| Tool | Plain words | Helps? | Licence / cost | Next step |
|---|---|---|---|---|
| MediaPipe Pose (2D/3D pose from video) | Tracks joints in video. | YES — already the tracking backbone | Apache 2.0, free | Keep; test 3D pose output on one video |
| MMPose / OpenPose | Other pose trackers, sometimes better on occluded limbs. | MAYBE — test before claiming | Apache 2.0 / check per version | Test on one failed video; keep the winner |
| AI upscaling (Real-ESRGAN, etc.) | Sharpens a low-resolution picture or video. | SOMETIMES — for proof pictures and old videos, not for models | Open models vary (BSD/MIT) — check per model | Use only on proof renders, never to "fix" a broken model texture |
| AI inpainting | Fills in a missing part of a picture. | RARELY — for a missing texture patch, with Jay's approval, and never to fake a character | Check per tool | Only for a texture patch, labelled as patched |
| AI motion from text ("make her walk sexy") | Types a sentence, gets a motion clip. | NO — looks floaty, wrong weight, and cannot be fixed by tuning; real mocap or authored motion beats it every time | Varies, often paid | Do not use for hero motion |
| AI voice (TTS) | Reads lines aloud in a chosen voice. | MAYBE — for placeholder voice lines, if Jay wants voice at all | Varies; many are paid/subscription — flag before buying | Only if Jay asks for voice; placeholder voices must be labelled as placeholders |
| AI face/voice cloning of a real person | Copies a real person's face or voice. | NO — do not do this for any real person, ever, in this project | — | Never |
| Aura AI for Unreal | AI help inside Unreal (Jay mentioned it). | UNKNOWN — unproven in this project | Check at pull time | Test on one Unreal task; report honestly whether it helped or not |
| qwenGPU | A research project for running a model on a GPU (already studied as docs + demo). | DOCS ONLY so far — the merged model was not run (needs ~16 GB RAM, VM has 7.7 GB) | MIT / Apache 2.0 (Qwen) | Do not claim it runs until it runs on a machine with enough RAM |

### Video-to-motion tools

| Tool | Plain words | Licence / cost | Next step |
|---|---|---|---|
| yt-dlp + ffmpeg | Downloads a video from a share link and cuts/encodes it. | Public tools, free (yt-dlp is public-domain-ish/Unlicense; ffmpeg is LGPL/GPL) | Already in use for video downloads; failed videos need a Jay-uploaded file or the live-browser route, never repeated yt-dlp retries |
| MediaPipe PoseLandmarker Full | Tracks a full body pose at ~15 fps from video. | Apache 2.0, free | Already in use |
| Blender motion retarget (built-in) | Copies tracked motion onto a character rig. | GPL, free | Already in use, arms owed |
| Rokoko Video (free tier) | Browser video-to-motion, AI pose. | Free tier + paid — check current terms | Test on one failed Facebook video; compare with MediaPipe before adopting |
| Plask / Move.ai (browser mocap) | Browser AI mocap from video. | Free tier + paid/subscription — flag before buying | Test only on a free tier, if at all; never pay without Jay |
| DeepMotion / Animate 3D | AI motion from video, cloud-based. | Paid/subscription — flag | Do not buy while MediaPipe works |

### Audio and voice tools

| Tool | Plain words | Licence / cost | Next step |
|---|---|---|---|
| Audacity | Records and edits sound. | GPL, free | Use for any voice/sound editing |
| Rhubarb Lip Sync | Turns audio + text into mouth shapes. | Open, check licence at pull time | Only after voice lines exist |
| Web Audio API (browser) | Plays sound in the phone app with no addon. | Built into browsers, free | Use for app sounds and voice playback |
| Text-to-speech (browser built-in) | The phone reads text aloud with its own voice. | Built in, free | Use for placeholder voice before any paid voice tool |

---

## 7. Anything else that fits

| Method | Plain words | Licence / cost | Phone? | Blender? | Next step |
|---|---|---|---|---|---|
| Touch interaction (tap / drag / pinch / double-tap) | Tap = poke, drag = orbit, pinch = zoom, double-tap = frame. The phone's whole control language. | Our own code, free | YES — core | No | Already the rule; prove it in the headed video |
| Haptics (phone buzz) | A short buzz when a poke lands, so touch feels physical. | Built into phones (Vibration API), free | Yes — small, cheap | No | Add one short buzz on poke, with an off switch; never buzz without a setting |
| Save / load (Section 5) | See Section 5. | Free | Yes | No | Prove one full round trip |
| Collection | A gallery of characters, props, and looks you have found, with filters. | Our own code, free | Yes | No | Wire collection filters (favorites first, then all) |
| Wardrobe / maker (Section 5) | Dress a character, save the whole look, swap it back later. | Our own code, free | Yes | Baking | Wire one wardrobe swap end to end |
| Photo mode (Section 5) | See Section 5. | Free | Yes | No | Build into the live world |
| Settings / accessibility | Text size, contrast, reduced motion, reduced transparency, colour-blind-safe colours, one-hand mode. | Our own code, free | Yes | No | Add reduced-motion and reduced-transparency first (they already exist as glass fallbacks); text size next |
| Performance profiling | Measure frame rate, draw calls, and memory on a real phone, instead of guessing. | Browser dev tools, free | Yes — on a phone | No | Profile the town scene on a phone once the live link exists; do not claim phone speed before that |
| Automated tests (Node test files) | Small scripts that check the app's logic (menus, physics numbers, loops) without opening a browser. | Our own code, free | No — dev only | No | Already in use (menus v5: 40 passed); keep adding a test per new system |
| Versioning / cache (sw.js) | The app tells the phone "this is a new version, fetch fresh files" so Jay never sees a stale build. | Our own code, free | Yes | No | Already in use (cache v43); bump +1 on every served change |
| Backup / staging rule | Model files, videos, and keys never go into a public repo; only text/code goes in. | Rule, free | — | — | Already the rule; keep enforcing on every push |
| Consent / Stop controls | An always-visible Stop that ends a scene at once, and intensity sliders with a comfort limit. | Our own code, free | Yes — always on top | No | Already the rule; keep on every adult screen, never hidden behind a menu |
| Adult-only gate / private mode | A gate that keeps adult systems private, on-device, and off by default for anyone else. | Our own code, free | Yes | No | Wire the gate before any adult system ships in a served build |
| Prop attach points (measured) | Every prop gets a measured socket on the body (hand, pelvis, mouth, etc.) — measured from the mesh, never guessed. | Our own measurement, free | Yes — in data | Yes — measure in Blender | Measure one prop per character area; record the transform; never guess |
| Environment building (Blender → town) | Build rooms and lots in Blender, export as town pieces. | Blender, GPL, free | As town pieces, yes | Yes | Build one lot (Town Square) as a real in-app scene, not just a source file |
| Cinema 4D conversion | Convert Cinema 4D files (e.g. Mucki's House) to usable Blender files. | Conversion tools vary — check per tool; Cinema 4D files themselves are under their creator's licence | As converted pieces, yes | Yes | Convert one C4D environment, prove it loads in Blender, then wire it |
| Kenney UI (legitimate route) | A free game UI asset pack (CC0) for buttons, panels, and icons — if a free direct download route is found. | CC0, free | Yes | No | Only via a legitimate free route; the earlier hashed-zip route returned an HTML page and was deleted — do not retry it |
| Noto Sans / open fonts | A free, open font for clean menu text. | OFL, free | Yes | No | Use a system font stack in the served app until a font file is cleanly obtained; never ship a font file whose source is unclear |
| Lucide icons | Clean, open icons for menus. | ISC, free | Yes | No | Already vendored (21 icons) |
| Tween / animation easing (tween.js) | Smooth camera and menu motion (ease in/out, bounce) instead of jerky jumps. | MIT, free | Yes | No | Already vendored (tween.js 18.0.0) |

---

## 8. The short list: what to pick first (researcher's suggestion, Jay decides)

If Jay picks only a few, these give the most visible gain for the least new risk, because they build on work already proven:

1. **Cloth-sim + Surface Deform per area, per model** — already the deformation job; finish Kiriko, then Adri, Jessy, Qhala.
2. **Corrective shape keys + drivers at elbow/knee/shoulder/hip** — fixes the pinching that makes rigs look cheap, cheap to bake, ships in glTF.
3. **Standard 52-slider face set** — one face control set for every character; expressions, gaze, and blink then work everywhere.
4. **meshopt + KTX 2.0 + texture/bone budgets for phone GLBs** — the phone will actually run fast, instead of just looking good in Blender.
5. **NPC daily schedules + grid pathfinding + one usable room** — the town stops being a backdrop and starts feeling alive.
6. **Photo mode + save/load round trip** — Jay can prove progress himself, and progress stops being lost.
7. **Rokoko Video free-tier test on one failed video** — the only new mocap tool worth a free test; everything else in mocap is either already in use or paid.

**Explicitly NOT recommended:** real-time FEM on a phone, a mocap suit purchase, AI motion from text for hero walks, Auto-Rig Pro or Voxel Heat purchases while free tools cover the work, any vehicle work while the hold stands, and any commercial game file, model, animation, or code — study only, rebuild in our own code.

---

## Sources checked 2026-11-03

- Blender Manual / Python API — Surface Deform, Lattice, Mesh Deform, Cloth, Collision, Soft Body, and the full modifier list (docs.blender.org).
- Superhive / Blender Market listings via search — Auto-Rig Pro $25 Lite / $50 Full, Quick Rig $12.50, Voxel Heat ~$30 (prices as listed in 2026 search results; re-check at purchase time, never buy without Jay).
- Adobe Mixamo FAQ via search — free with Adobe ID, royalty-free for projects including games, raw files must not be resold/shared; bipeds only.
- Diffeomorphic blog — Daz Importer addons changed to GPL v2.0 or later for Blender Extensions.
- Khronos / Cesium — glTF, Draco (Apache 2.0, Google), meshopt (MIT), KTX 2.0/Basis Universal; Draco typically 5–10× mesh reduction, meshopt favoured for fast streaming decode.
- All other licences in this file are either built into Blender (GPL), published open standards, or marked "check at pull time" where the licence varies by version or vendor. No licence in this file is a substitute for the pull-time check Jay's rules require.

**End of research. Nothing above is wired. Jay picks per item.**
