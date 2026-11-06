# NSFW / M-rated 3D animation, rigging and wording — research report

**Project context (from the mission):** a private, adult-only 3D sandbox using adult female characters, e.g. Daz Genesis 8/9 and Blender Rigify models. All characters discussed are adult fictional characters. No minors, no real persons, no non-consent scenarios.

**Wording rule applied throughout:** system level only. No graphic sexual detail, no explicit anatomical instructions, no pornographic narration. Adult marketplace categories are described in neutral terms; no graphic product titles are reproduced.

**Reading dates and confidence flags.** Research was done 2026-11-03. A fact is marked:
- **verified live** — read by direct page fetch in this run;
- **index** — taken from search-index results / secondary descriptions, not re-fetched;
- **conflicting** — sources found in this run disagree; check live before acting.

**Short answer.** The reliable, legal core pipeline is: (1) get generic motion from Mixamo (free) and CC0 mocap, plus Genesis-native animation/expression packs from the Daz store for Genesis figures; (2) rig with Diffeomorphic (Genesis → Blender, MHX or Rigify), Rigify (Blender-native), Auto-Rig Pro, or AccuRIG, and retarget everything else — no library ships natively on every rig; (3) build adult-specific posing and expression presets by hand on an owned character, driven by one intensity parameter per state (see §3 and §4.3); (4) store each interaction as a named, loopable clip with parameters, not as a single baked timeline (§5). SmutBase is mainly a rigged-model and pose-library source, **not** a verified multi-clip animation library (§5.8). Koikatsu / Honey Select 2 are pattern references and, where their own tools are used, require a legally owned copy of the game (§5.4–§5.5, §6).

---

## 1. Where to get animations and facial expressions, legally

### 1.1 Source table

| Source | Free / paid | Licence | Formats | Genesis 8/9 | Rigify / Blender | Adult-specific? |
|---|---|---|---|---|---|---|
| Mixamo (Adobe) | Free with Adobe ID; no Creative Cloud subscription required | Royalty-free for personal, commercial and non-profit projects incl. films/games (verified live) | FBX | No — its own skeleton; retarget required | Retarget required | No — generic humanoid motion |
| CMU Graphics Lab mocap (FBX conversions) | Free | Free to copy/modify/include in commercial products; do not resell the data itself, even converted | FBX (bones only, no finger animation in that conversion) | Retarget required | Import BVH/FBX, retarget | No — generic mocap |
| Daz 3D store animation / expression products | Paid, Daz-owned | Daz standard licence for 2D renders/video; **Interactive Licence required** for interactive/distributed 3D use (verified live) | .DUF (Daz-native), aniBlocks | **Yes — native** | Via Diffeomorphic import; poses approximate after Rigify conversion | Some products are adult-themed; most are general motion/emotion |
| ActorCore (Reallusion) | Paid; small free slice reported | Free assets reported licensed for commercial use; mass-distribution/game use reported to need a separate application | FBX etc. | Retarget required | Retarget required | No — generic mocap |
| CGTrader / ArtStation packs | Per-seller paid, some free | Per listing — no marketplace-wide CC0 grant | FBX, .blend, blendshapes | Usually no (check listing) | Often Auto-Rig Pro rigs; retarget/adjust per rig | Some adult-themed listings exist; check each listing |
| RenderHub adult section | Paid, per seller | Per listing | Daz formats, FBX | Filters for Genesis 8/8.1/9 existed | Via import | **Status in flux — see §1.4** |
| SmutBase / Open3DLab / SFMLab | Free to download | Per project — creator chooses; many uploads are fan ports whose source licence does not permit redistribution | FBX, .blend, Maya, 3ds Max | Some Genesis ports | Some Rigify / Auto-Rig Pro / MHX builds | Adult-model hub; **not** a guaranteed explicit-clip library (§1.5, §5.8) |
| Sketchfab (CC0 filter), BlenderKit, Blender Studio, Quaternius / Kenney / 100 Avatars | Free (CC0) | CC0 (filter per asset) | FBX, .blend, glTF | Retarget required | Yes, native or retarget | No — generic base motion/characters |
| Koikatsu / Honey Select 2 modding systems | Requires owned game (see §6) | Game licence; community poses/scenes are per-creator | .png cards/scenes, .dat poses (see §5.4–§5.5) | No | No | Pattern only for an original sandbox |

### 1.2 Mixamo — verified live

- Source: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html — **verified live, 2026-11-03.**
- Characters and animations are royalty-free for personal, commercial and non-profit projects, including films and games. The auto-rigger and library are for bipedal humanoids only: a humanoid with distinguishable head/body/arms/legs, clean mesh, neutral pose, centred at origin, no extra scene objects. Not available for Enterprise/Federated IDs or China country codes. Export is FBX; the Mixamo skeleton must be retargeted to Genesis, Rigify or Unreal Manny — it is not a native Genesis rig.

### 1.3 Daz 3D store — Genesis-native, paid

Examples found 2026-11-03 (index; check live prices before buying — nothing was purchased in this run):

- Animated Motion Poses for Genesis 9 Toon & Genesis 8 Female, $19.99 — https://www.daz3d.com/animated-motion-poses-for-genesis-9-toon--genesis-8-female
- Expressions and Face aniBlocks for Genesis 9, $24.99, 106 sliders + 106 aniBlocks — https://www.daz3d.com/expressions-and-face-aniblocks-for-genesis-9
- Fight Animation for Genesis 9, 8 — https://www.daz3d.com/fight-animation-for-genesis-9-8
- Genesis 8 Bundle Expressions & Face aniBlocks — https://www.daz3d.com/genesis-8-bundle-expressions-face-aniblocks
- Daz Mocap Live (Rokoko Edition) — connects Rokoko Studio to Daz Studio, with pose/expression copying across Genesis generations reported — https://www.daz3d.com/mocap-live

**Licence — critical distinction, verified live:** https://www.daz3d.com/interactive-license-info (fetched 2026-11-03). The standard licence covers 2D renders, videos, HDRIs/VR scenes, which the user owns. An **Interactive Licence is required to use/distribute Daz 3D data in games or other applications that manipulate the 3D data**, and not every product offers one. For a private sandbox that only renders, the standard licence is the reported position; for a distributed/interactive 3D build, an Interactive Licence per product used is required. Daz content is **not** freely redistributable 3D data.

### 1.4 RenderHub — conflicting / in flux

Older listings and the mature-content section at https://www.renderhub.com/mature-content were found, with SafeSite Adult gating and Genesis 8/8.1/9 filters. But a forum post dated about 119 days before 2026-11-03 — https://www.renderhub.com/forum/14774/big-changes-at-renderhub-a-platform-evolution — and the current Acceptable Use Policy — https://www.renderhub.com/info/acceptable-use-policy — indicate the adult section was being removed/restricted and sexually explicit adult content is prohibited. **Report this as conflicting/in-flux, not as a stable adult animation marketplace. Recheck live before relying on it.**

### 1.5 SmutBase / Open3DLab — community hub, with licence cautions

