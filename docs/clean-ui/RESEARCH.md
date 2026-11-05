# Clean-UI pass — research: one best-in-class reference per system

Rule (Jay, 2026-11-04): keep the screenshots' dark-glass theme, make it
user-friendly using the top most acclaimed game/software for EVERY system.
No system gets a generic redesign — each gets its best-in-class reference
below, and only its user-friendliness pattern is rebuilt in our own code.
No commercial code, art, models, audio, or dialogue is copied.

## Per-system references (measured pattern → what we rebuild)

| System | Best-in-class reference | Pattern that works | Rebuilt here |
|---|---|---|---|
| Main menu | Fortnite lobby | Live character centre-screen, idling/dancing; menu is edge tabs + one big Play, never covering the character | World + live character fill the screen; menu = ONE small dark-glass panel at the right edge (Play, Pick, Studio, Save) |
| Character select | Street Fighter 6 | Selected fighter large and animated centre; roster is a strip, one tap swaps, no reload | Live slot stays visible behind the window; roster = plain text rows; one tap swaps, world never reloads |
| World navigation | Ghost of Tsushima | HUD fades away in exploration; direction comes from the world + a slim compass, not a map wall | Compass strip only (N · 0°, Home/Practice cave/You are here); no minimap panel eating the screen |
| Touch / camera (mobile) | Genshin Impact (mobile) | Tap = select/interact, drag = orbit, pinch = zoom, on-screen stick at the edge; gestures never need a menu | Behaviour UNCHANGED (tap<300ms+<10px+raycast=poke; drag orbit; pinch zoom; double-tap frame); no new on-screen gesture clutter |
| Poke / interaction | The Sims 4 Live Mode | Click a Sim → one small contextual panel (Talk, etc.); world keeps running behind it | Tap a neighbour → one small switch/talk panel over the world (gap-fill switch bar pattern); poke stays a tap, not a menu |
| Fight / moves | Tekken 8 | In fight: health bars top, moves on buttons/wheel; frame data lives in practice/lab menus, NEVER on the fight screen | Fight window = Fight/Stop + move buttons only; frame counter + Move/Start/Hit/Recover table REMOVED from player UI entirely |
| Pause | The Last of Us Part II | Pause = one small panel over the still-visible world; Resume is the first, biggest choice | Pause window: Resume (primary), Settings, Save/Load; world visible behind it; one close returns to play |
| Settings | The Last of Us Part II (accessibility) | Big targets, plain words, sliders with the value in the label, one screen, no nested technical pages | Sound 70 / Brightness 100 sliders, Bigger buttons checkbox, Done; no "coming soon" placeholder |
| Save / Load | Stardew Valley + Persona 5 | Slot cards show WHO + WHEN (character, day/time); a damaged slot is shown, not hidden | 3 slots: Slot 1 Qhala Day 3, Slots 2–3 empty; corrupt slot quarantined and shown (gameplay-build save contract) |
| Relationships | Stardew Valley hearts | One heart row per person, capped milestones, slow fade — readable at a glance, no numbers wall | People window: ♥ rows per character; talk/time grows hearts (affection/trust/loyalty scores underneath, never shown as raw numbers) |
| Studio / maker | The Sims 4 Create-A-Sim | Model centre-screen, tools as an edge panel; sliders never cover the model | Studio window at the edge; model slot stays in view; Body/Face/Outfit/Pose tools only |
| Shop / props | The Sims 4 Build catalogue | Grid of picture cards with name + price, one tap to preview/buy, preview stays visible | (Not in this prototype's screens; pattern recorded for the Toybox/props pass: grid cards, no text-only list) |
| Life-sim day loop | Harem Hotel / Summertime Saga (mature research) | Day clock + action points + job money + upgrades; relationships as capped scores with daily caps | Already staged in nsfw-games-research/systems.js (day clock, affection, economy); UI shows day + hearts only, never the raw systems |

## Sources actually used this pass
- Live text fetch of https://physics-playground-pwa.vercel.app (2026-11-04):
  first screen is a docs/library page (Models, GitHub repos, Sources &
  licenses, 2D demos) — that is the "terminal/technical" entry Jay judged.
- Jay's 4 phone screenshots (~/workspace/user/files/100018091*.png):
  dark glass, bottom nav Home/Pick/Fight/Studio/Close, Health/Magic/
  Stamina bars, compass strip, stub bleed-through, "No model yet"
  cards, frame table — the before-state (see BEFORE-AFTER.md).
- Parent-supplied first-player walkthrough (desktop, 2026-11-04):
  boot "Tap to start" over blank grey + left Models panel; main menu
  left overlay over blank grey, NO live preview, second competing
  bottom nav (Models/Actions/Physics/World/Audio/Chat/Settings);
  character select = coloured initial-letter circles (Adri, Kiriko,
  Qhala in-app; Daldri, Conduit, Melanie, Jessy 2.0 in-app; Kasumi,
  Chun-li Summer — 7 of 9 "Load from device"); Play loads Qhala
  stuck at 0% 60+ s, then frozen T-pose in a left strip, right
  two-thirds blank grey, "11 meshes, 0 clips", "Rest pose"; arrow
  keys do not move her, tapping does not poke, Pause does nothing,
  Settings placeholder-only ("Game settings coming soon").
- Web research (2026-11-04): Fortnite lobby live character; Ghost of
  Tsushima minimal/contextual HUD ("look into the world, not at UI");
  GTA V in-world switch (zoom-out, pan, zoom-in — already the staged
  switch pattern, 900 ms blend in our code); Sims 4 Live Mode /
  Create-A-Sim (model centre, edge panels).
- Existing staged work: ~/workspace/gameplay-build/ (62/0 tests,
  switch/pushout/touch/save/world/blend), ~/workspace/gap-fill-work/
  (menus-v6 67/67, switch bar, named-AABB push-out, phone-proof
  procedure), ~/workspace/nsfw-games-research/ (43-item catalogue,
  systems.js life-sim patterns, rebuilt only).

## What is deliberately NOT in this pass
- No frame data anywhere in player UI (not even collapsed: Jay said
  remove it from the fight UI entirely; it stays in developer docs
  only, never shipped on screen).
- No second nav, no "Menus v3" floating button, no stub/harness text,
  no letter-circle "character" tiles, no "Load from device" as a
  substitute for a model.
- No live-model claim for the prototype's silhouette slot: it proves
  layout + motion + window behaviour. The live model comes from the
  existing v6 preview/world canvas at integration — that headed
  proof is owed by the parent's browser job, not faked here.
