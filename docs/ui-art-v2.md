# Physique Lab menus v2 — art-led, not words-and-boxes

Jay feedback 2026-11-03 ~08:49 CST, on the boot screenshot: menus were just words
and boxes, terminal-script look, no images, no characters visible, no art or real
UI layout. Instruction: stop hand-tooling menus, pull in and wire up stuff that's
already made, from top-level industry-standard stuff.

## What changed in v2 (lab-mainmenu-v2.js, own code)

- Boot: full-bleed real character render as the background (Kiriko, original),
  dark gradient scrim, big title, one big art button "Tap to start".
- Main menu: same hero render behind, icon buttons (Play, Character Select,
  Studio/Maker, Settings, Save/Load), bottom icon nav bar (Menu, Characters,
  Lab, Collection, Settings) — the layout pattern of Fortnite/Sims/Skyrim/GTA/
  Koikatsu menus, patterns only, never their files/art/code.
- Character Select: hero portrait panel on top + a 2-column card grid. Every
  card shows a real render where one exists. Favorites order: Adri, Kiriko
  (original), Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0, Kasumi,
  Chun-li Summer.
- HUD: portrait thumbnail (circle, blue ring), gradient health + energy bars,
  icon pause button, plain hint line. No debug dump on screen.
- Settings / Pause / Save-Load: same hero-backed panels, big buttons, no
  terminal layout. Technical detail, if any, goes in one collapsed section,
  closed by default — never as the main view.

## UI kits — licence per item, verified

