# NATIVE-PACKS CLEAN-ROOM SPEC — W18 (CEILING Phase 3)

**Lane:** W18 · **Date:** 2026-11-16 · **Status:** SPECIFICATION — buildable, no code in this PR, no video proof owed for a spec
**Repo path:** `docs/build-a-bitch/ceiling/w18/NATIVE-PACKS-CLEAN-ROOM-SPEC.md`
**Companions in this PR:** `W18-REPORT.md` (D-MAP §7 per-item reporting), `OPEN-FINDINGS-W18.md` (ranked open findings in living-log format, paste-ready for REALISM-STACK.md §11 — the fold-in PR itself is NOT opened by this lane), `MIS-PULL-GUARDRAILS.md` (durable mis-pull record).

**What this spec is:** for each of the three paid clean-room targets named in R6 §9.6 / STACK-RANKED §5 A2 — Genesis 3 & 8 Face Controls ($50.95, FACS), Ultimate Natural Bend Morphs ($29.95, 98 JCMs/MCMs), Auto-Rig Pro ($50 Full / $25 Lite, corrective shape-key tooling) — a buildable specification for **OUR OWN free version in original code**: what it must do, inputs/outputs, file formats, acceptance tests, and what it must NOT copy.

**What this spec is not:** a purchase list. Nothing here is "buy this". No paid artefact was downloaded, opened, cracked, or inspected beyond its **public store page / public documentation**, read this lane (URLs + read dates in §0). Every behaviour below is sourced from public behaviour/docs only, or from free sources already verified in the program.

## §0 — Clean-room rules (binding on every build lane that implements this spec)

1. **Study public behaviour/docs only.** The paid product's store page, public manual, public tutorial descriptions, and public forum statements are the study material. Never the paid artefact itself: no .DUF morph deltas, no preset values, no add-on source code, no tutorial video files, no installer contents. If a value can only be known by opening the paid file, it is **derived from our own models by measurement instead** — never guessed, never copied.
2. **Derive, don't transcribe.** Driver curves, sculpted deltas, and parameter defaults are authored from our own models' measurement (bone names, vertex weights, joint ranges, morph audits) and from the free public references named per spec (CMU FACS table, ARKit-52, Blender Manual). The paid product tells us *what capability exists and what its public controls are named*; it never tells us the numbers.
3. **Licence logged honestly next to every item.** Licence never gates *studying* a method. It decides what code/data can be pulled and shipped. The three paid targets are all **methods reference only** (proprietary DAZ store licence for the two DAZ packs; Auto-Rig Pro "multiple licenses" per its Superhive page — see Spec C §C.0). Our own builds are original code under the repo's own terms; nothing paid is redistributed.
4. **Native topology is the floor.** Correctives, drivers, and tooling run ON the topology that came with each model. Never decimate, proxy, re-topo down, or strip rig/physics/features to make a tool run.
5. **Per-model first, generic second.** Every spec is proven on ONE model first (named per spec), then rolled out. A generic tool that has never been run on a real model in this line is not done.
6. **FSMP boundary.** If a build lane implementing this spec touches FSMP (GPL-3.0), it records both licence options and marks the decision owed — **W18 does NOT decide the FSMP GPL-3.0-vs-clean-room question** (parent decision, gate before W10; STACK-RANKED §5 A4). Nothing in this spec requires FSMP.

### §0.1 — Sources read this lane (public behaviour, 2026-11-16 ~21:25 UTC)

| Source | What it establishes | Verdict |
|---|---|---|
| https://www.daz3d.com/genesis-3--8-face-controls | Face Controls $50.95, SKU 78485, G3/G8 F+M, .DUF, FACS-based, 50 expressions, FACS poses GFC 01–45, phonemes 46–90, 3 mocap examples | FETCH-VERIFIED |
| https://www.daz3d.com/ultimate-natural-bend-morphs-for-genesis-8-female | Natural Bend $29.95, SKU 64807, 98 morphs, 8 arm + 8 leg + 2 head-neck corrective shapes, 4-stage knee, carpal bones, neck/scapula drivers | FETCH-VERIFIED |
| https://superhivemarket.com/products/auto-rig-pro | Auto-Rig Pro $50.00 Full (Lite $25 carried from R6, not shown on this page), corrective-shape-key tool, secondary controllers, joints fans, shape-key driver tool, Remap, FBX/GLTF export | FETCH-VERIFIED |
| https://www.renderhub.com/biogearz3d/bg3d-riley-for-genesis-8-and-8-1-female | BioGearZ3D method pattern: 40 morphs, 23 JCMs, keyed shins, manual hip/thigh corrections, $19.99 | FETCH-VERIFIED as method |
| https://mustard3d.eu/docs/import-daz-outfits/ | Diffeomorphic outfit/shape-key workflow (re-read in full this lane) | FETCH-VERIFIED |
| CMU FACS AU→muscle table (cs.cmu.edu) | Ekman AU inventory + intensity A–E + emotion prototypes | FETCH-VERIFIED (R8, carried — not re-fetched by this lane) |
| Blender Manual — Rigify `faces.super_face` / glTF `export_morph` | Face-rig types; shape-key → morph-target export rules | FETCH-VERIFIED (R6 / D-MAP, carried) |

