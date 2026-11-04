# Top Five Systems Study — 11 categories, 5 each, torn down as systems, wired in our own code

Jay order 2026-11-03 ~08:53 CST. Plain words first: this is a study of HOW the best games work, rebuilt in Physique Lab's own code. It is NOT a copy of their files, code, or art. Nothing here was decrypted, extracted from a protected game file, or taken from a leak or ROM. Where a piece can only be had by extracting a commercial file, it is marked PATTERN-ONLY with a rebuild spec, not claimed as copied.

How to read each category: Top 5 (what each does best) → Teardown (inputs → process → outputs, timing) → What Physique Lab had → What was missing → What is wired now (this job) → What stays pattern-only.

Favorites order used everywhere: Adri, original Kiriko (SultryRenders, NOT curvy), Qhala, Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi, Chun-li Summer.

## 1. Main menus / boot
Top 5: (1) Fortnite — mode select, locker, settings, party, all in one front end, fastest time-to-play. (2) God of War Ragnarök — clean, large text, deep accessibility settings, resume first. (3) Elden Ring — spare, atmospheric, continue/new/settings, no clutter. (4) Genshin Impact — phone-first, big cards, daily/collection front and centre. (5) Lyra Starter Game (Unreal sample, Jay's own fork) — Common UI front end, mode select Expanse/Convolution, session/lobby, pause, results.
Teardown: Boot logo (1-2 s) → press start → main menu (max 3 levels deep, Continue/Play first, Back always visible) → mode/character → loading (progress + tips) → game → pause (Resume first, instant <100 ms) → results → menu. Data: menu state stack, settings profile, save list. Timing: menu transitions <200 ms or they feel broken.
Had: no boot screen, opened straight into Models, bottom tabs only. Missing: boot, Play/Character/Studio/Settings menu, pause, save list. Wired now: lab-mainmenu.js (previous job) + this lab's Save/Studio buttons. Pattern-only: Fortnite/Lyra art, logos, music.

## 2. Character select / maker
Top 5: (1) Sims 4 Create-A-Sim — face/body sliders, presets, randomise, lighting preview. (2) Cyberpunk 2077 — deep face, body, voice, background, preview in neutral light. (3) Baldur's Gate 3 — race/class/origin first, then face, then voice, clear summary. (4) Dragon's Dogma 2 — body proportions change speed/stamina, not just looks. (5) Koikatsu Party Maker — anime sliders, personality, outfits, cards saved as shareable files (pattern only, game files never used).
Teardown: Pick base → sliders (each slider = one named morph, 0-1, live preview) → preset → randomise → rotate preview (drag) → zoom face/body → confirm → save card (name, sliders, outfit). Data: morph name, value, outfit id, pose id. Timing: slider preview must be instant, no re-load per slider.
Had: model list, no maker sliders, no favorites-first select. Missing: favorites-first select, morph sliders in one place, save card. Wired now: mainmenu Character Select (favorites-first) + Morph lab link + this lab's pose/save. Pattern-only: Sims/Cyberpunk morph sets, Koikatsu cards.

## 3. HUD / health / energy / timer
Top 5: (1) Street Fighter 6 — mirrored health, damage trail, super segments, timer centre, round markers. (2) Mortal Kombat 1 — health, meter, timer, announcer callouts, K.O. states. (3) Apex Legends — segmented shield/health, ping, inventory compatibility at a glance. (4) Elden Ring — minimal bars top-left, delayed damage, boss bar bottom-centre with phase dots. (5) Fortnite — health/shield, materials, map, kill feed, all fade when idle.
Teardown: State (health, stamina, meter, timer) → bar fill = value/max, damage trail = old value shrinking over ~0.5 s → colour shift at low health → centre timer counts down at 60 fps → round end triggers announcer + results. Timing: HUD updates every frame, no layout shift.
Had: brand + scene name top bar only, no game HUD. Missing: mirrored health, timer, stamina, combo, frame data. Wired now: this lab's Fight HUD section (health, stamina, timer, combo, sample frame data). Pattern-only: commercial HUD art, announcer audio.

## 4. Camera (orbit, follow, first/third person, photo mode)
Top 5: (1) God of War (2018) — over-shoulder follow, no cuts, damping, look-ahead. (2) Spider-Man 2 — traversal camera, speed FOV, photo mode with filters. (3) Red Dead Redemption 2 — cinematic camera, photo mode, letterbox. (4) Ghost of Tsushima — photo mode, wind/time controls, minimal HUD toggle. (5) Blender / Prisma-style orbit viewer (pattern only for Prisma, own code for ours) — drag rotate, pinch zoom, pan, auto-fit.
Teardown: Input (drag/pinch/stick) → target (character bone, usually head/chest) → offset (distance, height, angle) → damping (0.5-2 s smoothing, LateUpdate after movement) → collision (pull in when blocked) → output (position + look-at). Photo mode: freeze time, hide HUD, grid, focal length, capture. Timing: camera must never jump one frame behind movement.
Had: OrbitControls drag/pinch/pan, auto-fit, lights check. Missing: named camera modes, follow/third/first, photo mode label. Wired now: this lab's camera mode picker (orbit/follow/third/first/photo, with what each does, viewer unchanged). Pattern-only: Cinemachine/Black Eye paid camera code, commercial photo filters.

## 5. Life-sim (needs, schedule, relationships, inventory, house)
Top 5: (1) Sims 4 — 6 needs, emotions, sentiments, neighborhood stories, gallery. (2) Stardew Valley — day clock, energy, skills, gifts/relationships, farm/house, saves. (3) Animal Crossing: New Horizons — real-time clock, collection, house, island, visits. (4) Tomodachi Life — Mii personality, apartment, friendships, dreams, check-ins. (5) inZOI — life-sim with deep maker, city, jobs, relationships (example only, ownership not claimed here).
Teardown: Clock ticks (game hour = real seconds, pause/speed) → needs decay at tuned rates (sleep 8h, meals 3/day) → objects advertise what they fix (bed +energy, food +hunger) → utility score picks highest need → relationship = two tracks (friendship, romance, -100 to +100, decay daily, events add tokens) → inventory = item, count, use effect → house = rooms, objects, placement grid. Timing: needs update per game minute, relationships per interaction/day.
Had: save lab only, no needs/clock/relationships/inventory in one place. Missing: all of it as a playable loop. Wired now: this lab's Life section (6 needs, day clock, Eat/Rest/Talk, relationship 0-100, unlock note). Pattern-only: Sims object library, Stardew crops/farm code.

## 6. Fight / moveset / frame data
Top 5: (1) Street Fighter 6 — Drive system, frame data in training, modern/classic controls. (2) Tekken 8 — 3D movement, heat, frame data, replay. (3) Mortal Kombat 1 — Kameo assists, meter, fatalities as finishers (pattern only). (4) Guilty Gear Strive — rollback, tension, burst, training frame meter. (5) Super Smash Bros. Ultimate — stocks, percent, knockback, stage hazards.
Teardown: Input (button + direction, buffered ~5 frames) → move (startup frames: cannot hit yet; active frames: hitbox live; recovery frames: cannot act) → hit (damage, knockback, hitstun) → on-hit/on-block advantage in frames → combo if next startup < remaining hitstun → meter gain per hit/block. Timing: all at 60 fps, 1 frame = 16.7 ms. Data: move name, startup, active, recovery, damage, on-hit, on-block.
Had: moveset lab + fight lab + 2,079 own moves (re-implemented data, per prior audit). Missing: mirrored HUD + frame table in one view, combo counter. Wired now: this lab's Fight HUD + sample frame row. Pattern-only: commercial move lists, character rosters.

## 7. Physics / jiggle / softbody / ragdoll
Top 5: (1) BeamNG.drive — soft-body cars, nodes/beams, deformation. (2) Unreal Chaos — cloth, destruction, ragdoll, vehicles, in-engine. (3) Blender — cloth, softbody, rigid body, baked simulations. (4) Rapier (open, MIT/Apache) — fast rigid/soft physics, already used in Lab. (5) Garry's Mod / Source ragdoll — poseable ragdolls, constraints, props (pattern only).
Teardown: Input (poke impulse, gravity, wind) → solver step (Verlet rope: position + velocity + constraint; XPBD: stiffness, damping, pressure, volume target; ragdoll: joints with limits) → 60 steps/s → output (bone offsets, mesh deformation). Timing: fixed 60 Hz, substeps for stiff chains. Data: chain bones, stiffness, damping, gravity, rest length.
Had: Verlet jiggle, XPBD softbody, Rapier ragdoll labs, defaults 60/1.4/-9.8 and 12/0.12/0.8. Missing: one place showing defaults + poke + chain choice together. Wired now: this lab's Physics section (defaults, jiggle/damping sliders, link to Jiggle lab). Pattern-only: BeamNG/Chaos solvers themselves.

## 8. Animation / mocap / retarget
Top 5: (1) Mixamo — free clips, auto-rig, FBX, retarget required. (2) Rokoko Studio — video mocap, clean-up, foot lock, retarget presets. (3) Move AI — phone/cloud mocap, multi-camera. (4) Unreal IK Rig + Retargeter — chains, retarget pose, one rig reused across same skeleton. (5) Blender NLA + Rigify — actions per clip, strips, blend, loop, bake to DEF bones only for phone.
Teardown: Source clip (FBX/BVH/.vrma) → fix units/axes (BVH often cm, scale 0.01) → match rest pose (T/A) and bone rolls → map by name/chain (21-job universal map) → copy rotations for all bones, location only for root/hip → bake with visual keying → clean foot slide/jitter → loop check (first = last pose AND velocity). Timing: 30/60 fps source, baked at target fps.
Had: Lae'zel real clip 1-501, mocap lab, video pose CSVs 1-14 (8 tracked), retarget-ready map. Missing: one lab tying clip choice + retarget + bake together. Wired now: this lab points to Mocap + Rig labs; retarget bake itself is NOT claimed here (it needs a loaded model + a clip, per the video batch job). Pattern-only: Mixamo/Rokoko clip libraries.

## 9. Face / expressions / eye gaze / blink
Top 5: (1) MetaHuman (Unreal) — high-detail face, 100+ controls, live link. (2) Cyberpunk 2077 — face scan + animation, lip sync. (3) Baldur's Gate 3 — performance capture, expressive dialogue faces. (4) Live Link Face / ARKit-52 — 52 named blendshapes, phone capture, free receiver patterns. (5) MediaPipe Face Landmarker (open) — 468/478 face points, blink, gaze, iris, on-device.
Teardown: Input (camera, audio, slider) → landmarks/blendshapes (eyeLookUp, jawOpen, tongueOut, brow, cheek, mouth) → intensity 0-1 per channel → blend with blink (every 3-6 s, 150 ms close) and gaze (target point, saccades) → decay back to neutral (0.5-2 s) → output (morph weights or bone rotations). Timing: face at 30-60 fps, blink must not freeze other channels.
Had: face lab, faceparams lab, ARKit-52 sliders, expression spectrum research. Missing: blink/gaze/intensity in one clean panel. Wired now: this lab's Face life section (blink on/off, gaze toward/away, intensity 0-1). Adult-mature note: in consensual adult framing, the same intensity slider, with comfort/energy, is how closeness changes expression, breathing and warmth — system numbers only, no graphic detail in docs or code. Pattern-only: MetaHuman faces, commercial capture data.

## 10. Studio / pose / camera / lights / props
Top 5: (1) Koikatsu Studio — multi-character, camera paths, timeline, props, lighting (pattern only). (2) Honey Select 2 Studio — pose, lights, camera, props, render (pattern only). (3) Blender Studio / Pose Library — one-frame pose assets, asset browser, lighting rigs. (4) Unreal Sequencer — cinematic timeline, cameras, lights, takes. (5) VRM Posing Desktop — VRM poses, loops, props, backgrounds, video export.
Teardown: Pick character(s) → pose (FK/IK, hand/foot targets, contact frames first) → place props (position, rotation, scale, parent) → camera (position, focal length, path keyframes) → lights (key/fill/rim, colour, intensity) → timeline (keyframes, loop, blend) → capture (photo/video). Timing: pose first, camera second, lights last; loops must match start/end.
Had: morph, rig, capture labs, pose library research. Missing: one studio panel (pose + light + save together). Wired now: this lab's Studio section (pose labels stand/sit/lean/dance/lie, light slider, save setup). Pattern-only: Koikatsu/HS2 studio files, Unreal Sequencer projects.

## 11. Save/load / collection / settings
Top 5: (1) Stardew Valley — multiple saves, farm summary, backup. (2) Sims 4 Gallery — shareable households, lots, rooms, collections. (3) Fortnite Locker — outfits, emotes, wraps, loadouts, favourites. (4) Elden Ring settings — display, audio, controls, accessibility, HUD scale/opacity. (5) God of War Ragnarök accessibility — ~60 options, per-element presets, narration, high contrast.
Teardown: Save = character + sliders + pose + settings + time, versioned schema (physique-lab.save/1) → list (name, date, preview) → load (validate, reject invalid) → delete → collection = owned items, favourites, filters, search. Settings = quality, sound, subtitles, hints, HUD scale, applied live, confirm-revert for display. Timing: save must be instant (<200 ms), load must not lose the previous save.
Had: save lab, mainmenu saves, settings in mainmenu. Missing: collection view + settings in the same systems lab. Wired now: this lab's save setup list + settings link via mainmenu; collection lab already exists as a separate lab. Pattern-only: Sims Gallery / Fortnite Locker art and accounts.

## Missing → wired table (this job)
| Category | Was missing | Wired now (own code) | Still pattern-only |
|---|---|---|---|
| Menus/boot | Boot, menu, pause, save list | mainmenu lab + this lab | Commercial art/music |
| Character/maker | Favorites-first select, maker in one place | mainmenu select + Morph link | Commercial morph sets |
| HUD | Mirrored health, timer, stamina, combo | This lab Fight HUD | HUD art, announcer audio |
| Camera | Named modes, photo label | This lab camera picker | Paid camera code |
| Life-sim | Needs, clock, relationships | This lab Life section | Sims objects/crops |
| Fight | HUD + frame table together | This lab Fight HUD | Commercial move lists |
| Physics | Defaults + poke in one place | This lab Physics section | BeamNG/Chaos solvers |
| Animation | Clip + retarget + bake together | Mocap/Rig labs linked; bake NOT claimed here | Clip libraries |
| Face | Blink/gaze/intensity together | This lab Face life | MetaHuman faces |
| Studio | Pose + light + save together | This lab Studio section | Studio scene files |
| Save/collection | Save in systems lab | This lab save list | Gallery/Locker accounts |

## What was NOT done (and why, plainly)
- No commercial file, code, or art was copied, decrypted, or extracted. "Decrypt them" in Jay's order is NOT done for protected game files — decryption of a protected file to extract its code is the same copy step Muse will not do. Teardown here means studying behaviour and rebuilding it, which is what is wired above.
- No retarget bake is claimed in this lab alone — baking needs a loaded rigged model plus a source clip, which is the video batch job's work, not a button press in a text lab.
- No live-browser or real-phone check of the new lab — generic subagents cannot operate a live browser. Workaround: JS syntax check + JSON validation + served-file patch verification; parent delegates a live check after publishing if wanted.
- No deployed URL is guessed. Cache v28 → v29 in this push; the deployed URL must be read back from the Cloudflare workflow run / dashboard by the parent, as in prior jobs.
- Private only, no paid purchases, no CAPTCHA solver/bypass, no public repo for model files, no commercial game files/binaries, no leaked material.
