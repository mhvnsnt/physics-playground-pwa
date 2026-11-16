# Consolidation landing — 2026-11-03

Jay order 2026-11-03 ~08:54 CST: pull all that in and wire up 100%, and make sure
everything lands in the repo. This push is the consolidation pusher — it does NOT
end with "staged for parent to push".

## What this push lands, merged from live HEAD (not from stale staging copies)

Base HEAD re-verified before this push: 032f0539aebeb975cfdbe3f3f5209e84f5659e84
(Anatomy expansion, 2026-11-03, cache v29). AnatomyTOOL at 9e5725fca... and
Teardown collection at f3362e0b... are still in history and were NOT re-pushed.
A first attempt at this push failed 'Reference cannot be updated' because this
sibling Anatomy expansion landed during the wait; the merge was rebuilt on
the new HEAD and cache moved v29 -> v30 (v29 was already taken by that
sibling), keeping its Anatomy Layers lab (lab-anatomy-layers.js) intact.

New files in this push:
- lab/lab-boot.js — the ONE boot screen (favorites-boot job). Boot -> Main menu
  (Play, Character Select, Studio/Maker, Settings) -> favorites-first Character
  Select. No second boot screen is shipped.
- lab/lab-cleanui.js — clean, professional UI layer: HUD (name + energy + Pause +
  Menu), Pause, Settings (real toggles, saved on device), Save & Load (real list
  on device), clean lab cards, technical detail in ONE collapsed section closed
  by default, never as the main view. Terminal-looking Video Downloader `<pre>`
  block and Inspector tables are tidied by this layer.
- lab/lab-models-shim.js — FIXES gap 1: content/models-data.js is a bare list,
  but lab.js / model-viewer.js read MODELS_DATA.models. Without this shim the
  Lab tab showed only Warrior and Rogue (+ Import). The shim wraps a bare list
  as {models: list}. It does not reorder or fake any model. Source of truth
  stays content/models.json.
- lab/lab-top5.js — Top Five Systems lab: camera modes, life-sim needs/schedule/
  relationships, fight HUD with sample frame data, face life (blink/gaze/
  expression intensity 0-1), physics defaults, studio poses, saves. Own code,
  commercial systems pattern-only.
- content/favorites.json — favorites order, schema physique-lab.favorites/1:
  Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0,
  Kasumi, Chun-li Summer. Honest limit: only Qhala of the favorites has its
  file in the repo today; the rest are device-only and are labelled
  "Load from this device", not faked as served.
- docs/favorites-main-screen.md, docs/clean-professional-ui.md,
  docs/fullstack-ui-systems.md, docs/top5-systems-study.md,
  docs/top5-systems-matrix.json.

Modified live files (patched from live HEAD, NOT overwritten with stale staging):
- index.html — live file + shim script after models-data.js + boot/cleanui/top5
  scripts after lab-anatomy.js. Anatomy lab is kept.
- lab/lab.js — live file + 'top5' appended to Lab.order + title
  'Top Five Systems'. All earlier labs, including anatomy, are kept.
- sw.js — cache physics-playground-v29 -> v30, ASSETS add: lab-models-shim.js,
  lab-boot.js, lab-cleanui.js, lab-top5.js, content/favorites.json,
  content/profiles/madelyn.json (FIXES gap 2: Madelyn profile exists at HEAD,
  SHA 983e67a2..., with a served entry profile "madelyn", but was not cached),
  plus all new docs in this push.

## Deliberately NOT shipped in this push, and why

- lab/lab-mainmenu.js (full-stack UI job): it is a SECOND boot screen. Per the
  brief, ONE boot screen is kept (lab-boot.js). Its HUD/Settings/Save/Pause
  parts were already adapted into lab-cleanui.js in own code. Shipping
  lab-mainmenu.js as well would ship two boot screens. Its systems doc is
  landed above, with this note superseding its "parent-side push" section.
  If a future job wants mainmenu's exact screens, it must merge them into
  lab-boot/lab-cleanui first, not add a second boot.
- Staging full copies of index.html, lab.js, sw.js, app.js, model-viewer.js,
  content/models.json / models-data.js from favorites-boot / cleanui / top5
  staging: those copies predate Anatomy (and, for cleanui, predate top5).
  Pushing them wholesale would have deleted the Anatomy lab from the served
  build. Only the minimal live patches above were pushed instead.
- Screenshots / videos: binary files are rejected by snapshot push and are
  NOT pushed. They are delivered in chat from workspace, not from the repo:
  fullstack-ui-push/shots/*, favorites-boot-work/shots/*,
  cleanui-push/shots/clean-boot.png and clean-menu.png,
  ui-art-work/cards/kiriko_card.png and kiriko_card.mp4.

## Still staged / still running, NOT landed in this push

- Top-five-per-category teardown job (separate, running): its docs/lab DID land
  here as top5-systems-study/matrix + lab-top5.js, from top5-study-push. Any
  further top-five work from that job after this push must be landed in a
  follow-up push, re-verifying HEAD first.
- Character motion job (fullbody-demos/): still running at consolidation time;
  its kiriko/ folder was empty. No motion GLB, render, or doc from it is
  landed here. Land it when it produces files, with the T-pose rule: T-pose
  is fine ONLY for the first showcase with hair/texture/eyes on, then motion.
- Real UI art job (ui-art-work/): still running; kiriko_card.png/mp4 and
  kiriko_portrait.png exist locally (binary, chat delivery only), Kenney UI
  pack files are present locally with licence still to be confirmed in its
  report. No UI-art file is landed in the repo by this push.
- Video batch job (videos 15-58): still running separately; no video file is
  pushed to the repo (downloaded media stays out of the repo by design).

## What remains not done (Muse-side workaround, no homework)

- Live-browser / real-phone check of boot, menu, favorites, top5 lab: generic
  subagents cannot operate a live browser. Workaround: JS syntax checks
  (lab.js, sw.js, lab-boot, lab-cleanui, lab-models-shim, lab-top5 all pass
  node --check), JSON validation (favorites.json, top5 matrix), and live-file
  patch verification above. Parent delegates a live 390x844 check after
  publishing if wanted. No deployed URL is guessed here.
- Served model renders for device-only favorites: cannot render without
  their GLBs loaded in the full app. Favorites rows say so plainly.
- Daldri, Conduit, Melanie, Kasumi, Chun-li Summer: no model entries in the
  repo, so their rows say "Load from this device". Nothing pretends they
  are served.
