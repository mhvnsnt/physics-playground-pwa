# Video 895 — INDEX UPDATE

- **Share link:** https://www.facebook.com/share/r/1E45KauMMq/
- **Canonical reel URL:** https://www.facebook.com/reel/1137673628764544
- **Reel ID:** 1137673628764544
- **Uploader:** The Cherry Needles (61591584950645)
- **Title:** "Happy B day Leon! 🎁🥹" (5K views · 150 reactions)
- **File:** `v895.mp4` — 2,372,788 B, SHA256 `d77eb893feecb0f1202b08ced409771ada63406c240a82a44a896400bf4be392`
- **Format:** AV1, 1080×1920 (portrait), 30 fps, 207 frames, 6.918 s
- **Duplicate check:** clean — share code 1E45KauMMq 0 hits, reel ID 1137673628764544 0 hits (MASTER-INDEX.json, all INDEX-UPDATE.md / FAILED.md)
- **Download:** yt-dlp (venv) first try, share link → canonical reel, merged mp4+m4a
- **Pipeline:** v3 (mocap_pipeline.py, all stages) — see `v895_gate_v2.json`
- **Gate: FAIL** — ok-rate only: 0.329 < 0.60 (only fail reason). Worst body median 10.0 r_heel; teleports 0 (raw 590); flicker 0.039 l_thumb; pose 173/207; face 38/207; hands 0; one segment 0–206; 108 folded/occluded unusable frames. Regions all 0.
- **Viewer: FAIL** — foot bone only: r_ankle-r_heel cv 0.831. 207/207 decoded; worst median 10.00 r_heel (= gate); teleports 0; chest line 0; face zigzag 0; flicker 68 total, worst 8. Merged into gate JSON under `"viewer"`.
- **Watched:** 4×15 consecutive-frame sheets (`watch/sheet_000/060/120/180.png`) — the three 498 faults are ABSENT (no chest line, no zigzag, no flicker/jumps). Track is honestly THIN: folded poses + blocked-camera close-up ending leave most joints unusable; right foot/heel in the boot unstable. Needs better body tracking, not a bar change.
- **Overlay:** `v895_overlay_v2.mp4` — 9,665,203 B, SHA `235726215996855f3e5d8a2daf32c926b4bab427d066ba26db44d64d2feae16e`, 1080×1920, 30 fps, 207f
- **Report:** `ROLLOUT-895-2026-11-07.md`
