# Qhala lane — 5 new clips of her own (STAGED ONLY, nothing landed)

Owner: Qhala lane subagent, 2026-11-04. Separate lane from the top-15 assorted
job (Adri / original Kiriko / Pond). This file is the lane's only status file;
`~/workspace/models-do-top15/STATUS.md` is owned by a sibling job and is not
touched here.

## Pick method (followed in order)

1. No coordinator top-100 ranking file exists yet: `~/workspace/top100-work/`
   holds `METHOD.md`, `TOP15.md`, `scan_coverage.csv` and scan scripts, but no
   `TOP100-RANKING.md` / `top100.json`. So picks were computed from
   `scan_coverage.csv` and verified directly against each folder's CSVs.
2. Score = mean of pose% + face-mesh% + hands%, where each % is
   `detected` rows / total rows in that track's CSV. A CSV row total was
   NEVER used as a detection count — counts below were re-counted from the
   `detected` column in each folder's own CSVs and match `scan_coverage.csv`.
3. Excluded all 15 top-15 clips (301, 151, 034, 386, 295, 341, 029, 139, 070,
   333, 027, 098, 354, 111, 136). Qhala has zero existing retarget clips, so
   anything outside the 15 is new for her.
4. Long workhorses first (per order): 153, then 052. Then next-best by mean
   coverage, skipping only where a slot would duplicate (372 is a dance at
   96.6% but the dance slot is already 052 — skipped for variety, named here,
   not dropped silently).

## The 5 picks (render order = pick order)

### 1. Video 153 — POSING + HIP SWAY (long workhorse #1)
- Score: **78.5%** — pose 1905/1917, face 1324/1917, hands 1284/1917.
- Frames: 1917 at 30 fps (63.9 s). Source: `~/workspace/video-mocap/video153/`
  (`v153.mp4`, reel 1837778697672730).
- Creator (folder REPORT / motion-notes): **DreamThru Sinz**.
- What it is: single woman, living room, standing dance/posing to camera —
  hip sway and weight shift in place, arm gestures, hand on hip, lip-sync
  faces, strong pout moment (mouthPucker max 0.9967 @ f858).
- Segment: ONE continuous take — ffmpeg scene detection found zero scene
  changes. No split needed. Full-body upright on 1880/1917 frames.
- Why: the mandated first workhorse; long, full-body, posing + sway with a
  real lip-sync face track.

### 2. Video 052 — DANCE (long workhorse #2)
- Score: **75.6%** — pose 2047/2154, face 1276/2154, hands 1565/2154.
- Frames: 2154 at ~30 fps (71.8 s). Source: `~/workspace/video-mocap/video052/`
  (`v052.mp4`, reel 893416328381821).
- Creator: **not recorded in the folder** — motion-notes `owner` is null and
  the REPORT says the owner was not returned by the failed yt-dlp run and was
  not invented. NOT claimed from any index file.
- What it is: single woman, restaurant/bar interior, front dance with turns
  and arm/hand gestures. Full body in frame for most of the clip.
- Segment: no split recorded in REPORT / motion-notes; ffmpeg scene-cut
  check at prep confirmed ZERO cuts at gt(scene,0.4) — single take, no
  split needed.
- Why: the mandated second workhorse; the longest front-dance + turns clip
  in the pool, and the cleanest full-body dance reference after 153.

### 3. Video 331 — WALK / TURN (turn)
- Score: **93.7%** — pose 321/321, face 300/321, hands 281/321.
- Frames: 321 at 30 fps (10.7 s). Source: `~/workspace/video-mocap/video331/`
  (`v331.mp4`, reel 3623478867815018).
- Creator: **not recorded in the folder** — no owner field in REPORT or
  motion-notes; not guessed.
- What it is: single woman, indoor full-body posing — front view, hands on
  hips/waistband, slow turn to side/three-quarter profile, back to front,
  ending on a held pout (mouthPucker max 0.9944 @ f320, one of the strongest
  pouts in the library).
