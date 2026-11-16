# Source measurements v2 — jaw angle + tongue protrusion (Katyana reel)

Measured from the actual source video (`~/workspace/_adri-performance-20261108/src/reel.mp4`,
576×1024, 30 fps, 391 frames) and `tracked_v2.json` (MediaPipe Face Landmarker, 478 landmarks).
Full per-frame series (391 frames) in `source_jaw_tongue.json` (`frames[]`:
`jaw_angle_deg`, `mouth_h_iod`, `tongue_extent_iod`, `tongue_specroi_extent_iod` per frame).
Beat ranges confirmed from `source_measurements.json`: cup 0–68 (0–2.3 s), away 69–143
(2.3–4.8 s), hook 144–185 (4.8–6.2 s), pull 186–359 (6.2–12.0 s), return 360–377, cup2 378–390.

## Deliverable 1 — jaw opening angle (degrees)

Method: per frame, pivot = midpoint of landmarks 234/454 (face-oval sides at ear level, image px);
angle at the pivot between pivot→landmark 13 (upper-lip centre) and pivot→landmark 152 (chin bottom).
**This is an absolute projected angle, not a delta** — a closed mouth reads ~9–17°, so opening is the
rise above the closed baseline (away-beat median 8.8°).

| beat | frames | jaw median | jaw max | mouth_h median (IOD) | mouth_h max (IOD) |
|---|---|---|---|---|---|
| cup | 0–68 | 17.1° | 20.3° | 0.043 | 0.066 |
| away | 69–143 | 8.8° | 12.9° | 0.018 | 0.070 |
| hook | 144–185 | 17.1° | 30.3° | 0.395 | 0.515 |
| pull | 186–359 | **41.5°** | **44.5°** (f271, t 9.03 s) | **0.731** | 0.833 |
| return | 360–377 | 12.6° | 21.0° | 0.009 | 0.023 |
| cup2 | 378–390 | 11.5° | 12.3° | 0.007 | 0.012 |

Cross-check: mouth height here is the existing `source_measurements.json` series (IOD = distance
33↔263); pull median **0.731 IOD** reproduces the existing table exactly. An independently recomputed
inner-lip height (13↔14 / IOD) correlates r = 0.999 with it (pull median 0.565 — different landmark
pair, same shape).

Key frames:
- **t ≈ 1.0 s, chin-on-hand (frame 30): jaw 17.3°**, mouth_h 0.052 IOD, tongue 0.
- **Pull-beat max mouth height (frame 324, t 10.8 s, mouth_h 0.833 IOD): jaw 42.1°**, tongue 0.555 IOD.
- **Tongue-hold window (frames 236–349, t 7.87–11.67 s): jaw median 41.5°, max 44.5°**, mouth_h median 0.736 IOD.

Method limits (2D projection of a 3D rotation):
1. Head yaw to profile collapses the projected geometry: away-beat frames ~119–143 and pull-end
   frames 353–354 read 0–5° even though the jaw has not closed that far. Those frames are projection
   artefacts; per-beat medians are robust to them, single-frame values there are not usable.
2. Head pitch toward/away from camera scales the projected angle (cup reads 17° partly because the
   head is tilted up on the hand — the cup median is a pose reading, not jaw opening).
3. Landmark jitter ≈ ±2° frame to frame. Use medians, not single frames.

## Deliverable 2 — tongue protrusion (vertical extent, IOD)

Method: colour segmentation of the actual pixels — **not** derived from mouth opening.
Colours were sampled first (frame PNGs inspected visually): tongue RGB ≈ (105–125, 51–77, 53–75)
vs cheek skin ≈ (150–166, 94–110, 82–94) — tongue is darker and redder (higher normalized red).
Mask (HSV from BGR): S ≥ 100, 60 ≤ V ≤ 145, R/(R+G+B) ≥ 0.455, R−G ≥ 38, hue ≤ 6 or ≥ 170;
3×3 opening + 5×5 closing. Dark mouth interior (V ≈ 28) and hair (R−G ≈ 21) fail the thresholds;
skin fails on normalized red / value; lips share tongue colour and are separated spatially
(connected-component selection, below).

