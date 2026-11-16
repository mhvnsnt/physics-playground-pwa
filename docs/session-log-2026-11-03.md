# Session log — 2026-11-03 morning (all of it, in one place)

Plain version first: this is the single master record of everything delivered
in this session on 2026-11-03, from the AnatomyTOOL push in the morning to
this log push. Every job, every repo commit, every picture/video shown in
chat, every honest limit, and everything still not done. Nothing here is a
homework list for Jay — the "still not done" section is Muse-side work.

Repo: `mhvnsnt/physics-playground-pwa`, private, branch `main`.
Rule used all day: Jay's order is push authorisation; no in-chat push
permission was asked. Text/code/docs only via snapshot push. Model, video
and binary files are local/device-only, never pushed via snapshot; portraits
and renders are referenced at `content/portraits/<name>.png` with a
"No portrait yet" fallback until a binary route (device / Release / LFS)
supplies them.

## HEAD chain — verified by reading the repo's commit list, 2026-11-03

All twelve claimed HEADs below were found in the repo's first 50 commits,
in this order (oldest to newest in this session). No HEAD in this list is
invented. Times are UTC as recorded by GitHub.

| # | HEAD (short) | Message (short) | Cache |
|---|---|---|---|
| 1 | `9e5725fca327` | AnatomyTOOL wired 100%: anatomy reference, bone map, organ anchors, served Anatomy lab | v28 |
| 2 | `f3362e0b35af` | Teardown collection: five games, patterns only, wired into pipeline | v28 (docs only) |
| 3 | `032f0539aebe` | Anatomy expansion: parallels + vertical layers, female proxies, OpenSim/FEBio/SOFA references, Anatomy Layers lab | v29 |
| 4 | `57865a57c3bf` | Consolidation: ONE boot screen + clean UI + favorites first + Top Five Systems lab, models shim + Madelyn profile cached | v30 |
| 5 | `8407b5f27231` | Top five systems study: 11 categories x 5, torn down as systems, wired in own code (Top Five Systems lab) | v29 — see Correction C1 |
| 6 | `f23ee68f6694` | Restore consolidation references after top-five push: boot + clean UI + models shim + Madelyn profile cached, top-five lab kept | v30 |
| 7 | `cd568c4ce19e` | Clean professional UI: boot + favorites-first + HUD/Pause/Settings/Save, models-data shim fixing Lab list (32 not 2), Madelyn profile cached, terminal-style lab panels collapsed | v30 |
| 8 | `16a0cb7c84d5` | UI art v2: art-led menu active (v2 last, v1 fallback file), top-five references restored | v31 |
| 9 | `9f6cfc437197` | Favorites main screen: portrait Models 3D window fix (38vh) + screenshot/video inventory in doc | v32 |
| 10 | `9fbe6dda7a42` | Live Minis + All Menus: live rigged animated minis (not static cards), every menu authored, per-character rig status | v33 |
| 11 | `214157fdf3c6` | Horizontal + vertical expansion: live menu + animation library + life systems landed, expansion layers lab | v34 |
| 12 | `35a1510e78c6c2fd735e051f6f1b2f970ebee8da` | qwenGPU wired: SIMT GPU in Qwen3.5-2B weights, docs + reference-interpreter demo (3/3 PASS, merged model NOT run here) | v34 (docs/tools only) |
| 13 | THIS PUSH (final) | Session log 2026-11-03 only (Game Start already landed by its own job at HEAD 14; see sibling section) | v35 (unchanged) |

Before this session, the last audited HEADs were `6c391857` (full audit,
cache v27) and `ecb6b5e32e47` (no-homework, cache v27). This log supersedes
those on HEAD, cache and lab count.

## Jobs delivered today — what each one did, where it landed

### AnatomyTOOL (HEAD 1, `9e5725fca327`)
Free university body model (Leiden + partner universities, CC BY-SA).
Direct AnatomyTOOL download FAILED from this VM (site closed the connection);
workaround, labelled exactly: predecessor Z-Anatomy (cleaned BodyParts3D),
Zenodo 4953712, DOI 10.5281/zenodo.4953712, `Z-Anatomy.zip` 130,001,315 B,
MD5 `231a7c2f3b118ce250404a968fbd0525` matching Zenodo exactly,
`Z-Anatomy.blend` 356,353,496 B. Measured in Blender 5.2.0, file as-is:
2,562 mesh objects, 2,650 objects, 3,900,989 verts, 7,746,901 polys — a
teaching atlas, NOT a phone model; the lab uses anchor numbers.
Organ anchors (bbox centres, metres, file space): heart→chestUpper
(0.023, -0.025, 1.291); trachea→neckLower; diaphragm→chestLower;
spleen/pancreas/stomach/liver→abdomenUpper; sacrum/bladder/pelvic
floor/sphincter→pelvis; rectus abdominis→abdomenLower; gluteus
maximus→ThighBend. Uterus 0, ovary 0 in this male-first file.
Landed: `docs/anatomytool.md` (SHA `ad297b43…`), `docs/anatomytool-bone-map.json`,
`docs/anatomytool-organ-anchors.json`, `docs/anatomytool-measurements.json`,
`lab/lab-anatomy.js` ("Anatomy Reference"), `lab/lab.js`, `index.html`, `sw.js`.
Diagram delivered in chat: `~/workspace/anatomytool-work/anatomy-demo.png`
(diagram, NOT a model photo; the Workbench organ render framed too small
and was NOT delivered as a demo).

### Teardown collection (HEAD 2, `f3362e0b35af`)
Five games, patterns only, no commercial file/code/art copied, no
decryption/extraction, no leaked/ROM material. Landed (7 docs, SHA read
back for the index `062a1d19…`): `docs/teardown-collection.md`,
`docs/teardown-fortnite-lyra.md` (343 lines), `docs/teardown-sims4.md`
(430), `docs/teardown-skyrim-se.md` (321), `docs/teardown-gta-v.md`
(410), `docs/teardown-koikatsu-party.md` (660, 36 KB),
`docs/teardown-pattern-catalogue.md` (Fortnite F1–F8, Sims S1–S9,
Skyrim S1–S8, GTA G1–G8, 32 studio patterns). Already-wired at the time:
boot, main menu, character select, HUD, settings, save/load, pause in
own code. Not wired then (pattern-only): mode cards + ready-gated lobby;
needs/clock/action queue/relationships/skills/inventory-funds/house;
quest/mission journal + map + fast travel + GPS; wanted-heat; in-game
phone; weapon wheel; protagonist switch; Maker slider table; Studio
Workspace panel, FK/IK pose engine, face vector, saved camera slots,
three-light rig, timeline, extended save system.

### Anatomy expansion (HEAD 3, `032f0539aebe`)
Horizontal parallels + vertical layers. Z-Anatomy (CC BY-SA 4.0, measured),
BodyParts3D (CC BY-SA 2.1 Japan, source of Z-Anatomy), Open Anatomy Atlas
app (MIT code, layer-peeling pattern rebuilt, app NOT copied), Visible
Human Project (NLM, public domain since 2019, reference only, image sets
NOT downloaded), Visible Human Female lower-extremity geometry (Univ. of
Denver, NIH-funded, counts wired: per subject pelvis→ankle 76 muscles,
28 bones, 16 cartilages, 8 ligaments, 2 fat geometries; 260 geometries
total), HuBMAP / NIH Human Reference Atlas female organ set (CC BY 4.0,
PROXY LIST ONLY, meshes NOT downloaded), NIH 3D (listed, no file claimed),
3D Neurosurgery atlas (CC BY-SA 4.0 models, cited, not downloaded),
Complete Anatomy / Visible Body and Primal Pictures (commercial, pattern
only), AnatomyTOOL Lyon female pelvic video (CC BY-NC-ND, structure list
only, NOT remixed). Layers measured from Z-Anatomy: skeleton (ribs 24,
vertebra discs 27, sacrum 1, bone entries 349, joint entries 455); muscle
(gluteus 16, pectoralis 20, biceps 28, triceps 12, entries 1,025);
organs (heart 2, lung 6, liver 8, stomach 1, colon 5, bladder 3, kidney 6,
spleen 1, pancreas 1, diaphragm 1, aorta 4, trachea 2, prostate 2, uterus 0,
ovary 0); vascular (cardiovascular entries 434, aorta 4, artery/vein
entries 29); nervous (cerebrum entries 75, no separate nerve count
invented); lymphatic/skin/fat (no separate count measured).
Female layer = PROXIES, honestly labelled, anchored to pelvis
(breasts→chestUpper), placed relative to measured pelvis anchors
(bladder 0.885, sacrum 0.904, pelvic floor 0.844).
Tools referenced, NOT bundled: OpenSim (Apache 2.0, example 21 segments /
30 DoF / 324 actuators cited, not a Physique Lab measurement), FEBio
(source MIT from v2.9, binaries more restrictive, binary NOT downloaded),
SOFA (LGPL v2.1), GIBBON, 3D Slicer (BSD-style), Diffeomorphic, MPFB
(CC0 core). Landed: `docs/anatomy-expansion.md` (SHA `75a7e4bc…`),
`docs/anatomy-layers.json`, `docs/anatomy-sources.json`,
`lab/lab-anatomy-layers.js` ("Anatomy Layers"), `lab/lab.js`,
`index.html`, `sw.js` (v29). Diagram: `~/workspace/anatomy-expansion-work/anatomy-layers-diagram.png`.

