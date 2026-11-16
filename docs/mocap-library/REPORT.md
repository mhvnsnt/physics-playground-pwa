# Mocap-to-Animation Library — REPORT

Private only. Nothing in this folder was pushed to any repo by this job
(parent pushes after verification). Originals untouched; all work here reads
existing files and writes only into `~/workspace/mocap-library/`.

## 1. What was actually on disk (correction to the brief)

The brief said "only v01 was previously retarget-baked". That is WRONG on the
evidence: `video-mocap/retarget/` already held **205 retarget GLBs** (9.66 GB)
covering exactly the 82 tracked videos — Kiriko 82, Adri 60, Lae'zel 63 —
built by the 2D-plane proxy retarget (`video-mocap/retarget.py`, 21-job
universal bone map, hips location only, limb/torso rotations from image-plane
segment angles at 0.5 scale, clamped). This job did NOT re-bake those 205;
it verified their headers (action name, channels, max keyframes), organized
them, indexed everything, render-tested two of them, and flagged what is
missing. Claiming 205 fresh bakes here would have been false.

## 2. Master archive index — 134 videos, reconciled exactly

- **86 tracked, 48 failed/not-downloaded = 134 (videos 1–134).**
- Tracked = 82 (videos 1–130 set) + 131 (lip combo) + 132 (stretch) + 133/134
  (Blender tutorials, method study only).
- Failed split, stated precisely (the brief's "48 failed" aggregates two
  different states): **42 yt-dlp-failed** (batch result rows with verbatim
  errors: mostly "Cannot parse data", plus timeouts, remote-end-closed, and
  incomplete reads) + **6 with no batch result at all** (videos 6, 7, 8, 11,
  12, 13 — cannot-parse failures documented in motion-notes.json and the
  clean failed list, with verbatim share URLs in the index). The clean failed
  list's 48 sections match this index's 48 exactly.
- Per video the index holds: verbatim share URL, canonical reel URL,
  owner/caption from metadata, mp4 file + ffprobe duration/fps/size +
  SHA-256, pose CSV + row count, face summary rates, retarget clips with
  size + SHA-256 + action/channel/keyframe counts, quality tier, and the
  pipeline script version (build_index.py v1.0, retarget.py as found).
- Rerun key: with share URL + canonical URL + SHA-256 + script version, any
  tracked video can be re-fetched and rerun through an improved pipeline.
  The 48 failed videos have URLs but no file to re-run until a download
  route works — that route decision is still Jay's, and nothing here claims
  them as downloadable.

## 3. Animation library — 205 clips, organized, with honest limits

- `library/library.json` + `library/by-model/*.json`: one row per clip —
  clip_id, video, model, motion type, quality tier, pose rate, source file,
  size, SHA-256, meshes/skins, retarget action name/channels/max keyframes,
  method, improvement flag.
- `library/clips/` holds symlinks to the GLBs in `video-mocap/retarget/`,
  NOT copies: the GLBs total 9.66 GB and copying them would duplicate that
  for no benefit. If the library is copied elsewhere, copy the GLB files
  themselves (sizes + SHA-256 in library.json) and replace the links.
  See `library/CLIPS-README.md`.
- Motion types (classified ONLY where a caption or the v1–5 filename names
  the motion; nothing invented): dance 11, stretch 10, hip_jiggle 11,
  fitness 6, unclassified_body 167. The 167 unclassified clips carry the
  improvement flag NEEDS-VIEW-CLASSIFY: each needs a per-video viewing pass
  before it can be sorted into walk/dance/stretch/etc., because the batch
  captions and motion-notes labels are generic ("Video Physics Motion
  Study…") and the motion-notes file mixes entries across passes (one
  earlier classification attempt using it mislabelled videos — caught and
  discarded; it is NOT used as a classification source here).
- Body-part coverage: body pose (33 landmarks) on all tracked videos;
  face/eye/lip tracks exist for the back catalog (full face ≥50% on 30,
  partial on 17, none on 35) but NO face retarget clip exists yet — face
  is not in any of the 205 body clips. Hands tracked in 77/82 back-catalog
  videos but not in the body retargets either.
- Quality tiers (tracked videos): A 65, B 11, C 3, blank 5 (videos 1–5),
  METHOD_ONLY 2 (133/134). Low-pose-rate clips (tier C, plus the 5 videos
  with pose detection <0.70 named in earlier work: 24, 63, 90, 118, 129)
  carry LOW_POSE_RATE flags: re-track with a different filter or use a
  different segment; do not present their retargets as clean.
- Video 4 (group dance) is lead-dancer-only in the pose track — flagged,
  never use as a crowd clip without re-tracking.

## 4. View + test on models — 2 render-tested, 203 header-verified

Render method: Blender 5.2 headless, Cycles, 32 samples + denoising, bright
background, 480×480, 8 evenly-spaced frames per clip, assembled to mp4.
EEVEE and Workbench both crash headless on this VM (no GPU, EGL errors) —
Cycles is the only working renderer here, which is why only 2 clips got full
render tests in this job. Camera framing is too wide in both tests (figure
~45% of frame height; fix: camera distance height×1.1 instead of ×1.6).

