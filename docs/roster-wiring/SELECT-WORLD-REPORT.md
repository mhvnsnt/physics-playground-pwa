# Select + World rebuild — report (staged, 2026-11-04)

## What Jay judged (live site, played himself, 6 screenshots ~19:00 CST)
- Select was wrong: Qhala in T-pose on a grid floor, favorites as text rows,
  Adri/Kiriko still "Load from this device".
- World was wrong: "Live World v6" a tiny diorama (little houses, trees,
  paths, no people); Soft Body lab a pink blob.
- Orders: no T-pose resting state; world full-scale with multiple characters;
  favorites loaded in-app, not gated behind load-from-device.

## What was built (staged only, in ~/workspace/integrated-rebuild/)
- `index.html` pick panel rebuilt: a LIVE 3D viewport (`#selectCanvas`) with
  a carousel (Qhala / Adri / Kiriko Original). Tap swaps the live character
  immediately; the panel never reloads the game. The old text rows are gone.
- `world.html` (new screen in the same build): full-scale world — 200x200 m
  ground, full-size houses (~6 m), paths people walk, trees, lamps — with the
  player character plus the other playable favorites as NPCs running a
  dwell → walk-path → dwell life loop (Sims/Tomodachi pattern, own code).
- `modules/select-world.js`: SelectViewport + WorldScene (Three.js, own code).
- `modules/roster-data.js`: the bundled roster table. Adding a GLB path is
  the only change needed to activate a character — no code change, no new UI.
- `modules/idle-life.js`: idle-clip picker + breathing/sway driver + NPC life
  state machine. Rule enforced in code: ONLY idle/life/breath clips qualify
  as a resting state; a generically named "action" never does (this caught
  Melanie's 'LBF RIGAction' in testing), and T-pose/bind clips score -100.
- `models/`: Qhala_complete.glb (proven) + Adri_phone.glb + Kiriko_phone.glb
  (both measured: textured, AUTHORED_idle_60 clip). Adri/Kiriko are
  PROVISIONAL in staging: side-by-side Blender proof is still owed before
  anything lands, and Kiriko's 624-joint count conflicts with the earlier
  audit's 123/253 figures — re-verify against the original blend first.

## Honest roster state (favorites order)
- PLAYABLE in staged select/world: Adri, Kiriko Original, Qhala.
- OWED (listed in the panel as "On the way", never selectable, never a
  placeholder): Daldri, Conduit, Kasumi, Chun-li Summer (GLBs on disk have
  0 animation clips — idle clips owed from the rig-motion pass); Melanie
  (only 'LBF RIGAction', content unverified — identification + idle owed);
  Jessy (phone GLB rejected on record for T-pose arms — re-pose fix owed).
- NOT staged and why: the "failed-unverified" exports dir was not used
  (its own name says unverified); Jessy's rejected file was not reused;
  no shipped file was presented as fixed (Pond lesson).

## What was NOT copied (standing limit holds)
No commercial game code, models, art, audio, logos, or dialogue. Lyra
starter-select, Koikatsu/HS2 select, Sims/Tomodachi NPC life are patterns
from public docs, rebuilt in our own code. If a real-game file cannot be
pulled legally, the blocker is recorded here: none was attempted — the
patterns needed no files.

## Proof status — READ THIS BEFORE SHOWING JAY
- VERIFIED: 23/23 roster-pattern node tests; 11/11 select/world logic tests;
  syntax checks on all new modules; every src/href in index.html + world.html
  resolves to a file in the build; GLB headers parsed (sizes, clips, joints).
- NOT VERIFIED (needs the parent's live browser — a generic subagent cannot
  run one): screenshots/video of the new select (live idling character,
  switch works) and the new world (multiple characters alive). The staged
  code + DEMO-SELECT-WORLD.md are the demo until that browser run happens.
  The old live-site screenshots are NEVER proof of this build.
- NOT DONE (follow-ups, not faked as done): merging select + world into a
  single-page flow (world.html is a second screen in the same build);
  side-by-side Blender proof for Adri/Kiriko before landing; the 6 owed
  favorites' idle clips; Soft Body lab pink-blob fix (separate lab screen,
  not touched here).
