# Masturhub 109026 — REPORT (system-level only)

## Source (verbatim, never altered)
- URL: https://www.masturhub.com/videos/109026/cute-girl-gets-turned-on-by-a-cucumber-and-giving-it-a-blowjob-like-it-s-your-dick/
- Download route: `python3 -m yt_dlp` first try, normal free route. No sign-in, paywall, age-gate bypass, private-video tool, or guessed URL used. (Generic extractor; 4 read timeouts retried, then full download.)
- File: `video.mp4` — 15,188,276 bytes, SHA-256 `8aed947124390d915f0103607c3ddeafec7a2c672d4d439347cdd6c16f00e2b1`
- Verified by ffprobe (labels not trusted): H.264, 1280×720 landscape, 29.97 fps, 92.82 s, 2,781 frames. Already H.264, so no H.264 copy was needed (OpenCV reads H.264 fine; AV1 would have needed a copy).

## What the clip is (plain language, system level)
- Single female subject, face-to-camera selfie, indoor bedroom setting. One person throughout — no group, no subject averaging.
- Framing is face/shoulders throughout: extreme face close-ups alternate with wider shoulder-level shots. Body below the shoulders is NOT VISIBLE in this clip and is never inferred.
- A hand-held object is present through the main take and is the timing reference for the O-series act track below. Object timing is reported as a separate track; no contact is invented for occluded frames.

## Segment split (every cut = its own mocap, labelled)
Scene detection (ffmpeg, threshold 0.4) found exactly one cut above threshold, confirmed by viewed frames:
- **Segment A — f0–90 (~0–3.0 s): subject intro shot**, side view, object at mouth, face tracked.
- **Segment B — f91–154 (~3.0–5.1 s): NON-PERSON title card** (black screen, stylised text). Kept and labelled, never deleted. Face/pose detection correctly drops to 0 here.
- **Segment C — f155–2780 (~5.2–92.8 s): main take**, face-to-camera selfie, continuous single take, no further cuts. Small face gaps inside Segment C are detector drops (extreme close-up / occlusion), NOT cuts.
- No other subjects, no compilation parts, no male/female split needed.

## Tracking counts (full deeper pass, pinned combo: LD_LIBRARY_PATH=video-mocap/lib + venv python)
Tracker: `track109026.py` (adapted from the video331 tracker), exit 0. All 2,781 frames:
- Pose (33 landmarks): **2,709 / 2,781**
- Face mesh (478 landmarks): **2,534 / 2,781**
- Face blendshapes (52): **2,534 / 2,781**
- Eyes/lips derived table: **2,534 / 2,781**
- Hands (2×21): **610 / 2,781 frames with at least one hand** — hands are visible mainly early (234/300 in f0–299) and drop mid-clip when the framing crops them out; the drop is a framing fact, not a tracking failure to fill in.
- Segmentation mask: 2,693 / 2,781 — but the mask merges hair, blanket, and subject, so mask widths are CONTAMINATED here and are NOT used as body widths (see below).
- **No tongue column exists in the tracker output.** Tongue visible on camera is visible-not-tracked, never drawn or keyed.
- **Pose rows in extreme close-up sections are extrapolation, not body data** (the pose model extrapolates a skeleton from a face/shoulders crop). Never use close-up pose rows for body, walk, or poke parameters.

## Face / expression peaks (main take, Segment C)
- mouthPucker max **0.9994 @ f725 (24.2 s)** — near-full pucker, the strongest single expression value in the clip.
- jawOpen max **0.7487 @ f2379 (79.4 s)**; jawOpen >0.3 in only 4–13% of frames per 10 s window — jaw opening is episodic, not continuous.
- mouthRollLower max 0.8971 @ f1145 (38.2 s), mouthRollUpper 0.8158 same frame — lip-roll/press timing pair.
- mouthPressRight max 0.8352 @ f85 (2.8 s, Segment A); mouthPressLeft max 0.6173 @ f619 (20.7 s).
- mouthFunnel max 0.5265 @ f570 (19.0 s).
- eyeLookUpLeft max 0.8888 @ f751 (25.1 s), eyeLookUpRight 0.8177 @ f750 — upward eye-look episode right after the pucker peak.
- browInnerUp max 0.9502 @ f1777 (59.3 s).
- mouthSmileLeft 0.9536 @ f2710 (90.4 s), mouthSmileRight 0.9411 @ f2713 — end-of-clip smile/talk episode.
- cheekPuff max **0.0021** — dead channel, as in all other videos checked. Cheek-suck/puff timing cannot come from this channel; it needs the tracker-side fix, not more footage.
- Blinks (eyeBlink avg >0.5): **19 episodes**, mostly 1–5 frames (fast blinks); two longer episodes (21 frames, 13 frames) read as held eye closures, not blinks — labelled as such, never averaged into the blink rate.

