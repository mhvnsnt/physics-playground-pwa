# Adult systems — WIRED.md (island game, Group 2)

Staged only. System-level notes only (timing, posture, rhythm, progression).
No graphic sexual detail. All paths are under
`~/workspace/island-wiring/systems/adult/`.

## Wired (staged module + passing test)

| Tool / piece | What it does | Licence / cost | Status + proof |
|---|---|---|---|
| Act catalog data (`acts.json`) | The 40 ACTS-CATALOG motion entries (G1–G16, K1–K4, S1–S6, P1–P5, O1–O9) as data: id, group, name, status, minStage (PROPOSED), baseGain (PROPOSED), ARKit channels, OWED reason where owed. Plus the fast-track table (FT1–FT3) with first/repeat gains, consent + stage requirements, memory flags, and the 5 fast-track rules. | Own data from our catalog; free | **WIRED** — `acts.json`. Counts verified by test: 6 TRACKED / 23 AUTHORABLE / 11 OWED (see count note below). |
| Stage-progression engine (`stage_engine.mjs`) | Hidden meter 0–100, 5 stages, DECIDED canonical thresholds (Unaware 0, Curious 20, Awakened 40, Frenzy 60, Insatiable 85; caps 3/5/6/6/6), daily cap +15, repeat penalty (1 / 0.5 / 0.25), stage gating, OWED-act lock, progressive reveal, consent step (revocable), D/s mode (consent-gated, never a stage), fast-track skyrocket (first-time big gain + memory flag + mandatory aftercare), aftercare, end-of-day reset, serialize/deserialize. | Own code; free | **WIRED** — `stage_engine.mjs` + `stage_engine.test.mjs`. **13/13 tests pass** (`node --test stage_engine.test.mjs`, 2026-11-04). |
| Studio / photo mode (`studio_mode.mjs`) | HS2-studio pattern in our code: camera state (FOV/distance/height/orbit/tilt, clamped), 5 framing presets, 3-point light rig + 5 light presets + colour temperature, HDRI slot, scene save/load + validation, free-play flag. | Own code; free | **WIRED** — `studio_mode.mjs`, tested in `stage_engine.test.mjs` (framing, clamping, light presets, serialize round-trip — all passing). |

## Reused (already built elsewhere, recorded — not re-claimed as new)

| Piece | Path |
|---|---|
| Acts catalog source (71 entries incl. sibling) | `~/workspace/mature-faces-actions/ACTS-CATALOG.md` (+ `CATALOG.md`) |
| ARKit 52 channel names + FACS tables used by act channels | `~/workspace/face-tongue-wiring/ark52.json`, `~/workspace/facs-wiring/facs_tables.json` |
| Face channel maxima the TRACKED statuses rest on (e.g. 168 jawOpen 0.91, browInnerUp 1.00 in 156) | `~/workspace/mature-faces-actions/` reports; `~/workspace/mocap-library/MASTER-INDEX.md` |
| Direction doc the stage system follows | `~/workspace/island-wiring/stage/docs/island-game-direction.md` §3 |

## Blocked

| Item | Exact blocker |
|---|---|
| (none in this system) | — |

## Owed (exact missing piece)

| Item | What is missing |
|---|---|
| OWED acts (11): G5, S1, S2, S3, S6, P1–P5, O6 | No tracked clip/control exists. Locked in the engine (gain 0). Needs Jay's clips per ACTS-CATALOG top-10 (solo-act clip, two-person side-view rhythm clip, lemon fill/hold/release clip, cheek-suck clip) and/or the mesh cheek/nose measurement build. |
| Cheek/nose mesh proxy | The single highest-leverage fix (unlocks G5, O1–O3 cheek parts, O6, O7): a 478-mesh cheek-height + nose-wrinkle measurement validated against DISFA AU6/AU9 curves. Unbuilt. |
| HDRI asset for studio mode | The `hdri` slot exists in the scene format but no HDRI file is staged. Needs a CC0 HDRI (e.g. Poly Haven, CC0) picked and staged; downloads are a separate step. |
| Design-doc numbers | Thresholds, per-act gains, decay on/off, and stage reversibility are PROPOSED in the engine (direction doc leaves them unconfirmed). The design doc must confirm or change them — they live in one `PROPOSED` object for that. |
| Per-character leanings (rough/fast, CNC, dominance type, or none) | Discovery data does not exist yet: leanings are discovered through play and must be authored per character in the design doc / quest data. No character is assigned a leaning in this pass. |

## Count note (catalog inconsistency, recorded honestly)

Per-entry statuses in ACTS-CATALOG sum to 6 TRACKED / 23 AUTHORABLE /
11 OWED, but its Counts table says 6/22/12. The difference is S5 (head
tilt back + face pairing): its entry says AUTHORABLE ("dedicated clip
OWED") while the table counts it OWED. `acts.json` follows the per-entry
status (S5 AUTHORABLE); the test asserts 6/23/11 and documents the
mismatch. The catalog's own totals should be reconciled by whoever owns
that file — this job does not edit it.
