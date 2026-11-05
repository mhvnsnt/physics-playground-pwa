# DEEP RESEARCH + WIRE-UP — report, 2026-11-04

Private only. Nothing pushed to any repo by this job. Nothing shared elsewhere.
No verbatim commercial-game code, model, art, audio, or dialogue copied in.
No leaked material. No guessed URLs — every source below was actually fetched
in this job or by a research child, and each area file carries its own
Sources section with URLs. No faked results: staged items are labelled
STAGED/PROPOSED, and live items are labelled only where a live check proves them.

Built on, not duplicating: land-fold-work/REPORT.md (live v53 at that job,
now v54 after the land-push), land-push-work/REPORT.md (live v54, 52 Models
entries), pond-boots-work/BOOTS-REPORT.md (Pond boots method, proven),
video-mocap/BLENDER_STUDY.md (videos 133/134 tutorial method, video 132
timing), and gap-fill-work/game-code/ (neighbour switch + push-out staged,
phone-proof procedure staged, PR reconciliations staged). Where gap-fill
already staged a concrete fix, this report points at it instead of
re-staging a generic outline.

Two corrections to child reports, made by the parent, not papered over:
- A child claimed Blender is "not installed on this VM". Wrong. Blender
  5.2.0 LTS is at ~/workspace/blender/blender-5.2.0-linux-x64/blender and
  has been used for every Blender job. Its WIRED status in TOP-10 stands.
- A child described Peanar numbers from a video description/teardown
  summary, not a full transcript, and noted no separate Dylan Brooks page
  was located. The method itself is independently proven by the watched
  videos 133/134 (BLENDER_STUDY.md) — closed cage + pressure + Surface
  Deform falloff 4.0 / strength 1.0 — so the method stands; the attribution
  detail stays flagged.

## 1. Soft-body / flesh deformation — area-a-softbody.md

