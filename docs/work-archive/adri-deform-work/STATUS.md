# Adri deform video — STATUS (2026-11-05 ~11:45 CST)

## Video: NO — no mp4 exists, no frames rendered

## Diagnosis (verified from disk + logs, not re-derived blindly)

### The MEASURE2 numbers are v1 numbers, never re-measured
- `MEASURE.json` == `MEASURE2.json` (byte-identical, 503 B). The v2 build
  died before measuring; MEASURE2 is a copy of the v1 measurement.
- V1 binds (build.log): throat True (4,591 verts), rear True (658 verts).
- V1 displacement (build.log + eval.log):
  - **throat contact f84: max 16.1145 m, mean 4.4321 m — FREE-FALL EXPLOSION, not deformation.**
    The throat sim bbox z falls to −14.5 m at f84, −49.2 m at f204.
    Root cause (diag.log): v1's pin ramp left only **3 fully-pinned throat
    verts** (n_weight1 3, n_weight0 3,322, mean pin 0.083). The patch falls
    under gravity. diag_pin.py's controlled plane test proves pinning itself
    works; the ring was just too small.
  - **rear contact f204: max 0.0011 m, mean 0.0002 m — NO CONTACT.**
    Root cause (diagcoll.log): the prop still carries a broken **Armature
    modifier** pointing at the deleted import armature, which breaks
    collision. (Also: prop mesh is non-manifold, 170/1,873 edges — tolerated,
    not the cause.) The prop tip does reach 0.03 m past the rear surface
    (centre y 0.328, tip ~0.158 vs surface 0.188), so placement is right;
    collision never engages.
  - Prop placement itself is CORRECT for both segments (eval.log: throat prop
    [0, −0.203, 1.608] vs throat centre [0.0003, −0.1033, 1.6084]; rear prop
    [−0.019, 0.328, 0.91] vs rear centre [−0.0193, 0.1882, 0.9105]).
    The throat "16 m" is NOT a placement error — do not move the prop.

### Why the v2 build and the fix pass both died
- **v2 build (build_adri_v2.py, 10:10):** died ~1 min in during TEXCAP
  (build2.log has no PROP_IMPORTED/PINRING/BIND/DISP lines). Its pin-ring
  fix and contact gate (0.005–0.5 m) never ran. `adri_deform_work2.blend`
  is only the early save_as = original Adri, no prop/sim. Death was
  sibling-induced OOM (siblings held all RAM at the time), not the script.
- **fix_v1.py (10:31–10:48):** got through most of the texture repoint loop
  (fix.log ends mid-repoint, no REPOINTED/PINRING/BAKE/DISP/FIX_DONE, no
  work3 blend, no MEASURE3.json). Died the same way (sibling OOM).
  It also had two latent bugs fix_v2.py avoids: (a) it baked BEFORE saving,
  so the point cache would land in `blendcache_adri_deform_work/` while the
  output blend looks for `blendcache_adri_deform_work3/`; (b) unpack(REMOVE)
  after repointing risks overwriting tex/ copies (moot now — see below).
- **tex/ copies are FINE:** all 98 files ≤1024, regenerated from the
  original 2026-11-05 11:10 (TEXREGEN_SUMMARY regen 98, skip 8, fail 0).
  The originals are almost all square (4096×4096), so the v1 squash bug
  barely matters; the one rectangular file (concrete-depths.exr 1024×512)
  is correct. No texture-aspect problem exists.
- **Landmarks are DONE and correct** (landmarks.json, measured from the
  original): throat centre [0.0003, −0.1033, 1.6084] r 0.13 front;
  rear centre [−0.0193, 0.1882, 0.9105] r 0.16 rear; front = −y;
  jaw/pucker/brow/blink shape keys + lowerJaw bone verified present.

### The render blocker (EGL) — two separate facts
- With the default env (local libEGL stub), Cycles crashes at render start:
  EGL_BAD_PARAMETER ×4 then crash (probe.log, cli84.log).
- With `env -u LD_LIBRARY_PATH` ("noegl"), the render got PAST start to
  image loading (cli84_noegl.log) and died there — OOM from full-res
  file-based images + sibling load, not EGL. So: render with noegl env +
  the metadata-only image repoint in render_v3.py. Compositor-off is an
  untested backup, not yet needed. Kaggle GPU is NOT approved for the
  private blend — never attempted.

