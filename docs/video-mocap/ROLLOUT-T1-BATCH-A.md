# ROLLOUT T1 — Batch A (FAIL queue) — v3 pipeline re-run

Batch agent report to the T1 coordinator. 9 clips, by rank: 70, 111, 133, 49, 13, 112, 363, 384, 8.
Pipeline: v3 (`mocap_pipeline.py --only clean,recover,regions,overlay,gate`, recover included, no re-track, no re-download, no Blender). Viewer: 60 Hz `viewer.py analyze --bone-list current` on the finished overlay, full frames, merged into each `vNNN_gate_v2.json` under `"viewer"`. Two 15-frame consecutive contact sheets watched per clip (saved in each clip dir under `t1_sheets/`; full sheet sets in `/tmp/vNNN_viewer/sheets/`). Nothing delivered to Jay, nothing pushed to the repo.

**Result: 3 of 9 pass BOTH meters (070, 049, 008). 6 fail (111, 133, 013, 112, 363, 384).** The bar was not lowered anywhere.

## Setup (done per clip, before the pipeline)

- Old derived outputs archived to `<clip>/t1_old/`: old overlay mp4 + regions CSV + summary JSON. Video133 had no old regions/overlay files, so nothing to archive there.
- Segments: bare `segments.json` generated with `make_segments.py` (ffmpeg scene detection gt(scene,0.35)) for 070 (0 cuts), 049 (1 cut [421]), 013 (0 cuts), 112 (3 cuts [46,76,232]), 363 (1 cut [183]), 384, 008 (0 cuts). **384 at 0.35 was absurd** (7 cuts in 299 frames, ~1 per 43 frames) — re-ran at 0.5 → 2 cuts [230,260]. **111 and 133 NOT regenerated** (pre-made segments kept: 111 one segment cuts=[]; 133 five cuts [72,129,1001,1196,1215]). The bogus numbered `vNNN_segments.json` files were not used anywhere.
- 363: numbered `v363_*` CSVs used only; unprefixed `vpose.csv`/`vface_mesh.csv`/`vhands.csv` ignored as instructed. (Note: 363 has no `v363_body_params.csv` on disk — only unprefixed `vbody_params.csv`; the clean/recover/regions/overlay/gate run did not need it and completed normally.)
- Raw CSVs untouched by hand; the clean stage made its own `.pre-v2` backups.

## Per-clip results

### v070 — PASS (gate PASS, viewer PASS)
- Gate: PASS, no fail reasons. Frames 259, ok-rate 0.986 (all 0.81), pose 259/259, face 259/259, hands 187. Worst body median 2.0 (l_elbow, n=234). Teleports 0 remaining (raw 63). Flicker worst 0.027 (l_knee, bar 0.05). Regions: breast 259, hip 259, mons 241, cleavage 0, buttock 0. Per-segment: [0,258] PASS.
- Viewer: PASS, decoded 259/259. Flicker total 21, worst 7 (l_knee, limit 12). Chest px 259 / CSV 0 — pixel lines are ~85° near-vertical (torso side-bone chains), Hough false positives, same as 497; CSV decides. Zigzag px 80 / CSV 0 — her hands are in her hair at her face, so green arm/hand bones cross the face region and trip the pixel detector; watched sheets show mesh dots only, no zigzag. Bone cv max 0.111. Teleports 0. Worst median 2.0 (r_elbow).
- Watched: YES — sheets f0–14 and f240–254. Skeleton sticks to her in all 30 frames; face mesh stable on her face; no chest line, no zigzag, no red-dot pops. Arms-up is her real pose (hands in hair).
- Flag (recorded, not a fail reason): arm-angle meter says both arms >60° for 8.63 s — that is the hands-in-hair pose, not a T-pose; the sheets show the arms doing real things.

### v111 — FAIL (gate FAIL, viewer PASS)
- Gate: FAIL `['pose ok-rate 0.509 < 0.60']`. Frames 376, ok-rate 0.509 (all 0.427), pose 373/376, face 353/376, hands 264. Worst body median 4.9 (r_knee, n=129). Teleports 0 remaining (raw 1,876). Flicker worst 0.045 (l_pinky). Regions: breast 30, hip 31, mons 0, cleavage 0, buttock 0. Per-segment: [0,375] FAIL.
- Viewer: PASS, decoded 376/376. Flicker total 189, worst 17 (l_pinky/l_index, limit 18). Chest px 30 / CSV 0 (|angle| med 87°, vertical false positives). Zigzag px 2 / CSV 0. Bone cv max 0.057. Teleports 0. Worst median 4.9 (l_thumb — fingertip, measured not gated).
- Watched: YES — sheets f0–14 and f360–374. Face mesh stable on her face in both windows; NO body skeleton drawn in either window (side/back 3/4 view early, front view late) — honest sparsity, matching the 0.509 ok-rate. No chest line, no zigzag. One small green bone fragment flickers at the bottom edge in the late window.
- Fail reason: pose ok-rate only. The body is nearly absent from the overlay even where she is fully visible.

