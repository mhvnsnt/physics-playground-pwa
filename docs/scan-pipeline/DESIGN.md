# Face & Body Scan Pipeline — Design

**Status: DESIGN ONLY — research, no building yet.**
Ordered by Jay 2026-11-06 11:22. Sequence: the 500-video audit and fix comes first (one standard mocap pipeline, proven on 498), then this pipeline is built. Nothing in this doc authorises a purchase, a cloud upload, or a player-facing scan feature — those need Jay's separate say.

**What this pipeline is for (two uses):**
- (a) **Making more game models** — turn a video or a set of photos of a person into a game-usable model for Physique Lab.
- (b) **Players scanning themselves** — a player scans their own face and body with their phone and plays as themselves in the game.

**Two facts that shape the whole design:**
1. **Geometry and texture are two separate stages.** No geometry method below produces a high-res skin texture by itself. FLAME gives shape, MediaPipe gives tracking points, photogrammetry gives the texture. A "better than 2K" scan needs both stages, and the doc treats them separately.
2. **A scan is not a game model.** Every method below outputs either a static statue, a low-poly parametric body, or a renderable splat. None outputs a rigged, blendshaped, game-ready character. Rigging, retopology, expression transfer and cleanup (section 5) are a full stage of their own — budget for them, don't assume the scan is the model.

---

## 0. Licence flags — read before anything else

These decide which tools the pipeline may use at all. Verify every licence text at download time — free tiers and terms change.

| Tool / model | Licence problem | What to do |
|---|---|---|
| **FLAME (2017/2019/2020)** | Academic non-commercial licence that **explicitly forbids pornographic use** — "may not be used for pornographic purposes or to generate pornographic material whether commercial or not." Hard conflict with an adult game, even a private one. | **Use FLAME 2023 Open only** — released Nov 2025 under **CC-BY-4.0** ("share and adapt for any purpose, including commercial use"). |
| **SMPL / SMPL-X** (and everything built on it: SMPLify-X, SMPLer-X, VIBE, HMR 2.0, HumanNeRF, ExAvatar rigging) | Max Planck non-commercial licence, **explicitly bans pornographic use**. Commercial licensing runs via Meshcapade (acquired by Epic Feb 2026 — future unclear). | **Do not build the adult pipeline on SMPL.** Licence-safe parametric bodies exist (see below). HMR 2.0 etc. may be used as a *research/reference front-end* only — retarget onto the scanned mesh, never ship SMPL meshes. |
| **Anny** (NAVER Labs, Nov 2025) | None — **Apache 2.0**. 13,718 verts, 11 semantic shape params (gender, age, height, weight, muscle, cup size — directly useful for body shaping), full lifespan. | **Preferred parametric body.** Caveat: its optional SMPL-X-topology mode is non-commercial only — use the native Anny topology. |
| **MHR + SAM 3D Body** (Meta, Nov 2025) | None for our use — MHR is Apache 2.0; SAM 3D Body outputs MHR params from a **single photo**, open weights, **SAM License (royalty-free, commercial use permitted)**. | **Preferred single-photo body path.** ComfyUI already has native SAM 3D Body nodes with GLB + BVH export. Currently the only commercial-safe single-photo → rigged-body path found. |
| **Luma AI** | You own the output, but **commercial use only for output produced during an active paid subscription**; ToS grants Luma a licence to train on inputs/outputs; watermarks/provenance must not be removed; output resembling a real person must be labelled AI-generated. | Reference/texture use only, and only with eyes open on the terms. |
| **RealityScan** (Epic) | Free for individuals/companies under **$1M/yr revenue** (above that ~$1,250/seat/yr). | Free for us. |
| **Polycam** | Free capture, but **useful exports (OBJ/FBX/STL) need Basic ~$150/yr** (free tier exports glTF only). | **Paid — needs Jay's approval before buying.** |
| **iFacialMocap** | **$7.99 one-time** (iOS). | **Paid — needs Jay's approval.** |
| **Faceit** (Blender add-on) | **$78–$99**. | **Paid — needs Jay's approval.** |
| **Agisoft Metashape** | **$179 Standard / $3,499 Pro**. | **Paid — not approved.** Use Meshroom/COLMAP/RealityScan instead. |
| **Avaturn / Avatar SDK MetaPerson** | Pro **$800/mo** (1,000 avatars). Free tier for evaluation only. | **Paid — do not plan around it without approval.** |
| **Ready Player Me** | **DEAD — do not build on it.** Netflix acquired it Dec 2025; public services wound down 31 Jan 2026. | — |
| **in3D** | Paid per scan (~$20/5 scans, ~$180/yr); cloud-processed, closed service. | **Paid — verify before depending on it.** |

**Rule:** free only unless a paid item is flagged explicitly in this doc and Jay approves it. No paid tool is bought on the strength of this design.

---

## 1. Face capture

### Comparison

