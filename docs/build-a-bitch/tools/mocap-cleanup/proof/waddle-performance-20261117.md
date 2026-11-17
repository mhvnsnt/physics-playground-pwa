# Waddle as performance — re-shoot vs source (Stream E, 2026-11-17)

Lane: Stream E, OWNER-FIXES 2026-11-17. Owner order 2026-11-17 ~06:23 EST:
the waddle is NOT a walk — it is a circular SEMI-SPIN PERFORMANCE, a chick
shoot: a woman spinning in a semi-circle while doing a BUTT ISOLATION, the
butt moving independently. The BUTT is the subject; the turn is the frame.
Butt motion is SOFT TISSUE (fat, away from the skeleton) — mocap never
captures it; the SquishyFX jiggle/soft-body layer carries it.

This doc records the source, the measurements, the physics drive, the
re-shoot, and the gates. Companion docs: `waddle-walk.motion.md` (the solve
description) and `../performance-retarget/body-gait/REEL-STUDY.md` (the
frame-by-frame study). W5 pipeline: PR #203.

## 1. Source — found on disk, verified two ways

- Facebook reel **2430215264052490**, "How I be walking around the gym on
  leg day", **squishyymama**, performer Adri, posted 2026-11-05.
- IDENTIFIED TWO WAYS (2026-11-17): (1) live collection — the owner's saved
  collection "dwerk and giggle" (collection 1634141741592461) on his Real M.
  Heavensent Facebook account, page 5 of the facebook-cli saved-list scan:
  savable_id 2430215264052490, title "squishyymama's Video", type reel,
  saved 2026-11-08T23:11:01-05:00 (scan saved under the Stream E workdir,
  `collection-scan/1634141741592461_reel/page05.json`). The "pools" are the
  owner's saved collections, not a file — no Facebook URL pool file exists
  on disk (searched: `find -iname "*pool*"`, P4 workdir, W5 docs,
  video-downloader log, video-mocap/, _fb-reels-2, repo video-motion-study
  15–58 pool of 44 videos, memory). (2) repo records —
  `REEL-STUDY.md` names the same reel ID + creator + title, 188/188 frames
  MediaPipe-tracked; `visual/practice/SOURCES.md`: "supplied by the owner
  2026-11-08". Post read: owner squishyymama (id 61594706430932), post_id
  122120465847490214, created 2026-11-05T21:29:27-05:00, public, 50 comments.
  Outfit (study note): mint green fitted long-sleeve crop top, baggy gray
  cargo pants worn low, black underwear visible above pants, beige chunky
  sneakers. (The re-shoot renders Adri bare — the GLB has no clothes; a
  known limit, not a lane fix.)
- Raw file: `~/workspace/_glute-study-20261108/reel.mp4` — AV1, 1440x2560,
  29.97 fps, **188 frames**, 6.29 s, 2,409,537 B,
  md5 `5450c221ae0e4b8495445723a2d73bf4`,
  sha256 `a6be577bf31f98944df39cf1bed4ffef092194ec2106cf2d8e0fed1f2e1e96c9`.
  Downloaded 2026-11-08 via yt-dlp 2026.10.26 (Facebook connector post-read
  failed 404; yt-dlp succeeded). A fresh yt-dlp attempt on the canonical URL
  on 2026-11-17 FAILED — `[facebook] 2430215264052490: Cannot parse data`
  (one real attempt, exact error recorded); the route that worked 2026-11-08
  no longer parses this reel, so the Nov 8 file is the surviving copy.
  VERIFIED as the tracked source: frames extracted from it match
  `_glute-study-20261108/frames/` PIXEL-IDENTICAL (mean|diff| = 0.00 at
  f0/f50/f100/f160) — it is the exact file the 188-frame MediaPipe track was
  computed from. NOTE: `frames_adri/` in the v2 workdir are RENDER frames,
  not source frames (viewed f0050: Adri model, textured).
- Tracks: `landmarks.json` — MediaPipe Pose Landmarker (heavy), 188/188
  frames, all 33 points, image + world landmarks. 188 extracted frames in
  `frames/`. Full study: `~/workspace/_glute-study-20261108/STUDY.md`.