Top findings:
- An open patch cannot hold pressure, by the Blender manual's own rule:
  non-manifold meshes let pressure escape and cause drifting/propulsion.
  V2's open triangulated patch therefore had no volume to conserve, no
  rebound, and a free edge that could flap. This is the root cause behind
  the dimple + wrinkled settle, not the falloff/strength numbers (those
  were already the tutorial's 4.0 / 1.0).
- Flesh needs three separate knobs: Pressure (inflation), Pressure Scale
  in kPa (resistance to volume change), Fluid Density (weight). Two
  published regimes are both real: Peanar belly = Pressure 1.5 / Scale
  300 / Density 150 (plump + heavy); volume-tracked breast = Pressure 0 /
  Scale 6000–10000 / Density 1 (near-rigid volume defence). Density 10000
  is a documented mistake — the large number belongs on Scale.
- Blender (proxy + Surface Deform), Chaos Cloth (low-res sim → hi-res
  render, Max Distance, Backstop), and Obi (particles + volume constraints
  + skinner) all simulate a small closed proxy and drive the render mesh
  — never the render mesh directly. For runtime, XPBD (Macklin/Müller/
  Chentanez 2016) fixes PBD's frame-rate-dependent stiffness with
  per-constraint compliance; Verlet + fixed substeps is the stable
  spring-bone pattern, settle ~1 s with one overshoot (ζ≈0.3, ω≈13 rad/s,
  derived, not quoted).
- Wired (staged, NOT live): stage/kiriko-belly-params.json — belly
  (Kiriko first), breast per side, buttock per side, thigh per side, with
  caps (belly dent 4–6 cm, overshoot ≤1 cm, settle ~1 s). PROPOSED ONLY:
  no Kiriko mesh was measured and no bake was run in this job; buttock/
  thigh columns are extrapolations (weakest part). Jay preview required
  before any live use, per his rule. Suggested physics changes are never
  auto-applied.
- Rejected: one "softness" knob; open-patch cage; pelvis-to-chest patch
  (couples belly/chest/pelvis into one target volume); Density 10000.

## 2. Motion capture from video at 60 fps — area-b-mocap-retarget.md + proof60

Top findings:
- MediaPipe is landmarks, not a rig: Pose 33 landmarks, Face 478 (468
  surface + 10 iris) + 52 blendshapes (off by default), Hand 21 per hand.
  The real work is landmark → bone rotation → baked action.
- True 60 fps must be verified three ways: source format shows 60 fps,
  normalised file probes 60/1, frame count ≈ duration × 60, PLUS a
  duplication check. fps=60 on a 30 fps source only duplicates frames
  and a count-only check falsely passes it.
- Wired (staged + proven): stage/60fps-pipeline.md and proof60/PROOF.md —
  synthetic 640×360 60 fps 5 s clip: ffprobe 60/1, 300 frames, extraction
  returned exactly 300 PNGs. Real-video form (yt-dlp 60 fps H.264 format
  first, H.264 normalisation, fps=60 extraction, per-frame tracking with
  gaps marked, never filled) is documented in the same file. AV1 caveat:
  OpenCV returned 0 frames on an AV1 original (video 134) — convert to
  H.264 first.
- Limits, honestly: MediaPipe 52 blendshapes ≠ ARKit 52 (includes
  _neutral, lacks tongueOut); gaze is iris-geometry estimation, not
  measured eye rotation; fingers fail first; monocular video is
  mathematically ill-posed for depth (validation vs 8-camera capture:
  poor transverse/distal rotation, ICC ≤0.34, RMSE >30°) — no cm
  measurements without an in-shot calibration object, and not-visible
  stays empty.

## 3. Character rigging + retargeting — area-b-mocap-retarget.md

Top findings:
- For walks, open mocap beats video mocap: CMU BVH is free with
  acknowledgement (no resale of clips themselves); Quaternius is CC0.
  Both are cleaner and loopable than noisy video-derived walks. Mixamo
  is royalty-free but NOT open-licensed — raw files must not be
  redistributed standalone.
- Retargeting fails on naming, rest pose, and scale, in that order. Each
  of Adri/Jessy/Kiriko/Qhala needs her OWN bone dump/map from her own rig
  (never another character's map); rest poses aligned before baking;
  hips scaled by leg-length proportion with feet checked on the floor.
  Skipping any step reproduces the rejected zombie/inhuman demos.
- Wired: method staged in area-b (bone-map template per character,
  rest-pose alignment, hip-scale + feet-on-floor checks). No new
  retarget was baked in this job — full per-character retargets are
  still owed, and no retarget is claimed from tracking CSVs (those are
  tracking data, not playable clips).

## 4. Game systems from teardowns (patterns rebuilt, never copied) — area-c-gamesystems.md

Top findings, per system:
- Character select + live preview: one selectedModelId source of truth;
  one persistent preview scene, swap only the GLB group; touch
  thresholds (tap <~300 ms + <~10 px + raycast hit = poke, drag ≥10 px =
  orbit, pinch = zoom, double-tap = frame from bounding box); OrbitControls
  damping 0.05, polar clamp, distance from bounding-sphere radius.
- Town navigation: D-pad hold (not step-per-press), camera-relative wish
  vector shared by D-pad/stick/WASD; capsule-vs-building sweep-then-slide
  (4–5 iterations); push-out is a separate every-frame depenetration pass
  on minimum-penetration direction, with hand-placed AABB colliders, not
  visual-mesh bounding boxes.
- Relationships/saves/glass: per-neighbour fondness (slow), trust
  (domain-specific), mood (short-term/decaying), daily poke/talk caps,
  threshold-only milestones — not one meter. 3 versioned save slots,
  headers localStorage, bodies IndexedDB, save on meaningful events only,
  corrupt slot quarantined. Glass: blur 12–16 px, saturate ~160%, fill
  alpha 0.12–0.18, radius 16–20 px, opaque fallback, reduced-transparency
  → solid panel, contrast ≥4.5:1; panels never fullscreen, world keeps
  rendering behind menus.
- Interaction: raycast an explicit selectables array only; dent
  (input-driven) and jiggle (spring-driven) kept separate and summed;
  press ~0.5 s, dent ramp 0.12–0.18 s, settle 0.8–1.2 s with 1–2 overshoots,
  clamped dt so low-FPS phones do not explode.
- Wired vs already-staged: the CONCRETE staged code for the still-open
  items already exists in gap-fill-work/game-code/stage/ (neighbour
  switch bar + 900 ms camera blend, BUILDINGS AABBs + MTV push-out, tests
  20/20 + menus-v6 67/67; phone-proof procedure; PR reconciliations).
  This job stages only the research outlines (stage/staged-patch-outlines.md)
  pointing at those files, and labels the gap-fill items FIXED-STAGED,
  NOT-PROVEN-LIVE — a headed phone check after landing is still owed.
  Rejected: Prisma/Lyra/commercial code copying; boundary clamp;
  dynamic-body player; single affection meter; per-frame saves;
  fullscreen menus; whole-scene raycast; merging dent and jiggle.

## 5. Rendering / performance for phone — area-d-rendering-tools.md

Top findings:
- meshopt (EXT_meshopt_compression) is the default for animated
  characters: geometry + morph-target deltas + animation, fast decode
  (~1 GB/s WASM SIMD, ~32 KB decoder), pairs with server gzip/brotli.
- Draco (KHR_draco_mesh_compression) is geometry only — morphs and
  animation pass through untouched — smallest download (2.6 MB vs
  meshopt 5.1 MB on one independent 28 MB test model, not a project
  model) but slower decode and a ~192–286 KB decoder. Static props only.
  Never both on one primitive.
- Neither touches textures and neither makes frames faster. A heavy mesh
  stays heavy after decode; the fix is simplify/LOD/fewer draw calls.
  Textures need their own step: WebP for download size, KTX2/Basis for
  GPU memory (2048² RGBA ~16 MB VRAM, 4096² ~64 MB, KTX2 cuts that 4–8×).
- NEVER drop textures to shrink a file. Correct order: keep texture →
  resize to 1024² (2048² max hero) → re-encode → compress geometry.
- Wired (staged doc): stage/export-pipeline.md — Blender-first master
  GLB first, phone GLB derived, full export settings, Mask-modifier
  export-copy rule (delete exactly the masked verts in the export copy
  only; originals untouched), proof floor (bright, denoising ON, ≥128
  stills / ≥32 motion, front + 3/4, motion proving restored parts move).
- Open work flagged, not papered over: one-mesh Mask-modifier export
  test on the project's Blender version (the fetched manual page does
  NOT prove the modifier caveat — its "Mask" hits are material alpha
  mode; the workflow is corroborated inside the project by the Pond
  boots scripts and method); a real-phone measurement of the proposed
  budget (<100 draw calls, <150k tris, ≤2048² prefer 1024², DPR ≤2,
  1 shadow light max, meshopt); a before/after size/decode test on a
  real character GLB; a loader-decoder wiring check in the live viewer.
- Life-and-motion rule (2026-11-04, user, carried into the pipeline):
  every model must have life and motion in arms, upper body, faces, and
  expressions — no standing in T-pose. T-pose only for a first showcase;
  after that idle, breathing, blink/gaze, arm/upper-body movement from
  the original's actions, Western Heart moveset data, or open-licensed
  mocap retargets. Never a T-posed motion file presented as alive.

## 6. Top tools audit — TOP-10.md + area-d top-tools-audit.md

Plain-language top-10 list with licence and wired yes/no is in TOP-10.md.
Blunt version: Blender, Three.js, MediaPipe, and ffmpeg/yt-dlp are WIRED
(used in this workspace, with staged proof for the 60 fps pipeline);
Wiggle Bones is PARTLY wired (installed, proved on a test chain,
per-character bakes owed); meshopt/KTX2/XPBD/CMU/Unreal-Godot-Jolt are
RESEARCH-ONLY or PATTERNS-ONLY in this job (no new staged asset or
verified fit from this job alone, except the already-served Kiriko
meshopt file and the already-used CMU walk). No paid tool was bought.
Vendor prices were not opened in this session and must be re-checked
before any purchase (notably Rokoko/Move.ai/DeepMotion). Acceptance
checklist before anyone calls a tool WIRED: staged file + run log +
visible result + licence.

## What was rejected, and why (summary)

Unity (Jay's rule: Unreal, not Unity); Draco as default for animated
characters; Mixamo redistribution; paid tiers (nothing bought);
verbatim commercial code/models/art/audio/dialogue (never copied);
leaked material; guessed URLs; faked files; substituted renders;
per-frame saves; fullscreen menus; whole-scene raycast; single
affection meter; boundary-clamp-only collision; open-patch cages;
pelvis-to-chest patches; Density 10000; dropping textures to shrink.

## Still owed after this job (not claimed done)

- Kiriko belly v3 bake with the closed cage + pressure parameters
  (separate running job — this report's parameters are its staged input).
- Per-character Wiggle/spring bakes; per-character retargets (Adri/Jessy/
  Kiriko/Qhala) with own bone maps; finished 100% versions of the
  recovery models; Lae'zel textured GLB; Pond landing after Jay approves
  the boots proof; headed phone proof of the gap-fill neighbour-switch /
  push-out patch after landing; one-mesh Mask export test; real-phone
  budget + size/decode measurements; KTX2 asset test.
- Decisions only Jay can make: Facebook 48-video route; PR merges;
  any purchase; preview approval of staged parameters before live use.
