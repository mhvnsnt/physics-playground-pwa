# Repo directions — where each pattern actually came from

Plain simple language. Every row below was read, not guessed: either
from a real GitHub read in this job (repo + file path shown), or
from a file already in this workspace (workspace path shown). No
game file, no commercial code, and no leaked material was copied —
only directions and patterns, rebuilt as original code.

## Read from GitHub in this job

| Repo + file | Direction used | Where it landed |
|---|---|---|
| mhvnsnt/physics-playground-pwa — `README.md` | Phone-first lab in a web page, no build step, open `index.html`; 12 labs (inspect, jiggle, softbody, fluid, ragdoll, face, morph, rig, moveset, fight, funnel, autonomic); models load device-only, never uploaded, never committed by the app. | Both systems are Node-tested rules with no build step, so they can be tried in the phone lab before any Editor work; nothing here uploads or commits a model. |
| mhvnsnt/Bannon — `docs/game-soul/stardew-valley.md` | Life-sim pull is small daily rituals: "little domestic things" (watering, talking to villagers) mirror real life and keep people going day to day — no grand adventure needed. | Sims half: the day is built from small repeated care acts (eat, talk, tidy), not quests. Companion half: daily care, not big events, is what grows a creature. |
| mhvnsnt/Bannon — `docs/game-soul/persona-5-royal.md` | Life-sim + social sim mix: calendar days plus social bonds (confidants) that grow over time and reward a second long run. | Sims half: day counter + weekday-style schedule blocks + bond points that rank up (10 points = 1 rank, max 10, same shape as the Chimera Calendar). |
| mhvnsnt/Bannon — `docs/game-soul/team-fortress-2.md` | A community that builds half the game itself when given the chance (items, maps); personality and shared jokes hold a team together, not just winning. | Team half: teams are communities with their own spaces and shared goals, not just match sides; spaces hold member notes, goals are finished together. |
| mhvnsnt/Bannon — `docs/DEPLOY.md` | Phone play path: install to home screen, fullscreen web app; touch controls are a floating joystick plus an action grid; the hub is a tile menu. | Both systems use one-tap-sized actions (invite, accept, contribute, eat, play) so they fit a phone hub, not a keyboard menu. |
| mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator- — root listing (files include `patch_controls.js`, `src/`, `index.html`) | A controls-panel file sits next to the app entry point: controls are a separate, named piece, not buried in game logic. | Team and sim actions are separate functions with plain names, not hidden inside one big update loop — same separation, original code. |
| mhvnsnt/Physics-sandbox-playground- — root listing (TypeScript sandbox: "Throw, toss, knock over, stretch, real physics") | The sandbox direction is hands-on play: throw, toss, knock over, stretch. Interaction comes first, systems second. | Care actions are hands-on verbs (feed, play, wash, rest, talk) with an immediate, visible need change, before any longer system (growth, ranks) reads them. |
| mhvnsnt/blend-physics-playground — root listing (Blender physics experiments/demos) | Blender-side physics experiments live apart from the phone lab; the lab proves the math first, Blender proves the look later. | Same split is stated honestly in both design files: Node rules now, Blender/Unreal/Editor proof later, never claimed early. |

## Read from this workspace (already landed, not re-read from GitHub)

| Workspace file | Direction used | Where it landed |
|---|---|---|
| `~/workspace/finish-everything/life-sim/clock-needs.js` | Needs hunger/energy/hygiene/fun/social 0–100; decay per hour 3/2/1/2/2; blocks morning 6–12 kitchen/eat, midday 12–18 work/work, evening 18–22 lounge/play, night 22–6 bedroom/sleep; need under 25 is critical and beats the schedule. | `sims-tamagotchi.js`: same needs, same decay, same blocks, same critical rule, copied as numbers, not imported, so the file runs standalone. |
| `~/workspace/extra3/B-life-sim-wiring.md` + its `B-dialogue.yarn` / `B-dialogue-runner.js` | Yarn ONLY, no Ink; runner never touches needs — it reports variable changes and the host maps them once per event; chair flow is find -> claim -> sit -> release, release always via `finally`. | `sims-tamagotchi.js`: Yarn-only runner + `applyYarnToSim` host mapping; `doCare` claims/releases a Smart Object slot in try/finally. |
| `~/workspace/hold-none-work/tools/smart-objects.js` | World slots with tags; find nearest free slot, claim so no one else takes it, use it, release it; release by a non-claimer is a no-op. | `sims-tamagotchi.js` `doCare` accepts a `SmartObjectWorld` and follows exactly that shape; team spaces are the places those slots live in. |
| `~/workspace/hold-none-work/chimera/chimera-lab.js` | Chimera mixing layer: worlds combine systems + slots; Factions standing bands; Calendar bonds (10 points = 1 rank, max 10); adultsOnly card gate (missing flag rejected, not fixed); RivalMemory tags from results only. | Team half: teams sit next to factions (belonging vs standing) and rival memory (friendly contest scores); same adultsOnly gate for members and sims; same 10-points-per-rank bond shape. |
| `~/workspace/hold-none-work/chimera/chimera-scope.md` | Lyra is the base (UE 5.8 skeleton features PL_World / PL_LifeSim), and "100% wired" means tested without Blender/Editor/phone — those steps are listed as still to do, never claimed. | Both design files carry the same honest boundary: Node-tested now; Editor, Blender, and phone steps still to do. |

## Honest gaps in this job's repo reading

- **Lyra team modes:** no Lyra team-mode source file was read in
  this job (the task's "kept from Lyra team modes" is taken as the
  direction — teams exist in Lyra matches — and the team system
  here is rebuilt in Chimera style from the Chimera scope above,
  not copied from Lyra source). If the parent wants a file-level
  Lyra citation, that read still needs doing in the Editor repo.
- **GitHub code search for "life-sim" inside physics-playground-pwa**
  returned 0 results in this job — the life-sim pattern used here
  comes from the workspace `clock-needs.js` file, which is where
  that repo's life-sim work landed locally, not from a fresh
  search hit.
- **No file from Bannon's game-soul docs was copied.** Those docs
  are notes about commercial games; only the life-sim / community
  directions above were taken, as patterns, in original code.

## Out of scope, kept out

No commercial game files/code/assets, no ROMs, no leaked/gigaleak
material, no teardown files, no non-consensual content, no minors,
no graphic violent or clinically explicit detail. Team/community
features here are social grouping only.
