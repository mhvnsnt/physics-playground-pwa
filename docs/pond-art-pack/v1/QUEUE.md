# Pond art pack v1 — QUEUE

## Status: WAVE 1 DONE 2026-11-06 17:34 UTC — 5 of 5 safe shots rendered and viewed

Wave 1 (face 04, back 06, upper 07, boots 08, goggles 09) is DONE —
all 1365×2048, viewed by the maker, sizes in README.md. Claim file
removed from BLENDER-LOCK; slot is free (only `adri-454rebake`
remains there). Wave 2 (front full-body nudes 01/02/03/05) still
gated on `ANATOMY-VERIFIED.txt` — it does NOT exist yet.

## Queue position (updated)

1. **Pond coordinator's 295 anatomy fix** — head of Pond's queue.
   The pack's Wave 2 MUST use the fixed recipe, and the fix MUST use
   the keyframed-prop approach (see finding #2 below) — a plain
   Python prop assignment is silently overwritten by the baked
   action's keyframed False values.
2. **Pond art pack v1 Wave 2** — 4 shots, from the fixed 295 bake.
   `render_pack_v1.py` must be fixed first (its apply_anatomy sets
   props once before the shot loop — will NOT work as written).
3. Pond queue continues: 471 bake+probe+W1, 333, 471 W2, 052.

## Hard gates (in run_pack.sh — it refuses without them)

- `ANATOMY-VERIFIED.txt` must exist in this folder, with the
  probe-confirmed values (EXPOSE / SPREAD / PENIS / BULGE). It does
  NOT exist yet. I create it only after reading the Pond
  coordinator's probe result — never from a guess.
- Blender slot must be mine at run time (same one-at-a-time rule).

## Findings for the Pond coordinator (full detail in README.md)

1. **Framing formula fixed** — vfov must be 2·atan(12/50) = 27.0° with
   `sensor_fit = "VERTICAL"` for 2:3 portrait (was 39.6°, the horizontal fov).
2. **KEYFRAMED PROPS — the big one.** The baked action keyframes all 7
   rig props to False/0; plain Python prop assignments are silently
   overwritten at render time. Fix: `set_prop_keyed()` — set prop +
   keyframe_insert at the shot frame, frame_set FIRST, then visibility
   setup. Proven by the rendered boots image (shot 08). EVAL reads lie
   (still say boots_hide=True when the render shows boots) — only the
   rendered image is proof. `render_pack_v1.py` and the coordinator's
   `render_clip.py` 295 fix MUST use this approach.

## After the render

- I view every PNG myself (anatomy visible + correct, boots/goggles/
  hair right per the original, no blobs, no broken limbs, no frozen
  face) before calling any shot done.
- Report to the parent with the file list + sizes and the 3 best
  images for showing Jay. No push to the repo (parent's call).