### v133 — FAIL (gate FAIL, viewer PASS on empty data)
- Gate: FAIL `['pose ok-rate 0.005 < 0.60']`. Frames 1,413, ok-rate 0.005, pose 67/1,413, face 63/1,413, hands 0. Worst body median: none (no joint with ≥10 jumps; l_thumb median 11.8 on n=10, fingertip, measured not gated). Teleports 0 remaining (raw 301). Flicker worst 0.001. Regions: all 0. Per-segment: [0,71] FAIL 0.0; [72,128] "PASS" with **0 in-frame joints and ok-rate None — a degenerate PASS, meaningless, flagging to the coordinator as a gate quirk**; [129,1000] FAIL 0.012; [1001,1195] FAIL 0.0; [1196,1214] FAIL 0.0; [1215,1412] FAIL 0.0. First second pose 1/30.
- Viewer: PASS, decoded 1,413/1,413 — vacuous: there is almost nothing tracked to fail. Flicker total 2. Chest px 1,413 / CSV 0 (pixel Hough fires on the 3D scene/UI lines; no person, no chest line drawn). Zigzag px 63 / CSV 0. Bone cv max 0.000. Worst median 11.8 (l_thumb, tiny sample).
- Watched: YES — sheets f0–14 and f840–854 (covers the longest pose run, 844–856, 13 frames). **This clip is not a person video: it is a Blender screen recording** — a Snorlax-like 3D model in a cartoon forest, then a wireframe sphere with Blender UI ("E", "S", "to scale"). No human to track; the overlay correctly draws nothing except a couple of spurious red dots on the sphere. Re-tracking cannot fix this clip; it is not mocap-able material.

### v049 — PASS (gate PASS, viewer PASS)
- Gate: PASS, no fail reasons. Frames 537, ok-rate 0.635 (all 0.406), pose 537/537, face 536/537, hands 0. Worst body median 6.6 (l_ankle, n=10). Teleports 0 remaining (raw 3,127). Flicker worst 0.024 (l_shoulder). Regions: breast 0, hip 32, buttock 32, mons 0, cleavage 0. Per-segment: [0,420] PASS 0.625; [421,536] PASS 0.674.
- Viewer: PASS, decoded 537/537. Flicker total 153, worst 12 (l_shoulder/l_pinky, limit 26). Chest px 80 / CSV 0 (|angle| med 55.9°, mixed — no drawn chest line). Zigzag px 11 / CSV 0. Bone cv max 0.092. Teleports 0. Worst median 6.6 (l_ankle).
- Watched: YES — sheets f0–14 and f420–434 (across the cut at 421). Face mesh stable on her face in the early window; body skeleton not drawn (she leans out of a car sunroof, body mostly out of frame/occluded — honest). The late window is the source video's own dimmed Instagram end-card (@KAYMONROE watermark); only a few isolated red dots, no bones, no chest line, no zigzag.
- Flag (recorded, not a fail reason): arm-angle meter says both arms >60° for 11.3 s — her arm is extended holding the camera (selfie angle), a real pose, not a T-pose. Also: viewer `face_mesh_frames` counts 125 vs gate face-detected 536 — the viewer's pixel count of drawn mesh dots, not a gate fact; the watched sheets show the mesh on her face.

