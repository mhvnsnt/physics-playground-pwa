# INDEX-UPDATE — video 901 (Mookie.mj, "TALK TO ME 😩")

## Source
- Share: https://www.facebook.com/share/r/1Kp3uiPqkC/
- Canonical: https://www.facebook.com/reel/976805815016309
- Reel ID: 976805815016309 — duplicate check CLEAN
- Uploader: Mookie.mj — 3.4K reactions
- Content: one young woman, dark curly hair, black T-shirt + patterned shorts, lip-syncing/dancing against a plain light wall. One take, one segment [0,449].

## Recovery — RECOVERED 2026-11-07 ~22:27 via GetFVid (not yt-dlp)
- yt-dlp FAILED all 3 forms ("Cannot parse data"), twice; gallery-dl FAILED ("Unsupported URL"); mdown logged-out: no video element; signed-in browser check 2026-11-07 17:53: loads + plays fine, NO gate, NO download option.
- **GetFVid reels page (https://getfvid.io/facebook-reels-downloader, no login/account/install) downloaded it first try** — HD 720p MP4, 15.139 s, 2,258,432 B, SHA256 `c64e54f1b0d9ebdd464f36f424dafdd8709cf70b1459a90941744628de3dc6ea`.
- File: `v901.mp4` (H.264 720×1280, 30 fps, AAC, 450f, 15.139 s).
- FAILED.md kept in the folder with the full route history; this file records the recovery.

## Mocap — v3 pipeline, DONE 2026-11-08 ~06:00
- **Gate: PASS, no fail reasons.** Pose ok-rate (in-frame) **0.893** (bar 0.60); worst body median **4.3 px** (l_wrist, bar 15); teleports **0**; flicker worst **0.045** (l_wrist, bar 0.05 — close); face **450/450**.
- **Viewer: PASS, 450/450 decoded continuously.** Flicker worst 20 toggles (l_wrist, l_index; limit 22); bone CV max **0.114** (l_elbow–l_wrist, bar 0.5); chest line CSV **0** (pixel 442 — see note); face zigzag CSV **0**, pixel **0**; jumps worst median 4.3 (l_wrist); teleports 0.
- **Chest-line pixel note:** the 442 pixel "chest line" frames are Hough false positives on the near-vertical torso-side bones (~84°, ~450–550 px long) — the deciding CSV + renderer-bone check is 0, and the watched sheets show NO shoulder-to-shoulder line (the 15-pair bone list draws no (11,12) pair). Same known pattern as 2113/900.
- **Legs: NONE in the source.** l_knee/r_knee/l_ankle/r_ankle are 0/450 — not a tracking failure: the framing cuts off at mid-thigh (head to mid-thigh in every source frame). Only 7/15 bone pairs ever measured (both arms, both torso sides, hip–hip). Hips 450/449.
- Arms: alive (both arms >60° from vertical for 0.0 s; medians 28.5°/41.0°, max ~74°). Right wrist thin (125/450) — drops when hands cross the body or leave the frame edge; left wrist 296/450.
- Face piece (450 rows): eyes open medians 0.158/0.166, gaze mostly down (eyeLookDown ~0.71); blinks present (eyeBlink max 0.89/0.82); jaw opens on the lip-sync (jawOpen max 0.34); smile max 0.61/0.71; mouthPucker median 0.119, max 0.976. lip_pucker_ratio spikes to 123.8 on one frame — a ratio artifact when the mouth is nearly closed, not a real shape; use the mouthPucker blendshape instead.
- Body regions: breast_visible 393/450, hip 449/450, cleavage 0, buttock 0, mons 0.
- First second: pose 30/30, face 30/30 — locks immediately. One segment [0,449].
- Watched: sheets f0–389 (viewer/sheets sheet_000–025) + f375–449 rebuilt in /tmp (sheets 025–029 — workspace disk quota blocked the last writes; copies pending). The three 498 faults are ABSENT on every sheet watched: torso + face follow her cleanly, arms track when extended/visible and drop (no bones drawn) when occluded/crossed/fast — thin, not wrong.

## Verdict — PASS/PASS, upper-body + face retarget source
NOT a full-body retarget source: there are no legs in the source at all (framing cuts at mid-thigh). Upper body, arms and face ARE a retarget source — lip-sync talking-head + arm dance, face 450/450. RTMW would not add legs (they are not in the frame). No re-track needed.

## Files
- `v901.mp4` (2,258,432 B, SHA `c64e54f1…`)
- `v901_overlay_v2.mp4` (12,174,420 B, SHA `49d1fb98…`, mpeg4 720×1280, 450f, 15.0 s)
- `v901_gate_v2.json` (gate PASS + merged viewer PASS), `v901_pipeline_v2.json`
- `v901_pose.csv`, `v901_face_mesh.csv`, `v901_face_blendshapes.csv`, `v901_eyes_lips.csv`, `v901_hands.csv`, `v901_body_params.csv`, `v901_body_regions.csv` (+ `.pre-v2` backups)
- `viewer/viewer_gate.json`, `viewer/viewer_report.json`, `viewer/sheets/` (sheet_000–025 in place; sheet_025 partial 294,912 B + sheets 026–029 staged in /tmp/sheets901 — copy in when the disk quota clears)
- `watch/` (source frames f0/f150/f300/f420 staged in /tmp — copy in when the disk quota clears)
- `ROLLOUT-901-2026-11-07.md` (this folder)
- `FAILED.md` (route history + recovery note)

## Pipeline note
- Track stage died twice under VM load (VM reboot ~05:08 killed run 1 at f180; run 2 SIGKILLed ~05:19 at f300, load 52, no traceback). Run 4 as a runtime-tracked session completed track in ~18.7 min; remaining stages ran clean (REST_EXIT=0). No bar was lowered.
- Disk quota (EDQUOT, transient — df shows 47G free) blocked the final writes: viewer merge into the gate JSON, sheets 025–029, watch/ frames. Staged in /tmp (`/tmp/901-reports/v901_gate_v2.json`, `/tmp/sheets901/`, `/tmp/src901_f*.png`); copy them into the folder on the next write that succeeds.