- Kenney UI Pack (kenney.nl/assets/ui-pack) — CC0, 430+ buttons/panels/sliders,
  verified on the Kenney page and on OpenGameArt (CC0, uploader Kenney).
  DOWNLOAD BLOCKED in this job: Kenney's direct zip links return 403
  (hotlink protection) from this VM, and the OpenGameArt file link is not
  exposed in the page text fetch. No Kenney PNG was obtained, so no Kenney
  PNG is claimed as used. The pack is documented here as the next pull-in
  for a parent/root browser download (Kenney donation page, then "Continue
  without donating"), and the v2 layout uses 9-slice-style panels that accept
  those PNGs as drop-in replacements (panel/button/border slots in CSS).
- Maaack Godot Game Template — MIT, verified in the previous full-stack job —
  menu/options/pause/save shell structure, adapted to web. No logo files used.
- gohud — MIT, verified in the previous full-stack job — phone HUD / tab-bar
  pattern, adapted to web.
- Godot 4 UI — MIT engine — layout structure only, future Godot lane.
- Three.js — MIT — viewer pattern (not used in the menu layer itself).
- Commercial games (Fortnite, Sims 4, Skyrim SE, GTA V, Koikatsu Party) —
  PATTERN ONLY. No files, art, code, or assets from them were pulled, copied,
  or presented as ours. Jay's private-use statement does not change what
  Muse itself copies — see parent conversation. Lyra (mhvnsnt/Lyra, UE-Only)
  remains the only starter base built on, in Unreal only, never in the PWA.

## Character cards — which render, source file

- Kiriko (original) — ~/workspace/kiriko-full-here.png (1.2 MB, 1080x1080),
  Blender 5.2 Cycles render from the real Kiriko Blacked.blend + textures/
  (169 MB), hair/eyebrows/eyelashes/eyes/features on. Used as boot hero,
  menu hero, select hero, HUD portrait. Also kiriko-full-here.mp4 (orbit video).
- Jessy 2.0 — renders/jessy_card.png (1.3 MB), Blender 5.2 Cycles 32 samples
  CPU render from the real Jessy_v2.blend, camera fitted to the combined
  character bbox (first attempt cropped to lower body; fixed by fitting to
  all character meshes, height only). One creator texture path missing in
  the download (skin normal map on the creator's machine) — render still
  completed, noted in jessy2.log.
- Adri — renders/adri_card.png (4.5 MB), Blender 5.2 Workbench RENDERED
  shading render from the real Adrii_v5.2.blend (extracted from
  Adrii_v5.2.rar, 340 MB, unrar, local only). Cycles kept dying on Adri's
  Daz materials in this VM (EGL init, no output), so Workbench was used —
  labelled as a Workbench render, not a Cycles textured render. First
  attempts framed only feet (largest-mesh fit picked Hair 2, 84,084 polys)
  and then a tiny full figure (ground disc inflated the bbox); fixed by
  fitting to combined bbox, height only. Full character, hair/eyes/outfit on.
- Qhala, Daldri, Conduit, Melanie Hazelton, Kasumi, Chun-li Summer — NO
  render, because NO model file for any of them is on this VM's disk
  (searched browser_downloads, local-models, real-model-demo-v2). Their cards
  show a large "?" panel labelled "No portrait yet — model file not on disk"
  and are NOT playable. No generic substitute, no AI image, no other
  character's render reused as theirs. That is the honest gap: those six
  portraits appear only once their model files are downloaded.
- Lae'zel — not a favorite-list card; her real clip lives in the Biomechanics
  lab. Her 675 MB blend was not re-rendered here (OOM risk, and Kiriko/Jessy/
  Adri already prove the card pipeline).

## Landing (parent-side push; this worker has no GitHub push tool)

- Base HEAD at staging time: 6c391857de9821c6a5a9f25248a83a4dc2fd11e8 (audit
  HEAD; re-verify before pushing, do NOT push stale).
- Staging: ~/workspace/ui-art-work/lab-mainmenu-v2.js,
  ~/workspace/ui-art-work/demo-v2.html, ~/workspace/ui-art-work/docs-ui-art-v2.md,
  shots in ~/workspace/ui-art-work/shots-v2/.
- To land (text only): add lab-mainmenu-v2.js to the repo (replacing
  lab-mainmenu.js as the active menu, keeping v1 as a fallback file),
  add its script tag after lab-videodownloader.js in index.html, add it to
  sw.js ASSETS, bump cache v27 -> v28. Portrait PNGs are NOT pushed via
  snapshot (binaries rejected) — in the repo they are referenced at
  content/portraits/<name>.png and must be loaded from device / a binary
  route (Release/LFS) before the served menu shows them; until then the
  served menu falls back to the "No portrait yet" card for that character.
- Known gaps to fix before landing (from the full-stack job, still open):
  (1) MODELS_DATA bare-array vs .models-object mismatch in lab.js;
  (2) Madelyn profile entry not in sw.js ASSETS. Do not land a broken Lab list.
- Video: shots-v2/mainmenu-v2-walkthrough.mp4 is the new screenshots
  concatenated (1 s each, 6 s total), NOT a live tap recording — live tap needs a
  parent/root live-browser delegation.

## What remains not done (Muse-side workaround, no homework)

- Kenney PNGs not downloaded (403) — documented pull-in above, not faked.
- Six favorite portraits missing (no model files on disk) — labelled, not faked.
- No live-browser tap video, no real-phone test — headless screenshots only.
- No served model render in the menu screenshots — portraits are Blender
  renders of real model files, labelled as renders, not live app renders.
- Daldri/Conduit/Melanie/Kasumi/Chun-li Summer characters, life-sim screens,
  and a full fight HUD remain "not wired yet" / pattern-only, not done.

## Landing addendum — actually landed 2026-11-03 (v2 landing job)

- Base HEAD re-verified at landing time: cd568c4ce19e01a7ebd4aec402213016e622ea5f (Clean professional UI, cache v30) — NOT the audit HEAD quoted in the staging doc above. Do not push stale on top of it.
- Cache: v30 -> v31.
- Script placement, corrected from the staging note: lab-mainmenu-v2.js is loaded LAST, after lab-cleanui.js, not immediately after lab-videodownloader.js. Reason: both the shipped boot overlay (lab-boot.js) and v2 use position:fixed z-index 9999, so the later-appended overlay is the one on top. Loading v2 after videodownloader but before boot would bury v2 under boot and v2 would never be seen as the active menu. Last placement is what makes v2 the active menu.
- v1 fallback: lab/lab-mainmenu.js (full-stack v1, 13,037 bytes) is pushed as a fallback FILE only — it is cached in sw.js but NOT loaded in index.html. Active menu = v2. The shipped boot (lab-boot.js), clean UI (lab-cleanui.js), models shim (lab-models-shim.js), and Madelyn profile (already in sw.js ASSETS at base HEAD) all stay loaded/cached.
- Top Five restore, found during landing: base HEAD cd568... listed top5 in Lab.order but had dropped the lab-top5.js script tag and sw.js asset (file itself still present at HEAD, SHA c94ed34818234fd0250e60f3d321293a1e5ebd94). This push restores both references, so the Top Five Systems lab is referenced again.
- Portrait PNGs: NOT pushed (snapshot rejects binaries). Served menu references content/portraits/<name>.png (adri_card, kiriko_card, jessy_card) with device/binary-route fallback; characters with no portrait show the "No portrait yet" card, as in the v2 code.
- Previously open gaps (1) MODELS_DATA mismatch and (2) Madelyn profile not cached are already fixed at base HEAD (shim loaded, Madelyn in ASSETS) — not re-fixed here.
