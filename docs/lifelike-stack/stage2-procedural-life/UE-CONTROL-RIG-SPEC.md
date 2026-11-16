# Stage 2 — Procedural Life Layer: UE Control Rig / AnimBP design spec

**Purpose:** build the same stack in Unreal (Lyra lane) without re-researching. One page. All numbers are the research numbers from the PWA layer — see `DESIGN.md` for sources. Nothing here was run in Unreal Editor (no Editor on this VM); this is a build-ready design, not a proven UE run.

## Controller order (AnimBP, top to bottom — execution order matters)

From the USC/ICT stack (research report §2). Each node runs in this order; later nodes add on top of earlier ones, never replace them.

| # | Node / layer | What it does | Key numbers |
|---|---|---|---|
| 1 | World offset | Root motion / world placement (unchanged) | — |
| 2 | Idle motion | Base idle clip (Pose Search idle or UAL Idle_Loop retarget). Frozen-looking on its own — the layers below are the life | 3–5 idle variants, cross-faded by timer + mood, 20–45 s per variant, 1.5 s crossfade |
| 3 | Locomotion | GASP motion matching (Pose Search + Chooser) or state machine on low-end; overrides idle for the legs. Life layers keep running during it | Walk 24 frames / 2 steps per sec; arms opposite legs; pelvis S-curve |
| 4 | Animation (upper body) | Non-locomotive / upper-body layer (carry, hold, task) | Linked Anim Layers per activity set |
| 5 | Reach | Hand IK toward a target (prop / touch point) | Stage 5 owns the input; node exists now as a slot |
| 6 | Grab | Hand close / grip once the reach lands | Stage 5 |
| 7 | Gaze | Eye look-at (player camera / POI / touch point) + triangular face scan (left eye → right eye → mouth) + eye-contact lock | Lock mean 3.3 s, then glance away 0.5–1.5 s; saccades 2–5/sec, 20–50 ms, 300–500°/s; micro-saccades 0.2–0.5° at 1–2/sec while locked |
| 8 | Breathing | Chest/diaphragm additive: spine_02–04 + clavicle rotation, chest rise 1–2 cm, rate/depth from an exertion/emotion variable | Rest 12–16/min; sigh = one long exhale + shoulder drop every 45–90 s; never a single loop — vary amplitude with slow noise |
| 9–10 | Eye saccades | Blended with gaze (node 7): the fast jump itself, separate from the target choice | Same numbers as node 7; eyes move FIRST |
| 11 | Blink | Lid close/open on the ARKit eyeBlink weights (or lid bones on a lighter head) | 15–20/min, 100–400 ms, close fast / open slow, log-normal intervals, occasional double-blink, suppress a beat when staring |
| 12 | Head | Nods, shakes, tilts, backchanneling; follows gaze with lag | Follows only past ~15–20° gaze; head lags eyes (τ ≈ 0.3 s); shoulders only for large turns (gaze > 45° or head > 25°) |

## How to build it (UE 5.8, Lyra + GASP base)

- **Control Rig:** one `ProceduralLife` Control Rig on the heroine, layered after the GASP AnimBP output (use a Control Rig node in the AnimGraph, post-BlendStack). Expose one `Emotion/Exertion` struct input (lust stage 0/20/40/60/85 + exertion 0–1) — the same single drive as the PWA layer. No per-channel spaghetti: one input, the rig solves the rest.
- **Gaze:** `LookAt` Control Rig node for the eyes (two eye controls), driven by a gaze-target variable; saccades as a small Blueprint timer that retargets the look-at point (triangular scan points as three named sockets on the player's face: left eye / right eye / mouth). Head: `Aim` / rotation node with the 15–20° deadband and a lag (use a `Damper` / interpolation node, τ 0.3 s). Shoulders: same, gated.
- **Breathing:** additive Control Rig curve on spine_02–04 + clavicles, driven by a breath-phase variable (rate from the exertion/emotion input, 12–16/min at rest, clamped per stage — never the 40/min lab max). Add a slow-noise modifier to the amplitude so no two breaths match.
- **Blink:** `Blink` as a Control Rig function (lid controls or ARKit eyeBlink weights 0–1, close 0.05 s / open 0.133 s). Interval from a log-normal random node (median 3.5 s), double-blink 17% of events. Suppress while the gaze lock is fresh.
- **Micro-sway / weight shift:** layered noise (use Unreal's `Noise` node or a Blueprint value-noise function, 3 octaves) on spine/head, ±0.5–1°; weight shift as a timed pelvis-roll target every 3–7 s, 0.8 s blend, one knee softens via the leg IK chain.
- **Face:** this spec covers gaze/blink/head only. The 52-ARKit/FACS face system is Stage 3 — it must drive the SAME eyeBlink weights and eye look-at, not a second blink driver.
- **Phone note:** full MetaHuman (700–800 joints) is not the phone heroine. Use the 52-ARKit standard on the lighter head rig; LOD the face hard at distance. GASP motion matching is 0.25 ms/char vs 0.008 ms/char for a state machine — fine for one heroine on a flagship, state machine for crowds/low-end, same clip library.

## Verification (UE lane, when an Editor is available)

1. Play the Lyra map with the rig on: 60 s idle, no input — count blinks (expect 15–20/min), saccades (2–5/sec), breaths (12–16/min) from the rig's own event log, same as the PWA proof.
2. Walk her: breath rate/depth must rise, layer must keep running (no frozen face mid-walk).
3. Gaze target jump 30°: eyes snap in one frame, head follows after the deadband, shoulders stay still.
4. Never present a still as motion: record a video, watch it, same bar as the PWA lane.