- Segment: ONE segment, frames 0–320, FEMALE single subject, no scene cuts.
- Why: highest-scoring turn clip outside the 15; fills the walk/turn slot
  with a true turn (front → side → front). It is a turn, not a walk cycle —
  no walk-cycle claim is made for it.

### 4. Video 160 — TALKING + SWAY
- Score: **84.0%** — pose 254/254, face 253/254, hands 133/254.
- Frames: 254 at 30 fps (8.5 s). Source: `~/workspace/video-mocap/video160/`
  (`v160.mp4`, reel 1728595301591473).
- Creator (folder REPORT / motion-notes): **hilami2**.
- What it is: single woman, frontal to camera, lip-sync/talking with smiles,
  head tilts and hand gestures.
- Segment: one continuous take per REPORT; ffmpeg scene-cut check at prep
  confirmed ZERO cuts at gt(scene,0.4) — single take, no split needed.
- LIMIT (named, not hidden): the source camera pushes in — full
  upper-body-plus-legs at frame 0, head-and-shoulders close-up by frame 253,
  feet never visible. The RENDER still frames full Qhala, but leg/foot pose
  in the late frames rides on tracked pose landmarks for a body that has
  left the source frame — those frames are flagged in the clip check, and
  the clip is judged on the talking/sway + face, not on leg work.
- Why: best-scoring talking clip outside the 15 that is a genuine
  talking + gesture performance (next talking candidates score lower:
  336 at 78.1%, 140 at 71.2% with hands only 92/668).

### 5. Video 367 — FACE-STRONG (coverage-strong)
- Score: **99.9%** — pose 578/578, face 576/578, hands 578/578.
- Frames: 578 at 30 fps (19.3 s). Source: `~/workspace/video-mocap/video367/`
  (`v367.mp4`, reel 1605145504690598).
- Creator: **not recorded in the folder** — no owner field in REPORT or
  motion-notes; not guessed.
- What it is: FEMALE single-subject, mirror selfie posing in a restroom,
  slight posing/turning, phone in hand. One continuous take, no scene cuts
  under gt(0.35).
- HONEST FACE NOTE: "face-strong" here means face-TRACK-strong — 576/578
  face frames with full pose + hands alongside, the highest all-round
  coverage in the pool. Expression RANGE is flat in this clip (smile max
  ~0.05, pucker max 0.20, jawOpen max 0.0014; blink channels carry most of
  the eye motion). It is not claimed as a big-expression clip; the big
  expressions in this lane live in 153 (pout 0.9967) and 331 (pout 0.9944).
- Why: the single best all-round coverage score outside the 15, and the
  only remaining slot (face-strong) it can fill without duplicating a slot.

## Deliberately skipped (named, not silent)

- **372** (96.6%, 451f, dance, pose 451/451, face 448/451, hands 408/451):
  skipped for variety only — the dance slot is 052. First reserve if any
  pick blocks.
- **256** (84.5%, Miss Anjela, frontal held pose + sustained pout): second
  reserve for the face slot.
- **161** (70.8%, Canelita, outdoor posing + short walk toward camera):
  reserve for a true walk slot; passed over because its face track is only
  20.4% and 331 scores far higher as the turn pick.

## Treatment (all 5, same for each)

- Qhala nude full body in her own bare-skin base form, full body in frame,
  no outfits, no partial framing, no cropped shots.
- Motion ONLY from the tracked CSVs on disk (pose 33, face mesh + 52
  blendshapes, hands 2×21, body params). No re-tracking, no invented timing,
  no averaging across cuts/subjects. Segment-split rule: each cut is its own
  retarget — all 5 picks are single-take / single-segment, so each renders
  as one clip (160's late close-up flagged above, not split, because there
  is no cut).