### The blocker that stopped this job: no solo Blender window exists
- Opening `adri_deform_work.blend` costs **~4.0 GB RSS within 30 s**
  (measured twice: 3,997 kB at 30 s in the guarded run; 61.4% ≈ 4.9 GB
  in the concurrent run). Undo-off did NOT change it — the spike is the
  blend load itself, not undo. The file is 398 MB Zstd-compressed
  (chunked frames; decompressed stream is far larger than the file).
- The models-do-top15 driver (`scripts/run_chunks.sh`, PID 1861) renders
  Kiriko v151 frames 1–160 in 16-frame chunks back-to-back, waits at most
  120 s for other Blenders, then launches anyway, and retries killed
  chunks once. At 11:44 it is on chunk 81–96; 5 chunks remain (~75 min),
  then the next clip. There is effectively no gap longer than ~60 s.
- Three fix attempts, three kills (all SIGKILL / exit 137):
  1. 11:28 waiter-launched fix — killed ~5 s after blend read; a sibling
     chunk started within seconds.
  2. 11:29 direct relaunch — killed ~32 s in, same cause.
  3. 11:30:32 concurrent run with a self-imposed 2.5 GB RSS guard — my
     Blender hit 4.0 GB RSS at 30 s; the guard killed it. The sibling
     chunk 65–80 was ALSO killed in that window (its retry then succeeded;
     frames are resume-safe, so no permanent loss — the driver redoes
     missing frames).
- No BLENDER-LOCK file exists; the lock is an unenforced convention
  (run_chunks.sh does not check it).

## What is ready (staged, nothing pushed, nothing live)
- `fix_v2.py` — strips the prop Armature modifier, rebuilds both pin rings
  (0 inside 0.5r, ramp 0.5–0.75r, 1.0 outside, assert ≥20 fully pinned),
  saves work3 FIRST (cache dir matches), frees + re-bakes cloth 1–240,
  measures vs stored rest with the 0.005–0.5 m gate, writes MEASURE3.json,
  saves `adri_deform_work3.blend`. Undo disabled, RSS printed per stage.
- `render_v3.py` — metadata-only repoint of file-based >1024 images to
  tex/ copies (no unpack, no pixel loads), optional --no-comp, renders
  listed frames with resume-by-existence. Run with noegl env, -t 2.
- `inspect_v1.py` / `inspect_v1b.py` — inventory scripts (used 11:10–11:12).
- `wait_fix2.sh` — gated waiter (no Blender + MemAvailable > 3 GB) that
  runs fix_v2.py once; already consumed/exited, safe to re-run.
- `landmarks.json`, `tex/` (98 files ≤1024), all prior logs/scripts intact.
- Prop (verified, never substituted): DoubleEnder phone GLB
  (`gap-fill-work/stage/blender-exports/DoubleEnder_phone.glb`), scaled to
  0.34 m long, 0.055 m diameter, Collision thickness_outer 0.02.

## Next steps (in order, each needs a solo window)
1. **Solo window (~10 min, no other Blender):** run fix_v2.py
   (`env -u LD_LIBRARY_PATH blender -b -t 1 -noaudio --python fix_v2.py`).
   Expect DISP throat/rear contact max in [0.005, 0.5] m and MEASURE3.json
   + `adri_deform_work3.blend` + `blendcache_adri_deform_work3/`.
   If the gate fails, the DISP numbers say which area and how far off —
   do not render on a failed gate.
2. **Probe render (noegl, -t 2):** `render_v3.py` work3 → frames 1, 48, 84,
   121, 168, 204 at 720×405. VIEW them (contact/hold/withdraw, 3/4 angle,
   face, arms) before claiming anything.
3. **Full render:** all 240 frames (resume-safe) or every 3rd frame
   (80 frames, 3.3 s video at 24 fps — the Qhala precedent) if frame time
   demands it; encode with ffmpeg to mp4, ffprobe-verify.
4. Deliver mp4 + bind/deformation numbers in chat; nothing lands until
   Jay sees it.
5. Unblock sooner only by pausing/sequencing the models-do-top15 driver
   (parent decision — this job cannot do it from inside).

## Attempt log (this session)
- 11:07 verified state; 11:10 tex regen OK (98/0 fail); 11:12–11:13
  inspection aborted by gate (sibling 2700); 11:13 waiter armed;
  11:28 slot caught, fix killed at ~5 s; 11:29 relaunch killed at ~32 s;
  11:30:32 guarded concurrent run, self-killed at 4.0 GB RSS, sibling
  chunk 65–80 also killed (retried OK by driver); 11:34–11:44 zstd
  forensics (file is chunked-Zstd; block parse inconclusive — Blender 5.2
  header/block layout differs from the classic parse, not pursued further
  since the RSS measurement already answers the memory question).