Search region per frame: x = mouth corners (61↔291) widened 60% each side, y = landmark 13 − 12 px
down to chin (152) + 0.35·IOD. **The originally specified strip (corners +10%, 17→152) truncates the
tongue** — the tip exits it laterally in early pull and below the chin in the hold — so the strip-clipped
series is reported alongside as `tongue_specroi_extent_iod` (hold median only 0.35 vs 0.47 full).
Component selection: largest connected component passing within 30 px of the mouth centre (mid 13–14),
with ≥ 200 classified px below landmark 17 and below-17 row width ≥ 12 px.
Extent = (lowest component row with ≥ 6 px − landmark-17 row) / IOD for that frame.

**Disclosed veto:** if inner mouth height (13↔14) < 0.10 IOD, the frame is forced to 0 — a tongue
cannot exit a closed mouth. It fires on all cup/away/return/cup2 frames, 6 hook frames, and pull
frames 357–359. Without it, colour+component alone gives cup median 0.403 (**fail**): in the
chin-on-hand cup beat the shadowed hand/finger streak under the chin is tongue-coloured and connects
to the lip component (visible in the cup overlay — green raw mask covers lips + hand streak; no
component is accepted in the final series). The veto only accepts/rejects components; every non-zero
extent value is pixel-measured.

Results:
- **Pull beat: median 0.419 IOD, max 0.560 IOD (frame 323, t 10.77 s).**
- **Tongue-hold window (236–349): median 0.471 IOD**, mean 0.450, max 0.560. 102 of 174 pull frames ≥ 0.35.
- Cup / away / return / cup2: median and max **0.000**. Hook: max 0.061 (lip edge at cheek-pull start).

Sanity gates:
1. **Extent ≈ 0 during cup — PASS, with the veto** (raw colour-only stage fails cup at 0.403 median;
   evidence in the cup overlay and the JSON `sanity_gates` block).
2. **Rises at tongue onset — PASS for the vertical metric, with a documented lag.** Sustained rise:
   0.098 @ f210 → 0.208 @ f220 → ≥ 0.30 @ f230 → plateau ≥ 0.35 from f236. But the tongue's true
   protrusion onset is earlier (~f190–200) and **lateral** (out to her left, roughly horizontal):
   at f200 vertical extent is 0.000 while the tongue is visibly fully out sideways (hand-read lateral
   reach ≈ 0.37 IOD beyond the mouth corner). A vertical-extent series cannot see the lateral phase —
   budget ~20–40 frames of onset lag if this drives the tongue rig, or add a lateral channel.
3. **Sustained plateau during the hold — PASS.** Median 0.471 IOD over 236–349, with two brief dips
   (~f270–274, ~f285–291, tongue wobble / partial retraction) kept in the series, and retraction to
   0.115 by f350 and 0 by f355.
4. **Overlay inspection — PASS.** Saved in this folder and visually inspected:
   `tongue_overlay_cup_f030.png` (no component accepted; raw-mask false positives on lips/hand shown
   in green), `tongue_overlay_onset_f220.png` (selected component = lower lip + tongue out to the
   lateral tip, magenta), `tongue_overlay_hold_f300.png` (selected component = tongue body down to
   the tip below the chin, magenta; spec strip in yellow visibly clips the tip).

Hand-read cross-checks (from the frame PNGs, ±10 px — classifier agrees within ~0.02 IOD):
f300 tip row ~730 → 0.45 IOD (classifier 0.456); f324 tip row ~742 → 0.54 (classifier 0.555);
f220 tip row ~652 → 0.17 (classifier 0.208).

Precision: tip row ±6 px ≈ ±0.03 IOD. The pale sheen strip on the tongue's right edge in the hold
falls below the saturation threshold, so classified *area* under-counts the tongue, but the classified
main body reaches the tip row, so *extent* is not biased low.