- Face via VERIFIED mapping only:
  `~/workspace/face-tongue-wiring/mappings/qhala.json` (+ `qhala.md`):
  48 mapped / 4 candidate (jawForward, jawLeft, jawRight, cheekPuff — shared
  jaw/cheek controls, direction unverified) / 0 unmapped. Candidate channels
  are driven only through their shared mapped control and are named in the
  clip check; nothing is faked for an unmapped channel because there are
  none. Tongue ONLY via ARKit tongueOut → tongue00–14 control chain; no
  tongue column exists in any of these 5 clips' blendshape CSVs, so the
  tongue stays still unless a clip's tongueOut channel carries it — the
  tongue is never invented from mouth data.
- Rig: Qhala's OWN rig only — original `Qhala_Upgrade_Version_1.1.blend`
  (qhala_rig, 1463 bones) via the bare-base working copy
  `~/workspace/bare-base-work/qhala/qhala_bare.blend` (same rig, duplicate
  armature modifier removed, original untouched). Never another model's rig,
  never a generic fit, never the shipped phone GLB as source.
- Render: out of T-pose, natural relaxed arms, full textured model from the
  original files, Cycles denoised, motion ≥ 32 samples, BRIGHT plain
  background, no dark/moody lighting.
- Verification: every rendered frame viewed before a clip is claimed; a
  clip is done only when a real video file exists and has been watched.
  Chunked renders, resumed by frame existence.

## Blender slot rule (hard)

The VM has no GPU and RAM drops under parallel jobs — ONE Blender at a time.
At pick time two Blenders were running (a Qhala armfix render, 1–144 step 3,
and a v371 GLB retarget). No Blender work was started for this lane until
the slot is free; if another Blender starts, this lane waits — never
concurrent. Renders run one at a time, in pick order (153 → 052 → 331 →
160 → 367).

## Render queue (updated per finished clip)

- [ ] 1. 153 — frames 1–1917 — PAUSED (Jay's order 2026-11-05 18:34 CST): ALL 1917 FRAMES RENDERED, zero gaps, chunk 10 (1801–1917) done 01:13:41 UTC rc=0, driver exited rc=0. MP4 NOT encoded (explicitly deferred). Lock released 01:13:51 UTC. Resume: encode → view → STATUS → deliver; then 052, 331, 160, 367. See PAUSED.md.
- [ ] 2. 052 — frames 0–2153 — NOT STARTED
- [ ] 3. 331 — frames 0–320 — NOT STARTED
- [ ] 4. 160 — frames 0–253 — NOT STARTED
- [ ] 5. 367 — frames 0–577 — NOT STARTED

## Render log — 2026-11-05 (third attempt, this lane)

- Slot: v375 retarget Blender finished ~09:41; lock claimed, probe + retarget
  153 run. While test stills were rendering, a sibling lane started its own
  Blender (PID 10119, render_demo.py v370_s02-kiriko, 09:50) without the
  lock. Per the slot rule this lane released the lock and waits for it to
  finish before any more Blender work — no concurrent Blender, ever.
- PROBE (re-run, corrected): BONE_COUNT 1463, BONES_MISSING none,
  face targets 108/108 present, shoulder 0.3184 m, pelvis height 1.1631 m,
  head height 1.6577 m. All 5 CSV sets verified (rows/detected match picks),
  no tongue column in any blendshape CSV. probe.json written.
- RIG CORRECTIONS (found by probe + bone dumps, fixed in the staged
  scripts before any retarget — the prep-time bone names were wrong):
  `bip_pelvis / bip_spine / bip_spine1 / bip_neck / bip_head` DO NOT EXIST.
  Real drivers: pelvis `hips`, spine `torso` + `chest`, head `head`, neck
  `neck`. Elbow pole is `bip_UpperArm_ik_target_*` and knee pole is
  `bip_hip_ik_target_*` (verified pole_subtargets of the two MCH IK
  constraints; the prep-time picks named mechanism bones / nonexistent
  bones). FK spine bones drive nothing and are no longer keyed. Control
  bones carry no constraints themselves, so keyed controls are not
  overridden. IK constraints stay LIVE (they are the mechanism: MCH IK
  chain → ORG bones → DEF deform bones); muting them would freeze the
  limbs in T-pose. Limb motion is via IK-target positions (axis-free), so
  no per-model swing-axis config applies; torso/chest/head euler axes are
  judged on stills. Sibling lessons applied: lean deviation wrapped to
  [-180,180] (153 has 61 jumps >90°, median lean 171.5° — unwrapped it
  would spin); limb endpoints gated on visibility >= 0.5, else hold rest
  (feet hold rest position, knee poles hold rest pole); fingers NOT keyed
  (stay relaxed, never claimed as finger-retargeted).
- RETARGET 153 DONE: `qhala-lane/v153_qhala.blend` (150 MB, 1917/1917
  frames keyed, ~87 s) + `v153_run.json`. Scale 0.001142 m/px
  (median shoulder 278.8 px). Held rows: pose 12, face 593, hands 633.
  Candidate channels used: cheekPuff, jawForward, jawLeft, jawRight
  (through shared mapped controls, named here). Fingers not keyed.
- TEST STILLS (frames 1, 300, 858, 1400, 1917, Cycles 32sp, 480x640):
  look is CORRECT — purple skin + neon green markings + dark face with
  glowing green eyes is Qhala's own bare-skin base (matches
  bare-base-work/qhala/qhala_bare.png); poses read as natural dance/posing
  with relaxed arms, weight shift, no T-pose. BUT framing is wrong: feet
  cropped at the ankles in every still. Cause found: the bbox Y depth is
  dominated by the tail swinging behind (max y 1.62), which pulled the
  camera look-at point +Y and put the model ~0.55 m closer than the design
  distance. FIXED in render_seq_qhala.py: camera now aims at the body's
  frontal plane (y=0) and margin 1.18 -> 1.25. Test stills deleted;
  re-test pending on the slot freeing.