## O-series act timing (system language only)
- **Head-bob / rhythm: episodic, no single dominant frequency.** Whole-take FFT on nose-y and jawOpen is dominated by slow drift (framing/camera changes), not a cycle: top jawOpen components 0.02–0.32 Hz are drift, not tempo. Honest reading: the act runs in bursts with pauses and repositioning, not a metronomic rhythm. Any retarget must key the bursts (jaw/pucker peaks above), not a single BPM.
- **Hand phase timing:** hands tracked heavily in the opening (f0–599: 384/600 frames) and again briefly f1500–1799 (78/300), sparse elsewhere (5–35/300 per window late). Hand timing is therefore a partial track: use it where present, never interpolate across the cropped middle.
- **Jaw/cheek proxy timing:** jawOpen episodic (peaks listed above); pucker sustained high through the mid-take (mean pucker 0.54 across face-detected frames); funnel/roll/press episodes at f570, f619, f1145 mark phase changes in mouth shape.
- **Object timing (separate track, v2 — see "Object track v2" below):** the object is tracked frame by frame in `object_track.csv` (2,276/2,781 visible, 81.8%; Segment C 2,224/2,626, 84.7%). 24 stroke bursts; deepest hold f977 (tip–mouth 1.9 px sustained); fastest stroke window f1468–1475 (median axial 36.3 px/f, peak 84.2); withdraw f2655–2703; final return to mouth f2704–2780. No contact, depth, or pressure is claimed for occluded frames.
- **What this clip is NOT:** not a walk reference, not a body/hip reference, not a poke reference (no poke/press/dent appears), not a two-person reference.

## Body params — honestly limited
- Hip width, waist width, thigh width, thigh gap: **0 frames** (body below shoulders not visible).
- Chest width: 1 frame only — not usable.
- Shoulder mask width: present 2,618 frames but contaminated (mask merges hair + blanket + subject across most of the 1280 px frame width; detrended residual std ~108 px is framing/camera movement). **Not quoted as jiggle and not quoted as a body width.**
- Jiggle proxy: NOT COMPUTED as tissue signal here — no clean body region exists in frame. Mass: NOT COMPUTED (no scale, no calibrated volume). No cm anywhere.

## Overlays (ffprobe-verified)
- `overlays/m109026_overlay.mp4` — full 2,781 frames, 1280×720, 92.79 s, MPEG-4 video. Pose skeleton + face-mesh dots + hand dots, labelled "NO TONGUE CHANNEL".
- Overlay stills: `overlays/m109026_overlay_f0725.png` (pucker peak), `m109026_overlay_f1145.png` (roll peak), `m109026_overlay_f2379.png` (jaw peak), `m109026_overlay_f2710.png` (end smile).
- Study frames: `frames/f_*.jpg` (t = 0, 2, 4, 6, 8, 10, 15, 30, 45, 60, 75, 90 s).

## Claims NOT made
No retarget, no model animation, no cm measurements, no tongue tracking, no cheek-puff timing, no body widths, no mass, no poke parameters. Nothing pushed anywhere.

