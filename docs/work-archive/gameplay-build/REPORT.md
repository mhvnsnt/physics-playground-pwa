# GAMEPLAY BUILD — staged, 2026-11-04

Private only. Nothing pushed, nothing landed, nothing merged by this job.
Base: live v54 (52 Models entries), verified by re-checking live files
during this job: sw.js serves `physics-playground-v54`, models-data
serves 52 names, Adri.glb serves 85,331,312 B. One dependency was NOT
complete at stage time: served Pond.glb still measured 7,053,488 B
(the old bare-feet file), so Pond rows below use the staged boots file
as a dependency, not a live fact. The parent lands after verification.

Built on, not duplicating: deep-research-work (belly params, 60 fps
pipeline, export pipeline, patch outlines), gap-fill-work/game-code
(neighbour switch + push-out + phone-proof + PR reconciliations),
land-push-work (v54 push), pond-boots-work (boots method), video-mocap
BLENDER_STUDY (closed cage + pressure). New standing rules applied:
AGENTS.md/SOUL.md mocap-library + archive rule (index + URLs + hashes
+ mocap + clips in the archive; raw video bytes stay on disk, never
in git), research pass every turn, free tools wired 100%, senses and
actuators wired, staged vs landed reported honestly with evidence.

## 1. Gameplay core — what is playable (staged, code-proven)

All of it is new, additive lab files (see stage/MANIFEST.md); no
existing repo file is overwritten by this stage. Each system has a
test in tests/gameplay.test.cjs — 62 passed, 0 failed
(evidence/test-log.txt). `node --check` passes on all 10 lab files
and the headed script.

- Neighbour switch: tap sets the target, switch runs a 900 ms
  easeInOutCubic camera blend and records lastSwitch; the player
  actually changes. Code-proven; live proof still owed (gap-fill
  staged the v6 implementation, tests 20/20 there — re-verified by
  me in this job: gap-fill 20/20, menus-v6 67/67).
- Building push-out: named AABB depenetration (House 1, Cafe,
  Concert Stage, Boxing Ring). Centre-inside each building pushes
  out to the nearest face with the building named; walking into
  House 1 ends outside it; free-space moves are not pushed.
- D-pad: tap + hold are both in the v54 live code; this stage adds
  the camera-relative wish-vector rule from research (shared by
  D-pad/stick/WASD) as the documented contract for the landing.
- 3D tap poke: tap <300 ms + <10 px + selectables raycast hit =
  poke; tap without a hit = none (no whole-scene raycast).
  Touch mapping: drag = orbit, pinch = zoom, double-tap = frame.
- Save/load: 3 versioned slots, headers/bodies split, corrupt
  slot quarantined (never loaded, never silently deleted).
- Character select: one persistent preview scene — first selection
  builds it once, later selections swap only the GLB group; Play
  keeps the same model with a 0.25–0.5 s camera blend.
- Glass menus: unchanged from live v54 (glass over an always-live
  world, never fullscreen); this stage adds nothing that covers
  the world with a stub canvas.
- Physics: XPBD spring (omega ~13 rad/s, zeta ~0.3: settles ~1 s
  with one small overshoot, proven in test), poke dent ramps
  0.12–0.18 s over a ~0.5 s press, dent + jiggle kept separate
  and summed. Belly caps from research (dent 4–6 cm, overshoot
  <=1 cm) are PROPOSED ONLY — Jay preview required, never
  auto-applied. Live defaults unchanged (Verlet 60/1.4/-9.8,
  XPBD 12/0.12/0.8).

## 2. World building — researched this job, wired as staged patterns

Research pass (actually fetched): Unreal Smart Objects (NPC claims a
slot on a bench/counter/stage, plays the behaviour, releases it —
Fortnite NPC ambient behaviour); base interactable blueprint
(focus radius -> visible prompt -> OnInteract event on use);
Anim Blueprint state machines (flat, not nested) + blend spaces
by speed; crossfade between clips; additive layers over a base
clip (wave while walking); small dense maps beat large empty ones.
No engine code, art, or dialogue copied — patterns rebuilt here.

Wired (stage/lab/gameplay-world.js + gameplay-blend.js):
- The 7 live v6 lots, same ids/coords as served (town-square,
  house-1, cafe, park, beach, ring, stage), with visible interiors
  where v6 defines them (House 1: bed/table/chairs/lamp; Cafe:
  counter/tables/chairs).