- PACE: ~43–47 s/frame at `-t 2` on this 4-CPU VM. Full renders will use
  `-t 4`. At that pace clip 153 (1917f) is still many hours — chunks of
  ~200 frames with resume-by-existence, delivered per clip as each lands.
- 2026-11-05 ~11:04 VM RESTART: whole VM rebooted (~11:04, uptime 1 min at
  11:05); 151 render (PID 15631) died mid-chunk-3 (frames 1–45 done,
  v151-full2.log has no CHUNK 33..48 done line). The 151 job AUTO-RESUMED
  after the restart — Blender PID 1924, chunk 33–48, seen 11:05:25 — and
  still holds ~/workspace/BLENDER-LOCK (since 09:52). Qhala lane still
  waiting; no lock touched. (This lane's own earlier wait-loop died with
  the restart; a fresh wait loop was started 11:05.)
- 2026-11-05 ~13:04 SECOND VM RESTART: systemd PID 1 started 13:03:58;
  151 render killed mid-chunk-129–144 (frames up to 142 done, no done
  line in v151-full3.log). 151 AUTO-RESUMED again 13:04:41 at earliest
  incomplete chunk 65–80 (wrapper PID 1725, blender PID 1823), still
  holding the lock. Remaining 151: ~42 frames (67–80, 102–112, 143–159),
  ~1–1.5 h at its ~65–100 s/f pace. Qhala wait loop died with this
  restart too; relaunched 13:05. Pattern so far: VM restarts ~every 2 h
  (11:04, 13:04) and kills background wait loops — the wait is re-started
  after each restart; the slot itself is still legitimately held by 151.
- 2026-11-05 14:10 151 FINISHED: all 160/160 frames, lock released. Qhala
  claimed the lock 14:12:45 and started the 5-frame re-test (frames 1,
  300, 858, 1400, 1917, -t 4) to verify the camera fix (aim y=0,
  margin 1.25) shows full feet + headroom before committing to the
  1917-frame full render.
