# v4 status — GATE PASSED, RENDER INCOMPLETE (owed, not restarted)

## Gate: PASSED (2026-11-11 ~15:00 CST, resume lane)

- Driver `scripts/gate_driver_v4.py`, 160/160 frames, coverage 0-159 complete, no gaps.
- Worst inside = 0 verts at ANY frame (bar <=50). Worst maxPen = 0.0 mm (bar <=2 mm).
  Frames with penetration: 0/160. Hard residual max 0.
- Tri-interior diag (10 sampled frames): worst 1.5 mm @f104 (bar 2 mm);
  f0 30/0.2, f20 24/0.2, f44 75/1.0, f64 72/0.7, f84 35/1.2, f104 73/1.5,
  f128 65/1.0, f133 99/0.9, f138 28/0.6, f159 21/0.2.
- Evidence: `v4/gate-v4.json` (summary) + `v4/gate-v4.jsonl` (per-frame).
- The gate result was HELD for the convergence call — NO PR, NO merge by the lane's
  own instruction at the time. This sweep stages it (2026-11-19) as the finished
  gate record; the convergence call itself is still the parent's.

## Render: INCOMPLETE — 60/160 frames, first_unshot=4 (do NOT call it done)

- `proof/megami-afro-v4/frames-after/` in the workdir holds 60 files: f000-f003 are
  good QS-epoch frames (QS camera ty=0.26 cx=0.30 cy=0.10 cz=0.78, pos
  [0.299,1.552,0.762]); f004-f059 are the predecessor's WRONG-CAMERA frames
  (default camera, chest close-up, head out of frame) awaiting overwrite;
  f060-f159 unshot. 156 frames owed.
- Driver: `scripts/render_driver_v4.py`, epoch 1794430831.877582, segments of 30,
  RAM gate (MemAvailable >= 2800 MB, load1 < 12.0), 40-attempt cap. The driver died
  with the lane (last relaunch pid 12098, 2026-11-16 02:04 UTC; S4 verified dead,
  no :8843 listener, newest file Nov 16 04:56 UTC). Do NOT restart it from this PR
  — a successor resumes it from first_unshot=4 on the SAME epoch (f000-f003 stay shot).
- Resume recipe (from the workdir CHECKPOINT.md): restart :8843 via
  `work/serve8843-loop.sh` first (supervisor loop — bare `http.server` dies in
  ~7 min to exec-session reaping), then relaunch `render_driver_v4.py` detached
  (setsid nohup, same epoch). When 160 QS frames land: brightness scan (0
  black/missing/undersized) -> ffmpeg after.mp4 + ffprobe (160 real frames) ->
  sbs f044/f133 vs v3 -> shoulder f044/f128/f133/f138 -> README (fringe NOT a
  defect; wrong-camera defect + fix recorded) -> final checkpoint + parent report.
- False "DONE" trap (recorded in the checkpoint, do not trust): `work/render-driver.log`
  says "DONE: all 160 frames present (attempt 8)" — that file is STALE (mtime Nov 10
  10:29, the v2 fix-driver log). The live v4 driver writes `work/render-v4-driver.log`.
- Browser dependency: the render needs Playwright chromium_headless_shell-1243
  under `~/workspace/_playverify-20261030/pw-browsers/` (restored 2026-11-16);
  if a reboot wiped it again, reinstall with
  `PLAYWRIGHT_BROWSERS_PATH=~/workspace/_playverify-20261030/pw-browsers python3 -m playwright install chromium`.
