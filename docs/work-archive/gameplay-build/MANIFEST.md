# STAGE MANIFEST — gameplay build, 2026-11-04

STAGED ONLY — nothing pushed, nothing landed, nothing merged by this job.
Base: live v54 (52 Models entries, verified 2026-11-04 by re-checking
sw.js = physics-playground-v54, models-data = 52 names, Adri.glb =
85,331,312 B). Pond landing was NOT complete at stage time: served
Pond.glb still measured 7,053,488 B (old file), so Pond rows here use
the staged boots file as a dependency, not a live fact.

Landing order (parent): (1) gap-fill lab-menus-v6-world.js first
(neighbour switch + push-out, already staged there, tests 20/20);
(2) this stage's new lab files as NEW files (no existing repo file
is overwritten by this stage except sw.js cache bump, parent's call);
(3) models.json/data entries only for GLBs actually landed.

| Staged file | Repo path on landing | What it is | Test |
|---|---|---|---|
| stage/lab/gameplay-touch.js | lab/gameplay-touch.js (NEW) | Tap/drag/pinch/double-tap classification (300 ms, 10 px thresholds) | gameplay.test.cjs |
| stage/lab/gameplay-haptics.js | lab/gameplay-haptics.js (NEW) | Vibration API: poke 15 ms, press/grab 30-60-30, switch 20 ms; off switch; silent no-op when unsupported | gameplay.test.cjs |
| stage/lab/gameplay-pushout.js | lab/gameplay-pushout.js (NEW) | Named-building AABB MTV push-out (House 1, Cafe, Concert Stage, Boxing Ring), same geometry as gap-fill stage | gameplay.test.cjs |
| stage/lab/gameplay-switch.js | lab/gameplay-switch.js (NEW) | Neighbour switch state machine, 900 ms easeInOutCubic blend, lastSwitch record | gameplay.test.cjs |
| stage/lab/gameplay-physics.js | lab/gameplay-physics.js (NEW) | XPBD spring (omega 13, zeta 0.3), poke dent ramp, dent+jiggle summed, belly caps | gameplay.test.cjs |
| stage/lab/gameplay-preview.js | lab/gameplay-preview.js (NEW) | One persistent preview scene, group swaps only, Play keeps same model (0.25–0.5 s blend) | gameplay.test.cjs |
| stage/lab/gameplay-save.js | lab/gameplay-save.js (NEW) | 3 versioned save slots, corrupt-slot quarantine | gameplay.test.cjs |
| stage/lab/gameplay-senses.js | lab/gameplay-senses.js (NEW) | DeviceOrientation parallax, clamped +/-8 deg, permission + off switch, no data stored/sent | gameplay.test.cjs |
| stage/lab/gameplay-world.js | lab/gameplay-world.js (NEW) | 7 v6 lots, Smart-Object slots (claim/release/capacity), interactables (focus radius + OnInteract), placement validation, prop grab/hold/release physics | gameplay.test.cjs |
| stage/lab/gameplay-blend.js | lab/gameplay-blend.js (NEW) | Animation state machine: idle/walk/dwell/interact, crossfades, additive gesture layer, speed blend space | gameplay.test.cjs |
| stage/characters.json | — (data, do not land as-is) | All 52 live models audited from GLB JSON chunks: meshes/images/skins/anims + life status | JSON parses; audit script in REPORT |
| stage/retarget-plans.json | — (plan only) | Per-favorite retarget plans + CC0/CMU source clips; NO baked retarget claimed | JSON parses |
| stage/physics-profiles.json | — (profiles, PROPOSED) | Kiriko belly caps + runtime XPBD profiles; Jay preview required before live use | JSON parses |
| stage/mocap-library-index.json | — (index only) | Mocap archive index (videos 131–134 full; back catalog counted: 263 mp4s, 114 pose CSVs on disk; full index in face-mocap-index.md + animation-library-work/library.json) | JSON parses |
| stage/free-tools-wiring.md | — (doc) | Free-tools wiring table with licence/cost/status per tool | — |
| stage/headed/PROCEDURE.md + gameplay-headline-check.mjs | — (parent browser task) | 10-step headed phone proof checklist + Playwright skeleton (NOT RUN here) | Script prints NOT-RUN status |
| tests/gameplay.test.cjs | — (test only) | 62 assertions across all modules above | 62 passed, 0 failed (evidence/test-log.txt) |

Deliberately NOT in this stage: any repo file edit, any .blend, any GLB,
any baked retarget, any commercial-game file, any guessed URL, any
claimed live change, any headed screenshot (no live browser in this job).
Dependencies (other jobs, not duplicated): gap-fill v6 patch, belly v3
bake, Pond landing, all-models-fix, mocap-library clips.
