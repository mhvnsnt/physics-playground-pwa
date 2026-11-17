# HONEYBEBOW PROOF RE-RENDER (v2) — RENDER REPORT
Render lane (v2), 2026-11-17 ~18:25–18:50 EST. Delivered to parent (no PR, no owner presentation).
Re-render of the v1 proof after the parent's drive.json v2 fixes (composite jawOpen gape + head-pitch sustained-step repair).
V1 proof is preserved untouched as the rejected record (sha256 273103b8…).

## Artifacts (all in `~/workspace/_honeybebou-face-20261117/render/`)

| Artifact | Size | sha256 | Spec |
|---|---|---|---|
| `honeybebou-adri-side-by-side-v2-20261117.mp4` | 3,651,371 B | `2ad3fa6384650dba45b6c7f21311f57e267942d95977e195f5bae6ba71754d44` | 1686x720, 216f, 30 fps, 7.2 s, h264 crf 18 |
| `honeybebou-adri-face-v2-20261117.mp4` (Adri only) | 1,101,933 B | `b02259cdf402fde89c351e5f954d0883b06c56e0c4016f394ffd73d8bcc46aa0` | 1280x720, 216f, 30 fps, 7.2 s |
| `honeybebou-adri-filmstrip-v2-20261117.png` | 1,396,338 B | `b8133109039f860b34c6246caaf0e2f094f214c349522b9d8d4fd50e3e4298a0` | 12 tiles (every 18f), 2244x720 |
| `measures-face-v2.json` | 231,607 B | `da4fcfbf1ca7ed481a0514056cdccea57cc065ebb81d34a76b1f08cceb738101` | 216 frames, 0 missing |
| `hook-www/clip.json` (v2 drive) | — | `11d9c2bf196ac6d210a0efce5d795dcc31669967a767add9b268020deae952d2` | 216f |
| `hook-www/clip-v1.json` (preserved v1 clip) | — | `1c92e21a1a8dfa496db329f62486980e99869d184354a20661cba823778af7e7` | 216f |
| `frames-face-v2/f0000–f0215.png` | ~315–432 KB each | — | 216/216 valid, no frozen, no truncated |
| `gate-v2/sbs_001–sbs_018.png` | — | — | 18 side-by-side stills (every 12f) used for the gate |

Side-by-side layout (same as v1): left = reel frames 405x720 (letterboxed portrait, no stretch), right = Adri 1280x720; labels SOURCE (top-left) / ADRI (top-right of right panel); canvas 1686 px even width for yuv420p. Harness label kept: `HONEYBEBOW — Adri | hook-beat/retract | fNNN/216 | hookMag X mm`.

## What drove live vs baked/kinematic (unchanged from v1 except the drive)

