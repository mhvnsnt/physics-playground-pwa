# Roadmap — Lyra layers, Physique Lab Experiences (staged)

Own-code rebuild of Lyra's structure. No Lyra Content, no commercial game
file, code, art, or dialogue is copied into the phone app — Lyra is the
Unreal lane only (mhvnsnt/Lyra, UE-Only licence). Patterns are measured
and rebuilt; the phone app is Three.js + own modules.

## Lyra's layers, in plain order

1. **Boot** — engine/GameInstance/AssetManager start. No gameplay yet.
2. **Experience load (async)** — the mode's plugins load only when needed.
   Gameplay does NOT start at BeginPlay; it starts when the experience
   reports loaded. Waiting players spawn only then.
3. **Frontend menu (Common UI)** — widgets pushed on a stack over a
   backdrop level, never over gameplay. Back pops the widget.
4. **Experience pick** — the mode sets pawn data + action sets (HUD, parts).
   Picking queues the async load; it does not start play instantly.
5. **Spawn + first action** — spawn manager picks a free start, the pawn
   spawns with its data, HUD on, and the player can act immediately.

## Physique Lab's Experiences (the four base games as modes)

Lyra's two sample Experiences (Expanse, Convolution) are shooter modes and
are NOT copied. Physique Lab's Experiences are its own base games, rebuilt
as play patterns (maker/studio, presence/touch, sandbox posing, life-sim
loop) — never their assets, characters, code, or dialogue:

| Experience | Pattern rebuilt (own code) | Staged screen |
|---|---|---|
| Honey Select 2 | Maker + studio posing (lights, camera, pose, photo) | Studio v1 (`modules/studio-v1.js`) + pick viewport |
| Koikatsu Party | Maker + school/life loop (day loop, affection, saves) | Select + world (dwell→walk→dwell NPC loop) |
| VR Kanojo | Presence + touch (tap = poke, orbit, pinch, gaze) | Select viewport + poke module (`modules/poke.js`) |
| VR Paradise | Sandbox posing in a world (free placement, props) | World screen + Toybox props (`modules/world-content.js`) |

## Boot → play in the staged PWA (what the player actually hits)

1. Boot → glass entry (live character visible behind the menu, never a
   full-screen button wall).
2. Pick — live 3D viewport, character idling on her own idle/life clip
   (no T-pose resting state), carousel swaps instantly. Default pick:
   Adri (first in Jay's favorites order, `modules/roster-data.js`).
3. Play — same model carries into the world; no reload, no reset.
4. Tutorial (5 steps, OWED as a built flow — spec in
   `plans/start-flow.md`): move, orbit, poke, open Studio, save.
5. First goal (OWED as a built flow): a small, completable first task in
   the world (meet a neighbour / place a prop / take a studio photo).
6. World — full-scale ground, multiple real characters alive, real
   Toybox props. Houses/trees are OWED (no real environment files on
   disk) — open ground + paths + characters + props, never block houses
   or capsules pretending to be people.

## What is NOT this roadmap

- Not a Unity build (engine is Unreal most-recent for the Unreal lane;
  the phone app is web/Three.js). Jay corrects "Unity" to Unreal.
- Not a claim that anything here is live or playable on a phone. The
  390×844 live-URL test in `plans/start-flow.md` is the gate, and it has
  NOT passed for this package.
- Fight stays secondary/tertiary: World, Pick, Studio, Save, Settings
  first; Fight is an Activities item, never a main-nav item.
