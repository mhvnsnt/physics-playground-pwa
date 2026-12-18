/* generated from content/models.json — do not hand-edit. */
window.MODELS_DATA = [
  {
    "name": "Scarlett",
    "kind": "glb",
    "base": "examples/scarlett/",
    "file": "Scarlett.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (Samzan via SmutBase)",
    "profile": "scarlett",
    "notes": "Rigged character, 251-bone deform-only rig (fixed 2026-11-03 from scarlett_base.blend: the shipped 1111-bone control rig stripped to DEF + weight-bearing bones), 145K tris, 17 morphs, 16 embedded textures. Physics profile: content/profiles/scarlett.json. Practice body for jiggle/binding drills."
  },
  {
    "name": "Madelyn",
    "kind": "glb",
    "base": "examples/madelyn/",
    "file": "Madelyn.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (Madelyn/Weak2femboys via SmutBase)",
    "notes": "Restored 2026-11-03: re-exported from her recovered original blend with a deform-only skeleton (170 joints, was the 522-bone control rig) and her morphs restored (153: 92 body + 61 face; the shipped GLB had 0). Textures embedded (16 unique), meshopt-compressed to 3.8 MB, Khronos validator 0 errors.",
    "profile": "madelyn"
  },
  {
    "name": "Pond",
    "kind": "glb",
    "base": "examples/pond/",
    "file": "Pond.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/tsuyu-asui) — see western-heart intake records",
    "profile": "pond",
    "tekkenBase": "Raven",
    "notes": "Western Heart fighter Pond (source model: Tsuyu Asui). 224-bone original rig, boots-corrected 2026-11-04 from the original intake blend (boots on, wedge gone, PondStep action), 10 embedded images, 8 meshes. Note: game-side rig mapping must use the 224-bone original rig, not the old 52-bone mapping. Physics profile: content/profiles/pond.json (re-check against new rig) — refresh pending."
  },
  {
    "name": "Ryusan",
    "kind": "glb",
    "base": "examples/ryusan/",
    "file": "Ryusan.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/mina-ashido) — see western-heart intake records",
    "profile": "ryusan",
    "tekkenBase": "Lucky Chloe",
    "notes": "Western Heart fighter Ryusan (source model: Mina Ashido). 73-bone re-rig with breast bones (chest jiggle chain live), ~73K tris, embedded clip CMU135_04_boxing. DEFECT FLAG: 0 embedded textures in current game-loaded file — WH fix lane is baking intake textures; refresh pending. Moves: content/movesets/ryusan.json (real WH data, Lucky Chloe/T7)."
  },
  {
    "name": "Tobi",
    "kind": "glb",
    "base": "examples/tobi/",
    "file": "Tobi.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/miruko) — see western-heart intake records",
    "profile": "tobi",
    "tekkenBase": "Hwoarang",
    "notes": "Western Heart fighter Tobi (source model: Miruko). 73-bone re-rig with breast bones (chest jiggle chain live), 6 embedded textures, ~89K tris, embedded clip CMU135_04_boxing. Moves: content/movesets/tobi.json (real WH data, Hwoarang/T3, 698 moves). Pre-fix import: seam-split verts flagged by WH audit — refresh pending."
  },
  {
    "name": "Menajerii",
    "kind": "glb",
    "base": "examples/menajerii/",
    "file": "Menajerii.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/vixen) — see western-heart intake records",
    "profile": "menajerii",
    "tekkenBase": "Roger Jr.",
    "notes": "Western Heart fighter Menajerii (source model: Vixen). 52-bone rig, 28 meshes, ~403K tris. DEFECT FLAG: 0 embedded textures in current game-loaded file (owner-flagged 2026-10-23: Vixen missing textures fully) — WH fix lane is baking intake textures; refresh pending. Moves: content/movesets/menajerii.json (real WH data, Roger Jr./TTT2)."
  },
  {
    "name": "Megami",
    "kind": "glb",
    "base": "examples/megami/",
    "file": "Megami.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/parvati) — see western-heart intake records",
    "profile": "megami",
    "tekkenBase": "Jun Kazama",
    "notes": "Western Heart fighter Megami (source model: Parvati). Served build: 52-bone rig, 65 embedded textures, ~311K tris. Meshopt-packed 30.9MB -> 19.5MB (textures/skin preserved, verified parse). SOURCE (release megami-source-parvati-20261116, 2026-11-16): Parvati(Commission).blend 595,860,144 B sha cfc9864a15b03989b9dcb559e5fffc02bde8075f26472eeb4308500f01a8612a — armature Parvati 469 bones, 474 morphs (475 key blocks incl. base Basic on mesh geometry-5), 55 meshes, 123 packed textures, 0 actions; clothing textures ARE in the source (packed XF/YF02/Tracy/Kayla/GoldenPalace sets) — the old 'incomplete' flag described the stripped conversion, closed 2026-11-16. Full census: docs/build-a-bitch/models/megami/CENSUS.json. Moves: content/movesets/megami.json (real WH data, Jun Kazama/TTT2)."
  },
  {
    "name": "Chatur",
    "kind": "glb",
    "base": "examples/chatur/",
    "file": "Chatur.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/rahkasa) — see western-heart intake records",
    "profile": "chatur",
    "tekkenBase": "True Ogre",
    "notes": "Western Heart fighter Chatur (source model: Rahkasa, the Oversoul spirit body). 52-bone rig, 5 embedded textures, ~59K tris, heavy-mass physics profile. Moves: content/movesets/chatur.json (real WH data, True Ogre/T3). WH audit verdict on this rig: OK."
  },
  {
    "name": "Lae'zel",
    "kind": "glb",
    "base": "examples/laezel/",
    "file": "laezel_real.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (MuscleWomanEnjoyer via SmutBase, page-confirmed 2026-11-02)",
    "profile": "laezel",
    "notes": "On-disk collection, private. Phone GLB laezel_real.glb (4756452 bytes) generated locally in Blender 5.2, served in the repo. Rig: BG3 Female 417 bones. Polys: 25367. Moving: REAL embedded clip, frames 1-501 in blend, demo excerpt 1-150, clay/procedural only (101/119 textures missing, real textures blocked). Served lab: Lab tab > Lae'zel Biomechanics (pulse, breath, fluids, 9 own-build organ proxies cutaway OFF by default, poke draft). Physics: LIVE DEFAULT profile (content/profiles/laezel.json, applied 2026-11-03 per Jay's 'get it all done' order; revert: set profile back to null and restore DRAFT status)."
  },
  {
    "name": "Jessy 2.0",
    "kind": "glb",
    "base": "examples/jessy/",
    "file": "jessy_phone.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB jessy_phone.glb (15701368 bytes) generated locally in Blender 5.2, served in the repo. Rig: Rigify metarig 104 + rig 525 bones. Polys: 18658. Moving: NOT DONE — 7 actions, all 0 frames. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Yeah!-Chan (gal)",
    "kind": "glb",
    "base": "examples/yeahgal/",
    "file": "yeahgal_phone.glb",
    "source": "local",
    "license": "CC0 as reported in Batch E",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB yeahgal_phone.glb (4818840 bytes) generated locally in Blender 5.2, served in the repo. Rig: Yeah-Chan 74 bones. Polys: 13951. Moving: 12-frame action only (AnonRigAction 0-12) — NOT a full clip. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Spooki",
    "kind": "glb",
    "base": "examples/spooki/",
    "file": "spooki_phone.glb",
    "source": "local",
    "license": "As reported — Bulma retry job, private use only",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB spooki_phone.glb (2706916 bytes) generated locally in Blender 5.2, served in the repo. Rig: Armature 284 bones (measured in /tmp extract, Blender 5.2). Polys: 29081. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Halloween toys (HTST)",
    "kind": "glb",
    "base": "examples/props/",
    "file": "htst_variant2_phone.glb",
    "source": "local",
    "license": "As reported in Batch E",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB htst_variant2_phone.glb (14503888 bytes) generated locally in Blender 5.2, served in the repo. Rig: Armature 9 + ball_gag 53 + condom armatures 2+7. Polys: 38146. Moving: NOT DONE — 0-frame action only. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Overwatch themed plugs (OWTBP)",
    "kind": "glb",
    "base": "examples/props/",
    "file": "owtbp_phone.glb",
    "source": "local",
    "license": "As reported in Batch E",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB owtbp_phone.glb (3364816 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature. Polys: 23087. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Speculum",
    "kind": "glb",
    "base": "examples/props/",
    "file": "speculum_phone.glb",
    "source": "local",
    "license": "CC BY-NC 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB speculum_phone.glb (208928 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature. Polys: 4043. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Fusta",
    "kind": "glb",
    "base": "examples/props/",
    "file": "fusta_phone.glb",
    "source": "local",
    "license": "CC0 1.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB fusta_phone.glb (215720 bytes) generated locally in Blender 5.2, served in the repo. Rig: Armature.006 3 bones. Polys: 3106. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "CandyShop candycorn",
    "kind": "glb",
    "base": "examples/props/",
    "file": "candycorn_phone.glb",
    "source": "local",
    "license": "CC BY-NC-SA 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB candycorn_phone.glb (6560 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature. Polys: 86. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "Cum Geometry v3",
    "kind": "glb",
    "base": "examples/props/",
    "file": "cum_geometry_phone.glb",
    "source": "local",
    "license": "CC BY 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB cum_geometry_phone.glb (95532 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature — Geometry Nodes asset. Polys: 48. Moving: NOT DONE. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
  },
  {
    "name": "UAL Mannequin (Quaternius)",
    "kind": "glb",
    "base": "content/animations/",
    "file": "ual_standard.glb",
    "source": "Quaternius Universal Animation Library (Standard)",
    "license": "CC0 1.0",
    "notes": "Animation clip library character: 46 clips (walk, dance, punch, swim, sit, spells) on a Rigify DEF- rig — see content/animations/ual-clips.json. Retarget source for tools/blender5/autorig; also the auto-rig pipeline's proof asset."
  },
  {
    "name": "KayKit Knight",
    "kind": "glb",
    "base": "content/animations/",
    "file": "kaykit_knight.glb",
    "source": "KayKit Character Pack: Adventurers 1.0 (official GitHub mirror KayKit-Game-Assets)",
    "license": "CC0 1.0",
    "notes": "Rigged character with 76 embedded animation clips (melee, ranged, movement, emotes) on the KayKit rig, 41 joints — see content/animations/kaykit-clips.json."
  },
  {
    "name": "Business Man (Quaternius)",
    "kind": "glb",
    "base": "content/animations/",
    "file": "business_man.glb",
    "source": "Quaternius Ultimate Modular Men Pack, via Poly Pizza (poly.pizza/m/JFrLIKqvCH)",
    "license": "CC0 1.0",
    "notes": "Modular character: 4 skinned meshes on the shared Quaternius rig, 24 clips (idle/gun/sword/melee/movement) — see content/animations/businessman-clips.json."
  },
  {
    "base": "examples/essi/",
    "file": "Essi.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (BigGreen (World of Vaira) via SmutBase)",
    "name": "Essi",
    "notes": "Bottom-heavy elf (World of Vaira). 542-bone dual rig, 271 shape keys in source, ~157K tris. Intake test brief: hip/thigh spring fit at high soft-tissue mass, jester outfit cloth chains. Physics profile: content/profiles/essi.json.",
    "profile": "essi",
    "source": "local"
  },
  {
    "base": "examples/poppy/",
    "file": "Poppy.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (BigGreen via SmutBase)",
    "name": "Poppy",
    "notes": "FAN MODEL — League of Legends yordle character (BigGreen); NOT a World of Vaira original. Light/petite contrast case vs Essi: low-mass spring profile. 465-bone rig, 308 shape keys in source, ~134K tris. Physics profile: content/profiles/poppy.json.",
    "profile": "poppy",
    "source": "local"
  },
  {
    "base": "examples/qhala/",
    "file": "Qhala.glb",
    "kind": "glb",
    "license": "CC BY-NC-SA 4.0 (OC by ratherdevious; geometry by petruz; Blender upgrade by AnnoAD; original rig by Sir Gynn — via SmutBase)",
    "name": "Qhala",
    "notes": "Serpentine cobra-girl: non-humanoid ragdoll + long-chain spring case. Source rig 2,237 bones (control+deform) — GLB ships the deform rig only. 136 shape keys (thicc, belly size, waist slim), ~58K tris. Physics profile: content/profiles/qhala.json.",
    "profile": "qhala",
    "source": "local"
  },
  {
    "base": "examples/orn/",
    "file": "Orn.glb",
    "kind": "glb",
    "license": "Beerware License (BigGreen (World of Vaira) via SmutBase)",
    "name": "O'rn",
    "notes": "Largest/heaviest build of the intake ten: high-mass ragdoll, collision impulse + joint-limit stress case. 482 bones (460 body + 22 cape), 78 shape keys in source, ~43K tris. Physics profile: content/profiles/orn.json.",
    "profile": "orn",
    "source": "local"
  },
  {
    "base": "examples/mrsmith/",
    "file": "MrSmith.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (Schlong Whisperer via SmutBase)",
    "name": "MrSmith",
    "notes": "Slim/lean older male. 677 bones (609 deform + 68 metarig), 142 DAZ-style corrective morphs, ~563K tris; source textures fully external, packed at conversion. Physics profile: content/profiles/mrsmith.json.",
    "profile": "mrsmith",
    "source": "local"
  },
  {
    "base": "examples/kirillvolkov/",
    "file": "KirillVolkov.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (ArtherArts3D via SmutBase)",
    "name": "KirillVolkov",
    "notes": "Muscular male. 742-bone single rig, 10 shape keys, ~285K tris. Physics profile: content/profiles/kirillvolkov.json.",
    "profile": "kirillvolkov",
    "source": "local"
  },
  {
    "base": "examples/baigo/",
    "file": "Baigo.glb",
    "kind": "glb",
    "license": "CC BY 4.0 (Baigo via SmutBase)",
    "name": "Baigo",
    "notes": "Large/stocky male. 651-bone rig, 18 shape keys, ~451K tris. Physics profile: content/profiles/baigo.json.",
    "profile": "baigo",
    "source": "local"
  },
  {
    "base": "examples/lestya/",
    "file": "Lestya.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (pchelkashART; character: boogieman931 — via SmutBase)",
    "name": "Lestya",
    "notes": "Tall/athletic female (206 cm). 779-bone rig, 3 shape keys, ~65K tris; only model of the ten with real multi-frame actions in source (kept in the GLB). Physics profile: content/profiles/lestya.json.",
    "profile": "lestya",
    "source": "local"
  },
  {
    "base": "examples/biofemale/",
    "file": "BioFemale.glb",
    "kind": "glb",
    "license": "CC BY 4.0 (SultryRenders via SmutBase)",
    "name": "BioFemale",
    "notes": "SultryRenders Halloween Bio Female — heavy/curvy female, undead/monster design. Genesis 8 Female + Rigify (869 bones), 423 DAZ HD morphs, ~41K tris; source textures fully external, packed at conversion. Physics profile: content/profiles/biofemale.json.",
    "profile": "biofemale",
    "source": "local"
  },
  {
    "base": "examples/succubus/",
    "file": "Succubus.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (3dnsfwartist via SmutBase)",
    "name": "Succubus",
    "notes": "Monster/demon female, color-changeable. 586 bones (557 body + 17 tail + 12 wings), 331 shape keys, ~206K tris, 94 source images. Physics profile: content/profiles/succubus.json.",
    "profile": "succubus",
    "source": "local"
  },
  {
    "base": "examples/piranha-plant/",
    "file": "PiranhaPlant.glb",
    "kind": "glb",
    "license": "CC BY-SA 4.0 — model by dododragon56 (SmutBase project ced0a6f6-033c-4783-8dcb-565cd74c2fcd); owner hand-pick 2026-11-02. Credit: @dododragon56 per the in-file README.",
    "name": "Piranha Plant",
    "notes": "Humanoid Piranha Plant girl (Mario fan character) by dododragon56. Auto-Rig Pro rig pruned to a 117-bone deform skeleton and renamed to the PWA humanoid map (22/22 canonical core bones matched; fingers: thumb + middle only — the source rig has 2-finger cartoon hands). 11 of the 22 packed source textures embedded (the other 11 belong to the alternate outfits/accessories not shipped). 20 of the ~40 source shape keys kept (Body 16 + Head/Panties/Top; the rest lived on dropped accessory meshes). Head petals are real deform bones (spring on the profile's hair chain). Animations baked in: FlipMocap (retarget of the owner's flip-video mocap, ~/workspace/mocap-flip/flip.bvh; world-delta retarget verified <=0.1 deg per-bone against the source) + UAL_Idle / UAL_Walk (Quaternius Universal Animation Library, CC0, retargeted). Executor fixes during treatment (documented in treat.py + treat report): pruned-bone vertex weights consolidated onto kept bones, hierarchy rebuilt semantically, shoe weights moved from toe bones to feet. Source extras NOT in this GLB (kept in the intake .blend): alternate outfits (bunny suit, latex set, slingkini, sporty alt pieces), piercings and adult accessory meshes, the second teeth version, Warp Pipe prop, and the Blender-only control panel / widget shapes.",
    "profile": "piranha-plant",
    "source": "local"
  },
  {
    "name": "GoldenThumbs",
    "kind": "glb",
    "base": "examples/goldenthumbs/",
    "file": "goldenthumbs_phone_clip.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone clip landed 2026-11-03 (876,948 B, verified live). 2 meshes (CharacterMesh 1,306 verts), 706-joint rig, AUTHORED_step_sway_loop frames 1-85, 0 images/textures in this clip — base mesh only, textures not in this file."
  },
  {
    "name": "Studio Female",
    "kind": "glb",
    "base": "examples/studio-female/",
    "file": "studio_female_clip.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone clip landed 2026-11-03 (3,531,488 B, verified live). 3 meshes (GEO-body_female_realistic 42,340 verts + eyes), 706-joint rig, AUTHORED_step_sway_loop frames 1-85, 0 images/textures in this clip."
  },
  {
    "name": "Build-A-Bod Female",
    "kind": "glb",
    "base": "examples/buildabod/",
    "file": "buildabod_phone_clip.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone clip landed 2026-11-03 (1,682,040 B, verified live). 1 mesh (G3F 23,890 verts), 174-joint armature, AUTHORED_step_sway_loop frames 1-85, 0 materials/images in this clip."
  },
  {
    "name": "Wolf womens",
    "kind": "glb",
    "base": "examples/wolf-womens/",
    "file": "wolf_womens_phone.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (3,342,616 B, verified live). 24 meshes, 8 images, AUTHORED_idle_60 header, 0 skins / 33 nodes / 1 channel in this file — NOT counted as a skinned clip; a skinned clip for the women's version is still owed."
  },
  {
    "name": "Wolf werewolf",
    "kind": "glb",
    "base": "examples/wolf-werewolf/",
    "file": "wolf_werewolf_phone.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (6,650,388 B, verified live). 1 mesh, 8 images, 1 skin, AUTHORED_idle_60."
  },
  {
    "name": "Yeah boy",
    "kind": "glb",
    "base": "examples/yeahboy/",
    "file": "yeahboy_phone.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (5,439,332 B, verified live). Existing male — keep only, do not add more males. 31 meshes, 0 images, 1 anim in this file."
  },
  {
    "name": "Town square lot",
    "kind": "glb",
    "base": "examples/environments/",
    "file": "town-square-lot.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Environment landed 2026-11-03 (83,720 B, verified live). 23 meshes, 0 images, 0 anims. Town square lot from menus v4 work — an environment, not a character."
  },
  {
    "name": "AnalHook",
    "kind": "glb",
    "base": "examples/props/",
    "file": "AnalHook_phone.glb",
    "source": "local",
    "license": "CC BY-SA 4.0 as reported (crute via Toybox)",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (47,460 B, verified live, commit 463e02c7). 1 mesh, 1 material, 0 images, 1 anim, 1 skin. Source AnalHook_V1.0.0.blend, Hook + armature only, widgets removed."
  },
  {
    "name": "Adri",
    "kind": "glb",
    "base": "examples/adri/",
    "file": "Adri.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Served build (16,141,532 B, measured 2026-11-26): 1 mesh (Adri Mesh, 18 prims), 1 skin (Adri Rig, 727 bones), 556 named morphs (557 key blocks incl. Basis; 10,008 morph targets = 556 x 18 prims), 19 images (1024px webp q85), 15 materials, real clips AdriIdle + AdriWalk (UAL retargets onto her own rig; AdriIdle 42 moving nodes incl. arm chain, AdriWalk 61 — tools/audit_glb_anim_variance.py) + AUTHORED_idle_60. Meshopt-packed 398.9MB -> 16.1MB (dedup + resize 1024 + webp q85 + meshopt; morphs/skin/clips verified by independent parse + Khronos validator 0 errors). SOURCE (release adri-source-20261126, 2026-11-26): adri_bare.blend 355,690,613 B sha b84e5690431723b6fc1825171e21236c54d919143ad8542b795d2b069da24ebc — armature Adri Rig 727 bones, 556 named shape keys on Adri Mesh (1,458 across 6 meshes incl. Bottom/Dress/Eyelashes/Necklace/Pastie, preserved in the source release; served build is Adri-Mesh-only per shipped composition), 106 images (104 packed + 2 external), 0 actions (the 3 served clips live only in the served GLB and were merged back by name). Texture fix: 4 materials rewired in-memory to the source's own node-graph images to reproduce the shipped mapping (Face/Ears base = Adria Head rgb fixed2; GP_Torso/Back base = GoldenPalace_Translucency, normal = GoldenPalace_Specularity). Favourite. (Supersedes the retired 85,331,312 B phone master note.)"
  },
  {
    "name": "Kiriko",
    "kind": "glb",
    "base": "examples/kiriko/",
    "file": "Kiriko.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Served build (5,286,424 B, measured in-repo 2026-11-09): 4 meshes, 14 images, 2 real clips (KirikoIdle 2.5 s + KirikoWalk 1.33 s, UAL retargets onto her own rig, meshopt — same treatment as Adri). Favorite, original (SultryRenders). (Supersedes the 27,063,092 B phone-file note, which predates the clip retarget.)"
  },
  {
    "name": "Kiriko full",
    "kind": "glb",
    "base": "examples/kiriko/",
    "file": "Kiriko_full.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "RECORD CORRECTION 2026-11-09: the file at this entry's path is byte-identical to Kiriko.glb (5,286,424 B, same git blob) — the 'full textured alternate' (39,333,284 B) was never what the repo holds at this path, and no distinct full-textured file was found in the repo or the live deploy. The entry now serves the same Kiriko model as the Kiriko entry rather than an HTML fallback; the distinct full-textured build remains an open gap until its real file is recovered. (Carries the same KirikoIdle/KirikoWalk clips as the file it duplicates.)"
  },
  {
    "name": "Qhala complete",
    "kind": "glb",
    "base": "examples/qhala/",
    "file": "Qhala_complete.glb",
    "source": "local",
    "license": "CC BY-NC-SA 4.0 (OC by ratherdevious; geometry by petruz; Blender upgrade by AnnoAD; original rig by Sir Gynn — via SmutBase)",
    "profile": null,
    "notes": "Served build (3,393,316 B, 2026-11-09): texture-reduced Pages-fit export of the 30,880,812 B phone file (textures to 1024px WebP + meshopt; geometry, rig, morphs and all 3 anims preserved; one unreferenced skin dropped by dedup, disclosed). 8 meshes, 9 images, 3 anims, 143 morph targets. Complete version; distinct file from examples/qhala/Qhala.glb. Favorite."
  },
  {
    "name": "Daldri",
    "kind": "glb",
    "base": "examples/daldri/",
    "file": "Daldri.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0",
    "profile": null,
    "notes": "Served build (3,863,112 B, 2026-11-09): texture-reduced Pages-fit export of the 31,740,268 B phone file (textures to 1024px WebP + meshopt; geometry, rig and all 117 morph targets preserved). 31 meshes, 13 images, 0 anims — no real clip yet, viewer shows the named-gap state. Favorite."
  },
  {
    "name": "Astra",
    "kind": "glb",
    "base": "examples/astra/",
    "file": "Astra.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Served build (7,319,652 B, 2026-11-09): texture-reduced Pages-fit export of the 29,632,116 B phone file (textures to 1024px WebP + meshopt; geometry, rig, all 4 anims and all 1,449 morph targets preserved). 21 meshes, 0 images (untextured model), 4 anims."
  },
  {
    "name": "Rahkasa",
    "kind": "glb",
    "base": "examples/rahkasa/",
    "file": "Rahkasa.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Served build (3,371,816 B, 2026-11-09): texture-reduced Pages-fit export of the 51,012,464 B phone file (textures to 1024px WebP + meshopt; geometry and rig preserved). 2 meshes, 6 images, 0 anims — no real clip yet, viewer shows the named-gap state."
  },
  {
    "name": "Milking machine v1.03",
    "kind": "glb",
    "base": "examples/props/",
    "file": "milking_machine_v1.03.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Served build (1,981,628 B, 2026-11-09): texture-reduced Pages-fit export of the 26,242,976 B phone file (textures to 1024px WebP + meshopt; geometry preserved; one duplicate texture deduped, disclosed). 26 meshes, 6 images, 0 anims. A prop, not a character."
  },
  {
    "name": "Conduit",
    "kind": "glb",
    "base": "examples/conduit/",
    "file": "Conduit.glb",
    "source": "local",
    "license": "CC BY 4.0 (lacoux3d)",
    "profile": null,
    "notes": "Served build (6,180,488 B, 2026-11-09): texture-reduced Pages-fit export of the 44,804,972 B phone file (textures to 1024px WebP + meshopt; geometry and rig preserved). 10 meshes, 44 images, 0 anims — no real clip yet, viewer shows the named-gap state. WORKING version: source shape keys not baked; finished 100% version still owed. Favorite."
  },
  {
    "name": "Melanie Hazelton",
    "kind": "glb",
    "base": "examples/melanie/",
    "file": "Melanie.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0",
    "profile": null,
    "notes": "Served build (19,897,096 B, rebuilt 2026-11-10): REBUILD with the audit-fixed lossless pipeline — the 2026-11-09 reduction had deleted her in-use Fabric_Emissive texture in prune and destroyed her alpha-cutout maps (pink hair and glasses rendered as black smears); the identity audit caught it by pair render. This build carries all 64 source images including Fabric_Emissive, with lossless texture handling and no prune. Pair-verified against the original: hair, glasses, outfit and her animation clip match the source. Intake source unchanged."
  },
  {
    "name": "Kasumi",
    "kind": "glb",
    "base": "examples/kasumi/",
    "file": "Kasumi.glb",
    "source": "local",
    "license": "CC BY-NC 4.0",
    "profile": null,
    "notes": "Served build (19,534,936 B, rebuilt 2026-11-10): REBUILD with the audit-fixed lossless pipeline — the 2026-11-09 reduction had shredded her textures (lossy resize + WebP) and the identity audit caught it by pair render. This build reduces the same 45,008,308 B source export with dedup/weld + meshopt and LOSSLESS texture handling (PNG resize, then lossless WebP); no in-use texture is pruned. Pair-verified against the original: textures, geometry, rig and morphs match the source. Intake source unchanged."
  },
  {
    "name": "Chun-li Summer",
    "kind": "glb",
    "base": "examples/chunli-summer/",
    "file": "ChunliSummer.glb",
    "source": "local",
    "license": "CC BY 4.0 (lacoux3d)",
    "profile": null,
    "notes": "Phone file landed 2026-11-04 (18,728,556 B). 13 meshes, 26 images, 0 anims. WORKING version: recovery-job export, morphs not baked; finished 100% version still owed. Summer version only, never Thick. Favorite."
  },
  {
    "name": "Vielra",
    "kind": "glb",
    "base": "examples/vielra/",
    "file": "Vielra.glb",
    "source": "local",
    "license": "CC0 1.0 (BBiyagi via SmutBase)",
    "profile": null,
    "notes": "Served build (20,993,740 B, 2026-11-10): TEXTURE RELINK LANDED — re-exported in-repo from the batch-3 intake .blend with Blender 5.2.4 from the author's full source package (all 36 externally linked texture files recovered and resolving), morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. Replaces the 2026-11-10 untextured build (5,032,260 B) whose textures were external links. 8 meshes, 1 skin, 1,965 morph targets, 0 anims — no real clip yet, viewer shows the named-gap state. Authoring set-dressing (backdrop plane + volumetrics cube) removed at export, disclosed. Intake source: GitHub release model-intake-20261108; texture package recovered from the author's distribution."
  },
  {
    "name": "Mae Okyra",
    "kind": "glb",
    "base": "examples/maeokyra/",
    "file": "MaeOkyra.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (baloonyboi via SmutBase)",
    "profile": null,
    "notes": "Served build (6,563,484 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Mae Okyra OC) — Blender 4.2.3 export with morphs preserved (export_apply=False), then the standard texture-reduce + meshopt pipeline. 26 meshes, 2 skins used, 8 images, 969 morph targets, 0 anims — no real clip yet, viewer shows the named-gap state. Source wart: 2 orphan shape keys (KEKey.006/.007, invalid 'from' pointers) are deleted by Blender on load — a source-file defect, disclosed. Intake source: GitHub release model-intake-20261108."
  },
  {
    "name": "Da'ree",
    "kind": "glb",
    "base": "examples/daree/",
    "file": "Daree.glb",
    "source": "local",
    "license": "CC BY-SA 4.0 (Samzan via SmutBase)",
    "profile": null,
    "notes": "Served build (14,466,516 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Da'ree) — Blender 4.2.3 export with morphs preserved (export_apply=False), then the standard texture-reduce + meshopt pipeline. 53 meshes, 1 skin, 28 images, 108 morph targets, 1 anim (rigAction, 4,201 channels). Only the rigAction of the source's 4 actions is the armature's active action and exported; ChockerAction, GoddessDressAction and SpeedoPose are pose actions on other objects, not exported — disclosed. Intake source: GitHub release model-intake-20261108."
  },
  {
    "name": "Reptilian/Alien woman",
    "kind": "glb",
    "base": "examples/reptilianalienwoman/",
    "file": "ReptilianAlienWoman.glb",
    "source": "local",
    "license": "CC BY-SA 4.0 (Trumbonsukk via SmutBase)",
    "profile": null,
    "notes": "Served build (3,125,400 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Reptilian/Alien woman) with Blender 5.2.4 (the source is a Blender 5.x file; 4.2.3 cannot open it), morphs preserved (export_apply=False); under the 25 MiB Pages cap, served unreduced. 3 meshes, 1 skin (706-joint Rigify rig), 0 morph targets, 0 anims — no clip in the source, viewer shows the named-gap state. Texture disclosure: 2 of the source's 7 packed textures converted (skin base colour + a rock diffuse); the Lizard Skin material's metallic/roughness/height maps did not survive the exporter's material conversion (factor-only in the GLB), and one unused temp image was placeholdered. ~220 Rigify WGT widget meshes excluded at export (rig UI, not character geometry). Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  },
  {
    "name": "Grussy",
    "kind": "glb",
    "base": "examples/grussy/",
    "file": "Grussy.glb",
    "source": "local",
    "license": "CC BY 4.0 (justyschultzy via SmutBase)",
    "profile": null,
    "notes": "Served build (3,505,608 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Grussy) with Blender 5.2.4, morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. 27 meshes, 2 skins (536-bone exo rig + 502-bone body rig), 9 images, 4 morph targets, 1 anim (MouthAction — a static single-channel pose action from the source; the source's Eye/Mouth pose actions are single-frame, no real motion clip exists, disclosed). 195 Rigify control-widget (cs_*) meshes excluded at export. Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  },
  {
    "name": "Desert Gobbo",
    "kind": "glb",
    "base": "examples/desertgobbo/",
    "file": "DesertGobbo.glb",
    "source": "local",
    "license": "CC BY-NC-SA 4.0 (PalewdasArts via SmutBase)",
    "profile": null,
    "notes": "Served build (4,458,544 B, 2026-11-10): converted in-repo from the batch-3 intake package .blend (Desert Gobbo) with Blender 5.2.4, morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. 21 meshes, 1 skin (1,061-bone rig; the source's 5-bone camera dolly rig carries no skin and drives the Dolly_360° animation), 2 morph targets, 2 anims (Desert_Gob_Pose — the source's single-frame pose exported as a static clip; Dolly_360° camera move). The source's Desert_Gob_Keying action did not export — disclosed. The author's licence-notice text billboard in the scene was excluded at export (scene dressing, not the character). 7 library textures referenced by the source (HDRI, ambientCG PBRs, one art image) are not in the held package and were placeholdered where used by prop materials. Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  },
  {
    "name": "Lizzy",
    "kind": "glb",
    "base": "examples/lizzy/",
    "file": "Lizzy.glb",
    "source": "local",
    "license": "CC0 1.0 (TealGerudo via SmutBase)",
    "profile": null,
    "notes": "Served build (3,806,016 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Lizzy) with Blender 5.2.4, morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. 12 meshes, 1 skin (686-bone rig), 18 images, 63 morph targets, 0 anims — no clip in the source, viewer shows the named-gap state. The exporter's material conversion wired her shader-mask textures as base colour (black skin and hair, blank eyes in the first export); the shipped build's skin, hair, coat, eyes, teeth, gums, tongue and pants materials are rebuilt from Cycles bakes of the author's own evaluated diffuse, taken in-session from the untouched source scene. Eye disclosure: her iris texture is in the file and pixel-verified identical to the bake, but in the source her eyeballs are aimed by Damped Track constraints on target empties; glTF carries no constraints, so in bind pose the backs of the eyeballs show — the eyes read correctly once the eye bones are aimed at runtime. 187 Rigify WGT widget meshes excluded at export. Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  },
  {
    "name": "Hara",
    "kind": "glb",
    "base": "examples/hara/",
    "file": "Hara.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (GREENGRASS via SmutBase)",
    "profile": null,
    "notes": "Served build (21,631,352 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Hara, Diffeomorphic Genesis 8 Female + Jeweled Oni Mask) with Blender 5.2.4, morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. 7 meshes (the source's other 29 meshes are the author's own Hidden collection of MHX gizmos, outside the view layer — verified, not dropped by the converter), 2 skins (402-bone MHX rig + 48-bone mask rig), 24 images, 4,403 morph targets, 0 anims — no clip in the source, viewer shows the named-gap state. A source-visible ground plane mesh is retained as in the source. Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  },
  {
    "name": "Matara Kan",
    "kind": "glb",
    "base": "examples/matarakan/",
    "file": "MataraKan.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (Samzan via SmutBase)",
    "profile": null,
    "notes": "Served build (18,754,540 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Matara Kan) with Blender 5.2.4, morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. 20 meshes, 1 skin (1,131-bone rig; the 88-bone DAZ metarig carries no skin, as in the source), 38 images, 86 morph targets, 0 anims — no clip in the source, viewer shows the named-gap state. UDIM texture sets were extracted from the blend's packed tiles for export (every tile found packed; none placeholdered). Rig widget meshes excluded at export. Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  },
  {
    "name": "Juniper Actias",
    "kind": "glb",
    "base": "examples/juniperactias/",
    "file": "JuniperActias.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (Samzan via SmutBase)",
    "profile": null,
    "notes": "Served build (23,667,392 B, 2026-11-10): converted in-repo from the batch-3 intake .blend (Juniper Actias) with Blender 5.2.4, morphs preserved (export_apply=False), then the lossless no-prune texture reduction + meshopt pipeline. 40 meshes, 1 skin (1,476-bone rig; the DAZ metarig carries no skin, as in the source), 49 images, 400 morph targets, 0 anims — the source's 9 actions are all single-frame pose/shape actions and none exported as a clip, disclosed; viewer shows the named-gap state. UDIM texture sets were extracted from the blend's packed tiles for export. Rig widget meshes excluded at export. Intake source: SmutBase batch-3, re-pulled 2026-11-10, SHA-256 verified against the publisher's listing."
  }
];
