# Audio — WIRED.md (island game, Group 2)

Staged only. All paths under `~/workspace/island-wiring/systems/audio/`.

## Wired (staged module + passing test)

| Tool / piece | What it does | Licence / cost | Status + proof |
|---|---|---|---|
| Audio manifest (`audio_manifest.json`) | 12 slots: 5 area/time beds, 3 one-shots + splash, UI click, breath synth bed, ocean synth bed, voice route. Each slot: trigger, loop length, where to find a free file, licence, file status. | Own data; free | **WIRED** — `audio_manifest.json`. Test asserts 12 slots / 10 OWED / 2 WIRED-procedural, every slot licensed. |
| Playback hook (`audio_hook.mjs`) | `resolveTrigger(event)` maps game events (enter-area, night-falls, footstep, ui-tap, splash, close-up, dialogue-line) to manifest slots; OWED file slots resolve to the synth fallback or silence, never a fake file. `breathParams(stage)` + `oceanParams()` return Web Audio node-graph parameters (breath LFO rate/depth follow stage; brown-noise ocean swell). | Own code (Web Audio); free | **WIRED** — `audio_hook.mjs` + `audio_hook.test.mjs`. **4/4 tests pass** (`node --test audio_hook.test.mjs`, 2026-11-04). |
| Procedural breath bed | Breathing as synthesis (noise + low sine + breath LFO), rate 14/min (Unaware) → 27/min (Insatiable), depth 0.15 → 0.4. No recording needed. | Own code; free | **WIRED** — in `audio_hook.mjs`, tested. |
| Procedural ocean bed | Brown noise + lowpass + slow swell LFO (~12 s period) for the beach until a verified CC0 waves file lands. | Own code; free | **WIRED** — in `audio_hook.mjs`, tested. |

## Reused (already built elsewhere — recorded, never re-claimed as new)

| Piece | Path |
|---|---|
| ffmpeg 8.1.2 (conversion/loop-trimming route for staged files) | `~/workspace/toolchain-wireup/TOOLCHAIN.md` (verified version) |
| Stage breath rates the hook follows | `~/workspace/island-wiring/systems/animation/stage_expression_map.json` |
| String table the voice route reads from | `~/workspace/island-wiring/systems/production/strings.en.json` |

## Blocked

| Item | Exact blocker |
|---|---|
| BBC Sound Effects as a shipped source | RemArc licence is personal/educational/research use only — it cannot ship in a distributed build. Reference only, never a file source. |
| Coqui XTTS-v2 weights | Coqui Public Model Licence is non-commercial only. Code (MPL-2.0) is fine; the weights are rejected. |
| ElevenLabs cloud TTS | Cloud dependency + metered free tier; local engines (Piper/Kokoro) come first. Not wired. |

## Owed (exact missing piece)

| Item | What is missing |
|---|---|
| All 10 file slots (beach_waves, lake_calm, forest_birds, village_day, night_crickets, footsteps_grass, footsteps_sand, ui_click, splash, voice_lines) | No audio file has been downloaded or verified. Each needs: a specific file picked from the manifest's source, its own page checked (CC0 filter), download + ffmpeg convert to OGG/M4A + seamless-loop trim, then staged with its licence recorded. Downloads are a separate step. |
| Character voices | No voice model picked per character, no lines recorded or synthesized. Design doc must choose Piper vs Kokoro and a voice per character (original voices only — no cloning of a real person). |
| Breath-rate measurement | Breath rates in the hook (14→27/min) are authored starting points shared with the animation stage map; the S6 breathing proxy is OWED, so no measured rate exists yet. |