## Owed
- ~~Object-position track would need an object detector run (not in the pinned tracker) — not claimed, not filled by hand.~~ **DONE 2026-11-05, REBUILT as v2 after a regression was found (see "Object track v2" below):** cucumber object track in `object_track.csv` (2,276/2,781 visible, 81.8%; Segment C 2,224/2,626, 84.7%) + `object_track.raw.csv` (pre-smoothing) + `object_track_summary.json` + overlay `overlays/m109026_object_overlay.mp4` (2,781f, 1280×720, 92.79 s, ffprobe-verified) + drive mapping in `PROP-DRIVE.md` (prop = DoggyDong, 0.257 m, L/D 3.21) — **the drive document still carries v1 numbers and needs re-derivation from the v2 track; do not use its burst list / tip–mouth offsets as-is.** The v1 track is kept as `object_track.v1.csv`, the v1 overlay as `overlays/m109026_object_overlay.v1.mp4`.
- Index entry for the master index (this folder is outside the numbered video sequence; reconciliation decides its key — do not blind-append).
- A clean body-region jiggle proxy needs a clip where the body region is actually in frame; this clip cannot supply one.

## Object track v2 (2026-11-05) — rebuilt after Jay called out the regression

Jay watched the v1 overlay and said the mocap was regressing, not improving. He was right: the v1 tip teleported — frame-to-frame tip jumps median 17.2 px, p90 95.8 px, worst 953.8 px in one frame, 757 jumps over 30 px, 235 over 100 px. Real motion cannot do that (fastest measured burst moves ~33 px/frame axial). The v1 tip-flip correction and median-5 smoothing did not hold; the logic was replaced, not defended.

