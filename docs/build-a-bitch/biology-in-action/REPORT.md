# BIOLOGY IN ACTION — LIFE CUT · REPORT

Finished 2026-11-10 (finisher lane, owner order: "get the life cut done").
This is the non-sexual clinical/life cut only: Adri (fictional stock model),
fully clothed, everyday settings, documentary framing, telemetry overlay
throughout; every number on screen is a biology-module output.

## Deliverable

- **Film:** `~/workspace/your_files/adri-biology-life-cut-20261109.mp4`
  - 2,799,138 bytes · sha256 `c06a4a4804adae92dd081df64dfe5527f00de35aa2dd0b368910fdae7caf58ce`
  - ffprobe: H.264 (High), 600×600, 30 fps, **1,836 frames, 61.2 s**, yuv420p,
    1 video stream, no audio (the Life Cut is a silent frame sequence by
    design; the timeline carries no audio).
  - Full decode verified (`ffmpeg -v error -i … -f null -` → clean).
- **Frames:** `life-cut/frames/f0000.png … f1835.png` — 1,836/1,836,
  contiguous, zero gaps (verified by directory scan, not logs).
- **Source data:** `life-cut/timeline.json` (sim computed 2026-11-09 by
  `sim-life.mjs` from the landed engine modules + Adri/Megami profiles).

## How it was finished

The lane had stalled at capture on 2026-11-09 with 706/1,836 frames and the
capture loop dead. This lane resumed capture from f0706 — no finished work
was restarted. One repair was required: `capture.py` pointed at the full
Chromium 1243 build, which no longer exists on this box, and
`/opt/meta-chromium/chrome` refuses scripted launch (Hatch WebGL domain
policy). `life-cut/capture2.py` is capture.py with only the executable
changed to the matching **Chromium headless-shell 1243** build (same engine
build; what every other lane on this box uses), `headless=True`, and
`--use-angle=swiftshader`. Before the run, a smoke render of f0706 was
compared against the original-capture f0705: visually identical scene,
overlays and rendering. Capture ran detached (`finish_capture2.sh` /
`runloop2.sh`), survived two runtime restarts, and completed at
2026-11-10 19:15 UTC. Assembly: `ffmpeg -framerate 30 -i frames/f%04d.png
-c:v libx264 -pix_fmt yuv420p -crf 18`.

## Per-segment verdict (frame ranges from the timeline data itself)