- Smart-Object slots: cafe-counter (serve, 1), cafe-table-1
  (sit-chat, 1), house-bed (rest, 1), park-bench (sit-watch, 2),
  stage-spot (perform, 1), ring-corner (train, 2), beach-towel
  (sunbathe, 1). Claim enforces capacity; release frees the slot.
  This sits on top of the v6 NPC walk+dwell tick (breathPhase,
  armSwing, headYaw) — it does not replace it.
- Interactables: focus = nearest within radius; use dispatches an
  OnInteract event with item/kind/actor. Five staged: cafe counter
  (Rest), house bed (Lie down), park bench (Sit), stage (Perform),
  ring (Train).
- Placement validation: inside town bounds, clear of named building
  AABBs (with player radius), min 0.8 spacing from other props.
- Prop physics (small props): grab = kinematic follow, release =
  keep velocity then gravity to rest, poke = impulse. One real bug
  found by the tests and fixed in this job: the first gravity step
  subtracted a constant per frame and a released prop never
  landed; it now accelerates at 9.8 m/s^2 and rests on the ground.
- Animation blending: idle/walk/dwell/interact state machine,
  crossfades (idle<->walk 0.25 s, to interact 0.2 s, from interact
  0.3 s), additive gesture layer that never replaces the base,
  speed blend space (0 = idle, 0.9 = walk, matching the v6 tick).
  Clips are named only where they exist — see §3; no clip invented.

## 3. Characters + animations — audited from the files, not old notes

Method: every served GLB in the v54 repo clone was parsed (GLB JSON
chunk: meshes/images/skins/animations counted). Full table:
stage/characters.json (52 rows). Totals: NO-LIFE (0 anims) 18;
ROOT-BOB-ONLY (AUTHORED_idle_60, root translation only) 3;
ALIVE-AUTHORED-LIFE 1 (Qhala complete); ALIVE-SCENE-EXCERPT-LOOPABLE
1 (Lae'zel, 5 s excerpt, loop-clean to 0.0025); ALIVE-CLIPS 4 (UAL
Mannequin, KayKit Knight, Business Man, Piranha Plant); HAS-CLIPS-
NEEDS-LIFE-CHECK 14 (a clip named 'rigAction'/'AnonRigAction' is
not automatically life); PROP-ACTIONS-ONLY 1 (Jessy 2.0, Esfera
prop actions); UNVERIFIED-ACTION 1 (Melanie LBF RIGAction, content
not verified); PROP/ENV (no character life expected) 9.

Favorites, honestly:
- Adri: AUTHORED_idle_60 root bob only (2.5 s, loop-clean). Needs
  the arms/face layer; walk v2 (CMU 137_38) already baked, Wiggle
  bake + saved full blend still owed.
- Kiriko: 0 anims in both served GLBs. Needs a retarget (plan in
  §4). Spine-stretch clip exists as a separate retarget GLB —
  play once, NOT looped (loop check fails on hip/shin).
- Qhala complete: AUTHORED_LIFE + lash/head shapekey clips — the
  one favorite that is alive now. Wire as default idle.
- Daldri: 0 anims. Needs a retarget; Verlet jiggle bake already
  recorded — wire as jiggle layer, not as idle.
- Pond: 0 anims in the OLD served file. The staged boots GLB has
  PondStep (224-bone tsuyu rig, loop closes exactly) — depends on
  the Pond landing, which was not complete at stage time.
- Jessy 2.0: Esfera prop actions only — not character life. Needs
  a retarget; walk v2 exists; arms T-pose fix is a walk-fix
  dependency.
- Conduit/Kasumi/Chun-li Summer: 0 anims. Melanie: 1 action,
  content unverified — check before wiring. All four are working
  versions (reduced textures, morphs not baked); finished 100%
  versions still owed by all-models-fix.

No T-pose is presented as alive anywhere in this stage. Where a
model has no life, the stage says NO-LIFE-NEEDS-RETARGET with the
plan in §4 — it does not claim a still or a root bob as motion.

## 4. Retarget plans (staged, no baked retarget claimed)