### v013 — FAIL (gate FAIL, viewer FAIL)
- Gate: FAIL `['worst-joint cleaned median 25.6 px/frame > 15', 'pose ok-rate 0.367 < 0.60']`. Frames 1,319, ok-rate 0.367 (all 0.281), pose 1,218/1,319, face 65/1,319, hands 669. Worst body median 25.6 (r_foot, n=12); r_heel 14.5 (n=23). Teleports 0 remaining (raw 8,262). Flicker worst 0.029 (l_eye_out). Regions: breast 0, hip 167, buttock 167, mons 0, cleavage 0. Per-segment: [0,1318] FAIL. First second pose 3/30.
- Viewer: FAIL `['jitter: worst median 25.6 px/frame (limit 15.0)']` — same r_foot, decoded 1,319/1,319. Flicker total 694, worst 38 (l_eye_out/r_thumb, limit 65). Chest px 107 / CSV 0 (|angle| med 85°, vertical false positives). Zigzag px 7 / CSV 0. Bone cv max 0.113. Teleports 0.
- Watched: YES — sheets f0–14 and f975–989 (inside the long detected run 970–1255). Early window is an extreme close-up of her backside/leg: nothing drawn, correctly (pose starts f27). Late window is a back view: only isolated red dots near her legs, no green bones at all, despite her body being fully visible. No chest line, no zigzag. The overlay is honest but nearly empty; the feet jitter that fails both meters lives in the CSV, not in drawn bones.
- Fail reasons: foot jitter (r_foot 25.6) + ok-rate 0.367.

### v112 — FAIL (gate FAIL, viewer PASS)
- Gate: FAIL `['pose ok-rate 0.34 < 0.60']`. Frames 588, ok-rate 0.34 (all 0.281), pose 525/588, face 132/588, hands 184. Worst body median 8.4 (r_heel, n=43). Teleports 0 remaining (raw 4,192). Flicker worst 0.039 (l_ear). Regions: breast 0, hip 39, buttock 32, mons 0, cleavage 0. Per-segment: [0,45] FAIL 0.276; [46,75] PASS 0.785; [76,231] FAIL 0.226; [232,587] FAIL 0.363.
- Viewer: PASS, decoded 588/588. Flicker total 371, worst 22 (l_ear/l_mouth, limit 29). Chest px 20 / CSV 0 (|angle| med 86°). Zigzag px 1 / CSV 0. Bone cv max 0.191. Teleports 0. Worst median 8.4 (r_heel).
- Watched: YES — sheets f45–59 (the PASS segment 46–75) and f300–314 (FAIL segment). PASS window: back view, skeleton appears from ~f49 (first frames are a motion-blur transition at the cut) and then sticks to her torso/legs stably; a couple of red finger dots flicker beside her left elbow. FAIL window: bent-over twerk pose — face mesh stable on her face, one green arm bone tracks well, hand dots on her hand; but NO hip/leg bones drawn although her legs are clearly visible. No chest line, no zigzag in either window.
- Fail reason: pose ok-rate only (0.34). The one good segment (46–75) is real — the skeleton genuinely sticks there.

### v363 — FAIL (gate FAIL, viewer PASS)
- Gate: FAIL `['pose ok-rate 0.357 < 0.60']`. Frames 491 @ 25 fps, ok-rate 0.357 (all 0.296), pose 320/491, face 53/491, hands 250. Worst body median 9.0 (l_elbow, n=28). Teleports 0 remaining (raw 1,761). Flicker worst 0.018 (nose). Regions: breast 0, hip 16, buttock 16, mons 0, cleavage 0. Per-segment: [0,182] FAIL 0.519; [183,490] FAIL 0.187.
- Viewer: PASS, decoded 491/491. Flicker total 155, worst 9 (l_thumb). Chest px 0 / CSV 0. Zigzag px 0 / CSV 0. Bone cv max 0.069. Teleports 0. Worst median 9.0 (l_elbow).
- Watched: YES — sheets f0–14 and f180–194 (across the cut at 183). Early window: front view, face mesh stable on her face, but NO body skeleton drawn although her whole body is visible — only tiny red dots at her hands. Late window: first 3 frames her back view (nothing drawn), then the cut to a wig-on-mannequin shot with hands combing it — correctly nothing drawn (no person body). No chest line, no zigzag.
- Fail reason: pose ok-rate only (0.357). Face works; body does not.

