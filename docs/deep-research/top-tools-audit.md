# Top-Tools Audit — Physique Lab (phone-first Blender / Three.js PWA)

Research child D, 2026-11-04. No push, no purchase, no commercial file copied.
Status vocabulary — read it before the table, because it is the whole point:

- **RESEARCH-ONLY** = researched from fetched pages in this task; no wiring,
  test, or staged file was produced by child D for it. It is not wired.
- **EVIDENCE-SEEN (not re-tested by child D)** = a file or script from other
  project work was found in `~/workspace` during this task and looks relevant,
  but child D did not run it, did not verify its output, and does not certify
  it. The parent must confirm it before anyone calls the tool WIRED.
- **WIRED** = a staged file/test proving it, verified in this task. **Nothing
  in this audit earns WIRED from child D alone** — that is deliberate, not an
  oversight. Claiming WIRED without running the proof would violate the brief.
- **AVAILABLE on this VM** = the binary was found by `which` / `--version`
  in this task. That proves presence on this machine, not integration into
  Physique Lab.

Costs are as fetched on 2026-11-04 and change; re-check a vendor page before
spending anything. "Usable here" means usable in a private, phone-first
Blender/Three.js PWA without copying commercial game files.

## Top 10 for Physique Lab (ranked for this project, phone-first)

