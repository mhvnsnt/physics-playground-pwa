# Adri 454 walk — status 2026-11-05 ~14:35 UTC

## BAKE: DONE (not failed)
- `~/workspace/models-do-top15/out/v454-adri.blend` — 355,854,847 B, 2026-11-05 14:31
- `~/workspace/models-do-top15/out/v454-adri.json`
- Action `RETARGETED_TOP15_v454_adri` on armature "Adri Rig"
- frames_keyed 537 (Blender frames 1–542; pose CSV has 542/547 rows)
- 47 face channels keyed (incl. mouthPucker, tongueOut); 5 skipped as unmapped
  (cheekPuff, jawForward, jawLeft, jawRight, mouthFunnel) — correctly skipped, never claimed
- face_rows_keyed 106, hand_rows_detected 125 (matches source coverage exactly)
- face_axis 1, face_scale 0.35 — PROVISIONAL until the face test still is viewed
- 9 meshes hidden (Bottom, Bottom.001, Bra, Dress, Top, Pantie, Pastie, Necklace, Plane)
- Bone-check: all body-map bones present (Adri Rig, confirmed 14:28:01)

## FACE TEST STILL: SIGKILLed, NOT yet rendered
- Render Blender started 14:31:40, killed 14:32:20, exit 137 (SIGKILL, almost
  certainly OOM — a Qhala direct Blender was running in the same window and
  mem_avail was ~2.4 GB). No still produced. The bake itself was untouched.
- The earlier `BAKE-FAIL` marker was misnamed and has been removed; the bake
  succeeded. This file is the true status.

## QUEUE
- Qhala claimed the lock 14:32:35 (`qhala-153-render` pid 30223) right after my
  release — test stills → GO wait (60 min max) → Phase B renders.
- Phase-2 waiter (`wait_render.sh`) armed: skips the bake, requires TWO
  consecutive free checks (10 min sustained free) before claiming, renders the
  frame-504 face test still, waits for GO, then launches the window renders.
  Deadline +2.5 h from ~14:35 UTC.

## UPDATE 2026-11-05 ~15:40 UTC — still waiting for a render slot
- Phase-2 waiter (`wait_render.sh`, pid 30571) running since 14:33:53,
  deadline ~17:03 UTC. Requires 2 consecutive free checks before claiming.
- Qhala holds the lock since 14:32:35 (`qhala-153-render` pid 30223).
  Its direct 200-frame render (Blender 1912, `render_seq_qhala.py --
  v153_qhala.blend v153_frames 1 200`, started ~15:09) has produced
  0 frames in ~31 min; system is swapping (~400 MB swap used, mem_avail
  176–756 MB). First attempt (Blender 43914) died after ~2 min, 0 frames.
- Qhala's run_life.sh exited 15:01:05 ("LOCK held — not stomping,
  exiting to re-queue"). The deform job released its marker; hold-2
  (Adri 301 bake) is also waiting for a free slot.
- If no slot frees by ~17:03, the waiter times out and this job reports
  the queue state. The baked blend is ready; only the face test still
  + window renders are owed. Nothing was forced, nothing ran alongside
  another Blender.

## UPDATE 2026-11-05 ~16:38 UTC — phase-2 waiter DIED, phase-3 launched
- Phase-2 waiter (pid 30571) is GONE. Last log line check 6 at 14:58:53;
  no WAIT-TIMEOUT, no error, no slot ever claimed by it. Most likely cause:
  OOM kill in the 15:04–15:10 window (mem_avail 176–245 MB, ~400 MB swap
  in use, Qhala Blender 43914 also died in that window). Unconfirmed —
  no dmesg OOM record readable.
- Phase-3 waiter (`wait_render2.sh`, pid 11231) launched 16:38:13,
  deadline +1 h (~17:38 UTC). Same rules: 2 consecutive free checks,
  face test still frame 504, GO wait 60 min, then window renders.
- Qhala: frames 1–200 done (~57 min), chunk 201–400 running (Blender
  8157, 314/400 at 16:37, ~16 s/frame, done ~17:01). Frames live at
  ~/workspace/models-do-top15/qhala-lane/v153_frames/ (NOT qhala-life-mocap).
  Qhala will likely roll into 401–600 after 400.
- Total wait so far since 13:46 UTC: ~2 h 52 m. This +1 h extension is the
  last one for this session; if it times out, the job reports the queue
  state and ends. Bake stays safe on disk either way.