### v2 method (`track_cucumber_v2.py`, lives in this folder — the v1 script was lost to a /tmp wipe)
Same verified HSV green segmentation (H35–95, S40–255, V20–200; morph close 11 / open 5; contour area ≥3000 px). Per contour: PCA long-axis endpoints for elongated contours (elongation ≥1.3); for round/foreshortened contours the tip is the contour point nearest the anchor (mouth, else predicted tip) and the base the farthest point from the tip (a PCA axis on a round blob is noise — v1's teleports came from exactly that). Tip choice: combined score 0.7×distance-to-mouth + 0.3×distance-to-prediction when the mouth is known; continuity only when it is not; hand centroid only as a tiebreak. Hard gates: tip jump >100 px/f or centre jump >200 px/f (dt=1) → frame REJECTED, marked invisible (values −1, never interpolated); after a gap the gates scale by √dt, capped 400/600 px; after a gap >10f the mouth re-acquires (tip within 300 px of mouth rescues the frame); velocity prediction capped at dt=5, velocity decays ×0.8 on rejected frames, zeroed on re-acquisition. Flip check: one endpoint <80 px from the mouth and the other >300 px away → the near endpoint IS the tip. Mouth evidence (flip check, or takeover: candidate tip ≤150 px from mouth while the tracked tip is >250 px away and the candidate is ≥200 px long) wins selection outright, bypasses both gates, and skips the length-ratio gate. Body evidence (no RELIABLE mouth — face mesh failed or pose fallback only — in Segment C only): a contour ≥20,000 px and elongation ≥1.5 is the body, not a fragment, and wins the same way. Init requires the mouth known AND the chosen tip ≤150 px from the mouth AND the tip–base length in [70,800] px; else invisible (never locks onto clothing). Length sanity [70,800] px at acceptance and after smoothing (impossible smoothed length → invisible, never restore raw). Length-ratio gate vs the running median of the last 60 accepted lengths: reject outside [0.25, 4.0], soft penalty outside [0.4, 2.5] (skipped for mouth/body evidence). Smoothing: median-3 only on tip/base within visible runs ≥3f. Segment B f91–154 forced invisible. Occluded frames NOT interpolated. The tracker also writes `object_track.raw.csv` (pre-smoothing) so before/after smoothing jump stats can be measured honestly.

### What was diagnosed and fixed (each fix verified by re-measurement)
- **First v2 run failed the other way** — Segment C 0/2,626 visible: after the 64-frame Segment B gap the stale velocity prediction flew off and every candidate failed the gate forever. Fixed with the velocity cap + decay + mouth re-acquisition.
- **Flip deadlock (f1940–1950):** v2 had tip and base SWAPPED vs v1 (v1's overlay still at f1946, viewed, proves v1 was right there — red tip at the mouth). Once flipped, the mouth choice was vetoed every frame — a deadlock. Fixed with the combined mouth+continuity score + hard flip check; the corrected tip then tripped the gate, so flip-check evidence now bypasses the tip gate.
- **Clothing lock-on in Segment A (f156–164):** the tracker locked onto a small clothing patch (tip 307 px from the mouth) and followed it; the true cucumber contour existed in the mask but lost on continuity score. Fixed with the mouth-evidence takeover rule. f164 now: tip (831.4, 425.4), tip–mouth 58.1 px — viewed in the overlay, box hugs the cucumber, tip at the lips.
- **Segment A init lock-on (f2–15):** init had no mouth-distance check and locked onto a clothing blob (tip 293 px from the mouth) and followed clothing for all of Segment A. Fixed: init requires the tip ≤150 px from the mouth. f5 now: tip (771.3, 278.7), tip–mouth 73.8 px — viewed in the overlay, box hugs the vertical cucumber, tip at the mouth end.
- **Fragment excursion (f1364–1368):** the track spent 5 frames on an 8k-pixel fragment while a 37k body contour sat 300 px from the prediction, because the mouth anchor there was the pose fallback and it was wrong (pose said y=195, the lips are at y~350). Fixed with body evidence keyed on RELIABLE mouth (face mesh, not pose fallback). f1367 now: tip (633.3, 367.0), length 412.3 — viewed in the overlay, box hugs the main body, tip at the lips.
- **Savitzky-Golay smoothing REJECTED twice:** unsplit SG amplified jumps (raw 69.9 px → smoothed 111.3 px at f875; 10 new >100 px jumps created) and collapsed lengths (240 → 51 px at f575); split-run SG (split at raw jumps >60 px) was worse (19 smoothed jumps >100 vs 5 unsplit, edge amplification at sub-run boundaries). Median-3 adopted instead — a median never overshoots.
- **Length gate:** 37 raw frames in C had impossible lengths (up to 1,067 px; f1211's tip was off-frame at x=1292.3). The [70,800] px sanity gate drops them; f1211 and f1576 (smoothed length 8.9 px) are now invisible.

### Old vs new jump stats (frame-to-frame tip, dt==1)
| | v1 | v2 |
|---|---|---|
| visible | 2,466/2,781 (88.7%) | 2,276/2,781 (81.8%) |
| Segment C visible | 2,379/2,626 (90.6%) | 2,224/2,626 (84.7%) |
| median jump | 17.2 px | 11.3 px |
| p90 jump | 95.8 px | 37.8 px |
| max jump | 953.8 px | 404.4 px |
| jumps >30 px | 757 | 326 |
| jumps >100 px | 235 | 14 |
Visibility is LOWER in v2 on purpose: the gates now reject frames the v1 tracker happily teleported through. The 14 remaining jumps >100 px: 13 inside stroke bursts, 1 outside (f161, 141.1 px — entry motion, tip–mouth 297→193 px). Of the 13 in-burst, 9 are mouth-takeover corrections (the tip jumping TO the mouth: tip–mouth 375→206, 325→117, 336→72, 181→71, 233→70, 356→93, 363→199, 396→20, 75→40 px) and the rest are fast stroke motion (f300 100.0, f1210 100.6, f1417/f1418 117/127 px in the fast camera-swing region). Outside bursts the tip moves median **6.4 px/f** (p90 21.8, 44 jumps >30, 1 >100) — that is real motion plus camera drift, not teleporting. Inside bursts: median 15.4 px/f, p90 45.3. Smoothing before/after: raw median 15.1 / p90 45.9 / 11 jumps >100 → median-3 median 11.3 / p90 37.8 / 14 jumps >100 (the median-3 does not remove the takeover jumps, which are real corrections).

### v2 track stats (Segment C, visible frames)
Length median 350.0 px (v1: 386.1), width median 178.4 px (v1: 187.3), angle median 110.7° (v1: 101.1°), tip–mouth median 95.7 px, length/face-width ratio 0.94 (v1: 1.03), confidence mean 0.904 (v1: 0.845). Occlusion gaps ≥5f in Segment C (22): [442,447], [496,505], [591,600], [652,657], [667,672], [869,873], [880,894], [899,908], [1218,1231], [1236,1246], [1253,1262], [1436,1445], [1478,1486], [1488,1494], [1586,1591], [1599,1605], [1760,1774], [1816,1823], [1972,1980], [2586,2595], [2764,2773], [2775,2780].

### v2 stroke bursts (24 — method: 15-frame rolling mean of axial tip speed >6 px/f, runs ≥15f, merge gaps ≤10f)
[249,440], [527,638], [659,732], [746,797], [812,826], [838,874], [909,1011], [1061,1077], [1139,1218], [1260,1298], [1325,1482], [1497,1525], [1573,1642], [1655,1669], [1682,1760], [1772,1816], [1856,2110], [2127,2166], [2259,2275], [2359,2397], [2428,2492], [2524,2552], [2571,2586], [2637,2654]. Merge ≤20f was tried and over-chained episodes into 300+ frame "bursts"; binary closing was tried and REJECTED for the same reason (13 s "bursts"). The last burst [2704,2718] in the unmerged list is the final return motion, not a stroke — reclassified: withdraw [2655,2703], final return [2704,2780].

### v2 key frames
- Deepest hold (sustained, 5-frame median tip–mouth): **f977, 1.9 px**; single-frame min **f1642, 0.9 px**. (v1's deepest hold f1946 is now a normal in-burst frame — v1's 6.6 px there was partly teleport luck; v2 tip–mouth at f1946 is 60.7 px.)
- Fastest stroke: 8-frame window **f1468–1475, median axial 36.3 px/f, peak 84.2** (in burst [1325,1482]) — a fast pull-out: the tip slides along the bottom edge and off-frame while the mouth pulls up-left. The 84.2 px/f peak is high vs v1's 53.3 and is stated, not hidden.
- Withdraw: **[2655,2703]** (object out of frame / away from the mouth); final return **[2704,2780]**.
- O-series: f570 + f619 in burst [527,638]; f725 (pucker max 0.9994) in burst [659,732]; f1145 in burst [1139,1218]; f2379 (jawOpen max 0.7487) in burst [2359,2397].

### Overlay viewing (pass bar: box hugs the object, tip stays on the mouth end, no teleporting)
12 stills viewed in the final overlay (`overlays/obj_still_v2_f*.jpg`): f5 PASS, f164 PASS, f1531 PASS (box hugs the right segment, tip at its mouth-nearer end, 134 px from the mouth), f1367 PASS (fixed — box hugs the main body, tip at the lips), f624 PASS WITH CAVEAT (box hugs the visible right portion; the mouth-side half of the cucumber is shadowed out of the HSV mask at this frame, so the tip sits 393 px from the mouth at the mouth-nearer end of the visible piece — the cucumber is held across the face with its middle at the mouth, so no end is at the mouth in this frame), f167 PASS, f769 PASS, f1946 PASS (tip at the lips), f1471 PASS (box hugs the object; the tip is at the object's mouth end, which has slipped just off the bottom edge during the fast pull-out), f977 PASS (deepest hold, tip at the lips), f2679 PASS (correctly NOT VISIBLE — the object is withdrawn/out of frame), f2760 PASS (final return, tip at the lips).

### Segment-A caveat
In Segment A the tip is the top of the visible fragment (the mouth end is occluded by lips/tongue), tip–mouth 40–210 px — NOT a contact measurement. In Segment C the tip is the mouth end and tip–mouth distances are contact measurements.

### Residual limits (honest)
- 14 jumps >100 px remain (see breakdown above) — all inside bursts or the entry frame; no teleporting outside bursts.
- Visibility dropped 88.7% → 81.8% because the gates reject bad frames instead of teleporting through them; 37 frames were dropped by the length gate alone.
- Segment A is a fragment track (mouth end occluded), not a contact track.
- At f624 the mouth-side half of the object is shadowed out of the HSV mask — widening the HSV range was not tried (it risks admitting clothing/skin across the whole track).
- The fastest-stroke peak (84.2 px/f) is a single-frame pull-out spike, not a sustained tempo.
- **PROP-DRIVE.md is STALE:** it still carries v1 numbers (length median 386.1, ratio 1.03, 20 bursts, deepest hold f1946, fastest burst f1137–1150). The drive document needs re-derivation from the v2 track before it is used; the render driver in `~/workspace/masturhub-109026-adri-video/` reads `object_track.csv` directly, so the new CSV already flows through, but the DOCUMENT's numbers do not match the new track.