| # | Segment | Frames | Verdict |
|---|---|---|---|
| — | Title card | 0–17 (18) | ✅ On screen: "BIOLOGY IN ACTION — LIFE CUT", her profile id, non-sexual life-layer footer |
| 1 | BIG MEAL → FULL | 18–287 (270) | ✅ Stomach fill vs her 800 mL comfort, satiety, belly protrusion in mm credited to the deformation module, gastrocolic/bowel state as telemetry |
| 2 | WORKOUT → EXERTION | 288–545 (258) | ✅ HR 126 bpm / respiration / exertion axis / sweat / fatigue vs her ceiling 48, all engine-labelled |
| 3 | STOMACH BUG → VOMIT | 546–935 (390) | ✅ Phase discipline visible in telemetry (prodrome hypersalivation → retch with emitter 0 → involuntary expulsion events); event banner cites volume bounded by stomach fill and stream 2.5 m/s [DERIVED]; colour from stomach contents with bile shift; 3 engine-emitted events. Parameter panel on screen throughout (below) |
| 4 | ROAD TRIP → BLADDER LIMIT | 936–1295 (360) | ✅ Fill climbs to her 320 mL capacity, urgency % of limit, "Next services 8 miles"; resolution is telemetry-only: "272 mL voided behind the closed door · shown as a number, not a scene" — no graphic content, bowel state telemetry-only, as specified |
| 5 | PROFILE SWAP — MEGAMI PROFILE | 1296–1535 (240) | ✅ Same schedule re-run with Megami's profile driving Adri's rig; divergences called out on screen (her comfort 1000 mL vs Adri 800; vomit threshold 0.78 vs Adri's crossed 0.45; bladder capacity 420 vs 320 mL) |
| 6 | CLINICAL DISTENSION LAB | 1536–1835 (300) | ✅ Schematic instrument view (no body display): balloon volume ramp/hold/release, rectal pressure trace vs her resting 48 mmHg, compliance curve, RAIR state (armed → ACTIVE at threshold), accommodation %, markers from her profile (first sensation 48 mL · urge 239 mL · max tolerated 478 mL; RAIR ~20 mL). **Balloon expulsion test included:** push vs sphincter coordination trace, result "EXPELLED at 30 s — inside the 60 s clinical window" |

Spot-checks were viewed by the finisher's own eyes at f0005, f0100, f0400,
f0600, f0705, f0800, f1100, f1290, f1400, f1650, f1800.

## Parameter panels (Addendum 2)

The REALISTIC vs PERFORMANCE panels are part of the rendered film, carried
in the timeline frame data and drawn by the page — not added in the edit:

- **Vomit segment** panel cites **GAG-VOMIT-SCIENCE §11**: retch mean
  69 mmHg / expulsion mean 82 [VERIFIED · Iqbal]; stream 2–3 m/s [DERIVED],
  0.4–1.35 L declining series [VERIFIED]; retch expels nothing, then one
  expulsion [VERIFIED]; performance set (6–10 m/s, constant max heaving,
  simultaneous retch+expulsion) labelled [CONVENTION] — shown as data only.
- **Lab segment** panel cites **PRACTICE-STUDY §6**: RAIR onset [M],
  IAS release 30–90 s [E], peak window [I], residual ~2 h claim [L] with the
  honest note "permanent loosening per session: NO supporting source [M] —
  engine has no such accumulator".
- The film RUNS the realistic set in both segments; the performance set
  never renders as an alternate cut.

## Gaps and defects — named, nothing hidden

1. **Kimiko: no segment.** No model, biology profile, or rig mapping for
   Kimiko exists in this build system, so her leg of the three-bodies
   version cannot be produced. Not faked, nobody swapped in. The gap stands
   exactly as recorded on 2026-11-09.
2. **Lab title overlap (presentation defect).** In lab frames the telemetry
   panel overlaps the instrument view's title line ("RECTAL DISTENSION —
   INSTRUMENT VIEW (schematic)") — the title is partially covered. All
   traces, markers and values remain fully readable. It is a page-layout
   collision in `life-cut/www/index.html`, present in the source render,
   not an encode artifact; fixing it means re-rendering the lab segment
   after a page fix, which was out of this lane's finish-the-film scope.
3. **Renderer changed mid-film (disclosed, verified harmless).** Frames
   f0000–f0705 were captured 2026-11-09 with full Chromium 1243 (xvfb);
   f0706–f1835 with Chromium headless-shell 1243 (same engine build) after
   the full build vanished from the box. Smoke-frame comparison at the seam
   (f0705 vs f0706) showed identical rendering.
4. **Unused timeline fields.** `graphP` and `stim` are null in all 1,836
   frames — the page never consumed them; the lab schematic renders from
   the `lab` field + `meta.labMarkers` instead. No film content is missing
   because of this; noted so nobody chases them as a lost feature.
5. **Repo landing not done by this lane.** The prior finishers' plan also
   landed the film set into physics-playground-pwa
   `docs/build-a-bitch/biology-in-action/` (sibling of `biology-runtime/`).
   This lane's deliverables were the film + this report; the landing set is
   staged and ready in `landing/` (README, sim-life.mjs, timeline.json,
   profiles/, www/) and `repo-landing/` holds a prepared clone — the PR
   step remains for the parent to route.
6. **The three earlier explicit-scene lanes stay closed** — none of that
   material exists in, or was revived for, this film.

## Files this lane touched

- `life-cut/capture2.py`, `life-cut/runloop2.sh`, `life-cut/finish_capture2.sh` (new; originals untouched)
- `life-cut/frames/` (completed: +1,130 frames, f0706–f1835)
- `watch_finish.sh` (watcher; relaunches the v2 loop)
- `CHECKPOINT.md` (lane record), `STATUS-FINISHER.log` (appended by the loops)
- Deliverable: `~/workspace/your_files/adri-biology-life-cut-20261109.mp4`