- **LIVE:** FSMP cheek lattice (38 virtual bones, 122 patch verts), poke force ∝ lipCornerR corr (0.42–0.47 N through the beat); corner drive from clip corr on 3 corner bones; all 47 mapped ARKit-52 bone drivers (W5-cleaned, gains applied upstream in drive.json v2); jaw driver (jawRad 0.65) now fed the composite gape jawOpen (0.93 mean f0-60, 0.925 @f72, 0.933 @f142); eye lids/gaze; hand/arm (W6 pattern); head from repaired drive.json v2.
- **KINEMATIC / BAKED:** tongue = v3 kinematic TW push (tongueOut = measured ext, txTongueLateral = measured wiggle) — same as v1. **XPBD tongue is NOT live** (same reasons as v1: no bridge from Child B's ESM step to the classic-script harness, no live LBS seedPositions, patch mesh not wired, protrusion kinematic-seeded anyway, residual −0.49..−1.22 mm fails W8 ≥ −0.2 mm). Hands = arm/corr time-warped from the hook-test v3 clip (same gesture; NOT re-tracked from this reel). Head pitch = repaired drive.json v2 (no render-lane patching).
- **Harness change: NONE.** Clip.json swap only, exactly as the brief allowed. No edit to the harness copy's index.html (TOTAL 216, HOOK_BEAT [0,156], face cam z=0.80 all carried over from v1).

## Drive v2 verification (re-checked by me before capture)

- jawOpen means from drive.json v2: f0-60 0.930, f60-72 0.722, f108-143 0.853, f180-215 0.042; jawOpen_mp kept in each frame's ch; jawOpen @f72 0.925 (v1: 0.0424), @f142 0.933, @f180 0.007.
- Head pitch: f150-160 smooth 2.5→1.8 deg, f180-215 mean 0.56 deg (v1: −17..−22 deg).
- Clip v2 verified after build: jawOpen f0 1.00 / f72 0.925 / f142 0.933 / f180 0.007 == drive v2; tongueOut f0 0.99 / f142 0.91 / f156 0.00 (same tongue recompute as v1); head [pitch,yaw,roll] straight from repaired drive.

## Measures (216/216 frames)

- hookMagHead beat (f0–155): median 11.2 mm, max 12.7 mm. Retract (f156–215): median 2.4 mm, max 7.1 mm.
- corner drag beat: median 18.0 mm, max 27.7 mm. Retract: median −3.0 mm, min −16.8 mm (release overshoot, same as v1).
- patchMax beat: median 6.1 mm, max 8.8 mm.
- Tongue displacement (tongue03): out-component |y| ~35–52 mm through the beat, ~0 mm in retract; lateral wiggle x −24..+13 mm.
- tongueSdfMm: null on all 216 frames (SDF probes off in this harness run; collision state unmeasured — see gate).
- Segments: hook-beat 156 / retract 60.

## Own-eyes gate (dense frames, full motion arc)

Frames viewed: filmstrip v2 (12 tiles, every 18f) + side-by-side stills f0/f36/f60/f72/f120/f144/f168/f204 + Adri-only f0/f24/f65/f78/f108/f142/f178/f185/f201. Frame-set check: 216/216 Adri v2 frames >20 KB, 216/216 unique sha256 hashes (no identical consecutive frames — no frozen runs), hookMag no NaN, range 0.4–12.7 mm. No truncated files.

| Beat | Verdict |
|---|---|
| (a) Mouth gape f0–155 | **PASS (magnitude)** — Adri's mouth is wide open with the tongue hanging out through the whole beat (f0/f24/f36/f108/f142/f144 all read; v1's slit is gone). **Residual — gape SHAPE:** the source's gape is a finger-pull lateral stretch (wide horizontal slit, lips pulled sideways by both hands); Adri's is a jaw-drop vertical oval — wide, but less laterally stretched. At f60 (retract dip) Adri's mouth reads a touch wider than the source's (jawOpen 0.785 vs the source's dipped gape). |
| (b) Head pitch f156–215 | **PASS** — head upright at f168/f178/f185/f201/f204; the v1 ~19° back-tilt is gone. The f185 bow-down reads through the eyes (lids down, gaze down) rather than the head — acceptable. |
| (c) Tongue timing + read | **TIMING PASS / READ mostly PASS** — envelope matches exactly (out f0–59, in f60–71, out f72–155, in f156+; tongue y −35..−52 mm out, ~0 in; lateral wiggle x −24..+13 mm, tip visibly shifting side to side). The tongue HANGS OUT through the beat now (v1's read-fail is fixed). Residuals: tongue is Adri's pink/flesh — the source's is a long green prop/candy tongue (model texture, not a drive defect); protrusion varies with the wiggle — at f120 it reads just inside the lip while the source's hangs just past it; at f72 the tongue curls up inside the mouth as it re-emerges (reads as re-emerging, matches the beat). |
| (d) Eyes | **PARTIAL** — blinks/squints read (f78 both eyes squeezed nearly shut, f185 lids down). Eye-roll @f178 reads as a gaze-up, not a dramatic roll (partial). **Cross-eye @f0 does NOT read** — Adri's eyes look forward while the source's are strongly crossed; the v3 eyeLook drivers are conjugate gaze, no vergence channel (same as v1). Gaze direction otherwise follows (up @f178, forward @f108/f126). Note: the f72 eye-squeeze does not read on Adri at f72, but the blink lands at f78 — a ~6-frame offset, not a missing channel. |
| (e) Finger hook | **PARTIAL — no regression** — right index only, corner drag 15–28 mm, left corner unpulled (single-arm limit, same as v1); fingertip presses ON the cheek beside the corner rather than hooking INTO the mouth (f0/f24/f142). |
| (f) Tongue clipping | **No gross clipping on any viewed frame** (f0/f24/f36/f60/f65/f72/f108/f120/f142/f144 checked). Collision state unmeasured (tongueSdfMm null). |
| (g) Face in frame, textures on | **PASS** — full face chin-to-crown in every frame; glam lashes/brows/glossy lips present throughout. |
| Hands release | **PASS** — hands out of frame by f158, gone f168+ (same release fix as v1). |
| Motion continuity | **PASS** — no frozen frames (216/216 unique hashes), no jumps; measures curves smooth except the release. |
| Final smile f180–215 | **PASS with a note** — upright, eyes forward, smile reads; Adri's mouth stays slightly open showing teeth (jawOpen ~0.0–0.2) while the source's final pose is a closed-lip pink smile. Small. |

**Overall gate: PASS — both v1 FAIL defects are fixed and read on camera.** The remaining items are known harness/model residuals (cross-eye/no vergence channel, single-arm hook, pink vs green prop tongue, jaw-drop vs finger-pull gape shape, final mouth slightly open), none of which is a retarget defect or a re-render blocker. The parent gates finally.

## Render-lane notes (v2 run)

1. **Port:** 8927 (own). 8917 was free and 8997 (hook-test lane's) untouched. No capture/chromium process was running at start.
2. **Smoke first:** f140–146 captured before the full run (rc 0) — f142 already showed the wide gape + hanging tongue; full run proceeded on that evidence.
3. **Capture interrupted once, resumed:** chunk 2 (120–179) died silently at ~f163 when the exec service restarted (~23:41 UTC) — no error in its log, last line f150; the chunked driver was gone. No chrome/capture process left running; port 8927 free. Re-ran `capture_chunked_v2.sh` (designed resume: skips complete chunks, re-captures from f164 with pre-roll). Chunks 0–59 rc 0, 60–119 rc 0, 120–179 rc 0 (on resume), 180–215 rc 0. Total capture ~18 min including the restart. 216/216 frames + Adri video assembled by the capture script.
4. **/tmp wiped by the same restart:** /tmp/honeybebou-reel (reel mp4 + 216 extracted frames) was gone when assembly ran. Pulled the reel back from the repo release `honeybebou-face-20261117` (`gh release download`, asset reel.mp4) — sha256 e53b30083cc155f9ac802c5cca214695091a0e3e6adfd8ca85cbaf9212525e42 == the recorded source hash exactly — re-extracted 216 frames at 405x720, assembled, then deleted my /tmp copies. /tmp back to 1% (2.2 MB).
5. **No harness change, no shared-file edits.** Only render/ copies touched: `hook-www/clip.json` (rebuilt from drive v2), `capture_honey_v2.py` (port 8927), `capture_chunked_v2.sh` (face-v2 tag, v2 output names), `assemble_side_by_side_v2.py` (v2 output names, frames-face-v2). One real fix in the v2 scripts: HOOK_CAM must stay `face` — the harness only recognises the literal `face` cam mode (`face-v2` would have fallen through to the full cam); HOOK_TAG carries the v2 suffix for paths.
6. **V1 files untouched:** `honeybebou-adri-side-by-side-20261117.mp4`, `honeybebou-adri-face-20261117.mp4`, `honeybebou-adri-filmstrip-20261117.png`, `measures-face.json`, `frames-face/` all preserved as the rejected v1 record.

## Capture record

- Chunked capture, 4× 60-frame chunks, fresh browser per chunk, port 8927, face cam, multi-process (NO --single-process, NO 512 MB V8 cap). Smoke f140–146 + chunks 0–59, 60–119, 120–179 (resume), 180–215 — all rc 0, no retries needed beyond the service-restart resume.
- Adri video v2: honeybebou-adri-face-v2-20261117.mp4, 1,101,933 B, sha256 b02259cdf402fde89c351e5f954d0883b06c56e0c4016f394ffd73d8bcc46aa0, 1280x720, 216f, 30 fps, 7.2 s.
- measures-face-v2.json: 231,607 B, sha256 da4fcfbf1ca7ed481a0514056cdccea57cc065ebb81d34a76b1f08cceb738101, 216/216 frames, 0 missing.
- Side-by-side v2 assembled 23:47 UTC: honeybebou-adri-side-by-side-v2-20261117.mp4, 3,651,371 B, sha256 2ad3fa6384650dba45b6c7f21311f57e267942d95977e195f5bae6ba71754d44, 1686x720, 216f, 30 fps, 7.2 s.
- Filmstrip v2: honeybebou-adri-filmstrip-v2-20261117.png, 1,396,338 B, sha256 b8133109039f860b34c6246caaf0e2f094f214c349522b9d8d4fd50e3e4298a0.
