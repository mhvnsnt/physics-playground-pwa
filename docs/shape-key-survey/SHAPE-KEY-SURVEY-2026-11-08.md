# Shape-Key Survey — every working model

**Date:** 2026-11-08. **Order:** Jay — check the face shape keys on EVERY model, especially all the working ones, because face keys can drive animations; also any other shape keys (body, animation, anything).

**Method (read-only, nothing saved):** each original `.blend` was opened in Blender 5.2 background mode, every shape key on every mesh printed, file closed without saving. Originals were found by searching the workspace — no paths guessed. Daldri was re-probed from her ORIGINAL download (not just the working copy) to verify the earlier probe. Counts below are measured from the files, not from notes. A second pass counted morph targets + joint names in the shipped GLBs for models with no `.blend` on disk.

**How to read the numbers:** "face keys" = unique key names (a key that exists on 2–3 meshes is counted once here; the per-mesh occurrence count is in the table too). "Face bones" = pose bones whose names match face parts (brow/cheek/eye/jaw/lip/nose/etc.). Small correction applied: the keyword `ear` also matches `forearm`, so forearm bones were subtracted where the name list showed them (Adri 155→~143, Rahkasa deform 4→0, Jessy base rig 4→2).

**Files:** raw probe data `probe_results.json`, classifier `classify_keys.py`, full per-model breakdown `classification.txt`, face-key lists `face_lists.txt`, GLB morph/joint dumps `glb_joints.txt`. Probe scripts `probe_shape_keys.py`, `glb_morphs.py`, `glb_joints.py`, batches `batch_a/b/c.json`, runner `run_probes.sh`.

## Summary — who is best set up for face animation

| Rank | Model | Face keys (unique) | Face bones | Verdict |
|---|---|---|---|---|
| S | **Adri** | **146** (incl. full FACS set) | ~143 | Best in the library. Full FACS blendshapes + expressions + lip/jaw/tongue detail. |
| S | **Qhala** | 26 | **689** | Densest face rig in the library. Keys are plain-English expressions. |
| S | **Lae'zel** | 51 | 191 | Best plain-English set + 48 actions in the file. BG3 face presets included. |
| A | **Pond** | 53 | 103 | Cleanest readable set (blink, brows, mouth a/e/o/u/ch). Blink keys are driver-driven. |
| A | **Conduit** | 40 | 150 | Full 40-expression Daz eJCM library, all driver-driven. |
| A | **Chun-li Summer** | 40 | 150 | Same 40-expression library as Conduit. |
| A | **Kimiko** | 16 | 129 / 156 | 8 eJCM expressions + head morphs; 703 drivers. |
| A | **Kasumi** | 0 | 291 | Bone-only face — no keys at all, but a dense 291-bone face rig. |
| A | **Daldri** | 4 | 420 | Key-poor, bone-rich. Only Smile / Lip bite / Lipples / New face + 12 eye keys. |
| B | **Jessy** | 11 | 24 | Small plain-English set (Smile, Frown, Mouth Happy/Sad, Blinks). |
| B | **Roku** | 9 | 215 | 9 S_* expression keys; big game-skeleton face rig. |
| B | **Melanie Hazelton** | 9 | 55 | Head presets (FEM/MASC/HANA/HANAKO/SHERRIN) + teeth types, not expressions. |
| B | **Scarlett** | 0* | 199 | *Fixed copy only — original `scarlett_base.blend` NOT on disk. GLB keeps 17 morphs. |
| C | **Astra** | 0 | 271 | Bone-only face (271 face bones, no keys). |
| C | **Rahkasa** | 0 | ~72 | No real face keys (the 1 "face" hit is an anatomy key). Control rig has face bones; deform rig has none. |
| C | **Build-A-Bod Female** | 0 | 71 | Body-morph file (269 body keys). No face keys. |
| C | **Megami / Parvati** | 0 | 1 (Head only) | No `.blend` on disk; shipped GLB has 0 morphs and no face rig at all. Needs the most work. |
| ? | **Madelyn** | — (GLB: 61 face morphs) | 24 (GLB) | No `.blend` on disk. GLB keeps 92 body + 61 face morphs. |
| ? | **Ann** | — | — | `.blend` exists but is CORRUPT — will not open (see below). |

