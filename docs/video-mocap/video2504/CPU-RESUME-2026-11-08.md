# Video 2504 — CPU resume (RTMW), launched 2026-11-08 ~10:47 UTC

Jay's split: model videos render on GPU, MOCAPS run on CPU. Colab GPU is quota-blocked, so 2504 went back to CPU.

## Launch (verified)
- Command (from `~/workspace/video-mocap`, venv python, `LD_LIBRARY_PATH=~/workspace/video-mocap/lib`):
  `nice -n 10 venv/bin/python track_rtmw.py --vid 2504 --mode performance --device cpu --persons 4 --resume ~/workspace/video-mocap/video2504/rtmw/checkpoint-repaired-f171 --max-frames 1971 --out-dir ~/workspace/video-mocap/video2504/rtmw`
- Launched via nohup, detached. Log: `track2504_rtmw_cpu.log` (this folder).
- PID at launch: 77780 (venv python). Check with: `pgrep -f "venv/bin/python track_rtmw.py --vid 2504"`.
- Video source: `v2504_h264.mp4` (720x1280, 1971f @30fps) — same file the original run used.

## Resume verification (all confirmed from the log)
- `--resume: loaded checkpoint checkpoint-repaired-f171: 171 frames, persons=['P1','P2','P3','P4']`
- `anchors restored, starting at frame 171` / `seeked to frame 171 (pos now 171.0)`
- NEVER the torn dir `checkpoint-torn-20261108/` and NEVER f210 (torn in-memory progress). The repaired dir is untouched; live checkpoints go to `rtmw/checkpoint/`.
- Frame 180 checkpoint written (CSVs at 180 rows, track JSON frames=180, resumed_from=171).
- Frame 210 reached at 177s elapsed, all 4 persons detected (P1–P4 True).

## Measured rate (real, not the log's printed figure)
- The log's printed `s/f` divides elapsed by TOTAL frames (includes ~40 s model load) — ignore it.
- Real incremental rate f180→f210: 30 frames in 128 s = **~4.3 s/f** (box currently unloaded).
- That is far better than the 22.76 s/f contended baseline. Remaining 1761 frames ≈ **~2.1 h at this rate**; expect it to slow when Blender work (Daldri) contends — ETA 2–4 h, not 11 h.
- If the box OOMs or the process dies: do NOT restart from 0. Resume again from the latest `rtmw/checkpoint/` snapshot (copy it aside first if torn), or from `checkpoint-repaired-f171/` as the safe fallback.

## After it finishes
- Then run `run2504_four.py` → overlay → viewer → watched verdict (or hand that step to the parent).
- Do NOT start 894 or 507 until 2504 finishes (one CPU track at a time).
- MASTER-INDEX.json untouched (per rule).

## Status as of 2026-11-08 16:49 UTC
- RUNNING, frame 210/1971, all 4 persons detected, RAM ~607 MB available, process alive.