| Method | Video | Photos | Accuracy (measured) | Cost | Licence | GPU / compute | Export | Key limitation |
|---|---|---|---|---|---|---|---|---|
| **FLAME fit (DECA / EMOCA / MICA / SMIRK, + SPECTRE for video)** | ✅ per-frame | ✅ 1–5 views | NoW benchmark, scan-to-mesh: DECA median 1.09–1.23 mm; **MICA median 0.91 mm, mean 1.13 mm** (best of the three); SMIRK ~1.03 mm | $0 | **FLAME 2023 Open: CC-BY-4.0 ✅** (older FLAME: porn ban ❌) | Consumer CUDA GPU, seconds per image | FLAME mesh (5,023 verts) → OBJ/FBX/glTF; expression params transfer as blendshapes | Face-only parametric model — no hair, no texture, no body; shape space only spans faces it was trained on |
| **MediaPipe Face Geometry (Face Landmarker)** | ✅ VIDEO mode | ✅ IMAGE mode | No published mm figure; head-pose error up to ~11° vs motion capture; landmark fit ~3–4 px RMSE | $0 | Apache-2.0 | Phone CPU/GPU, real-time (30–60 fps); runs in browser WASM | 478 3D landmarks + 52 blendshape coefficients (JSON) | Generic canonical mesh — **tracks, does not scan identity**. Two different people give nearly the same mesh. Front-end, not the reconstruction |
| **ARKit 52 blendshapes** | Live only (TrueDepth) | ❌ needs live session | Best real-time short of a lab scanner; no published mm figure | $0 (ARKit) / $7.99 iFacialMocap ⚠️ paid | Apple terms | iPhone Neural Engine, on-device | 52 floats/frame → FBX / CSV / Live Link | **Expression only — zero identity.** Cannot create a face, only animate one that already exists |
| **NeRF / 3DGS face (Nerfstudio, SyncTalk++)** | ✅ 30–120 s orbit video | ✅ 50–300 photos | Photoreal look; no mm geometry metric | $0 (open tools) | Apache-2.0 (Nerfstudio) | **NVIDIA CUDA GPU required**; train minutes–hours | PLY splat; mesh extraction lossy | Static render, not an animatable rigged mesh; needs a FLAME-anchored variant to take expressions |
| **Phone photogrammetry (RealityScan / Scaniverse free; Polycam / Luma paid)** | ✅ (Luma/Polycam) | ✅ | LiDAR 1–2 cm; photo photogrammetry on faces **>2–3 mm** (preprint, caliper ground truth) | $0–$150/yr; Luma $30+/mo for commercial use | Varies (see §0) | Cloud / on-device | OBJ / GLB / glTF / PLY | Static statue; **faces are the hardest photogrammetry subject** (movement + featureless skin + hair + eyes); no rig, no expression |

### What each method is, in plain words

- **FLAME fitting** — FLAME is a statistical head model learned from 33,000+ scans of 3,800 people. It separates identity shape, expression, and jaw/neck pose. Fitting means finding the settings that make the model match the face in the input. Open fitters: **DECA** (single image + wrinkle detail), **EMOCA** (better expressions), **MICA** (true-scale shape, best accuracy), **SMIRK** (newer, slightly better than DECA), **SPECTRE** (video tracking with temporal consistency). 3–5 views (front, ±30–45°) measurably improve shape over one photo. Breaks down past ~30–45° head turn, heavy glasses, occlusion.
- **MediaPipe Face Geometry** — Google's on-device tracker: 478 3D landmarks, head-pose matrix, and the 52 ARKit-style blendshape coefficients from a single RGB camera, no depth sensor. This is the *only* method here that runs inside the PWA on the player's phone. Community practice: use MediaPipe landmarks as the **input to a FLAME fit** — MediaPipe finds the points, FLAME gives the real shape.
- **ARKit blendshapes** — Apple's standard: 52 named coefficients (`jawOpen`, `eyeBlinkLeft`, `browInnerUp`, `mouthSmileLeft` …), each 0–1, at 60 Hz from the iPhone TrueDepth camera, plus a 1,220-vertex coarse mesh. The same 52-value set is spoken by Unity, Unreal (Live Link Face), VRM/VRoid, Blender shape keys, and MediaPipe — it is the interchange standard. **ARKit cannot process a recorded video** — it needs a live TrueDepth session. That matters for Jay's library: ARKit cannot scan his existing video clips; MediaPipe can.
- **NeRF / Gaussian Splatting face** — photoreal 3D from many viewpoints. Needs a **static subject with a moving camera** (30–120 s orbiting the head, or 50–300 photos). A talking-head video from one fixed camera is not enough (no viewpoint variation → no depth). Highest visual fidelity, but a render, not a model — expressions are baked in unless anchored to FLAME (e.g. SyncTalk++).
- **Phone photogrammetry** — the phone app turns photos/video into a textured mesh in the cloud. Faces are the worst case: skin is featureless and shiny, hair and eyes break the solver, and any blink or breath corrupts the reconstruction. Expect a usable head-shaped textured mesh for reference, not a clean game face.

### Recommendation — face

