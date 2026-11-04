# Adult industry / M-rated / NSFW deep research — Physique Lab
Research only. Web search only, no downloads, no sign-in bypass. Nothing here is claimed as wired up. All notes are in plain technical terms, with no graphic detail. Wiring happens only after the user approves each tool.

## 1. Ratings and store boundaries — what M, AO, and PEGI 18 actually mean

- ESRB M (Mature, 17+): intense violence, blood and gore, sexual content, strong language. Content descriptors include Sexual Content (non-explicit behaviour, possibly partial nudity), Strong Sexual Content (explicit / frequent behaviour, possibly nudity), Nudity (graphic or prolonged), and Partial Nudity (brief / mild).
  - https://www.xbox.com/en-CA/games/gameratings
  - Verdict: USE as the internal label for now — "adult-only, 17+/18+, private" — not as a published rating.
- ESRB AO (Adults Only, 18+): prolonged intense violence and/or graphic sexual content and nudity. AO titles are very rarely sold at major retail, and Microsoft does not support AO titles on Xbox.
  - Verdict: CHECK LATER if publishing is ever considered — pushing to the furthest extreme in a private project is not the same as getting an AO title sold.
- PEGI 18 (Europe): adult classification for gross violence, violence towards defenceless characters, glamorisation of illegal drugs or gambling, and explicit sexual activity. PEGI Sex descriptor: PEGI 12 for innuendo/posturing, PEGI 16 for erotic nudity or intercourse without visible genitals, PEGI 18 for explicit sexual activity.
  - https://pegi.info/what-do-the-labels-mean
  - Verdict: USE as a second reference label — PEGI 18 is the European equivalent of the adult end, not a licence to publish everywhere.
- Steam: adult content must be labelled and age-gated. Since July 2025 Steam also bans content that may violate payment-processor / card-network standards, "in particular, certain kinds of adult only content". Adult-only sexual content builds must be complete and reviewed, cannot be added quietly in a regular update (DLC route instead), and cannot be released in Early Access in the same way. Steam does not currently allow live-generated AI adult sexual content. Real people shown in explicit images are not allowed.
  - https://naughty.games/guides/payment-processors-adult-games
  - https://webcraftingcode.com/news/steam-updates-adult-content-policies-amid-payment-processor-pressure/
  - Verdict: CHECK LATER only — do not plan a Steam release around adult content without re-checking the current policy and payment-processor rules at that time.
- itch.io: adult / NSFW content is allowed if properly tagged, legal, and not in banned categories, but in July 2025 itch.io deindexed NSFW titles from browse/search after payment-processor scrutiny, audited adult content, and later restored free adult games to listings while paid adult games stayed restricted. Community forums may not be used to promote NSFW content.
  - https://unitconversion.io/blog/itch-io-nsfw-policy-explained-what-content-is-allowed-and-whats-not/
  - https://www.neowin.net/news/popular-gaming-storefront-signals-an-end-to-adult-games-due-to-external-pressure/
  - Verdict: CHECK LATER only — same warning as Steam: platform rules changed in 2025 and are driven by payment processors, not just the store.
- Private vs published, plainly: a private, non-commercial, non-published, adult-only project does not need a store rating, a store page, or payment-processor approval. The moment it is published, sold, or promoted, ratings, store rules, payment-processor rules, and local law all apply again, and the furthest-extreme content is the first thing those rules restrict. Keep the private build and any future public build as two separate decisions.
  - Verdict: USE this separation — private now, publish decision later, with a fresh policy check.

Banned almost everywhere, even in fictional work, per the platform summaries above: content involving minors, non-consensual acts, and bestiality, plus content that breaks payment-processor standards. This project already excludes those categories by its adult-only, consenting-adult, fictional-character rules.
  - Verdict: SKIP any tool, pack, or mod that depends on those categories.

## 2. Adult game / modding tools and communities