### §0.2 — Shared inputs every spec assumes (already in hand, no new pull)

- **Diffeomorphic DAZ Importer v5.2.0** (GPL-2.0-or-later) — landed W0, PR #200. Carries G8F morphs/JCMs/expressions/FACS into Blender as shape keys + drivers. The DAZ-side source for Specs A and B.
- **Blender 5.2** (GPL) — shape keys, drivers, Sculpt mode, glTF exporter (`export_morph`, relative keys only, `export_apply=False`).
- **Rigify** (GPL, ships with Blender) — Adri IS Rigify (727-joint control rig, 189 weighted); the Rigify-side base for Spec C.
- **ARKit-52** — the interchange spine (D-MAP §10.8, R1). Every face driver emits it; per-model mapping tables are own-build (W2).
- **Preset schema v1** (`docs/build-a-bitch/squishyfx/presets/<model>.json`, extended by W7/W8-W9) — the shared per-model asset contract. Corrective/face-driver data lives here or in a sibling JSON under the same schema rules — **no second schema**.
- **W5/W6 pipeline code** (PRs #203/#207) — pop repair, One Euro, retarget_noamp, hands solve. The mocap-side precedent for "own-build tooling in original code".

---

## SPEC A — OWN FACS DRIVERS (clean-room Genesis 3 & 8 Face Controls)

**Paid reference:** Genesis 3 & 8 Face Controls, Faux2D / DAZ Originals, SKU 78485, **$50.95**, proprietary DAZ store licence, .DUF format. Compatible figures: Genesis 3 Female/Male, Genesis 8 Female/Male. **Methods reference only — never buy, never download.**

### A.1 — What the paid product publicly does (from its store page, read this lane)

- "Utilizes the FACS-based facial control system which uses the underlying Genesis 3+8 armature to create all human facial expressions possible." **Bone-driven, no morphs** — 100+ hidden FACS parameters driving dozens of face bones at once (R6 §0.2 P5).
- **50 pre-made expressions** in 10 categories × 5 variants: Anger, Confusion, Contempt, Desire, Disgust, Excitement, Fear, Happiness, Sadness, Surprise (01–05 each).
- **FACS poses GFC 01–45** (each with Left / Right / bilateral variants where applicable): Brow Raise, Inner Brow Raise, Outer Brow Raise, Brow Lower, Cheek Raise Lid Compress, Upper Lid Raise, Lid Tightener, Lips Towards Each Other, Upper Lip Raise, Nasolabial Furrow, Lip Corner Pull, Sharp Lip Pull, Dimpler, Lip Corner Depressor, Lower Lip Depressor, Chin Raiser, Lips Pucker, Tongue Show, Lip Stretcher, Lip Funneler, Lip Tightener, Lip Presser, Jaw Drop, Mouth Stretch, Lips Suck, Jaw Thrust, Jaw Side Left/Right, Jaw Clench, Bite, Blow, Puff, Suck, Lip Wipe, Nostrils Constrict, Nostrils Flare, Jaw Down Lips Closed, Mouth Side Left/Right, Blink, Nose Wrinkle, Lips Part, Duck Lips, Nostril Up, Gaze (Cross Eyes / Down / Left / Right / Up).
- **Phoneme poses GFC 46–90** (visemes: B, P, M, D, J, ZH, CH, SH, OA, AW, AR, KW, OO, OR, OI, OU, W, TH, KS, IE, E, AE, I, N, EE, U, AIR, EAR, NG, S, T, Y, F, V, R, A, UE, Z, ER, G, K, H, O, L — several with v1/v2 variants).
- 3 mocap examples, tutorial videos (.MP4), Dynamixyz-to-DAZ Studio pipeline files (FACE_CONTROLS .MB, 136 reference images, retargeting profiles .PRL). **None of these files are study material for the clean-room build** — they are paid artefacts. The public *list of pose names* above is the behaviour studied.

### A.2 — THE NUMBERING TRAP (read this before mapping anything)

**The vendor's GFC numbers are NOT Ekman AU numbers.** GFC 01 is "Brow Raise", GFC 13 is "Dimpler", GFC 40 is "Blink" — Ekman AU 1 is inner brow raiser, AU 14 is dimpler, AU 45 is blink. Any build lane that maps GFC 13 → AU 13 by number will wire the wrong muscle. The mapping is by **name + CMU FACS table**, never by number. The CMU FACS AU→muscle table (Ekman & Friesen 1978, 2002 revision — FETCH-VERIFIED in R8) is the authority; the GFC pose-name list is the target set. Provisional name-derived mapping (to be verified on the model, §A.6): GFC 05 Cheek Raise Lid Compress ≈ AU 6; GFC 11 Lip Corner Pull ≈ AU 12; GFC 13 Dimpler ≈ AU 14; GFC 40 Blink ≈ AU 45; GFC 23 Jaw Drop ≈ AU 26/27; GFC 09 Upper Lip Raise ≈ AU 10; GFC 10 Nasolabial Furrow ≈ AU 9/10 region. **AU 13 (cheek puffer, levator anguli oris) + AU 14 (dimpler, buccinator) are the FACS codes for the cheek-tent defect** (R8) — they are the highest-priority AUs in this spec, and they connect directly to W7's `face/cheek` Verlet zone.

### A.3 — What our own version must do

1. **AU inventory (Ekman, from the CMU table):** AU 1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 27, 28; eye AUs 41–46; head AUs 51–58; eye/gaze AUs 61–64. Intensity A–E mapped to a 0–1 float (A=0.2, B=0.4, C=0.6, D=0.8, E=1.0 — our own scale choice, labelled as such; the FACS Manual itself is paid, methods reference only).
2. **Per-model AU→bone driver table:** for each AU, the face bones it drives (by bone name on THAT model — Adri's 137 face bones / 47 mouth bones; Kiriko's G8 face rig; Megami's 92 distinct face controls), each bone's rotation/translation per unit AU intensity, left/right/bilateral variants, and combination rules. Additive by default, clamped at anatomical range; known prototypes from Cohn, Ambadar & Ekman 2005 (carried from R8): Happy 6+12; Sadness 1+4+15; Surprise 1+2+5B+26; Fear 1+2+4+5+20+25; Anger 4+5+7+23; Disgust 9; Contempt R12A+R14A.
3. **50-expression preset library (own-built):** the same 10 categories × 5 variants as the public list (§A.1), each expressed as an AU combination in our own AU inventory — authored from the CMU emotion prototypes + our own-eyes reference, NOT from the paid presets. Names may mirror the public category names (they are ordinary emotion words); the AU weights are ours.
4. **Phoneme/viseme set:** the 17 G8 viseme dials (via Diffeomorphic import) + the public phoneme list (§A.1) as a viseme→AU/jaw mapping, feeding the same driver table. Lip-sync input is ARKit-52 / Audio2Face-3D (W4) — the AU table is the last mile, not the driver.
5. **Runtime:** bone rotations driven per frame in three.js from AU tracks (or baked as morph animation / bone animation in GLB). Must coexist with the ARKit-52→model mapping table (W2) — AUs and ARKit-52 are two inputs to the SAME face, not two faces. The mapping between them is part of this spec's build (ARKit jawOpen ↔ AU 26/27, ARKit cheekPuff ↔ AU 13, etc. — authored per model, verified on the model).

### A.4 — Inputs / outputs / file formats

| Item | Format | Notes |
|---|---|---|
| AU driver table (per model) | JSON, `docs/build-a-bitch/ceiling/w18/facs/<model>-au-drivers.json` (schema defined by the build lane, versioned `facs-drivers/v1`) | Fields: `au`, `name` (Ekman), `intensity_range` [0,1], `targets`: [{`bone`, `rotation_deg` [x,y,z] per unit intensity, `translation_mm` [x,y,z] per unit intensity, `side`: L/R/both}], `combination_notes`. Bone names must exist on the model's rig — validated by script, never hand-asserted. |
| AU track (input) | CSV or JSON: `frame, au, intensity` (one row per AU per frame), or ARKit-52 weights → AU via the W2 mapping table | Accepts MediaPipe / OpenFace / OpenFACS AU output (OpenFACS MIT, SEARCH-VERIFIED — its AU→3D-face table concept ports, not its DAZ3D base model). |
| Blender builder | Original Python script, `build_fac_drivers.py` | Reads the JSON table, creates drivers on the model's face bones, exposes one custom property per AU (0–1) + one per preset expression. Additive only; never edits the base rig. |
| Runtime | three.js: AU weights → bone rotations per frame; or baked GLB animation clip | Must run on the served GLB's rig. Until Adri's 557-key source exists (W1 CLOSED — NOT FOUND; W0 re-derivation gated on the DAZ base .duf), AU drivers run against the Blender import / workhorse GLB, baked as animation — same rule as D-MAP §1B-0. |
| Preset library | JSON, same schema, `presets` block: 10 categories × 5 AU combinations | Own AU weights; category names are public emotion words. |

### A.5 — What it must NOT copy

The paid .DUF file, its hidden FACS parameter values, its preset expression values, its tutorial videos, its Dynamixyz pipeline files (.MB/.PRL/reference images), its driver curves. Our AU→bone numbers come from **our own models' bone layouts + CMU table + own-eyes calibration**, never from the paid file. If the paid product's exact per-bone values cannot be derived from public sources, that is a measurement job on our own rig, not a reason to open the paid file.

### A.6 — Acceptance tests (all must pass before the build lane reports done)

1. **Neutral test:** all AU weights 0 → face exactly at rest (zero bone delta, verified numerically).
2. **Isolation test:** each AU at 1.0 moves ONLY its named region — checked by landmark displacement (MediaPipe 478-pt track of the driven render) + own-eyes. No AU may move the jaw when it is not a jaw AU; no AU may move the opposite side when set Left/Right.
3. **Cheek-tent link:** AU 13 + AU 14 at 1.0 produce visible cheek puff/dimple in the same region W7's `face/cheek` Verlet zone covers; direction matches the source hook frames (own-eyes).
4. **Prototype test:** the 7 emotion prototypes (Happy, Sadness, Surprise, Fear, Anger, Disgust, Contempt) read as those emotions on the model, own-eyes, vs reference stills.
5. **Range test:** no bone exceeds its measured anatomical range at AU 1.0; bilateral symmetry within measurement tolerance at equal L/R weights.
6. **Runtime test:** AU track → three.js bone animation plays on the served GLB rig without rig errors; or baked GLB clip verified with `measure_glb.py` + own-eyes video.
7. **Proof:** fresh proof video (unique filename) of the NEW capability only — AU isolation + one prototype expression on the proof model — own-eyes verdict in the report. (Spec lane owes no video; the BUILD lane does.)

### A.7 — Build order

Adri first (137 face bones, GNM 383-param face of record — the AU table is the dense-measurement counterpart to GNM's sparse controls), then Kiriko (stock G8F — the direct-fit case, via Diffeomorphic import), then Megami (92 distinct face controls, face/glam hub). Vielra/Mae Okyra/Da'Ree follow only after their morph audits land (W15/W16) — their AU tables map onto their own morph sets, not onto DAZ bones.

---

## SPEC B — OWN 98-MORPH-CLASS CORRECTIVE SET (clean-room Ultimate Natural Bend Morphs)

**Paid reference:** Ultimate Natural Bend Morphs for Genesis 8 Female, K.H. Image Studio, SKU 64807, **$29.95**, proprietary DAZ store licence, .DUF format. Compatible figure: Genesis 8 Female. **Methods reference only — never buy, never download.**

### B.1 — What the paid product publicly does (from its store page, read this lane)

- "A set of JCMs and MCMs to enhance the joint bendings of Genesis 8 Female characters to appear more natural and appealing. Sculpted in Zbrush for a universal fit, altogether **98 morphs** express natural human anatomy and muscular movement."
- **Thigh/buttock definition:** when thighs bend forward, buttocks look natural; **multi-rotational JCMs** allow leg movement with minimum distortion at thigh/pelvis joints and natural thigh muscular definition; legs flexible enough for extreme poses (ballet splits) while retaining natural thighs.
- **Bent knee:** **four stages of bent-knee definitions per shin** for the complexity of knee shapeshifts when the shin bends.
- **Elbow bend:** carpal bones are defined.
- **Neck movement:** morphs connected to Pose Control: Neck-Head parameters — Up-Down, Side-Side, Twist — all three sculpted to express the complex muscularity of the neck.
- **Scapula/armpit:** morphs connected to the collar bones — Front-Back, Bend Up-Down, Twist — sculpted to express shifting scapula shapes.
- **Shape dials listed:** 08 Arm Corrective Shapes, 08 Leg Corrective Shapes, 02 Head-Neck Corrective Shapes (18 named dial groups; the 98 total includes the per-stage/per-axis JCMs behind them).
- **Individual parameter control:** JCMs categorised individually; strength dialable per morph. Parameters under Genesis 8 Female > Actor > Full Body > Real World > K.H. Image Studio > Ultimate Natural Bend Morphs.

### B.2 — What our own version must do

Build a per-model corrective set in the **same five categories** (the categories are public behaviour; the sculpted deltas are ours):

| # | Category (public) | Our corrective inventory (minimum, per model) | Driver source (our rigs) |
|---|---|---|---|
| B-1 | Thigh / buttock on forward bend | ≥4 morphs: thigh-forward L/R, buttock-compression L/R, pelvis-crease L/R (or per-side equivalents) — multi-rotational: each driven by thigh bend AND hip twist, not bend alone | Thigh + hip joint rotations (Rigify DEF-thigh / G8 thigh + pelvis) |
| B-2 | Bent knee, 4 stages per shin | 4 staged morphs per shin (e.g. 30° / 60° / 90° / 120° bend — exact stage angles measured from the model's own knee, not assumed) | Shin bend angle, staged interpolation (only the two adjacent stages active at any angle) |
| B-3 | Elbow bend + carpal definition | ≥2 morphs per elbow (bend + forearm twist/carpal), staged like the knee (2–3 stages) | Forearm bend + twist |
| B-4 | Neck muscularity | 3 morphs minimum: neck up-down, side-side, twist (sternocleidomastoid/trapezius read) | Neck-head pose parameters (Rigify neck chain / G8 neck) |
| B-5 | Scapula / armpit | 3 morphs minimum: collar front-back, bend up-down, twist | Collar-bone rotations |

Plus, per the **BioGearZ3D method pattern** (FETCH-VERIFIED as method, Riley listing re-read this lane — 40 morphs, 23 JCMs, $19.99, proprietary RenderHub):
- **Per-character sculpt, never generic:** each model's JCM set is sculpted for THAT body (Riley's JCMs are "carefully sculpted in zBrush and are never duplicated as each character is made from scratch"). Our sculpt is in Blender Sculpt mode on our own meshes — same principle, free tool.
- **Keyed shins:** the shin JCM bend cycle starts when the shin nears the back of the thigh (not from 0°) — adopt the keyed-start driver shape, with the trigger angle measured per model.
- **Manual hip/thigh corrections:** 2 manual (non-driven) correction morphs per model, dialled by the artist for poses the drivers miss — same role as Riley's 2 Manual Hip/Thigh Corrections.
- **JCMs baked into body/head** so they travel with the morph set; a centerline smoother + a projection/clothing-helper morph per model (Riley's pattern) for clothing fit.

**Total target:** 98-morph-class — the build lane's set must cover all five categories with staged drivers; the exact count per model is whatever its joints need (Kiriko stock G8F ≈ the full 98-class; Adri/Megami fewer where their rigs differ — the count is reported, never forced to 98).

### B.3 — Inputs / outputs / file formats

| Item | Format | Notes |
|---|---|---|
| Corrective morphs | Blender relative shape keys on the model's mesh (one key per corrective), `export_morph=True` to GLB morph targets | Relative keys only (absolute keys do NOT export — D-MAP §1B-0). `export_apply=False`. Verified in the shipped GLB with `measure_glb.py` before any driver is wired to it. |
| Driver table (per model) | JSON manifest, `docs/build-a-bitch/ceiling/w18/correctives/<model>-jcm.json` (schema `jcm/v1`) | Fields: `morph`, `category` (B-1…B-5), `driver_joint`, `driver_axis`, `stage_angles_deg` (for staged keys), `keyed_start_deg` (keyed shins), `strength_default` (0–1, dialable — the paid product's "individual parameter control"), `sculpt_notes`. |
| Sculpt procedure | Blender Python + Sculpt mode, original script `sculpt_corrective.py` | Pose joint to stage angle → duplicate mesh state as shape key → sculpt delta with Draw/Grab brushes → store. Manual fixes per Mustard3D troubleshooting (add a shape key, set to 1, Sculpt Draw to fix clipping) — same public method, our own hands. |
| Clothing transfer | Diffeomorphic Transfer Shape Keys (search `pJCM`, `FBM`, `PBM`, `Glut`, `Breast`, `SCR`, `SG`) per the Mustard3D guide (FETCH-VERIFIED) | Correctives transfer to outfits the same way — the clothing-fit path for Adri/Kiriko/Megami. |
| Runtime | three.js `morphTargetInfluences` driven by joint angles per frame, or baked morph animation in GLB | Driver evaluation must match the Blender driver curves (same stage angles, same keyed starts) — one table, two runtimes. |

### B.4 — What it must NOT copy

The paid .DUF file, its 98 sculpted morph deltas, its ZBrush source, its per-morph strength defaults (derive ours from our own bend tests), its preset shapes. Our deltas are sculpted on OUR meshes at OUR joint angles. The five categories and the staged/keyed driver *ideas* are public behaviour; the shapes are ours.

### B.5 — Acceptance tests

1. **Bend test (own-eyes + measurement):** at each staged angle, the joint region shows no volume collapse, no clipping, no candy-wrapper twist — before/after stills per stage, per joint, on the proof model.
2. **Split test:** thigh-forward bend to the model's extreme pose (the paid product's ballet-split claim, tested on OUR rig's range) keeps thigh/pelvis shape natural — own-eyes.
3. **Knee staging test:** shin bend swept 0→max shows smooth handoff between the 4 stages (no popping — measured as max per-frame vertex delta at the knee, plus own-eyes).
4. **Keyed-shin test:** shin JCMs stay at 0 until the keyed-start angle, then ramp — verified numerically from the driver table.
5. **Clothing test:** one outfit transferred via the Mustard3D terms follows the correctives without clipping at a bent-knee + thigh-forward pose.
6. **Export test:** corrective morphs present in the shipped GLB (`measure_glb.py` count matches the manifest) and drivable in three.js.
7. **Proof:** fresh proof video of the NEW correctives only (bend sweep before/after, unique filename) — build lane owes it; spec lane does not.

### B.6 — Build order

Kiriko first (stock G8F — direct fit, the paid product's own target figure; proves the five categories with no fit risk), then Adri (Genesis-style — fit must be proven from the DAZ side via W0, not assumed), then Megami (v25 Parvati line — correctives belong on v25, not the served 52/54-bone rig, per R6 §5). Vielra/Mae Okyra/Da'Ree: per-character JCM sets authored on their own joints only after their rig measurements land (W15/W16) — no G8 set is ever applied to a non-Genesis rig.

---

## SPEC C — OWN CORRECTIVE-SHAPE-KEY TOOLING (clean-room Auto-Rig Pro)

**Paid reference:** Auto-Rig Pro, Artell / Lucky3D, Superhive (formerly Blender Market), **$50 Full / $25 Lite** (Full $50.00 verified on the Superhive page read this lane; Lite $25 carried from R6's Superhive listing text, not shown on the page fetched this lane). **Methods reference only — never buy, never download.**

### C.0 — Licence note (read first)

R6 records Auto-Rig Pro as "GPL (add-on; per Superhive listing)". The Superhive page fetched this lane says only "Auto-Rig Pro is released under **multiple licenses**" (linking lucky3d.fr). **Both are logged; neither is resolved by this lane.** The build lane must confirm the licence at lucky3d.fr before treating any ARP code as GPL-pullable. **This spec needs no ARP code either way** — it specifies original-code tools built on Rigify + Blender's own systems, so the ARP licence question does not gate the build. If the build lane confirms GPL, it may *read* ARP's public docs as additional behaviour reference; it still writes original code.

### C.1 — What the paid product publicly does (from its Superhive page, read this lane)

- Blender add-on to rig characters, retarget animations, export to FBX/GLTF (Unity, Unreal, Godot settings).
- **Smart feature:** automatic bone placement for humanoids (AI-powered); non-humanoids without it; non-destructive, editable result.
- **Modular rigs:** fingers, wings, toes, spine, neck, tail, breasts, ears; duplicate/remove limbs.
- **Secondary Controllers:** "offer a unique control over the pose… dedicated to fine pose sculpting, cartoon effects, bending, stretching. Three deformations mode in option: Twist (exportable to Fbx and bendy-bones based), Additive (exportable to FBX), Bendy-Bones (Blender only). Just use them instead of corrective shape keys, or as a complement."
- **Corrective Shape Keys:** "can be created easily with a dedicated tool supporting IK-FK bone chains."
- **Joints Fans:** "helper bones in option, allowing correct volume preservation in tricky areas such as elbow, wrist, thigh, knee, even if 'Preserve Volume' skinning (Dual Quaternions) is disabled."
- **Shape-key drivers creation tool.** Advanced facial setup with automated placement. IK-FK snap. Remap (retarget any armature action to another, different bone names/orientations, BVH/FBX, IK feet/hands). Multiple twist bones for volume preservation in game engines. Soft-Link stretchy bones. Shape Keys (blend shapes) support in export.

### C.2 — What our own version must do (three tools, one original-code Blender add-on)

The build is **three tools**, not a rigging suite. We already have rigs (Rigify on Adri; Genesis on Kiriko/Megami via Diffeomorphic; author rigs on Vielra/Mae/Da'Ree). The gap is only the corrective tooling. Scope is deliberately narrow — a build lane that re-implements Smart bone placement or Remap has left this spec (Remap already exists in-repo as `retarget_noamp.py`, PR #203; Smart placement is not needed — our rigs exist).

**Tool 1 — Corrective-shape-key tool (`corrective_keys`).** Pose a joint with its IK-FK chain → capture the deformed mesh state as a relative shape key → auto-create its driver from the driving joint's rotation (with staged multi-key support per Spec B §B.2 and keyed-start support per §B.2/BioGearZ3D pattern). Operator flow: select joint → set stage angle → "Capture corrective" → sculpt delta (optional) → "Create driver" (driver variable = joint rotation, staged interpolation across the stage angles in the JCM manifest). Must support the Spec B five categories out of the box (thigh/buttock, knee stages, elbow/carpal, neck, scapula) as named presets that only fill in the *driver shape* — the sculpted delta is always the artist's own.
**Tool 2 — Secondary-controller tool (`secondary_controllers`).** Bendy-bone twist controllers along limbs as an alternative/complement to corrective keys: a controller bone chain wrapped on the limb's DEF bones (our own layout: 2 twist segments per limb section, twist distributed by weight), with three modes mirroring the public behaviour — Twist (exportable concept: twist baked to bone rotations for FBX/GLTF), Additive (additive rotation layer), Bendy-Bones (Blender-only, bendy-bone segments). The controller must never replace a corrective where a corrective is the measured fix — it is the fine-pose sculpt layer.
**Tool 3 — Joints-fan tool (`joints_fans`).** Helper fan bones at elbow, wrist, thigh, knee: each fan bone is parented to spread the joint's rotation across the joint volume so the cross-section keeps its area (volume preservation without dual-quaternion skinning). Placement rule (ours, from the joint's own skin weights): fan bones sit on the joint axis at the measured joint centre, fanning along the limb's cross-section ring; each fan carries a fraction of the joint rotation proportional to its angular position around the axis. The tool measures the joint cross-section area before/after bend and reports it — the acceptance metric is a number, not a feeling.

### C.3 — Inputs / outputs / file formats

| Item | Format | Notes |
|---|---|---|
| Add-on package | Original Python, `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/` (or the repo's tools location — build lane decides, additive only) | `__init__.py` + one module per tool + `README.md`. Blender 5.2 target. No ARP code, no ARP UI layout. Operators only; never edits the base rig except through the corrective keys/drivers it creates (undoable, named). |
| Corrective manifest | JSON, Spec B §B.3 `jcm/v1` schema (shared with Spec B — one schema, two specs) | Tool 1 reads/writes it. Driver naming convention: `<model>_<joint>_<category>_<stage>` — bone names must exist on the rig (validated). |
| Fan-bone layout | JSON, `joints-fans/v1`: `joint`, `centre` (measured), `fan_bones`: [{`name`, `angle_deg`, `rotation_fraction`}], `cross_section_area_before/after_mm2` | Measured per joint, per model. |
| Export | GLB via Blender glTF exporter (`export_morph=True`, `export_apply=False`) | Correctives survive as morph targets; secondary-controller Twist mode bakes to bone rotations; Bendy-Bones mode is Blender-only and must be flagged as such in the export report (never silently dropped). |
| Tests | Blender headless test script + JSON results | Runs Tool 1–3 on Adri's elbow + knee (the proof joints), asserts the §C.5 tests, writes results JSON. No hand-verified-only claims. |

### C.4 — What it must NOT copy

ARP's add-on source code, its UI layout/panels, its Smart bone-placement solver, its preset rigs (Mike/Anna/Kevin/Nina/Alex), its Remap implementation (we have our own), its X-Muscle integration, its exact secondary-controller bone layout (ours is derived from our DEF chains). Studying the public feature list (§C.1) is the whole of the reference.

### C.5 — Acceptance tests

1. **Tool 1 round-trip:** on Adri's knee, capture a corrective at 90°, create its driver, bend 0→120° — the corrective ramps per the staged table with no popping; the shape key exists in the exported GLB (`measure_glb.py`).
2. **Tool 2 equivalence:** the same knee bend fixed with secondary controllers (Twist mode) shows equal-or-better volume preservation than the corrective-key fix on the cross-section metric — or the report says which won and why (no forced tie).
3. **Tool 3 volume test:** elbow/wrist/thigh/knee cross-section area at full bend stays within 10% of rest (measured, per joint) with fans on, vs the without-fans baseline recorded in the same run.
4. **No-clobber test:** running all three tools on a copy of Adri's rig leaves the base Rigify layers (ORG/DEF/MCH/tweak), the GNM face, and the hook-fix v3 corr untouched (diff of bone lists + shape-key lists before/after).
5. **Export test:** Twist-mode secondary controllers + corrective keys export to GLB and drive in three.js; Bendy-Bones mode is flagged Blender-only in the report.
6. **Proof:** fresh proof video of the NEW tooling only (knee bend before/after with cross-section overlay, unique filename) — build lane owes it; spec lane does not.

### C.6 — Build order

Tool 1 first (it unblocks Spec B's build lane — the corrective set needs a tool to author it), then Tool 3 (volume preservation is the measured gap at every joint), then Tool 2 (fine-pose sculpt layer). Proof model for all three: Adri's knee + elbow. Roll-out: Kiriko (G8F, via Diffeomorphic import), Megami v25 (Rigify-style `.twk/.bend/.twist/.fk/.ik` — the applicable Rigify-side reference per R6 §5c), then the Blender-native models after their measurements land.

---

## §1 — Shared build order + dependencies

1. **Spec A build lane** needs W0 (landed PR #200) + W2 mapping-table method; Adri's AU table can start on the workhorse GLB / Blender import, but live GLB driving waits on a 557-key source (W1 CLOSED — NOT FOUND; W0 re-derivation gated on the DAZ base .duf, LOGIN-GATED).
2. **Spec B build lane** needs W0 (landed) + Spec C Tool 1 (authoring tool) + Kiriko's served-GLB morph gate (W12). Kiriko first.
3. **Spec C build lane** needs only Blender 5.2 + Adri's rig — startable now. Tool 1 first.
4. **All three** report in D-MAP §7 format (pulled-in vs built-ourselves and why, PR number, proof video, remaining gap, licence note). Additive PRs only.

## §2 — What this spec deliberately does NOT cover

- The FSMP GPL-3.0-vs-clean-room decision (parent, gate before W10).
- P8/P9/P10/P11 follow-ups (closed in `OPEN-FINDINGS-W18.md` — P8/P10 prices now FETCH-VERIFIED; P9/P11 remain NOT-RANKABLE with exact reasons).
- The intenzo plugins (O1/O2 + new Softbody O10) — methods reference for defect 3 / W17, closed in `OPEN-FINDINGS-W18.md`; no clean-room spec owed for them here because W8/W9's XPBD core (PR #209) already is the own-build answer to their collision/soft-tissue behaviour.
- Any G8→G8.1/G9 migration (R6 O6 — consideration only, no pull proposed).

## Sources (this lane's own reads + carried verdicts)

- This lane (2026-11-16 ~21:25 UTC, browser.open): DAZ Face Controls page, DAZ Natural Bend page, Superhive Auto-Rig Pro page, RenderHub BG3D Riley listing, Mustard3D outfit guide, RenderHub intenzo Clothes/Hair/Softbody pages, DAZ Big Girl Morphs page, DAZ 101 Expression Library page.
- Carried (not re-fetched): CMU FACS table + OpenFACS (R8); Rigify faces + glTF export rules (R6/D-MAP); Diffeomorphic v5.2.0 (W0, PR #200); W5/W6/W7/W8-W9 landed reports (PRs #203/#207/#206/#209); TOP-FIVE-RANKING.md (PR #204, Megami #5).
- Program sources: `research/R6-per-model-packs.md` (§0.2 P5/P6/P12, §7, §9.6), `research/STACK-RANKED.md` (§5 A2, §6 licence firewall), `research/DRIVER-MAP.md` (§7 reporting format, §8 mechanism, §10 living-log), program `CHECKPOINT.md`.
