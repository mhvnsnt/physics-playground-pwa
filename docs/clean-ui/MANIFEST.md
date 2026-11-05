# Clean-UI pass — MANIFEST (staged only, nothing pushed, no cache bump)

Folder: ~/workspace/clean-ui-pass/
Base: live site text fetch 2026-11-04 + Jay's 4 screenshots + parent's
first-player walkthrough + staged gameplay-build / gap-fill-work.
Nothing in this folder touches the live repo checkout or the live site.

## Files
- index.html — staged prototype: one full-screen world layer, top bar,
  edge HUD, ONE small dark-glass window at a time, single bottom nav,
  boot screen. States: main menu (world-first), pick, fight, settings,
  pause, save/load, people, studio. No second nav, no floating button.
- clean-ui.css — dark-glass tokens (blur 16px, saturate 160%, fill
  rgba(10,16,28,.55), radius 20px, 48px targets, 8px gaps, 300ms
  transitions; windows max 86vw x 78vh) + world layer + animated
  model slot (breathing/sway via CSS).
- clean-ui.js — window manager: one window open at a time, close
  always returns to the world; touch/camera behaviour unchanged
  (tap poke, drag orbit, pinch zoom, double-tap frame). node --check
  PASS. Grep-verified: no banned strings in shipped files.
- RESEARCH.md — per-system best-in-class reference + pattern used
  (Fortnite lobby, Street Fighter 6, Ghost of Tsushima, Genshin
  mobile, Sims 4 Live Mode + Create-A-Sim, Tekken 8, The Last of
  Us Part II, Stardew Valley, Persona 5, Harem Hotel / Summertime
  Saga life-sim patterns from nsfw-games-research/systems.js).
- BEFORE-AFTER.md — fault-by-fault before/after against Jay's 4
  screenshots + the live walkthrough, unification target (old
  sandbox UI vs v3 lab UI vs v6 world), and the honest
  still-ugly/unproven list.
- MANIFEST.md — this file.

## Landing mapping (verify against repo checkout at landing time)
- DELETE: lab/lab-menus-v3.js (floating button + stacked overlay)
  and the harness canvas element + label (delete, never CSS-hide).
- REPLACE: lab/lab-glass-entry.js entry chain with this skin over
  the v6 world; index.html stops being a second app and becomes a
  loader into the lab.
- KEEP UNDERNEATH: lab/lab-menus-v6-world.js behaviour + staged
  gameplay-build modules (switch, pushout, touch, save, world,
  blend); bind #model-slot to the existing v6 preview/world canvas.
- DO NOT LAND until: headed phone-sized proof shows the real GLB
  model in the slot, and the Qhala 0%-load / frozen T-pose / dead
  controls bugs are fixed separately (they are not skin bugs).

## Proof still owed (this subagent cannot operate a live browser)
- Headed, phone-sized screenshots of THIS prototype at each state
  (boot, main menu world-first, pick, world+HUD, settings open over
  the world, pause) — parent browser job.
- Short screen-capture video of opening/closing a menu over the
  MOVING world (character still moving behind the window) — the
  live-menu motion proof; stills alone do not prove it.
- Headed proof of the INTEGRATED version (real GLB in the slot) —
  not claimed here; the prototype slot is an animated silhouette,
  labelled as such in the code and in RESEARCH.md.

## Proof produced by this job (phone viewport 390x844, local
## headless Chromium render of the staged prototype — NOT the
## user's live browser, and NOT the live game)
- proof/boot.png, proof/mainmenu.png, proof/world.png,
  proof/pick.png, proof/fight.png, proof/settings.png,
  proof/pause.png — one per state, all different files (md5-checked).
- proof/motion_menu_over_world.mp4 — in progress: settings window
  over the animating world, frame sequence via virtual-time budgets
  (see background job; file listed here only once it exists and its
  frame count/duration are verified).
- proof/*.html — the exact state variants rendered (boot hidden
  except boot.png; exactly one window visible per variant).
- What these prove: layout, dark-glass look, one-window rule,
  world visibility, bottom-nav completeness (all 5 buttons incl.
  Close now fit). What they do NOT prove: a real GLB model, real
  touch/poke behaviour, or the live site — those need the parent's
  headed phone job on the integrated build.