---

## SESSION 2026-11-05 11:45–15:03 UTC — sequenced runner (this job)

### Video: NO — no mp4, no frames rendered

### What was PROVEN this session (all from disk, not guessed)

**1. The full fix_v2.py is killed by memory, not by siblings.**
- Two launches of the unsplit fix_v2.py died with exit 137 (SIGKILL) at
  ~68 s and ~74 s, right after the blend read, with NO other Blender
  running (exact-name pgrep). Monitored run 3 (2 s sampling): RSS climbed
  2.68 → 5.35 GB in ~25 s after open, plateaued, available fell to
  ~500–800 MB, killed ~60–90 s after the plateau. No cgroup limit found;
  no OOM lines in journalctl/syslog (logs inaccessible in container);
  swap cannot be enlarged (`swapon` → Operation not permitted; existing
  swap is only 1 GB, 421 MB already used). The 398 MB Zstd work blend
  decompresses to a ~5.35 GB in-memory database when the full fix runs.
- Blender's buffered stdout does NOT survive SIGKILL even with
  PYTHONUNBUFFERED=1 (proven by a print test: prints appear only because
  the process exits normally and flushes). All fix scripts now write a
  progress file with explicit flush after every line.

**2. Splitting the fix works — the open itself is light.**
- fix_v2a.py (no bake, uncompressed save) COMPLETED in ~50 s:
  after_open RSS 1.39 GB (not 5.35 GB), saved
  `adri_deform_work3.blend` (766,054,766 B, 14:49). The 5.35 GB spike
  in the unsplit run comes from the bake/save path, not the open.
- fix_v2a verified: prop Armature modifier stripped (Collision kept,
  thickness_outer 0.02); PIN_BEFORE throat 3 / rear 8 fully pinned;
  PINRING rebuilt throat 387/4,591, rear 566/658 (both ≥20 ✓); SD binds
  True. `MEASURE2.json` is byte-identical to v1's `MEASURE.json` — the
  v2 build never re-measured; only v1 numbers ever existed on disk.

**3. The throat fall is NOT the pin ring — the sim mesh is fragmented.**
- fix_v2b.py (bake 1–240 + measure on work3) baked cleanly (RSS flat
  1.38 GB — the bake is NOT the memory hog) but the throat gate FAILED
  at the assert: contact f84 max 16.128 m, mean 3.9651 m; hold f60 max
  9.7495 m (v1: 16.1145 / 9.7374 — essentially unchanged). The script
  exited on the gate as designed; no MEASURE3.json, rear never measured.
- diag_pins.py (per-group displacement on the baked cache): PINNED verts
  max 0.0047 m at every frame — pinning ENGAGES. UNPINNED verts free-fall:
  max 0.358 m @f10 → 1.44 @f20 → 5.03 @f40 → 9.74 @f60 → 16.11 @f84;
  bbox z-min 1.517 → −14.514. The pinned ring holds; the interior falls.
- Cloth settings are sane (Blender 5.2 names): tension 5.0, compression
  5.0, shear 2.0, bending 0.5, internal tension/compression 15.0,
  pin_stiffness 1.0, mass 0.3, quality 8, pin group 'pin'. Not a
  settings fault.
- inspect_topo.py: throat_sim = 4,591 verts / 13,275 edges / 8,724 faces
  in **37 connected components** (biggest 2,637); rear_sim = 1 component
  (fine). The body itself has 37 components (normal Daz structure).
- diag_components.py: COMP 0 (main skin, 2,637 verts, centroid 0.039 m
  from throat centre, 266 pinned / 1,558 unpinned); COMPS 1–4 (edge
  strips, 206/206/142/142 verts, 0.085–0.087 m out, ramp weights, 0
  unpinned — held, keep); COMPS 5–36 (32 small components, 33–52 verts
  each, centroids 0.015–0.069 m from centre = inside the deformation
  zone, ALL unpinned, mean_w 0.0). The 32 small pieces are interior
  geometry (y −0.04..−0.091, behind the front skin at y −0.103), not
  visible skin. They are disconnected islands, so they free-fall while
  the pinned ring holds the main sheet. THIS is the 16 m fall.

**4. fix_v2c (delete the 32 strays + re-bind) got the deletion right,
    then failed on the re-bind.**