- **From a video clip: FLAME fitting (DECA/EMOCA via SPECTRE or MonoFaceCompute) with MediaPipe as the front-end.** It is the only method that turns an existing monocular clip into an identity-specific, animatable head. Run MediaPipe Face Landmarker over the clip (VIDEO mode) → feed frames to a FLAME fitter → average the identity shape across frames (expression varies, identity doesn't) → export the FLAME mesh to Blender, build the 52 ARKit shape keys on it, drive expression from the same clip's blendshapes.
- **From a few still photos: FLAME fitting (MICA for shape + DECA for detail), with RealityScan/Scaniverse as a texture/reference cross-check.** MICA gives the best published shape accuracy from images (~0.91 mm median) and is metrical (true scale). If the photos include a full orbit, a RealityScan pass gives a high-res textured mesh to bake skin texture from and to check the FLAME shape against.
- **Texture:** neither FLAME nor MediaPipe gives a game texture. High-res skin texture comes only from photogrammetry or from baking multi-view photos onto the fitted mesh (section 5).

---

## 2. Body capture

### Comparison

| Method | Video | Photos | Loose clothing | Accuracy (measured) | Cost | Licence | GPU / compute | Export | Key limitation |
|---|---|---|---|---|---|---|---|---|---|
| **SMPLify-X / SMPLer-X** (SMPL/SMPL-X fitting) | ✅ | ✅ | ❌ tight only | SMPLer-X-Base: PA-MPJPE ~64 mm on 3DPW; shape (circumferences) much less precise than joints | $0 | **NC + porn ban ❌** (see §0) | 1 GPU (ViT-Huge wants 12 GB+ VRAM); optimisation minutes/image | Params → OBJ/FBX/GLB, **no texture** | Low-poly parametric body only; licence blocks adult use |
| **VIBE / TCMR / HMR 2.0 / 4DHumans** (video mesh recovery) | ✅ | (HMR 2.0 ✅) | ❌ tight only | HMR 2.0: MPJPE ~70 mm, PA-MPJPE ~44.5 mm on 3DPW; **PromptHMR 58.7 / 36.6 mm**; TCMR smoother than VIBE; HMR 2.0 best of the three | $0 | Code MIT, **but output is SMPL → same porn ban ❌** | 1 GPU (~8–12 GB VRAM comfortable) | Per-frame mesh sequence, **no texture** | Great for mocap/retargeting, **not a scan** — no clothing, hair, face detail, or texture |
| **HumanNeRF / GaussianAvatar / ExAvatar / GVA** | ✅ | ❌ (photos alone not enough) | ✅ appearance | PSNR ~30–32, SSIM ~0.97 on lab sets; quality collapses on poses far from the training video and unseen sides | $0 | Code mostly free, **SMPL-X dependency → same porn ban ❌** | 1 GPU (HumanNeRF wants 4× GPU ideally); train ~5 h (ExAvatar) to ~10–13 h (HumanNeRF) per person | NeRF/Gaussian model — **not a mesh** | Per-person training, hours per subject; output is a renderable splat, not a rigged game mesh |
| **Meshroom / COLMAP** (photogrammetry) | ✅ frames | ✅ | ✅ as geometry | True measured surface; texture to 16K; weak on hair, fingers, armpits | $0 | Open source (MPL-2.0 / BSD), commercial OK ✅ | NVIDIA CUDA GPU for dense step | OBJ/FBX/GLB + texture atlas | Subject must stand perfectly still for 60–150 photos; raw mesh needs ~1 h cleanup per body scan |
| **RealityScan** (ex-RealityCapture, Epic) | ✅ frames | ✅ | ✅ as geometry | Same class as Meshroom; texture up to 16K; CLI decimation to target triangle count | $0 under $1M/yr revenue | Free <$1M, commercial OK ✅ | NVIDIA (AMD since v2.2, Windows-only for AMD) | GLB/FBX + textures to 16K | Same still-subject + cleanup limits as Meshroom |
| **Phone apps (Polycam / RealityScan Mobile / KIRI / Scaniverse)** | ✅ | ✅ | ✅ as geometry | Phone-grade; one comparison put phone photogrammetry scale error at 2–3% | $0–$150/yr | App ToS | Phone | glTF/OBJ/FBX (paywall varies) | Built for objects; full-body needs a helper to orbit; none rigs the result except in3D (paid) |
| **SAM 3D Body + MHR** (Meta, Nov 2025) | — | ✅ **1 photo** | ❌ tight-ish | Single-photo → rigged body; no published mm accuracy vs tape found yet — **verify before trusting** | $0 | **SAM License, commercial OK ✅**; MHR Apache 2.0 | 12 GB VRAM | **GLB + BVH** | New (Nov 2025); single-photo shape is an estimate, not a measurement |
| **Anny** (NAVER, Nov 2025) | — | — | — | Millimetre-accurate scan fitting (per authors); 13,718 verts; semantic shape params | $0 | **Apache 2.0 ✅** | 1 GPU | Parametric body | New; use native Anny topology (SMPL-X-topology mode is non-commercial) |

### What each method is, in plain words

- **SMPL / SMPL-X fitting** — a parametric body: a base mesh deformed by pose (joint angles) + shape (body proportions). SMPL is body only (6,890 verts); SMPL-X adds hands + face (10,475 verts). Fitting optimises those parameters to match keypoints/silhouette in a photo or video. Best with full body in frame, neutral pose, arms slightly away from the torso. **Loose clothing is read as body fat — the single biggest accuracy limit in the wild.**
- **Video mesh recovery (VIBE / TCMR / HMR 2.0)** — learned regressors that output a per-frame SMPL mesh from video. VIBE jitters frame to frame; TCMR fixed the jitter by looking at past/future frames; HMR 2.0 (transformer-based, with 4DHumans tracking) is the current best and handles occlusions and people passing behind each other. This is the natural front-end for video → mocap, but the *shape* output is the same low-poly SMPL body, not a scan.
- **HumanNeRF / Gaussian avatars** — per-person optimisation that learns a photorealistic, animatable avatar from a video of one person. HumanNeRF wants <600 frames (~20 s) showing front and back; ExAvatar works from ~10 seconds of neutral pose on a phone. They produce *appearance* (what the person looks like from any angle/pose), including clothing wrinkles — but they cannot separate body from clothing, and the output is a renderable splat/NeRF, not a mesh. Mesh extraction is a separate, lossy step.
- **Photogrammetry (Meshroom / COLMAP / RealityScan)** — the only method here that produces a true measured *surface*: real proportions, real clothing folds, real texture. It is the standard game-asset route. Full body: **60–150 photos**, three orbits (knee height angled up, chest height level, overhead angled down), 60–70% overlap between neighbours. Subject must stand perfectly still — a helper orbits them, or a turntable/multi-camera rig. **Lighting: flat, shadowless, diffuse** (overcast outdoors, open shade, or bounced sources); hard light bakes shadows into the texture. Lock exposure and white balance across all shots.
- **Phone full-body apps** — same photogrammetry, phone-grade. RealityScan Mobile and KIRI Engine are the genuinely free ones with usable exports. in3D is the only app that outputs a *rigged* game-ready avatar from a ~1-minute phone video — but it is paid per scan and cloud-processed (photos leave the phone).

### Recommendation — body

- **Shape/scan (static): photogrammetry (RealityScan free <$1M, or Meshroom) from 60–150 photos, three orbits, flat light** — the only free route to a true measured surface above 2K texture. Phone fallback: RealityScan Mobile or KIRI (free export).
- **Single photo (quick body): SAM 3D Body + MHR** — the licence-safe path; treat its shape as an estimate to be checked against photogrammetry, not as a measurement.
- **Motion: HMR 2.0 / 4DHumans from video for per-frame pose** — but only as a *research/reference front-end* until the SMPL licence question is settled; retarget onto the scanned mesh, never ship SMPL meshes.
- **Appearance avatar (optional): ExAvatar / GaussianAvatar** for a photoreal drivable look from a 10-second phone video — renderable, not a game mesh; needs a Gaussian → mesh step for Unreal.
- **Licence-safe path to prioritise: SAM 3D Body + MHR and Anny** as the parametric bodies going forward. Get a decision on whether to seek a commercial SMPL licence before investing in any SMPL-dependent pipeline for adult content.

---

## 3. What "better than 2K" means — the quality bar in numbers

"2K" is ambiguous, so the design defines it. There are two different "2K"s: a **2K texture** (2048×2048 px = 4,194,304 px per map) and a **2K display/render** (2048×1080, or loosely 2560×1440 QHD). For a scan, the texture meaning is the one that matters.

### The bar

| Item | "2K-level" (baseline to beat) | **"Better than 2K" target** | Why |
|---|---|---|---|
| **Face texture** | 2048×2048 | **4096×4096 face map** (separate head UV set) | Unreal character standard: 2048 for secondary characters, 4096 for protagonists. MetaHuman ships up to 8K face textures (2K shown in-editor by default). |
| **Body texture** | 2048×2048 | **2048×2048 minimum, 4096×4096 where the capture supports it** | Body maps carry less close-up detail than the face; 4K body is a bonus, not the gate. |
| **Face mesh (game-ready, retopologised)** | ~5,000–10,000 polys (single-photo base mesh) | **Head alone ~10,000–15,000 tris; total avatar LOD0 15,000–20,000 tris** | Ready Player Me-class avatars: 15,000–20,000 verts/faces; LOD0 15–20k, LOD1 8–10k, LOD2 3–5k. |
| **Raw scan mesh (archive, never shipped)** | — | **500k–2M+ tris / dense point cloud of millions of points** acceptable as source | Photogrammetry dense cloud = millions of points; high-detail scans = millions of polys, impractical for real-time. Keep raw as archive, ship the retopo. |
| **High-end reference** | — | MetaHuman LOD0 **60,000 tris**, LOD7 3,000 tris; 586 bones; 710 blendshapes | The fidelity ceiling, not a phone-scan target. |
| **Mobile budget** | — | **<20,000 polys for the shipped phone avatar**, with LODs; normal map at 2048×2048 carries pore/wrinkle detail instead of geometry | Phone GPU budget. |
| **Texel density** | — | **512–1024 px per metre, uniform across the body** | Check UV stretch — don't just quote map size. A 4K map stretched over a huge UV island is still blurry. |
| **Face landmarks** | 68 landmarks (classic dlib set) | **468-point face mesh (MediaPipe) or 1,220-point ARKit mesh** as the tracking mesh | 68 is a minimum, not a target. |
| **Body landmarks** | — | **33 body joints (BlazePose / MediaPipe Pose)** minimum; hands 21 per hand | MediaPipe Holistic total: 543 (33 pose + 468 face + 21×2 hands). |

### Geometry accuracy in mm — what counts as "good" (measured, not marketing)

| Method | Measured error |
|---|---|
| Structured-light / dedicated scanner (e.g. Revopoint POP 2, Artec Eva) | **Typically <1 mm** on facial distances; dedicated scanners **0.03–0.1 mm** on objects |
| Depth-fusion (phone LiDAR / TrueDepth-class) | **~1–2 mm** class |
| Photogrammetry (Polycam) / NeRF (Luma AI) on faces | **Frequently >2–3 mm** on facial distances |
| Phone torso scan, best apps | **SureScan 2.9 mm, Structure Sensor 3.0 mm, Heges 3.6 mm, 3D Scanner App 4.4 mm, Kiri 5.0 mm** mean error (MDPI Sensors 2025, phantom + calipers) |
| Phone torso scan, worst app in that test | **Polycam 21.4 mm** mean error — software, not hardware, was the main driver |
| Whole-body circumferences, Polycam vs Fit3D ProScanner | **Average bias <16 mm**, ICC >0.8 (MDPI Sensors 2026, 144 participants; agreement between two scanners, not absolute truth vs tape) |
| FLAME fit (NoW benchmark) | **Median 0.91 mm (MICA) to 1.23 mm (DECA)** vs lab scans |
| HMR 2.0 / PromptHMR (3DPW) | **MPJPE ~70 mm / PA-MPJPE ~44.5 mm** (HMR 2.0); **58.7 / 36.6 mm** (PromptHMR) — joint positions, not surface |

**Pass/fail gates for this pipeline (to be confirmed by a real test, not assumed):**
- **Face:** mean landmark distance error **≤2 mm** vs a reference (structured-light or caliper check on 4+ distances); no single facial distance off by **>3 mm**.
- **Body:** circumference bias **≤10 mm** (ideally ≤5 mm on a mannequin), repeat-scan variation **≤5 mm**.
- **Do not accept** vendor "0.1 mm accuracy" claims at face value — one consumer guide claims 0.1 mm for AI face scans while peer-reviewed tests show 2–3 mm+ for the same class of phone method. That figure is marketing, unmeasured in its source.

### Expression fidelity

| Standard | Count | Notes |
|---|---|---|
| **ARKit** | **52 blendshapes**, coefficients 0.0–1.0, tracked at **60 fps** | Industry interoperability baseline; MetaHuman maps ARKit's 52 one-to-one. |
| **MetaHuman** | **710 blendshapes** + ~700–800 facial joints | Fidelity ceiling, not a phone-scan target. |
| **Acceptable error** | No published universal "blendshape error in mm" standard exists. Practical gate: **each of the 52 ARKit coefficients reproducible within ±0.1 on a repeated neutral → smile → blink test, and visibly correct on the model** (blink closes the eye, smile lifts both corners symmetrically). Record the gate as a *visual + coefficient* check, not a single mm number — do not invent a mm figure for expressions. | — |

---

## 4. Phone capture flow — a player scanning themselves

### Platform fact first

**TrueDepth / ARKit face capture is native iOS only — it does not exist in a browser PWA.** A pure PWA can do RGB-only capture (MediaPipe in WebAssembly, single-photo AI) but cannot get TrueDepth depth. Plan around two tiers:
- **Tier A — PWA / RGB (every phone):** MediaPipe in the browser, photogrammetry from photos/video. Works everywhere, lower accuracy.
- **Tier B — native depth (iPhone with Face ID / LiDAR, or a companion app):** TrueDepth 1,220-pt mesh + 52 blendshapes, LiDAR-assisted body. Higher accuracy, iOS only.

### Face scan (front camera)

1. **Hardware:** iPhone X or later TrueDepth (Face ID) camera; iPad Pro with Face ID. No LiDAR needed for face. Android: RGB + ML only (no TrueDepth equivalent in a PWA).
2. **Guidance UI (industry pattern):** red face-shaped silhouette over the live feed → **turns green when framed**; user picks Face / Face+Neck / Full Head; glasses off, long hair tied back; look at a distant point, keep head still, move phone slowly left–right / up–down (or rotate head slowly on prompt). Haptic buzz every second = tracking OK; **double-buzz = moved too fast / lost tracking**.
3. **Time:** face scan itself **"a matter of seconds"** per attempt, easy to retry; full-head a little longer. Retopology/wrap to an animatable mesh **~1 minute** on-device. A research-grade monocular phone capture (HRM²Avatar) uses **5 minutes of video** per subject for a high-fidelity clothed avatar — that is the high end, not the casual flow.
4. **Back of head:** a solo selfie **cannot capture the back of the head** — needs a second person walking around, or the app fills it in synthetically. The design must say which it does (recommend: fill in synthetically and say so plainly, with a second-person option for a full capture).

### Body scan (turn-around)

1. **Setup:** phone on a firm support (e.g. mug on a table) at **waist height**, screen/front camera facing the player, camera unobstructed; **live level bubble** checks tilt; **3 seconds of stability** check; volume up for voice guidance; guided chapters: clothing/posture → phone placement → **"clock turn"** (player turns slowly in place).
2. **Pose/clothing:** **A-pose** (arms slightly away from body, legs shoulder-width) is the standard; **fitted clothing, hair tied back** — loose clothing and hair over neck/shoulders are explicitly marked as failures in the guides. Even small variations (leaning, shoulder rotation, tensing) skew measurements.
3. **Capture volume:** photogrammetry needs **60–80% overlap** between consecutive photos; a full body turn is typically **48–50 photos** (or 20 minimum for Polycam cloud, 15 sec minimum video). Polycam auto-captures ~1 fps → **120–240 frames in a 2-minute session**.
4. **Time, end to end:** capture **2–5 min**; processing per the table below. in3D claims phone scan → realistic avatar in **~1 minute** (vendor claim). A professional "RapidCapture" face pass uses only **15 photos in a plus-cross-plus pattern** — useful as a fast-face reference.

### On-device vs cloud — what runs where, how long

| Route | Where processing runs | Typical time | Cost / note |
|---|---|---|---|
| **ARKit TrueDepth tracking** | **On-device** (Neural Engine), 60 fps, no internet needed | Real-time | Free, iOS only |
| **MediaPipe Face / Pose / Hands** | **On-device** (phone CPU/GPU or browser WebAssembly), 30+ fps | Real-time | Free, Apache 2.0, no cloud |
| **Luma AI** | **Cloud** (NeRF / Gaussian splat) | **<1 min** (vendor claim, best case) to 30–60 min for room-scale | Free tier exists; upload required |
| **Polycam** | **Cloud via AWS** (photogrammetry/splat); LiDAR pass partly local | **2–10 min** (3–8 min commonly cited); some guides say 30–60 min for splats | Free tier: 2 captures/week; ~$150/yr |
| **RealityScan (Epic)** | **Cloud** (Sketchfab) | "A few minutes" | Free for revenue <$1M/yr |
| **Meshroom / COLMAP + OpenMVS** | **Local desktop** (needs NVIDIA CUDA GPU for Meshroom dense step) | **10–20 min** for 50–100 photos on consumer hardware; ~18 min for 150 images on RTX 3050 laptop in one benchmark | Free / open source, no upload |
| **Scaniverse** | Cloud credits for some modes; on-device splats unlimited | 3–5 min (room-scale) | Free app, Pro for commercial use |

### What can go wrong — honest list

- **Bad lighting:** face-recognition sweet spot is **~600–1,000 lux**; <50–200 lux drops recognition accuracy ~7 points (99.2% → 92.1% in one benchmark); direct sun / hard shadows wash out or blacken features. TrueDepth IR works in the dark; RGB photogrammetry does not. The app must check light level and say so before the scan starts.
- **Motion blur / moving too fast:** reject blurry frames, don't average them in. Double-buzz on lost tracking.
- **Hair:** long/loose hair over neck/shoulders is a red-cross failure in body-scan guides; full-head face scans leave a hole where hair should be unless filled synthetically. Tie back, or accept a filled-in back.
- **Glasses:** remove for face scan (glare + occlusion). The guide must say so.
- **Loose clothing:** hides body shape — the #1 body-scan failure. Fitted clothing required; the scan measures the *clothing surface*, not the body under it.
- **Dark skin tone — published bias, honestly:** darker skin reflects **30–50% less light** than lighter skin under standard illumination; in one 2026 benchmark, **false non-match rate was 5.3× higher for Fitzpatrick 4–6** than for lighter tones (mitigations cut it to 3.0×, bias remained). Causes are both physics (less reflected light → needs more exposure) and training-data under-representation (major datasets only 13.8–20.4% darker tones). **Mitigations for this design:** exposure compensation / brighter even lighting for darker skin (never one fixed exposure), IR/depth-first geometry (TrueDepth/LiDAR is far less skin-tone-sensitive than RGB), and **test the pipeline across Fitzpatrick 1–6 before calling it done — do not ship a gate tested on light skin only.**
- **Plain / textureless surfaces, scale drift:** photogrammetry has nothing to grab on plain skin/clothing; scale can drift along the body unless calibrated against a known measurement (height entry, reference object, or depth sensor). Always ask the player for their height and use it as the scale anchor.
- **Occlusion / pose variation:** pose ±30° alone drops recognition to ~94.8%; pose + occlusion to **88.7%** in the benchmark above. Keep the player still, facing the camera, A-pose.

---

## 5. Rigging the scan to the game

This is the stage that turns a scan into a character. A scan on its own is a static, unrigged, high-poly mesh (or a parametric body, or a splat). The game needs a skinned, rigged, blendshaped model that moves.

### The own-rig rule (project rule — applies here too)

Our models use **their own rigs** — each file's own rig only, never another character's rig substituted or a generic fit claimed as its own. The scan must land on a game-usable rig, and that means one of two paths:

- **New model from a scan:** the scan's proportions drive a **fresh rig built from the scan** (Blender rigging on the scanned proportions, or a standard skeleton scaled to the scan). The rig belongs to that model from birth.
- **Player self-scan avatar:** the avatar gets the **standard game skeleton** (the Physique Lab base rig / UE-compatible skeleton) with bone lengths scaled from the scan's measurements. Skin weights are transferred from a template body (see below), then checked and fixed by hand where the transfer fails (armpits, crotch, fingers are the usual failures).

In both cases the scan is the *source of proportions and shape*, not a rig to import wholesale.

### Steps, in order

1. **Scale calibration.** Anchor the scan to a real measurement — the player's entered height, or a known reference in the capture. Without this, proportions drift and the model is the wrong size in the world.
2. **Cleanup (raw scan).** Fill holes (armpits, under hair, between fingers), remove floating geometry and noise, fix flipped normals. Photogrammetry raw meshes always need this — budget ~1 hour of Blender cleanup per body scan.
3. **Retopology.** The raw scan (500k–2M+ tris) is decimated and retopologised to the game topology: head ~10,000–15,000 tris, total avatar LOD0 15,000–20,000 tris, with LOD1 8–10k and LOD2 3–5k. Options: manual retopo in Blender, or fit the scan to a parametric body (Anny / MHR) and use *its* clean topology as the retopo target — the parametric mesh becomes the game mesh, and the scan's detail is carried by the texture and normal map.
4. **UVs + texture bake.** Unwrap the retopo mesh; bake the high-res texture from the raw scan (or multi-view photos) onto the retopo UVs at 4096×4096 for the face and 2048×2048 (or 4096) for the body. Bake a normal map from the high-poly raw scan so pore/wrinkle detail survives on the low-poly game mesh. **De-lighting:** remove baked shadows from the texture — flat lighting at capture plus a de-lighting pass; a texture with hard shadows baked in looks wrong the moment the in-game light moves.
5. **Skin weights.** Transfer weights from the template body / base rig onto the retopo mesh (Blender Data Transfer / armature deform with automatic weights), then verify joint by joint: shoulders, hips, knees, elbows, fingers, armpits, crotch. Weight transfer fails at exactly the places the game touches most — check them, don't trust the transfer.
6. **Expression / blendshape transfer (face).** Build the **52 ARKit shape keys** on the Blender head, named to the ARKit convention (`jawOpen`, `eyeBlinkLeft`, `browInnerUp`, `mouthSmileLeft` …). Sources for the weights:
   - From a FLAME fit: FLAME expression parameters map to the 52 keys via the FLAME Blender add-on (or a measured mapping table — record the mapping, don't guess it).
   - From a live capture: MediaPipe's 52 coefficients (or TrueDepth's) drive the same-named keys 1:1, optionally with per-channel curves.
   - From a video clip: MediaPipe blendshapes per frame → shape-key animation in Blender → FBX to Unreal.
   - Identity (whose face) and expression (what it's doing) are separate channels — never bake an expression into the base mesh.
7. **Measured gate before the model is called done.** Same rule as the mocap pipeline: measure before claiming. Face landmark error ≤2 mm (section 3), body circumference bias ≤10 mm, all 52 blendshapes visibly correct on the model (blink closes the eye, smile lifts both corners symmetrically), and the model watched moving in the game — not just a still. A scan that fails the gate is re-captured or re-fitted, never shipped with an excuse note.
8. **Hair, eyes, teeth.** None of the scan methods produce usable hair, eyes, or teeth. These are built as separate game assets and fitted to the scan (hair as a styled mesh/cards, eyes as separate meshes with the iris from the photos, teeth as a standard set). Record them as separate assets, not part of the scan.

---

## 6. Privacy — a player's scan is theirs

A face/body scan is **biometric data** even if it is never used to *identify* anyone — it is a scan of face and body geometry. Design for consent and deletion from day one.

### The law (why this is not optional)

- **GDPR (EU), Art. 9:** facial / biometric data is "special category" — processing is prohibited unless an exception applies, principally **explicit consent**. A Data Protection Impact Assessment is expected for biometric processing.
- **Illinois BIPA (2008, strictest US state law):** requires **written notice + written consent before collection**, a published retention/destruction schedule, and secure storage. Damages $1,000 / $5,000 per violation; Facebook's $650M BIPA settlement (2021) is the cautionary case. A Sept 2026 federal ruling let a class action against Apple's Photos faceprints proceed — the court held that *capability* to control face data, not just use, can trigger BIPA.
- **EU AI Act:** ban on real-time remote biometric identification in public spaces has applied since Feb 2025 (not directly this private-game use, but shows the direction). Emotion recognition in workplaces/schools is banned since Feb 2025 — keep it out entirely.

### Standard approaches in shipping apps

| Approach | How it works | Examples |
|---|---|---|
| **On-device ML, no upload** | ARKit / MediaPipe run on the phone's Neural Engine / GPU; raw depth + images never leave the device | ARKit: "All ARKit face tracking computation happens on-device… No face data leaves the device unless your app explicitly sends it." MediaPipe: "runs locally… webcam feed never leaves your device." Sanimate: "Scans, avatars and recordings stay on your device. No servers, no ads, no analytics, no tracking." |
| **Secure Enclave (gold standard)** | Biometric template encrypted in an isolated chip, never leaves device, never backed up to iCloud | Apple Face ID |
| **Opt-in cloud, delete-after-use** | Photo temporarily uploaded to secure servers, deleted **immediately after avatar creation**; no biometric storage, no third-party sharing, no identification/profiling | MetaverseME privacy policy |
| **Short retention** | Uploads deleted in **24 hours**; face embedding auto-deleted in **7 days** (another app's policy) | Evryface / EvinApp policies |
| **On-premise / Enterprise tier** | Vendor pipeline runs on the customer's own servers for privacy-sensitive deployments | Avatar SDK MetaPerson Enterprise tier |
| **Derived data only** | Store only the finished avatar mesh + measurements, **not** raw camera images or raw depth | PlateLens: "The saved scan holds your measurements and the finished 3D shape; camera images and raw depth are not part of it." |
| **Account-scoped + user deletion** | User can see / edit / delete personal data at any time; erasure on request (GDPR right to erasure, honoured within 30 days in one policy) | MetaverseME / EvinApp policies |

### What this design promises (the rules for the build)

1. **Scan stays on their device by default.** Face/body capture and avatar build run on-device where possible (ARKit / MediaPipe tier). No upload without an explicit, separate opt-in tap — never bundled into "Accept Terms."
2. **If cloud is ever used:** name the processor, the region, and the retention — e.g. "uploaded only if you tap 'Improve in cloud', deleted from our servers immediately after your avatar is built, never used for identification, advertising, or training."
3. **Delete the raw material.** Keep the finished avatar mesh + measurements; delete raw photos / video / depth frames after the build (or keep them only locally, under the player's control, with a visible Delete button).
4. **One account, one scan.** The scan is scoped to the player's own account, never shared with other players, never shown to anyone else, never sold.
5. **Delete my scan = delete everything.** One tap deletes the avatar, the scan data, and any derived measurements from device and (if any) server, with confirmation shown.
6. **Written consent before the first capture** (BIPA-style notice: what is collected, why, how long it is kept, how to delete it) — even if the player is not in Illinois, this is the safest baseline.
7. **No biometric use beyond the avatar.** No face-recognition login, no emotion scoring, no sharing with ad/analytics SDKs.

---

## 7. Recommended stack + build order

### Stack per step

| Step | Tool | Licence | Cost | Notes |
|---|---|---|---|---|
| Face landmarks + expression (front-end) | **MediaPipe Face Landmarker** | Apache-2.0 | $0 | 478 landmarks + 52 blendshapes; runs in the PWA (WASM) and on-device; video + photos. |
| Face identity shape (video) | **FLAME 2023 Open** fit via **DECA / EMOCA / SPECTRE / MonoFaceCompute** | CC-BY-4.0 (FLAME 2023 Open) | $0 | Use 2023 Open only. Seconds per image on consumer CUDA GPU; free Kaggle/Colab tiers suffice. |
| Face identity shape (photos) | **MICA** (+ DECA for detail) | CC-BY-4.0 (FLAME 2023 Open) | $0 | Best published shape accuracy (~0.91 mm median); metrical (true scale). |
| Face expression (live, iOS) | **ARKit / Live Link Face** | Apple terms | $0 | TrueDepth only; cannot process recorded video. |
| Face expression (cheap live route) | **iFacialMocap** | App licence | **$7.99 one-time ⚠️ paid — needs Jay's approval** | ARKit on Face ID devices, MediaPipe fallback; streams to Blender/Unity. |
| Body shape (photos) | **SAM 3D Body + MHR** | SAM License (commercial OK) / Apache 2.0 | $0 | Single photo → rigged GLB + BVH; 12 GB VRAM. Verify shape accuracy before trusting. |
| Body shape (parametric) | **Anny** | Apache 2.0 | $0 | Semantic shape params; use native topology. |
| Body pose / motion (video) | **HMR 2.0 / 4DHumans** | Code MIT, **SMPL dependency — research/reference only** | $0 | Front-end for pose; retarget onto the scanned mesh, never ship SMPL meshes. |
| Body scan (static, measured) | **RealityScan** (Epic) | Free <$1M/yr revenue | $0 | 60–150 photos, three orbits; texture to 16K; CLI decimation. Phone + desktop. |
| Body scan (static, open source) | **Meshroom / COLMAP (+ OpenMVS)** | MPL-2.0 / BSD | $0 | No photo cap, no upload; needs NVIDIA CUDA GPU for dense step. |
| Phone capture (free) | **RealityScan Mobile / KIRI Engine / Scaniverse** | App ToS | $0 | Free tiers with usable exports; KIRI has the most generous free export terms. |
| Appearance avatar (optional) | **ExAvatar / GaussianAvatar** | Code MIT-ish, **SMPL-X dependency — research/reference only** | $0 | ~10 s phone video → photoreal drivable avatar; renderable, not a game mesh. |
| Photoreal reference (optional) | **Nerfstudio** | Apache-2.0 | $0 | NeRF/3DGS; reference and texture source only, not the character path. |
| Rig / cleanup / bake | **Blender 5.2** (already in use) + FLAME Blender add-on | Blender GPL / add-on terms | $0 | Retopo, weight transfer, 52 shape keys, texture + normal bake, de-lighting. |
| Game target | **Unreal Engine** (MetaHuman as fidelity reference; 52-ARKit-compatible rig) | Epic terms | $0 | MetaHuman is the fidelity ceiling and the rig format reference — not a phone scanner itself. |

### Build order

1. **Phase 0 — decisions (before any code).** Confirm the licence-safe parametric bodies (Anny + SAM 3D Body / MHR) and FLAME 2023 Open only. Decide whether to seek a commercial SMPL licence at all — if not, SMPL stays research-only forever. Verify every licence text at download time.
2. **Phase 1 — face from video (the core).** MediaPipe front-end → FLAME 2023 Open fit (SPECTRE/MonoFaceCompute) → identity mesh + 52 blendshapes. **Prove on ONE clip first**, measured gate (face ≤2 mm), before rolling out to the library.
3. **Phase 2 — face texture.** Multi-view photo bake onto the fitted mesh; RealityScan/Scaniverse cross-check where a cooperative multi-view capture exists. Target 4096×4096 face map.
4. **Phase 3 — body shape from photos.** SAM 3D Body / Anny as the parametric base; photogrammetry (RealityScan/Meshroom) as the measured cross-check. Target body circumference bias ≤10 mm.
5. **Phase 4 — body motion.** HMR 2.0 as front-end only; retarget onto the scanned mesh. Never ship SMPL meshes.
6. **Phase 5 — rig + cleanup pipeline.** Retopo, weight transfer to the model's own rig (or the standard game skeleton for self-scan avatars), 52 shape keys, texture + normal bake, de-lighting, measured gate, watched moving in the game.
7. **Phase 6 — phone self-scan in the PWA.** MediaPipe WASM tier first (every phone); native depth tier (TrueDepth/LiDAR) second. Guided capture flow (silhouette, light check, A-pose, clock turn), on-device by default, cloud only on explicit opt-in.
8. **Phase 7 — privacy + consent + delete flows.** Written consent before first capture, delete-my-scan deletes everything, no biometric use beyond the avatar. **This ships before any player scan ships — not after.**

### What this design does NOT do

- It does not buy anything. Every paid item above is flagged and needs Jay's separate approval.
- It does not upload any player's scan anywhere. Cloud is opt-in only, named processor/region/retention, delete-after-use.
- It does not use SMPL/SMPL-X or older FLAME for adult content. The licence bans are hard, even for private use.
- It does not present a scan as a finished model. A scan that fails the measured gate is re-captured or re-fitted, never shipped with an excuse note.
- It does not claim "0.1 mm accuracy" or any other vendor marketing figure as a fact. Measured numbers only, with sources.

---

## Sources

- FLAME model + licence: https://flame.is.tue.mpg.de/index.html ; https://flame.is.tue.mpg.de/modellicense.html
- DECA / EMOCA / MICA / SMIRK NoW errors: arXiv:2207.01113 ; arXiv:2304.12483 ; https://arxiv.org/html/2607.23657
- FaceSnap / FLAME fitting 0.79 mm, FaceSnap 0.47 mm: https://export.arxiv.org/pdf/2608.31033
- MediaPipe Face Landmarker (478 landmarks, 52 blendshapes, Apache-2.0); head-pose error ~11°: Sensors 2022, DOI 10.3390/s22186850
- MediaPipe → FLAME fit practice (~3–4 px RMSE): https://github.com/bizanator/comfyui-braindead/blob/HEAD/docs/face-wrap.md
- ARKit blendshapes / iFacialMocap: https://www.banuba.com/blog/best-face-tracking-sdks-for-real-time-video-conferencing-in-2025
- Nerfstudio / 3DGS tools: https://www.thefuture3d.com/software/nerfstudio/ ; SyncTalk++: https://arxiv.org/html/2506.14742v1
- ExAvatar (SMPL-X + 3DGS, ~10 s monocular video): https://arxiv.org/html/2407.21686v1 ; https://mks0601.github.io/ExAvatar
- HMR 2.0 / 4DHumans: MPJPE 70.0 mm, PA-MPJPE 44.5 mm on 3DPW — https://www.emergentmind.com/papers/2305.20091
- PromptHMR / TokenHMR / HMR 2.0 comparison table: https://github.com/minotrey/dust3r-paper-collection/blob/HEAD/docs/reconstruction/show.md
- SMPL-X licence (non-commercial + porn ban): raw.githubusercontent.com/vchoutas/smplx/main/LICENSE
- Anny (Apache 2.0, semantic shape params): https://arxiv.org/html/2511.03589 ; https://github.com/naver/anny
- SAM 3D Body + MHR: https://creativeaishow.com/sam-3d-body-is-now-free-in-comfyui ; https://dev.to/arkadiuss/a-3d-body-scan-for-nine-cents-without-smpl-4me1
- Photogrammetry free tools + photo counts: https://www.meshy.ai/blog/free-photogrammetry-software ; https://kimono-oyaji.com/en/photogrammetry-smartphone-01-en/ ; https://www.gamearter.com/blog/meshroom-3d-scanning-with-photogrammetry ; https://vagon.io/blog/free-vs-paid-photogrammetry-meshroom-or-agisoft-metashape
- Phone scan apps, free tiers, exports: https://www.photo3dtools.com/blog/photo-to-3d-model-free-which-free-tiers-are-actually-usable.html ; https://3dprinting.com/scanners/3d-scanning-with-your-phone/ ; https://www.thefuture3d.com/blog/gaussian-splatting-software-tools-compared-2026/ ; https://kimono-oyaji.com/en/photogrammetry-smartphone-01-en/
- Luma AI terms/pricing: https://lumalabs.ai/legal/terms-of-service
- Quality bar (texture sizes, LODs, MetaHuman 60k tris / 710 blendshapes, texel density): https://threedium.io/3d-model/game-ready ; https://threedium.io/create/3d-models/avatars/metaverse ; https://forums.unrealengine.com/t/i-downloaded-a-metahuman-with-8k-textures-in-unreal-engine-5-6-but-in-the-texture-folder-it-only-shows-2k-textures-where-can-i-find-the-8k-face-texture/2600854/7
- Phone torso/body accuracy (MDPI Sensors 2025, 6 apps): https://www.mdpi.com/1424-8220/25/15/4596/pdf
- Whole-body Polycam vs Fit3D (MDPI Sensors 2026, 144 participants): https://www.mdpi.com/1424-8220/26/19/6143
- Face accuracy head-to-head (preprint Feb 2026, caliper ground truth): https://www.preprints.org/manuscript/202602.0496/v1/download
- Polycam + Luma clinical volume test (PLoS ONE 2024): https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0313542
- Phone capture flows (PlateLens, Bellus3D, Sanimate): https://platelens.app/support/local-3d-body-scan ; https://www.tapsmart.com/news/face-off-3d-model-head/ ; https://www.crosslink.io/2021/03/10/3d-selfies-and-scans-with-your-iphone-try-this-out/ ; https://smsakeefsani.hbitcorp.com/apps/sanimate/
- Skin-tone bias (2026 benchmark, 5.3× false non-match Fitzpatrick 4–6): https://rjwave.org/ijedr/papers/IJEDR26A1182.pdf ; https://www.caracomp.com/education/facial-recognition-image-capture-bias-before-algorithm
- Privacy (GDPR Art. 9, BIPA, Apple Photos faceprints ruling, MetaverseME / PlateLens policies): https://www.iadb.org/en/blog/modernization-state/public-administration/face-id-our-biometric-facial-data-being-safeguarded ; https://ppc.land/apple-loses-bid-to-end-illinois-suit-over-faceprints-in-iphone-photos/ ; https://www.metaverseme.com/privacy
- Ready Player Me shutdown (Netflix acquisition, services wound down 31 Jan 2026): https://www.anygen.io/showcase/ready-player-me/index.html ; https://avatarsdk.com/blog/2026/08/31/avatar-platforms-2026-whos-alive-whos-gone/
- HRM²Avatar (SIGGRAPH Asia '25, 5-min capture, 2K@120 fps splat avatar): https://storage.googleapis.com/lacuna-pdfs-lunar-airport-385023/pdfs/5d/2f/5d2fa7f25e76d2a3eef5284d65526ea6bd493661a78bbc05427b011c114bd0b8.pdf
