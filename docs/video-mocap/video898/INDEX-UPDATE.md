# Video 898 — INDEX UPDATE

- Share: https://www.facebook.com/share/r/1FDATUqjmT/ (Jay sent 2026-11-07 ~17:41, "Get this", "It's a 2 body mocap")
- Reel ID: **1523618429613735** — duplicate check clean (share code + reel ID, 0 hits)
- Uploader: **AngelFerrnandezz** (61595343446238), caption "Who wants this? 🤷", 15K views / 824 reactions
- Download: yt-dlp FIRST form, share link. `v898.mp4` **3,828,646 B**, SHA256 `37fb79203c2450f9f71ea9c06618977dd6b296ba7679d6b2967e9e9d2dd825a0`, AV1 1440×2560, 30 fps, **334 frames, 11.14 s**
- Content: one take, no cuts. P1 (carrier) carries P2 (carried person) fireman's-carry through a house, then lays P2 on a bed. On-screen text "What every man in American wants 😍". Two people, heavily entangled the whole clip.

## Tracking — MediaPipe failed, RTMO-m recovered P2

- MediaPipe two-person run (`track898_two.py`, num_poses=2/num_faces=2/num_hands=4): **P1 315/334, P2 0/334** — the detector merges the entangled bodies into one detection. A 0.3-confidence probe on every 15th frame also found 2 poses on 0/23 sampled frames. CSVs + log preserved in `mediapipe_track/`.
- **RTMO-m** (`video483/rtmo-m/end2end.onnx`, 640×640, score_thr 0.3) + MediaPipe face/hands/segmenter (`track898_rtmo.py`): raw detections per frame — 227 frames with 1 detection, 90 with 2, 16 with 3+, 1 with 0. RTMO splits the two people in ~27% of frames and merges them in the rest.
- **Assignment bug found and fixed:** the first script only initialised P2 if frame 0 had 2 detections; frame 0 has 1, so P2 stayed at 0/334 and the second detection was discarded in all 90 two-detection frames. `assign898_rtmo.py` re-ran the assignment from the saved raw detections (`v898_pose_rtmo_raw.json`, no RTMO re-run) with fixed greedy continuity assignment. Result: **P1 267/334, P2 172/334** (first f41, last f333, 106 frames both, 17 runs; longest f134–168, f186–213, f304–333). 16 extra fragment detections dropped. 9 identity jumps > 0.25 logged (f131, 150, 173, 236, 237, 304, 313, 314, 333) — watched, no visible ID flip (skeleton too thin in those windows to flip visibly).
- Face: **P1 102/334** (f0–60 recovered + f266–306), **P2 0/334** (recovery found 0; all P2 face runs < 10 frames). Hands: P1 49, P2 24.
- **pose_recover SKIPPED for both** — it re-runs MediaPipe pose, which only ever finds the carrier and would corrupt P2's gaps.
- Pose source is RTMO-m, NOT MediaPipe — stated here and in the rollout.

## Gate — FAIL / FAIL (thin, not broken)

- **P1 (898_P1) FAIL:** pose ok-rate **0.306** < 0.60; worst cleaned median **17.6 px/frame (r_ankle)** > 15; teleports 0; flicker worst 0.033 (l_ear) — PASS. Pose detected 267/334. Raw jumps were wild (267 teleports raw; cleaner rejected 118 jumps + 1014 bone + 545 min-run). Arms alive (medians ~37°, both-above-60 longest 0.1 s). Regions: breast 15, hip 23, mons 18.
- **P2 (898_P2) FAIL:** pose ok-rate **0.152** < 0.60; worst cleaned median **21.6 px/frame (r_ear)** > 15; teleports 0; flicker worst 0.012 — PASS. Pose detected 172/334. Torso range 0.0 px — no usable torso. Regions all 0. First detection f41 (0/30 in the first second).
- Per-person overlays: `v898_P1_overlay_v2.mp4` 31,670,780 B, SHA `a9cdf66f…`; `v898_P2_overlay_v2.mp4` 30,711,934 B, SHA `3ae9dee8…`.

## Viewer — FAIL / FAIL (jitter only)

- **P1 FAIL:** only fail reason jitter worst median 17.6 (limit 15). 334/334 decoded. Flicker worst l_ear 11 toggles (limit 16) — PASS. Chest line: 2 frames (f41, f43, ~902 px, −81°) — **watched: a near-vertical torso-side bone, NOT a horizontal chest bar**; the 498 fault is absent. Face zigzag 0 frames. Bone CVs 0.055–0.098 (stable where drawn).
- **P2 FAIL:** only fail reason jitter worst median 21.6 (limit 15). 334/334 decoded. Flicker worst 4 — PASS. Chest line 0. Face zigzag 0. Only 2 bones ever measurable (both shins, CV 0.05–0.063).
- Combined multi-person overlay: `v898_overlay_multi_v2.mp4` **31,860,021 B**, SHA `f7c5c2e368538941de1177638a823885bef0c275f9738066a36d14fa454fe918`. P1 green/red: 503 joints, 352 bones, 101 face frames, 315 hand joints drawn. P2 cyan/magenta: 185 joints, 55 bones, 0 face frames, 126 hand joints drawn.
- Watched 5 combined 15-frame sheets (f0–14, f30–44, f225–239, f300–314, f315–329): P1's skeleton follows the carrier through the walk stretch (torso/legs/arms + face mesh); thin/absent in the back-view bed stretch (f225–239, f315–329). P2's skeleton is fragments only. The three 498 faults are ABSENT — thin, not wrong.

## Honest limits

- **P2 is not a usable track:** 172/334 detected, ok-rate 0.152, no torso, no face, 55 bones drawn in 334 frames. NOT a retarget source as-is.
- **P1 is thin:** ok-rate 0.306, ankles jittery (17.6), back-view bed stretch nearly undrawn.
- **Face misattribution:** P1's face run f266–306 is the CARRIED person's face (close-up) — the merged RTMO detection's nose was theirs, so the face landmarker output landed in P1's CSV. P1's eyes/lips data exists ONLY for that run (eye_open L 0.283 / R 0.228, blinks present, jaw mostly closed, one big pucker max 0.989). The carrier's own face (f0–60) has mesh + blendshapes only — the recovery stage does not write eyes/lips rows for recovered faces (pipeline gap, noted).
- Same family as 900/902/890/894/895 — needs better body tracking (RTMW is the researched pick, not tried here), not a bar change.

## Pipeline notes

- `mocap_pipeline.py` line 1132 patched: `int(vid)` → `int(vid) if str(vid).isdigit() else vid`, so `stage_gate` accepts per-person vids (`898_P1` / `898_P2`). Numeric behaviour unchanged.
- Venv change (flag for parent): `pip install rtmlib onnxruntime` also upgraded **numpy 1.26.4 → 2.5.4, opencv-python → 5.0.0.93, protobuf → 7.36.2**. mediapipe 1.2.0, cv2 5.0.0, rtmlib all import OK after. Watch for regressions in later pipeline runs.
- Files: `track898_two.py`, `probe898_two.py`, `track898_rtmo.py`, `assign898_rtmo.py`, `run898_two.py`, `overlay898_multi.py`, `v898_pose_rtmo_raw.json`, `v898_two_track_rtmo.json`, `v898_P1_*` / `v898_P2_*` CSVs + gate JSONs + pipeline logs, `viewer_P1/` + `viewer_P2/` (reports + 23 sheets each), `watch/sheets/` (23 combined sheets).