## Per-model detail (originals probed)

### Adri — 1,464 keys, 6 meshes — BEST FACE SET
- **File:** `real-model-demo-v2/_adri/Adrii_v5.2.blend` (339 MB).
- **Meshes:** Adri Mesh 557 keys (the 557 reported in earlier work — verified), Pastie 557 (same set duplicated), Dress 151, Bottom 71, Eyelashes 67, Necklace 61.
- **Face keys (146 unique):** a full **FACS set** (`facs_bs_*` — BrowInnerUp, BrowDown, CheekPuff/Squint, EyeLook In/Out/Up/Down, EyeBlink, JawOpen/Forward/Left/Right, MouthSmile/Frown/Pucker/Funnel/Dimple/Press/Roll/Shrug/Stretch, NoseSneer, TongueOut/In/Narrow, MouthClose), the 8-expression eJCM library (Afraid, Angry, Flirting, Frown, Shock, SmileFullFace, SmileOpenFullFace, Surprise), PHM brow/nose/cheek compression, plus fine lip/jaw/tongue controls (Lip Corner Height/InOut, Lips Top/Bottom UpDown, Mouth Open Wide/Height/Width, ZTongue Length/Thickness/Curl/Twist). No dedicated iris/pupil keys — eyes are bone-driven.
- **Face bones:** Adri Rig 727 bones, ~143 real face bones (CenterBrow, Chin, Lip, Nose, browInner/Mid/Outer, belowJaw, etc.). Hair rigs have 0 face bones.
- **Drivers:** 1,458 of 1,464 keys are driver-driven (Daz/Diffeomorphic morph system). Note: loading in background mode prints `evalMorphs2` PyDriver errors — the Diffeomorphic helper isn't loaded headless; the keys and drivers are still in the file.
- **Other:** 198 anatomy keys, 454 body, 483 "other" — mostly add-on morph packs with opaque names (AN/RB/PM series, hashed IDs) that can't be sorted by name alone. 0 actions.

### Qhala — 136 keys, 6 meshes — DENSEST FACE RIG
- **File:** `browser_downloads/sess-730209713/...-Qhala_Upgrade_Version_1.1_XiMddxB.blend` (112 MB).
- **Face keys (26):** blink, cheeks puff, eyebrow angry/down/sad/up, frown, grin, lids angry/sad, lips part, mouth angry/cat/narrow/raise/wavy, pucker, pucker small, smile, smile open, suck, suck in/out/wide, upper angry/surprise — plain English, on `qhala_head` + `qhala_eyelashes` (+ eyebrows).
- **Eye keys (13):** Cornea Bulge, Iris Grow/Oval/Shrink/Square + Convex, Pupil Size/Cat/Goat/Heart/Oval/Reptile/Square — the same Daz eye set as Daldri.
- **Face bones:** qhala_rig 1,463 bones / 689 face bones; cobra_girl_metarig 774 / 611. Dense multi-segment cheek/eye/eyebag chains — real, not a counting artifact.
- **Drivers:** 42 (vag/anus keys). 0 actions. Shipped GLB keeps 34 body + 38 + 36 head + 13 eye morphs.

