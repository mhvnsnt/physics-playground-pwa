# HONEYBEBOW PROOF RENDER — RENDER REPORT
Render lane, 2026-11-17 ~23:21 EST. Delivered to parent (no PR, no owner presentation).

## Artifacts (all in `~/workspace/_honeybebou-face-20261117/render/`)

| Artifact | Size | sha256 | Spec |
|---|---|---|---|
| `honeybebou-adri-side-by-side-20261117.mp4` | 3,614,776 B | `273103b82ef945a74862abc39814f8474726e7dff42a1fb6f514612121e59719` | 1686x720, 216f, 30 fps, 7.2 s, h264 crf 18 |
| `honeybebou-adri-face-20261117.mp4` (Adri only) | 1,096,396 B | `865718df3229714009c5324992d1fb71ccdb14cf7fe5e5897c46f4c047d558c0` | 1280x720, 216f, 30 fps, 7.2 s |
| `honeybebou-adri-filmstrip-20261117.png` | 1,386,693 B | `af1137d07dc370d2ec6caa90db0c353159a237e2eae11fd1a32c463a28348586` | 12 tiles (every 18f), 2244x720 |
| `measures-face.json` | 231,215 B | `c926132ba13b41d59921ff8dc0b085c63f24bd7a69892225f41100cd771b034c` | 216 frames, 0 missing |
| `hook-www/clip.json` (the drive) | — | `1c92e21a1a8dfa496db329f62486980e99869d184354a20661cba823778af7e7` | 216f |
| `frames-face/f0000–f0215.png` | 302–430 KB each | — | 216/216 valid, no frozen, no truncated |

