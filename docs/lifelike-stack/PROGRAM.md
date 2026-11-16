# Lifelike Stack — Program

**Jay's order 2026-11-06 ~01:53:** "We do that wire it all up from the top industry standard stuff u can reach."
**Source:** `~/workspace/research_notes/lifelike-character-animation-industry-st-20261106-0741/report.md` (deep research, 2026-11-06). Follow it — techniques, best examples, sources, §8 DO/RESPOND list, 7-week build order.

## The honest split (read this before claiming anything)

This VM is Linux, no GPU, no Unreal Editor. Two lanes:
- **UE lane (Lyra + GASP + KawaiiPhysics + MetaHuman standard):** can only be PREPARED here — setup package, plugin manifests, Pose Search schema, retarget maps, AnimBP/Control Rig designs, all checkable on paper. It can only be BUILT + PROVEN on a Windows machine with UE 5.8. Never claim an Editor run that did not happen.
- **PWA lab lane (the web game, physics-playground-pwa):** CAN be built + proven HERE with video — procedural life on the real GLB models, FACS face on Adri/Kimiko shape keys, spring physics, touch map, needs/schedule brain. This is where proof lands now.

Lyra Content is UE-Only licence — it stays inside Unreal products, NEVER into the PWA. The PWA uses our own GLBs only.

## Stages (report's 7-week order)

| # | Stage | Lane | Status |
|---|-------|------|--------|
| 1 | Lyra + GASP motion matching (Pose Search + Chooser + BlendStack; state machine for crowds/low-end; warping + Foot Placement + Leg IK) | UE — prepare | STAGED 2026-11-06 — package in `stage1-lyra-gasp/` (12 files, verified: JSONs parse, dataset 22 rows, .uproject still 5.8). Gaps named: female walk/run/turn/start-stop sets (GAP rows in CSV — GASP clips fill day one); BlendStack .uproject name unconfirmed for 5.8; Lyra 5.3-vs-5.8 decision is Jay's; Editor pass + phone cost measurement owed on the Windows/UE machine. |
| 2 | Procedural life layer — NEVER still: breathing, blink (15–20/min, 100–400 ms, close fast/open slow), gaze + saccades (2–5/sec, 20–50 ms), micro-sway, weight shift; stack order idle→locomotion→reach/grab→gaze→breathing→saccades→blink→head; eyes→head→shoulders | PWA lab (proof) + UE design | RUNNING 2026-11-06 (agent 38c7fa02) |
| 3 | Systemic face — FACS / 52 ARKit blendshapes, ~7 base emotions + composites, emotion-tagged dialogue, look-at + saccades in idles, viseme lip sync (Audio2Face later, PC only) | PWA lab (proof) + UE design | queued |
| 4 | Secondary-motion physics — KawaiiPhysics (MIT, Verlet) for hair/breasts/butt/skirt; Chaos Cloth for ONE hero garment only; VaM Naturalis as the grab-response reference | UE spec + PWA tuning | queued |
| 5 | Touch / response — graded poke/touch map, gaze tracking the player, attention + awareness, VR Kanojo zero-distance touch as reference | PWA lab (proof) + UE design | queued |
| 6 | Needs / schedule / relationship brain — needs vector, daily schedule, utility scorer, Stardew-style hearts, memory; GTA V task trees + RDR2 day schedules + inZOI needs as references | PWA lab (proof) + UE design | queued |

Plus report §8 DO/RESPOND list (daily routine, social/milestones, graded touch/poke, ambient awareness, movement/play) — wired in as the stages land.

## What already exists (do not redo)

- `~/workspace/island-wiring/systems/animation/` — animation research + idle_selector.mjs + tests + stage_expression_map.json
- `~/workspace/island-wiring/systems/life-sim/` — life-sim research + src + tests
- `~/workspace/facs-wiring/` — FACS tables (facs_map.py, facs_tables.json), models, proof, tests
- `~/workspace/bio-response/` — bio-response sim, 19/19 tests (lust stages 0/20/40/60/85, caps 3/5/6/6/6)
- `~/workspace/models-do-top15/` — retarget prep (15 clips, CSVs, face mappings)
- `~/workspace/lyra-5.8-skeleton/`, `lyra-pattern/`, `lyra-mobile-project-skeleton/` — UE project skeletons (no Content, no Editor here)
- `~/workspace/lyra-linux-fix.md` — Lyra fork/Content verdict (mhvnsnt/Lyra has Content, UE 5.3; engine fork is release/5.8)
- Live PWA lab: `~/workspace/integrated-rebuild/` (staged game) + `~/workspace/live-fix/land/` (staged fixes)

## Rules (standing)

- Free/industry-standard only: GASP (free, Epic), KawaiiPhysics (MIT), MetaHuman/FACS/ARKit standards, Audio2Face, Cascadeur free tier. NO paid tool/model/GPU without Jay's separate approval.
- NO commercial game code/models/art/audio/logos/dialogue copied in, even privately. Patterns measured + rebuilt in our own code. Open-licensed bases only, licence per file.
- Private repo only (mhvnsnt/physics-playground-pwa). Model files/derivatives never public.
- PROOF per stage: video of the real thing moving in the actual game/lab. Never a still as motion, never staged described as landed. Report staged vs landed honestly + what is owed next.
- Do NOT fight the v151 anus-fix agent for the Blender slot — it holds BLENDER-LOCK. Queue Blender work behind it. Start with work that needs no Blender. Do NOT touch Qhala (parked), the live site, or the v151 blend.
- NEVER kill/stop a long-running job without asking Jay first.
- Plain simple language; detail in the work + visuals, not text walls.

## Stage logs

- Stage 1: `stage1-lyra-gasp/` — agent spawned 2026-11-06.
- Stage 2: `stage2-procedural-life/` — agent spawned 2026-11-06.
