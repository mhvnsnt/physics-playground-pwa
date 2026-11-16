# Lyra / PWA delivery report — plain language, honest scope

**For the parent to push. This subagent did NOT push to GitHub.**
All files below are in `~/workspace/hold-none-work/lyra/` (PWA also mirrored
in `~/workspace/hold-none-work/lyra-pwa/`), ready for the parent to push.

## What is in this delivery

### Unreal lane — plan + skeleton, NOT a running Editor build
- [lyra-ui-inventory.md](sandbox://workspace/hold-none-work/lyra/lyra-ui-inventory.md) — complete inventory: front-end flow, 15 screens (S1–S15), Common UI widgets, Enhanced Input actions, Game Features (ShooterCore, ShooterMaps, TopDownArena, ShooterExplorer, ShooterTests, LyraExampleContent + our PL_*), Manny / Quinn as demo pawns only. **Character select is NOT in vanilla Lyra — the wheel is ours, said plainly in the file.**
- [lyra-5.8-path-a-plan.md](sandbox://workspace/hold-none-work/lyra/lyra-5.8-path-a-plan.md) — Path A: keep 5.3 tagged `lyra-5.3-keep` untouched, fresh 5.8 Lyra from Fab / Launcher in a new folder, merge game in layers, migrate our content one Game Feature at a time (Layers 0–8, one at a time, smoke-test each).
- [unreal-skeleton/PhysiqueLab.uproject](sandbox://workspace/hold-none-work/lyra/unreal-skeleton/PhysiqueLab.uproject) — EngineAssociation **5.8**, 75 plugins carried over from the verified 5.3 list (Windows-only kept Windows-only, disabled kept disabled), plus PL_Core, PL_CharacterWheel, PL_Lab, PL_World, PL_LifeSim, PL_Fight, PL_Physics listed as our features. Text / checklist only — no Content, no binaries, no Lyra source.
- [unreal-skeleton/Config/](sandbox://workspace/hold-none-work/lyra/unreal-skeleton/Config/DefaultEngine.ini) — DefaultEngine.ini, DefaultGame.ini, DefaultInput.ini (frame classes from the 5.3 config check; touch note: 5.3 had DefaultTouchInterface = None, phone build must set it deliberately).
- [unreal-skeleton/GameFeatures.json](sandbox://workspace/hold-none-work/lyra/unreal-skeleton/GameFeatures.json) — layering order in machine-readable form.

**Licence boundary, kept exactly:** Lyra content is UE-Only Content,
licensed for use only with Unreal Engine-based products. It stays in the
Unreal project. It was NOT copied into the PWA.

### PWA lane — equivalent menus, built from scratch (patterns only)
- [pwa-equivalent-ui/index.html](sandbox://workspace/hold-none-work/lyra/pwa-equivalent-ui/index.html), [styles.css](sandbox://workspace/hold-none-work/lyra/pwa-equivalent-ui/styles.css), [app.js](sandbox://workspace/hold-none-work/lyra/pwa-equivalent-ui/app.js) — main menu, model menu (search + roster grid), character wheel, lab, town, fight, settings, credits, pause/back stack, dialogs, adults-only confirm.
- [pwa-equivalent-ui/labs-register.json](sandbox://workspace/hold-none-work/lyra/pwa-equivalent-ui/labs-register.json) — 8 labs registered (menu, models, wheel, lab, town, fight, settings, templates), mirrored in `app.js` so the page works without a server.
- [pwa-equivalent-ui/mapping.md](sandbox://workspace/hold-none-work/lyra/pwa-equivalent-ui/mapping.md) — Lyra screen -> PWA equivalent screen -> pattern vs original, for every screen, plus test steps.
- Mirror: the same 6 PWA files are also in [lyra-pwa/](sandbox://workspace/hold-none-work/lyra-pwa/index.html) (the `lyra-pwa/` folder from the original task wording). Keep the two copies in step; `lyra/pwa-equivalent-ui/` is the primary copy.

**Self-contained / deployable:** open `index.html` straight from the folder
(double-click / File > Open) — no server, build, login, or model file needed.
Or serve the `pwa-equivalent-ui/` folder with any static server and use that
link as the deployable build link in the parent's final delivery. No live
browser test was run by this subagent (generic subagents cannot operate a
live browser) — the exact live test is T1–T15 in TESTING.md.

### On-top wiring order
- [on-top-wiring-order.md](sandbox://workspace/hold-none-work/lyra/on-top-wiring-order.md) — mechanics, models, skins, animations, physics from the other usable repos, in pattern / original-code form only, layered onto both lanes in order (Layers 0–8). Commercial game files / code / assets, leaked material, and ROMs are patterns only, never copied files — that decline from 2026-11-02 is kept.

### Templates — the template-first priority (build on top of these, do not chase full files)
- [templates/README.md](sandbox://workspace/hold-none-work/lyra/templates/README.md) — how to read and build on every template.
- [templates/menu-structure.json](sandbox://workspace/hold-none-work/lyra/templates/menu-structure.json) — screen tree, buttons, back rule.
- [templates/hud-layout.json](sandbox://workspace/hold-none-work/lyra/templates/hud-layout.json) — HUD as six slots, filled per mode.
- [templates/settings-structure.json](sandbox://workspace/hold-none-work/lyra/templates/settings-structure.json) — settings groups, types, defaults, save rule.
- Animation templates in keys and parts, with timing, key poses, joint chains, loop structure: [idle](sandbox://workspace/hold-none-work/lyra/templates/animation-idle.json) (2.0 s loop, breath), [walk](sandbox://workspace/hold-none-work/lyra/templates/animation-walk.json) (1.0 s = 2 steps), [wave](sandbox://workspace/hold-none-work/lyra/templates/animation-wave.json) (1.6 s one-shot from/to idle), [dance](sandbox://workspace/hold-none-work/lyra/templates/animation-dance.json) (1.0 s bounce loop), [fight-attack punch](sandbox://workspace/hold-none-work/lyra/templates/animation-fight-attack.json) (0.7 s, slow wind-up / fast strike / slower recover, starts/ends in guard).
- [templates/animation-how-to-build.md](sandbox://workspace/hold-none-work/lyra/templates/animation-how-to-build.md) — build a clip in Blender / Unreal, one body part at a time (hips, legs, spine, arms, head), loop check, retarget step.
- New usable-list templates: [character-creation-template.json](sandbox://workspace/hold-none-work/lyra/templates/character-creation-template.json) (sliders, face/body presets, accessories by attach point), [skin-shader-template.md](sandbox://workspace/hold-none-work/lyra/templates/skin-shader-template.md) (colour, roughness, subsurface, normal, gloss, detail), [vr-interaction-template.md](sandbox://workspace/hold-none-work/lyra/templates/vr-interaction-template.md) (point, grab, teleport / walk, comfort, bindings, play-area), [physics-mod-patterns.md](sandbox://workspace/hold-none-work/lyra/templates/physics-mod-patterns.md) (spring chains, stiffness / damping / limits, collision capsules, profiles, safe fallback).

### New usable list — per-item report
- [usable-list-report.md](sandbox://workspace/hold-none-work/lyra/usable-list-report.md) — full per-item table. Short version: Honey Select 2 (creation, skin shader, physics) — pulled in, pattern-only; Koikatsu (creation, shader, physics) — pulled in, pattern-only (shared templates); VR Kanojo / VR Paradise (VR interaction) — pulled in, pattern-only; Steam VR titles (category) — pulled in, pattern-only, general patterns only, any specific game's content skipped; **Daz Genesis via Diffeomorphic — SKIPPED, ownership not assumed and not proven here** (pulled in only if Jay's legal ownership is confirmed with evidence, then as a new row in that report).

### Testing instructions
- [TESTING.md](sandbox://workspace/hold-none-work/lyra/TESTING.md) — exact steps T1–T15 for the PWA, template checks, Unreal checks, and usable-list checks.

## What was actually verified on this VM
- `node --check pwa-equivalent-ui/app.js` — **OK**.
- All 12 JSON files in this folder parse — **OK** (labs register, 5 animation
  templates, character creation, HUD, menu, settings, GameFeatures, uproject).
- Uproject check: EngineAssociation **5.8**, 75 plugins, 7 PL_* features listed.
- No other verification is claimed. In particular, the PWA was not opened in
  a live browser by this subagent, and no Unreal Editor work was done here.

## What is NOT done (honest list — parent, do not soften this)
1. **No Editor build.** No Unreal Editor exists on this Linux VM (Ubuntu, no GPU). No `.uproject` was opened, compiled, or packaged here.
2. **No Fab claim.** Fresh 5.8 Lyra from Fab / Launcher is still owed by Jay. Not claimed, not downloaded, not signed in to here.
3. **No live Unreal test, no phone Unreal test, no retargeted clip, no exported animation clip.** Templates are done; clips built from them are the next step, on Jay's Blender / Editor machine.
4. **No live browser PWA test.** T1–T15 in TESTING.md are the live test to run after push / deploy; syntax checks above are not a substitute for them.
5. **No Daz Genesis use.** Skipped until ownership is proven (see usable-list report).
6. **No download, extraction, copy, or purchase** from Honey Select 2, Koikatsu, VR Kanojo, VR Paradise, any SteamVR title, or Daz. No game file, character, animation, texture, shader, or mod file from those titles is in this workspace.
7. **No GitHub push by this subagent.** Files are delivered in the workspace for the parent to push.

## What still needs Windows / macOS / cloud Windows PC (+ Jay)
1. UE 5.8.x install (one patch, used everywhere) + Fab claim for fresh 5.8 Lyra in a new folder.
2. First Editor open, compile, smoke test (front end, settings, Expanse, Convolution), and confirmation of exact widget / input-action names flagged "check in Editor" in the inventory.
3. Game Features added one at a time in Path A layer order, with the touch interface set deliberately and tested on a real phone.
4. PWA live test T1–T15 (desktop + real phone) against the deployed link, and a Blender clip built from one animation template (walk first, then idle) as proof the template workflow works.
5. If Daz is ever to be used: Jay's ownership evidence first, then a new row in usable-list-report.md — never assumed.