### v384 — FAIL (gate FAIL, viewer FAIL)
- Gate: FAIL `['pose ok-rate 0.547 < 0.60']`. Frames 299, ok-rate 0.547 (all 0.513), pose 209/299, face 18/299, hands 131. Worst body median 7.2 (r_foot, n=63). Teleports 0 remaining (raw 498). Flicker worst 0.037 (l_pinky). Regions: breast 36, hip 36, mons 35, buttock 0, cleavage 0. Per-segment: [0,229] FAIL 0.524; [230,259] FAIL 0.0 (30 frames, 24 in-frame joints); [260,298] PASS 0.653.
- Viewer: FAIL on bone stability — `l_ankle-l_heel cv 0.897 (mean 21.6 px, min 3.7, max 48.4)`, `l_heel-l_foot cv 1.061 (mean 31.2 px, min 2.0, max 144.5)`, `r_heel-r_foot cv 0.603 (mean 15.3 px, min 1.7, max 40.5)` (limit 0.5). Decoded 299/299. Flicker total 214, worst 11 (l_pinky/r_pinky). Chest px 0 / CSV 0. Zigzag px 0 / CSV 0. Teleports 0. Worst median 7.2 (r_foot).
- Watched: YES — sheets f0–14 and f270–284 (the PASS segment 260–298). Early window: mirror selfie, full body — green skeleton tracks her well and stays stable all 15 frames; hand dots on her hands around the phone; no chest line, no zigzag. Late window: **the camera films her SHADOW on pavement, not her body** — the tracker locked onto the shadow as a person and draws stable green leg bones on the shadow's legs plus red dots on its torso. **The segment-3 "PASS" (0.653) is a pass on tracking her shadow, not her body — flagging to the coordinator; the motion mirrors her real walking, but it is not a body track.** The viewer bone-stability fail is the shadow's feet stretching as she walks.
- Fail reasons: ok-rate 0.547 (gate) + foot-bone stability (viewer).

### v008 — PASS (gate PASS, viewer PASS)
- Gate: PASS, no fail reasons. Frames 781, ok-rate 0.844 (all 0.844), pose 781/781, face 44/781, hands 62. Worst body median 1.3 (l_knee, n=612). Teleports 0 remaining (raw 117). Flicker worst 0.046 (r_knee, bar 0.05 — close to the limit). Regions: breast 1, hip 72, buttock 54, mons 0, cleavage 0. Per-segment: [0,780] PASS.
- Viewer: PASS, decoded 781/781. Flicker total 265, worst 36 (r_knee, limit 39 — also close to the limit, same joint as the gate). Chest px 0 / CSV 0. Zigzag px 0 / CSV 0. Bone cv max 0.190. Teleports 0. Worst median 1.3 (l_heel).
- Watched: YES — sheets f0–14 and f765–779. Yoga routine: kneeling lunge early (green leg bones stick to her legs all 15 frames; small red hand dots at her folded hands), lying prone stretch late (green bones follow her lying body stably). No chest line, no zigzag. Face rarely visible (back/side views throughout — face 44/781 is the shot, not a failure).
- Flag (recorded, not a fail reason): arm-angle meter says both arms >60° for 16.23 s — she moves through yoga poses with arms raised/folded; the sheets show real arm motion, not a T-pose. Flicker on r_knee (0.046 gate / 36 toggles viewer) sits just under both bars — the closest call in the batch.

## Cross-batch notes for the coordinator

- **Renderer faults (the three Jay saw on 498) are gone in all 9 overlays**: chest-line CSV frames 0/9 clips; face-zigzag CSV frames 0/9 clips. Pixel chest-line counts are Hough false positives on near-vertical torso bones (|angle| med 85–87° where present) or, on 133, on the 3D scene — CSV decides per PIPELINE.md. Watched sheets confirm: no chest line, no face zigzag in any of the 18 watched windows.
- **Two gate quirks to fix upstream, not in this batch**: (1) v133 segment [72,128] reports per-segment verdict PASS with 0 in-frame joints and ok-rate None — a segment with no data should not PASS. (2) v384 segment [260,298] PASSes while tracking a shadow, not a body — the gate cannot tell a shadow lock from a body lock; the viewer bone-stability fail caught the consequence (stretching shadow feet), not the cause.
- **Arm-angle meter vs. watched sheets**: the three gate-PASS clips (070, 049, 008) all show long both-arms->60° durations (8.63 s, 11.3 s, 16.23 s) yet the sheets show real poses (hands in hair, selfie arm, yoga flow). The meter alone cannot tell a T-pose from arms-up activity; the watch step is what settles it.
- **Viewer runtime**: v133 (1,413 frames @ 1080p) took ~25 min for the viewer alone; v013 (1,319 frames @ 720p) also slow. The other seven were fast. One runtime restart killed the first viewer batch mid-run (v070/v111 results were re-run from scratch; no files were trusted from the killed run).
- **Files**: per clip — `vNNN_overlay_v2.mp4`, `vNNN_gate_v2.json` (with merged `"viewer"` key), `vNNN_clean_v2.json`, `t1_old/` (archived old outputs), `t1_sheets/` (the two watched sheets). Segments in `segments.json`. Full viewer outputs in `/tmp/vNNN_viewer/` (viewer_gate.json, viewer_report.json, sheets/) — ephemeral; the merges and `t1_sheets/` are the durable record.