- SmutBase / SFMLab / Open3DLab network — https://open3dlab.com/about/
  - SmutBase: adult-only, Blender-centric, free downloads, creator-chosen licence per project. SFMLab: Source Filmmaker models, also Blender/FBX/OBJ. Open3DLab: general, non-adult sister site. Founded SFMLab 2014, SmutBase 2016, Open3DLab 2020, over 20,000 files.
  - Verdict: USE FIRST — already the project's #1 source.
- LoversLab — game modding community for Sims 4, Skyrim, Fallout, and similar games, with adult mods, custom content, and animations. Account + 18+ confirmation required to download. Quality varies, game-specific, not Blender-native.
  - Verdict: CHECK LATER only, with strict filters — useful for animation ideas and game-style props, not as a main Blender model source.
- Nexus Mods — large game modding site, adult-tagged content with an adult unlock, free basic account, speed-capped free downloads. Most files are tied to a specific game and need conversion.
  - Verdict: CHECK LATER — props, environments, and animation ideas, not standalone Blender models.
- Koikatsu / Honey Select 2 / ILLGames — Japanese adult character-studio games by Illusion / ILLGames, with deep body/face sliders, character cards (saved character data files), poses, and scene tools, plus BepInEx modding plugins. Newer titles have anti-modding changes and stricter terms, so check the exact title's terms before using any export.
  - https://itch.io/blog/1037649/back-after-a-year-new-tools-new-ideas.amp
  - Verdict: CHECK LATER for slider / pose ideas only — do not build the Unreal/Blender pipeline around a closed game format.
- Ren'Py — free, open-source visual-novel engine, Python-based, widely used for adult visual novels. Easy for story/dialogue, limited for 3D physics.
  - Verdict: SKIP for this 3D physics sandbox — story tool, not a 3D engine.
- Virt-A-Mate (VaM) — adult-only VR/desktop sandbox by MeshedVR, built around joint physics, softbody physics, physics-based hair, cloth simulation, and body-accurate collisions, with a creator tool and a community Hub. Windows PC, high PC requirements, VR or desktop mode, paid, with community plugins (for example a physics stabiliser that scans rigidbodies/joints and fixes jitter, mass, and drag).
  - https://www.deviantart.com/virt-a-mate/about
  - Verdict: USE AS REFERENCE — this is the closest existing adult sandbox to the goal, and the best benchmark for softbody + collision + reaction systems. Do not copy its code or assets; use its technical approach (proxy cages, softbody, collision capsules, reaction states) as the design reference.
- Daz 3D / Genesis 8/9 — free Daz Studio, paid character content, morphs, clothing, props, with a bridge to Blender (Diffeomorphic) and Unreal. Genesis is already the base for several SmutBase models the user likes.
  - https://www.daz3d.com/forums/discussion/comment/7454646/
  - Verdict: CHECK LATER, official listings only — useful for morphs and the Daz-to-Blender bridge, messy for game licensing, skip mirror sites.
- Reallusion Character Creator 4/5 — paid character creator, 172+ facial/body morphs for HD characters, SkinGen skin system, free auto-setup add-ons for Blender and Unreal, FBX/OBJ export, Mixamo / UE / Blender Human Meta Rig profiles.
  - https://www.reallusion.com/character-creator/?utm_source=80lv&utm_medium=media&utm_campaign=202610_cc_home_3dcontestannouncement_80lv&utm_term=
  - Verdict: CHECK LATER — strong for clean, licensed character bases, paid, not a replacement for SmutBase.
- MetaHuman Creator (Epic / Unreal) — free with Unreal/Epic account, high-fidelity faces, RigLogic facial rig, tied to Unreal projects and MetaHuman terms.
  - Verdict: CHECK LATER for Unreal faces — not for SmutBase/Blender character bases.
