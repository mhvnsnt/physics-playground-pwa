# Face + Hair From a Photo/Video — Build Plan

**Date:** 2026-11-08 · **Status: DESIGN + BUILD PLAN — not a build yet.**
**Extends:** `~/workspace/scan-pipeline/DESIGN.md` (the scan-pipeline design). Do not redo what it covers — this plan is the concrete build for one job: **Jay sends a picture or a video of a person, and a model's face (and hair) is made to look like that person.**
**Order:** Jay 2026-11-08 ~09:33, with two pilots named ~09:36 and ~09:38.

**The two pilots (both use this same pipeline):**
1. **Daldri ← the woman in Jay's 3 photos.** Purple shoulder-length locs, center part, black rectangular glasses, full lips + lip piercing, nose stud, thin brows, tattoos. **Keep Daldri's purple skin colour. NO glasses on the model.** Photos: `~/workspace/user/files/1000181986_0_3rwg.jpg`, `1000181985_1_qr70.jpg`, `1000181984_2_5s3p.jpg`.
2. **Parvati/Megami ← Angel Fernandez.** Face + hair from her reels on disk: videos 457, 482, 476, 898 (see §4 for which one is the face source).

**Order of showing (Jay):** show Daldri's artist "New face" shape key FIRST, then the likeness build. The "New face" render is a separate job (queued on the Blender lock behind the back view) — this plan is the likeness build that follows it.

---

## 0. THE LICENCE CORRECTION — read this first, it changes the plan

The scan-pipeline design doc (§0) said: **"Use FLAME 2023 Open only — released Nov 2025 under CC-BY-4.0." That recommendation is WRONG for this project, and this plan supersedes it.** Verified by reading the licence page itself on 2026-11-08.

### FLAME 2023 Open — VERIFIED, NOT USABLE

Source: https://flame.is.tue.mpg.de/modellicense.html — "Open Model License", read verbatim 2026-11-08.

The page does say the model is under a Creative Commons Attribution licence and grants the right to "share and adapt the model for any purpose, **including commercial use**". **But the same page adds, in its own terms:**

> "The model may not be used for pornographic purposes or to generate pornographic material whether commercial or not. The Model may further not be used to create fake, libelous, misleading, or defamatory content of any kind excluding analyses in peer-reviewed scientific research."

This project is an adult game. A model whose face is fitted to look like a real person and then used in that game is pornographic material under any plain reading, and a likeness of a real person is exactly the "fake content" the licence also bars. **FLAME 2023 Open is therefore BANNED for this project — same as SMPL.** The CC-BY-4.0 grant does not override the porn ban written into the same licence page, because Max Planck's page states both together as the terms of the model.

The FLAME Texture is worse: CC BY-NC-SA 4.0 **plus** the same porn ban.

**Consequence: no FLAME model of any version (2017 / 2019 / 2020 / 2023 / 2023 Open) anywhere in this pipeline — including as a measurement front-end.** The design doc's own SMPL rule applies here word for word: "front-end only does NOT permit it; extracting only joint angles does not cure it." Fitting FLAME to a photo, reading off the shape, and applying that shape to an adult model is still using FLAME to generate the adult material. So the entire FLAME fitter family is out with it:

| Tool | Licence (verified) | Verdict |
|---|---|---|
| **FLAME 2017/2019/2020/2023** | MPI academic, non-commercial, porn ban verbatim | BANNED |
| **FLAME 2023 Open** | CC-BY-4.0 grant + porn ban + no-fake-content, on the licence page itself | **BANNED — the design doc's "safe" pick was wrong** |
| **FLAME Texture** | CC BY-NC-SA 4.0 + porn ban | BANNED |
| **DECA** | MPI non-commercial family (same licence family as EMOCA) | BANNED (FLAME-dependent) |
| **EMOCA / EMOCA v2** | MPI licence page: "Any other use, in particular any use for commercial, pornographic, military, or surveillance, purposes is prohibited" + "may not be used for pornographic purposes or to generate pornographic material whether commercial or not" | BANNED |
| **MICA** | Repo LICENSE is the MPI non-commercial family | BANNED (FLAME-dependent) |
| **SMIRK** | Code MIT, **depends on FLAME assets** | BANNED (FLAME-dependent) |
| **SPECTRE / MonoFaceCompute** | Video FLAME tracking; same FLAME licence | BANNED (FLAME-dependent) |
| **INFERNO (EMICA)** | "available for non-commercial scientific research purposes" | BANNED (FLAME-dependent) |
| **Pixel3DMM** (May 2025, TUM/Synthesia/UCL — SOTA single-image FLAME fit, +15% on posed expressions) | GitHub licence **NOASSERTION** + outputs FLAME parameters | BANNED twice over (licence unconfirmed AND FLAME-dependent) |
| **SMPL / SMPL-X** | MPI non-commercial + porn ban, even paid (Meshcapade §2.2) | BANNED (unchanged — design doc §0 stands) |

### Other face models — checked, not cleared

