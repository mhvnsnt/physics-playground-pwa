# Kiriko belly poke v4 — closed-volume pressure cage rebuild

This supersedes v3. v3 narrowed the patch and improved cloth settings, but
it still used the OLD open-patch cage. v4 rebuilds BOTH versions with the
method from the video study, and says so plainly: **if it used the old
open-patch cage, it was rebuilt — v3's video is not the final word.**

Study: `~/workspace/video-mocap/BLENDER_STUDY.md` — videos 133/134
(Dylan Brooks Cloth + Surface Deform belly tutorials, method only, no
models copied) plus video 132 for timing. Read that file for the full
watched evidence.

## What v2 got wrong, proven by the study (ranked)

1. Patch far too big (pelvis to chest, 0.557 m). Narrowed to belly only.
2. Open flat patch of triangulated surface verts — no closed volume, no
   pressure. That is why it dimpled instead of wrapping/bulging, and why
   the last frame stayed wrinkled.
3. Uneven triangle density instead of an even subdivided quad grid.
4. Falloff 4.0 / strength 1.0 were already the tutorial numbers — NOT
   changed. They were never the problem.
5. Judged from a 3/4 view alone. v4 judges from a straight front view too.

## What v4 does (study checklist, all done)

- Even quad grid in the belly area: tris converted to quads, subdivided
  twice, applied — on the cage patch before simulation.
- Belly-only vertex group, poke point in the MIDDLE of the patch:
  A patch Z 0.908–1.108 centred on the 50-px-down point (1.0079);
  B patch Z 0.969–1.169 centred on the belly point (1.0691).
- Closed sim cage: belly duplicated + separated, extruded 0.05 m inward
  into a closed volume (Blender 5.2's extrude already keeps the original
  patch faces as the outer cap, so the volume was closed with zero
  boundary edges left — grid fill was therefore not needed, logged, not
  hidden), pin group (weight 1.0) on rim + inner rim only, Cloth with
  PRESSURE (factor 1.0) on the cage.
- Surface Deform on the body targeting the cage, bound to the belly
  group, falloff 4.0, strength 1.0. One build gotcha, fixed and recorded:
  SD binding first failed with "Target contains concave polygons" on
  the subdivided quad cage; triangulating the cage before binding fixed
  it (triangles are never concave; the cloth solver triangulates
  internally anyway, so the even-quad edge distribution is preserved).
- Round poker (radius 0.055 m) with Collision. Dent width scales with
  poker size: A dent 0.122 m wide vs 0.110 m poker; B dent 0.174 m wide
  (wider because the belly there protrudes more and gives way deeper).
- Motion at 24 fps: press 0.5 s (frames 1→13), hold 0.5 s (→25), release
  0.5 s (→37), settle 1.0 s (→61). No CorrectiveSmooth — the study
  method has none, and the even quad grid is what prevents wrinkling.
- Judged from the straight front view AND the 3/4 view, poke point
  marked, before/after frames, measured displacement.

## Results (baked-cache measurements — see MEASUREMENTS.json)

Baking matters: bare frame_set jumps in background evaluation returned
the bind-time state for a pressure cage (probe showed the dent frozen
at frames 37/61 while renders showed it settled). All v4 numbers come
from a baked cloth cache (frames 1–61). The first unbaked v4a build's
numbers were wrong and are discarded, not quoted.

- v4 A (50 px down): contact max 0.123 m, near-point mean 0.055 m,
  far mean 0.002 m (local). Surface pushed 0.079 m inward. Settle mean
  residual 0.016 m.
- v4 B (belly, the video): contact max 0.129 m, near mean 0.054 m,
  far mean 0.007 m. Surface pushed 0.112 m inward. Settle mean
  residual 0.009 m, with the poke-point delta wobbling across frames
  37–61 (0.026 → 0.0125 → 0.0192) — the one-or-two small overshoots the
  study describes.
- Honest settle caveat: a small residual hollow (~1–2 cm at the poke
  point) remains at frame 61 — the pressure volume does not fully
  re-inflate within 1 s. On screen the belly reads smooth and round
  after release (verified in the frame-37 render), NOT wrinkled like
  v2/v3's frozen last frames. That is a real improvement, not perfection.
- Front-view verdict (unchanged from v3): A's point sits on the pubic
  tattoo line at the groin edge; B's point sits on open belly below
  the navel. So the video is B again — A is rendered as a contact test
  and marked still for Jay to judge, not as the video.

## 60 Hz video watching (from v3, still true)

Sampling every frame of a 60 fps source (yt-dlp 60 fps format, ffmpeg
fps=60, tracking on all frames — continuous, not stills). Proved: a
2.000 s 60 fps clip yielded exactly 120 frames. 30 fps sources are
sampled at their true 30 fps, never upsampled and called 60 Hz.

## Video verification (from the finished mp4 itself)

- Contact frame (sim 13): ball denting mid-belly, skin wrapping around
  it — the wrap/bulge look from the tutorials, not a pinprick dimple.
- Final settle frame (sim 61): ball withdrawn, belly smooth and round,
  no frozen wrinkle. The ~1–2 cm residual hollow in the numbers is not
  visible as a wrinkle on screen.
- Render incident, not hidden: the first video pass was reaped
  mid-frame-9 (session tracking dropped, both script and Blender gone,
  no OOM — RAM was fine). The pass was restarted resume-safe, all
  frames then completed, and the mp4 was assembled from all 31 frames.

## Files (this folder)

- Video (B): `kiriko_belly_poke_v4.mp4` — 31 frames (1,3,…,61), 12 fps,
  2.58 s, Cycles 32 samples + denoise, textured, bright background.
- Contact tests: `test_a_contact.png`, `test_b_contact.png`;
  comparison: `comparison_v2_v4a_v4b.png`.
- Marked front stills: `front_a_marked.png`, `front_b_marked.png`
  (plus unmarked `front_*_rest.png`).
- Measurements: `MEASUREMENTS.json`; per-version `measure_a.json`,
  `measure_b.json`. Working blends: `kiriko_belly_v4a.blend`,
  `kiriko_belly_v4b.blend` (baked caches inside).
- Scripts: `build_v4.py`, `render_one.py`, `mark_front.py`,
  `make_comparison.py`, `run_video_b.sh`.
- v3 is kept intact in `../v3/` and is superseded, not deleted.
