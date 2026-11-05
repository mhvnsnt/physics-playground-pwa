# Clean-UI pass — before / after, fault by fault

## Before-state A: Jay's 4 screenshots (phone, dark-glass lab UI)
Files: ~/workspace/user/files/1000180910_7_lwi1.png (main menu),
1000180911_6_vtsd.png (Home), 1000180912_5_xkmb.png (Home + Settings),
1000180913_4_xxcx.png (Fight).

## Before-state B: live site, first-player walkthrough (desktop, 2026-11-04)
Boot "Tap to start" over blank grey + left Models panel; main menu left
overlay over blank grey, no live preview, second competing bottom nav
(Models/Actions/Physics/World/Audio/Chat/Settings); character select =
coloured initial-letter circles, 7 of 9 "Load from device"; Play: Qhala
stuck at 0% 60+ s, then frozen T-pose in a left strip, right two-thirds
blank grey, "11 meshes, 0 clips", "Rest pose"; arrows do not move her;
tap does not poke; Pause does nothing; Settings = "Game settings
coming soon".

## Fault → fix (each fix is in the staged files, not just described)

1. "STUB SCENE — harness only" bleeding through EVERY screen
   - Before: harness canvas text renders under/over panels + body text.
   - After: the string does not exist in clean-ui.css / clean-ui.js /
     index.html (verified by grep in the proof step). At landing, the
     harness canvas element and its label must be deleted from the
     lab entry, not hidden with CSS — hiding leaves it one toggle
     away from coming back.
2. "No model yet" cards (Adri, Kiriko Original on Home)
   - Before: bordered cards with a figure-shaped empty box.
   - After: plain text rows ("Adri — tap to load"), no figure box,
     no card pretending to be a model. The live model slot shows the
     currently playing character only. Live-model loading itself
     (the 0%-stuck Play path) is a separate loading bug, NOT fixed by
     this skin — see "Still ugly / unproven".
3. Fight frame counter + Move/Start/Hit/Recover table
   - Before: "Frame counter: 0 frames · 0.0 ms" + Quick jab / Strong
     kick / Spin move with frame + ms counts on the player's screen.
   - After: Fight window has Fight/Stop + move buttons only. Frame
     data is removed from player UI entirely (developer docs only).
4. Panels overlapping panels; pink "Menus v3" button; Qhala card
   claiming "Live model ready in the app" with no model visible
   - Before: Settings over Home over stub canvas; floating pink
     button over content; claim text with nothing behind it.
   - After: clean-ui.js enforces ONE window open at a time; every
     window has one obvious ×/Done close that returns to the world;
     the pink button does not exist; the Qhala card is gone — the
     character IS the screen behind the window, or the row says
     plainly "tap to load".
5. Main menu menu-first, not world-first
   - Before: buttons + cards eat most of the screen; world invisible.
   - After: world + live character fill 100% of the screen; menu is
     ONE small panel at the right edge (Play, Pick, Studio, Save).
6. Two competing UIs (live-site walkthrough)
   - Before: old sandbox page (Models panel, docs/library text,
     Models/Actions/Physics/World/Audio/Chat/Settings nav) AND the
     v3 lab UI (Home/Pick/Fight/Studio/Close nav) both present.
   - After (target): ONE UI — the dark-glass lab UI. The sandbox
     landing page stops being the entry: boot goes straight to the
     world-first menu. See "Unification target" below.
7. Kept, cleaned (Jay: keep what works)
   - Dark-glass buttons/panels (blur 16px, saturate 160%, fill
     rgba(10,16,28,.55), radius 20px, pink primary action) — kept.
   - Bottom nav Home/Pick/Fight/Studio/Close — kept, single nav only.
   - Health/Magic/Stamina bars + compass/map strip — kept at the
     top edge, slimmed, no numbers wall beside them.
   - Touch/camera behaviour — unchanged (tap poke, drag orbit,
     pinch zoom, double-tap frame).

## Unification target — which live files produce which UI
Attribution from staged evidence (gap-fill + gameplay-build reports
and the live v54/v55 file lists); VERIFY against a repo checkout at
landing time — this pass has no repo clone on disk, so treat the file
list as the landing checklist, not as a verified repo read:
- OLD SANDBOX UI (docs/library entry, Models panel, 7-item nav):
  index.html + its sandbox scripts/styles (the page the text fetch
  returned: "2D demos", "GitHub repos", "Sources & licenses",
  "Open-source stack"). This stops being the entry point.
- V3 LAB UI (dark glass, Home/Pick/Fight/Studio/Close, stub canvas,
  "Menus v3" button): lab/lab-menus-v3.js + lab/lab-glass-entry.js +
  lab/lab-mainmenu-v2.js + lab/lab.js (v3-era entry chain).
- V6 WORLD (live world, D-pad, poke, switch — the behaviour the new
  skin keeps): lab/lab-menus-v6-world.js lineage (gap-fill staged
  file stage/game-code/lab/lab-menus-v6-world.js) + gameplay-build
  staged modules (gameplay-switch/pushout/touch/save/world/blend).
Landing shape: ONE entry → v6 world + this clean-ui skin; delete
lab-menus-v3.js and the harness canvas; the sandbox index.html
becomes a plain redirect/loader into the lab, not a second app.

## Still ugly / unproven (honest list for Jay's judgement)
- The prototype's character is an animated silhouette, NOT a live
  GLB. Layout, window behaviour, and motion-behind-menus are proven
  by it; "live model actually visible" is NOT proven until the
  parent's headed browser job shows the v6 preview canvas inside
  this skin on a phone viewport.
- Qhala 0%-stuck loading + frozen T-pose + dead arrows/tap/Pause
  are loading/control bugs in the live Play path, not skin bugs.
  This pass does not fix them; they need their own fix + headed
  proof before anyone calls the game playable.
- Settings values (Sound 70, Brightness 100) are the screenshot
  values carried over; wiring them to real audio/brightness is a
  landing task, not claimed here.
- No screen-capture video yet: this subagent has no live-browser
  control. The parent must run the headed phone-sized capture
  (boot → menu → pick → world → open/close Settings over the
  moving world) — see MANIFEST.md "Proof still owed".