### Consolidation (HEAD 4, `57865a57c3bf`)
ONE boot screen (not two): `lab-boot.js` shipped; full-stack
`lab-mainmenu.js` deliberately NOT shipped as a second boot (its
HUD/Settings/Save/Pause adapted into `lab-cleanui.js`).
Gap 1 FIXED: `content/models-data.js` is a bare list but `lab.js` reads
`MODELS_DATA.models` — `lab-models-shim.js` (loaded after models-data,
before lab.js) wraps it as `{models: list}`; without it the Lab tab
showed only Warrior and Rogue (+ Import). Gap 2 FIXED:
`content/profiles/madelyn.json` (SHA `983e67a2…`) added to `sw.js`
ASSETS. Landed (14 files, ~144 KB): `lab/lab-boot.js` (SHA `60b3d146…`),
`lab/lab-cleanui.js` (`7b19d424…`), `lab/lab-models-shim.js`
(`d6201d9e…`), `lab/lab-top5.js` (`c94ed348…`),
`content/favorites.json` (`1dd1a5d9…`, schema
`physique-lab.favorites/1`), `docs/consolidation-landing-2026-11-03.md`
(`1f848a98…`), `sw.js` (`f7cdedb4…`), `index.html` (`aea85588…`),
`lab/lab.js` (`a3bfcacab…`), plus `docs/favorites-main-screen.md`,
`docs/clean-professional-ui.md`, `docs/fullstack-ui-systems.md`,
`docs/top5-systems-study.md`, `docs/top5-systems-matrix.json`.
Favorites order (Jay-confirmed): Adri, original Kiriko (SultryRenders,
NOT curvy), Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0,
Kasumi, Chun-li Summer. Honest limit kept: only Qhala of the favorites
has a file in the repo; the rest are device-only, labelled
"Load from this device", not faked as served.