### Test 1 — v01-kiriko, spine stretch (RETARGETED_v01_kiriko, 690 keyframes)
- Files: `tests/v01-kiriko-cycles/` (8 frames + frames.json + v01-kiriko-test.mp4)
- Verdict: **PARTIAL PASS.** Clip plays, textured, no T-pose freeze, arms and
  torso move — but the spine hinge (forward bend + backward arch) reads
  WEAKLY: the figure stays mostly upright across sampled frames. Cause: the
  2D-proxy method (one-axis rotations, 0.5 scale, clamped). Improvement
  demanded: re-retarget with a larger spine rotation scale and/or a second
  rotation axis, or a full 3D pose estimation pass; re-render and re-judge.
  Feet stay planted in most frames; one mid frame shows a foot slightly off
  the ground — check foot planting in the re-retarget.

### Test 2 — v03-kiriko, jiggle (RETARGETED_v03_kiriko, 192 keyframes)
- Files: `tests/v03-kiriko-cycles/` (8 frames + frames.json + v03-kiriko-test.mp4)
- Verdict: **PASS WITH NOTES.** The torso turn/bend reads clearly in the
  later frames, arms move (still fairly straight — same 2D-proxy limit),
  figure stays textured and grounded. Face is FROZEN (no face layer in any
  body retarget) — improvement demanded: layer face/blink/gaze from the
  face tracks onto the body clip (layered blending per the world-building
  research), then re-render.

### Not tested on models (stated, not hidden)
- The other 203 clips are HEADER-VERIFIED only (GLB JSON parsed: retarget
  action present, channels and keyframe counts recorded in library.json).
  They are NOT claimed render-tested.
- **No Qhala, Daldri, Pond, or Jessy clips exist at all.** Baking them
  needs each model's own bone map measured from its own rig (the retarget
  script only has kiriko/laezel/adri maps) — that is the single biggest
  missing piece for "animations on the favorites". Never substitute another
  model's clip for these characters.
- No Adri or Lae'zel render test was completed in this job (Kiriko only,
  for time: each Cycles test is ~10 minutes on this CPU-only VM).

## 5. Improvements made in this job
1. Index built from verified sources (batch results, tracked.json, face
   summaries, failed list) — not from the mixed motion-notes file.
2. Failed count reconciled exactly (42 + 6 = 48) with verbatim URLs/errors.
3. Retarget duplication bug caught: the index builder double-counted clips
   for videos ≥100 (two overlapping globs); deduped by filename (205, not 268).
4. Motion classification corrected twice (substring "lip" in "clips";
   generic motion-notes labels) and finally restricted to verified captions
   + v1–5 filenames — 167 clips left honestly unclassified instead of
   mislabelled.
5. Test-render pipeline proven on Cycles (render_test.py) after EEVEE /
   Workbench headless failures were diagnosed (no GPU, EGL), with the
   framing fix recorded for the next test run.

## 6. World-building research + wiring (for the gameplay build, not duplicating it)
- `world-building-research.md`: props in three kinds (set dressing /
  interactable / physics) with the consistency rule (identical-looking props
  must behave identically, or players stop trusting objects); in-world
  animation as a state machine with layered blending (lower-body locomotion
  + upper-body/face layers, blend times 0.1–0.5 s by transition type);
  ambient life (looping props, NPC dwell loops, triggered props with
  0.8–1.2 s settle + 1–2 overshoots, matching the belly-poke timing).
- `world-building-wiring.json`: staged object taxonomy, clip-consumption
  contract (model, rig_bone_map, loop + loop_closure_diff, body_mask,
  blend times, root_motion), clip-to-state suggestions, and placement rules
  for the gameplay build to consume. The gameplay build's own stage files
  were read; its mocap index was only a 4-video stub and is superseded by
  this index.
- Sources are public web research (URLs in the research doc); patterns only,
  no commercial code/art/audio/dialogue copied.

## 7. Repo archive — staged, with the honest size limit
- Staged here: MASTER-INDEX.json + MASTER-INDEX.md, library metadata +
  clip symlinks, test renders, pipeline scripts, world-building research +
  wiring, this REPORT.
- **Size limit, stated plainly:** measured on disk, source mp4s ≈ 2.0 GB
  (originals + H.264 copies), retarget GLBs ≈ 9.66 GB, whole video-mocap
  folder ≈ 12 GB. The earlier "~12 GB raw videos" figure conflates the
  folder total with the videos themselves. Neither the mp4s nor the GLBs
  can go into git as plain files (per-file/repo limits; a 510 MB push
  already timed out once and had to be chunked). The repo archive therefore
  holds the index + URLs + hashes + mocap metadata + clips-by-reference,
  and any video/clip can be re-fetched from its URL and re-baked with the
  archived pipeline scripts. Raw files stay on disk as the only copies for
  links that may expire. The 48 failed videos have no file to archive at all
  until a download route works. **Do not claim any raw video or GLB as
  landed in the repo from this job — none was pushed.**

## 8. Blockers (exact reasons)
1. 48 failed videos: no download route yet (Jay's route decision still owed;
   browser job failed on no download button + devtools not opening).
2. Qhala/Daldri/Pond/Jessy retargets: no bone maps in the retarget script;
   needs per-model rig measurement first.
3. Face layer: face tracks exist but no face retarget pipeline exists yet.
4. 167 clips unclassified: needs a per-video viewing pass (human or
   per-video caption review), not a bulk guess.
5. Render tests: CPU-only VM, Cycles only, ~10 min per 8-frame test —
   full 205-clip render testing is a long batch job, not a single turn.
6. Loop closure / foot slide: not measured for any clip yet — required
   before a clip enters the locomotion blend space.
