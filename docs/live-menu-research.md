# Live Menu research — Main Menu as a live 3D viewport, not a still image

Plain words: in the best games, the character on the menu is the SAME live
3D character you play with. She idles, breathes, blinks, looks around, and
you can poke her, spin her, and press Play without the game reloading her.
Physique Lab now does it that way, in its own code. Commercial systems below
are pattern only — no commercial file, code, or art was copied, decrypted,
or extracted.

## Which games, and how their live menu works, step by step

1. **Fortnite lobby** — the selected outfit stands in the lobby, playing its
   own lobby idle (some skins, e.g. Zenith / Lynx in v7.10 patch notes, and
   later crossover skins, have their own lobby idle). You can play emotes
   in the lobby. Pressing Play carries the SAME outfit into the match —
   no reload of the character, the camera just moves into the game.
   Pattern taken: one live model, idle loop, emote on menu, same model
   into gameplay.
2. **Genshin Impact character screen** — every character page lists
   "Character Screen Animations": Idle 1, Idle 2, Talent Menu, Weapon Menu,
   Party Setup. Same live model, different idle clips per screen, camera
   framed on the character, menus beside her. Pattern: per-screen idle
   clips on one live model, not a new picture per screen.
3. **Sims 4 Create-a-Sim** — live preview while you change sliders. One
   slider = one named morph, change shows instantly, drag to rotate the
   preview, zoom to face/body. Pattern: live preview + instant slider
   feedback + orbit, never a reload per slider.
4. **Koikatsu Party Maker / Chara Studio** — Maker shows the character
   live while you edit face, hair, body, outfits. Studio: Add character
   (starts in T-pose, then you pick Anim > pose), FK/IK pose, face vector,
   props, lights, camera slots, timeline. Pattern: live preview first,
   pose/animation second, camera slots third.
5. **Street Fighter 6 / Tekken 8 character select** — selected fighter
   idles on the select screen (breath, sway, stance bounce), versus
   screen keeps both fighters live. Pattern: stance idle loop + versus
   framing, same rig into the fight.
6. **Baldur's Gate 3 camp** — party members idle in camp, look around,
   react, and you walk up and talk to them. Pattern: idle life in a hub
   that is also the launch point for play.
7. **Honkai: Star Rail menu character** — a live character stands on the
   menu / home screen, idling and reacting, with menu buttons around her.
   Pattern: hero viewport + side menu, character never frozen.
8. **VRChat / VRM lobby (pattern)** — avatar in a lobby world, idling,
   blinking, looking at the player, emotes on demand. Pattern: gaze at
   player + emote triggers, same avatar into the world.

## The shared system, step by step (this is what Physique Lab wires)

1. Keep ONE live model object for menu and game. Never load a second copy.
2. Play a looping idle on it, layered: breath (14–18/min, chest rise),
   blink (every 3–6 s, ~150 ms close), gaze (eyes lead, head follows,
   saccades), sway (0.01 m at 0.25 Hz), weight shift (0.08 Hz).
3. If the model has a REAL clip, play that first. Then RETARGETED clips
   (pose tracks retargeted via the 21-job bone map). Then AUTHORED idle.
   Labels always shown; never present an AUTHORED loop as real.
4. Interaction on the menu: tap = poke reaction (impulse 1.0, jiggle
   lag/settle, decay exp(-1.4 t), settled <0.01 in 3.30 s, Verlet 60 /
   1.4 / -9.8, XPBD 12 / 0.12 / 0.8); drag = orbit; pinch = zoom;
   double-tap = frame character.
5. Camera: orbit (drag/pinch/pan), follow (damped over-shoulder),
   face close-up (head/chest target), photo (freeze, hide HUD).
   Menu-to-game transition: blend camera 0.25–0.5 s, keep the same model.
6. No model loaded: show a live idle placeholder animation + the plain
   words "Load a model to see her live". Never a fake character, never
   a CSS figure, never a purple ghost, never a silhouette as select art.

## What Physique Lab wired (this push)

- `lab/lab-live-menu.js` — "Live Menu" lab: idle engine (breath, blink,
  gaze, sway, poke), clip priority, camera modes, Play-keeps-model rule.
  Its update() applies AUTHORED idle bob/sway to the loaded model in the
  Lab viewer; if a real/RETARGETED clip is playing, the clip owns the
  bones and idle only adds the tiny bob.
- `lab/lab-live-minis.js` — CORRECTED 2026-11-03: all CSS figure /
  purple-ghost code removed (grep-verified: no mini-figure, mini-face,
  mini-eye, mini-body code left). A mini is now a real `<canvas>` that
  the app/demo loader fills with a real GLB, or — no file on disk — a
  plain text "No model yet" card with NO figure of any kind. Portrait
  renders are records, not minis, and are not shown in the grid.
- Demo page (chat delivery only, not pushed): `live-menu-demo.html`
  with real Three.js canvases loading real GLBs. See
  `docs/live-minis-real.md` for what rendered and what did not, honestly.

## Honest limits

- No live-browser tap recording is claimed. The demo video is stitched
  screenshots (3 frames, 2 s each, 6 s), NOT a live tap recording.
  Real motion videos already delivered separately: Kiriko Pass 2
  AUTHORED_LIFE (3.1 s) and Lae'zel Pass 2 REAL clip (3.2 s).
- Pond did not render in this 5-canvas headless demo (see live-minis-real
  doc). Pond DID render in the full app's single-canvas viewer in the
  favorites shots — that is the app proof, not this demo.
- No deployed URL is guessed. Cache bump only if served files change.
