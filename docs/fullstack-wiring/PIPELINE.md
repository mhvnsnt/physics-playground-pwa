# Unified full-stack pipeline — where every tool plugs in

Staged only. Nothing pushed, no live file touched, no Blender render run.
Tool registry: `config/tools.json` (ranked 1–10, licence + cost per tool).
Blocked items: `config/blocked.json` (paid, gated, licence-banned — never pulled).

## The stages, in order

```
0. SOURCE (Jay sends a link, or an existing library clip is reused)
   └─> duplicate-check: share code AND reel ID against MASTER-INDEX.json
       pinned route: python3 -m yt_dlp  →  FDown browser route only on
       "Cannot parse data" on all forms. No guessed URL, no gate bypass,
       no private-video route, no porn-site scraping. Ever.
1. CAPTURE — the video file itself
   Tools: yt-dlp + ffmpeg (rank 8). ffprobe-verify every file (size,
   pixels, fps, frame count). AV1 -> H.264 working copy (OpenCV reads
   0 frames of AV1). Orientation recorded: portrait vs landscape
   (see VIDEO-REFERENCES.md — the library is overwhelmingly portrait).
2. TRACK — pose + face + hands + segmentation, every frame
   Tool: MediaPipe suite (rank 1, Apache-2.0) — 33 pose landmarks,
   478-point face mesh + 52 blendshapes, 2x21 hand landmarks,
   person segmentation mask. Cross-check backend: MMPose/RTMPose
   whole-body 133 points (rank 5, Apache-2.0, NOT installed yet —
   install via scripts/install_free_tools.sh, first job is a
   cross-check on videos 152 and 143, reported against MediaPipe).
   Outputs per video: *_pose.csv, *_face_blendshapes.csv,
   *_face_mesh.csv, *_eyes_lips.csv, *_hands.csv, *_body_params.csv,
   REPORT.md + motion-notes JSON. Segment rule: cuts = separate
   mocaps, labelled; group = lead-subject-only; two-person clips
   never yield two clean person tracks from this single-subject
   tracker (see ACTS-CATALOG.md P6 method).
3. STUDY ANGLES (vertical = deeper per entry, horizontal = wider)
   Every clip is read in ALL of these ways before it is called studied:
   pose (joint trajectories), face blendshapes (52 channels),
   eyes (gaze + blink episodes), lips (pucker/funnel/roll/press),
   hands (2x21, phase timing), segmentation (mask widths per region),
   depth estimate (rank 6, relative only — see stage 4),
   optical flow / rhythm (cycle rate from hip-centre or jaw
   oscillation), jiggle proxy (stage 4), and a frame check (the
   tracker under-reads sometimes: 170's eye roll 0.38 vs a visibly
   full roll — frames are the tiebreaker, never the CSV alone).
4. JIGGLE / VOLUME / MASS estimation (all PROXY, see JIGGLE-VOLUME-MASS.md)
   Tool: scripts/jiggle_volume_mass.py (own code, tested).
   - Jiggle: detrend landmark/width series (15-frame moving average),
     report residual std + peak-to-peak + dominant frequency, with
     mask-glitch outliers rejected by a median/MAD rule AND counted.
   - Volume proxy: mean of squared mask widths (chest/waist/hip),
     reported as a relative index in px^2 with median + IQR — NEVER m^3.
   - Mass: NOT computed from pixels. Formula only (mass = volume x
     density, density 1000 kg/m^3 stated, +/-15% before volume error),
     and only once a calibrated volume exists (known height or
     calibration object in frame, or a TrueDepth/depth-camera capture).
   - Depth input (optional, relative only): Depth Anything V2 SMALL
     (rank 6, Apache-2.0). scripts/depth_proxy.py refuses any
     non-small variant (exit 2) and refuses to fake output when the
     model is not installed (exit 3).
   What 2D video CANNOT give: true tissue displacement, true depth,
   true volume, true mass. What WOULD give it: a depth camera /
   TrueDepth phone capture, multi-camera capture, or a 3D
   reconstruction from calibrated views — none of which exists in
   this library today. Say so, every time.
5. RETARGET — from tracks onto OUR models' own rigs
   Tool: Blender 5.2 LTS + Wiggle Bones (rank 2, GPL).
   Own-rig rule (non-negotiable): each file's own rig only, never
   another character's rig, never a generic fit claimed as its own.
   Face: ARKit-52 -> model mapping files in
   ~/workspace/face-tongue-wiring/mappings/ (Adri 47/4/1, Kiriko
   original 47/4/1, Qhala 48/4/0, Daldri 42/9/1, Kasumi 42/9/1,
   Pond 43/8/1; Jessy/Rahkasa/Madelyn LIMITED — see CATALOG.md).
   Body: CMU/Quaternius cycles (rank 9) retarget through the same
   walk-v2 pipeline; own-character base is MPFB2 CC0 (rank 10).
   Jiggle in the model: Wiggle Bones spring bones (stiffness,
   damping, gravity — live defaults jiggle Verlet 60/1.4/-9.8 are
   PROPOSED only until Jay confirms; suggested physics changes are
   never auto-applied). Proof rule: nothing counts as an animation
   until it is seen moving on a model, in bright Cycles, with
   denoising on — stills are not motion proof, T-pose is not motion.
6. PHONE — the game Jay actually plays
   Tool: Three.js PWA (rank 3, MIT), staged in
   ~/workspace/integrated-rebuild/ (select + world first, per Jay's
   19:00 verdict). Engine lane: Unreal + Chaos + MetaHuman/Live Link
   (rank 4, Epic EULA, free for this private project) is Jay's
   chosen engine — its patterns are rebuilt in our own code in the
   PWA; no Unreal build is claimed on this VM. Godot + Jolt
   (rank 7, MIT) is a reference lane only, never a second game.
   Live physics defaults (jiggle Verlet 60, damping 1.4, gravity
   -9.8; softbody XPBD 12/0.12/0.8) change only on Jay's say-so.

## Orientation rules (from VIDEO-REFERENCES.md)

- Portrait (vertical) clips dominate this library: phone-shot
  selfies, face close-ups, mirror posing. Face tracking is strongest
  here (face fills the frame); full-body framing is weakest (feet
  cropped, hips/legs out of frame in close-ups).
- Landscape (horizontal) clips are rare (video 165 is the only
  landscape found in the audited set so far — a 2h25m file, probe
  killed mid-run, contents unknown; never run full mocap blind).
  Landscape is what full-body acts NEED (two subjects side by side,
  kneeling, arching with room to move) — so landscape act clips are
  OWED, not just nice to have.
- Rotation handling: a tilted phone (video 211, tilted car selfie)
  still tracks, but head-orientation reads tilt as well as motion —
  record the tilt, do not correct it away silently. A clip shot
  sideways and stored rotated must be normalised to upright BEFORE
  tracking, or pose y-axes invert. The tracker scripts assume
  upright input; a rotated input is a tracking error, not a result.

## What this pipeline will NOT do (standing limits, repeated because
they are the ones that get quietly broken)

- No tongue data from the current face model (no tongueOut column).
  Tongue stays AUTHORABLE, labelled per part, never written into a CSV.
- No cheek suck/puff/raise or nose wrinkle data (cheekPuff, noseSneer,
  cheekSquint read 0.0 in 40/40 checked videos). The fix is a mesh
  cheek/nose measurement validated against DISFA AU6/AU9 curves, or a
  different official face model — NOT more clips of the same kind.
- No second-subject track from a continuous two-person shot.
- No contact claim from 2D landmark proximity. Contact timing rows
  are HAND-KEYED from frames, labelled HAND-KEYED, with frame ranges.
- No mass figure from pixels. No volume figure from pixels.
- No commercial game code/models/art/audio/logos/dialogue copied in,
  even privately. Patterns measured and rebuilt in own code only.
- No SMPL/SMPL-X output for adult content (model licence bans
  pornographic use — see blocked.json). No OpenPose (NC licence).
- One Blender at a time on this VM. Chunk renders, resume by frame.