## FINAL 2026-11-05 ~17:30 UTC — session ends, video NOT rendered
- Phase-3 waiter (pid 11231) STOPPED by hand at ~17:30, before its
  17:38 loop end — the script has a fall-through bug (after 12 checks
  with no claim it would have launched the face-test Blender with NO
  lock held, alongside Qhala's running render). Guard added to all
  three waiter scripts for any future relaunch: exit unless the claim
  marker exists after the loop. WAIT-TIMEOUT marker written.
- Qhala chunk 401–600 running (Blender 14040, 496/600 at 17:30,
  ~16 s/frame, done ~17:58, then almost certainly 601–800). No slot
  freed in this session after 14:32. Total wait 13:46–17:30 UTC.
- DONE and safe on disk: the baked retarget
  ~/workspace/models-do-top15/out/v454-adri.blend (355,854,847 B) +
  v454-adri.json (537 frames keyed, 47 face channels, face 106 rows,
  hands 125 rows). A fresh waiter can pick up exactly here: render
  frame-504 face test still → view → GO → render_windows.sh
  (windows A 361–480, B 481–547, rest 1–360, then full mp4).
- NOT done: face test still (SIGKILLed once, exit 137, 14:32:20),
  Blender-side aliveness check of the baked action, any window render,
  any video. No video exists. Nothing was forced, nothing ran
  alongside another Blender, no sibling render was killed.

## WORKER B RESUME 2026-11-06 ~00:40 UTC
- DEFORM-DONE: ABSENT. Worker A last activity 15:04 UTC Nov 5 (monitor_fix3.log
  ends 15:04:37, fix_v2c re-bind failed, work4 never saved, no DEFORM-DONE).
  Worker A appears dead/stalled ~9.5 h; its STATUS.md ends "machine is taken".
- Qhala: still rendering, Blender 6744 chunk 1801-1917 (last chunk of v153),
  1819/1917 frames present, ~26 min left at ~16 s/frame, then driver exits.
  Lock held by qhala-153-render (pid 1975, since 15:07 UTC Nov 5).
- MemAvailable 481 MB at resume — slot not free regardless.
- Stage-1 waiter launched: wait_deform_still.sh — Phase D waits for
  DEFORM-DONE (deadline +6h, ~06:36 UTC), Phase S waits for free slot
  (2 consecutive free checks, MemAvailable > 3 GB, qhala + top15 drivers
  checked), claims, renders frame-504 still with noegl env, writes
  TEST-READY, releases lock. wait_render2.sh guard verified present.
- Bake still safe: v454-adri.blend 355,854,847 B + json, untouched.

## WORKER B 2026-11-06 ~02:20-02:40 UTC — DEFORM-DONE seen, still FAILED (EGL)
- DEFORM-DONE appeared ~02:20 UTC (Worker A outcome: PARTIAL — throat FIXED
  contact 0.0703 m in gate [0.005, 0.5]; rear gate FAILED 0.0001 m, no
  MEASURE3.json, no deform renders; work4 blend 736 MB pre-bake, no cache.
  Rear diagnosis + re-bake still owed to a deform worker — see DEFORM-DONE.)
- Stage-1 waiter claimed a free slot 02:25 (mem 3.6 GB, 2 free checks),
  rendered the frame-504 still twice — BOTH aborted exit 134 (SIGABRT)
  in 8-15 s, no still. facetest2.log ends: "Couldn't open libEGL.so.1".
  NOT OOM (that is 137). RENDER-FAIL written, lock released.
- ROOT CAUSE (proven from disk): the task's "noegl env" (env -u
  LD_LIBRARY_PATH) is what breaks THIS render path. Blender 5.2 dlopens
  libEGL.so.1 at render start even for Cycles CPU; with no EGL findable it
  aborts. The system has NO libEGL.so.1 in the loader path — only
  libEGL_mesa.so.0 in /lib/x86_64-linux-gnu and a 72 KB stub libEGL.so.1
  in ~/workspace/video-mocap/lib (the stub is what attempt 1 loaded:
  EGL_BAD_MATCH x3, then OOM-killed at 40 s mid-render, never an EGL abort).
  Qhala v153 rendered 1917 frames with ZERO EGL lines via run_chunks.sh
  (default env) — the proven-good path is default env, not noegl.
- RETRY (stage-1b waiter): wait for free slot, claim, render frame 504
  with LD_LIBRARY_PATH=~/workspace/video-mocap/lib/egl (symlink to real
  Mesa libEGL_mesa.so.0) first; fallback video-mocap/lib (stub, attempt-1
  env); fallback default env. One attempt per variant. Noegl is NOT retried
  — it is the proven failure.