### Top five systems (HEADs 5–6, `8407b5f27231` → `f23ee68f6694`)
11 categories × 5, torn down as systems, rebuilt in own code. No
commercial extraction or decryption was done, by design.
Categories: menus/boot (Fortnite, God of War Ragnarök, Elden Ring,
Genshin Impact, Lyra); character/maker (Sims 4, Cyberpunk 2077,
Baldur's Gate 3, Dragon's Dogma 2, Koikatsu Maker — pattern only);
HUD (Street Fighter 6, Mortal Kombat 1, Apex Legends, Elden Ring,
Fortnite); camera (God of War 2018, Spider-Man 2, Red Dead Redemption 2,
Ghost of Tsushima, Blender orbit — Prisma pattern only); life-sim
(Sims 4, Stardew Valley, Animal Crossing, Tomodachi Life, inZOI —
example only); fight/frame data (Street Fighter 6, Tekken 8, Mortal
Kombat 1 — pattern, Guilty Gear Strive, Smash Bros. Ultimate);
physics (BeamNG.drive, Unreal Chaos, Blender, Rapier MIT/Apache,
Source/Garry's Mod ragdoll — pattern); animation/mocap/retarget
(Mixamo, Rokoko, Move AI, Unreal IK Rig + Retargeter, Blender NLA +
Rigify); face (MetaHuman, Cyberpunk 2077, Baldur's Gate 3, Live Link
Face / ARKit-52, MediaPipe Face Landmarker); studio (Koikatsu Studio
— pattern, Honey Select 2 Studio — pattern, Blender Pose Library,
Unreal Sequencer, VRM Posing Desktop); save/collection (Stardew
Valley, Sims Gallery, Fortnite Locker, Elden Ring settings, God of
War Ragnarök accessibility). Landed: `docs/top5-systems-study.md`,
`docs/top5-systems-matrix.json`, `lab/lab-top5.js` ("Top Five
Systems", last in Lab.order after Anatomy Layers at the time),
`lab/lab.js`, `index.html`, `sw.js`. Demo screenshot (controls only,
not a live model render): `~/workspace/top5-study-push/top5-demo.png`
(390 px phone width, headless Chrome).

### Clean professional UI (HEAD 7, `cd568c4ce19e`)
Boot + favorites-first + HUD/Pause/Settings/Save, models-data shim
fixing the Lab list (32 not 2), Madelyn profile cached, terminal-style
lab panels collapsed (technical detail in ONE collapsed section,
closed by default, never as the main view). This is the job that
answered Jay's "clean and professional like actual industry
standards, not a damn terminal UI" rule.

### UI art v2 (HEAD 8, `16a0cb7c84d5`)
Art-led menu ACTIVE, v1 as fallback file only. v2 loaded LAST, after
`lab-cleanui.js` — placement correction recorded in `docs/ui-art-v2.md`:
both the shipped boot overlay and v2 use `position:fixed; z-index:9999`,
so the later overlay is on top; loading v2 earlier would bury it under
boot. `lab-mainmenu.js` (13,012 B read back) is pushed and cached but
NOT loaded in `index.html`. Landed (5 files): `lab/lab-mainmenu-v2.js`
(12,359 B read back), `lab/lab-mainmenu.js`, `docs/ui-art-v2.md`
(8,771 B), `index.html` (17,267 B), `sw.js` (4,647 B), cache v31.
Top Five restore found during landing: base HEAD listed `top5` in
Lab.order but had dropped the `lab-top5.js` script tag and sw.js asset
(file itself still present, SHA `c94ed348…`); this push restored both.
UI kits, licence per item: Kenney UI Pack CC0 (430+ items, verified on
Kenney's page and OpenGameArt — DOWNLOAD BLOCKED, 403 hotlink
protection from this VM, NO Kenney PNG obtained or claimed as used;
v2 CSS uses 9-slice-style panels accepting them as drop-ins);
Maaack Godot Template MIT (shell adapted, no logos); gohud MIT
(HUD/tab pattern); Godot 4 UI MIT (layout only); Three.js MIT.
Character cards: Kiriko original — Blender 5.2 Cycles render from
real Kiriko Blacked.blend + textures/ 169 MB, hair/eyebrows/eyelashes/
eyes on (1.2 MB, 1080×1080); Adri — Blender 5.2 Workbench RENDERED
shading render from real Adrii_v5.2.blend (Cycles died on Daz
materials on this VM, labelled Workbench, NOT Cycles; 4.5 MB);
Jessy 2.0 — Blender 5.2 Cycles 32 samples from real Jessy_v2.blend
(1.3 MB; one creator texture path missing in the download — skin
normal map on the creator's machine). Qhala, Daldri, Conduit,
Melanie Hazelton, Kasumi, Chun-li Summer: NO portrait — no model
file on this VM's disk at that check; cards show "?" labelled
"No portrait yet — model file not on disk", not playable, no
generic/AI substitute, no other character's render reused.
Screenshots (headless Chrome, 390×844): `~/workspace/ui-art-work/shots-v2/boot.png`
(168 KB), `menu.png` (150 KB), `select.png` (85 KB), `hud.png`
(22 KB), `settings.png` (22 KB), `pause.png` (20 KB);
walkthrough video `mainmenu-v2-walkthrough.mp4` (81 KB, 6 screenshots
stitched at 1 s each, 6 s total, NOT a live tap recording).

### Favorites boot + portrait fix (HEAD 9, `9f6cfc437197`)
Boot screen first ("Physique Lab" + "Tap to start"), main menu in
Chimera Phase 1 order (Play, Character Select, Studio/Maker,
Settings), "☰ Menu" button reopens the main menu at any time.
Portrait fix found while shooting and landed: on a phone held
upright the Models 3D window collapsed to almost no height because
the panel below it is tall — `lab-boot.js` now gives it a fixed
38vh height in portrait; verified with Pond rendering on top and
favorites below. Landed (3 files): `lab/lab-boot.js`,
`docs/favorites-main-screen.md`, `sw.js` (v31→v32).
Screenshots/video (Chrome for Testing 141, 390×844, portrait;
landscape model shot 844×390; test build assembled from HEAD files,
not a mock page; Qhala's repo file verified at HEAD but NOT copied
into the test build, so Qhala was not used for a render shot):
`~/workspace/favorites-boot-shots/boot-screen.png`,
`main-menu.png`, `character-select.png` (favorites 1–9 in order),
`models-favorites.png`, `pond-model-portrait.png` (Pond rendering,
header "Pond — 15 meshes, 0 clips", textured, grid, lights on, after
the 38vh fix), `pond-model-landscape.png`, `lab-picker.png`
(24 labs confirmed in code at that time), `walkthrough.mp4`
(6 s, 390×844, 10 fps, H.264, 128 KB — step-held walkthrough from
real screenshots, NOT a smooth 60 fps screen recording).
First full-model screenshot run crashed Chrome (SwiftShader GPU
process, 20 MB Scarlett + concurrent sibling Chrome job, 7.7 GB VM
RAM); workaround: menu shots with `.glb` requests blocked, model
shot separately with lighter Pond (6.8 MB). No screenshot faked.

### Live minis + all menus (HEAD 10, `9fbe6dda7a42`)
A mini = a small LIVE 3D model in the select grid / menu thumbnail:
fully rigged, animated (breath, sway, blink, gaze, plus a clip), in
actual poses. Clip labels always shown: REAL = embedded in the
original file, RETARGETED = pose track retargeted via the 21-job bone
map, AUTHORED = made in Blender / in this app. If no clip, the
AUTHORED idle runs (breath 14–18/min, blink every 3–6 s for ~150 ms,
gaze saccades, sway) so it is never a frozen statue. Shared
defaults: Verlet 60 / 1.4 / −9.8, XPBD 12 / 0.12 / 0.8.
T-pose is ONLY the first showcase; after that, motion only.
Landed: `lab/lab-live-minis.js` (SHA `17f641de…`),
`lab/lab-all-menus.js`, `lab/lab.js`, `index.html`,
`sw.js` (v33), `content/character-rig-status.json` (schema
`physique-lab.character-rig-status/1`),
`docs/live-minis-all-menus.md`. Lab.order at that HEAD ended
`… top5, liveminis, allmenus` (29 labs).
Per-character rig status (measured, not invented): Adri — file on
disk, LIVE when GLB loaded, Adri Rig 727, hair rigs 89+57, 44
materials / 106 images, 0 real clips; Kiriko original — file on
disk, LIVE when GLB loaded, Genesis 246 + Rigify 624, phone GLB
246 joints, 1 skin, 29 materials, 30 textures, 14 images
(39,333,284 B textured copy), hair 153,025 polys, brows 8,406,
lashes 352, 0 real clips, AUTHORED_idle_60 only; Qhala — file NOT
on disk yet, NOT playable, "?" card; Daldri, Conduit, Melanie
Hazelton — file NOT on disk yet, NOT playable, "?" card; Jessy 2.0
— file on disk, LIVE when GLB loaded, Rigify 525+104, phone GLB
local only, 7 actions all 0 frames; Kasumi — file NOT on disk yet,
NOT playable, "?" card (facial pose gallery reported in earlier
research, not verified as a full clip here); Chun-li Summer — file
NOT on disk yet, NOT playable, "?" card; Lae'zel — file on disk,
LIVE when GLB loaded, REAL clip, BG3 Female Rig 417, phone GLB
418 skin joints, 48 actions, real clip 1–501 (excerpt 1–150 at
30 fps), blend 675,653,991 B local only, phone GLB 4,756,452 B;
Scarlett (Western Heart) — served, LIVE when GLB loaded, Rigify
1,111, ~145k tris, textures broken on Muse local copies (NOT
claimed as a property of the original download, per Jay's
correction); Madelyn — served, LIVE when GLB loaded, 522 bones,
profile cached; Pond / Ryusan / Tobi / Menajerii / Megami / Chatur
— served, LIVE when GLB loaded, profiles present, bone counts NOT
re-measured in that job, NOT invented (Chatur was the only clean
one in earlier local-copy checks); Wolf women's + werewolf — file
on disk, LIVE (AUTHORED) when derivative GLB loaded, original GLBs
0 skins / 0 animations (static Sketchfab exports), rig works
perfectly in Prisma 3D per Jay firsthand, local derivatives carry
AUTHORED_idle_60, jiggle NOT done; GoldenThumbs Base — file on
disk, LIVE (AUTHORED pose) when GLB loaded, Rigify finish 706
bones (160 DEF, 159 ORG, 167 MCH, 44 IK, 156 face), canonical
93/160 DEF groups with vertices, phone GLB 409,612 B local only,
no morphs in source; Studio Female (Blender Studio, realistic) —
file on disk, LIVE (AUTHORED pose) when GLB loaded, Rigify 706,
160 DEF, body + 2 eyes skinned, GLB 2,959,828 B local only, 1 plain
material, 0 morphs, 0 animations; Astra — file on disk, LIVE
(AUTHORED) when GLB loaded, Rigify 1,099 (1,413 total), 4 AUTHORED
clips in astra_animated.glb (see Correction C5 below on what
those blocks are); Build-A-Bod Female — file on disk, LIVE when
GLB loaded, 174 bones, phone GLB 32 MB local only.
All menus authored in `lab-all-menus.js` (none a words-and-boxes
stub with no working control): Boot (one screen only), Main Menu,
Character Select (LIVE minis), Studio/Maker (system spec + working
panel), Settings (WORKING), Save/Load (WORKING, real list on
device), Pause, Lab picker, Models, Collection/Library (filters:
All / Favorites / Served / Device-only / Not yet downloaded;
not-yet rows never shown as playable), Archive, About, Demos,
Drills, HUD, Life-sim, Fight (sample only), Studio screens.
Live-minis demo screenshot: `~/workspace/live-minis-push/shots/live-minis.png`
(real headless-Chrome capture, 390×844, of the demo page — the
figures in THAT demo are animated CSS placeholders showing the
mini motion pattern (breath + blink), NOT a live 3D render; real
minis are the loaded 3D models in the app, and the demo page
itself says so. Jay rejected those purple ghost placeholders at
~09:32 — they are NOT shipped as select art. The live-menu job
below replaces them with real loaded 3D models, or a plain
"No model yet" card with NO figure.)

### Horizontal + vertical expansion (HEAD 11, `214157fdf3c6`)
Landed (14 files): `lab/lab-livemenu.js` (Live Menu lab, was
staged, now landed), `lab/lab-animation-library.js`,
`lab/lab-animlib.js` ("Animation Library" lab wrapper),
`lab/lab-life-systems.js`, `lab/lab-expansion.js` (NEW "Expansion
Layers" lab), `lab/lab.js`, `index.html`, `sw.js` (v34),
`content/animation-library.json` (JSON-validated),
`docs/horizontal-vertical-expansion.md` (SHA `db122b76…`),
`docs/expansion-sources.json`, `docs/animation-library.md`,
`docs/life-systems-study.md`, `docs/fullbody-demos-report.md`.
Lab.order after this push ended `… top5, liveminis, allmenus,
livemenu, animlib, expansion` (32 labs).
Live Menu rule landed: main menu as a live 3D viewport, not a
still image; one live model, idle (breath 14–18/min, blink 3–6 s /
150 ms, gaze, sway, weight shift), tap = poke reaction + jiggle
lag/settle, drag = orbit, pinch = zoom, double-tap = frame, Play
keeps the SAME model and blends the camera 0.25–0.5 s, no reload.
No purple ghost / CSS figure is shipped as select art — no model
file on disk = a plain "No model yet" text card, with NO figure.
Animation Library at that count: 10 clips counted, 18 characters
listed, 7 still missing, 11 found-but-not-counted, 14 video pose
sources (videos 1–14). Lae'zel 1 REAL clip. Kiriko 2 (1 RETARGETED
spine-stretch + 1 AUTHORED idle). Adri, Astra, BuildABod,
GoldenThumbs, Ann, Rahkasa, Wolf: 1 AUTHORED idle each. Jessy 2.0,
Qhala, Daldri, Conduit and others: 0 clips yet — listed as
missing, not playable, not faked.
Horizontal: 5 NEW examples per layer beyond Fortnite / Sims 4 /
Skyrim SE / GTA V / Koikatsu and the earlier Top Five — menus/live
menu (Honkai: Star Rail, Genshin Impact, Street Fighter 6, Tekken 8,
VRChat/VRM), maker (Baldur's Gate 3, Cyberpunk 2077, Dragon's Dogma
2, inZOI example only, MetaHuman pattern), HUD (Apex Legends,
Elden Ring, Spider-Man 2, God of War Ragnarök, Ghost of Tsushima),
camera (God of War 2018, Spider-Man 2, Red Dead Redemption 2,
Ghost of Tsushima, Blender orbit), life-sim (Stardew Valley,
Animal Crossing, Tomodachi Life, inZOI, Sims 4 reference), fight
(Street Fighter 6, Tekken 8, Guilty Gear Strive, Smash Bros.
Ultimate, Mortal Kombat 1 pattern), physics (BeamNG.drive, Unreal
Chaos, Blender, Rapier, Source/Garry's Mod ragdoll pattern),
animation (Mixamo, Rokoko, Move AI, Unreal PoseSearch + Motion
Warping UE 5.8 pattern, Blender NLA + Rigify), face (MetaHuman
pattern, Live Link Face / ARKit-52, MediaPipe Face Landmarker
Apache 2.0, puppetcam, GNM Studio / FaceCap MIT), studio (Unreal
Sequencer, Blender Pose Library, VRM Posing Desktop, Koikatsu
Studio pattern, Honey Select 2 Studio pattern), save/collection
(Stardew Valley, Sims Gallery, Fortnite Locker, Elden Ring
settings, God of War accessibility). All commercial examples
pattern only.
Vertical (wired as controls in the Expansion Layers lab): physics
(cloth, hair chains, fluids, soft tissue, ragdoll, IK); face (lip
sync, eye tracking, emotion, ARKit-52, FACS); animation
(procedural locomotion, motion matching — PoseSearch pattern,
needs a LARGE clip set; on thin data, state machine + warping
wins, per Epic's own guidance — blend trees, motion warping,
retarget); life-sim (AI schedules, dialogue, relationships,
needs, house/town); studio (lighting, post-processing labels
only in phone lab, capture, camera paths, timeline); menu (live
menu, lobby idle, photo mode, wardrobe, locker).
Paid, NOT bought, NOT claimed: Wobble (GPL-3.0, $20.30), L Wiggle
($12), SpringFX (paid), EXea Jiggle (paid tier) — check-later
only; the free Wiggle Bones route is what is wired.

### Full-body demos — Kiriko + Lae'zel (docs landed at HEAD 11)
Jay's correction applied: Pass 1 = T-pose showcase, allowed, with
full hair/texture/eyes — that's cool. Pass 2 = real motion, no
stuck T-pose after that.
Kiriko DONE, both passes. Pass 1: original `Kiriko Blacked.blend`
(SultryRenders, original/normal, NOT curvy) + `textures/` 169 MB,
loaded as-is (no-regeneration rule), 1080×1080, Cycles, green
hair, topknot + white bow, eyebrows, eyelashes, eyes/irises/
pupils/sclera/cornea/moisture, face/lips/teeth, tattoos as in the
file. Image: `~/workspace/fullbody-demos/kiriko/kiriko_pass1_fullblend.png`.
Phone-copy Pass 1 also delivered: `kiriko_pass1_tpose.png`
(480×480, Cycles 8 samples, from `kiriko_phone_textured.glb`).
Pass 2 video: `~/workspace/fullbody-demos/kiriko/kiriko_pass2_motion.mp4`
(480×480, 3.1 s, 31 sampled frames, action AUTHORED_LIFE —
labelled AUTHORED, not a real clip; source .blend has 0 actions;
arms/elbows/knees bend, head turns, hips shift, fingers curl,
keyframed). Phone copy: `kiriko_phone_textured.glb`, 39,333,284 B,
4 meshes, 29 materials, 30 textures / 14 images, 1 skin, 246
Genesis joints. Measured chains, all keyframed: hips, spine,
chest, neck, head; L/R collar, ShldrBend, ForearmBend, Hand,
ThighBend, Shin, Foot, Toe; 44 finger bones; toe bones incl.
BigToe + 4 SmallToes ×2; face bones incl. eyes, brows, eyelids,
jaw, tongue; jiggle bones lPectoral/rPectoral (+drv). Original
.blend rigs: Genesis 246 + Rigify 624 (Rigify drives Genesis via
234 Copy Transforms), 415 shapekeys, 74 images, 0 missing,
0 actions. Honest limits: at 480 px the motion is subtle — arm
raise is modest because Genesis shoulder rotation gives a
limited raise on that axis, not a full overhead raise; finger
curl is keyframed but not individually readable at 480 px.
Jiggle here is lag/settle keyframes on pectoral bones +
intermediate breath keys, NOT a Wiggle Bones bake on this
character yet. No named butt bone exists in the Genesis phone
GLB — butt jiggle in Physique Lab is driven by thigh/pectoral
chains + XPBD, not a butt bone name; none was invented.
Lae'zel DONE as a measured real-clip demo, with a quality
caveat. Pass 1: `~/workspace/fullbody-demos/laezel/laezel_pass1_tpose.png`
(phone copy). Pass 2 video: `~/workspace/fullbody-demos/laezel/laezel_pass2_realclip.mp4`
(3.2 s, 16 sampled frames 1–151 step 10 at 5 fps, Cycles
8 samples, 480×480; source `laezel_real.glb`, 4,756,452 B, BG3
Female Rig 418 bones on import, 1 skin, action
`BG3 Female Rig.001|Scene`, frame range 0.8–120 in this GLB
excerpt, full .blend clip 1–501; movement proved by pixel diff:
frame 1 vs 51 mean abs diff 1.524, frame 1 vs 111 diff 0.012 —
action ends at 120, pose returns toward rest). Jiggle chains
(measured GLB): Pectoral L/R, Butt L/R, abdomenLower/Upper,
ThighBend L/R, Tail0–15. Caveat: this phone GLB has 0 textures
on the local copy, so the render is dark clay, NOT textured
skin/hair/eyes. Per Jay's correction, his direct load of the
original is perfect — the clay/dark result is Muse's local phone
copy, NOT a property of his download. Do NOT present Lae'zel's
phone-copy render as a textured showcase.
Life systems study (system level only, no graphic detail in
docs/code; consensual adult framing only, adults only, private
only): breath, idle sway/weight shift, blink/gaze (eyes lead,
head follows), micro-motion, secondary motion/follow-through,
foot placement (toes bend on push-off, heel lifts first),
expression spectrum with one intensity slider 0–1 per expression,
touch/poke with lag + settle, sitting/lying/leaning, interaction
poses with neutral labels only (approach, embrace, hold, dance,
pose together, etc.), consent parameter given/paused/withdrawn/
not set, stop/pause/resume always available. Adult mature
directions, system numbers only: intensity slider 0–1 with
decay/return to neutral; saturation/heat/heartbeat/breath from
Lae'zel biomechanics (S, dS/dt = −0.10·S + 0.50·I·(1−S), heat
37 + 3.5·S² = 37–40.5 °C, heart 72→100 bpm, breath 14→18/min,
pelvic pulse 0.02 + 0.06·S, pelvic-floor 0.8 Hz scaled by S,
fluids volume = S, wetness roughness 0.6→0.02). Code:
`lab/life-systems.js` (landed at HEAD 11). Physique Lab
defaults: Verlet jiggle 60 / 1.4 / −9.8, XPBD 12 / 0.12 / 0.8.
Wiggle Bones 1.1.2 is the chosen Blender bake route; a
per-character Wiggle bake is still owed — proved only on a
5-bone test chain, not on a real character, and original Wiggle 2
fails in Blender 5.2 at `Bone.select`.
NOT rendered in that job: Adri (file on disk: `Adrii_v5.2.blend`
+ `adri_phone.glb` 85,331,312 B, Adri Rig 727 bones, body
20,525 verts, 557 shapekeys, 0 actions — same Pass 1 + Pass 2
method applies, render not run; Kiriko Cycles ~8 min + Lae'zel
real clip filled the run); Jessy 2.0 (file on disk:
`Jessy_v2.blend` + `jessy_phone.glb` 15,701,368 B, Rigify
525+104, 7 actions all 0 frames, 18,658 polys); Qhala, Daldri,
Conduit, Melanie, Kasumi, Chun-li Summer — NO FILE ON DISK found
in that job (no .blend/.glb in workspace phone-GLB folders or
browser_downloads sessions). EEVEE route failed for Kiriko on
this VM: Blender 5.2 EEVEE OOM-killed (exit 137) on the
hair/textured phone GLB; Blender 4.2.3 EEVEE ~30+ s/frame in
software (Mesa llvmpipe), abandoned; Cycles 8 samples CPU is
the proven route (~15 s/frame after the first, ~44 s first).
Retargeted video mocap clips (videos 1–14 pose CSVs via the
21-job map) were NOT re-rendered onto Kiriko/Adri in that job;
the existing retargeted Kiriko GLB
(`video-mocap/retarget/v01-kiriko-retarget.glb`, spine-stretch)
exists from the sibling mocap job, but its frames were
Workbench (untextured) in that job. RETARGETED textured clips
remain the next step, labelled RETARGETED, not AUTHORED.

### qwenGPU (HEAD 12, `35a1510e78c6` — landed by its own job, NOT duplicated here)
Source article: https://www.marktechpost.com/2026/11/01/qwengpu-simt-gpu-compiled-into-qwen3-5-2b-weights-runs-cuda/
Exact repo found via that article's GitHub link (not guessed):
https://github.com/vixhal-baraiya/qwenGPU — author Vixhal
(@TheVixhal), commit checked out locally
`e2695f6a0a818ebc68e2e14b6b990eddf04c51b3`, public, main,
7 commits, 77 stars, 11 forks, 0 releases, created 2026-11-01.
Code licence MIT; a checkpoint built with `qgpu.merge` is a
modified Qwen3.5 model, so its weights fall under Qwen's
Apache-2.0 licence. No prebuilt checkpoint is published.
What it is, measured from the repo (not the article alone):
Qwen3.5-2B, 24 layers, plus 45 compiled GPU layers = 69 total,
context 262,144 tokens. GPU: 4-lane SIMT, 15 registers/lane
(16 rows/lane in state, one always reads zero), 4-stage
pipeline, 32-block program ROM, 126 words global memory, built
only from Qwen3.5's own layer types (Gated DeltaNet linear
attention + SwiGLU MLPs). State: gate held open, write strength
1, one-hot keys — each update overwrites exactly one row, a
one-hot query reads it back; each row is a memory cell holding
program ROM, registers, global memory. Supports integer
arithmetic, comparisons/predicates, divergent branches, loops,
global + shared memory, `atomicAdd`, `__syncthreads()`, warp
shuffles. Data: 32-bit integers, two's complement, wrapping on
overflow. No floating point. At most 128 threads per launch, in
blocks of up to 32. Program size: 32 machine blocks. Launch:
host (not the model) compiles CUDA to PTX with clang, lowers
PTX to machine blocks (`qgpu/lower.py`), feeds program + inputs
as tokens; model writes the launch itself (`EXEC(b, w)` tokens,
`VAL` results, `MEM` records, until end-of-launch); host reads
results from recurrent state and computes none of them; with
`--check`, each launch is replayed on a reference interpreter
and the model's tokens must match exactly. Chat: Normal mode —
Qwen writes arithmetic as an expression (`[1, 2, 3] @ [4, 5, 6]`)
and each operation runs as a ready-made CUDA kernel from
`kernels/`; Advanced mode — Qwen writes the CUDA kernel itself,
guided by `docs/qgpu-cuda.md`. Repo layout verified by file
listing: `qgpu/circuit/`, `qgpu/ptx.py` + `qgpu/lower.py`,
`qgpu/sim.py` + `qgpu/driver.py`, `qgpu/merge.py` +
`qgpu/overlay.py`, `qgpu/runtime.py`, `qgpu/cuda.py` +
`qgpu/calc.py`, `qgpu/bridge.py` + `qgpu/tui.py` +
`qgpu/monitor.py`, `kernels/`, `docs/qgpu-cuda.md`, `tests/`.
Code size: `qgpu/*.py` + `qgpu/circuit/` = 6,333 lines; kernel
sources 588 lines of `.cu`. Related: Qwenputer (Divyansh
Agrawal, MIT — 32-bit RISC-V CPU into Qwen3.5-4B, 11 layers,
transformer compiler used here as a library), Percepta
(March 2026 — WebAssembly interpreter in a transformer with 2D
attention heads). Numbers, all self-reported by the author, NOT
re-measured here: every launch exact under `--check` replay;
reference interpreter matched Tesla T4 on 49/49 kernels; normal
mode 20/24 sampled chat questions with GPU-computed numbers;
advanced mode correct kernel first try on 4/5 questions; speed
10–15 tokens/s on Apple MPS (research demo, not a runtime).
Status in Physique Lab: WIRED AS DOCS + REFERENCE-INTERPRETER
TOOL ONLY. The merged Qwen3.5-2B model is NOT running in
Physique Lab, and nothing claims it is. Physique Lab's
Verlet/XPBD labs stay the runtime; qwenGPU would be a slow,
exact checker, not a replacement (no float; 126 words memory;
128 threads max; 10–15 tokens/s; 2B model's own CUDA writing
unreliable at 4/5 first-try — Normal mode with ready-made
kernels is the only mode to rely on, per the README itself).
Useful kernels for Physique Lab, in principle: dot products /
vector adds for bone offsets and retarget math (fixed-point
versions), saxpy / reduce / scan / histogram for pose-track
summaries, matrix products up to 4×4, atomic adds for counting
frames in a pose. What it cannot do today: no floating point
(real jiggle/softbody math is float; fixed-point scaling
e.g. ×1000 with proof not done); a full rig (246–1,111 bones)
does not fit in one launch. Landed by its own job at HEAD 12:
`docs/qwengpu.md` (read back, SHA `6185c69d…`),
`docs/qwengpu-wiring.md`, `tools/qwengpu/qwengpu_reference_demo.py`
(read back, SHA `882a8a41…`; the demo is NOT a model run).
This log push does NOT re-push those paths; it adds them to
`sw.js` ASSETS (they were at HEAD but not cached) — see
"This push / orphan fixes".

### Video batches — Video Physics Motion Study (umbrella term)
Steps: (1) Download (own downloader, yt-dlp + ffmpeg; served
lab cannot run yt-dlp in a browser — CLI is the route);
(2) Watch continuously, pose tracking through the whole clip at
full frame rate (MediaPipe PoseLandmarker Full, ~15 fps, every
2nd frame, 2D image-normalised landmarks); (3) Time-stamped
physics notes in `physique-lab.physics-notes/1` (timing, bounce,
stretch, jiggle frequency/amplitude, contact, weight, holds,
returns); (4) Retarget-ready via the 21-job bone map, labelled
RETARGETED, never claimed embedded. Jiggle caveat, must keep:
skeleton joints do NOT measure soft-tissue jiggle directly —
jiggle notes are hip-centre oscillation + frame checks, to be
driven by Verlet/XPBD jiggle chains on retarget, NOT claimed as
tissue displacement in mm.
Videos 1–14: 8 downloaded + tracked, 6 failed. 1 spine stretch
(Tasha Philips, reel 28926721340333884, 28.77 s, 9,923,567 B,
1080×1920, 30 fps, pose 432, 100%); 2 hip/glute front (makyia00,
reel 28873707832282597, 12.61 s, 5,043,757 B, 1440×2560, 30 fps,
pose 189, 100%); 3 dance jiggle (Calypsodreamsss, reel
1771480213931507, 8.64 s, 2,565,245 B, 1080×1920, 30 fps, pose
130, 98.5% — few frames tracker misses, hip outside 0–1, NOT
real, must filter: clamp 0–1, drop out-of-frame, before
retarget); 4 group step (Step From Anywhere, reel
1488115353190514, 20.00 s, 10,365,312 B, 1080×1920, 30 fps, pose
300, 97.7%, lead dancer only, group NOT separately tracked);
5 hip openers (Aida Ortiz, reel 1011471464799521, 75.94 s,
17,908,234 B, 1080×1920, 29.97 fps, pose 1,138, 100% — split
into per-exercise clips, do NOT use as one 76 s loop); 9 Calypso
Hampton (reel 1882834913126504, 18.07 s, 5,025,436 B,
1080×1920, 30 fps, pose 271, 100%); 10 body-care movements
(Tahilah Carroll, reel 2332075257551227, 10.49 s, 2,039,686 B,
1080×1920, ~27 fps, pose 142, 97.9% — split at movement change,
do not loop as one); 14 Tatiana Isa (reel 2398885673980970,
6.95 s, 853,698 B, 720×1280, 26.05 fps, pose 91, 100%).
FAILED "Cannot parse data" (share, canonical, m.facebook.com/
watch all tried; do NOT retry the same forms): 6 Daphaney
Ramera (reel 1590163615644842), 7 Calypsodreamsss (reel
1264619046745775), 8 hip mobility (Sasha Yogasha, reel
1396628965729038), 11 Melissa Coleman (reel
1129657642937575), 12 Daphaney Ramera (reel 2034997660513504),
13 Daphaney Ramera (reel 1510582674212967). These need a
user-uploaded file or a live-browser download via the parent;
they are NOT usable as animations until a file is supplied.
Videos 15–58 (from the batch result files): 15–34 — 9 downloaded
+ tracked (15, 18, 19, 20, 21, 22, 24, 25, 28), 11 failed;
35–58 — 10 downloaded + tracked (36, 37, 38, 39, 43, 50, 53, 55,
56, 58), 14 failed. Totals across 1–58: 27 tracked, 31 failed,
58 entries. Pose CSVs are tracking data, NOT playable clips —
never list them as playable. One retarget baked:
`kiriko_retarget_v01_spine_stretch` (spine/hips/legs only —
arms need a full-landmark re-track with elbow/wrist drive
before retargets can be called full-body); the v01 GLB in the
mocap job is Workbench/untextured. Retargeted TEXTURED clips
remain owed.
New batches, still running in the video batch job at log time,
NO results yet in this log (do NOT count them): 09:12 — 30
links sent, 28 unique (duplicates `19e7Jx8LVQ` ×2,
`1EbRrrUqCr` ×2), 27 brand new + `1DfGBXvD34` already Video 54
(confirmed, not re-downloaded, not double-counted); 09:14 — 10
links; 09:18 — 6 links sent, 5 unique (`1HZYTF72M8` ×2).
Correction applied 09:16: the job does NOT do share → canonical
as a separate browser step and does NOT go back to the videos
to hit share again — Jay already sent the links; they go
straight into the downloader, canonical only if needed for
reporting. Facebook browser task for Video 2
(`browser-task:6898278c…`) completed 09:57: file already
obtained via the share / Copy link route, no browser download
attempt repeated, no further takeover requested.
Browser route note: three earlier Facebook browser tasks
failed (Video 1, Video 3) or waited for the user (Video 2);
signed-in Facebook menu offers no Download/Save-video control.
yt-dlp is the working route; do NOT restart browser downloads
for reels already handled by yt-dlp.

### Game start flows (landed in THIS push, see below)
Research + patterns + own-code rebuild. Lyra does NOT start
with a character you pick and then play: splash/engine boot →
initial loading (level loads, then the Experience loads
asynchronously; gameplay does NOT start at BeginPlay, it starts
only when `OnExperienceLoaded` fires; waiting players are
spawned then by `RestartPlayer()`) → frontend main menu
(Common UI: Play, Settings/Options, Quit, activatable widgets on
a stack over a frontend level, not the gameplay map) → mode
select (Expanse = team deathmatch, Convolution = control
points; an Experience sets default pawn data + action sets;
picking it queues the async load, it does not start play
instantly) → session/lobby (EOS cross-play in the sample;
travel to the match map, Experience loads) → FIRST THING after
select, in the world: the spawn manager picks a free Player
Start and spawns Manny or Quinn — Lyra's default mannequin
characters — with the pawn data from the Experience, already
holding a weapon, in third person, HUD on; you can move, aim
and shoot immediately. There is no "meet your character"
scene, no maker, no tutorial level in vanilla Lyra — the match
IS the first action, and the first goal is the mode goal.
Answer to Jay's exact question: in vanilla Lyra you don't
select a character at all; you select a mode, wait for
OnExperienceLoaded, and then Manny/Quinn spawns with a weapon
and the match starts. Our game ADDS the character-select step
Lyra lacks (Chimera Phase 1): Boot → live Main Menu (live
idling girl) → live Character Select (live minis) → Play →
tutorial sandbox (move, tap/poke, jiggle react, camera, save
pose) → first sandbox goal → free play. Full doc:
`docs/game-start-flows.md` (landed in this push); lab:
`lab/lab-gamestart.js` ("Game Start", landed in this push);
screenshot `~/workspace/gamestart-push/shots/gamestart.png`
(112 KB) and walkthrough `gamestart-walkthrough.mp4` (88 KB)
are chat-delivery files, NOT in the repo (binaries).

## Corrections found while verifying (plainly recorded)

- C1 — Top-five overwrite, FIXED. The top-five push at
  `8407b5f27231` was based on older files and overwrote the
  consolidation's references in `lab.js` / `index.html` /
  `sw.js` — cache fell back to v29, and boot, clean UI, models
  shim and Madelyn profile caching were unreferenced. The
  restore push at `f23ee68f6694` fixed it: cache back to v30,
  all consolidation references restored, top-five lab kept.
  Verified at later HEADs: cache v30 → v31 → v32 → v33 → v34,
  all references present.
- C2 — HEAD-order correction. Some staging docs quoted
  `6c391857` (full audit) or `f23ee68f` as "current" after
  later jobs had already landed. The verified chain above
  (read from the repo's commit list) is the correct order;
  in particular `cd568c4ce19e` (Clean UI) landed AFTER
  `f23ee68f` (restore) and BEFORE `16a0cb7c84d5` (UI art v2),
  and `35a1510e78c6` (qwenGPU) landed AFTER `214157fdf3c6`
  (expansion) — it was NOT in the brief's "latest known"
  HEAD and was found by re-verifying HEAD immediately before
  this push. This push is based on `35a1510e78c6`, not on
  the stale `214157fdf3c6`.
- C3 — Qhala: served entry vs. file on disk are BOTH true and
  are not a contradiction. `content/models.json` / models-data
  list a served Qhala entry (profile `qhala`, file
  `examples/qhala/Qhala.glb` verified at an earlier HEAD),
  while the full-body and live-minis jobs found NO Qhala
  model file on this VM's disk (workspace phone-GLB folders
  / browser_downloads). A served repo entry does not mean
  the file is on this VM, and a missing VM file does not
  mean the served entry is fake. Until a Qhala file is on
  disk, her card stays "No portrait yet — model file not on
  disk" in the VM-built menus — see the no-lazy-label rule
  in "Still not done".
- C4 — Lae'zel bone count: 417 in the earlier bone-map doc
  vs. 418 skin joints on import of the phone GLB. The 1 extra
  is the `.001` rig object. Do not quote both as one number.
- C5 — Astra "4 AUTHORED clips": corrected in the gap audit.
  The 4 blocks in `astra_animated.glb` are static poses /
  pose-library transitions (3,297 channels, 1–5 keys), NOT
  playable motion clips. The animation library counts Astra
  at 1 AUTHORED idle (root bob only). Pose blocks are poses,
  never clips.
- C6 — Studio Female phone file: its AUTHORED_idle_60 has
  0 skins / 3 nodes / 2 channels — a bob with no skinned rig,
  NOT counted as a character clip.
- C7 — Wolf women's derivative: `wolf_womens_phone.glb`
  carries an AUTHORED_idle_60 header but has 0 skins / 33
  nodes / 1 channel — NOT counted as a skinned clip. The
  werewolf derivative (6,650,388 B, 1 skin) IS counted.
- C8 — Kiriko phone GLBs have 0 morphs by export choice,
  not by format limit. A morph trial GLB (85,019,668 B,
  +116%) carries `extras.targetNames`: body 414 (415 minus
  Basis), lashes 11, brows 11, hair 0 — 436 distinct names.
  Baked + morphs combined was NOT tested. Principled
  conversion (not bake) is the textured phone route; the
  baked GLB is colour-only (no normal/bump/specular/tattoo,
  roughness 0.6 flat, eye-moisture/cornea transparency baked
  flat) and the Principled GLB stays the default.
- C9 — "No model yet" labels: under Jay's no-lazy-label rule
  (AGENTS.md, 2026-11-03), "No model" is NOT a finished
  answer — go get it. A "no file" label is only a temporary
  status while the download is actually running, with the
  exact URL / source being fetched, the download status and
  the next step named. If a URL is dead, say which one is
  dead plainly and recover the URL from Jay's original sent
  links — never guess a URL, never fake a file, never
  substitute another character's render or a generic/AI
  image. Then finish the chain: verify size on disk → load
  original as-is → textured Pass 1 → motion Pass 2 → live
  mini in menu/character select → land docs in repo. A
  download alone is not done. This log records the labels
  as they stood today; the download queue (below) is the
  work that removes them.

## Wiring check at HEAD before this push (orphan / broken-reference audit)

Checked by reading `index.html`, `lab/lab.js` and `sw.js` at
HEAD `35a1510e78c6` (same files as at `214157fdf3c6` for
these three paths; the qwenGPU push changed docs/tools only):
- Lab.order: 32 labs — inspect, jiggle, softbody, fluid,
  ragdoll, face, faceparams, morph, rig, mocap, moveset,
  fight, funnel, autonomic, collection, touch, save, exertion,
  bulge, glbimport, biomech, showcase, originalviewer,
  videodownloader, anatomy, anatomylayers, top5, liveminis,
  allmenus, livemenu, animlib, expansion. Every entry has a
  title in `Lab.titles`.
- Every Lab.order lab's script is loaded in `index.html`
  (70 script tags total, including vendors, cores, shim and
  menus) and cached in `sw.js` (cache `physics-playground-v34`
  at that HEAD).
- ONE boot screen: `lab-boot.js` + art-led `lab-mainmenu-v2.js`
  loaded LAST (after `lab-cleanui.js`); `lab-mainmenu.js`
  (v1) is cached in `sw.js` but NOT loaded in `index.html`
  — intentional fallback file, not a second boot screen.
- Models shim: `lab-models-shim.js` loaded after
  `content/models-data.js` and before `lab.js` — intact.
- Madelyn profile: `content/profiles/madelyn.json` in `sw.js`
  ASSETS — intact.
- Top Five / Anatomy / Anatomy Layers / Live Minis / All
  Menus / Live Menu / Animation Library / Expansion: all
  loaded and cached — intact.
- Orphans found and fixed in THIS push (see below): Game
  Start lab + doc were staged only (not at HEAD); qwenGPU
  docs were at HEAD but NOT in `sw.js` ASSETS.
- No other orphan lab was found in the three checked files.
  A full repo tree listing was not available through the
  connector's read tools, so this check covers
  index/lab-order/service-worker consistency only — it does
  not prove there is no unused file elsewhere in the repo.

## Sibling landings found while this log was being pushed (recorded, not duplicated)

- HEAD 14: `97713d021123d67e7b9b234a1fd668d03618dd9e` — "Game Start
  2026-11-03: Lyra + teardown start flows researched, OUR
  Boot->live Menu->live Select->Play->Tutorial Sandbox->First
  Goal->Free play" — the game-start job's own push. Its
  `lab/lab.js`, `index.html` and `sw.js` at this HEAD are
  byte-identical to this log job's staged Game Start patch
  (verified by diff), except this log job had also added
  session-log / qwenGPU docs to `sw.js` ASSETS (dropped in
  the final push, see below).
- HEAD 15: `e659ef469d56ab19057e679336c5b1b00521850c` —
  "Missing favorites download queue 2026-11-03: no-lazy-label
  rule, 6 URLs recovered verbatim, one-at-a-time queue, docs
  only" — landed `docs/missing-favorites-download-queue.md`
  (SHA `0a90fb4a…`). The six, in queue order, with URLs
  recovered verbatim (never guessed), sizes/licences to be
  re-verified at the page at download time: 1. Qhala
  (favorite #3) — https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/
  — Qhala Blender Upgrade 1.1, AnnoAD, CC BY-NC-SA 4.0
  recorded (earlier check said CC BY-NC 4.0 — re-check),
  111.65 MB .blend vs 1.32 GB rar + 0.8 MB previews —
  DISCREPANCY, verify which files are listed before
  downloading; smallest-first rule, Qhala first (if the page
  lists only the 1.32 GB rar, do Kasumi next and return to
  Qhala). 2. Kasumi — https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/
  — Dead or Alive, Arhoangel / GamePlayerFR, CC BY-NC 4.0,
  334.39 MB. 3. Melanie Hazelton — https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/
  — MsLewd, CC BY-NC-ND 4.0, 339.19 MB. 4. Chun-li Summer —
  https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/
  — lacoux3d, Blender 4.4, CC BY 4.0, Chunli_Summer.rar
  459.87 MB; Summer version ONLY, do NOT substitute Chun
  Li Thick. 5. Conduit — https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/
  — lacoux3d, Blender 4.4, licence to be re-checked (todo
  says NOT STATED), 515.92 MB per MEMORY (todo says NOT
  RECOVERED — verify at page). 6. Daldri — https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/
  — Daldri 2.0, creator/licence not stated, size NOT
  RECOVERED (earlier audits disagree 36.32 MB vs 103.7 MB —
  verify at download); Daldri last because its size is
  unknown. Status for all six: TEMPORARY — download queued,
  step 1 awaiting live-browser download, one file at a time.
  NONE reported dead in that job: SmutBase pages were not
  re-fetched there (text reader returned a policy block for
  smutba.se, NOT retried through another tool; a fetch block
  is not a dead page). Wiring chain per character (a download
  alone is not done): verify size → load original as-is in
  Blender 5.2.0 → textured Pass 1 → motion Pass 2 → phone
  copy GLB (local/device-only) → live mini in menu/character
  select (real live 3D, never a purple-ghost placeholder,
  never a static card as select art) → land docs in repo.

## This push — what it lands, and the orphan fixes in it

Base HEAD, re-verified immediately before pushing:
`e659ef469d56ab19057e679336c5b1b00521850c` (Missing
favorites download queue, cache v35) — NOT the original
base `35a1510e78c6` (qwenGPU, cache v34). The first push
attempt on `35a1510e78c6` failed "Reference cannot be
updated" because the two sibling jobs above landed during
the wait. This job re-verified HEAD, dropped the
already-landed Game Start files and the `sw.js` ASSETS
addition, and pushed only the two new log files below.
Cache stays v35 (docs-only push, no served lab changed);
the session-log docs are repo docs, not served-app cache
assets in this push — the same treatment as teardown docs
originally (docs-only, no cache bump).
New files in this push:
- `docs/session-log-2026-11-03.md` (this file)
- `docs/session-log-2026-11-03.json` (machine-readable twin:
  jobs, HEADs, landed paths, screenshots/videos, limits,
  still-not-done)
- `docs/game-start-flows.md` (Lyra + other games start flows
  + our start flow; staged by the game-start job, NOT at HEAD
  before this push — now landed)
- `lab/lab-gamestart.js` ("Game Start" lab; staged only before
  this push — now landed, `node --check` pass)
Patched in this push (from live HEAD, not replaced with stale
staging copies):
- `index.html` — adds `<script src="lab/lab-gamestart.js">`
  after `lab-expansion.js` (last lab script, same position as
  the game-start staging file; only 1 line differs from HEAD)
- `lab/lab.js` — Lab.order now ends `… livemenu, animlib,
  expansion, gamestart` (33 labs); title added
  `gamestart: 'Game Start'`; `node --check` pass
- `sw.js` — cache v34 → v35; ASSETS add
  `lab/lab-gamestart.js`, `docs/game-start-flows.md`,
  `docs/session-log-2026-11-03.md`,
  `docs/session-log-2026-11-03.json`, `docs/qwengpu.md`,
  `docs/qwengpu-wiring.md`; `node --check` pass
NOT re-pushed (already at HEAD, verified read back):
`docs/qwengpu.md`, `docs/qwengpu-wiring.md`,
`tools/qwengpu/qwengpu_reference_demo.py`, all expansion /
live-minis / anatomy / teardown / top-five files. Re-pushing
them from a different staging directory would risk a stale
overwrite; they are referenced here and added to ASSETS only.
Binaries NOT pushed (snapshot rejects them): all screenshots,
walkthrough videos, portrait PNGs, model GLBs/blends, video
MP4s — chat-delivery / device-only, referenced by workspace
path in this log.

## Screenshots / videos delivered in chat today — inventory

All are chat-delivery files, NOT in the repo. Honest limits
are part of the inventory, not footnotes.

- Anatomy anchor map diagram: `~/workspace/anatomytool-work/anatomy-demo.png`
  (58 KB; diagram, not a model photo)
- Anatomy layers diagram: `~/workspace/anatomy-expansion-work/anatomy-layers-diagram.png`
  (diagram, not a model photo)
- Full-stack UI (superseded menu layer; use clean-boot / v2
  for the shipped menu): `~/workspace/fullstack-ui-push/shots/boot.png`
  (18,681 B), `menu.png` (23,272 B), `select.png` (49,459 B),
  `hud.png` (20,060 B), `settings.png` (15,417 B),
  `pause.png` (14,331 B), `mainmenu-walkthrough.mp4` (81 KB,
  6 s — 6 screenshots concatenated at 1 s each, NOT a live
  tap recording)
- Clean UI: `~/workspace/cleanui-push/shots/clean-boot.png`,
  `clean-menu.png`
- Favorites boot: `~/workspace/favorites-boot-work/shots/01-boot.png`,
  `02-main-menu.png`, `03-character-select.png`,
  `04-models-favorites.png`; `~/workspace/favorites-boot-shots/boot-screen.png`,
  `main-menu.png`, `character-select.png`, `models-favorites.png`,
  `pond-model-portrait.png`, `pond-model-landscape.png`,
  `lab-picker.png`, `walkthrough.mp4` (128 KB, 6 s, 10 fps —
  step-held walkthrough from real screenshots, NOT a smooth
  60 fps screen recording)
- UI art v2: `~/workspace/ui-art-work/shots-v2/boot.png`
  (168 KB), `menu.png` (150 KB), `select.png` (85 KB),
  `hud.png` (22 KB), `settings.png` (22 KB), `pause.png`
  (20 KB), `mainmenu-v2-walkthrough.mp4` (81 KB, 6 s,
  screenshots stitched, NOT a live tap recording);
  `~/workspace/ui-art-v2-push/shots/` (same set, landing copy)
- Character cards (portrait fallbacks, NOT select art):
  `~/workspace/ui-art-work/cards/kiriko_card.png` (1.2 MB),
  `kiriko_card.mp4` (53 KB), `adri_card.png` (4.5 MB,
  Workbench render, NOT Cycles), `jessy_card.png` (1.3 MB,
  Cycles)
- Live minis demo: `~/workspace/live-minis-push/shots/live-minis.png`
  (390×844 headless-Chrome capture of the demo page — figures
  are animated CSS placeholders, NOT a live 3D render; Jay
  rejected purple ghost placeholders; real minis are loaded
  3D models, per the live-menu rule)
- Full-body demos: `~/workspace/fullbody-demos/kiriko/kiriko_pass1_fullblend.png`
  (1080×1080, Cycles, textured, hair/eyes on),
  `kiriko_pass1_tpose.png` (480×480, Cycles 8 samples),
  `kiriko_pass2_motion.mp4` (480×480, 3.1 s, AUTHORED_LIFE),
  `~/workspace/fullbody-demos/laezel/laezel_pass1_tpose.png`
  (phone copy, dark clay — NOT a textured showcase),
  `laezel_pass2_realclip.mp4` (480×480, 3.2 s, real clip,
  pixel-diff proof)
- Top Five lab controls: `~/workspace/top5-study-push/top5-demo.png`
  (390 px, headless Chrome, controls only, NOT a live model
  render)
- Game start: `~/workspace/gamestart-push/shots/gamestart.png`
  (112 KB), `gamestart-walkthrough.mp4` (88 KB) — chat
  delivery only, NOT in the repo

## Still not done — Muse-side work, no homework list

Condensed from the full gap audit (`~/workspace/gap-to-100-audit-2026-11-03.md`,
73 items: 15 DONE, 27 PARTIAL, 31 NOT DONE at its HEAD
`9fbe6dda…`; this log does not re-count it — the audit file
itself is the count, and later landings above move several
of its PARTIAL items forward without changing its numbers).
Priority order: favorites first.

- Models: Qhala, Daldri, Conduit, Melanie Hazelton, Kasumi,
  Chun-li Summer — no file on disk at last check. Under the
  no-lazy-label rule these are NOT finished by labelling
  them "No portrait yet": download them (one file at a time,
  SmutBase never parallel, from Jay's sent URLs / the repo's
  all-URLs todo and retry queue — never guessed URLs), then
  verify size → load original as-is → textured Pass 1 →
  motion Pass 2 → live mini → land docs. A download alone
  is not done.
- Adri: file on disk, Workbench card only; Pass 1 (Cycles or
  labelled Workbench) + Pass 2 motion not run in the
  full-body job. Jessy 2.0: file on disk, Cycles card only,
  7 actions all 0 frames, no body clip — bake a real body
  clip (AUTHORED idle at minimum, retargeted when a video
  is ready). Kiriko: served presence missing (no models-data
  entry at full-audit HEAD, so `loadProfileFor` never runs
  for her on a hosted visit); jiggle chains NULL, not
  invented; a real clip is owed (source .blend has 0 actions).
  Lae'zel: moving, but phone copy untextured (dark clay) and
  device-only; re-prove a textured showcase from the original
  .blend with textures linked; frames 151–501 in a phone GLB
  owed.
- Per-character jiggle tuning: shared defaults live
  (Verlet 60 / 1.4 / −9.8, XPBD 12 / 0.12 / 0.8), tuning NOT
  done. Wiggle bake on a real character: proved on a 5-bone
  test chain only. Workaround in use: Lab Verlet/XPBD +
  AUTHORED lag/settle keyframes, labelled as such.
- Videos as animations: 27 tracked videos (1–58) are pose
  CSVs, NOT playable clips. Bake retargets for every tracked
  video (full-landmark re-track for arms first); retargeted
  TEXTURED clips owed (v01 GLB is Workbench/untextured).
  New batches (27 + 10 + 5 unique) still running, no results
  yet at log time. 6 failed videos (1–14: 6, 7, 8, 11, 12, 13)
  + 25 failed videos (15–58) need a user-uploaded file or a
  live-browser download via the parent — do NOT retry the
  same failed yt-dlp forms.
- Animation library: inventory, not yet a served library
  with playable clips past root-bob idles; 7 characters with
  0 clips, 11 found-but-not-counted blocks (poses, prop
  actions, unverified headers). The `lab-animlib.js` lab
  landed at HEAD 11 is the wrapper; growing it past
  root-bob idles is the work.
- Live menu / live minis on a real device: live-browser tap
  video and real-phone test NOT done (generic subagents
  cannot operate a live browser; headless screenshots only).
  Parent delegates a live 390×844 check + real-phone test.
  Menu v2 vs. boot menu on the live build: the live HEAD
  loads both `lab-boot.js` and `lab-mainmenu-v2.js` (v2 last);
  which menu the user actually sees first on the deployed
  build needs that live check — not claimed here.
- Deployed live link: NOT verified. Repo deploys via
  Cloudflare Pages project `physics-playground-pwa` (NOT
  GitHub Pages; the GitHub connector has no Pages operation).
  No URL is guessed here; read it back from the Cloudflare
  workflow run / dashboard, verify it loads (Lab tab, Lae'zel
  Biomechanics / Original Viewer / Video Downloader / Anatomy
  / Game Start labs listed) before reporting it as live. A
  live link alone will not load device-only favorites
  (Adri, Kiriko, Daldri, Conduit, Melanie, Kasumi, Chun-li
  Summer) or Lae'zel's device-only GLB.
- Unreal / Lyra: skeleton only (`Lyra.uproject`,
  EngineAssociation 5.8, no Content — Epic design,
  Launcher/Fab only; `PhysiqueLabMobile.uproject` skeleton
  only, "not compiled, not run in Editor", Lyra Content NOT
  shipped, UE-Only licence). Game project name NOT confirmed
  (PhysiqueLabMobile is a candidate only). Unreal Editor
  5.8.4 download was 0.4 / 37.1 GB in Jay's screenshot on
  2026-11-02 — progress only from Jay/download-manager
  evidence; if the signed link expired, ask Jay for a fresh
  link from his own signed-in browser, do NOT restart the
  Epic CAPTCHA loop in Muse's browser. Editor cannot run on
  this VM (7.7 GB RAM vs. 16 min / 32 rec, no GPU/Vulkan).
  Free headless GPU routes (Colab/Kaggle) documented, no
  account/build/purchase made.
- Downloads queue: all-URLs todo — 200 entries, 28 downloaded
  in some form, 172 not yet (13 failed + 159 not started),
  49 URLs recovered verbatim, 151 NOT recovered, plus 77
  whole-batch slots (I 11 + L 60 + M 6) not counted in the
  200. Permanent checklist: 88 total / 3 done (PC-001,
  PC-025, PC-084) / 85 remaining (counts corrected, no item
  status changed by the fix). Work one file at a time,
  smallest first, never parallel on SmutBase.
- Props / environments: props listed (first 15, adult 30, 20
  truly new anal/rectal of 30 searched), local phone GLBs
  exist for some props as prop rigs, not wired collection
  items; 3 starter-kit placeholder OBJs exist (scripts NOT
  RUN / NOT TESTED — placeholders are NOT finished props).
  Environments: 10 SmutBase environments listed, none
  downloaded; Infected_Heart subset named (use only Boxing
  Ring / Concert Stage / Sandy Beach / Stony Beach; Mucki's
  House is Cinema4D, excluded from the Blender lane).
- Face system: served face / faceparams / morph labs exist;
  spectrum plan exists (FACS 46 AUs, ARKit 52 sliders,
  MediaPipe capture path, slider calibration, per-key
  clipping tests at 1.0/1.5/2.0) — NOT applied to a real
  model yet, clipping tests NOT run, MediaPipe capture path
  NOT wired. One photo gives front-only likeness — a true
  scan needs 50–150 photos or a depth walk-around; do not
  claim otherwise.
- Fight / moveset: 2,079 Western Heart moves in the repo,
  fight + ragdoll labs exist; NO named move has been shown
  retargeted to a new model; top-five fight HUD is a sample
  frame row only (startup 8, active 4, recovery 12, on-hit
  +2, on-block −3 — labelled sample, NOT a commercial move).
- Gesture merge: demo exists (`lab/gesture-vr-demo.html`,
  stand-in only) with the claim rule (a lab claims a gesture
  by returning true from `onPointerDown`); at full-audit
  HEAD it was NOT in Lab.order or `sw.js` ASSETS — not
  re-checked at v35 in this log, treat as still unmerged
  until a read proves otherwise.
- AnatomyTOOL June 2025 zips: still NOT downloaded (network
  block in the earlier job); Z-Anatomy predecessor used.
  Female pelvic organ meshes: NOT downloaded or measured;
  proxies + Visible Human Female lower-limb counts only.
  OpenSim / FEBio / SOFA solvers: NOT bundled or run;
  patterns + published numbers referenced only.
- 154-repo pull-in map: NOT delivered (8 named repos +
  GRE + Marie/Chica/Yukigatr findings only, from the audit).
  Steam: library names only, Skyrim SE only of 10 named
  games verified owned on Steam; other 9 are Jay-stated,
  NOT verified; Steam pull-in browser task blocked on Steam
  Guard, then errored — if Jay sends a current code, start
  a FRESH audit (old task dead), do not guess a code.
- qwenGPU: merged model NOT run here (VM 7.7 GB RAM vs.
  ~16 GB needed for `just build`; reference-interpreter demo
  only, 3/3 PASS per its job's commit message). Fixed-point
  scaling proof for float physics NOT done. It is a slow,
  exact checker candidate, NOT a 60 fps runtime replacement.
- Standing limits, all day: private only; no paid purchases;
  no CAPTCHA solver/bypass; no public repo for model files;
  no commercial game files/code/art, no decryption or
  extraction of protected files, no leaked/ROM material;
  no reverse-engineering Prisma 3D (Prisma-like tap/rotate/
  pinch built from public UX patterns only); no
  second-guessing of Jay's private-use statements.

## How to use this log

- To find a job: search this file for its name (e.g.
  "Teardown", "qwenGPU", "Live minis").
- To verify a HEAD: read it back with the GitHub connector
  (`list_commits`, then `get_file_contents` at that SHA) —
  do not trust this log alone if a later push has moved HEAD.
- To continue: pick from "Still not done" in priority order
  (favorites first), land each finished item with a HEAD
  re-check first, and append a dated entry here — do not
  rewrite history in this file, append to it.