| # | Tool | Area | Wired? (child D verdict) |
|---|---|---|---|
| 1 | Blender | Authoring / rigging / soft-body / export master | EVIDENCE-SEEN — Pond Blender-first GLB + audit + build scripts exist in workspace (see table); **not re-tested by child D, and Blender is NOT installed on this VM** |
| 2 | Three.js | Phone rendering / viewer | RESEARCH-ONLY from child D (live PWA is parent's claim, not verified here) |
| 3 | glTF-Transform | Optimise / compress / inspect phone GLBs | RESEARCH-ONLY |
| 4 | meshopt / gltfpack | Geometry + morph + animation compression | RESEARCH-ONLY |
| 5 | KTX2 / Basis Universal | GPU texture compression | RESEARCH-ONLY |
| 6 | Jolt (WASM build) | Rigid-body / soft-body physics in browser | RESEARCH-ONLY |
| 7 | MediaPipe (BlazePose) | Video → pose landmarks, mocap input | RESEARCH-ONLY |
| 8 | Wiggle Bones (Blender) | Baked secondary jiggle motion | RESEARCH-ONLY |
| 9 | CMU Motion Capture Database | Free mocap clips to retarget | RESEARCH-ONLY |
| 10 | ffmpeg (+ yt-dlp as intake pair) | Video processing / download intake | ffmpeg: AVAILABLE on this VM (v8.1.2, checked); yt-dlp: RESEARCH-ONLY — neither is a certified Physique Lab pipeline test from child D |

## Full audit table

### A. Authoring, rendering, engines

| Tool | What it does | Licence | Cost | Usable here? | Status + reason / evidence |
|---|---|---|---|---|---|
| Blender | Full 3D pipeline: modelling, rigging, animation, cloth/soft-body sim, glTF export. The master-authoring tool; everything else derives from it. | GPL (v2-or-later; binaries GPLv3-or-later). What you make with it is yours. | Free, no royalties, no tiers. | Yes — primary. | EVIDENCE-SEEN: `~/workspace/blender-first-work/pond_blenderfirst.glb`, `pond_blenderfirst_audit.json`, `build_pond_blenderfirst.py` exist from other project work. NOT re-tested by child D. Blocking note: `blender` is **not installed on this VM** (`command not found`, checked 2026-11-04) — Blender work must run where Blender exists. Source: https://www.blender.org/about/license/ |
| Three.js | JavaScript 3D library on WebGL/WebGPU; renders the phone viewer, loads GLB, morphs, skins. A rendering library, not a game engine. | MIT. | Free. | Yes — the viewer. | RESEARCH-ONLY from child D. I did not inspect the live PWA code in this task, so I do not certify it wired. Source: https://en.wikipedia.org/wiki/Three.js |
| Unreal Engine 5 | Full AAA engine: rendering, Chaos physics, animation, Sequencer. Industry standard for high-end games. | Proprietary, source-available (EULA). Free for students/hobbyists/most non-games firms under $1M annual gross revenue; games pay 5% royalty only above $1M lifetime gross revenue per product (3.5% under Launch Everywhere with Epic); non-games firms over $1M pay $1,850/seat/year. | Free to start; royalty/seat as above. Nothing bought here. | Partially — as a reference / future port target, NOT as the phone PWA runtime. A UE5 build is not a phone web page; adopting it would replace the PWA, not augment it. | RESEARCH-ONLY. No UE project, staged file, or test from child D. Do not claim UE wiring. Source: https://www.unrealengine.com:443/faq |
| Godot 4.x | Free open-source engine (2D + 3D), GDScript/C#, Vulkan renderer; Jolt integrated (experimental 4.4, default for new 3D projects in 4.6 per fetched reports). | MIT. No royalties, no fees. | Free. | Reference / alternative engine only. Same caveat as Unreal: it is a different runtime from the Three.js PWA. Useful as a licence-clean template base (per project rule: full open-licensed bases only, adapted completely). | RESEARCH-ONLY. No Godot project staged by child D. Source: https://en.wikipedia.org/wiki/Godot_%28game_engine%29 |
| Unity | (Extra found — not in the mandated list, included because the brief asks for "any other top tool".) Full engine, huge asset ecosystem. | Proprietary subscription/royalty terms (not fetched in detail here — check Unity's current terms before any use). | Paid tiers; free tier exists for small creators. | No for the PWA runtime (same engine-replacement caveat); reference only. Also note the project's standing rule: Unreal, not Unity, is the named engine preference. | RESEARCH-ONLY. No Unity work by child D. No source URL claimed for Unity pricing in this audit — deliberately left unverified rather than guessed. |

### B. Physics — soft-body, rigid-body, secondary motion

| Tool | What it does | Licence | Cost | Usable here? | Status + reason / evidence |
|---|---|---|---|---|---|
| Jolt Physics | C++ multi-core rigid-body + collision library; also soft bodies, constraints, character controllers, vehicles. Powers Horizon Forbidden West, Death Stranding 2 (per fetched reports). Browser use needs the separate WASM build (`jolt-physics` npm package). | MIT. | Free. | Yes — via the WASM build for the Three.js viewer; native C++ build for Godot/Unreal-side work. Note: Jolt is a library, not an engine — no renderer, editor, or scene graph; integration code is still owed. | RESEARCH-ONLY. No Jolt integration, build, or test from child D. Sources: https://hysenlabs.com/projects/jrouwe-joltphysics ; https://npm.io/package/jolt-physics |
| Blender Cloth / Soft Body (built-in) | Native Blender cloth and soft-body simulation; the deformation pipeline already referenced in project work (cloth sim mesh + Surface Deform). | GPL (part of Blender). | Free (in Blender). | Yes — authoring-side soft-body, baked to keyframes/morphs for the phone. Real-time cloth in the phone viewer is a separate problem; do not confuse a Blender sim with a phone sim. | EVIDENCE-SEEN (method only): project deformation-work references this pipeline; child D did not run a sim. |
| Wiggle Bones (Blender Extensions) | Bone secondary motion: bones behave as springy rigid bodies; stiffness, damping, gravity, mass, collision with meshes; **Bake Wiggle** converts the motion to keyframes — which is exactly what makes it phone-safe (bake, then export the baked keys). Refactor of Wiggle 2 for Blender 5.0+. | GPLv3. | Free. | Yes — bake-then-export workflow; do not ship the live add-on as a phone runtime dependency. | RESEARCH-ONLY. No Wiggle bake staged by child D. Source: https://extensions.blender.org/add-ons/wiggle-bones/ |
| Jiggle Physics (Blender, Wiggle 2 fork) | Verlet-solver variant of Wiggle 2; whole-bone physics, bone collisions, keyframe + physics combined. | Free (licence detail not fetched in this task — check its Extensions page before redistributing). | Free. | Yes, as an alternative to Wiggle Bones if Wiggle's solver misbehaves on a rig. Pick one per character; do not stack both. | RESEARCH-ONLY. Source for existence/pricing: https://addons.cgdive.com/tools/jiggle-physics |
| Bullet / PhysX | (Extras, for completeness.) Bullet: open-source physics, formerly Godot 3 default. PhysX: NVIDIA's engine, used widely in games. | Bullet: zlib. PhysX: BSD-3-Clause (open-source release). | Free. | Reference only — Jolt is the project's named physics choice; do not add a second physics engine without a reason. | RESEARCH-ONLY. No integration by child D. |

### C. Mocap, retargeting, animation sources

| Tool | What it does | Licence | Cost | Usable here? | Status + reason / evidence |
|---|---|---|---|---|---|
| MediaPipe (BlazePose / Pose) | Google on-device pose estimation: 33 body landmarks from video/webcam, plus face/hand pipelines. Runs in browser via LiteRT/TFLite. | Apache-2.0. | Free. | Yes — best free video→pose input for the "watch a video, get motion" work. Landmarks are not a rig: retargeting math to the character's bones is still owed. | RESEARCH-ONLY. No MediaPipe run staged by child D. Sources: https://quickpose.ai/faqs/can-mediapipe-be-used-commercially/ ; https://github.com/andrisgauracs/LiteRT.js-Mocap |
| Rokoko Studio + Vision (+ Smartsuit Pro II hardware) | Inertial suit capture (Smartsuit Pro II, Smartgloves, Face Capture) + AI video-to-motion (Vision) + text-to-motion; records, cleans, live-streams to Blender/Unreal/Unity; exports FBX (BVH/CSV on paid tiers). | Proprietary (vendor terms). | Studio Starter free forever (Vision AI 30 s/month, unlimited FBX export); Basic $10/mo billed annually; Plus $20/mo; Pro/Enterprise higher. Smartsuit Pro II hardware ~$2,495, sold separately. Nothing bought here. | Partially — Vision free tier is usable for short test clips; suit capture is not usable without buying hardware, which is not authorised. | RESEARCH-ONLY. No Rokoko account, clip, or export from child D. Source: https://www.rokoko.com/pricing |
| Move.ai (Move AI) | Markerless mocap from video: single-camera or multi-camera (up to 6 iPhones) cloud processing; broadcast-grade positioning. | Proprietary (vendor terms). | Pay-as-you-go from ~$0.012/second per camera (Gen 1 single-camera, per fetched comparisons); multi-camera Gen 2 higher; Pro trial quoted at $995 in one comparison. Nothing bought here. | Only if a specific clip justifies paying per second — otherwise use free tiers first. | RESEARCH-ONLY. No Move.ai job from child D. Source: https://kreatli.com/blog/best-ai-powered-motion-capture-tools |
| DeepMotion Animate 3D | Upload video → AI-tracked, auto-rigged 3D animation with physics layering; face + hand tracking on paid tiers; exports FBX/BVH/GLB. | Proprietary (vendor terms). Free tier reported as non-commercial in one comparison — check current terms before any shipped use. | Free tier for testing; paid from ~$9/mo (other reports: Innovator $17/mo annual). Nothing bought here. | Test-tier only for now; do not ship free-tier output commercially without checking terms. | RESEARCH-ONLY. No DeepMotion job from child D. Sources: https://filmthreat.com/features/10-best-ai-tools-for-turning-video-into-3d-character-motion/ ; https://kreatli.com/blog/best-ai-powered-motion-capture-tools |
| CMU Graphics Lab Motion Capture Database | 2,500+ optical mocap sequences, 144 subjects, human locomotion/sport/interaction and more. The largest free mocap corpus. | Free / permissive as reported; original terms predate modern open licences — review current CMU terms before commercial shipping. Multiple guides describe it as broadly usable, one as public-domain BVH conversions; treat "check current terms" as mandatory, not optional. | Free (no fee). | Yes — best free volume source. Caveat: raw research data (C3D / ASF/AMC / BVH), not production FBX — conversion, cleanup (foot slide, jitter), and retargeting in Blender are required work per clip. | RESEARCH-ONLY. No CMU clip converted/retargeted by child D. Source: https://mocaponline.com/blogs/mocap-news/free-motion-capture-animations-guide |
| Mixamo (Adobe) | Auto-rigging + ~2,500 animation clips, browser-based, FBX export (no native glTF — convert via Blender). | Free with Adobe account, but licence terms have shifted over time and are tied to Adobe's overall terms; several guides flag ambiguity for shipped commercial titles. Check current Adobe terms before shipping. | Free tier (Adobe account required). | Prototyping / placeholder only until terms are re-checked; prefer CMU + MoCap Online free pack for anything shippable. Note the project already rejected an AUTHORED_LIFE-style walk as a finished walk — a Mixamo clip is a starting clip, not a finished walk, and needs the same retarget + arm/hip/jiggle pass. | RESEARCH-ONLY. No Mixamo clip staged by child D. Source: https://mocaponline.com/blogs/mocap-news/free-motion-capture-animations-guide |
| MoCap Online free pack | Professional optical mocap sample pack, FBX, for Unreal/Unity/Blender/iClone; free pack explicitly licensed for commercial use without attribution (per fetched guide). | Commercial-use licence on the free pack as reported. | Free pack; full library one-time purchase. | Yes — the cleanest-licensed free starting pack found. | RESEARCH-ONLY. No pack downloaded by child D. Source: https://mocaponline.com/blogs/mocap-news/free-3d-animations |
| Cascadeur | AI-assisted keyframe animation with physics-accurate posing/refinement — not raw capture; fixes and polishes mocap. | Proprietary; free tier for non-commercial use reported. | Free tier; Indie from ~$8/mo reported. | Yes, as a cleanup/refinement step after capture, not as a capture source. | RESEARCH-ONLY (found via the Kreatli comparison page; no separate Cascadeur page fetched, so no direct URL is claimed for it). |
| RADiCAL / Plask / Krikey / QuickMagic | (Extras from the same comparisons.) Browser/video mocap with free tiers, foot-locking/smoothing, or beginner video-to-avatar flows. | Proprietary, free tiers with limits. | Free tiers; Pro ~$9–$20/mo reported. | Fallbacks only — evaluate only if MediaPipe + Rokoko Vision + DeepMotion free tiers all fail a specific clip. | RESEARCH-ONLY. No evaluation by child D. |

### D. Compression, optimisation, delivery

| Tool | What it does | Licence | Cost | Usable here? | Status + reason / evidence |
|---|---|---|---|---|---|
| meshopt / gltfpack | Mesh optimisation + `EXT_meshopt_compression`: geometry, morphs, animation; vertex-cache optimisation, simplification, LOD copies, KTX2 textures (`-tc`). Three.js support r122+ via `setMeshoptDecoder`. | MIT. | Free. | Yes — the default geometry codec for animated characters (see companion doc `area-d-rendering-tools.md` §2). | RESEARCH-ONLY. No gltfpack run by child D. Sources: https://meshoptimizer.org/gltf/ ; https://github.com/zeux/meshoptimizer/blob/HEAD/gltf/README.md |
| Draco (Google) | Geometry compression library; glTF via `KHR_draco_mesh_compression`. Highest geometry ratio, slowest decode, biggest decoder (~192–286 KB WASM). | Apache-2.0. | Free. | Yes, for static geometry-heavy props only; not the animated-character default (it ignores morphs/animation). | RESEARCH-ONLY. No Draco encode by child D. Sources: https://github.com/hasnatkhan010/portfolio-3d/blob/HEAD/THIRD-PARTY-NOTICES.md (Apache-2.0 notice) ; https://aframe.io/docs/1.4.0/components/gltf-model.html |
| glTF-Transform (CLI + SDK) | Scriptable GLB pipeline: dedup, prune, weld, join, quantize, draco, meshopt, webp, ktx2 (etc1s/uastc), resize, simplify, inspect, validate. The one-shot `optimize` command. | MIT (project licence as listed on npm; confirm in the repo before redistributing). | Free. | Yes — the phone-copy optimiser. KTX2 encoding needs KTX-Software installed separately. | RESEARCH-ONLY. No glTF-Transform run by child D. Sources: https://npm.io/package/@gltf-transform/cli ; https://github.com/needle-tools/gltf-transform/blob/HEAD/packages/docs/src/lib/pages/cli.md |
| KTX-Software / Basis Universal (+ `KHR_texture_basisu`) | GPU texture container + supercompression; transcodes at load to ASTC/ETC2/BC7. The texture half of the pipeline — geometry codecs do not do this job. | Apache-2.0 (KTX-Software); Basis Universal under its own licence — check before bundling. | Free. | Yes — for the GPU-memory-critical phone copy (UASTC for normal/ORM maps, ETC1S for colour). | RESEARCH-ONLY. No KTX2 encode by child D. Sources: https://gltf-transform.dev/modules/extensions/classes/KHRTextureBasisu ; https://www.khronos.org/news/permalink/khronos-ktx-2.0-textures-enable-compact-visually-rich-gltf-3d-assets |

### E. Video intake / processing

| Tool | What it does | Licence | Cost | Usable here? | Status + reason / evidence |
|---|---|---|---|---|---|
| ffmpeg (+ ffprobe) | Video/audio encode, decode, trim, merge, extract frames, remux. The workhorse behind every video pipeline here. | GPL or LGPL depending on build flags and linked libraries; GPL builds (with `--enable-gpl`) are GPL. Check the actual build's licence before redistributing a binary. | Free. | Yes — video processing, frame extraction, motion-study prep. | AVAILABLE on this VM: `ffmpeg 8.1.2` (checked 2026-11-04). That is presence, not a Physique Lab pipeline test — no ffmpeg job was run by child D for this audit. Sources: https://www.theloopboard.com/licenses/ ; https://digisoulhub.com/blog/yt-dlp-media-workflows/ |
| yt-dlp | Command-line video/audio downloader for thousands of sites; strongly recommends ffmpeg/ffprobe for merging and post-processing. | The Unlicense (public domain) for source; PyInstaller-bundled executables contain GPLv3+ code, so the combined build is GPLv3+. | Free. | Intake only, and only through the normal route for material the project is entitled to use — it grants no rights to the content itself, and it does not bypass any gate. | RESEARCH-ONLY. No download run by child D; `yt-dlp` binary was not found/confirmed on this VM in this task. Source: https://digisoulhub.com/blog/yt-dlp-media-workflows/ |

### F. Game systems (what "game systems" means for this PWA)

No single "game systems" product was mandated beyond the engines above. For
the record, the systems Physique Lab needs are not bought tools but code to
write against the tools above: a character-select / viewer state machine
(Three.js), a touch/orbit/poke interaction layer (Three.js, own code from
public UX patterns — never copied proprietary code), an animation state
machine (idle / walk / interaction clips from §C, retargeted in Blender),
and a physics layer (Jolt WASM or baked Blender sims). Any vendor "game
system" plugin (Unreal Marketplace / Unity Asset Store) would need its own
licence check per item and is out of scope for this audit — none was
evaluated, none is claimed.

## What "wired" would require (acceptance checklist for the parent)

A tool graduates from RESEARCH-ONLY only when all of these exist and are
named in the report that claims it:

1. A staged file or script in `~/workspace` (path + size + SHA-256).
2. A run log showing it executed on a real project input (not a hello-world).
3. A visible result: a phone GLB that loads, a baked animation, a decoded
   pose, a processed video — checked against the Blender/original look.
4. Its licence recorded per item, and for paid tools, proof of purchase or
   an explicit "not bought" note.

Until then, every "WIRED: yes" in any other report should be treated as
unverified by child D.

## Sources (all fetched in this task — no guessed URLs)

- Blender licence — https://www.blender.org/about/license/
- Blender glTF manual — https://docs.blender.org/manual/en/4.4/addons/import_export/scene_gltf2.html
- Three.js — https://en.wikipedia.org/wiki/Three.js
- Unreal FAQ — https://www.unrealengine.com:443/faq
- Godot — https://en.wikipedia.org/wiki/Godot_%28game_engine%29
- Jolt — https://hysenlabs.com/projects/jrouwe-joltphysics ; https://npm.io/package/jolt-physics
- MediaPipe — https://quickpose.ai/faqs/can-mediapipe-be-used-commercially/ ; https://github.com/andrisgauracs/LiteRT.js-Mocap
- Rokoko pricing — https://www.rokoko.com/pricing
- Move.ai / DeepMotion comparisons — https://kreatli.com/blog/best-ai-powered-motion-capture-tools ; https://filmthreat.com/features/10-best-ai-tools-for-turning-video-into-3d-character-motion/
- CMU / Mixamo / MoCap Online — https://mocaponline.com/blogs/mocap-news/free-motion-capture-animations-guide ; https://mocaponline.com/blogs/mocap-news/free-3d-animations
- Wiggle Bones — https://extensions.blender.org/add-ons/wiggle-bones/
- Jiggle Physics — https://addons.cgdive.com/tools/jiggle-physics
- meshopt / gltfpack — https://meshoptimizer.org/gltf/ ; https://github.com/zeux/meshoptimizer/blob/HEAD/gltf/README.md
- Draco licence notice — https://github.com/hasnatkhan010/portfolio-3d/blob/HEAD/THIRD-PARTY-NOTICES.md
- glTF-Transform — https://npm.io/package/@gltf-transform/cli ; https://github.com/needle-tools/gltf-transform/blob/HEAD/packages/docs/src/lib/pages/cli.md
- KTX2 — https://gltf-transform.dev/modules/extensions/classes/KHRTextureBasisu ; https://www.khronos.org/news/permalink/khronos-ktx-2.0-textures-enable-compact-visually-rich-gltf-3d-assets
- A-Frame compression note — https://aframe.io/docs/1.4.0/components/gltf-model.html
- ffmpeg / yt-dlp licences — https://www.theloopboard.com/licenses/ ; https://digisoulhub.com/blog/yt-dlp-media-workflows/
- GLB optimisation bake-off — https://app.cinevva.com/guides/optimize-glb-for-web
- Blender → web export guide — https://www.zachsimms.com/3d/export/web-threejs/