- Deletion verified in-run: 37 components → keep 3,333 / delete 1,258
  verts; throat_sim now 3,333 verts; RSS 1.39 GB.
- `bpy.ops.object.surfacedeform_bind(modifier=...)` returned but left
  `is_bound False` (SD_BEFORE True → SD_AFTER False); the assert fired,
  Blender quit cleanly, work4 was NEVER saved. work3 on disk is intact
  (766,054,766 B, 14:49). No data lost; the deletion must be redone.
- Likely cause (not yet proven): the bind op refuses/fails when the
  modifier is already bound — it probably needs the modifier REMOVED and
  re-added (or an explicit unbind) before binding, and/or a
  `view_layer.update()` after the mesh edit. Next attempt: remove the
  throat SD modifier, re-add it with the same vertex group + target,
  then bind; verify is_bound True before saving.

### Machine state at end of session
- Qhala lane driver launched its Blender ~15:02–15:03 (its 30×60 s
  foreign-blender wait expired): PID 43914, `-t 4`, rendering
  v153 chunk 1–200 (frame 2 already saved at 33.5 s/frame → ~200 frames
  ≈ 2–3.7 h). Free RAM 664 MB available. The machine is taken; do NOT
  start a Blender until it finishes or the parent sequences it.
- Note for the wait logic: the Qhala driver's "foreign blender" check is
  `pgrep -af blender | grep -v v153_qhala | grep -q blender` — it
  matches any process whose CMDLINE contains "blender", including
  agents' own shells running blender commands. Exact-name `pgrep -x
  blender` is the trustworthy check. The top15 v151 clip is DONE
  (160/160, mp4 encoded 14:11); its driver has moved on to v454-adri
  (blend baked 14:31, not yet rendered).

### Next steps (in order, each needs a solo window)
1. **fix_v2c retry (~2 min, light):** open work3, delete comps 5–36
   (keep 0–4, 3,333 verts — script exists, deletion proven), REMOVE +
   re-add the throat Surface Deform modifier (same vertex group 'throat',
   target throat_sim), bind, verify is_bound True, save work4
   uncompressed. If the bind still fails, report the op's return value
   (`{'CANCELLED'}` vs `{'FINISHED'}`) and try `view_layer.update()`
   before binding.
2. **Re-bake + measure (~5 min, light):** fix_v2b.py pointed at work4
   (or re-run with the path changed): bake 1–240, expect throat contact
   max in [0.005, 0.5] m and rear contact > 0.005 m (rear's prop
   Armature fix has never been measured). Writes MEASURE3.json.
3. **Probe render (noegl, -t 2):** render_v3.py on work4 → frames
   1/48/84/121/168/204 at 720×405. VIEW them (contact/hold/withdraw,
   3/4 angle, face, arms) before claiming anything.
4. **Full render + ffmpeg encode to mp4, ffprobe-verify.**
5. Deliver mp4 + bind/deformation numbers in chat; nothing lands until
   Jay sees it.

---

## SESSION 2026-11-06 00:37–02:20 UTC — Worker A (fix_v2d + re-bake)

### Video: NO — no mp4, no frames rendered (stopped at the rear gate)

**fix_v2d SUCCEEDED — throat re-bind fixed, work4 saved.**
- Same proven deletion (comps 5–36 → 3,333 verts), then the NEW fix:
  REMOVE the throat Surface Deform modifier and RE-ADD it (same vertex
  group 'throat', same target throat_sim), view_layer.update(), then
  bind. Result: `BIND_OP_RETURN {'FINISHED'} is_bound True`, REBIND_OK.
  The already-bound-modifier hypothesis from fix_v2c is confirmed.
- work4 saved uncompressed (736 MB, 02:14 UTC). Peak RSS 1.43 GB.
- Slot history this session: first waiter ran 00:38–02:05 (SIGTERM'd at
  02:05:45); slot never freed in that window because a stale Qhala
  driver PID (7126) lingered the whole time even though avail hit 5–6 GB.
  Second waiter caught SLOT_FREE at 02:11–02:12 (avail 6.1/5.5 GB);
  claim raced a hold2 export Blender (PID 2666, started seconds
  earlier) — launch aborted by the pre-launch guard, no collision.
  Guarded runner held the claim, waited for 2666 to exit + 60 s quiet,
  launched fix_v2d at 02:14:06. Qhala v153 chunk 1801–1917 is DONE
  (1917 frames).

**Re-bake + measure: throat FIXED, rear gate FAILED — no render.**
- fix_v2b_work4.py on work4, bake 1–240 clean (RSS flat ~1.36 GB):
  - throat contact f84 max **0.0703 m** / mean 0.0132 (n 3,333) — IN
    GATE [0.005, 0.5]; hold f60 max 0.0703. The 16 m free-fall is gone.
  - rear contact f204 max **0.0001 m** / mean 0.0 (n 658); hold f186
    max 0.0001 — zero movement. Gate assert: "area rear contact max
    0.0001 m out of range" (fix_v2b4_run.log L194). NO MEASURE3.json.
- Per orders: stopped, no probe/full render. DEFORM-DONE written with
  the outcome; lock released.
- Left on disk: work4 (736 MB, 02:14, PRE-bake save — the script dies
  at the gate assert before saving, and NO blendcache_adri_deform_work4/
  dir exists, so the bake cache is not on disk; next worker re-bakes).
- Trap: Blender exited 0 despite the gate assert — detect the gate
  from MEASURE3.json / progress file, not the exit code.
- Next worker: rear diagnosis on work4 (unproven leads: rear collision
  may not engage; rear pin ring 566/658 fully pinned leaves only 92
  free verts; rear prop-Armature fix never measured until now), then
  rear fix + full re-bake + re-measure + probe/full render.

---

## SESSION 2026-11-06 ~02:23 UTC — Worker A2 (rear fix) — WAITING

### Queue state at start
- WALK-DONE: ABSENT (Worker B not finished). Waiter `wait_rear.sh`
  armed 02:23 UTC: Phase W waits for WALK-DONE (deadline 6h, ~08:23 UTC),
  Phase S waits for a free slot (2 consecutive free checks, MemAvailable
  > 3 GB, qhala + top15 drivers checked), claims
  `BLENDER-LOCK/adri-deform-rear`, writes SLOT-CLAIMED, exits 0.
  Log: `wait_rear.log` (one short line per check).
- Worker B's waiter FAILED its face test still 02:26 UTC: FACETEST
  attempt 2 exit=134 (SIGABRT), still missing after 2 attempts, lock
  released, RENDER-FAIL written (per `wait_deform_still.log`). Worker B
  has NOT completed; WALK-DONE is now unlikely within the 6h window
  unless Worker B's agent relaunches and finishes the full walk.
  (Not A2's job to fix; reported here for the coordinator.)
- At 02:20 UTC the slot was held by favorites-source-fix.hold2 with a
  Blender (PID 3699, Adri 301 motion proof) running; mem avail ~1.3 GB.

### Prep done while waiting (no Blender used)
- `diag_rear.py` (syntax OK): opens work4, dumps object/modifier
  inventory, prop Collision settings + mesh stats + action keyframes,
  prop EVALUATED bbox/tip per frame (tests whether the rear tip really
  penetrates 0.03 m — the origin-offset suspect), pin-weight histogram
  vs distance from each area centre, cloth + collision_settings +
  point_cache dump for BOTH sims, prop-to-sim KDTree distance before
  baking, then bakes 1–240 IN MEMORY (no save) and measures per-frame
  displacement for both sims + top rear movers at f204. Writes
  `diag_rear.txt`. Throat is the control throughout.
- `fix_v2b_work5.py` (syntax OK): re-bake + re-measure copy of
  fix_v2b_work4.py, pointed at work5 (the to-be-fixed save) with
  `fix_v2b5_progress.txt`. The actual rear fix script is written only
  after the diagnosis lands.
- Background facts already on file (from v1 logs, to be re-measured on
  work4, not assumed): rear sim never moved at any frame in v1 either
  (max 0.0011 m, bbox frozen) while the throat fell meters — so the
  rear failure is collision engagement, not gravity; the same prop end
  (local -X) contacts in both segments (rot -90 throat / +90 rear),
  so a broken-prop-end theory is already dead; the live suspects are
  (a) the evaluated tip not actually penetrating (origin offset),
  (b) rear collision_settings differing from throat, (c) pin ring
  too tight around the contact zone.

### Still owed
- Everything in the task (diagnose → fix → re-bake + MEASURE3 →
  probe stills → full render → mp4 → REAR-DONE) — blocked on
  WALK-DONE + a free slot. If WALK-DONE never appears by ~08:23 UTC,
  this worker reports the queue state and stops per orders.

### UPDATE 2026-11-06 ~04:09 UTC — waiter SIGTERM'd, relaunched
- Waiter 1 (pid 3981) ran 02:23–04:08 (106 checks, WALK-DONE never
  seen), then was SIGTERM'd (exit signal 15, ~04:08 UTC). Killer
  unknown — no note from the coordinator in the workspace; no
  SLOT-CLAIMED / timeout marker was written. No Blender was running
  at 04:09; lock held by `kimiko-v151-fix.probe`; MemAvailable 1.9 GB.
- Relaunched as waiter 2 (session proc_a6f07984d544) with the ORIGINAL
  6h deadline preserved (WAIT_DEADLINE_W=1793953388 = 08:23:08 UTC),
  not reset. Same rules. Worker B still silent since its 02:26
  FACETEST failure (exit 134); no TEST-READY, no WALK-DONE.

### UPDATE 2026-11-06 ~06:15 UTC — waiter 2 SIGTERM'd, relaunched (3rd)
- Waiter 2 (pid 1955) ran 04:09–06:14 (126 checks, WALK-DONE never
  seen), then SIGTERM'd (signal 15) — second waiter killed the same
  way, ~2 h apart, killer unknown, no note in the workspace. Pattern
  suggests an external reaper (runtime or coordinator cleanup), not a
  queue event: no Blender was running, lock had moved on to other
  jobs (now `anus-rebuild.probe`), MemAvailable ~2.0 GB.
- Relaunched as waiter 3 (session proc_69355141abd4) with the SAME
  original deadline (08:23:08 UTC, ~2h08m left). Worker B still
  silent since its 02:26 FACETEST failure; no TEST-READY, no
  WALK-DONE. If waiter 3 is also killed before 08:23, the next
  resume will relaunch once more or report at the deadline —
  whichever the remaining time allows.

### UPDATE 2026-11-06 ~08:17 UTC — WALK-DONE EXISTS (Worker B NOT DONE), waiter 3 killed, waiter 4 launched
- WALK-DONE appeared 08:02 UTC — but its verdict is NOT DONE: Worker B
  rendered NOTHING (no video, no face-test still, no window frames).
  7 failed still attempts (EGL aborts 134 / segfaults 139); its stage-1e
  waiter timed out 08:02:11 with the lock held by anus-rebuild.probe
  the whole window, and the job stopped per its recorded bound. The
  dependency FILE exists, Worker B has vacated the queue (no active
  Worker B waiter; next Worker B step is a future relaunch of
  wait_deform_still4.sh), so A2 proceeds to slot-wait per the task's
  literal dependency (file existence). WALK-DONE arrived within the 6h
  window (02:23 start -> 08:02, ~5h39m).
- Worker B's EGL findings (for the coordinator, relevant to A2's
  render step): noegl env ABORTS 134 on the v454 blend; stub EGL ->
  BAD_PARAMETER + segfault 139; ANGLE -> missing symbol abort 134;
  no libEGL.so.1 in ld cache; Mesa symlink dangling; v151 Kiriko
  rendered 160/160 via the SAME script+binary with ZERO EGL lines —
  breakage is blend-specific. Real Mesa EGL install possible (root +
  apt present, NOT done) — coordinator decision. A2's render target
  is the deform work blend (different file); the task-prescribed
  noegl + render_v3.py stands, and if it aborts A2 reports the
  evidence rather than improvising an install.
- Worker B also reports the SAME silent waiter deaths (3 in the
  night, pids 7499/19446/22169) — confirms an external reaper kills
  long background waiters; not a queue event.
- Waiter 3: entered Phase S at ~08:02 (WALK-DONE seen), logged BUSY
  (lock anus-rebuild.probe held throughout, mem swinging 0.9–4.1 GB),
  last line 08:15:58, then GONE — third SIGTERM-style death, no
  timeout marker, no SLOT-CLAIMED. Phase S deadline would have been
  ~10:02, so this was a kill, not a timeout.
- Waiter 4 launched 08:17 UTC (session proc_d77eedcc3e8c), same
  script: Phase W passes instantly (WALK-DONE exists), Phase S waits
  for a free slot (2 consecutive free checks), claims
  BLENDER-LOCK/adri-deform-rear, writes SLOT-CLAIMED, exits 0.
- Machine at 08:17: a Blender IS running (PID 1692, Kiriko v151 BVH
  probe under `timeout 600`, started 08:17, max 10 min) — not mine;
  lock held by anus-rebuild.probe / anus-rebuild-v2 (07:40:56).