- RE-TEST v1 14:12–14:16 (~35 s/frame): framing FIXED, but frame 1400
  exposed a RETARGET defect (not framing): Qhala in a deep knee-bend
  crouch, feet floating ~0.74 m up, shins folded — source woman at
  1400 is standing on the floor (feet just below the source frame
  edge). Frame 1 same defect (left foot raised to 0.77 m; source shows
  both feet down). Cause: MediaPipe extrapolates ankles past the frame
  edge with HIGH visibility, and the fixed-scale map turns those into
  floating feet. Counted: 926/1905 detected frames have an ankle
  driven from y>1 with v>=0.5 (incl. a 360-frame stretch 1275–1634);
  NO frame has either ankle clearly in-frame (y<0.95, v>=0.5) — the
  ankles are never really seen in this clip. FIX (retarget_qhala.py):
  lm() returns None for any landmark outside the frame, and
  ankle/knee/heel use a 0.05 edge margin — feet/knee-poles hold rest
  (planted) unless really seen. Old defective blend kept as
  v153_qhala_v1_floating-feet.blend + v153_run_v1.json. Re-retarget v2
  ran 14:21–14:23 (95 s, rc=0, 1917/1917 keyed); edge_gated in
  v153_run.json: l_ankle 966, r_ankle 744, l_knee 599, r_knee 597,
  heels 324/113, wrists 61/13, elbows 39/12.
- RE-TEST v2 14:23–14:27 (~38 s/frame at -t 4): ALL FIVE PASS. Frame 1
  standing, both feet planted (was a raised-foot artifact); frame 1400
  standing lean, feet planted (was the floating-feet crouch — FIXED);
  300 hip-sway, 858 pout moment, 1917 turn/lean — all full feet +
  headroom, natural dance/posing, no T-pose, Qhala's own bare-skin base.
  Camera fix + edge-gate fix both verified. Full render is GO.
- LOCK INCIDENT 14:27 — sibling took the slot mid-claim: I held the
  lock (mkdir 14:12:45, empty dir) and was about to launch the 153
  chunk driver when a sibling Blender appeared — first PID 28856
  (adri --bone-check), then PID 28895 (adri v454 retarget,
  retarget_top15.py, out v454-adri.blend). The sibling lane
  "adri-454-walk" (wrapper pid=24281, started 14:27:48) wrote `owner`
  + `adri-454-walk` files INTO the lock directory I created, so my
  rmdir failed (dir not empty). I did NOT start Blender and did NOT
  touch their files — released in practice and waiting, per the slot
  rule. The lock protocol needs a coordinator ruling: mkdir-only claim
  vs owner-file claim collided. Full 153 render (chunk driver
  render_153_chunks.sh, 10 chunks, ~200f each, -t 4) is staged and
  ready to launch the moment the slot is free AND I hold the lock.
  (V2 test stills + v2 blend + run log already verified; nothing else
  blocks the render.)
- 2026-11-05 14:32 SLOT FREE (adri-454 retarget done, v454-adri.blend
  exists, lock dir left empty). Qhala re-claimed the lock (owner +
  qhala-153-render files, 14:32:35) and launched render_153_chunks.sh
  — 10 chunks x ~200f, -t 4, ~38 s/frame, ETA ~20 h for 1912 remaining
  frames. Driver resumes by frame existence if the VM restarts.
- DRIVER BUG 14:35 (333 lane, verified): the driver's "foreign Blender"
  check `pgrep -af blender | grep -v v153_qhala | grep -q blender`
  matched ANY process whose cmdline contains the word "blender" —
  other lanes' waiter shells (PIDs 30567, 43584 seen) and the check's
  own grep — so it logged "foreign blender up" every 60 s for the full
  30-iteration cap (~14:32–15:02) with NO Blender running, and chunk 1
  only started ~15:02. In chunk mode the real pace is ~20–24 s/frame
  (no per-frame reload), so chunk 1 (~200f) runs ~15:02–~16:15 and the
  full 1912 remaining frames are ~12 h, not ~20 h.
  FIX 15:05: check is now `pgrep -x blender` (process NAME — only the
  real Blender binary matches; verified: returns PID 43914, the live
  chunk-1 Blender). Old pipeline re-run on purpose reproduces the bug
  (matches on waiter shells). The running driver already parsed the
  buggy loop into memory, so the file fix alone cannot affect it:
  a swap watcher is armed (driver_swap.log) — it waits for
  "CHUNK 1..200 done" + no Blender running, then kills the old driver
  bash (PID 30240, NOT the Blender — chunk 1 is untouched and never
  restarted) and relaunches the fixed driver, which skips finished
  chunk 1 and runs the fixed check before chunk 2. If the VM restarts
  first, the watcher dies with it and the fixed driver is relaunched
  by hand on resume (resume by frame existence).
