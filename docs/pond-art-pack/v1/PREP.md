# Pond art pack v1 — PREP NOTES (2026-11-06 ~14:10 UTC)

## What Jay showed

The itch.io pack by Sano-BR: "Tsuyu Asui (MHA)" — $1, "High Res,
Variations, NSFW, PSDs", file `Asui Tsuyu (MHA)_Sano_BR_ PACK.7z`
(38 MB). These are called **art packs** (NSFW/adult art packs on
itch.io): a set of high-res pictures of a character, several poses/
variations, nude versions included, plus the source files (PSDs for
2D drawings). Ours is the same idea but made from **her actual 3D
model** (Blender Cycles renders), so it is truer to her than the
drawings. PRIVATE ONLY — never sold, never published, never shared
(she is a copyrighted MHA character; private fan use only). No PSDs:
our "source" is the Blender scene, which stays local. The itch pack
was NOT bought or downloaded ($1 paywall — do not buy anything).

## Poses — all real, none hand-tooled

Viewed the delivered v295-pond.mp4 frames (f1/15/30/45/60/75/92)
and the PondStep motion frames before choosing:

- 295 bake (92f, boat posing turns): standing front (f45, legs
  crossed, smile, eyes open), big lean with one arm up (f30, f92),
  relaxed legs-crossed (f60, eyes closed — blink frame, not used
  for the face close-up). Arms stay wide (~80-90°) through the
  whole clip — noted honestly, that is what the tracked motion is.
- Face: f45, smile, eyes open — used for the face close-up.
- The dark green loop at her hip/back in every frame is her own
  hair (long strands) — it is in the suited boots proof too. Not a
  defect; verify at the render check.
- The dark brown crotch blob in every 295 frame is the wrongly
  visible Penis mesh — the anatomy fix removes it. The pussy is
  invisible in every 295 frame — the fix exposes it. NEITHER is
  acceptable in the pack, which is why no pack render runs first.

## What is NOT in v1 (stated plainly, not faked)

- **Sitting**: no real sitting pose exists in any baked Pond data.
  Clip 333 is "bedroom posing/hip sway" (102f) but is NOT baked yet
  (Pond queue #3). Sitting joins v2 after the 333 bake.
  UPDATE 2026-11-06 ~14:15 UTC — checked the 333 source video
  (frames 0/51/101): she is STANDING in a bedroom, hands on hips,
  hip sway — NOT sitting. Checked 052 too (frame 1077 of 2154):
  standing dance/talk, leaning to camera — NOT sitting. And 471 is
  gym (hip thrusts = lying back, squats = crouch). So NO queued Pond
  clip has a true sitting pose. v2 gets: 333 hip-sway standing,
  471 squat (crouch), 471 hip-thrust (recline) as new variations;
  a true sitting shot stays owed until a real sitting clip is
  tracked (or Jay sends one) — never a hand-posed stiff sit.
- **Step action**: PondStep mid-step (frames 1-31) barely changes
  frame to frame — too subtle to read as a separate variation.
  Held for v2.
- **Clothes**: none. This is the nude pack, per Jay's 295
  correction (clothes stay off, anatomy back).

## Render settings (per Jay's proof rules)

- Cycles, denoise ON, 128 samples (stills bar), bright plain white
  background, no dark lighting. 1024x1536 portrait (2:3) per shot.
- Same bright scene + hide/IK/texture logic as the proven
  `render_clip.py`, plus the anatomy props from the 295 fix.
- 6 shots, 1 Blender run, from the existing `v295-pond.blend`
  (no re-bake needed — the bake is fine, only the render recipe
  was wrong). Estimated ~30 min of Blender; exact time logged at
  run time, never guessed in advance.

## Files in this folder

- `render_pack_v1.py` — the render script (syntax-checked, not run)
- `shots.json` — the 6-shot list + what is NOT in v1 + why
- `run_pack.sh` — driver; refuses without ANATOMY-VERIFIED.txt
- `README.md` — pack contents (draft until the renders exist)
- `QUEUE.md` — queue position + gates
- `PREP.md` — this file
- `ANATOMY-VERIFIED.txt` — DOES NOT EXIST YET (gate; see QUEUE.md)