## WORKER B 2026-11-06 ~02:40-03:10 UTC — stage 1b FAILED all 3 EGL variants
- Slot claimed 02:58 (mem 5.4 GB, 2 free checks). V1 stub EGL: EGL_BAD_PARAMETER
  x4 then SEGFAULT exit 139, /tmp/v454-adri.crash.txt written (raw addresses,
  no symbols; Python backtrace empty). V2 ANGLE EGL: abort 134, "undefined
  symbol: eglGetCurrentDisplay". V3 probe (OPENIMAGEDENOISE + compositor off,
  both PROBE lines confirmed in log): SAME segfault 139 as V1 — crash is NOT
  the denoiser or compositor. No still. RENDER-FAIL written, lock released.
- Contradiction that matters: v151 Kiriko rendered 160/160 via the SAME
  script + binary with ZERO EGL lines in its logs (RENDER_DONE 14:10). The
  system ld cache has NO libEGL.so.1 at all; the video-mocap/lib/egl Mesa
  symlink is DANGLING. We are root with apt-get present; a real Mesa EGL
  (libegl1) install is possible but NOT done yet — first decide whether the
  breakage is environment-wide or blend-specific.
- Stage 1c waiter launched ~03:15: (1) cube probe — trivial Cycles CPU render
  with stub EGL; (2) Workbench still frame 504 (no Cycles, no EGL — the face
  gate is geometry, so Workbench answers it). If the still renders, TEST-READY
  (Workbench) and the Cycles window renders stay blocked pending the EGL fix.

## WORKER B 2026-11-06 ~03:12-03:48 UTC — stage 1c: cube OK, Workbench still segfault
- Cube probe OK rc=0, /tmp/cube_test.png 85,003 B, NO EGL lines in its log:
  Cycles CPU renders a trivial scene fine with stub EGL -> breakage is
  BLEND-SPECIFIC, not environment-wide.
- Workbench still frame 504 ALSO segfaulted 139 (EGL_BAD_PARAMETER x4 first;
  Workbench needs GL/EGL too). 6 failed still attempts total (2 noegl abort
  134, V1 segfault 139, V2 abort 134, V3 segfault 139, WB segfault 139).
- Stage 1d waiter launched ~04:05: P1 image inventory, P2 plain Cycles CPU
  denoise-off frame 504, P3 full setup frame 1, P4 notex frame 504. First
  frame-504 still wins -> TEST-READY.
- NOTE (from MEMORY, side-chat Adri lane 21:53): the baked 361-375 retargets
  do NOT do the source motion (12/727 bones rotate >1 deg, twist artifacts,
  knee 4.6 deg constant). Same pipeline family as v454 — the v454 aliveness
  check (step 5) must measure v454 itself, not assume it.

## WORKER B 2026-11-06 ~06:01 UTC — stage 1d TIMED OUT, extending (stage 1e)
- Stage-1d waiter timed out 06:00:46, WAIT-TIMEOUT-SLOT written. It never got
  a slot in 2 h: the lock rotated favorites-source-fix -> kimiko-v151-fix.probe
  -> anus-rebuild.probe the whole window, mem mostly <3 GB. The P1-P4 bisect
  probes NEVER RAN — no new render evidence since stage 1c.
- EXTENSION DECISION: the task's only explicit stop was "DEFORM-DONE never
  appears within 6 hours" — it DID appear (02:20 UTC), so that stop does not
  apply. The face still + windows + mp4 are entirely unexecuted. Abandoning
  now would waste the EGL diagnosis and the ready bisect plan. Stage 1e =
  same wait_deform_still4.sh, fresh 2 h deadline (~08:02 UTC), same probes.
  If 1e also times out with no slot, the job reports the queue state and stops.

## WORKER B 2026-11-06 ~06:15 UTC — stage-1e waiter DIED, relaunched
- Waiter 22169 died silently between 06:15:09 (last log line) and 06:15:40
  (ps: no such process). Third silent waiter death (7499, 19446, 22169) —
  all in tight-memory windows (mem 756 MB and falling at death). Relaunched
  same script, same 08:02:07 UTC deadline, new pid. Liveness is checked by
  the 7-min status loop; a dead waiter is relaunched, never left dead.

## FINAL 2026-11-06 ~08:02 UTC — Worker B stops, video NOT rendered
- Stage 1e timed out 08:02:11, WAIT-TIMEOUT-SLOT written. No slot in 2 h:
  anus-rebuild.probe held the lock the whole window (since ~05:10 UTC).
  Total task time 00:36-08:02 UTC (~7.5 h). WALK-DONE written (NOT DONE).
- Nothing was forced, nothing ran alongside another Blender, no sibling
  render was killed. The bake is safe on disk; the face test still, the
  aliveness check, the window renders and the mp4 are all still owed.
- Next worker: relaunch wait_deform_still4.sh when a solo slot is sequenced
  (P1-P4 bisect probes inside); or fix EGL first (real Mesa libEGL install,
  coordinator decision); then still -> view -> GO -> render_windows.sh.