stage/retarget-plans.json. Method (deep-research area-b, in failure
order): per-character bone map from that character's OWN rig
(never another character's map) -> rest poses aligned before
baking -> hips scaled by leg-length proportion -> feet checked
on the floor -> loop check (first vs last keyframe + start/end
velocity) before any clip is called loopable.
Source clips (all free, licence stated): UAL Idle_Loop (Quaternius,
CC0, in-repo UAL Mannequin GLB) as the generic idle source;
Business Man Idle/Idle_Neutral (CC0) as second source; CMU 137_38
walk (free with acknowledgement, no resale of clips) for feminine
walks. Mixamo is NOT used as a redistributable source
(royalty-free but not open-licensed). Tracking CSVs are tracking
data, never playable clips — the only baked retarget on disk
remains the Kiriko spine-stretch GLB, arms not driven.
Dependency: the separate mocap-library job is building organized
animation clips + model test renders. This job consumes its clips
where they exist (animation-library-work/library.json: 10 measured
clips, including the loop-clean AUTHORED_idle_60 set and the
non-loop Kiriko spine stretch) and does NOT duplicate clip
building. Where that job later delivers new clips, the retarget
plans here take them as preferred sources over the generic UAL idle.

## 5. Senses + actuators — wired as staged modules

- Touch: tap/drag/pinch/double-tap (gameplay-touch.js, tested).
- Haptics (Vibration API): poke 15 ms, press/grab 30-60-30,
  switch 20 ms; user-off switch silences everything; unsupported
  device/browser = silent no-op with reason 'unsupported' — never
  a fake buzz, never an error. Tested with an injected vibrate fn.
- Orientation parallax (DeviceOrientationEvent): clamped +/-8
  deg, permission flow (iOS requestPermission injectable; without
  it, no-op), off switch, no sensor data stored or sent. Tested.
- No other free sensory route fits a PWA without a permission or
  hardware the phone may not have; gamepad/gyro extras are not
  claimed. A real phone buzz/parallax proof needs the headed
  check (§7), not a Node test.

## 6. Free tools wiring — blunt status

Full table with licence/cost: stage/free-tools-wiring.md.
WIRED: Blender 5.2 LTS (GPL), Three.js (MIT, live v54), meshopt
decoder (MIT — grep-verified in repo lab.js/lab-glbimport.js;
Kiriko meshopt GLB serves live), MediaPipe (Apache-2.0, tracking
pipeline), ffmpeg + yt-dlp (60 fps pipeline proven: 300 frames
from a 5 s 60 fps clip), CMU + Quaternius CC0 clips (sources
above), Vibration API + DeviceOrientationEvent (this stage).
PARTLY WIRED: Wiggle Bones (installed, proved on a test chain,
per-character bakes owed). RESEARCH/PATTERNS-ONLY: Draco (static
props only — geometry-only, never the animated default), Unreal/
Godot/Jolt patterns (rebuilt, not copied). NOT WIRED: KTX2 — no
toktx/basisu binary on this VM, so the KTX2 asset test is a
staged procedure, not a claim. REJECTED: Unity (Jay's rule),
Mixamo redistribution, paid tiers (nothing bought), verbatim
commercial files, leaked material, guessed URLs.

## 7. Evidence — what exists, what does not

EXISTS (in this job): tests/gameplay.test.cjs — 62 passed, 0
failed (evidence/test-log.txt); node --check on all staged JS;
gap-fill tests re-run by me (20/20) and menus-v6 tests (67/67);
GLB audit from parsed files; live v54 re-verification (cache,
52 names, Adri size); mocap archive index
(stage/mocap-library-index.json: videos 131–134 full, back
catalog 263 mp4s + 114 pose CSVs on disk; the full index lives
in video-mocap/face-mocap-index.md and
animation-library-work/library.json — raw video bytes stay on
disk per the archive rule, never in git).
DOES NOT EXIST (honestly): headed screenshots/video of this
gameplay running on a phone. This subagent has no live browser;
desktop-width screenshots alone are not phone proof. The exact
10-step headed procedure + Playwright skeleton is staged at
stage/headed/PROCEDURE.md + gameplay-headline-check.mjs for the
parent browser task (phone viewport Pixel 7/iPhone 14, fresh
service-worker state, non-zero exit on any failed step). Until
that runs, everything here is STAGED, not PROVEN-LIVE — including
neighbour switch and push-out, which are code-proven but not
phone-proven. That headed run is the single gate between this
stage and "playable live".

## 8. What still needs Jay / parent (not papered over)

- Headed phone proof run (parent browser task) — the gate.
- Pond landing completion (then re-verify PondStep live + the
  224-bone rig mapping in-game, not the old 52-bone mapping).
- Jay preview approval before any staged physics profile goes
  live (belly caps are PROPOSED; suggested physics changes are
  never auto-applied).
- Baked retargets for the 18 NO-LIFE characters + arms/face
  layers for the 3 root-bob-only characters (plans staged here;
  bakes are all-models-fix / mocap-library work).
- Per-character Wiggle/spring bakes; KTX2 asset test (needs the
  tool); finished 100% recovery models; Lae'zel textured GLB;
  belly v3 bake with the closed-cage + pressure parameters.
- Decisions only Jay can make: Facebook 48-video route, PR
  merges, any purchase.