- RESTART #3 ~15:05 (uptime 1 min at 15:06): runtime/VM reboot killed
  the old (buggy) driver + chunk-1 Blender mid-chunk after frame 9
  (13 PNGs: 5 test + frames 1–9; chunk log ends FRAME 9). The swap
  watcher died too (only WATCHER_START in driver_swap.log) — no swap
  was needed: the old driver is dead. Lock still mine (owner files
  intact, 14:32). FIXED driver relaunched 15:06 (proc_10e188f90c9c):
  resumes chunk 1 at frame 10 by frame existence, fixed `pgrep -x`
  check (verified in file, line 29) before every chunk. No other lane
  holds the slot.
- 15:06–15:07 LOCK DIR EMPTIED BY RESTART: the ~15:05 reboot left
  ~/workspace/BLENDER-LOCK existing but EMPTY (owner files gone, dir
  mtime 15:06) — the running fixed driver was unaffected (it only
  checks the dir exists) and Blender 1912 kept rendering chunk 1
  (SKIP 8, SKIP 9 = resuming correctly). Owner files rewritten 15:07
  to re-establish the claim. Lesson: after any restart, re-check the
  lock dir CONTENTS, not just its existence.
- PROGRESS 17:38: chunks 1–2 done, chunk 3 (401–600) rendering at
  frame 520; 523 PNGs on disk. Pace ~18–22 s/frame in chunk mode.
  Remaining 1397 frames ≈ 8 h, ETA ~01:30 UTC. Lock intact (owner
  files 15:07). No restart since 15:05.
- FALL-THROUGH GUARD APPLIED 17:39–17:41 (Adri 454 job / coordinator):
  the per-chunk wait loop fell through after 30×60 s even if a
  foreign Blender was still up, and the lock was only checked once at
  script top. Guard added after the wait loop, before every Blender
  launch: re-check lock dir exists, and if `pgrep -x blender` still
  matches, abort the chunk with exit 1 (re-run driver later) instead
  of launching a second Blender. pgrep -x fix (333 lane) already in
  place, line 29 — both fixes now in render_153_chunks.sh and noted
  in v153_chunks.log (GUARD_APPLIED 17:39:57Z). Applied WITHOUT
  restarting any chunk: old driver bash (PID 1895) killed 17:39:45
  while chunk-3 Blender (PID 14040) kept rendering as an orphan
  (frames 525–527); script edited with no driver executing it;
  guarded driver relaunched, waited correctly on the orphan
  ("foreign blender up" 17:40:04), then RESTART #4 ~17:40 killed
  both; guarded driver relaunched again 17:40:xx (proc_9683ea8b6862)
  and resumed chunk 3 at frame 528 (frames 528–529 saved by 17:41:43).
  Lock survived restart #4 intact (owner files 15:07). 530 PNGs on
  disk; remaining 1389 frames ≈ 7.7 h.
- RESTART #5 ~19:51 (uptime 1 min at 19:52): guarded driver killed
  mid-chunk-5 (SIGTERM after 2 h 11 m). Before the kill it finished
  chunk 3 (401–600) 18:00 rc=0 and chunk 4 (601–800) 18:59 rc=0;
  chunk 5 reached frame 982. 984 PNGs on disk. Lock intact (owner
  files 15:07), guard still in the script (line 41). Guarded driver
  relaunched 19:52 (proc_f142d46e9053), resumed chunk 5 at frame 983
  (SKIP 982, frame 983 saved 19:53). Remaining 935 frames ≈ 4.6 h,
  ETA ~00:30 UTC.
