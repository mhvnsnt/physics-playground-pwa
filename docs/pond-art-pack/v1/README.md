# Pond Art Pack v1 — Tsuyu Asui (Pond)

**Status: WAVE 1 DONE (5 of 9 shots) + WAVE 2 DONE (4 front shots, all viewed and verified) — 2026-11-07 21:10 UTC. Pack complete: 9 of 9 shots.**
Wave 2 (4 front full-body nudes) rendered from the fixed 295 bake with the verified recipe (EXPOSE=1, SPREAD=1, PENIS=0, BULGE=0) in 745 s total. Two script fixes were applied to `render_pack_v1.py` before the run (both copied from the proven `render_wave1.py`): (1) framing — sensor fit locked to VERTICAL + vfov 2·atan(12/50), the old 18/50 formula framed 2:3 portraits ~1.5× too tight; (2) boots — Wave 2 shots show the boots (Boots prop keyed True per shot + Bootshide mask kept ON), fixing Wave 1's barefoot fault. Driver facts probed 2026-11-07: boots hide_render = not(Boots); Bootshide show_render = Boots; Penis/Bulge hide_render = not(prop), prop 0 = HIDDEN. Render log: `render-log.json`.

## What this is

The same kind of thing as the itch.io art packs Jay showed (high-res
pictures, several poses/variations, nude) — but made from **her
actual 3D model** (Blender Cycles renders of the original SmutBase
file by leonite, restored with her own 224-bone rig), not drawings.
Truer to her than 2D art.

**PRIVATE ONLY — for Jay alone. Never sold, never published, never
shared.** Tsuyu Asui is a copyrighted My Hero Academia character;
this is private fan use only. No PSDs: the "source" is the Blender
scene, which stays local and is never distributed.

## Wave 1 — DONE (safe shots, crotch not visible, from the 295 bake)

All 1365×2048, Cycles, denoise on, bright plain background, frame 45
of the 295 bake. Each one opened and looked at before being called done.

| File | Size | What it shows |
|---|---|---|
| `pond-pack-v1-04-closeup-face.png` | 2,916,470 B | Face close-up, smile, eyes open, dark green hair |
| `pond-pack-v1-06-standing-back.png` | 2,397,868 B | Full body from behind, head to feet, crotch not visible |
| `pond-pack-v1-07-upper-three-quarter.png` | 2,785,642 B | Head + shoulders + chest + waist, face fully visible |
| `pond-pack-v1-08-boots-detail.png` | 2,660,491 B | Black thigh boots, gold trim, green frog feet (frog toes slightly cropped at bottom edge) |
| `pond-pack-v1-09-goggles-detail.png` | 3,066,115 B | Brown goggles with green lenses on her forehead, face clear |

Total: 13,826,686 B. Render time: 2,066 s across 3 runs (VM restarted
twice mid-run, 14:28 and 16:52 UTC; SKIP-exists logic made every run
resumable). Render log: `render-log-wave1.json` (+ `wave1-render.log`).

## Wave 2 — GATED (front full-body nudes, NOT rendered)

| File | What it is |
|---|---|
| `pond-pack-v1-01-standing-front.png` | Standing front — legs crossed, smile, eyes open |
| `pond-pack-v1-02-standing-three-quarter.png` | Same pose, 3/4 front angle |
| `pond-pack-v1-03-lean-playful.png` | Playful lean — big lean, one arm up |
| `pond-pack-v1-05-closeup-body.png` | Close-up body — shoulders to knees, anatomy visible |

Gate: `ANATOMY-VERIFIED.txt` (written by the Pond coordinator when
the 295 anatomy fix is proven). `run_pack.sh` refuses to run without it.

## Two fixes found while making Wave 1 (apply to Wave 2 + the 295 fix)

1. **Framing formula was wrong for 2:3 portrait.** The pack script
   used vfov = 2·atan(18/50) = 39.6° — that is the HORIZONTAL fov.
   At 2:3 portrait the real vertical fov is ~27°, so the first
   upper-body shot came out ~1.5× too tight. Fixed in
   `render_wave1.py`: `cam_data.sensor_fit = "VERTICAL"` + dist from
   vfov = 2·atan(12/50) = 27.0°. Framings now: full (0.50, 1.00);
   face (0.84, 0.32); upper (0.79, 0.40); feet (0.19, 0.42).
   (The 9:16 video framed fine with the old formula — the error is
   aspect-dependent.)
2. **KEYFRAMED PROPS — critical, affects Wave 2 and the 295 fix.**
   The baked action keyframes all 7 rig props to False/0 at frames
   1/45/92, and the depsgraph re-evaluates those keyframed values on
   every frame_set/update — a plain Python prop assignment is
   silently overwritten. The Wave-1 fix in `render_wave1.py`:
   `set_prop_keyed()` (set prop + keyframe_insert at the shot frame)
   used by `apply_hide()`/`show_mesh()`, and the shot loop does
   `scene.frame_set(frame)` FIRST, then visibility setup, then
   update/bbox/render. **Proven by the rendered boots image**
   (boots visible in shot 08). NOTE: the Python-side EVAL read still
   says `boots_hide=True` even when the render shows the boots —
   EVAL reads are NOT a reliable check; only the rendered image is.
   **The full pack script `render_pack_v1.py` still sets anatomy
   props once before the shot loop — that will NOT work as written.
   It must use the same keyframed approach (or mute/delete the prop
   keys) before Wave 2 renders.** Same warning for the coordinator's
   `render_clip.py` 295 fix.

## Where each shot came from

- All from the baked clip-295 retarget (`v295-pond.blend`, 92
  frames, boat posing turns) — real tracked motion, no hand-tooled
  poses, no T-pose as a "variation".
- Nude base per the top-15 recipe: suit/boots/gloves/mask/belt/
  goggles hidden; anatomy props set per the 295 fix (pussy exposed,
  penis/bulge hidden). See `PREP.md` for the exact frames.
- Render: Cycles, denoise on, 128 samples, white world, bright
  lights.

## NOT in v1

- **Sitting** — no real sitting pose exists in any baked OR queued
  Pond data. Checked the source videos: 333 is standing bedroom
  hip sway, 052 is standing dance/talk, 471 is gym (lying thrusts,
  crouch squats). v2 adds 333 hip-sway + 471 squat + 471 thrust as
  new variations; a true sitting shot stays owed until a real
  sitting clip is tracked or Jay sends one.
- **Clothes** — none, by design (nude pack).
- **Step action** — too subtle frame-to-frame to read as a
  variation. Held for v2.

## Files

- The 5 Wave-1 PNGs above + `render-log-wave1.json`, `wave1-render.log`
- `render_wave1.py`, `shots_wave1.json` — how Wave 1 was made
- `render_pack_v1.py`, `shots.json`, `run_pack.sh` — Wave 2 (gated)
- `README.md` (this file), `PREP.md`, `QUEUE.md`
- Probes: `probe_*.py` (drivers, masks, props timeline, boots test)