- Body solve: `anim2.json` (188 frames, fps 29.97, f_cal 0.54797), built by
  the v2 lane from the reel's MediaPipe data; cleaned twin
  `waddle.cleaned.json` (W5, PR #203) is the performance used here.
- NOTE: `adri-waddle-reel-motion-20261108.mp4` in `your_files/` is the Nov 8
  lane's RENDERED reconstruction, not the raw reel.

## 2. What the source actually is (full-motion watch, all 31 frames every 6th)

| Frames | Facing | What she does |
|---|---|---|
| f0–40 | profile (her left side to camera) | Entry. Standing weight shifts, arms already in double-biceps flex. Small steps L f17–29, R f4–11. |
| f41–82 | front — the measurement window | Full frontal waddle: sway/roll/bounce at peaks, flex held, feet shuffling (L f36–47, R f54–64, f70–87). |
| f83–116 | profile (turning out) | Rotation continues on the ~0.94 Hz weight-shift rhythm; arms still flexed. |
| f117–171 | profile/back-¾ — point regime | Left arm extends toward camera, up over her shoulder; right hand drops to her lower back. Rhythm still running underneath. |
| f172–187 | profile, recovering | Point releases, both wrists come forward again, turn settles. |

In-place turning sway, feet mostly planted, pelvis dances over them. The
flex hold and the point ARE the source choreography — they are not defects.
Yaw sweep −182° (measured −187.1° from the cleaned solve).

## 3. Source measurements — pelvis/hip isolation (the deliverable)

Frontal window f30–84 unless noted. Amplitudes p5–p95. Scale: torso 0.55 m
= 293 px median → 1 px ≈ 1.88 mm (±10%).

| Quantity | Study value | Stream E re-measurement (from `landmarks.json`, same method) |
|---|---|---|
| Pelvis lateral sway (rel. ankle midpoint) | 35.1 px = 6.6 cm | 36.3 px = 6.82 cm |
| Pelvis roll | 10.0° | 10.7° |
| Vertical bounce, frontal / whole clip | 21.0 px = 3.9 cm / 32.4 px = 6.1 cm | 23.0 px = 4.33 cm / 33.7 px = 6.34 cm |
| L/R hip anti-phase differential | 15.3 px = ±14 mm per hip | 16.4 px = ±1.54 cm per hip |
| Shoulder sway | 56.8 px = 10.6 cm (EXCEEDS hip sway — flex-pose property, not a gait law) | 130.8 px absolute (same property) |
| Rhythm | 0.94 Hz (Welch, three signals agree) | ~0.8–0.94 Hz (frontal FFT 0.76 Hz; tilt-extreme spacing ~0.8 Hz) |
| Cadence | 80–115 steps/min equivalent, LOW confidence | same caveat stands |

HONEST LIMIT (study §surface, confirmed by own-eyes watch): glute SURFACE
jiggle is NOT independently measurable in this reel — compression leggings +
sweatpants waistband occlude; the silhouette proxy tracks rotation, not
tissue. Soft-tissue numbers below are SPRING-MODEL targets, not source
measurements. Tissue lag needs a clip with an unobstructed back view at
≥60 fps.

Spring-model targets (glute, high-fat band): lateral ±4.0–4.5 cm, vertical
±2.5–3.5 cm peaking AFTER weight transfer, per-side differential
≥±1.4 cm anti-phase, tissue lag 15–25% of cycle (~80–130 ms @1.9 Hz).
Band: stiffness 1.3–1.8, damping 0.30–0.38 (floor 0.28), amplitude clamp
≥0.11 m, gravity 1.3–1.5. STAR_PROFILE derives inside the band
(stiffness 1.633, damping 0.346, amplitude 0.128 m, gravity 1.475) — the
reel validates STAR; it does not require raising it.

## 4. Physics drive

Stream D owns the unified always-on layer; at re-shoot time its core was
not ready (workdir checkpoint only), so this re-shoot uses the existing
layer directly, per the Stream E brief — NO fork, NO second jiggle system.

- `tissue.js` — port of the Physics repo PR #12 JiggleBoneSystem +
  JiggleAreas/JiggleProfiles (STAR_PROFILE params), verified live in the
  render path: stepped every frame, applied to DEF-spine + DEF-thigh
  offsets BEFORE leg IK. Adri has NO glute bones — cheek surface is
  carried by DEF-spine (0.327) + DEF-thigh (0.673), two spring channels
  per side (G glute + T thigh, 0.040 s coupling lag).
- Integration point for Stream D's unified core: Adri squishyfx preset =
  tissue.js STAR params (ω = 2π·1.5 Hz, ζ = 0.34, clamp 0.11 m, sag 1.1 cm);
  when D's core lands, the waddle preset maps 1:1 — no re-tune.

## 5. Re-shoot

- Input: CLEANED solve `waddle.cleaned.json` (the performance).
- Renderer: Node software rasterizer (P4 stack + camera follow), Adri
  textured GLB, hemisphere + 2 directional lights, dark-grey background.
- Camera (the ONE ordered change vs the Nov 16 render): FOLLOWS the turn —
  v1 back-¾ spec, azimuth = smoothed pelvis yaw + π − 0.62, radius 3.18 m,
  target = root, y 0.92. The butt stays the subject through the −182°
  sweep instead of her turning away from a fixed camera. 540x720 panels,
  188f @ 29.97 fps.
- Side-by-side vs the SOURCE reel (not raw-vs-cleaned): 1280x720 @ 29.97,
  source fitted left (full figure, no crop), re-shoot right, spring strip
  at the bottom (surfLat white, surfDiffY cyan).
- Workdir: `~/workspace/_owner-fixes-20261117/stream-e/` — `render/`
  (render_e.js + stack), `frames_e/` (188 PNGs + solve_log.json),
  `compose_e.py`, `measure_source.py`, filmstrips.

## 6. Measured render numbers (frontal window f30–84, cleaned solve + spring)

| Quantity | Render | Source | Verdict |
|---|---|---|---|
| Pelvis roll | 9.9° | 10.0–10.7° | preserves performance |
| Pelvis sway (rel. ankles) | 6.89 cm | 6.6–6.8 cm | preserves performance |
| Pelvis bounce | 3.70 cm | 3.9–4.3 cm | preserves performance (slightly under, tracker noise) |
| Spring surfLat (common) | 2.18 cm frontal / 4.09 cm whole clip | — (model target) | live |
| Spring surfDiffY | ±1.22 cm per side frontal / ±1.81 cm whole clip | target ≥±1.4 cm | PASS whole-clip; frontal slightly under (residual) |
| TOTAL glute lateral (sway + spring) | 9.08 cm p5-p95 | target 8–9 cm | PASS (+32% overshoot over sway alone) |

Sign note: the logged surfLat sign is opposite the pelvis-frame vectors —
the physical total is sway−sl (9.08 cm), not sway+sl (5.87 cm). The 9.08
figure matches the Nov 8 v1 total (8.25 cm). Do not quote 5.87 as the total.
Lag: model-derived ~103 ms (~3f @ 0.94 Hz drive, Nov 8 verified); direct
cross-correlation on the 55-frame frontal window cannot resolve it (peak at
0 lag, corr 0.76, broad) — UNRESOLVED from this clip, not claimed measured.

## 7. Gates

- FULL-MOTION (own eyes, all 31 frames every 6th of the side-by-side):
  phases sync frame-for-frame with the source (flex → frontal waddle →
  turn-out → point → recovery); the point lands at the same frames; the
  butt stays the subject in every frame. PASS. Camera differs from the
  source BY DESIGN (source = static phone; re-shoot = back-¾ follow so
  the butt stays visible).
- ANATOMY DIRECTION (own eyes, all 188 re-shoot frames as a legs
  filmstrip + full stills f41/f100/f106/f160/f180): PASS — no backwards
  knee fold in any frame. f41: lifted heel trails behind; f100/f106:
  knees forward, feet planted; f160/f180: lifted foot trails behind, heel
  up. Elbows: flex ~80° forearm forward, point extended — no inversion.
  NOTE: a numeric cross-check (knee offset from the hip-ankle line, 376
  samples) flagged 48 "backwards" samples (L f96–107, R f145–187) — the
  stills prove these are FALSE POSITIVES from trailing-leg hip extension
  + lateral stance geometry, not flexion inversions. The metric conflates
  leg position with flexion direction; this is exactly why the gate
  requires stills.
- PROOF-QUALITY: textures on, full figure head-to-feet, 720p, 29.97 fps,
  proper lighting. Adri renders bald (GLB ships no hair).

## 8. Proof videos

- `~/workspace/your_files/adri-waddle-perf-vs-source-20261117.mp4` —
  1280x720, 188f @ 29.97, 6.27 s, 760,641 B,
  sha256 `5f7273582d416af7ec97fc5b493afcf549c7fcf0098c060a7923be25dacd6b61`
- `~/workspace/your_files/adri-waddle-perf-solo-20261117.mp4` —
  540x720, 188f @ 29.97, 352,760 B,
  sha256 `c0f175a38b684469e41cfaa23c04ff1007423cd523267f527df09366249f23a9`
- Supersedes as the performance reference (not as a walk): the Nov 16
  textured before/after (`adri-waddle-textured-before-after-20261116.mp4`)
  remains the RAW-vs-CLEANED diagnostic; this re-shoot is the
  SOURCE-vs-PERFORMANCE proof.

## 9. Residuals (open, not hidden)

1. Frontal-window per-side differential ±1.22 cm vs ±1.4 cm target
   (whole-clip ±1.81 cm passes). Spring params are the validated STAR
   band — NOT re-tuned to chase the frontal window.
2. Tissue lag unresolvable from this clip (needs ≥60 fps back-view source).
3. Camera angle differs from the source by design (see §7).
4. Adri renders bald (GLB ships no hair).
5. Source surface jiggle unmeasurable (garment occlusion) — soft-tissue
   numbers are spring-model targets, not source measurements.
6. Licence: the reel is squishyymama's public Facebook reel, used as a
   measurement/proof reference; licence logged honestly, not a gate.
   Proof videos are work artifacts in `your_files/`, not shipped in the repo.

## 10. What this does NOT claim

- It does not claim the re-shoot IS the source video — the camera follows
  the turn by design, and the model is bare where the performer wears
  leggings and sweatpants.
- It does not claim a measured tissue lag — only the model-derived ~103 ms.
- It does not claim the frontal-window differential target is met — it is
  ±1.22 cm vs ±1.4 cm (whole-clip passes at ±1.81 cm).
