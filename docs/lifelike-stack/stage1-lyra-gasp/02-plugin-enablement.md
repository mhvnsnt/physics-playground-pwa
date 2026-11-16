# 2. Plugin enablement list (STAGED)

**Status: STAGED.** These entries are written, not enabled in an Editor.
No Editor has opened any project with them. The `.uproject` change in
`~/workspace/lyra-5.8-skeleton/Lyra.uproject` (this stage) adds the
missing entries as text; the Editor still has to accept them on the
Windows machine.

**How to enable:** either paste the JSON entries from
`plugin-enablement.json` into the project's `.uproject` `Plugins` array,
or open Edit → Plugins in the Editor, search each name, tick Enable, and
restart the Editor when it asks. Restart is required — enabling without
restarting, then migrating GASP content, is the known broken state.

**Trap (from the field):** a plugin named in a `.uproject` that is not
present on disk makes the Editor abort at startup. After adding the
entries, confirm each plugin folder exists under the 5.8 engine's
`Engine/Plugins/` (or the project's `Plugins/`) BEFORE launching the
Editor. If a name is not on disk in 5.8, stop and record it — do not
rename it by guessing.

## Already enabled in the 5.8 skeleton (verified on disk, do not re-add)

| Plugin | What it does | Status |
|---|---|---|
| `AnimationLocomotionLibrary` | Distance Matching, warping helpers, foot-placement functions — the maths that stops feet sliding | Already `true` in `Lyra.uproject` |
| `AnimationWarping` | Orientation / Stride warping nodes for the AnimGraph | Already `true` in `Lyra.uproject` |
| `SmartObjects` | Sit/stand points in the world (benches, chairs) — GASP 5.7/5.8 NPC sit-downs | Already `true` |
| `ContextualAnimation` | Two-actor / actor-to-object matched animations (interactions) | Already `true` |
| `GameplayStateTree` / `GameplayBehaviors` | State Trees that drive Smart Object use (sit on a bench from any approach angle) | Already `true` |

## To add — the motion-matching core (all STAGED)

| Plugin | What it does, in plain words | Why stage 1 needs it |
|---|---|---|
| `PoseSearch` | The search engine. Every frame it compares the pose she is in + where she is heading against every pose in the database and returns the best match. Without it there is no motion matching, only hand-wired states. | Core. GASP's Pose Search Schema / Database assets live in this plugin. |
| `Chooser` | The chooser. A table that picks which animation (or which Pose Search database) to use based on the situation — walking vs running vs slope vs carrying. In 5.8 a Chooser can hold several internal Pose Search Databases and each asset picks its own database. | Core. This is how High (motion matching) and Low (state machine) share one clip library — the Chooser picks the path. |
| `MotionTrajectory` | The path predictor. Works out where she will be in the near future (positions + facing 20/40/60 frames ahead) so Pose Search can ask for a pose that fits where she is GOING, not just where she is. | Core. Feeds the trajectory half of the 27-dim query (see `03-`). |
| `MotionWarping` | Bends a finished animation so it lands exactly on a target — sit on a chair, step to a counter, get up from a fall onto her feet. Different from AnimationWarping (which bends locomotion in place). | Needed for sit/lie/get-up interactions (report §8). |
| `Mover` | Epic's newer movement system (Experimental in 5.7, in GASP 5.8). Two walking modes in GASP: Simple Spring Walking and Smooth Walking. The 5.8 Mover pawn's state-machine BlendStack was reworked to use a Chooser with a Pose Match Column. | Needed for the GASP 5.8 character as shipped. If we use the older capsule Character movement instead, Mover is optional — record the choice in the Editor pass, do not silently drop it. |
| `NetworkPrediction` | Mover's dependency (rollback networking for movement). Ships with Mover in GASP's own plugin list. | Add with Mover; if Mover is dropped, drop this too and record why. |

## To add — verify the exact name in the Editor (STAGED, name unconfirmed)

| Plugin | Note |
|---|---|
| `BlendStack` | The blend stack that Chooser outputs feed into — the layer that blends the chosen pose in smoothly instead of snapping. Named "Blend Stack" in the AAMS integration guide's enable list (Pose Search, Chooser, Blend Stack, Motion Trajectory). **The exact `.uproject` name was not confirmed against a 5.8 install here** — in 5.8 it may ship inside the Chooser plugin rather than as its own plugin. In the Editor, search Plugins for "Blend Stack": if it exists as its own plugin, enable it; if it does not, record that it is part of Chooser in 5.8 and move on. Do NOT guess a different name into the `.uproject`. `plugin-enablement.json` marks it `"verify_name_in_editor": true`. |

## NOT needed for stage 1 (do not enable yet)

| Plugin | Why not now |
|---|---|
| `RigLogic` / `LiveLink` / `LiveLinkControlRig` | Face capture / MetaHuman face. That is stage 3. Enabling them now adds Editor load and confusion for nothing stage 1 uses. (They appear in GASP's 5.6 list because GASP ships face content; we are migrating the locomotion system, not the face.) |
| `HairStrands` | Groom hair. Stage 4 (secondary motion) at the earliest; our hair is spring-bone driven, not groom sim, on phone. |
| `KawaiiPhysics` | Stage 4, and it is a third-party MIT plugin from GitHub, not an engine plugin — it is installed as a project plugin then, not enabled here. |

## Config entries (STAGED — apply in the Editor, do not guess class paths)

No `[/Script/...]` class paths are written here, because the exact
AnimBP / Character class paths only exist once GASP is migrated and our
heroine character exists. The Editor pass must set, in Project Settings
(or `Config/DefaultEngine.ini` once the classes exist):

- Default GameMode / Default Pawn: our heroine character (not GASP's
  sample mannequin, not Lyra's shooter pawn).
- The AnimBP that holds the Motion Matching node + Chooser + warping
  chain (see `05-` for node order).
- `DefaultGame.ini`: project name + the startup map name (main-menu
  map), set in the Editor to the map that actually exists — see
  `~/workspace/lyra-mobile-project-skeleton/Config/DefaultGame.ini`
  for the naming pattern (`L_MainMenu_PhysiqueLab` / `L_World_Town_v1`),
  names only, no `.umap` files exist yet.

The skeleton update for this stage (see `README.md`) is: the plugin
entries in `Lyra.uproject` + a notes section in
`Config/DefaultEngine.ini.changes.txt`. Nothing else in the skeleton
was touched, and `EngineAssociation` stays `"5.8"`.

## Sources

- GASP 5.6 plugin list, Epic forums: https://forums.unrealengine.com/t/gasp-migration-bug/2690323
  (`PoseSearch`, `AnimationLocomotionLibrary`, `MotionWarping`,
  `Chooser`, `Mover`, `NetworkPrediction`, plus `AnimationWarping`,
  `RigLogic`, `LiveLink`, `HairStrands`).
- AAMS integration (enable order): https://travistygames.com/docs/aams-integration/
  (Animation Warping, Motion Warping, then for motion matching: Pose
  Search, Chooser, Blend Stack, Motion Trajectory; restart after).
- GASP 5.8 blog (Mover pawn BlendStack rework, Chooser Pose Match
  Column): https://www.unrealengine.com/tech-blog/download-the-latest-game-animation-sample-project-now-updated-for-ue-5-8