- Verified live by direct fetch, 2026-11-03: https://open3dlab.com/about/ — Open3DLab is general-purpose; SmutBase (founded 2016) is its adult-focused sister site; SFMLab is for Source Filmmaker. Creators upload FBX/Blender/Maya/3ds Max files; files are free to download; the sites are 18+ only; **each project chooses its own licence**. The same FAQ states explicit sexual-activity depictions are disallowed on the sites (paraphrased only). Treat SmutBase primarily as a character/prop/model hub, not as a guaranteed source of explicit animation clips.
- Licence caution (index, secondary sources, 2026-11-03): in a reported October 2026 scrape sample, 423 of 712 projects were non-commercial only, and many uploads are fan ports of game/Daz characters whose original licences do not permit redistribution. Check per-project licence, original authorship, and ownership of any source Daz/game asset; a SmutBase page licence alone does not cure an underlying IP problem.
- Creator pattern (index): Mustard (https://www.mustard3d.net/) — 53-character catalogue; fully released models are free on SmutBase with a Public badge; Patreon tiers give early/preview access. This is a creator-level pattern, not a blanket licence for all SmutBase uploads.

### 1.6 Other sources (index, 2026-11-03)

- **CMU mocap FBX conversions:** 2,548 FBX files reported at https://huggingface.co/datasets/gbionics/cmu-fbx/blob/main/README.md. Free to copy/modify/include in commercial products, but do not resell the data itself even in converted form. Bones-only, no finger animation in that conversion.
- **ActorCore:** individual clips historically reported $1.50–$12, packs $59–$200, characters $30 each — https://www.cgchannel.com/2022/01/download-28-free-mocap-moves-from-actorcore/976/ and https://cdn-www.reallusion.com/ContentStore/promo/Motion-Library/default.html. Free assets reported as licensed for commercial use, but mass-distribution/game use reported as requiring a separate application. Treat current pricing and free-clip count as check-before-use.
- **CGTrader example:** 2000+ FBX animation pack, categories including Communication, Dance, Exercise, Love/Romance, Female/Male Photo Shoot, Fight, Walk/Run — https://subscriptions.cgtrader.com/3d-models/scripts-plugins/animation/2000-animation-pack-fbx — animations only, no character included, retargeting required, minor adjustment may be needed per rig. Other CGTrader/ArtStation listings found were rigged with Auto-Rig Pro (.blend + FBX + blendshapes); licence is per listing.
- **Koikatsu / Honey Select 2:** pattern only (§5.4–§5.5, §6). Do not present game files, extracted animations, or repack downloads as a legal source. The reusable pattern for an original sandbox is: pose library + IK/FK handles + expression sliders + timeline keyframes + scene/props + state triggers, implemented on an owned rig. A later report noted ILLGames successor titles moving to IL2CPP and stricter anti-modding terms, so older modding patterns may not transfer.

---

## 2. How to rig a model automatically — tool by tool

"Automatic" here means: the tool builds the skeleton, skin weights, or control rig from a mesh or a marker set. In every route, hand work remains (weight cleanup, corrective shapes, face/finger refinement, retarget-pose alignment, engine export). Nothing below is a one-click finished character.

| Tool | Automatic | Still hand work | Fits Genesis 8/9 | Fits Rigify |
|---|---|---|---|---|
| Daz Studio + Diffeomorphic (free add-on) | Import Genesis via .duf/.dbz Easy Import; rig-type choice at import: native Daz rig, MHX, or Rigify | Morphs cannot be added after rig conversion; pose/animation fidelity differs by rig choice (see below) | **Yes — native source** | Yes, via Rigify import choice |
| Daz to Unreal Bridge | Imports Genesis 3, 8, 8.1, 9 with prepped skeleton; Genesis 9 IK Rig/Retargeter support | Compatibility notice: may not currently be compatible with the latest Daz Studio version (index) | **Yes** | No — Unreal pipeline |
| Rigify (bundled with Blender, free, GPL) | Generates IK/FK control rig, tweak bones, spine/head/finger controls, modular face rig from a fitted metarig | Metarig fitting, mesh prep, weight cleanup, face shape keys, retargeting, DEF-only export (§4.1) | Via Diffeomorphic only | **Yes — native** |
| Auto-Rig Pro (paid, Superhive) | Smart bone placement on T/A-pose humanoids, skinning, face rig option, Remap retargeting, engine-ready FBX/glTF export; Quick Rig converts an existing Mixamo/Character Creator/Daz/VRoid skeleton into an ARP control rig keeping weights | Weight cleanup, face/finger refinement, corrective shapes, retarget-pose alignment | Via Quick Rig / import | Alternative to Rigify, not Rigify itself |
| AccuRIG (Reallusion, free desktop app) | Automatic humanoid rigging with notably good finger/hand handling; FBX/USD export to Unreal/Unity/Blender/iClone/Maya | A-pose orientation and scale sensitivity, manual joint tweaks; no face rig reported in the version described | Retarget required | Retarget required |
| Mixamo auto-rigger (free, Adobe ID) | Skeleton + skin weights from a clean humanoid mesh, plus instant library application | Mesh cleanup, neutral pose, retargeting to target rig; motion not in the library must be made elsewhere | Retarget required | Retarget required |
| Cascadeur (AI-assisted keyframing) | AutoPosing from a few controllers, AutoPhysics for balance/momentum, AI inbetweening | **Assumes an already-rigged character — it is not a one-click rigger** | Via import | Via import |
| Rokoko (Vision + Studio + suits) | Browser video-to-motion; Studio cleans, foot-locks and retargets; exports FBX/BVH | Foot-slide, jitter, occlusion cleanup, finger/face passes | Via FBX/BVH retarget | Via FBX/BVH retarget |
| Move AI | Multi-camera (up to 6 phones) or single-camera cloud mocap | Cleanup, retargeting; pricing/tier check-live (see below) | Via FBX/BVH retarget | Via FBX/BVH retarget |
| MediaPipe (Google, open-source) | Pose (33 body landmarks), Face Mesh (468/478 3D landmarks), Hands (21 per hand), Holistic combined — tracking only | **Not a rigger or animation library**: map landmarks to bones/shape keys, smooth, retarget, clean | Via landmark mapping | Via landmark mapping |
| VRM / VRoid Studio (Pixiv, free) | VRoid authors anime-style humanoids, exports VRM directly; VRM is glTF-based with a humanoid bone map, named expressions, spring bones | Genesis-to-VRM requires retargeting/re-rigging; not Genesis-compatible directly | No — retarget required | Retarget required |
| Unreal IK Rig + Retargeter | Create IK Rig for source and target (chains: spine, arms, legs, head, etc.), IK Retargeter, align retarget pose, export retargeted animations | Chain setup, retarget-pose alignment, per-skeleton checks | **Yes — one IK Rig can be reused across Genesis 8 females (shared skeleton, per secondary guidance)** | Via FBX import + IK Rig |

Sources (index, 2026-11-03, unless stated): Diffeomorphic Easy Import — https://diffeomorphic.blogspot.com/2021/03/easy-import.html; Daz to Unreal Bridge — https://forum.daz3d.com/unreal-bridge; Rigify manual — https://docs.blender.org/manual/sl/3.6/addons/rigging/rigify/basics.html and https://docs.blender.org/manual/vi/3.3/addons/rigging/rigify/rig_features.html.

**Diffeomorphic rig-choice rule (index, community guidance, 2026-11-03):** MHX is better for importing Daz poses/animations; Rigify is better for original Blender animation, with Daz poses approximated and hand adjustment needed. Converting to Rigify can lose Daz FACS rig weighting for face-capture CSV workflows. Daz's official DazToBlender bridge is the simpler one-click alternative but was reported as less complete on older products.

**Pricing — conflicting, check live (index, 2026-11-03):**
- Auto-Rig Pro: Full about $50, Lite about $25, Quick Rig about $12.50 in one comparison; about $40 in other guides. Report as a range.
- Cascadeur: Free is non-commercial only, .casc export only, 300-frame / 120-joint cap; Indie about $8/month billed annually or $19/month billed monthly (commercial under $100k/year revenue); Pro about $33/month annually or $49/month monthly, unlimited commercial plus retargeting. Paid annual tiers were reported to convert to a perpetual licence after 12 months.
- Rokoko Vision: free single-camera tier reported as 15-second clips in some sources and 30 seconds/month in others — tier-changed, check live. Dual-camera and BVH/CSV/live streaming are paid. Rokoko Studio is free. Smartsuit Pro II hardware was reported around $2,500.
- Move AI: pay-as-you-go from $0.012/second in one source, quote-based in another — check live.
- DeepMotion / Plask (context): DeepMotion free about 60 seconds/month non-commercial, paid from about $15; Plask free about 15 seconds/day. Both export FBX/BVH/GLB in reported tiers. Single-camera limits: weak fingers/face, occlusion, foot slide.

**General hand-work list for every auto-rig route:** weight-paint cleanup (armpits, hips, fingers, face), corrective/JCM shapes for extreme bends, clothing/hair physics, scale/orientation/root-motion fixes, foot contact, eye/lip sync, expression-morph linking, engine export filtering (Rigify DEF-only, baked keys).

---

## 3. Neutral wording — action taxonomy and copy-usable word list (system level only)

### 3.1 Interaction verbs (copy-usable)

approach · greet · hold hands · embrace · hug · cuddle · sit together · lie together · lean in · turn toward · kiss (cheek / forehead / lips, as user-specified) · dance · pose · hold · guide · follow · lead · mirror · sit beside · rest head on shoulder · interlace fingers · gentle touch · intimate touch (as a system label, no further detail).

### 3.2 Interaction states

- **Proximity:** far / near / close / touching
- **Contact:** none / light / sustained
- **Pace:** slow / gentle / playful / energetic
- **Duration / looping:** one-shot / loop / hold; loop length in seconds or beats
- **Transition:** fade / blend / cut; blend time in frames or seconds
- **Participants:** character A / character B; roles: lead / follow / mirror

### 3.3 Consent / safety parameters (system labels only)

- **consent:** given / paused / withdrawn / not set
- **comfort:** 0–1 · **affection:** 0–1 · **arousal:** 0–1 (named parameter only) · **mood:** affectionate / playful / shy / confident / relaxed / tender · **energy:** low / medium / high
- Stop / pause / resume commands must always be available. Adult fictional characters only; no minors, no real persons, no non-consent scenarios.

### 3.4 Facial expression names (system labels)

neutral · smile · soft smile · grin · laugh · blush · flushed cheeks · raised brows · lowered brows · wide eyes · half-closed eyes · eyes up · eyes closed · gaze toward / away · mouth open · tongue out (face-channel label, in the extreme-face preset only, §4.3) · pout · surprise · shy glance · tender gaze · arousal expression (intensity 0–1, no further detail).

### 3.5 Body language (system labels)

relaxed shoulders · leaning in · leaning back · arms open · arms around · head tilt · head resting · hand on shoulder / arm / waist (contact-target label) · facing toward · facing away · kneeling · sitting · standing · lying · dancing.

### 3.6 Scenario themes (location/theme labels only)

romance · date · bedroom (location label) · studio photo · dance · rehearsal · spa / relaxation · picnic · beach · evening at home · **wrestling / combat as a separate non-sexual category** · sparring · training · performance.

### 3.7 Copy-usable pattern

> Character A: embrace, pace slow, affection 0.8, arousal 0.4, expression soft smile + blush, theme date, location living room, duration loop, consent given

Replace the values with placeholders for each scene; the pattern, not a narrative, is the deliverable. A scene spec should always name: participants, action verb, pace, state parameters, expression set, theme/location, duration/looping, transition, and consent state.

---

## 4. Follow-up 1 — Rigify deep dive and extreme / ahegao-style faces

### 4.1 Rigify: what is automatic vs. what still needs hand work

**Automatic (index, Blender manual, 2026-11-03):**
- Bundled with Blender (enable in Preferences > Add-ons), free. Workflow: add a Human (or Basic Human, quadruped, cat, wolf, horse, shark) metarig, move its bones to match the mesh, click Generate Rig. Rigify then generates the control rig: IK/FK limbs with switching sliders, tweak bones, spine/head controls, finger controls, and, in the Blender 3+ modular face rig, jaw, eye, mouth, brow and cheek controls with sliders including Mouth Lock (mouth opening vs. sealed lips while jaw moves) and Eyes Following (eyelids/lower brow follow eye movement).
- Regeneration is cheap: edit the metarig and regenerate, keeping weights where possible.

**Rigify does NOT automatically:** place the metarig bones, choose the character's proportions, or create facial shape keys. It generates controls from the metarig template the user fitted. Skinning is a separate step: parent mesh to the generated rig with Automatic Weights (bone-heat) — automatic in the sense of computing weights, but not part of Generate Rig itself.

**Still hand work:**
- Mesh prep: clean, manifold geometry, applied transforms, correct scale (Rigify assumes about 1 unit = 1 metre, human about 2 units tall), A/T-pose with slight elbow/knee bend so Rigify knows bend direction.
- Metarig fitting bone-by-bone, symmetry, face-bone alignment to eyes/mouth/brows, and deciding which face/limb modules to include.
- Weight-paint cleanup: stray weights, armpits, hips, fingers, eyelids/lips, and any bone-heat failure (non-manifold geometry, duplicate/interior faces, bone outside the mesh).
- Face: Rigify face bones deform the mesh; they do not by themselves give a named expression library. Named expressions must be built as shape keys, pose assets, or drivers, or imported from a Genesis/ARKit set and remapped.
- Retargeting: Rigify has no built-in Mixamo retargeter; use ARP Remap, Rokoko retargeter, Blender's free Retarget extension (Blender 5.0+ reported), or manual Copy Rotation constraints + Bake Action.
- Engine export: only DEF- bones deform the mesh; a full Rigify human rig was reported at about 700+ total bones vs. about 60–80 DEF bones. Export deform-only, bake animation (constraints/drivers do not survive FBX/glTF), single root at origin, correct forward/up axes, disable Add Leaf Bones in FBX, limit influences per vertex for the target engine.
- For a Genesis figure imported via Diffeomorphic, choosing Rigify at import is the Rigify route; choosing MHX preserves Daz pose/animation import better. For a fresh Blender/Rigify-native character, Rigify is the native route.

Sources: https://docs.blender.org/manual/sl/3.6/addons/rigging/rigify/basics.html ; https://docs.blender.org/manual/vi/3.3/addons/rigging/rigify/rig_features.html ; https://animalanimator.com/blender-rigify-for-rigging-animals-and-making-epic-animations/ ; https://github.com/sharks820/veilbreakers-gamedev-toolkit/blob/HEAD/docs/AAA_HUMANOID_RIGGING_REPORT.md

### 4.2 Expression / face packs table

| Pack / tool | Free / paid | Rig compatibility | What it gives |
|---|---|---|---|
| Daz: Expressions and Face aniBlocks for Genesis 9 | $24.99 (index) | Genesis 9 native (.DUF) | 106 sliders + 106 aniBlocks (1-second neutral→expression→neutral blocks, stretchable in aniMate) |
| Daz: Genesis Expressions and Face aniBlocks (original Genesis) | $16.95 (index) | Original Genesis | 48 morph aniBlocks + 48 expression morphs |
| Daz: Genesis 8 Bundle Expressions & Face aniBlocks | Paid (index) | Genesis 8 Female/Male | 83 expressions |
| Daz: Genesis 3 & 8 Face Controls | Paid (index) | Genesis 3/8 | FACS-based system using the Genesis armature; named FACS poses (Brow Raise, Inner/Outer Brow Raise, Brow Lower, Cheek Raise/Lid Compress, Upper Lid Raise, Lid Tightener, etc.) |
| Daz: Face Control Expansion for Genesis 8.1 Female/Male | Price not stated in snippet found | Genesis 8.1 | Extra brow, cheek, eye, lip, nose and ear morphs |
| Daz: NG Faces of Anger and Disgust for Genesis 9 | $21.99 (index) | Genesis 9 | 50 expressions plus asymmetric versions |
| Daz: Expression Randomizer for Genesis 9 | $22.99 (index) | Genesis 9 | Mixes installed expressions into new sets |
| Daz: character-specific 40-expression packs | $15.95 each (index) | Figure-specific (e.g. Genesis 8 Female + a named character) | 10 Angry / 10 Happy / 10 Sad / 10 Surprised, dials 0–100 — general emotion packs, not adult-specific |
| FaceIt (Superhive, Blender) | $78 ARKit tier, $99 Unlimited Expressions, $289 Studio (index) | Generic humanoid / Rigify face-rig generation reported | Landmark-based generation of 52 ARKit shape keys, drivers to a control rig, face-capture baking. The FaceIt control rig itself does not export; bake to shape keys or DEF bones for engines |
| ARKomposeIt (Superhive, Blender) | Price not confirmed in snippet found | Generic humanoid with existing ARKit keys | Scans existing ARKit shape keys and composes 100+ expression templates (core emotions, speech visemes, fantasy/cartoon styles) without creating the ARKit keys itself; video-mocap variant uses MediaPipe Face Landmarker locally |
| InstaRig (Holotype, Blender 4.5+) | Pre-order $9.99, target release early November 2026 (index) | Rigify-based rig option or its own rig | One-click ARKit blendshapes + weighted facial rig; manual cleanup may still be needed |
| LiveLinkFace ARKit Receiver (GPL v3, free) | Free | Blender 4.5.0+, same-named shape keys | Receives 52 ARKit blendshape values over UDP from iPhone Live Link Face and maps them to same-named shape keys |
| Blender Pose Shape Keys extension | Free (Blender Studio tool) | Any rig | Sculpt a posed correction, auto-initialise a driver from bone transforms, bake into shape keys |
| VRM 1.0 custom expressions | Free (author-defined) | VRM only | No built-in extreme preset; author-defined custom expressions bound to morph targets, weight 0–1 |

Sources (index, 2026-11-03): https://www.daz3d.com/expressions-and-face-aniblocks-for-genesis-9 ; https://www.daz3d.com/genesis-expressions-and-face-aniblocks ; https://www.daz3d.com/genesis-8-bundle-expressions-face-aniblocks ; https://www.daz3d.com/genesis-3--8-face-controls ; https://www.daz3d.com/face-control-expansion-for-genesis-81-male ; https://www.daz3d.com/ng-faces-of-anger-and-disgust-for-genesis-9 ; https://www.daz3d.com/expression-randomizer-for-genesis-9 ; https://superhivemarket.com/products/faceit/docs/new ; https://superhivemarket.com/products/arkomposeit?search_id=50461783 ; https://holotype.com.sg/shop/blender/instarig/ ; https://deepwiki.com/shun126/livelinkface_arkit_receiver ; https://studio.blender.org/tools/addons/pose_shape_keys ; https://github.com/vrmxt/Extended-VRM-Specs/blob/main/references/face-expression-systems.md

**Compatibility note:** Genesis packs are figure-generation-specific. A Genesis 8 pack does not automatically work on Genesis 9; conversion tools exist but facial bones/expressions except eyes were reported as not transferred by one converter bundle. Import to Blender via Diffeomorphic requires importing Face Units/FACS and, for vendor custom morphs, loading missing morphs when importing a pose/action.

**Shape-key/driver principle (applies to all Blender/Rigify face work):** Basis + named shape keys (0.0–1.0), driven by bone rotation/location or a custom property via scripted-expression drivers; corrective keys driven by rotation difference; a Rigify face control can drive several keys at once, and a named preset can drive several keys/channels at once.

### 4.3 Extreme / ahegao-style faces — finding and safe system-level recipe

**Finding: no dedicated, verified mainstream commercial pack** for Genesis or Rigify with that exact name was found in Daz store or Superhive searches on 2026-11-03. Do not claim one exists.

What does exist (index, 2026-11-03):
- Adult expression presets bundled inside RenderHub character packs, described in neutral terms as seductive/flirty/shy/coy presets, typically 4–11 presets per character (e.g. https://www.renderhub.com/digital-drapery-co/dd-emma-hd-for-genesis-9-female with 11 presets). Each seller page, figure, and licence must be checked individually; these are Genesis packs, not Rigify packs. RenderHub status is in flux (§1.4).
- VRM route: VRM 1.0 has no built-in extreme preset; it allows author-defined custom expressions bound to morph targets, weight 0–1. The same channel combination below can be saved as a custom VRM expression named by the author (e.g. `extreme_arousal_face`), without needing a purchased pack.

**System-level definition only,** from https://en.wiktionary.org/wiki/ahegao (index, 2026-11-03): an exaggerated face combining eyes looking up/rolled, open mouth, tongue out, and flushed cheeks.

**Channel-combination recipe (no further detail):**
1. Channels: `eyeLookUp` (left/right), `jawOpen`, `tongueOut`, cheek flush/blush material or cheek-raise channel, brow relaxed/lowered, eyelids partly closed/squint.
2. Drive the whole combination with one intensity slider (0.0–1.0) plus a decay/return-to-neutral curve.
3. Save it once as a named preset: Daz morph-dial set / aniBlock, Blender pose asset / shape-key mix, or VRM custom expression.
4. Blend it with blink/look-at overrides (they must win over the preset, or the eyes will fight the look direction).
5. Test at 0.25 / 0.5 / 1.0 for mesh breakage around eyes, lips and tongue; fix with corrective keys.

**Rig compatibility summary for faces:** Genesis = morph dials + FACS bone rig in Daz, shape keys after Diffeomorphic import; Rigify = bone controls + user-built shape keys/drivers, no bundled expression library; VRM = blendshape presets + custom expressions; ARKit 52 is the cross-system channel vocabulary that bridges Blender, FaceIt, LiveLinkFace and VRM/ARKit workflows after name mapping.

---

## 5. Follow-up 2 — How people animate adult 3D models in practice

### 5.1 The full workflow, end to end (system level)

1. **Rigged model.** Genesis via Diffeomorphic (MHX or Rigify), Blender-native Rigify/ARP character, or VRM model. One file per character, with its own rig.
2. **Block the scene.** Both characters in the same file/scene, shared root/ground reference, camera and set/props placed first. Key contact frames first (start / mid / end for a loop; contact / down / passing / up for locomotion), then fill inbetweens, then face and secondary motion (hair/cloth) last.
3. **Get motion three ways, and combine them:** (a) hand keyframes in Pose Mode; (b) a pose from a pose library, held or eased between poses; (c) a retargeted clip (Mixamo/CMU/ActorCore FBX/BVH, or captured video mocap) — see §5.7.
4. **Store as named, loopable clips.** Each interaction is one named Action/clip with parameters (pace, intensity, expression set) — not a single baked timeline. Loops must match first/last pose **and** velocity, or the seam will pop.
5. **Clean, then export.** Graph Editor easing, foot-contact pass, jitter pass, clipping pass; bake constraints/drivers to keys; export DEF bones only (Rigify) or the target skeleton (Unreal/Unity/VRM).

### 5.2 Blender animation — actual workflow steps

1. Rigged model (Rigify/ARP/MHX) → Pose Mode keyframes, or imported FBX/BVH retargeted via ARP Remap / Rokoko retargeter / Blender Retarget extension / manual Copy Rotation + Bake Action.
2. **Action Editor:** one clip per Action. **NLA Editor:** Push Down to strips, slide/scale, blend in/out, loop, mute. **Graph Editor:** cleanup (ease, foot-slide, jitter). Bake to DEF bones for export.
3. **Pose Library (Asset Browser, Blender 3.0+):** a pose asset is a one-frame Action; a single asset can hold slots for two or more armatures, so a two-character pose can be stored as one asset. When appending a model to a new file, append its Actions as well, or facial-expression actions will not show.
4. **File types:** `.blend` (model + rig + Actions + pose assets in one file); `.fbx` / `.bvh` for imported/exported motion; `.glb/.gltf` for engine/VRM-adjacent export. A `.blend` is the only format that keeps the full Rigify control rig; FBX/BVH keep only baked bone keys.

Sources (index, 2026-11-03): https://mocaponline.com/blogs/mocap-news/blender-nla-editor-guide ; https://github.com/brianhearn/expert-pack/blob/HEAD/packs/blender-3d/workflows/character-animation.md ; https://docs.blender.org/manual/de/2.93/animation/armatures/posing/editing/pose_library.html ; https://mocaponline.com/blogs/mocap-news/blender-motion-capture-guide ; https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md ; https://www.quickmagic.ai/Learning/software/Video-to-Blender-Animation-Complete-Workflow-with-QuickMagic

### 5.3 Daz Studio animate — actual workflow steps

1. Load Genesis figure → **aniMate2** (Lite/Full): drag-and-drop aniBlocks on the aniMate timeline; sub-tracks for partial body/face blocks (e.g. body block + separate face block on the same timeline).
2. **Bake to the Studio Timeline** for hand keyframe editing; **KeyMate** for per-node keyframe copy/move/edit; **GraphMate** for interpolation control.
3. BVH/PZ2 can be converted to aniBlocks via Create aniBlock from Studio Keyframes. Mixamo FBX needs a Bone-to-Hip conversion for correct hip translation in aniMate.
4. **File types:** `.duf` for scenes, poses, character presets and animated pose presets (a baked animation saved as a multi-frame pose preset is also a `.duf`); `.dsf` for product/asset data; aniBlocks are clip objects inside the Daz content system, not a standalone interchange format — to move motion out of Daz, bake to the timeline and save as an animated pose preset, or export FBX/BVH.
5. **Sharing:** a scene `.duf` references purchased products; it does not transfer those products to another user (§1.3 licence rule).

Sources (index, 2026-11-03): https://www.daz3d.com/forums/discussion/32444/getting-animate-2-and-keymate ; http://docs.daz3d.com/doku.php/public/read_me/index/90781/start ; https://www.daz3d.com/forums/discussion/49893/aniblocks-pivot-points-parenting-the-joys-of-animating-in-daz-studio ; http://ut1-webvirt-wiki.daz3d.com/doku.php/public/software/dson_importer/poser/userguide/dson_content_conversion/tutorials/convert_posess_to_duf/start

### 5.4 Koikatsu Chara Studio — actual workflow steps (pattern + owned copy)

1. Add character — spawns in T-pose. Select it in the Workspace list → **Anim > Animations** → browse categories for a preset pose/animation.
2. **FK/IK posing:** Anim > Kinematics, hand poses, joint rotation. Add maps/items/props. Save up to ten camera angles with the clapperboard icons.
3. **Timeline (BepInEx plugin, Ctrl+T in reported HF Patch versions):** keyframe characters, items, cameras, blendshapes and effects over time. ShalltyUtils Animation Baking converts an Anim preset into a Timeline animation; NodesConstraints/FolderConstraints make it adjustable per character.
4. **File types / sharing:** characters and scenes are **.png files with embedded data** (not plain images): character cards in `UserData/chara/female` (or `male`), scenes in `UserData/studio/scene`. Render output is also `.png` in `UserData/cap`. A shared scene only loads correctly with the same game version, mods and assets.
5. **Status:** pattern-only for an original sandbox; running Chara Studio or loading its `.png` cards/scenes requires a legally owned copy of Koikatsu (Steam version noted in secondary sources) plus its mod framework. Do not extract or redistribute game files.

Sources (index, 2026-11-03): https://ricedigital.co.uk/koikatsu-chara-studio/ ; https://github.com/ManlyMarco/KKS-HF_Patch/releases/tag/v1.26 ; https://steemit.com/charastudio/@ax-mmd/charastudio-starting-point ; https://gist.github.com/AX-MMD/d5310fd935bc6d65653b2d059921091e

### 5.5 Honey Select 2 Studio Neo — actual workflow steps (pattern + owned copy)

1. Workspace layer list → select character → **Anim presets** (P_M/F_Number naming reported for shared poses) → FK/IK posing, with HSPE (Honey Select Pose Editor) as an IK/FK alternative interface.
2. **Timeline plugin for HS2 (HSPlugins):** keyframes FK/IK, cameras and items; Timeline Autogen generates keyframes from a built-in animation automatically.
3. **Toolbaker HS2 tools (reported, index):** Animation Ripper (built-in animation → editable IK/FK keyframes, with the caveat that blendshapes/physics cannot all be captured) and Keyframe Copy (copy FK/IK keyframes between characters).
4. **File types / sharing:** scenes are **.png files**: HS2 Studio scenes in `UserData/Studio/Scene` (per one secondary source); Studio Neo scenes in `UserData/studioneo` (BetterSceneLoader: `UserData/studioneo/BetterSceneLoader`, subfolders = categories, `order.txt` controls order). Shared poses are **.dat files** in `UserData/studioneo/Pose`. Audio in `UserData/Audio`. HS2 Studio Neo V2 scene data is not compatible with the main game or with iOS, per a secondary creator page; Neo and original Studio scenes are not mutually compatible.
5. **Status:** pattern-only for an original sandbox; running Studio Neo or loading its `.png` scenes / `.dat` poses requires a legally owned copy of HS2. Do not extract or redistribute game files.

Sources (index, 2026-11-03): https://joan6694.bitbucket.io/ ; https://www.patreon.com/Toolbaker/posts/preview-hs2-ik-155195853 ; https://www.patreon.com/Toolbaker/posts/preview-hs2-copy-155254529 ; https://moegamer.net/2019/01/07/honey-select-unlimited-extend-more-bang-for-your-60-bucks/ ; https://www.patreon.com/MijiMoonHS2 ; https://keelhauled.github.io/HSPlugins/

### 5.6 VR / VRM pose tools — actual workflow steps

- **VRM Posing Desktop** (Steam): VRM 1.0 support, `.vrma` support, pose presets, pose loops (first/last pose matched for a clean loop), props/backgrounds, video export (`.mp4`), pose sharing via Steam Workshop, VMC protocol for VSeeFace/Unity/Unreal, animation-clip export for Unity. Mobile version (VRM Posing Mobile) is a reduced, on-the-go variant.
  Source: https://store.steampowered.com/app/1895630/VRM_Posing_Desktop/?l=thai
- **Warudo** (Steam, Windows, free for qualifying personal use): VRM/VRChat/humanoid models, webcam + iPhone ARKit face tracking, hand and full-body/VR-tracker tracking, custom expressions from blendshapes, key-motion editing, recording to FBX/BVH/WANIM.
  Sources (secondary reviews, index, 2026-11-03): https://www.aicameratools.com/reviews/warudo-review/ ; https://tech-insider.org/vtube-studio-vs-vseeface-vs-warudo-2026/ ; Warudo Motion Recorder docs: https://docs.warudo.app/zh/docs/assets/motion-recorder — FBX (skeleton + blendshapes, experimental), BVH (skeleton only), WANIM (skeleton + blendshapes + triggered expressions; Warudo playback only).
- **VSeeFace** (free, Windows, VRM 0.x reported) for live face/body preview; VRChat-style pipelines require a Unity export step for non-VRM models.
- **VRM Animation (.vrma):** glTF 2.0 + `VRMC_vrm_animation` extension — humanoid bone animation mapped by named Humanoid bone (rotation transformed to the destination VRM), expression-weight animation, gaze direction. One `.vrma` can be reused across VRM models. Source: https://vrm.dev/en/vrma/
- **Practical VR pattern:** perform or pose in VR → record as `.vrma` / FBX / BVH → clean in Blender (spacing, loop, foot contact) → retarget to the sandbox rig. VR posing is best for blocking and reference; it does not replace cleanup for two-character contact, where hand-placed IK targets and contact constraints are still needed.

### 5.7 Mocap retargeting — how one rig maps to another

Retargeting is a **bone-name + rest-pose + scale mapping**, not a file conversion:

1. Import the source armature (FBX/BVH). Fix units/axes first and apply transforms. BVH files are often in centimetres — set scale 0.01 for CMU data before doing anything else. Never retarget before resolving scale.
2. Set both rigs to a matching retarget pose (usually T- or A-pose). If rest poses or bone rolls differ, the copy will twist even with correct names.
3. Map source bones to target bones, by name or by chain: spine chain, arm chain, leg chain, head, fingers. Tools that do this: ARP Remap (auto-maps by name where possible), Rokoko retargeter (Mixamo/UE4/UE5 presets), Blender Retarget extension (5.0+ reported), Unreal IK Rig + IK Retargeter (chains + retarget pose), Unity Humanoid avatar mapping.
4. Copy rotations for all bones; copy location only for the root/hip bone. Optionally use IK chains for feet/hands to hold floor contact.
5. Bake to the target rig's own Action/clip (Blender: Bake Action with visual keying, clear constraints). Keep the untouched source action separate from the retargeted/cleaned version.
6. Clean: foot slide (timed IK / planted-foot keys), jitter (selective Graph Editor smoothing), twisted shoulders/wrists (retarget-pose correction / rotation offsets), floating/sinking (root adjustment), clipping (weights / corrective shapes).

Why VRM is the exception: both sides of a `.vrma` transfer use the standard VRM Humanoid bone map, so no manual name mapping is needed. Genesis ↔ Rigify / Mixamo / UE Manny always needs an explicit map.

Sources (index, 2026-11-03): https://mocaponline.com/blogs/mocap-news/blender-motion-capture-guide ; https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md ; https://www.quickmagic.ai/Learning/software/Video-to-Blender-Animation-Complete-Workflow-with-QuickMagic ; https://mocaponline.com/blogs/mocap-news/blender-nla-editor-guide ; https://github.com/superior-fx/vfx-supervision/blob/HEAD/skills/optical-software-troubleshooting.md ; https://www.foxrenderfarm.com/share/how-to-do-motion-capture-in-blender/

### 5.8 SmutBase models with multiple actions/clips — honest result

**Verification gap (must be stated):** direct fetching of `smutba.se` project pages was refused with a policy block on 2026-11-03. That fetch was **not** retried. Therefore file sizes and per-project clip counts from the primary SmutBase pages are **not verified** for any model below. Do not invent them. Everything below comes from secondary descriptions (index, 2026-11-03).

| Model | Creator (per secondary source) | Rig type (if shown) | Animation / pose evidence actually shown | File size | Clip count |
|---|---|---|---|---|---|
| Qhala — Blender Upgrade Version 1 | AnnoAD (built on Sir Gynn's Rigify setup) | Rigify-based | Rigify rig usable for animation; no clip count stated | Not verified | Not verified |
| Kasumi (Arhoangel) for Blender 4.4 | Updated by mokujinhornywood; original by Arho Angel | Auto-Rig Pro (updated from Rigify; original metarig unavailable) | Facial-expression Actions in an actions folder (must be appended with the model) + Pose Library use; corrective shapes for hips/thighs/torso | Not verified | Not verified |
| Tifa (FFVII Remake / Ever Crisis / Crisis Core / Dissidia) for Blender | mokujinhornywood | Auto-Rig Pro | Facial-expression Actions + pose-library definition + game poses imported as expressions | Not verified | Not verified |
| Nina Williams (Tekken 8) for Blender | mokujinhornywood | Auto-Rig Pro | Facial-expression pose gallery; 7 outfits, 3 hairstyles; Blender 5.0+ required | Not verified | Not verified |
| Pharah v5 for Blender 3.0 | (project documentation) | MHX rig (baked) | **Pose library** for full body, hands and facial expressions via Blender Asset Browser — a pose library, not a counted clip set | Not verified | Not verified |
| Ultimate D.Va 3.3 for Blender 2.8 | (secondary listing) | MetsRig-based rig | Reported as including "some animations from the game" plus IK/FK limbs/fingers/spine — stated but unlisted | Not verified | Not verified |
| Mustard catalogue (53 models) | Mustard | Blender / MustardUI | Poses as a separate Asset Library file for at least some models (e.g. Eve Beta 8, Blender 4.5+, Generation 4, corrective shapes for extreme poses); free-release status is per model (Public badge on SmutBase) | Not verified | Not verified |
| Base model by Neroticus (SmutBase project 21, secondary link only) | Neroticus | Not stated in snippet | Slider-based base for creating male/female characters; no animation evidence stated | Not verified | Not verified |

Secondary sources: https://www.deviantart.com/annoad/art/Qhala-Blender-Upgrade-Version-1-Download-1218009701 (Qhala; SmutBase project link given there — not refetched); https://www.deviantart.com/mokujinhornywood/art/Kasumi-Arhoangel-for-Blender-4-4-1177691461 ; https://www.deviantart.com/mokujinhornywood/art/Tifa-Lochart-FFVIIR-EC-CC-Dissida-for-Blender-1114328411 ; https://www.deviantart.com/mokujinhornywood/art/Nina-Williams-Tekken-8-for-Blender-1177689426 ; https://pharah.gitlab.io/model/blender/?download=alt ; https://gfx-hub.cc/3d-models/characters/26939-ultimate-dva-33-for-blender-28.html ; https://www.mustard3d.net/ ; https://www.patreon.com/redninjamomiji/posts/blender-33345071

**Licence notes on the table:** Qhala is CC-BY-NC-SA 4.0 with stated exceptions (renders/animation commissions allowed; do not resell the model or derivatives on storefronts/subscription sites). Tifa, Nina Williams and D.Va are fan ports of commercial game characters — do not present them as original, freely licensable assets.

**Conclusion for the SmutBase sub-question:** as indexed, SmutBase is predominantly a **rigged-model + pose-library** source, not a counted multi-clip animation library. The strongest multi-action evidence found is facial-expression Actions + pose galleries (Kasumi, Tifa, Nina), a full pose library (Pharah), and a stated but unlisted "some animations" (D.Va). **No model was found in usable search results with a verified, enumerated list of multiple full-body animation clips plus file size and rig type on its primary page.** Other workflow evidence: a Blender animation loop reusing SmutBase rigs (EmiNi RuRu / RuRu3DX female rig and a tentacle rig) was described at https://www.deviantart.com/vorentacle/art/Garden-Meat-Animation-1285772090 — cited only as evidence that Blender artists reuse SmutBase rigs for loops, not as a clip-count claim.

**Practical workaround:** build the clip library in Blender (NLA Actions) from poses + retargeted generic mocap (§5.2, §5.7), rather than expecting a SmutBase download to contain it.

### 5.9 Two-character / contact scenes — practical notes (system level)

Use a shared root/ground reference; pose both characters in the same file; use IK targets for hands/feet; key contact frames first, then inbetweens, then face and secondary motion last. Loops must match first/last pose and velocity. For sandbox use, store each interaction as a named, loopable Action with parameters (pace, intensity, expression set) rather than as a single baked timeline.

### 5.10 Recommended end-to-end pipeline for the private sandbox

1. **Character:** Genesis figure in Daz (owned products) → Diffeomorphic to Blender, Rigify if animating originally in Blender, MHX if reusing Daz poses/animations. Or a Blender-native Rigify/ARP character, or a VRM model.
2. **Base motion:** Mixamo + CC0 mocap (free) retargeted in Blender; Daz aniBlocks for Genesis-native motion.
3. **Interaction clips:** hand-posed + retargeted clips, stored as named NLA Actions with the §3 parameter set (pace, intensity, expression set, consent state).
4. **Faces:** Daz expression packs (Genesis) or ARKit 52 + FaceIt/ARKomposeIt (Blender); extreme preset built once as a named channel combination (§4.3) and driven by one intensity slider.
5. **Scenes:** Blender `.blend` scene per interaction (model + rig + Actions + pose assets in one file); export FBX/BVH/`.vrma` only for engine or VRM use, baked and DEF-bone-only where required.
6. **Koikatsu/HS2 pattern, not files:** pose library + IK/FK + expression sliders + timeline + scene/props + state triggers, re-implemented on the owned rig. Use the games' own tools only with a legally owned copy.

---

## 6. Pattern-only vs. legally-owned-copy — summary table

| Tool / system | Pattern you may reuse freely | Needs a legally owned copy / licence |
|---|---|---|
| Blender + Rigify / ARP / Retarget extension | Everything: workflow, pose assets, NLA Actions, retarget maps | Paid add-ons (ARP) per their own licence; mocap/clip licences per source |
| Daz Studio + Diffeomorphic | Workflow, aniBlock layering, bake-to-timeline method | Daz Studio (free app) + each Genesis figure/product used; Interactive Licence for interactive/distributed 3D use |
| Mixamo / CMU / ActorCore / CC0 packs | Retargeting workflow, generic motion | Per-source licence (Mixamo royalty-free; CMU no-resale; ActorCore per-clip/pack; CC0 per asset) |
| SmutBase / Open3DLab downloads | Rig/pose-library pattern, MustardUI-style preset organisation | Per-project licence; check source IP — fan ports do not become freely licensable by being uploaded |
| Koikatsu Chara Studio | Pose library + FK/IK + Timeline + scene/props + state triggers, re-implemented on an owned rig | A legally owned copy of Koikatsu + its mod framework to run Chara Studio or load its `.png` cards/scenes |
| Honey Select 2 Studio Neo | Same pattern as Koikatsu, plus Timeline Autogen / Keyframe Copy concepts | A legally owned copy of HS2 to run Studio Neo or load its `.png` scenes / `.dat` poses |
| VRM / VRoid / Warudo / VRM Posing | `.vrma` reuse across VRM models, VMC live preview, pose-loop matching | VRM model licences per author; Warudo/Steam terms for the tools themselves |
| Unreal IK Rig + Retargeter | Chain-based retargeting method | Unreal Engine licence; Genesis products' Daz licence for the source figures |

**Do not do:** extract game files, download repacks, redistribute Daz products inside a scene file, or treat a SmutBase upload's licence as curing the source character's IP status.

---

## 7. Could not verify / open questions

- **SmutBase primary pages:** file sizes, clip counts, and rig types could not be verified — direct fetch of `smutba.se` project pages was refused with a policy block on 2026-11-03 and was not retried. The outcome is unknown for those primary pages, not proof they are down.
- **Current pricing/tiers:** Cascadeur, Auto-Rig Pro, Rokoko Vision, Move AI, DeepMotion, Plask — sources conflict by billing period or tier; check the live product pages before buying or relying on a free tier.
- **RenderHub adult section:** status conflicting/in-flux (§1.4); recheck live.
- **Dedicated extreme-face pack:** none verified for Genesis or Rigify (§4.3); the channel-combination recipe is the verified workaround.
- **Daz store prices** quoted above are index prices from 2026-11-03; nothing was purchased and prices may have changed.
- **ILLGames successor titles:** reported move to IL2CPP and stricter anti-modding terms — older Koikatsu/HS2 modding patterns may not transfer; not verified against a primary source in this run.

---

## 8. Sources

**Verified live (direct fetch, 2026-11-03):**
- https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html
- https://www.daz3d.com/interactive-license-info
- https://open3dlab.com/about/

**Index / secondary (search results and secondary descriptions, 2026-11-03):**
- https://huggingface.co/datasets/gbionics/cmu-fbx/blob/main/README.md
- https://www.cgchannel.com/2022/01/download-28-free-mocap-moves-from-actorcore/976/
- https://cdn-www.reallusion.com/ContentStore/promo/Motion-Library/default.html
- https://subscriptions.cgtrader.com/3d-models/scripts-plugins/animation/2000-animation-pack-fbx
- https://www.renderhub.com/mature-content
- https://www.renderhub.com/forum/14774/big-changes-at-renderhub-a-platform-evolution
- https://www.renderhub.com/info/acceptable-use-policy
- https://www.renderhub.com/digital-drapery-co/dd-emma-hd-for-genesis-9-female
- https://www.mustard3d.net/
- https://www.daz3d.com/animated-motion-poses-for-genesis-9-toon--genesis-8-female
- https://www.daz3d.com/expressions-and-face-aniblocks-for-genesis-9
- https://www.daz3d.com/fight-animation-for-genesis-9-8
- https://www.daz3d.com/genesis-8-bundle-expressions-face-aniblocks
- https://www.daz3d.com/mocap-live
- https://diffeomorphic.blogspot.com/2021/03/easy-import.html
- https://forum.daz3d.com/unreal-bridge
- https://docs.blender.org/manual/sl/3.6/addons/rigging/rigify/basics.html
- https://docs.blender.org/manual/vi/3.3/addons/rigging/rigify/rig_features.html
- https://animalanimator.com/blender-rigify-for-rigging-animals-and-making-epic-animations/
- https://github.com/sharks820/veilbreakers-gamedev-toolkit/blob/HEAD/docs/AAA_HUMANOID_RIGGING_REPORT.md
- https://www.daz3d.com/genesis-expressions-and-face-aniblocks
- https://www.daz3d.com/genesis-3--8-face-controls
- https://www.daz3d.com/face-control-expansion-for-genesis-81-male
- https://www.daz3d.com/ng-faces-of-anger-and-disgust-for-genesis-9
- https://www.daz3d.com/expression-randomizer-for-genesis-9
- https://superhivemarket.com/products/faceit/docs/new
- https://superhivemarket.com/products/arkomposeit?search_id=50461783
- https://holotype.com.sg/shop/blender/instarig/
- https://deepwiki.com/shun126/livelinkface_arkit_receiver
- https://studio.blender.org/tools/addons/pose_shape_keys
- https://github.com/vrmxt/Extended-VRM-Specs/blob/main/references/face-expression-systems.md
- https://en.wiktionary.org/wiki/ahegao
- https://mocaponline.com/blogs/mocap-news/blender-nla-editor-guide
- https://mocaponline.com/blogs/mocap-news/blender-motion-capture-guide
- https://github.com/brianhearn/expert-pack/blob/HEAD/packs/blender-3d/workflows/character-animation.md
- https://docs.blender.org/manual/de/2.93/animation/armatures/posing/editing/pose_library.html
- https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md
- https://www.quickmagic.ai/Learning/software/Video-to-Blender-Animation-Complete-Workflow-with-QuickMagic
- https://github.com/superior-fx/vfx-supervision/blob/HEAD/skills/optical-software-troubleshooting.md
- https://www.foxrenderfarm.com/share/how-to-do-motion-capture-in-blender/
- https://www.daz3d.com/forums/discussion/32444/getting-animate-2-and-keymate
- http://docs.daz3d.com/doku.php/public/read_me/index/90781/start
- https://www.daz3d.com/forums/discussion/49893/aniblocks-pivot-points-parenting-the-joys-of-animating-in-daz-studio
- http://ut1-webvirt-wiki.daz3d.com/doku.php/public/software/dson_importer/poser/userguide/dson_content_conversion/tutorials/convert_posess_to_duf/start
- https://ricedigital.co.uk/koikatsu-chara-studio/
- https://github.com/ManlyMarco/KKS-HF_Patch/releases/tag/v1.26
- https://steemit.com/charastudio/@ax-mmd/charastudio-starting-point
- https://gist.github.com/AX-MMD/d5310fd935bc6d65653b2d059921091e
- https://joan6694.bitbucket.io/
- https://www.patreon.com/Toolbaker/posts/preview-hs2-ik-155195853
- https://www.patreon.com/Toolbaker/posts/preview-hs2-copy-155254529
- https://moegamer.net/2019/01/07/honey-select-unlimited-extend-more-bang-for-your-60-bucks/
- https://www.patreon.com/MijiMoonHS2
- https://keelhauled.github.io/HSPlugins/
- https://store.steampowered.com/app/1895630/VRM_Posing_Desktop/?l=thai
- https://www.aicameratools.com/reviews/warudo-review/
- https://tech-insider.org/vtube-studio-vs-vseeface-vs-warudo-2026/
- https://docs.warudo.app/zh/docs/assets/motion-recorder
- https://vrm.dev/en/vrma/
- https://www.deviantart.com/annoad/art/Qhala-Blender-Upgrade-Version-1-Download-1218009701
- https://www.deviantart.com/mokujinhornywood/art/Kasumi-Arhoangel-for-Blender-4-4-1177691461
- https://www.deviantart.com/mokujinhornywood/art/Tifa-Lochart-FFVIIR-EC-CC-Dissida-for-Blender-1114328411
- https://www.deviantart.com/mokujinhornywood/art/Nina-Williams-Tekken-8-for-Blender-1177689426
- https://pharah.gitlab.io/model/blender/?download=alt
- https://gfx-hub.cc/3d-models/characters/26939-ultimate-dva-33-for-blender-28.html
- https://www.patreon.com/redninjamomiji/posts/blender-33345071
- https://www.deviantart.com/vorentacle/art/Garden-Meat-Animation-1285772090

**Working notes in this directory:** `notes/source-mixamo-daz.md`, `notes/source-rigging-mocap.md`, `notes/source-followup-rigify-expressions.md`, `notes/source-followup-workflows-filetypes.md`.

**Page instructions not followed:** none encountered in this run beyond the SmutBase fetch refusal noted above, which was treated as an unknown outcome and not retried, per the standing instruction.