- RESTART #6 ~22:04 (uptime 0 min at 22:05): guarded driver killed
  mid-chunk-8 (SIGTERM after 2 h 12 m). Before the kill it finished
  chunk 5 (801–1000) 19:57 rc=0, chunk 6 (1001–1200) 20:54 rc=0,
  chunk 7 (1201–1400) 22:00 rc=0; chunk 8 reached frame 1412.
  1413 PNGs on disk. Lock intact (owner files 15:07). Guarded driver
  relaunched 22:05 (proc_469b7daf2ca2), resumed chunk 8 at frame 1413
  (SKIP 1412, frame 1413 saved 22:06). Remaining 505 frames ≈ 2.5 h,
  ETA ~00:35 UTC.
- RESTART #7 ~23:57 (uptime 0 min at 23:57): guarded driver killed
  mid-chunk-9 (SIGTERM after 1 h 51 m). Before the kill it finished
  chunk 8 (1401–1600) 23:04 rc=0; chunk 9 reached frame 1712.
  1713 PNGs on disk. Lock intact (owner files 15:07). Guarded driver
  relaunched 23:57 (proc_314d771e4d42), resumed chunk 9 at frame 1713
  (SKIP 1710–1712). Remaining 205 frames ≈ 1.1 h, ETA ~01:05 UTC.
- PAUSED (Jay's order, 2026-11-05 18:34 CST — Adri first, then Kiriko,
  then Qhala): chunk 9 done 00:30:47 UTC rc=0, chunk 10 (1801–1917)
  done 01:13:41 UTC rc=0, ALL_CHUNKS_DONE, driver exited rc=0.
  Blender PID 6744 was NOT killed — it finished on its own. Final
  count 1917/1917 frames, zero gaps. MP4 NOT encoded (deferred by
  order). Lock released (claim files + rmdir) and verified gone
  01:13:51 UTC. Pause note: PAUSED.md. Resume steps in PAUSED.md.

## Prep log

- 2026-11-04: picks computed from `scan_coverage.csv`, re-verified from each
  folder's CSV `detected` columns (numbers above). No TOP100-RANKING.md /
  top100.json staged yet — that absence is why the fallback computation was
  used. Qhala face mapping read (48/4/0). Qhala source files located:
  original blend + bare-base working copy (see Treatment). Retarget script
  staging: see `qhala-lane/retarget_qhala.py` (staged, not run, until the
  slot frees).
- 2026-11-04: retarget design fixed at prep. The sibling
  `video-mocap/retarget.py` is a 2D-plane GLB proxy (fps 15, no face, no
  Qhala map) and is NOT reused here. Qhala's mesh follows her IK chain
  (sibling armfix measurement: hand_ik targets + poles drive the mesh, FK
  stays T-posed and does not drive it), so this lane drives IK targets +
  face bones from the .blend, not FK rotations on a GLB. Render pattern
  reuses the armfix job's proven settings: Cycles CPU, 32 samples,
  denoising, 480×640 PNG, resume by frame existence.
- 2026-11-04: scale warning for the parent — total render load is 5224
  frames (1917 + 2154 + 321 + 254 + 578) of CPU Cycles. Even at the armfix
  job's pace this is many hours across the lane; clips are delivered one
  at a time as each finishes, in pick order, not as a batch at the end.
- 2026-11-04: CSV layouts verified identical across all 5 picks: 143 pose
  columns (x/y/z/v per landmark) and 55 blendshape columns, with NO tongue
  column in any of the 5 — so the tongue stays still in this lane unless a
  future tongueOut track exists; never invented from mouth data.
- 2026-11-04: ffmpeg scene-cut checks for 052 and 160 COMPLETED: zero
  frames selected at gt(scene,0.4) for either video (the early count of
  "2" was the two showinfo config lines, not cut frames — verified by
  re-running with full line output, which shows config lines only). Both
  are single-take, no segment split needed. All 5 picks are now confirmed
  single-segment: 153 (zero scene changes), 052 (zero cuts @0.4), 331
  (single segment 0–320), 160 (zero cuts @0.4), 367 (no cuts under
  gt(0.35)).