| Tool | Licence | Verdict |
|---|---|---|
| **BFM (Basel Face Model)** — behind 3DDFA_V2/V3, Deep3DFaceRecon, SadTalker | Non-commercial research only; commercial licence quoted **€10,000/yr or €40,000 perpetual** (MeInGame issue #16). SadTalker was **withdrawn 2026-09-15** because its weights were trained on BFM. | NOT CLEARED — research-only licence does not cover making a game character, even a private one |
| **NPHM / MonoNPHM / Pix2NPHM** (CVPR 2023/2024/2026 — newest, beats MICA on NeRSemble-SVFR) | NPHM repo licence **NOASSERTION**; training data is a private 5,200-scan set, not downloadable | UNCONFIRMED — watch only, do not build on it |
| **HRN** (CVPR 2023, detailed face mesh) | Reported Apache-2.0, but whether its checkpoint bundles FLAME/BFM weights is **unverified** | UNCONFIRMED — verify the checkpoint contents before any use |
| **LYHM / LSFM** (other public 3DMMs) | Licence not read for this plan | UNCONFIRMED — a licence read is a Phase 0 task, not a pick |

### What IS licence-clean (the tools this plan is built on)

| Tool | Licence | Cost | What it does here |
|---|---|---|---|
| **MediaPipe Face Landmarker** | Apache 2.0 | $0 | The measurement front-end: 478 3D landmarks + 52 blendshapes, per photo or per video frame. Already in hand (the mocap pipeline). Tracks, does not scan identity — the landmarks ARE the measurement. |
| **Blender 5.2** | GPL | $0 | Everything downstream: wrap, fit, shape keys, hair, rig, render. Already in hand. |
| **Our own models' heads** (Daldri, Adri, Kimiko, Pond, Qhala, Jessy, Lae'zel, Parvati/Megami…) | Creator licences, private use only | $0 | The shape basis (see §1). These are ours to use privately — no third-party face model anywhere in the chain. |
| **HairDeck** (Oct 2026, arXiv 2610.40599) | **Apache-2.0** (GitHub repo licence + Hugging Face checkpoints) | $0 | Single image → stylized hair CARDS + spring-bone chains, ~1 s. See §2 — the pick for future card-style hair, NOT for locs. Caveats: stylized look, not photoreal strands; depends on gated SAM 3 + DINOv3 weights (their own licences, login needed). |
| **ONNX Runtime / PyTorch** | MIT / BSD | $0 | Inference runtime for MediaPipe-adjacent steps and HairDeck. Free Colab T4 for the heavy steps. |
| **Free Colab T4** | Free tier | $0 | GPU for the fit/render steps. Colab Pro NOT approved. |

**Rule that follows from all of the above:** if a tool's licence is unclear, it is UNCONFIRMED and nothing is built on it. If a tool needs FLAME, SMPL, or BFM weights anywhere in its chain — including as a "front-end only" measurement — it is out. Verify every licence text again at download time.

---

## 1. The face path — a house shape basis, not a public 3DMM

**The problem the licence correction creates:** every public 3D face model is either porn-banned (FLAME, SMPL), research-only (BFM), or licence-unconfirmed (NPHM, Pixel3DMM). So the shape must come from somewhere licence-clean.