### Lae'zel — 243 keys, 2 meshes — BEST PLAIN-ENGLISH SET + ACTIONS
- **File:** `real-model-demo-v2/_laezel/Lae'zel.blend` (644 MB).
- **Face keys (51):** Brow Inner Down/Up, Brow Lower/Raise, Cheeks Full/Suck/Up, Chin Raise, Eyelids Blink/Squint, Lips Bite/Frown/Press/Pucker/Smile/Wide, Lips Bottom Down / Top Up, Mouth Open, Nose Wrinkle, Teeth Orc/Vampire, plus BG3 presets Face_Githyanki_A–G, Face_Githyanki_Laezel, Face_Githyanki_Vlaakith.
- **Eye keys (2):** Iris Flatten, Pupils Contract.
- **Face bones:** BG3 Female Rig 417 bones / 191 face bones (Brow/Cheek/Eyelid controls, Eye IK, EyeTarget). Clothing rig carries Dummy_EyeFX/MouthFX. Hair rig 46/9.
- **Actions:** 48 in the file (BG3 Female RigAction, proportions/volume actions, rig-option actions). Shipped GLB has 0 morphs — the phone export stripped them.

### Pond — 85 keys, 3 meshes — CLEANEST READABLE SET
- **File:** `pond-boots-work/wh-source/intake/Tsuyu Asui IK.blend` (14 MB, WH intake original).
- **Face keys (53, all on the `tsuyu` mesh):** Blink, brows angry/cheerful/doubt-left/right/lower/sad/serious/upper (each with .L/.R), eye-blink-left/right, eye-blink-happy-left/right, eyes-look-down/left/right/up, eyes-surprised, mouth-a/ch/e/frown/grin/grin2/o/smile/u/widen (most with .L/.R), teeth-lower/upper, tongue-out/out2.
- **Face bones:** tsuyu rig 224 bones / 103 face bones.
- **Drivers:** 33 (PussySpread, eye-blink-left/right, eye-blink-happy). 0 actions. Shipped GLB keeps 66 morphs on Tsuyu + 9 on Holo.

### Conduit — 1,468 keys, 4 meshes — FULL EXPRESSION LIBRARY
- **File:** `keep-working-100/extracted/conduit/Conduit Model.blend` (606 MB).
- **Face keys (40):** the full Daz eJCM expression library — Afraid, Angry, Bereft, Bored, Concentrate, Confident, Confused, Contempt, Desire, Disgust, Drunk, Excitement, Fear, Fierce, Flirting, Frown, Glare, Happy, Ignore, Ill, Incredulous, Irritated, Pain, Pleased, Pouty, Rage, Sad, Sarcastic, Scream, Serious, Shock, Silly, SmileFullFace, SmileOpenFullFace, Snarl, Surprise, Suspicious, Tired, Triumph, Wink — all on Conduit Mesh.
- **Body/anatomy:** 792 body, 616 anatomy (mostly APR_ anatomy presets + SL_ glute/abdomen morphs on the suit meshes).
- **Face bones:** Genesis 8 Female.001 535/103; Rig 663/150. **Drivers:** 1,463 (nearly every key driven). 0 actions. Shipped GLB has 0 morphs.

### Chun-li Summer — 1,646 keys, 9 meshes — SAME LIBRARY AS CONDUIT
- **File:** `keep-working-100/extracted/chunli-summer/Chunli Summer .blend` (347 MB; note the trailing space in the filename).
- **Face keys (40):** the identical 40-expression eJCM library as Conduit, on Chun-li Mesh.
- **Meshes:** Chun-li Mesh 1,040 keys + 8 outfit meshes (Suit 141, Cay Suit 133, Panties 112, Legband 70, Stockings 56, Belt 53, Wristwraps 21, Shoes 20).
- **Body/anatomy:** 971 body, 608 anatomy. **Face bones:** Rig 669/150. **Drivers:** 1,635. **Actions:** 1 (Genesis8FemaleAction). Shipped GLB has 0 morphs.

### Kimiko (Kiriko) — 707 keys, 4 meshes
- **File:** `real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend` (28 MB).
- **Face keys (16):** eJCM Afraid/Angry/Flirting/Frown/Shock/SmileFullFace/SmileOpenFullFace/Surprise, PHM BrowCompression / NoseCompression / CheeksDimpleCrease L/R, ePHM CheekCrease L/R, pJCM HeadBack_27 / HeadFwd_25 — carried on Kiriko Mesh + Eyelashes + Eyebrowns meshes.
- **Body/anatomy:** 410 body (mostly pJCM pose correctives), 250 anatomy (APR_ spread presets). **Face bones:** Kiriko 246/129; Kiriko_RIGIFY 624/156. **Drivers:** 703. 0 actions. Shipped GLBs have 0 morphs.

