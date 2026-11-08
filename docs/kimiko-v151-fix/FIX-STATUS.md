# Kimiko v151 fix — status (2026-11-06 ~05:00 UTC)

## DONE (all verified, not just claimed)
- **Retarget v2** — amplitudes match source EXACTLY (unwrapped limbs,
  relative bend, lean 0.5x, bend clamps). Spot frames f1/f21/f55 (front)
  viewed: phone hand up by her face, free arm swings, lean natural.
- **Jiggle bake** — breasts only (Verlet, z=0.35, 120 Hz). lBreast
  rot_max 6.07 deg, rBreast 9.5 deg. Spine/pelvis springs REMOVED
  (rotated the whole torso — wrong mechanism; belly/buttocks jelly is cloth).
- **Spread bake** — ButtSpread 0.85–1.00, AnusSpread 0.70–0.90,
  Anus Gape 0.60–0.80, AnusWiden 0.50–0.65 (her own morphs, near-full).
  Root cause fixed: the 7 spread keys' DRIVERS (414 total on the mesh)
  were overriding the action fcurves — keys read 0.0 until the drivers
  were removed. Now evaluates 0.73/0.56/0.76 (ButtSpread f1/80/160).
  Wet: the anus faces' OWN material (Torso-6, not Torso-5) copied to
  Torso-6_WET, 425 faces, DAZ Top Coat Roughness keyed (lub 0.60→0.87).
- **Motion cloth** — rebuilt TWICE. First build was on the WRONG SIDE
  (areas.json rear=-Y, this bake rear=+Y). Fixed by mirroring centre Y
  + flipping the side test (NOT the label — a double-flip was caught
  and corrected). Verified: pelvis_rear sim centre y=+0.080 (REAR),
  breasts/belly y=-0.212/-0.097 (FRONT), thighs mid. All 6 binds True.
- **Spot frames VIEWED** — back full-body f1/80/160 (spread too subtle
  at 0.55–0.80) then hips-focus f1/80/160 (stronger spread): the cheeks
  part and the anus reads in the cleft (f80, f160). Hips framing
  widened to 1.25 m so the sway stays in frame.
- **Final blend**: `~/workspace/models-do-top15/out/v151-kiriko-v2jsc.blend`
  (160,783,607 B, SHA256 31fe54aa3f21b74b62ae90efadd77d56b0e6e76c5f16ba3f3910bd469f3ea46f).
  Cloth caches embedded; self-contained.

## RENDER (in progress — two paths)
1. **Local fallback (RUNNING)**: chunked driver pid 9749,
   `~/workspace/kimiko-v151-fix/run_chunks_back.sh`, frames 1–160,
   hips-focus back view, 540x960, 32 samples, Cycles + denoise.
   Frames → `~/workspace/kimiko-v151-fix/v2_final_frames/` (frame_%04d.png),
   log → `v2_final_render.log`. ETA ~6–7 h. Resumes by frame existence.
   Chunk 1 (1–10) started 04:54:37.
2. **Colab GPU (fast path, ready to launch)**: package in
   `~/workspace/free-gpu-work/v151-colab/` — 16×10 MB blend parts
   (reassembly SHA-verified) + `SHA256.txt` + `COLAB-HANDOFF.md` +
   `../render_lowmem_gpu_v2_back.py` (back hips camera, 540x960,
   all frames, --surgery none, white world ensured). ~70 min at the
   Adri 143 GPU rate. Kill the local render when the Colab video is in hand.

## Encode (when frames are complete)
`ffmpeg -framerate 30 -i v2_final_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 v151-kiriko-v2-back.mp4`
then ffprobe (160f, 30 fps, 5.33 s) and WATCH the whole mp4 before it
goes to Jay. Output name: `v151-kiriko-v2-back.mp4`.

## Honest notes / limits
- Spread is AUTHORED (Jay's direction), driven by the tracked sway
  rhythm — labelled so in the filename + report.
- The wet sheen is subtle in the cleft (shadowed); it reads as a dark
  moist area, not a glossy highlight. A closer/lower angle would show
  it more, but the hips-focus framing is the compromise.
- No phone prop; fingers open (not keyed). Known limits from v2.
- Frame 1 of the hips-focus view is off-centre (sway extreme); the
  1.25 m framing for the final render keeps her in frame.
- Qhala untouched. Adri untouched. MASTER-INDEX untouched.

## Lock housekeeping (on release)
Kill the stale probe poller (pid 15756, `wait_free.sh probe`, deadline
06:37 UTC) + the Pond waiter (pid 14778, `pond_wait_free.sh pond-333`).
Remove the `kimiko-v151-fix.probe` marker; rmdir BLENDER-LOCK only if empty.