- GoE Character Creator Base (Superhive / Blender Market) — paid Blender add-on, rigged male + female bases, 140+ blendshapes each including ARKit 52, JSON presets, FBX/GLB export, Blender 3.6/4.2/5.1/5.2, with optional adult-oriented expansion packs for adult-only fictional workflows.
  - https://superhivemarket.com/products/realistic-female-character-creator-base-rigged-140-blendshapes--arkit-52--add-on?search_id=50460320
  - Verdict: CHECK LATER — good ARKit-52 + Blender base, paid, verify its adult-pack terms before use.
- ActionForge — free, browser-based, private (runs locally in the browser), auto-rigging and retargeting for .glb/.fbx, animation layering/masking, live IK, prop attachment, CC0 animation library, export to Unreal/Unity/Godot/Blender.
  - https://gamefromscratch.com/actionforge-super-powered-mixamo-alternative/
  - Verdict: CHECK LATER — promising for retargeting and animation editing, test on one model before adopting.

## 3. Extreme expression / stimulation systems — slider / parameter terms only

- FACS (Ekman & Friesen, 1978, updated 2002): 44 action units, each a single muscle movement, intensity graded A (trace) to E (maximum). Example mappings in the literature: happiness 6+12, sadness 1+4+15, surprise 1+2+5+26. In games, FACS vectors are used as weights for blendshapes.
  - https://en.wikipedia.org/wiki/Facial_Action_Coding_System
  - https://www.emotionintell.com/resources/facial-expressions/facs-explained/
  - Verdict: USE as the naming and intensity dictionary.
- Procedural / real-time response, from game research: build a face rig from FACS units, drive it live from inputs or situations, retarget captured expressions to stylised characters, and push the same system further for exaggerated characters while staying grounded in human movement. Dynamic Time Warping is used to match signals of different lengths/speeds when retargeting.
  - https://open.clemson.edu/all_theses/4649/
  - Verdict: USE as the architecture — input -> parameters -> sliders -> face/body, not pre-baked clips only.
- Stimulation-to-response mapping, in parameter terms (no graphic detail):
  - Input: type (touch, tap, slap/hit, sustained contact, prop contact), placement (body region / bone name), intensity 0.0-1.0, duration, repetition.
  - Processing: smooth intensity (attack / decay / settle), clamp per region, blend with current emotion, scale face strength 0.0-1.0 for normal, 1.0-2.0 for anime-exaggerated, with per-model clipping tests.
  - Output: face sliders (brow, eyes, mouth, jaw, tongue), body reaction (flinch, turn, recoil, jiggle impulse), and haptic pattern (if a device is connected), each with fade-in / hold / fade-out times.
  - Extreme end: the anime extreme expression is a preset combination of those same sliders at maximum / beyond-1.0 values, not a separate system.
  - Verdict: USE this input -> parameter -> output table as the design for the sandbox — it is what makes different placements and intensities give different faces.
- Pain / stress expressions, from medical simulation research: graded expressions from a single intensity value, distributed uniformly across core action units, with OpenFace AU intensity time series driving Blender shape keys. This is the same technique, applied to a different input (force sensor instead of game contact).
  - https://www.researchsquare.com/article/rs-10696643/latest.pdf
  - Verdict: USE as a reference for graded, sensor-driven faces — force/intensity in, AU weights out.

## 4. Tools that push levels — body, skin, softbody, cloth, hair, collision, haptics, VR, phone

- Unreal Chaos Physics — Epic's built-in solver for rigid bodies, destruction, cloth, soft bodies, and fields, replacing PhysX as the default. Cloth uses a low-res simulation mesh driving a high-res render mesh, with max-distance and backstop controls, and capsule collision sets per cloth object.
  - https://www.cgguru.com/unreal-cloth-and-hair-simulation
  - Verdict: USE — already the Unreal standard for this project.
- XPBD (Extended Position-Based Dynamics, Macklin et al., NVIDIA) — stiffness independent of iteration count and time step, with separate volume, stretch, and shear constraints. This is the "squash and keep volume, then come back" behaviour.
  - Verdict: USE as the solver reference for the web lab and for Blender softbody work.