Side-by-side layout: left = reel frames 405x720 (letterboxed portrait, no stretch), right = Adri 1280x720; labels SOURCE (top-left) / ADRI (top-right of right panel — top-left collided with the harness's own frame label, fixed in the final assembly). Harness label kept: `HONEYBEBOW — Adri | hook-beat/retract | fNNN/216 | hookMag X mm`.

## What drove live vs baked/kinematic

- **LIVE:** FSMP cheek lattice (38 virtual bones, 122 patch verts), poke force ∝ lipCornerR corr (0.42–0.47 N through the beat); corner drive from clip corr on 3 corner bones; all 47 mapped ARKit-52 bone drivers (W5-cleaned, gains applied upstream in drive.json); jaw driver (jawRad 0.65, R2-verified); eye lids/gaze; hand/arm (W6 pattern); head from drive.json.
- **KINEMATIC / BAKED:** tongue = v3 kinematic TW push (tongueOut = measured ext, txTongueLateral = measured wiggle). **XPBD tongue is NOT live** — see below. Hands = arm/corr time-warped from the hook-test v3 clip (same gesture; NOT re-tracked from this reel — stated plainly). Head pitch = verbatim from drive.json (artifact included, not patched).
- **W5:** blendshape cleaning/gains applied upstream by the parent lane; render lane consumed drive.json as given.
- **FSMP:** cheek lattice live. Tongue FSMP off (`enableTongue:false` in the harness); tongue anchors exist but unused.
- **XPBD:** not live. Child B's `tongue_step.js` is ESM (`export createTongueStep`, imports `./w8w9/xpbd-tongue.mjs`) with no bridge to the classic-script harness's `window.__tongueStep(i,ch)` seam; it needs per-frame `seedPositions` (tet nodes in Blender bind space via live LBS from posed tongue bones — no such code exists in the harness; Child B used an offline `bone_matrices.json`); write-back targets `out.skinned` (143 tongue-patch verts) "into the tongue mesh verts" — the patch mesh in Adri.glb is not identified/wired in the harness. Even wired, protrusion comes ONLY from the kinematic seed (`driveTongue()` has NO tongueOut input), so the measured ext/wiggle envelope would still enter kinematically, and Child B's measured residual after solve was −0.49..−1.22 mm (fails W8 acceptance ≥ −0.2 mm). Wiring it is a follow-up integration lane.

## Measures (216/216 frames)

- hookMagHead beat (f0–155): median 11.4 mm, max 13.4 mm. Retract (f156–215): median 2.1 mm, max 7.8 mm.
- corner drag beat: median 15.3 mm, max 24.1 mm. Retract: median −3.3 mm, min −16.8 mm (negative = corner relaxes past rest as the hand leaves — release overshoot, visible as the corner springing back).
- patchMax beat: median 6.4 mm, max 9.2 mm.
- tongueSdfMm: null on all 216 frames (SDF probes off in this harness run; collision state unmeasured — see gate).
- Segments: hook-beat 156 / retract 60.

## Own-eyes gate (dense frames, full motion arc)

Frames viewed: filmstrip (12 tiles, every 18f) + side-by-side stills f24/f78/f108/f126/f178/f185/f210 + smoke frames f0/f2/f65/f140/f142/f156/f158/f170/f201. Frame-set check: 216/216 Adri frames decode clean, no frozen runs, no truncated files. (Full extraction of the assembled video to /tmp hit the 512 MB tmpfs wall — not a video defect; the video is verified by ffprobe: 216 frames, 7.2 s, and by the 7 extracted stills + filmstrip.)

| Beat | Verdict |
|---|---|
| Face in frame, textures on | **PASS** — full face chin-to-crown in every frame; glam lashes/brows/glossy lips present throughout. |
| Finger hook | **PARTIAL** — right index hooked at the right corner through the beat, corner dragged 15–24 mm; left corner unpulled (no left hand — single-arm limit); fingertip presses ON the cheek at the corner rather than hooking INTO the mouth (f142). |
| Mouth pulls wide | **FAIL through the beat (f0–155)** — Adri's mouth is a slit with only the tongue tip showing while the source's is a huge gape with the tongue hanging out (f24/f108/f126/f142/f149). **PASS at the release only** (f156–158, jawOpen 0.60 drives a real wide gape). Root cause: jawOpen reads ~0.00–0.14 through the beat; the gape is finger-pull, not jaw drop, and ARKit-52 has no finger-pull lip-separation channel (stretch ~0.5, lip up/down ~0.08). No silent lip-drive was substituted (brief: ch straight through). Parent call: drive jawOpen/lip separation from measured mouth width (landmarks 61/291 read 776–836 px @f60–72 vs ~470–590 baseline). |
| Tongue out + wiggle on the same beats | **TIMING PASS / READ FAIL** — envelope matches the reel exactly (out f0–59, in f60–71, out f72–155, in f156+; tongue03 z +39–43 mm out, ~0 in; lateral wiggle x −24..+19 mm, tip visibly shifting side to side). But the tongue never HANGS OUT — it presses against the closed lips and only the tip shows (same gape cause). No gross clipping on any viewed frame (f142 tip between lips, f156–158 tongue lying in the open mouth); collision state unmeasured (tongueSdfMm null). |
| Eyes cross/roll | **PARTIAL** — blinks/squints read (f78 both eyes squeezed shut on both sides; f185 lids down). Eye-roll @f178 is confounded by the head tilt (eyes look up because the head tilts back, not a clean eye roll). Cross-eye @f0 does NOT read — Adri's eyes look forward at f2 while the source's are strongly crossed; the v3 eyeLook drivers rotate both eyes the same way (conjugate gaze), no vergence channel. Gaze direction otherwise follows (up @f178, forward @f108/f126). |
| Head | **FAIL after f162** — drive pitch steps −2.6° @f156 → −16.5° @f162 and stays −17..−22° to f215, rendering Adri's head tilted BACK ~19° (chin up, nostrils from below) for f162–215, while the source is upright (f162/f170/f201) or bows DOWN (f185). Both the eye-roll beat and the final-smile beat are corrupted by it. Not a sign flip (negating would give head-forward 19°, also wrong vs upright f201) — the pitch VALUE is a tracking artifact (matrix-fit step at the release; retarget head code has no pop repair). Left verbatim per brief. Parent fix: pop-repair/smooth head pitch like the channels, or re-derive. |
| Hands release | **PASS** — hands out of frame by f158, gone f170+ (release fix: wrist drop −5.0 IOD over f150–160 + finger fold to relaxed fist; the warped hook rest pose had parked the hand at the chin). |
| Motion continuity | **PASS** — no frozen frames, no jumps; measures curves smooth except the release. |

**Overall gate: DOES NOT PASS as a match of the performance.** The render is a faithful execution of the drive as given — the harness did exactly what the clip said — but two parent-data defects dominate the comparison: (1) the missing lip-separation / finger-pull gape channel, (2) the head-pitch artifact after f162. Both are parent/retarget fixes, not render-lane fixes. A re-render after those two fixes is the next step; nothing in the harness needs changing for it (clip.json swap only).

## Render-lane fixes made (mine, in my copy only)

1. **Tongue ext false zeros:** drive.json `ext` was 0 on lip-gap frames (measure_tongue.py zeroes ext when lip landmarks 13/14 are missing, even with tip_y 1829 + green 128k, e.g. f96). Recomputed ext from tongue.json tip_y vs interpolated lip line (tracked.json flm 13/14, W5-style gap fill), same mx normalisation (mx 1.768). Result: tongueOut ~0.9–0.99 f0–48, ~0 f60–71, ~0.9–0.95 f72–155, 0 @f156+; max 0.988 @f19. Matches the parent's verified description.
2. **Hand release:** wrist drop −5.0 IOD over f150–160 (smoothstep) + finger fold to relaxed fist (render-lane mapping choice; reel timing: hands lift off ~f149, gone ~f155).
3. **Face camera:** stock face cam (0,1.58,0.55) cropped the forehead; changed to (0,1.56,0.80) — full face in frame. Render-only change.
4. **Chromium headless-shell install:** Playwright CDN download failed 5x ("server closed connection" ~90%); route-switched to curl from storage.googleapis.com (Chrome-for-Testing host) — 114 MB, 100%, sha256 `a9da0288…`, installed at `~/.cache/ms-playwright/chromium_headless_shell-1243/`, version 153.0.8010.12. **Note for parent: the MEMORY.md note that the web glute-slap re-shoot is "BLOCKED (no working headless browser… playwright download failed)" is now stale — the browser is installed and working; that re-shoot is unblocked from the install side.**
5. **Assembly label fix:** ADRI label moved to top-right of the right panel (top-left collided with the harness's frame label); canvas padded 1685→1686 px for yuv420p (1 px black column at the right edge).

## Capture record

Chunked capture, 4× 60-frame chunks, fresh browser per chunk, multi-process, port 8917, face cam. All 4 chunks rc 0, no retries, ~10 min total (23:06–23:15 EST). 216/216 frames + video assembled by the capture script. /tmp hit 100% (512 MB tmpfs) during a frame check — freed the 115 MB chrome zip + strip files; /tmp at 52% after. The reel frames in /tmp/honeybebou-reel (~216 PNGs) are the bulk of the remaining /tmp usage.