### Kasumi — 252 keys, 27 meshes — BONE-ONLY FACE
- **File:** `browser_downloads/sess-730209713/...-DOA_-_Kasumi.blend` (334 MB).
- **Face keys: 0. Eye keys: 0.** Her face is entirely bone-driven.
- **Face bones:** Kasumi_rig 875 bones / 291 face bones (dense DEF brow/cheek chains, same family as Daldri's).
- **Keys that do exist:** Body mesh only 19 keys (Fitness, GlutesSize, Voluptuous, GensOpen, GensVar2); the other 26 meshes are clothing, each with 2–17 "FIT" corrective keys. **Drivers:** 14. **Actions:** 1 (PoseLib). Shipped GLB has 0 morphs.

### Daldri — 106 keys, 23 meshes — KEY-POOR, BONE-RICH (verified from the original)
- **File:** `browser_downloads/sess-730209713/...-Daldri_Final_2.02_H9dlq2G.blend` (104 MB, ORIGINAL — this re-probe confirms the earlier working-copy probe).
- **Face keys (4):** M Smile M, M Lip bite M, O Lipples O, New face — on Daldri Body (the first three also on Top leather). "New face" moves 1,832 verts, max 8.0 mm, lower face only (already rendered + delivered 2026-11-08 — small tweak, not a new face; it also ships muted in the artist's file).
- **Eye keys (12):** Cornea Bulge, Iris Grow/Shrink/Oval/Square, Pupil Size/Cat/Goat/Heart/Oval/Reptile/Square (14 per eye incl. Basis).
- **Rest:** body 6, clothing 8 (Bra pushup, stockings, etc.), anatomy 12, animation 1, other 27. **Face bones:** Daldri Rig 1,046/420; metarig 174/89. **Drivers:** 49. 0 actions. Shipped GLB keeps 26 morphs + small 1s.

### Jessy — 109 keys, 4 meshes
- **File:** `browser_downloads/sess-3768164200/...-Jessy_v2.blend` (26 MB).
- **Face keys (11):** Angry Eyes, Blinks, Frown, Happy Eyes, Mouth Happy, Mouth Happy Open, Mouth Open A, Mouth Open B, Mouth Sad, Mouth Sad Open, Smile — on Jessy.Body (most duplicated on Jessy.Bra).
- **Eye keys (4). Body 16, anatomy 44, other 25. Face bones:** Rig.BloodySussy 525/24; base rig 104/2 real (eyes only). **Drivers:** 32 (FootBendCorrect, ToesBendCorrect, ArmBendCorrect). **Actions:** 7. Shipped phone GLB keeps 45 + 28 + 16 + 16 morphs.

### Roku — 36 keys, 2 meshes
- **File:** `browser_downloads/sess-2295507558/...-Roku_Smutbase_V2.0.blend` (139 MB; V1 packed 632 MB also on disk, not probed).
- **Face keys (9):** S_cheeksfull, S_cheeksuck, S_dlipdown, S_lipbite, S_lipcute, S_lipsuck, S_pout, S_smile, S_ulipup — on SK_Roku_v3_LOD0.
- **Face bones:** rig 633/215; plus 17 small game-skeleton armatures (186 bones / 77 face-ish each). **Drivers:** 0. 0 actions.

### Melanie Hazelton — 113 keys, 11 meshes
- **File:** `browser_downloads/sess-730209713/...-MEL_LBF_V2_P.blend` (339 MB).
- **Face keys (9):** head presets, not expressions — FEM HEAD, MASC HEAD, HANA HEAD, HANAKO HEAD, SHERRIN HEAD, FACE EDIT, STYLIZED FACE, SMALLER LIPS, Teef edit (on JUNO'S MOUF, with GAP / TYPE A / TYPE B / BUCK / VAMP / WOLF teeth types).
- **Eye keys (1):** facs_bs_EyePupilsDilate. **Face bones:** LBF RIG 436/55; hair rigs 39/9, 4/0, 4/0, 8/0. **Drivers:** 8 (FIT BRA/CLEAVAGE, VAG OPEN 1). **Actions:** 3. Shipped GLB has 0 morphs.

### Rahkasa — 99 keys, 1 mesh
- **File:** `browser_downloads/sess-1454347494/...-Rahkasa.blend` (11 MB).
- **Face keys: 0 real** (the single "face" hit, VagLipsPuffy, is an anatomy key). Body 68, anatomy 14, other 14.
- **Face bones:** RahkasaRIG 975/~72 real; the deform rig has 0 (its 4 keyword hits are all forearm bones). **Drivers:** 0. 0 actions. Shipped GLB keeps 98 morphs.

### Astra — 246 keys, 3 meshes
- **File:** `browser_downloads/sess-3768164200/...-foxxo7d_astra_gndIjvl.blend` (14 MB).
- **Face keys: 0. Eye keys: 0.** Body 182, anatomy 51, animation 2, other 9.
- **Face bones:** Armature_Astra 1,099/271; metarig 299/83. **Drivers:** 0. **Actions:** 3 (incl. PoseLib). Shipped GLB keeps 241 morphs.

### Build-A-Bod Female — 277 keys, 1 mesh
- **File:** `real-model-demo-v2/_buildabod/BuildABod_Female_1_3.blend` (104 MB).
- **Face keys: 0 real** (2 head JCMs + 1 anatomy misfire). Body 269, anatomy 7, other 0. All 277 keys sit on the single G3F mesh — a body-morph file (Daz G3F morphs incl. SCL* scale keys).
- **Face bones:** armature 174/71. **Drivers:** 0. 0 actions. Shipped GLB has 0 morphs.

### Scarlett — 20 keys, 3 meshes — ⚠️ FIXED COPY, NOT THE ORIGINAL
- **File probed:** `lane2a-work/work/scarlett_fixed.blend` (15 MB). The original `scarlett_base.blend` is NOT on disk anywhere — searched the whole workspace.
- **Face keys: 0. Eye keys: 2.** Body 2, clothing 3, anatomy 8, other 2. These 20 keys are what survived a repair/export pass, not the artist's full set — do not quote them as her real count.
- **Face bones:** RIG-SCARLETT 1,111/199 (the full control rig survived in this copy). Shipped GLB keeps 14 body + 2 eye + 1 tongue morphs.

### Ann — COULD NOT OPEN (corrupt file)
- **File:** `browser_downloads/sess-1454347494/...-Ann_v1.11_Public.blend` (46 MB).
- Blender refuses it: `ShapeKey KEKey.001 has an invalid 'from' pointer ((nil))` — same for KEKey.003/.004/.005/.006/.007/.008/.012/.013/.014/.015. The keys would be deleted on load; `open_mainfile` raises instead of loading. A tolerant retry (library-load fallback) never got a Blender-lock gap in 10 minutes of waiting — the likeness agent was running Blender continuously. Needs a repair attempt (append objects into a fresh file) before it can be catalogued.

## Models with no `.blend` on disk (GLB measurements only)

| Model | Shipped GLB morphs | GLB joints / face-ish | Notes |
|---|---|---|---|
| **Madelyn** | 92 body + 61 face = 153 | 170 / 24 (tongue chain, head, eyes) | Original blend not found anywhere. GLB is the only source. |
| **Megami / Parvati** | 0 | 52 / 1 (Head only) | No `.blend` anywhere (searched all `*parvati*` / `*megami*` paths). No face rig at all in the shipped file. Second likeness pilot target (Angel Fernandez face + hair). |
| **Essi** | 80 + 79 + 77 on 3 planes + small counts | 542 / 40 | Source had 271 keys per repo notes; GLB split the body across planes. |
| **Succubus** | 163 Genesis9 + 35 lashes + 18 eyes + 7 mouth | 586 / 84 | Source had 331 keys per repo notes. |
| **MrSmith** | 137 body | 609 / 136 | Source had 142 morphs. Male — keep only. |
| **KirillVolkov** | 2 | 743 / 230 | Source had 10 keys; GLB stripped most. Male — keep only. |
| **Baigo** | 6 + 3 + 3 + 2 | 651 / 202 | Source had 18 keys. Male — keep only. |
| **Lestya** | 2 | 779 / 273 | Most face-ish joints of any GLB. Source had 3 keys. |
| **BioFemale** | 410 Genesis8Female + 11 lashes | 246 / 126 | Full Daz G8 morph set in the GLB. |
| **Poppy** | 87 + 59 + 59 body, 5 eyes, 17 plane | 464 / 32 | Fan model (League of Legends yordle). |
| **Ryusan** | 0 | 73 / 2 | WH fighter re-rig — morphs stripped. |
| **Tobi** | 0 | 73 / 2 | WH fighter re-rig — morphs stripped. |
| **Menajerii** | 0 | 52 / 1 (Head) | WH fighter re-rig — morphs stripped. |
| **Chatur** | 0 | 52 / 1 (Head) | WH fighter re-rig — morphs stripped. |
| **Piranha Plant** | 16 | 117 / 2 | Fan character. |
| **O'rn** | 17 | 482 / 16 | |

## Findings that matter for animation

1. **Two different face systems exist in the library.** Daz Genesis 8 models (Adri, Kimiko, Conduit, Chun-li, Daldri, Qhala) carry the Daz morph system: hundreds of keys, almost all **driver-driven** from rig properties (Adri 1,458/1,464, Conduit 1,463, Chun-li 1,635, Kimiko 703). The other family (Pond, Jessy, Lae'zel, Roku, Kasumi) uses plain-English keys and/or dense face bones with few or no drivers.
2. **Adri is the only model with a real FACS set** (~60 `facs_bs_*` keys — the ARKit-style blendshapes the mocap face data maps to). She is the natural first target for driving a face from tracked video.
3. **Pond's set is the most usable as-is** — 53 short readable keys, blink keys already driver-driven, all on one mesh.
4. **The shipped phone GLBs mostly strip the morphs.** Adri, Kimiko, Lae'zel, Conduit, Chun-li, Melanie, Kasumi GLBs have **0 morph targets** — their face keys exist only in the originals. Pond (66), Qhala (121), Daldri (26+), Jessy (105), Madelyn (153), BioFemale (421), Astra (241), Succubus (223) kept theirs. Any phone-side face animation must re-export from the originals.
5. **Kasumi, Astra, Rahkasa, Build-A-Bod have no face keys at all** — their faces are bone-only (Kasumi 291 and Astra 271 face bones are plenty; Rahkasa's deform rig has none, only the control rig does).
6. **Megami/Parvati has nothing** — no blend, 0 GLB morphs, Head-only joints. The Angel Fernandez likeness build starts from near-zero face tooling; it will need new keys and/or bones, not a remix of existing ones.
7. **Daldri's expression set is thin (4 keys) but her face rig is dense (420 bones)** — her face animation should be bone-driven, with new keys added for the likeness (the likeness plan already does this: a "Photo Face" shape key + bone offsets).
8. **Madelyn's and Scarlett's originals are missing from disk.** Madelyn's GLB preserves her full set (92 body + 61 face); Scarlett's does not (17 morphs in a file whose rig has 199 face bones). Finding or re-recovering those two originals is the open item.
9. **Ann's file is corrupt** (bad shape-key pointers) and needs a repair pass before cataloguing.
10. **Animation/pose keys are rare.** Only Astra (2), Daldri (1), Melanie (2) have keys classified as animation, and those are misc labels — no model carries baked pose keys. Motion lives in actions instead: Lae'zel 48, Jessy 7, Astra 3, Melanie 3, Kasumi 1 (PoseLib), Chun-li 1.