- Blender XPBD cloth / Geometry Nodes simulation — experimental XPBD solver in Blender, with substeps for stability at higher compute cost, and a traditional spring-based Cloth modifier (tension, compression, shear, bending).
  - https://www.marvelousdesigner.com/explore/guide/3d-cloth-simulation-physics-engines-2026
  - Verdict: USE — Blender side of cloth/softbody, test stability per model.
- Marvelous Designer — dedicated pattern-based garment tool: draw 2D panels, sew them, drape them on an avatar, then export. Best for complex garments; for real-time use, bake to Alembic or export a low-res simulation mesh to Chaos Cloth.
  - https://www.marvelousdesigner.com/explore/guide/marvelous-designer-vs-blender-3d-clothing
  - Verdict: CHECK LATER — paid, best for clothing, not for body softbody itself.
- Obi Softbody / Obi Cloth (Unity) — particle-based cloth and softbody, volume constraints, cloth proxies (low-res simulation driving high-res mesh), two-way rigid-body interaction, independent stretch/bend constraints. Unity-only, paid asset.
  - Verdict: SKIP for this Unreal/Blender/web project — reference only, do not switch engines for it.
- Collision / proxy technique, standard across engines: never use the render mesh for collision. Use a low-poly proxy cage for softbody, and sphere/capsule colliders attached to bones for body parts and props. For contact that must not tunnel (fast movement, thin props), use continuous collision detection, lower the physics tick rate gap, or slow depenetration — the same fix used in VaM-style physics stabilisers.
  - Verdict: USE — this is the core safety/quality rule for all contact work, including prop contact.
- bHaptics TactSuit / Tactosy — wearable haptic vest (32-40 motors), sleeves, SDK for Unreal and Unity, web-based Designer for authoring patterns, Developer tool for mapping game events to patterns, plus audio-to-haptics for non-native content.
  - https://developer.bhaptics.com/ (via developer pages in search results)
  - Verdict: CHECK LATER — good for VR/desktop haptics, not needed for phone-first work, hardware cost.
- Buttplug.io / Intiface — open-source haptics protocol and libraries, with Unreal plugins (ButtplugUE, ButtPlugin, Buttplug Unreal with Blueprint/async support), Unity, Godot, and JavaScript clients, all connecting through Intiface Central. A game event can drive a connected device's intensity/pattern, with the user opting in and pairing the device themselves.
  - https://deepwiki.com/buttplugio/awesome-buttplug/4.2-game-engine-integration
  - Verdict: CHECK LATER — the open standard for device haptics, only after the user explicitly approves a device integration, with opt-in pairing and an off switch.
- Lovense Developer API / SDK — Standard API (LAN Game Mode, local HTTP on port 20010, or HTTPS via Lovense domain), Standard JS API for web, Native SDKs for Android/iOS/PC, with preset patterns (pulse, wave, etc.), function/pattern/preset commands, and a developer token for cloud pairing.
  - https://github.com/lovense/lovense-developer/blob/HEAD/docs/docs/faq.md
  - Verdict: CHECK LATER — same rule as Buttplug: opt-in, user-paired, off switch, no cloud control without explicit approval.
- Meta Quest Pro / Meta XR Movement SDK (Unreal) — face tracking, eye tracking, and body tracking into Unreal via OculusXR Face/Eye/Body components, with ~70 facial blendshape weights, plus eye-tracked foveated rendering (Vulkan, Meta XR plugin, UE 5.6 recommended in the docs).
  - https://developers.meta.com/vr/documentation/unreal/unreal-movement-overview/
  - Verdict: CHECK LATER — VR only, not phone-first, but the face/eye blendshape output is the same slider language as ARKit/MediaPipe.