**The answer (the standard way game studios do it when they can't use a public 3DMM): build our own shape basis from the heads we already own.**

### How it works, in plain words

1. Take the heads of the models we already have — Daldri, Adri, Kimiko, Pond, Qhala, Jessy, Lae'zel, Parvati/Megami, and any others the shape-key survey finds. Each one is a real, different face, licensed for our private use.
2. Wrap them all onto one common head shape (same vertex count, same layout) — this is the "wrap" step the design doc §5 already describes for scans. The common head becomes the template.
3. Run the standard maths (PCA) over those wrapped heads. That gives a small set of face sliders — e.g. "wider jaw", "longer nose", "fuller lips" — each one a blend of our own models' faces.
4. For a new person (the photo): measure their face with MediaPipe landmarks, then find the slider settings that make the template's landmarks match the photo's landmarks. That fitted head IS the likeness — built only from our own faces, pushed toward the photo's measurements.
5. The difference between the target model's own head and the fitted head becomes a **shape key** on the target model (e.g. Daldri gets a new key "Photo Face"), plus bone offsets where bones drive the region (jaw, eyes, brows — Daldri has 396 face bones). The model's own face keys (smile, lip bite, "O" mouth) then animate the new shape, because shape keys stack.

### Why this is the honest top-standard route, not a workaround

- It is how a studio with its own character roster does likeness work: the house roster IS the shape space. No outside face model is needed, and no outside licence is touched.
- The fit is a measurement (landmark least-squares), not a guess — the same measured-before-claiming rule as the mocap pipeline.
- The likeness is a **fit, not a clone**: the sliders can only reach faces that are blends of our roster pushed toward the photo. If the photo's face sits far outside what the roster can reach, the fit error says so plainly (see §6) instead of inventing geometry.

### What the house basis needs (build steps)

1. **Head inventory** — from the shape-key survey (running in parallel): which models have a usable head mesh, their vertex counts, and their existing face keys. Daldri's are measured already: body mesh 31 keys (face ones: `M Smile M`, `M- "O" -M`, `M Lip bite M`, `New face`), eyes 14 keys each, 396 face bones.
2. **Common template** — pick the best-proportioned head as the wrap target (or build a neutral template in Blender). Wrap every roster head onto it with shrinkwrap + surface deform, then check each wrap by eye: no collapsed nose, no flattened lips.
3. **PCA basis** — 10–20 components is enough for a first version (identity is mostly jaw width, face length, cheek fullness, nose length/width, lip fullness, eye spacing, brow height). Record the component count and how much face variation each one carries.
4. **Landmark map** — the MediaPipe 468-point landmarks that sit on the template head (eyes, brows, nose, lips, jaw outline, ears). The fit only uses landmarks both sides have.
5. **Fitter** — least-squares on the landmark sets, with a regulariser that keeps the sliders inside the roster's range (no slider beyond ±3 standard deviations — beyond that the face stops looking human). Free Colab T4 for the compute; the fit itself is seconds.

### What does NOT transfer (by design)

- **Skin colour / texture never transfers in Pilot 1** — Daldri keeps her purple skin (Jay's order). The photo's skin tone is not baked onto her. (Pilot 2: Parvati/Megami's skin stays hers unless Jay says to take Angel's tone — that is an open question, see §8.)
- **Makeup is not geometry** — the photo woman's blue eyeshadow and winged liner, and Angel's lashes/liner, are makeup. They can become a texture accent later; they are not part of the shape fit.
- **Expression is never baked into the base** — the fit uses neutral frames only. Smile, blink, jaw-open come from the model's own face keys afterwards (design doc §5 step 6).

---

## 2. The hair path — cards for straight hair, beveled-curve ropes for locs

Hair is two different geometry jobs, and the tool pick depends on which one the hairstyle is.

### 2.1 Straight / wavy hair (Angel Fernandez) — hair CARDS, the proven workflow

Angel's hair is long, straight, black, center-parted, falling to mid-back, with a wide blonde streak at the front and a black headband in 457/482. That is a card haircut: flat strips with strand textures, layered under → outer, exactly like Kimiko's hair (217,516 verts, HairA outer + HairB inner + scalp cap, rigged to head/jaw/neck/chest).

**Route (from `~/workspace/hair-research/HAIR-RESEARCH.md` §4, already designed):**
1. Scalp cap from the head mesh (the solid under-layer, Kimiko's `Main-1` pattern).
2. Guide curves following the photo's flow: center part, straight fall to mid-back, the front sections framing the face.
3. Cards from curves — Blender free "Curves to Cards" Geometry Nodes, or Tuftwork (free public beta, GPL-3.0, Blender 5.2+). Layer under → outer.
4. Strand maps: bake or reuse a CC0 alpha pack (OpenGameArt "Hair Alphas For Days", CC0). Black base colour; the **blonde streak is its own card layer / material group** (same split as Kimiko's HairA vs HairB — different opacity/colour maps per layer).
5. Rig: Armature modifier → the model's own armature, weight pattern copied from Kimiko (head ~98%, jaw/neck/chest for the strands that touch those parts). Headband as a separate small mesh (a torus-ish band, black), toggleable.
6. Test: hair pass alone, then composite hair over body (the Colab Session B pattern), front + back + 3/4, then motion.

**Future upgrade (not the pilot): HairDeck** — single image → stylized hair cards + spring-bone chains in ~1 s, Apache-2.0, beats CHARM by 44% Chamfer distance on CHARM's own test set (0.0066 vs 0.0117) and halves orientation error (16.8° vs 40.0°). It is the pick for the NEXT card hairstyle after the pilots, once it is wired in and proven on one of our heads. It is NOT the pick for Angel's hair in the pilot, because the pilot's hair is built by the proven card workflow and HairDeck's output is stylized (anime/game look), not photoreal straight hair.

### 2.2 Locs (Pilot 1) — BEVELED-CURVE ROPES built in Blender. This is the honest route.

**Judgement, after checking what exists free:** beveled-curve locs built in Blender is the route. Here is why, with what was checked:

- **Free locs do exist on Sketchfab (CC-BY)** — e.g. "Roblox Layered and Dread Lock" (18.4k tris, CC-BY), Tiko's "Hair" collection (Medium Dreads, Toon Dreads 2, Wick Locs, "Short Dreadlocks (Customizable Purple Gradient)"), "Male Hair Cards Style 8 – Dreadlocks 1". **None of them matches this pilot:** they are Roblox/toon style, or male, or short, or the wrong part/length — none is shoulder-length, center-parted, purple locs on a female head. A 30-minute collect-check of the Tiko set is worth doing (the purple-gradient short dreads are the closest single item), but it is a check, not the plan — the plan cannot depend on finding an exact match there.
- **No free Daz Genesis 8 locs were found** (the free Daz hairs found — Jin, Yerren — are short undercuts, not locs; Santana is pigtails). SmutBase has not been searched for locs yet — a SmutBase search for a locs hair piece is a Phase 4 sub-step, same 30-minute check.
- **No AI strand tool fits locs.** HairStep / MonoHair / Im2Haircut / UniHair / PanoHair / DiffLocks all reconstruct **fine strands**; HairDeck makes **flat cards**. Locs are **thick round ropes** — a different geometry class. Running a strand tool on locs would give thin strands, not ropes, and would be the wrong tool for the job. (HairStep's licence is also unverified — no LICENSE file found; a fork lists MIT but that is the fork's licence, not the original's. MonoHair is FLAME-dependent. Im2Haircut is CC BY-NC-SA 4.0 code plus a BFM dependency for camera estimation.)
- **Locs are the easiest hairstyle to build procedurally, honestly.** Each loc is a tube: a curve with a bevel (round cross-section), a taper toward the tip, and a noise-displaced surface so it reads as matted hair rather than a smooth pipe. That is a standard Blender build, no AI needed, and it gives exact control over the things that make THIS hairstyle: the count, the part, the length, the purple.

**Locs build (Blender, free, thin glue only):**
1. **Scalp cap** from Daldri's head (same as the card workflow — stops see-through gaps at the part).
2. **Loc curves, ~40–60 of them**, drawn from the scalp following the photo: center part, locs falling forward over the shoulders at the front and down the back, shoulder length (longest locs reach the collarbone), tips slightly curled inward. Count the visible locs in the three photos and match within ±20% (see §6).
3. **Bevel each curve** — round profile, radius ~8–12 mm at the root tapering to ~5 mm at the tip (measure the photo: the locs are roughly finger-thick). Radius falloff via the curve's taper object or per-point radius.
4. **Surface noise** — Geometry Nodes or a displacement modifier with a noise texture, small amplitude, so each loc has a slightly lumpy, matted surface instead of a smooth tube. A few locs get a slightly flattened/kinked section (real locs are not perfect cylinders).
5. **Material** — purple, matching Daldri's hair-adjacent purple (sampled from her existing hair colour, not guessed): darker purple at the roots fading to the brighter purple at the tips, exactly as the photos show (dark roots, purple lengths). A subtle roughness variation so the locs don't read as plastic.
6. **Rig** — skin to the head bone (head ~98%, neck/chest for the locs that rest on the shoulders, same weight pattern as Kimiko's hair). Optional later stage: spring bones (Wiggle 2, free, GPL) so the locs swing — the pilot ships with static skinned locs first, swing is a follow-up, not a blocker.
7. **Back of the head** — inferred, and labelled as such: the three photos are all front-facing, so the back locs follow the same length/part/count pattern as the front and sides. If Jay sends a back photo later, the back gets corrected to match it.

### 2.3 Hair tool table (licence + cost)

| Tool | What it does | Licence | Cost | Use here |
|---|---|---|---|---|
| **Blender Curves to Cards** (Bystedt/Lucke Geometry Nodes) | Curves → card meshes | Free | $0 | Angel's straight hair (pilot 2) |
| **Tuftwork** | Draw cards on the head; braids in 0.70 | Free public beta (Discord) / $15, GPL-3.0 | $0 (beta) | Angel's hair, alternative to Curves to Cards |
| **Blender beveled curves + Geometry Nodes noise** | Locs as tapered, noise-displaced tubes | Free (Blender GPL) | $0 | **Pilot 1 locs — the pick** |
| **HairDeck** (arXiv 2610.40599, Oct 2026) | Single image → stylized cards + spring bones, ~1 s | Apache-2.0 (code + checkpoints) | $0 | Future card hairstyles, NOT locs, NOT the pilot |
| **HairStep** (CVPR 2023) | Single-view strand reconstruction, ~3 s inference | **UNCONFIRMED** (no LICENSE file found) | $0 | Not used — licence unverified, and strands are the wrong geometry for locs |
| **Im2Haircut** (ICCV 2025) | Single-view strand reconstruction | CC BY-NC-SA 4.0 code + BFM dependency | $0 | Not used — BFM dependency needs review; strands wrong for locs |
| **MonoHair** (CVPR 2024) | Monocular-video strand reconstruction | Not stated + FLAME-dependent | $0 | Not used |
| **NeuralHaircut** | Multi-view strand reconstruction | — | $0 | Not used — multi-view only, 10–18 hrs |
| **UniHair / PanoHair / DiffLocks** | Single-view strand/gaussian hair | UNCONFIRMED | $0 | Not used — licences unverified |
| **Sketchfab CC-BY locs** (Tiko set, Roblox dreadlock model) | Existing locs meshes | CC-BY (credit the creator) | $0 | 30-min collect-check only; no verified match for this pilot |
| **SmutBase hair** | Full character packs with Daz G8 card hair | Free; creator licence per project; private use only | $0 | Collect-check for a locs piece (Phase 4 sub-step) |

---

## 3. PILOT 1 — Daldri ← the woman in the 3 photos

### What she looks like (read from the three photos, 2026-11-08)

- **Face:** round-full face, wide cheekbones, soft rounded jaw and chin, broad nose with wide nostrils and a short bridge, very full upper and lower lips, wide mouth, thin arched brows set high, almond eyes with a slight downward tilt at the outer corners. Small stud in the left nostril, small stud in the center of the lower lip, two tiny studs on the left brow. Winged eyeliner + blue eyeshadow (makeup, not geometry).
- **Hair:** purple shoulder-length **locs**, center part, thick rope-like strands (roughly finger-thick), dark roots fading to brighter purple along the lengths, longest locs reaching the collarbone, some locs falling forward over the shoulders, some behind. Counted from the photos: roughly 40–60 visible locs.
- **Other (NOT part of the face pilot):** tattoos on shoulders/arms/chest, red satin top, black rectangular glasses in all three photos.

### What transfers, and what does not

| Transfers | Does not transfer |
|---|---|
| Face SHAPE: jaw width, cheek fullness, face length, nose length/width, lip fullness, eye spacing, brow height | Skin colour — Daldri **keeps her purple skin** (Jay's order) |
| Lip piercing + nose stud + brow studs, as small separate prop meshes (off by default, toggleable like her other accessories) | Glasses — **NO glasses first, then glasses ON** (Jay's order, 2026-11-08 ~09:43): the no-glasses likeness is shown first; afterwards Daldri's Eye Glass L/R meshes are turned on (Eyes rig toggle, value 2) and **modded to look like the black rectangular frames in the photos** — frame shape, proportions, black material, measured from the photos (see stage 7). |
| Locs: count, part, length, purple — built as beveled-curve ropes (§2.2) | Makeup (blue shadow, winged liner) — texture accent only, later, not the pilot |
| | Tattoos, clothing — out of scope for the face pilot |

### Reference that exists / what is still missing

- **Exists:** three photos, all front-facing selfies, same woman, same hairstyle. Two are mid-shots (face + shoulders + red top), one is a close face shot. Enough for a front face fit and a full locs build.
- **Missing:** no profile view, no back-of-head view. The locs' back and the side profile of the face are **inferred** (same length/part/count pattern as the front; profile from the house basis's shape range) and labelled as such in every render. If Jay sends a back or profile photo later, those get corrected to match.
- **Occlusion in all three photos:** the glasses sit across the eyes and brows in every shot. Eye shape and brow shape are partly hidden behind the frames (visible through the glass, but distorted). The fit will weight the eye/brow landmarks lower than the jaw/nose/lips landmarks, and the render check will say so. A photo without glasses would remove this limit — worth asking Jay for, not a blocker.

### Pilot 1 stages (in order)

1. **Landmark measurement** — MediaPipe Face Landmarker on all three photos (468 landmarks + 52 blendshapes each). Average the identity landmarks across the three (expression varies, identity doesn't — the photos are all near-neutral with a slight smile, so gate the smile coefficients and down-weight the smiling frames).
2. **House-basis fit** — find the slider settings that match the averaged landmarks (§1). Output: the fitted head + the per-landmark error table.
3. **Shape-key transfer** — the fitted-head-minus-Daldri-head delta becomes a new shape key on Daldri's body mesh ("Photo Face"), value 0–1, plus bone offsets on her 396 face bones where bones drive the region (jaw, lips, brows). Her existing keys (`M Smile M`, `M- "O" -M`, `M Lip bite M`) must still work on top of the new shape — test them, don't assume.
4. **Piercings** — three tiny stud meshes (nostril, lower lip, brow), parented to the head, toggleable.
5. **Locs build** — §2.2, ~40–60 beveled-curve locs, purple with dark roots, center part, shoulder length. Rig to the head bone.
6. **Render + verify** — §6: front + 3/4 + back renders of Daldri with the new face + locs, side by side against the three photos; landmark gate; locs count/length check; animation check (smile/blink/jaw on the new shape). NO glasses in these renders.
7. **Glasses stage (Jay, 2026-11-08 ~09:43 — AFTER the no-glasses likeness is shown)** — turn Daldri's Eye Glass L/R meshes on (Eyes rig toggle, value 2) and mod the frames to match the woman's black rectangular glasses: frame shape, proportions, black material, measured from the three photos. Render front + 3/4 with the glasses on and show them after the no-glasses version. The modded glasses are a variant of her own glasses meshes, not a new model; the no-glasses version stays the default.
8. **Land** — private repo + served for Jay, same as the showcase renders.

---

## 4. PILOT 2 — Parvati/Megami ← Angel Fernandez

### Reference verdict — which video is the face source

All four reels were frame-checked on 2026-11-08 (mid-clip frames viewed) and the face-tracking numbers were read from the folders.

| Video | What it is | Face frames | Verdict |
|---|---|---|---|
| **457** | Seated indoors, talking to camera, front-facing, white Under Armour t-shirt, 13.6 s, 408f, 720×1280 | **407/408** (face mesh + 52 blendshapes) | **THE FACE SOURCE.** Front-facing, talking, 408 frames of face data. Neutral frames exist: **f352 (smile 0.0)**, plus f11 / f60 / f22 / f307 (smile ≤0.32). Use f352 + the low-smile set for the identity fit. |
| **482** | Outdoors, walk-to-camera, talking, 29.9 s, 897f, 1080×1920 | **629/897** (gate `v482_gate_v2.json`, verdict FAIL on body, not face) | **BACKUP face source.** Front-facing frames exist in the walk-to-camera; use only if 457's fit needs a second angle. Body track is thin (walking jitter), but the face frames are usable. |
| **476** | On a bed, side/back view, face turned away in profile, 6.9 s, 206f, 1080×1920 | Face in profile only, partly hidden | **NOT a face source.** Hair side/back reference only: shows the hair falling to mid-back from the side, and the blonde streak from the side. |
| **898** | Two people entangled (carrier + carried, fireman's carry), 11.1 s, 334f, 1440×2560 | Faces turned away / not visible; known face misattribution (P1's face run f266–306 is actually P2's face) | **NOT a face source.** Hair-back reference only: the carrier's (Angel's) long black hair from behind. |

**No photo from Jay is needed for Pilot 2** — 457 alone is a better face reference than a single photo (408 frames, front-facing, with a genuinely neutral frame). If the fit ever needs a true profile, 482's side frames or a photo from Jay would be the next step, not a blocker now.

### What Angel looks like (from the four videos)

- **Face:** oval face, defined cheekbones, straight nose, full lips, thick dark brows, long lashes, wide smile showing teeth. Hoop earrings. She smiles/laughs through most of 457 (median mouthSmileLeft 0.75, mouthSmileRight 0.81) — which is why the identity fit uses the low-smile frames, not an average of the whole clip.
- **Hair:** long, straight, **black**, center part, falling to **mid-back** (past the shoulders — visible at full length in 476 from the side and 898 from behind), with a **wide blonde streak** at the front on one side (visible in 457, 476, and 482). She wears a **black headband** across the forehead in 457 and 482, pulling the hair back from her face.
- **Other (not the face pilot):** tattoos on her back/arms/legs (visible in 476 and 898), long black nails.

### What transfers, and what does not

| Transfers | Does not transfer / open |
|---|---|
| Face SHAPE from 457's neutral frames (f352 + low-smile set) | Skin tone — **OPEN QUESTION for Jay:** Parvati/Megami's skin stays hers unless Jay says to take Angel's tone. Do not assume. |
| Hair: long straight black cards + blonde-streak layer + black headband (toggleable) | Makeup (lashes, liner) — texture accent only, later |
| | Tattoos, nails, clothing — out of scope for the face pilot |

### Pilot 2 stages (in order)

1. **Neutral-frame pick** — from `video457/v457_face_blendshapes.csv`: f352 (smile 0.0) + f11/f60/f22/f307 (smile ≤0.32), each gated on jawOpen < 0.1 at build time. MediaPipe landmarks already exist for all 408 frames (`v457_face_mesh.csv`, 407/408) — reuse them, do not re-track.
2. **House-basis fit** — same fitter as Pilot 1, averaged over the neutral set (not the whole smiling clip).
3. **Shape-key transfer** — onto Parvati/Megami's own head (her file + existing face keys come from the shape-key survey, running in parallel — the transfer uses her keys, it does not invent new ones where hers exist).
4. **Hair build** — §2.1 card workflow: scalp cap + layered straight cards to mid-back + blonde-streak layer (own material group) + headband mesh (toggleable). Rig to her armature with the Kimiko weight pattern.
5. **Render + verify** — §6: front + 3/4 + back renders side by side against 457 f352 and the 476/898 hair-back frames; landmark gate; streak placement check (the streak must sit at the front, on the correct side); animation check.
6. **Land** — private repo + served for Jay.

---

## 5. Pipeline stages (both pilots — the build order)

| Phase | What | Tool | Runs where | Done when |
|---|---|---|---|---|
| **0 — Licence + tool verdicts** | This document. FLAME/SMPL/BFM verdicts, tool picks, reference audit. | Research (done) | — | **DONE — this file** |
| **1 — House shape basis** | Head inventory (from the shape-key survey) → common template → wrap every roster head → PCA 10–20 components → landmark map → fitter with ±3σ regulariser. | Blender 5.2 + NumPy/SciPy | Local VM, then free Colab T4 for the heavy wraps | Basis built, wrap of every head checked by eye, component table recorded |
| **2 — Landmark harness** | MediaPipe on the 3 photos (Pilot 1) + reuse 457's existing face CSVs (Pilot 2). Neutral-frame picker (smile/jaw gates). Averaged identity landmark sets per pilot, saved as JSON. | MediaPipe Face Landmarker (Apache 2.0), venv python | Local VM (CPU is fine — 3 photos + CSV reads) | Per-pilot identity landmark JSONs on disk |
| **3 — Pilot 1 face** | Fit → shape key "Photo Face" on Daldri + bone offsets → piercings → render side-by-side vs the 3 photos → gate (§6). | Blender 5.2 | Local VM (Blender lock) + Colab T4 if a render is heavy | Gate passed, renders watched, Jay shown |
| **4 — Pilot 1 hair** | Locs build (§2.2) → rig → render front/back/3/4 → gate. SmutBase + Sketchfab collect-check for an existing locs piece runs in parallel (30 min, not a dependency). | Blender 5.2 | Local VM (Blender lock) | Locs match the photos (count/length/part/purple), watched in motion |
| **5 — Pilot 2 face + hair** | Fit from 457 neutral frames → shape-key transfer onto Parvati/Megami → straight black cards + blonde-streak layer + headband → render side-by-side vs 457 f352 + 476/898 hair frames → gate. | Blender 5.2 | Local VM (Blender lock) | Gate passed, renders watched, Jay shown |
| **6 — Animation check** | Both pilots: the model's own face keys (smile, blink, jaw) driven on the new shape; hair swing check (locs/cards follow the head, no poke-through). | Blender 5.2 | Local VM | A likeness that can't animate is a FAIL — re-fit, never ship with an excuse note |
| **7 — Land** | Both pilots into the private repo + served for Jay. | git (private repo) | — | In the repo, served, Jay can see it in the game |

**Dependencies between phases:** Phase 1 needs the shape-key survey's head inventory (running in parallel). Phase 3 waits for Daldri's "New face" render to be shown first (Jay's order). Phase 5 needs Parvati/Megami's file located + her keys from the survey. Nothing in Phase 2 needs a GPU.

---

## 6. Verification — how we prove the likeness

The same rule as the mocap pipeline: **measure before claiming, and Jay's eyes are the final authority.**

### 6.1 Landmark gate (the number)

1. Render the model in the same pose and framing as the reference (front, neutral expression, same camera distance).
2. Run MediaPipe Face Landmarker on the render and on the reference photo/frame.
3. Align the two landmark sets (similarity transform on the eye corners + nose tip — the stable points).
4. **Gate: mean landmark error ≤3% of face width; no single landmark >6% of face width.** (This is the design doc's ≤2 mm face gate translated into photo space, because no 3D ground-truth scan of these people exists — the percentage is stated here, not hidden.)
5. Report the per-region errors separately (jaw outline, nose, lips, eyes, brows) — a fit that nails the jaw but misses the nose is not a pass.
6. **Glasses caveat (Pilot 1):** eye/brow landmarks are down-weighted in the fit and reported separately, because the glasses occlude them in all three photos. The gate still applies to the unoccluded regions.

### 6.2 Feature gates (pilot-specific, checked by eye + count)

- **Pilot 1 locs:** count the visible locs in the photos vs the model (±20%); length (longest loc reaches the collarbone); part (center, visible scalp line); colour (purple with dark roots, sampled from Daldri's existing hair colour); no glasses in the no-glasses renders; piercings present as props. The glasses stage (stage 7) has its own check: the modded frames match the photos' black rectangular shape.
- **Pilot 2 hair:** length (mid-back in the 476/898 side/back frames); the blonde streak sits at the front, on the correct side, as its own layer; headband present and toggleable.
- **Both:** the face reads as the person at first glance in the side-by-side — if it doesn't, the numbers don't save it.

### 6.3 Animation gate

Drive the model's own face keys on the new shape: smile (both corners lift symmetrically), blink (both eyes close), jaw open. If any key breaks the new shape (verts flying, lips intersecting, eyes sinking), the transfer is wrong — fix the transfer, don't ship it.

### 6.4 What counts as a miss

- Landmark gate failed on any region → re-fit with different weights or more basis components; if the fit error won't come down, say so — the roster basis can't reach that face, and the pilot needs a different approach (more roster heads in the basis, or a photo from a better angle).
- Locs/hair wrong in the side-by-side → rebuild the hair, don't argue the numbers.
- A likeness that only works in one still and falls apart in motion → not done.

---

## 7. Honest limits (both pilots)

- **A fit is not a clone.** The house basis can only reach faces that are blends of our roster pushed toward the photo. If the photo's face sits outside that range, the fit error will say so — the answer is more roster heads in the basis, not a bigger slider.
- **One photo has no back of the head; three front photos have no back either.** Pilot 1's locs back and Pilot 2's hair back are built from the side/back frames (476/898) and from the front pattern, and are labelled inferred. A back photo from Jay would replace inference with measurement.
- **Expression vs identity:** the fit uses neutral frames only. Pilot 2's 457 is a smiling/laughing clip — averaging the whole clip would bake a smile into the base. The neutral-frame pick (f352 smile 0.0) is the whole defence against that.
- **Glasses occlude the eyes (Pilot 1, all three photos).** Eye/brow shape is the weakest part of the Pilot 1 fit. A no-glasses photo would fix it.
- **Makeup is not geometry, skin is not transferred (Pilot 1).** The likeness is shape + hair + piercings. If Jay later wants the blue eyeshadow or the tattoos, those are texture stages, not this plan.
- **HairDeck is stylized, not photoreal.** It is the future pick for card hairstyles, not a shortcut for either pilot's hair.
- **The likeness is private.** These are real people Jay sent photos/videos of. The fitted faces stay in Jay's private project — never shared, published, or shown outside it — same as every other model. The FLAME licence's own "no fake content" line is a second reason the likeness must never be used to make fake content of the real person.

---

## 8. Blocked / open questions

| Item | Status | Unblocks |
|---|---|---|
| FLAME 2023 Open licence — **verified, BANNED** (this doc §0) | DONE | Nothing — the house-basis path replaces it |
| Shape-key survey (all models, incl. Parvati/Megami's file) | RUNNING in parallel | Phase 1 head inventory + Phase 5 transfer |
| Daldri "New face" render — show FIRST | Queued on the Blender lock (behind the back view) | Phase 3 (Jay's order) |
| Parvati/Megami's file location + her existing face keys | Owed by the survey | Phase 5 |
| Pilot 2 skin tone — keep Parvati's, or take Angel's? | **OPEN — Jay to say** | Phase 5 texture step only; the shape fit doesn't need it |
| Pilot 1 no-glasses photo (would fix the eye/brow occlusion) | **Nice to have — Jay, only if you have one** | Nothing — the fit proceeds with down-weighted eye/brow landmarks |
| Glasses stage — mod Daldri's Eye Glass L/R to match the photos' black rectangular frames, show after the no-glasses likeness (Jay 2026-11-08 ~09:43) | Planned (§3 stage 7) | Waits on the no-glasses likeness being shown first |
| Pilot 1 back-of-head photo (would replace the inferred locs back) | **Nice to have — Jay, only if you have one** | Nothing — the back is built from the front pattern and labelled inferred |
| HairDeck wiring (future card hairstyles) | Not started — after the pilots | Nothing in this plan |
| LYHM / LSFM licence reads | Phase 0 task, not a pick | Nothing — the house basis doesn't need them |

---

## 9. What this plan does NOT do

- It does not use FLAME, SMPL/SMPL-X, or BFM anywhere — not as a model, not as a front-end, not as a measurement. The design doc's FLAME recommendation is corrected here, not followed.
- It does not do a 2D face-swap pasted on a photo. The output is a 3D shape on the model's own mesh and bones, with shape keys that animate.
- It does not buy anything. Every tool above is free; HairDeck, Tuftwork beta, and Colab free tier included. No paid tool is bought on the strength of this plan.
- It does not upload any photo or video anywhere. The reference photos stay on this machine; the fit runs locally or on Jay's free Colab (his account), never on a third-party face service.
- It does not present a fit as a finished model until the §6 gates pass and the renders have been watched side by side — and Jay's eyes are the final authority.

---

## Sources

- FLAME licence (read verbatim 2026-11-08): https://flame.is.tue.mpg.de/modellicense.html — Open Model License: CC-BY-4.0 grant + "The model may not be used for pornographic purposes or to generate pornographic material whether commercial or not" + no fake/libelous/misleading/defamatory content. FLAME Texture: CC BY-NC-SA 4.0 + same porn ban (https://flame.is.tue.mpg.de/texturelicense.html).
- EMOCA licence: https://emoca.is.tue.mpg.de/license.html — "Any other use, in particular any use for commercial, pornographic, military, or surveillance, purposes is prohibited."
- INFERNO (EMICA): https://github.com/radekd91/inferno — "available for non-commercial scientific research purposes."
- Pixel3DMM: https://github.com/SimonGiebenhain/pixel3dmm — GitHub licence NOASSERTION; paper (May 2025) https://arxiv.org/abs/2505.00615 — +15% geometric accuracy on posed expressions vs baselines.
- Pix2NPHM / NPHM: https://github.com/SimonGiebenhain/NPHM — licence NOASSERTION; Pix2NPHM (CVPR 2026) beats MICA on NeRSemble-SVFR.
- BFM licence: https://faces.dmi.unibas.ch/bfm/main.php?nav=1-2&id=downloads — non-commercial research only; commercial quote €10,000/yr or €40,000 perpetual (https://github.com/FuxiCV/MeInGame/issues/16). SadTalker withdrawn 2026-09-15 over BFM (https://free.ai/video/talking-head/).
- MediaPipe Face Landmarker: Apache-2.0, 478 landmarks + 52 blendshapes (already in the mocap pipeline).
- HairDeck: https://github.com/hyz317/HairDeck — Apache-2.0 (repo licence + HF checkpoints); arXiv:2610.40599 (29 Oct 2026); ~1.01 s per card set, Chamfer 0.0066 vs CHARM 0.0117, orientation error 16.8° vs 40.0°; depends on gated SAM 3 + DINOv3 weights.
- HairStep: https://github.com/GAP-LAB-CUHK-SZ/HairStep — CVPR 2023 Highlight, single-view strands, ~3 s inference; LICENSE file not found — UNCONFIRMED.
- Im2Haircut: https://github.com/Vanessik/Im2Haircut — ICCV 2025, single-view strands; code CC BY-NC-SA 4.0 + LICENSE_3DGS; depends on Deep3DFaceRecon (BFM).
- MonoHair: https://github.com/KeyuWu-CS/MonoHair — CVPR 2024 Oral, monocular video; uses a FLAME template for the head fit.
- UniHair: arXiv:2409.16863 — single-view, Gaussian, handles braids; licence UNCONFIRMED.
- PanoHair: BMVC 2025 — generative latent inversion, ~5 s geometry; licence UNCONFIRMED.
- Hair research (cards workflow, Kimiko's hair measured): `~/workspace/hair-research/HAIR-RESEARCH.md`.
- Scan-pipeline design (superseded on FLAME only): `~/workspace/scan-pipeline/DESIGN.md`.
- Daldri face tools (measured 2026-11-08): 396 face bones; body keys `M Smile M`, `M- "O" -M`, `M Lip bite M`, `New face`; eyes 14 keys each; hair 9 meshes; Eye Glass L/R meshes.
- Pilot 1 reference: `~/workspace/user/files/1000181986_0_3rwg.jpg`, `1000181985_1_qr70.jpg`, `1000181984_2_5s3p.jpg`.
- Pilot 2 reference: `~/workspace/video-mocap/video457/` (v457.mp4, 408f, face 407/408, `v457_face_mesh.csv`, `v457_face_blendshapes.csv`, REPORT.md), `video482/` (`v482_gate_v2.json`, face 629/897), `video476/`, `video898/` (ROLLOUT-898-2026-11-07.md — face misattribution f266–306).
- Free locs checked: Sketchfab CC-BY — "Roblox Layered and Dread Lock" (https://sketchfab.com/3d-models/roblox-layered-and-dread-lock-3d-model-322bc2012acd4d8697b74920fa9e2b66), Tiko "Hair" collection (https://sketchfab.com/tikoavp/collections/hair-by-tiko-ed66c25208b04870b100785ed9bbfe8b); Daz free hair search (no free G8 locs found).
