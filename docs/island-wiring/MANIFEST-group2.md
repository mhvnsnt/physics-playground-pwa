# MANIFEST — Group 2 (adult / animation / audio / production)

Island game job, 2026-11-04. Staged only, in `~/workspace/island-wiring/systems/`.
Group 1 (life-sim / maker / world / NPC AI) is a sibling's work in the same
`systems/` folder — this manifest covers Group 2 folders only
(`adult/`, `animation/`, `audio/`, `production/`) and nothing in it
overwrites Group 1 files.

## Test run (2026-11-04, one command, from `systems/`)

`node --test adult/stage_engine.test.mjs animation/idle_selector.test.mjs audio/audio_hook.test.mjs production/budget_check.test.mjs`
→ **32 tests, 32 pass, 0 fail.** (Adult 13, animation 9, audio 4, production 6.)

## Counts per system

| System | WIRED | REUSED | BLOCKED | OWED | Tests |
|---|---|---|---|---|---|
| Adult | 3 | 4 | 0 | 5 | 13 |
| Animation | 2 | 8 | 0 | 10 | 9 |
| Audio | 4 | 3 | 3 | 3 | 4 |
| Production | 4 | 7 | 0 | 5 | 6 |
| **Group 2 total** | **13** | **22** | **3** | **23** | **32** |

Counts count the rows in each system's WIRED.md tables. OWED rows group
related missing pieces (e.g. adult "OWED acts (11)" is one row covering 11
acts; animation's 10 rows cover the per-character retargets + proxies).

## Wired (new staged work)

- **Adult:** `adult/acts.json` (40 catalog entries + fast-track table FT1–FT3);
  `adult/stage_engine.mjs` (meter/stages/consent/D/s/fast-track/aftercare);
  `adult/studio_mode.mjs` (HS2-studio-pattern camera + lights + scene format).
- **Animation:** `animation/stage_expression_map.json` (stage → ARKit targets);
  `animation/idle_selector.mjs` (live-clip → UAL-retarget → owed picker + stage layers).
- **Audio:** `audio/audio_manifest.json` (12 slots, licence per slot);
  `audio/audio_hook.mjs` (trigger resolution + procedural breath/ocean beds).
- **Production:** `production/quests.json` (format + 4 slice-1 quests, draft);
  `production/strings.en.json` (localization-ready source table);
  `production/budgets.md` (phone-first per-asset budgets);
  `production/budget_check.mjs` (validates budgets vs measured inventory).
- Every system folder also has `RESEARCH.md` (best-in-class reference per
  system + top-10 tools with licence/cost each) and `WIRED.md` (per-tool
  WIRED / REUSED / BLOCKED / OWED table).

## Reused (22 — recorded, never re-claimed as new)

- Adult: ACTS-CATALOG.md + CATALOG.md; ark52.json + facs_tables.json;
  mocap-library maxima; island direction doc.
- Animation: mocap-library (376 entries); retarget-plans.json;
  characters.json; facs-wiring tables/code/tests; face-tongue-wiring
  (ark52, LiveLink receiver, blink proof); gameplay-build physics-profiles;
  deformation-work pipeline; toolchain Wiggle Bones record.
- Audio: ffmpeg 8.1.2 (toolchain); animation stage breath rates; production
  string table (voice route).
- Production: glb_optimize.py; split_piece.py + push_chunk.sh;
  blender_queue.sh; TOOLCHAIN.md; characters.json; existing test suites;
  island direction doc.

## Blocked (3 — all in audio)

- BBC Sound Effects as a shipped source (RemArc: personal/educational/research only).
- Coqui XTTS-v2 weights (CPML non-commercial only; code is fine).
- ElevenLabs cloud TTS (cloud + metered free tier; local engines first).

## Owed (23 rows — the honest gap list)

- **Adult (5):** 11 OWED acts (G5, S1–S3, S6, P1–P5, O6) — locked in the
  engine until clips exist; cheek/nose mesh proxy (highest-leverage fix);
  HDRI asset for studio mode; design-doc numbers (gains/decay/
  reversibility are PROPOSED — thresholds are DECIDED: canonical
  0/20/40/60/85, caps 3/5/6/6/6, settled 2026-11-05); per-character leanings (rough/fast, CNC,
  dominance type, or none — discovered through play, never assumed).
- **Animation (10):** Qhala walk retarget (bip_ names first); Kiriko idle +
  walk; Daldri idle; Jessy idle + arms fix; Adri walk v2 Wiggle bake;
  Pond idle (after landing, 224-bone rig); Melanie action verification;
  breathing proxy S6; cheek/nose mesh proxy; per-character stage-expression
  verification (all stage values PROPOSED until a tracked clip confirms them).
- **Audio (3):** all 10 file slots (no audio file downloaded or verified);
  character voices (no model picked, no lines); breath-rate measurement.
- **Production (5):** GLB slimming for all 30 failing files (slice-1 scene
  110.6 MB vs 30 MB target); texture-resolution verification (unchecked);
  translation files (only `strings.en.json` exists); quest content
  confirmation (4 quests draft; Daldri onward not written); CI wiring for
  the four new test files.

## Notes / discrepancies found and recorded

- ACTS-CATALOG counts table says 6/22/12 (TRACKED/AUTHORABLE/OWED) but its
  per-entry statuses sum to 6/23/11 — S5's entry says AUTHORABLE while the
  table counts it OWED. `acts.json` follows the per-entry status; recorded
  in `adult/acts.json` (note) and `adult/WIRED.md`. The catalog file itself
  was not edited.
- No Blender was run in this job; no GLBs, videos, or model files were
  produced; no audio files were downloaded; nothing was bought; no paid
  tool is listed as used (Auto-Rig Pro ~$40 is listed in animation
  RESEARCH.md as NOT bought).
- Stage thresholds are DECIDED (canonical 0/20/40/60/85, caps 3/5/6/6/6,
  settled 2026-11-05). All other numbers — act gains, fast-track gains,
  stage-expression values, breath rates, quest rewards, and budget targets —
  are PROPOSED where the direction doc leaves them unconfirmed — each lives
  in one labelled place so the design doc can change it.