- Meta Haptics SDK (Unreal) — .haptic clips authored in Meta Haptics Studio, played on Quest controllers, with amplitude/frequency/priority tuning.
  - https://developers.meta.com/vr/documentation/unreal/unreal-haptics-sdk
  - Verdict: CHECK LATER — VR controller haptics only.
- Phone performance, standard rules: hero character 50k triangles or less for phone (some guides say 5k-20k for props, up to 50k for heroes), 1K textures (512-1K for small parts), texture atlasing to cut draw calls, ASTC/ETC2 compression on mobile, LODs (decimate to 50%/25%/10% in Blender or auto-generate in Unreal), primitive colliders only, bone limit ~75 on mobile, vertex influences 2 by default.
  - https://moldstud.com/articles/p-ultimate-guide-to-unreal-engine-for-mobile-development
  - https://docs.unrealengine.com/udk/Three/DesigningForMobile.html
  - Verdict: USE — these limits are what make a heavy model (for example a 1.1M-triangle wolf) usable on a phone at all, via a lighter version.

## 5. Safety / consent / privacy boundaries — keep these in the project

- Adult-only: all characters are adults, no exceptions, no owner override. This matches Western Heart's existing likeness policy (adult gate, consent gate, no famous faces gate).
  - Verdict: USE — hard gate, not a setting.
- Own-face-only: likeness transfer is for the user's own face only, with explicit consent. No famous faces, no other real person's photo without that person's consent, no real-person explicit images (also a Steam rule).
  - Verdict: USE — hard gate.
- Private use only: model files, downloaded videos, cookies, and keys never go into a public repo. Keep adult content in local / private storage, not in a public GitHub repo, not in a public build, not in a shared link.
  - Verdict: USE — add a .gitignore before any model work lands in a repo, and keep the adult build out of public deploys.
- Age gate and labelling: any future public or shared build needs an 18+ gate, adult-content flags, and correct tagging (itch.io and Steam both require this, and itch.io forums may not be used to promote NSFW content).
  - Verdict: USE for any shared build — private build does not need a store page, but it still needs an adult-only gate if anyone else ever sees it.
- Device haptics: opt-in only, user pairs their own device, clear on/off, intensity cap, and no cloud control without explicit approval. Never drive a device from a remote server by default.
  - Verdict: USE — opt-in, local, capped.
- Data minimisation: face photos and videos are the user's own, processed locally where possible (MediaPipe on-device, Blender locally), not uploaded to a third-party face service by default. If a cloud face service is ever used, it needs explicit approval and a data-deletion note.
  - Verdict: USE — local-first for face work.
- Payment / store risk: if the project is ever sold, payment processors (Visa, Mastercard, Stripe, PayPal) are the real gate, not just the store. Their rules changed in 2025 and removed adult titles from Steam and itch.io browse. Do not build a business plan around selling the furthest-extreme content without a fresh legal/policy check.
  - Verdict: CHECK LATER — private now, commercial decision later, with a fresh check.

## Short verdict summary

- Use first: SmutBase (#1), ESRB M / PEGI 18 as internal labels, FACS + ARKit 52 as the face language, XPBD + Chaos + Blender cloth as solvers, proxy-cage + capsule collision as the contact rule, phone LOD/1K-texture limits, adult-only / own-face-only / private-only gates.
- Check later: Steam / itch.io publishing, LoversLab, Nexus, Daz official, Character Creator, MetaHuman, GoE base, ActionForge, Marvelous Designer, bHaptics, Buttplug.io, Lovense, Meta Quest face/eye tracking, Meta Haptics.
- Skip: Ren'Py for 3D physics, Obi (Unity-only) for this Unreal project, any tool/pack depending on banned categories, any face service using someone else's photo without consent, any public-repo or public-deploy route for adult model files, any scraping or login-bypass route.

No files were downloaded, no accounts were created, and no adult content was described in graphic detail in this research — only ratings, tools, formats, licences, parameters, and access rules.
