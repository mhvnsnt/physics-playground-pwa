# Bio-Response Measurements — from OUR OWN tracked videos only

Date: 2026-11-05. Measurement leg of the bio-response job (parallel agent covers
published physiology). All numbers below are recomputed from CSVs on disk in
`~/workspace/video-mocap/` in this pass, except where a line says "batch-1 log"
or "summary file" — those are cited, not re-derived. No commercial game
file/code/model was used or copied. Nothing not visible was filled in.

## The meter (applies to every number in this file)

- **Units:** normalised 0–1 frame units, or pixels where stated. NEVER cm, NEVER
  litres/kg, NEVER 3D depth. Oscillation = **proxy only** (visible-silhouette
  centroid/width motion), never tissue displacement.
- **Detrend:** 15-frame rolling-median; amplitude = SD of the residual.
- **FFT:** dominant frequency 0.5–12 Hz on the detrended series, only on runs of
  ≥30 consecutive detected/visible frames; runs split at every gap. Min run
  length 30 frames. Sampling: 30.3 fps for videos 124/130/397–401/407–409/
  428–432; 120 fps for video 155; 12.5 fps for 434/435/437/443/445 and
  14.93 fps for 433/436/439–442/444 (downsampled segments — Nyquist 6.25 /
  7.5 Hz, coarse frequency resolution, stated per video).
- **Teleport threshold:** hip-centre jump > 0.05 normalised units in one frame.
  Median jump, max jump, count and % over threshold are reported per video.
  A track with >10% of frames over threshold, or a median jump near the
  threshold, is REJECTED for tremor use — its FFT numbers are not quoted as
  motion. Out-of-range hip values (|hip| > 1, subject partly out of frame)
  are counted separately; hip-centre FFTs on those videos are flagged.
- **Windows:** 5 s non-overlapping windows; window amplitude = residual SD
  inside the window. Windows with <60% detected frames are marked
  insufficient, never filled.
- **Validation skill:** `~/workspace/custom-skills/mocap_motion_validation/SKILL.md`
  (tracker jumps measured first, T-pose arm-angle check where relevant,
  pose/face/hands coverage separately, first-second lock-on awareness).
- **Face:** jawOpen is a 0–1 blendshape score, not an angle. **Arousal proxy:**
  hip/mons/breast oscillation amplitude over time is labelled PROXY in §4 —
  it is movement amplitude, never a direct arousal measurement.
- **Aperture states (428/429/431/432):** hand-keyed 0/1/2 (0 = out of frame /
  not in free display, 1 = partial, 2 = wide hold) from `vNNN_aperture.csv`,
  sampled every 15 s plus peak frames. Hand-keyed timing, never a body
  measurement.

## Coverage warning (read first)

**Only 3 of the stimulation candidates have body-region channels**
(`vNNN_body_regions.csv` — breast/buttock/hip/mons centroids): videos 124,
130, 155, from batch 1 (top-100). Videos 397–401, 407–409, 428–432, 433–445
have NO body-region CSVs — their tremor numbers here come from pose
hip-centre (`vpose.csv` hip_cx/hip_cy) and mask widths (`vbody_params.csv`),
which are coarser proxies. No breast/mons tremor can be claimed for any
stimulation video until the body-region backfill (batch 2) runs on them.

---

## §1 — Per-video table: measured vs not-measurable

"Measured" = a stimulation segment exists AND the channel that would carry
it is actually visible and the track passes the teleport check. Everything
else is NOT-MEASURABLE with the reason — never claimed.

| Video | Lane / content (from catalog + frame check) | Stimulation segment? | Verdict | Reason / what the channels actually carry |
|---|---|---|---|---|
| 397 | Oral (Acts-25 lane 2), kneeling, 75 s window | Yes — oral act, continuous | **MEASURED (rhythm)** | Pose 2252/2252, face 1876/2252, hands 2252/2252 (2-hand 2196). Hip_cy 1.25 Hz amp 0.0159 whole-clip single run. jawOpen max 0.775 @f1607. Teleports 3.2% — usable. No body-region CSVs. |
| 398 | Oral lane O-2 | — | **NOT-MEASURABLE — no file** | No dir / no track. Absent from MASTER-INDEX. Download failed; never tracked. |
| 399 | Oral (Acts-25 lane 2), face blurred in source | Yes — oral act | **MEASURED (rhythm, body only)** | Pose 2092/2101, hands 2101/2101, face 1/2101 (blurred in source, not a tracker failure). Hip_cy 1.41 Hz amp 0.0119 (run f443–2100); hip_cx 2.12 Hz amp 0.0081. Teleports 0.24% — clean. Face layer: none exists. |
| 400 | Oral (Acts-25 lane 2), face occluded in source | Yes — oral act | **MEASURED (rhythm, weak)** | Pose 2037/2101, hands 1872/2101 (1-hand 1871), face CSV has only frame/t/detected — no blendshape columns at all (face 0/2100, occluded in source). Hip runs fragmented (9 runs); hip_cy 1.95 Hz amp 0.0236 (f0–249) down to 0.0014–0.006 later; window spikes 0.113 @f1216, 0.082 @f1520 are posture-shift spikes, not steady rhythm. Teleports 2.71%. |
| 401 | Oral (Acts-25 lane 2), kneeling POV, 45 s | Yes — oral act | **MEASURED (rhythm + face)** | Pose 1334/1351, face 742/1351, hands 1092/1351. Hip_cy 1.74 Hz amp 0.0225 single run f44–1350. jawOpen max 0.852 @f1220. Teleports 2.48% — usable. |
| 407 | Gaping excerpt (60 s, 127.4–187.4 s of 637 s) | Claimed gaping; hand-led rear track | **NOT-MEASURABLE for tremor; aperture timing only** | Pose 1145/1799, face 1/1799, hands 1291/1799 (1-hand 1283). Hip track REJECTED: median jump 0.0491, max 0.5809, 49.2% of frames >0.05 threshold, hip out-of-range 1118/1799 frames. jawOpen "max 0.873" is from 1 detected face frame — meaningless. No body-region CSVs. 407 and 433 are the SAME video, byte-identical (see 433). |
| 408 | Squirting excerpt (60 s, 125–185 s of 625 s) | Claimed squirting; see §3 | **NOT-MEASURABLE as a fluid episode; body rhythm measured, see §3** | Pose 1472/1711, face 5/1711, hands 995/1711. Hip_cy fragmented runs; window amp rises f912–1519 (see §4 negative control). The tracked excerpt is a domestic setup scene, not the act — no fluid marker anywhere in it (§3). |
| 409 | Watersports excerpt (60 s, 94.5–154.5 s of 472 s) | Claimed urine drinking; see §3 | **NOT-MEASURABLE — excerpt contains no act at all** | Pose 1679/1802, face 1304/1802, hands 353/1802. The tracked 60 s is a dating-site intro (outdoor interview/picnic, "DateRANGER.com"). No stream, no drinking, no fluid marker (§3). Face peaks (mouthSmile 0.981 @f588) are conversation smiles. Hip out-of-range 1247/1802 — hip FFTs unusable. |
| 428 | Gaping, full 123 s video | Yes — held-gap episodes E1–E4 | **MEASURED (aperture timing + face; hip weak)** | Pose 3405/3695, face 1900/3695, hands 1524/3695. Aperture holds hand-keyed: peaks f900/f1220/f1944/f2400. jawOpen max 0.925 @f2206. Hip track WEAK: teleports 14.5%, max jump 0.5587, out-of-range 1704/3695 — hip FFTs not quoted as signatures (§2d). |
| 429 | Gaping window (360–433.4 s), post-toy hold | Yes — wide hold, no release in window | **MEASURED (hold timing + hip)** | Pose 2041/2202, face 32/2202, hands 459/2202. Aperture state 2 held f12150–13002 (source frames), no release observed in-window. Hip_cy best run f1419–2071 (tracked rows): 2.60 Hz amp 0.0347. Teleports 5.92% — usable with care. Face ~0 (32 frames). |
| 430 | Gaping lane | — | **NOT-MEASURABLE — download failed** | FAILED.md on disk; no mp4, no CSVs. |
| 431 | Gaping window (15–120.1 s) | Yes — opening hold sequence | **MEASURED (aperture timing only; hip REJECTED)** | Pose 2008/3150, face 385/3150, hands 1332/3150. Aperture peaks f2250, f3600 (state 2). jawOpen max 0.893 @f1775. Hip track REJECTED: teleports 23.7%, max jump 0.7512, out-of-range 462 — hip FFTs NOT quoted. |
| 432 | Gaping window (15–120 s), toy-engaged throughout | Yes — toy-engaged hold sequence | **MEASURED (hip rhythm + face; aperture mostly occluded)** | Pose 2973/3150, face 978/3150, hands 1843/3150. Cleanest gaping hip track: teleports 1.03%, max jump 0.2358, out-of-range 8. Hip_cy 1.5–1.9 Hz amp 0.013–0.021 across windows. Aperture state 0 throughout except f900 partial (toy engaged / hand occluding) — no free-display hold/release curve from the aperture channel. jawOpen max 0.568 @f834. |
| 433 | Fisting segment (300–320 s of 637 s) | Claimed fisting; hand out of frame whole segment | **NOT-MEASURABLE** | Pose 44/300, face 0/300, hands 0/300. Hip track REJECTED (median jump 0.1009, 64.1% >0.05). Same video as 407, byte-identical. No hand-phase channel exists for the lane's core claim. |
| 434 | Deepthroat segment (200–220 s) | Yes — oral/throat rhythm, face-led | **MEASURED (face only; hip REJECTED)** | Pose 250/250, face 140/250, hands 31/250. Hip out-of-range 250/250 frames — hip FFTs meaningless (do not use). Face: browInnerUp 0.981 @f115, mouthPucker 0.974 @f123, eyeLookUpRight 0.831 @f122; jawOpen max 0.245 @f100 — NO held 2+ s jaw-open plateau. Tracked at 12.5 fps. |
| 435 | Creampie segment (340–360 s) | Yes — finish + hold | **MEASURED (hip hold/decay timing; face absent)** | Pose 250/250, face 0/250, hands 45/250. Hip_cy 2.20 Hz amp 0.0161 single run; hip_cx 1.05 Hz amp 0.0074. Teleports 4.82% — usable. Face layer absent — decay-tail face still owed. Tracked at 12.5 fps. |
| 436 | Bukkake segment (210–230 s) | Group finish sequence | **MEASURED (weak — hip only, short runs)** | Pose 225/300, face 0/300, hands 39/300. Hip runs short (best 37 frames): hip_cx 1.21 Hz amp 0.0298, hip_cy 2.02 Hz amp 0.0170. Face 0 — multi-event face response still owed. Tracked at 14.93 fps. |
| 437 | Rimming segment (370–390 s) | Yes — two-person rhythm, face-led | **MEASURED (face; hip REJECTED)** | Pose 240/250, face 199/250, hands 217/250. Face peaks cluster f94–105: eyeLookUp 0.990 @f96, eyeBlink 0.989 @f105, mouthSmile 0.884 @f100, mouthPucker 0.872 @f100; jawOpen max 0.603 @f217. Hip track REJECTED: teleports 31.2%, max jump 0.4281. Tracked at 12.5 fps. |
| 438 | Pegging segment (540–560 s) | Yes — female-active rhythm, side view | **MEASURED (hip — cleanest track in the horizontal pass)** | Pose 250/250, face 0/250, hands 160/250. Teleports 0.0%, max jump 0.0209, out-of-range 0. Hip_cy 0.95 Hz amp 0.0052; hip_cx 0.65 Hz amp 0.0020 — steady held framing, very small amplitude (matches "mask widths near-static", hip-width IQR 0.35%). Face layer still owed. Tracked at 12.5 fps. |
| 439 | Prostate segment (5–25 s of 30 s) | Yes — slow hand-led response | **MEASURED (hand phase + slow hip; face ~0)** | Pose 298/300, face 8/300, hands 185/300. Hip_cx 0.59 Hz amp 0.0189 (f148–299); hip_cy 0.62 Hz amp 0.0226 (f0–120) — slowest rhythm in the set, matches the lane's "quietest rhythm" definition. Face: jawOpen 0.959 @f4, eyeLookUp 0.842 @f6 — frames 1–7 only. Teleports 6.44%. Tracked at 14.93 fps. |
| 440 | Sounding segment (200–220 s) | Yes — hand-precision lane | **MEASURED (hands only; hip/face absent)** | Pose 87/300, face 0/300, hands 300/300 (2-hand 204, 1-hand 96). Hip track REJECTED (pose 87/300, teleports 37.1%). The hand track IS the lane: hands present every frame. No face layer. Tracked at 14.93 fps. |
| 441 | Bondage segment (600–620 s) | Yes — seated held posture | **MEASURED (posture + face; hip weak)** | Pose 294/300, face 66/300, hands 275/300. Hip teleports 17.3%, out-of-range 148 — hip FFTs weak, not quoted as rhythm. Face: mouthPucker 0.995 @f21, eyeBlinkLeft 0.905 @f31, eyeLookUp 0.809 @f36. Knee visibility 0.23/0.18 — joint angles below the hip NOT claimed. Tracked at 14.93 fps. |
| 442 | Impact segment (565–585 s) | Yes — repeated strike cycle | **MEASURED (hip cycle rhythm; face absent)** | Pose 283/285, face 0/285, hands 246/285. Teleports 0.71%, max jump 0.0822 — clean. Hip_cx 1.01 Hz amp 0.0085 (run f0–191); hip_cy 1.09 Hz amp 0.0138 — ~1 Hz strike-cycle rhythm. Per-event face spike + decay NOT in this segment (face 0). Strike events themselves are hand-keyed, not in any CSV — tempo is measured, individual strikes are not. Tracked at 14.93 fps. |
| 443 | Feet segment (120–140 s) | Yes — foot-focus framing | **MEASURED (face only; hip REJECTED)** | Pose 250/250, face 132/250, hands 193/250. Hip REJECTED: teleports 32.5%, out-of-range 235. Face: mouthPucker 0.996 @f94, eyeLookUpLeft 0.947 @f32, browDown 0.907/0.899 @f37; jawOpen max 0.543 @f38. Soles/arches/toes sub-variants not separated. Tracked at 12.5 fps. |
| 444 | Lactation segment (160–180 s) | Pumping framing only | **MEASURED (hand rhythm + low face; jiggle proxy weak)** | Pose 257/300, face 108/300, hands 236/300. Hip_cy 1.87 Hz amp 0.0448 (run f237–276, 40 frames only). Face: mouthSmile 0.940 @f67 — smile layer, no jaw/brow peak above 0.44. Paired chest-focused framing still owed. Teleports 9.79%. Tracked at 14.93 fps. |
| 445 | Pregnant segment (300–320 s) | Posing only | **MEASURED (posing sway; walk absent)** | Pose 250/250, face 60/250, hands 60/250. Teleports 0.4% — clean. Hip_cx 1.75 Hz amp 0.0129; hip_cy 1.75 Hz amp 0.0161 — posing sway. Face: mouthPucker 0.925 @f3, browDownLeft 0.831 @f50. Walk cycle NOT in this segment. Vertical phone framing 360×640. Tracked at 12.5 fps. |
| 124 | Studio BTS posing (photo studio, clothed) | **No — not a stimulation video** | **NOT-MEASURABLE for bio-response** | Has body-region channels (see §2). Face 0/812. Content is posing + makeup adjustment; the 6.06 Hz breast peak (§2) is posing motion, not a stimulation tremor. |
| 130 | Dental-clinic ad (smile/point at teeth) | **No — not a stimulation video** | **NOT-MEASURABLE for bio-response** | Has body-region channels (see §2). Upper-body close-up; breast_R_cx peak 0.265 @f120 is a turn/pose shift. Face 373/380 (smiling ad). |
| 155 | Gym posing/fitness montage, 19 segments, 120 fps | **No — not a stimulation video** | **NOT-MEASURABLE for bio-response** | Has body-region channels (see §2). The batch-1 "6.52 Hz hip" figure is CORRECTED in §2 — do not use. |
| masturhub-109026 | Cucumber oral, single 93 s take (segment C f155–2780) | Yes — object insertion/withdrawal | **MEASURED (object track v2 — the only object track in the library)** | See §5. Object visible 2276/2781 (81.8%); segment C 2224/2626. 24 stroke bursts. Face: jawOpen max 0.749 @f2379, mouthPucker 0.999 @f725. |

Also NOT-MEASURABLE, whole lanes with zero tracked source (no video at all):
vomiting (A5B), gangbang (A6), DP (A7), DAP (A8), triple penetration (A9),
triple anal (A10), big toys (A11 — all shape classes), muscle women (B15),
femdom (B16), cuckolding (B17), voyeur (B18), public/outdoor (B19), cosplay
(B20), JOI (B21), erotic ASMR (B22), facesitting (B23), strap-on non-pegging
(B24), tease & denial (B25), wet & messy (B26), latex/leather (B27), POV
(B28), BBW/PAWG (B29), threesome (B30), MILF/mature (B31), breath play (B11,
category only). 398 and 430 are failed downloads, not missing lanes.

---

## §2 — Tremor / oscillation signatures

Meter: §0 header. "Tremor" here means a sustained oscillation peak in a
body-region or hip-centre channel. A peak is only called a tremor candidate
when (a) the track passes the teleport check, (b) the same frequency appears
in more than one channel or more than one window, and (c) the frames show a
stimulation segment, not walking, exercise, posing, or camera movement.
Peaks that fail (c) are listed as what they actually are.

### 2a. Verified oscillation peaks (stimulation segments, usable tracks)

| Video | Channel | Freq (Hz) | Amp (norm. units) | Peak disp (norm.) | Run (frames) | Verdict |
|---|---|---|---|---|---|---|
| 397 | hip_cy (pose) | 1.25 | 0.0159 | 0.1536 | f0–2251 (whole clip) | Partner-driven oral rhythm. Single continuous run; window amps 0.008–0.018 baseline with episodic rises to 0.030 (f1520–1823, f1976–2127) — episodic, not a monotonic build (§4). |
| 397 | hip_cx (pose) | 2.80 | 0.0055 | 0.0371 | f0–2251 | Lateral component of the same rhythm; much smaller than vertical. |
| 399 | hip_cy (pose) | 1.41 | 0.0119 | 0.0582 | f443–2100 | Partner-driven oral rhythm. Window amps flat 0.008–0.017 across the whole clip — steady rhythm, no build (§4). |
| 401 | hip_cy (pose) | 1.74 | 0.0225 | 0.1318 | f44–1350 | Partner-driven oral rhythm; highest hip amplitude in the oral lane. Window amps start high (0.039 f0–151) then fall to 0.012–0.023 — starts hot, decays (§4). jawOpen 0.852 @f1220 in the same window as the f1216 amp 0.021 window. |
| 401 | hip_cx (pose) | 1.79 | 0.0048 | 0.0285 | f44–1350 | Lateral component, small. |
| 429 | hip_cy (pose) | 2.60 | 0.0347 | 0.2123 | tracked f1419–2071 (= source ~f12219–12871, inside the wide hold) | Hold-phase body oscillation: the body keeps moving at 2.6 Hz DURING the aperture hold — the hold is an aperture display, not a still body. Window amps during the hold 0.025–0.047 (§4). |
| 432 | hip_cy (pose) | 1.56–1.86 | 0.013–0.021 | 0.057–0.069 | several runs f0–3150 | Toy-engaged steady rhythm, ~1.5–1.9 Hz across the whole window. Early spike: window f456–607 amp 0.0714 (aperture partial @f900 is later; the spike is a posture shift at window start, not the aperture event). |
| 435 | hip_cy (pose) | 2.20 | 0.0161 | 0.1013 | f0–249 (whole segment) | Finish + hold rhythm; face 0 so no decay-tail face. 12.5 fps sampling — frequency resolution coarse (±0.05 Hz at best). |
| 438 | hip_cy (pose) | 0.95 | 0.0052 | 0.0360 | f0–249 (whole segment) | Slow steady rhythm, very small amplitude — held framing. Cleanest track in the horizontal pass (0 teleports). |
| 439 | hip_cy (pose) | 0.62 | 0.0226 | 0.1454 | f0–120 | Slowest rhythm in the set — matches the lane's "quietest rhythm" definition. Second window f148–299 hip_cx 0.59 Hz amp 0.0189. |
| 442 | hip_cy (pose) | 1.09 | 0.0138 | 0.1218 | f0–191 | ~1 Hz strike-cycle rhythm. Hip_cx 1.01 Hz amp 0.0085 same run. Individual strikes are NOT in any CSV (hand-keyed only). |
| 445 | hip_cy / hip_cx (pose) | 1.75 / 1.75 | 0.0161 / 0.0129 | 0.044 / 0.094 | f0–249 (whole segment) | Posing sway, not stimulation rhythm — content is posing only. |

**What this table does NOT contain:** no peak above ~2.6 Hz survives as a
stimulation tremor in any usable track. The oral lane clusters 1.25–2.2 Hz;
the gaping hold is 2.6 Hz; the slow lanes are 0.6–1.1 Hz. A "tremor" in the
4–7 Hz band does not exist in the measured stimulation data — the three
high-frequency numbers in the batch-1 log are all explained away in §2b.

### 2b. The three batch-1 high-frequency peaks — corrected, do not use as tremor

**v124 — breast_L_cx 6.0 Hz, amp 0.0244 (batch-1 log) — VERIFIED as a number,
REJECTED as a tremor.**
Recomputed this pass: breast_L_cx run f532–811, amp 0.02435, freq 6.061 Hz,
peak disp 0.1727 — the number reproduces exactly. But: (1) the video is a
clothed photo-studio BTS posing clip, not a stimulation segment (makeup
artist adjusting the subject; stills f550/f650/f750 viewed — posing, hand
on hip, arm raised); (2) the hip centre in the same run shows only 2.06 Hz
amp 0.0045 — the 6 Hz is LOCAL to the left breast mask centroid, not a
whole-body tremor; (3) breast_R_cx in the same run is 1.33 Hz amp 0.0078 —
the two sides disagree by 4.7 Hz, which is a pose/turn artefact of the
frame-split mask, not a body oscillation; (4) face 0/812. Window amps for
breast_L_cx: f0 0.0200, f151 0.0099, f302 0.0249, f453 0.0303, f604 0.0176,
f755 0.0079 — rise then fall across pose changes. Use: posing-motion
reference only. Do NOT use as a bio-response tremor signature.

**v130 — breast_R_cx peak disp 0.265 @f120, amp 0.0232, 1.69 Hz (batch-1 log)
— VERIFIED as a number, REJECTED as a tremor.**
Recomputed: run f0–160, amp 0.02315, freq 1.694 Hz, peak disp 0.265. But the
video is a dental-clinic advertisement (woman smiling/pointing at her teeth,
upper-body close-up, outfit change white top → pink top). The 0.265
displacement is a lateral turn/pose shift, not an oscillation — window amps
are 0.0224 (f0–150), 0.0222 (f151–301), then 0.0018 (f302–379): a step change
across the outfit/pose change, then quiet. Hip channels are unusable here
(hip out-of-range 355/380 frames; hip_cy median 1.22 — below the frame edge;
teleports 3.18%, max jump 0.4136). Body-params file is the older format
(no hip/chest width columns), so no mask-width FFT exists for this video.
Use: nothing for bio-response.

**v155 — hip_R_cy 6.52 Hz, amp 0.0028, peak 0.1628 @f3814 (batch-1 log) —
CORRECTED: do not use.**
Recomputed two ways this pass: (a) per-segment, segment 5 = jump-rope
(f3600–4560, 120 fps): hip_R_cy amp 0.00165 @ 2.51 Hz, peak disp 0.0230 —
NOT 6.52 Hz; (b) the batch figure reproduces only on the POSE hip_cy series
over visibility run f318–3814 (amp 0.00283 @ 7.40 Hz by my windowing, 6.52 Hz
by the batch's per-segment FFT — windowing difference on the same stretch),
with peak disp 0.1627 @f3814. That run spans segments 1–5 — FIVE different
women/outfits — and ends at a detection gap with a 0.16 normalised jump, so
the "peak" is a boundary artefact and the frequency averages five different
subjects. Segment 5 is jump-rope exercise (black "FITJAZZ" crop, jump rope
in hand, back/side views per SEGMENTS.md). Its other channels in-segment:
breast_L_cx 6.69 Hz amp 0.0189, breast_R_cx 7.98 Hz amp 0.0106, mons_cx
9.77 Hz amp 0.0237, hip_L_cy 4.78 Hz amp 0.0096 — fast, multi-frequency,
exercise-driven at 120 fps sampling, not a stimulation tremor. Segment 19
(posing/dance) for contrast: hip_R_cy amp 0.00022 @ 1.26 Hz — nearly still.
Correct per-segment value for the jump-rope stretch: hip_R_cy 2.51 Hz amp
0.00165 (rope cadence range). The 6.52 Hz figure must not be cited as a
bio-response number.

### 2c. Peaks that are camera shake, walk cadence, or exercise — labelled

- **~1.7 Hz peaks are walk/pose cadence, not tremor, wherever the content is
  walking or posing:** v130 (1.69 Hz, dental ad turn), v124 hip_cy 1.73 Hz
  (posing), v445 1.75 Hz (posing sway). Do not relabel a 1.7 Hz walk/pose
  cadence as a stimulation tremor.
- **v155 2.5–9.8 Hz in segment 5:** jump-rope exercise (see §2b).
- **v408 window-amp rise f912–1519:** walking around the house (§4 negative
  control), not a build-up.
- **Mask-width FFTs are motion-dominated** (spec §BODY-CHANNELS-SPEC): e.g.
  v124 chest-width amp 0.0877 @ 1.73 Hz with peak disp 0.5181, v408
  chest-width amp 0.1067 @ 0.61 Hz, v429 chest-width amp 0.1071 @ 3.37 Hz —
  these are pose-transition / framing changes, not jiggle. Width series are
  reported for shape only; oscillation stats in this file come from
  centroids, per the spec.
- **Camera shake:** no video in this set shows a clean camera-shake signature
  separable from subject motion (no static-camera calibration segment
  exists). Where the camera follows the subject (408, 409, 437), hip-centre
  motion mixes camera movement and subject movement — those hip FFTs are
  flagged weak/rejected accordingly, not split by guesswork.

### 2d. Tracker-jump audit (skill requirement)

Teleport threshold 0.05 norm/frame, hip centre. Clean (<1% over): 438
(0.0%), 445 (0.4%), 442 (0.71%), 155 (0.15%, but cross-segment — see §2b),
399 (0.24%). Usable (1–7%): 397 (3.2%), 401 (2.48%), 400 (2.71%), 408
(2.81%), 432 (1.03%), 435 (4.82%), 436 (3.94%), 429 (5.92%), 439 (6.44%),
409 (6.49%, but hip out-of-range anyway). Weak (7–18%): 428 (14.52%), 441
(17.3%), 444 (9.79%). REJECTED (>18% or median jump near threshold): 407
(49.2%, median 0.0491), 431 (23.7%), 433 (64.1%, median 0.1009), 434
(24.5% + out-of-range 250/250), 437 (31.2%), 440 (37.1%), 443 (32.5%).
Out-of-range hip frames (|hip|>1): 407: 1118; 409: 1247; 428: 1704; 431: 462;
397: 342; 434: 250; 443: 235; 441: 148; 130: 355 (of 380).

---

## §3 — Fluid-event markers: 408 (squirting) and 409 (watersports)

Checked frame by frame from the CSVs AND from frames: contact sheets viewed
(408: 5 panels; 409: 5 panels) plus extracted stills at 408 f950/f1100/f1300/
f1500/f1600/f1680/f1705 and 409 f300/f900/f1500. Frame numbers below are
excerpt-relative (tracked rows).

### 408 — squirting excerpt (125–185 s of a 625 s source). NO fluid marker.

- What is actually visible: f0–~600: woman seated on a couch in a living
  room (pink blanket, underwear visible, clothed top); f~600–1100: she stands
  at a doorway in a nightdress talking to a uniformed man who has entered;
  f~1100–1500: kitchen, both moving around; f1500–1710: bathroom, she is
  bent over the sink/bath area, still in underwear (f1600/f1680/f1705 viewed).
- **No fluid is visible in any checked frame.** No stream, no spray, no wet
  patch, no release event. The excerpt ENDS with her bent over in the
  bathroom — the act, if any, is after the excerpt cut (the full 625 s video
  is retained on disk, untracked past 185 s).
- What the CSVs show instead: face 5/1711 (jawOpen max 0.016 — no jaw opening
  measured); hands 995/1711; mask-width IQRs high (hip 75.1%, shoulder 72.2%
  of median — 2D proxy only, dominated by the living-room → kitchen →
  bathroom location changes, not by an episode). Hip_cy window amps rise
  f912–1519 (0.043–0.065 vs 0.001–0.025 earlier) — that rise is walking
  around the house between rooms, verified against the frames (§4).
- **Conclusion: the "squirting" lane has NO tracked fluid event.** The
  excerpt-tracked claim in STARS-V2 ("sub-variant 3-1 now has a TRACKED
  excerpt") is overstated: what is tracked is a 60 s pre-act domestic scene.
  A fluid event would need a tracked window later in the full video
  (185–625 s, untracked). No fluid claim is made here, and none can be made
  from this excerpt.

### 409 — watersports excerpt (94.5–154.5 s of a 472 s source). NO fluid marker.

- What is actually visible: the ENTIRE 60 s excerpt is a dating-site intro —
  on-screen profile card ("Nom: Emanuelle, Age: 29, Maison: Paris, Aime: Des
  fruits"), phone texting close-up (f300 viewed), outdoor park meeting,
  kissing, picnic conversation (f900/f1500 viewed, "DateRANGER.com" watermark
  throughout). Fully clothed, outdoors, daytime.
- **No stream, no drinking, no fluid, no act of any kind is visible in any
  checked frame.** The face peaks (mouthSmile 0.981/0.978 @f588, browDownRight
  0.925 @f572, eyeBlinkLeft 0.887 @f166) are conversation smiles and talking
  expressions, not act response. jawOpen max 0.301 @f47 (talking).
- **Conclusion: the "urine drinking" lane has NO tracked source segment at
  all.** The excerpt is an intro, not the act. The drinking variant (4-3)
  stays OWED as a clip kind; the tracked excerpt proves nothing about it.
  The act, if any, is later in the full 472 s video (untracked).

### Fluid events generally

No other tracked video in this set contains a visible fluid event in its
tracked rows: 435 (creampie) has face 0/250 and no fluid channel; 436
(bukkake) has face 0/300; 444 (lactation) is pumping framing with no fluid
channel. **Fluid itself is a sim parameter, never a tracked channel** (per
STARS-V2 tracker rules) — there is no fluid column in any CSV. Any future
fluid timing must be a hand-keyed timing track (frame → event) from frames
where fluid is actually visible, labelled HAND-KEYED, never merged into a
body CSV.

---

## §4 — Build-up / release curves (arousal-PROXY tables)

Proxy = hip_cy oscillation amplitude (residual SD, normalised units) in 5 s
windows, plus jawOpen where a face exists. This is MOVEMENT amplitude over
time, never a direct arousal measurement. Rise time = first window to peak
window; decay = peak window to last window. Windows are excerpt-relative
frames at 30.3 fps (152 frames = 5 s), except 429 (tracked rows; source
frame = tracked frame + 10800).

### 4a. v397 — oral, 75 s (best oral curve: full-clip single run, face present)

| Window (frames) | t (s) | hip_cy amp | hip_cx amp | Note |
|---|---|---|---|---|
| 0–151 | 0–5 | 0.0127 | 0.0066 | baseline |
| 152–303 | 5–10 | 0.0133 | 0.0048 | |
| 304–455 | 10–15 | 0.0089 | 0.0037 | dip |
| 456–607 | 15–20 | 0.0077 | 0.0042 | lowest |
| 608–759 | 20–25 | 0.0149 | 0.0047 | |
| 760–911 | 25–30 | 0.0119 | 0.0072 | |
| 912–1063 | 30–35 | 0.0176 | 0.0065 | |
| 1064–1215 | 35–40 | 0.0182 | 0.0031 | |
| 1216–1367 | 40–45 | 0.0123 | 0.0089 | |
| 1368–1519 | 45–50 | 0.0146 | 0.0071 | |
| 1520–1671 | 50–55 | 0.0305 | 0.0062 | **peak 1** (jawOpen max 0.775 @f1607 inside this window) |
| 1672–1823 | 55–60 | 0.0273 | 0.0065 | peak 1 sustained |
| 1824–1975 | 60–65 | 0.0106 | 0.0046 | decay to baseline |
| 1976–2127 | 65–70 | 0.0303 | 0.0065 | **peak 2** (no face peak here — face mean jawOpen 0.144) |
| 2128–2251 | 70–75 | 0.0219 | 0.0035 | partial decay at clip end |

Shape: episodic — two amplitude peaks (~50–60 s and ~65–70 s) separated by a
return to baseline, NOT a monotonic build. Rise to peak 1: ~50 s from clip
start (no clean baseline-to-peak ramp — the clip starts mid-act). Decay
peak 1 → baseline: ~5 s (f1672–1823 to f1824–1975). Peak 2 has no decay
inside the clip (ends 0.0219). Overall hip_cy 1.25 Hz amp 0.0159.

### 4b. v401 — oral, 45 s (face + hip; starts hot, decays)

| Window (frames) | t (s) | hip_cy amp | hip_cx amp | Note |
|---|---|---|---|---|
| 0–151 | 0–5 | 0.0393 | 0.0063 | **highest window in the oral lane** — clip starts mid-act |
| 152–303 | 5–10 | 0.0193 | 0.0041 | decay |
| 304–455 | 10–15 | 0.0342 | 0.0099 | second rise |
| 456–607 | 15–20 | 0.0138 | 0.0043 | decay |
| 608–759 | 20–25 | 0.0237 | 0.0032 | |
| 760–911 | 25–30 | 0.0138 | 0.0035 | |
| 912–1063 | 30–35 | 0.0130 | 0.0040 | |
| 1064–1215 | 35–40 | 0.0122 | 0.0026 | lowest |
| 1216–1350 | 40–45 | 0.0210 | 0.0019 | late rise; jawOpen max 0.852 @f1220 in this window |

Shape: high → decay → second rise → long decay → late rise. No single
build-up; the clip starts at peak intensity. Rise time: not measurable
(starts hot). Decay from first peak: ~5–10 s to half amplitude.

### 4c. v432 — gaping, toy-engaged, 105 s window (cleanest gaping hip track)

| Window (frames) | t (s) | hip_cy amp | hip_cx amp | Aperture state (hand-keyed) |
|---|---|---|---|---|
| 0–151 | 0–5 | 0.0059 | 0.0036 | 0 (hand + plug, engaged) |
| 152–303 | 5–10 | 0.0069 | 0.0030 | 0 |
| 304–455 | 10–15 | 0.0125 | 0.0065 | 0 → 1 @f900 is in the NEXT window; this window is still 0 |
| 456–607 | 15–20 | 0.0714 | 0.0207 | 0; window spike = posture shift at window start, NOT the aperture event (f900 partial is 10 s later) |
| 608–759 | 20–25 | 0.0321 | 0.0109 | 0 |
| 760–911 | 25–30 | 0.0135 | 0.0042 | 1 @f900 (partial, plug set aside) |
| 912–1063 | 30–35 | 0.0134 | 0.0070 | 0 (hand pressing, occluded) |
| 1064–1215 | 35–40 | 0.0188 | 0.0052 | 0 |
| 1216–1367 | 40–45 | 0.0183 | 0.0077 | 0 |
| 1368–1519 | 45–50 | 0.0168 | 0.0108 | 0 |
| 1520–1671 | 50–55 | 0.0203 | 0.0082 | 0 |
| 1672–1823 | 55–60 | 0.0408 | 0.0157 | 0 (toy engaged, leaning on table) |
| 1824–1975 | 60–65 | 0.0270 | 0.0111 | 0 |
| 1976–2127 | 65–70 | 0.0094 | 0.0051 | 0 |
| 2128–2279 | 70–75 | 0.0180 | 0.0076 | 0 |
| 2280–2431 | 75–80 | 0.0154 | 0.0042 | 0 |
| 2432–2583 | 80–85 | 0.0157 | 0.0044 | 0 |
| 2584–2735 | 85–90 | 0.0136 | 0.0054 | 0 |
| 2736–2887 | 90–95 | 0.0168 | 0.0053 | 0 |
| 2888–3039 | 95–100 | 0.0107 | 0.0056 | 0 |
| 3040–3149 | 100–105 | 0.0143 | 0.0025 | 0 |

Shape: steady ~0.013–0.020 baseline with two spikes (f456–607 posture
shift 0.0714; f1672–1823 toy-engaged 0.0408) and no aperture-linked
rise/release — because the aperture is occluded/engaged, not in free
display, for the whole window. No hold/release curve exists for 432's
aperture channel. Overall hip_cy 1.5–1.9 Hz amp 0.013–0.021.

### 4d. v429 — gaping hold (aperture hand-keyed; hip stays active during the hold)

Tracked rows map to source frames 10800–13002. Aperture: state 0
(toy engaged) source f10800–12149; state 2 (wide hold, toy set aside)
source f12150–13002, NO release observed in-window.

| Window (tracked frames) | Source frames | hip_cy amp | hip_cx amp | Aperture |
|---|---|---|---|---|
| 0–151 | 10800–10951 | 0.0264 | 0.0108 | 0 toy engaged |
| 152–303 | 10952–11103 | 0.0543 | 0.0119 | 0 |
| 304–455 | 11104–11255 | 0.0099 | 0.0075 | 0 |
| 456–607 | 11256–11407 | 0.0282 | 0.0067 | 0 |
| 608–759 | 11408–11559 | 0.0141 | 0.0055 | 0 |
| 760–911 | 11560–11711 | 0.0196 | 0.0098 | 0 |
| 912–1063 | 11712–11863 | 0.0143 | 0.0052 | 0 |
| 1064–1215 | 11864–12015 | 0.0102 | 0.0044 | 0 |
| 1216–1367 | 12016–12167 | 0.0152 | 0.0168 | 0 → 2 @f12150 (hold starts in this window) |
| 1368–1519 | 12168–12319 | 0.0307 | 0.0097 | 2 hold |
| 1520–1671 | 12320–12471 | 0.0472 | 0.0098 | 2 hold |
| 1672–1823 | 12472–12623 | 0.0291 | 0.0139 | 2 hold |
| 1824–1975 | 12624–12775 | 0.0254 | 0.0122 | 2 hold |
| 1976–2127 | 12776–12927 | 0.0349 | 0.0109 | 2 hold |
| 2128–2201 | 12928–13002 | 0.0467 | 0.0115 | 2 hold (window end = clip end) |

Shape: hip amplitude does NOT fall during the aperture hold — it stays
0.025–0.047, higher than the toy-engaged baseline (0.010–0.028). The
"hold" is an aperture display; the body keeps oscillating at 2.60 Hz
(best run f1419–2071, amp 0.0347) through it. No release in-window, so no
decay is measurable — release timing stays OWED (a longer window past
f13002 is needed, and the full video's remainder is untracked).

### 4e. v408 — NEGATIVE CONTROL: a naive "build-up curve" that is actually walking

| Window (frames) | t (s) | hip_cy amp | hip_cx amp | What the frames show |
|---|---|---|---|---|
| 0–151 | 0–5 | 0.0034 | 0.0015 | seated on couch |
| 152–303 | 5–10 | 0.0250 | 0.0083 | seated → standing |
| 304–455 | 10–15 | 0.0204 | 0.0073 | standing/moving |
| 456–607 | 15–20 | 0.0057 | 0.0232 | doorway |
| 608–759 | 20–25 | 0.0021 | 0.0004 | still, doorway |
| 760–911 | 25–30 | 0.0013 | 0.0004 | still |
| 912–1063 | 30–35 | 0.0517 | 0.0099 | walking to kitchen |
| 1064–1215 | 35–40 | 0.0492 | 0.0388 | walking/kitchen |
| 1216–1367 | 40–45 | 0.0432 | 0.0191 | kitchen |
| 1368–1519 | 45–50 | 0.0654 | 0.0406 | kitchen → bathroom |
| 1520–1671 | 50–55 | insufficient | insufficient | bathroom (pose gaps) |
| 1672–1710 | 55–57 | insufficient | insufficient | bathroom, bent over |

A curve plotted from hip_cy alone would read as "build-up from 0.002 to
0.065" — it is locomotion between rooms, verified against the frames (§3).
This is why every curve in this file is paired with a frame check. Do NOT
use v408's amplitude rise as an arousal build-up.

### 4f. What §4 does NOT show

- No video in this set shows a clean single build → peak → decay in one
  continuous take with a face layer: 397 is episodic (two peaks), 401 starts
  hot, 429 has no release, 432's aperture is occluded, 408 is locomotion.
- No verified peak-to-neutral decay tail (K2) exists in any stimulation
  video with both hip and face present. The 0.5–2.0 s decay range in the
  STARS doc stays a starting hypothesis, not a measured constant.
- 399 is the steadiest rhythm (window amps 0.008–0.017 flat, no build, no
  decay) — useful as a steady-state reference, not a curve.

---

## §5 — Object track: masturhub-109026 (cucumber) — the ONLY object track

Source: `~/workspace/video-mocap/masturhub-109026/object_track.csv` (v2 track
only — v1 was noisy and is superseded; PROP-DRIVE.md's v1 numbers are STALE
and must not be used). Method: OpenCV HSV green segmentation, PCA long axis,
continuity vetoes, median-3 smoothing on visible runs ≥3 frames; occluded
frames NOT interpolated (visible=0, values −1). Video 1280×720, 29.97 fps,
2781 frames.

### 5a. Verified v2 numbers

- Visibility: 2276/2781 (81.8%). Segment A f0–90: 52/91. Segment B f91–154
  (title card): 0/64 — correctly forced invisible. Segment C f155–2780
  (main take): 2224/2626 (84.7%).
- Size on screen (segment C, visible): length median 350.0 px (p5–p95
  161.2–651.1 — spread is real foreshortening as the object points at the
  camera then swings horizontal); width median 178.4 px (inflated by
  curvature + gripping fingers; clean shaft ~110–130 px in wide shots);
  angle median 110.9° (p5–p95 19.5–169.7 — full sweep); confidence mean
  0.904. Face width median 373.9 px; length/face-width ratio 0.94.
- Tip–mouth distance (summary file): median 95.7 px. RECOMPUTED this pass
  from pose mouth landmarks: median 146.8 px (p10 56.4, p90 334.7) — the two
  differ because the summary uses face-mesh mouth landmarks and mine uses
  pose mouth landmarks; the discrepancy is NOT resolved, so quote the
  summary's 95.7 px as the recorded figure and treat mine as a
  method-difference flag, not a correction.
- Tip speed (consecutive visible pairs, segment C): median 11.3 px/frame,
  p90 37.6 px/frame, max 404.4 px/frame; 326/2130 pairs >30 px/frame. Per
  the summary's audit, residual >30 px jumps are axial-dominant (real
  stroke motion) or verified fast head turns / camera swings (f409–412,
  f1403–1406) — checked against raw frames, not assumed.
- Longest clean visible run: f2198–2379 (181 frames, 6.0 s). Tip–mouth
  distance FFT on that run: dominant 1.656 Hz, amp (SD) 7.29 px;
  zero-crossing cycle rate ~2.98 Hz on the same run — the motion is
  episodic/bursty, not a clean sinusoid, so the two estimators disagree;
  report both, use neither as "the" stroke rate.
- **24 stroke bursts** (15-frame rolling-mean axial speed >6 px/frame):
  249–440, 527–638, 659–732, 746–797, 812–826, 838–874, 909–1011, 1061–1077,
  1139–1218, 1260–1298, 1325–1482, 1497–1525, 1573–1642, 1655–1669,
  1682–1760, 1772–1816, 1856–2110, 2127–2166, 2259–2275, 2359–2397,
  2428–2492, 2524–2552, 2571–2586, 2637–2654. Longest burst 1856–2110
  (254 frames ≈ 8.5 s); also 1325–1482 (157 frames ≈ 5.2 s), 249–440
  (191 frames ≈ 6.4 s). The act is episodic — bursts with holds/repositions
  between, no single tempo.
- Key frames (summary file): deepest hold (5-frame median tip–mouth)
  f977, 1.9 px; deepest single frame f1642, 0.9 px; fastest stroke window
  f1468–1475 (inside burst 1325–1482), median axial speed 36.3 px/frame,
  peak 84.2 px/frame; withdraw f2655–2703; final return to mouth f2704–2780.
- Face alignment (summary file): mouthPucker max 0.9994 @f725 (inside burst
  659–732); jawOpen max 0.7487 @f2379 (inside burst 2359–2397, at the end of
  the longest clean run); f570/f619 markers inside burst 527–638; f1145
  inside burst 1139–1218.
- Adri drive exists (`~/workspace/masturhub-109026-adri-video/`, reads
  `object_track.csv` directly — already on the v2 track).

### 5b. What the cucumber track covers — and its limits

- Covers: oral insertion/withdrawal timing for ONE rigid smooth object
  (cucumber), stroke-burst structure, deepest-hold frames, fastest-stroke
  window, withdraw + return phases, and face-channel alignment to bursts.
- Does NOT cover: vaginal/anal insertion (this object is oral-only in this
  video); any other object shape; depth in cm (pixels only, foreshortening
  dominates length); contact (2D proximity is NOT contact — tip–mouth
  distance near 0 px is proximity in frame, not measured contact).

---

## §6 — Per-toy coverage

"Tracked source" = a video on disk with a real channel (pose/face/hands/
object) measuring the toy's use. "Visible, untracked" = the toy is seen in
frames but no channel measures it. "None" = no video at all.

| Toy class | Tracked source? | Evidence |
|---|---|---|
| Cucumber / smooth rigid food object (oral) | **YES — tracked (object track)** | masturhub-109026 v2: 24 stroke bursts, tip–mouth distance, fastest stroke f1468–1475, deepest hold f977 (§5). The ONLY object-tracked source in the library. |
| Dildo, large realistic (11-inch thick, anal use) | Visible, untracked — NO object track, NO insertion timing | 429: title names the toy; toy engaged in tracked window f10800–12149 (pose-tracked, aperture state 0), then set aside for the hold. The insertion/prep segment (source f0–10799) is NOT TRACKED — owed. No object CSV exists. |
| Butt plug | Visible, untracked — NO object track | 432: "hand + plug framing" throughout the window; aperture state 0 except f900 partial (plug set aside, hand spreading). Pose/face/hands tracked; the plug itself has no track. |
| Fingers / hand-as-object (fisting) | **NONE** | 433 is the fisting segment and its hand is out of frame the whole segment (hands 0/300, pose 44/300). No finger/wrist timing exists for any fisting act. |
| Wand / vibrator (any powered toy) | **NONE** | No tracked video shows a wand or vibrator in use. 439 (prostate) is hand-led; no toy is named or visible in its tracked rows. |
| Dildo shapes: knotted, tentacle, horse-style, oversized, inflatable, double-ended | **NONE** | Zero tracked clips for every shape class in A11. No performer, no clip, no channel. |
| Sounding (thin rigid object) | Hands tracked, object NOT tracked | 440: hands 300/300 (the lane's core channel), but the object itself has no track and face is 0/300. Hand steadiness is measurable; insertion depth is timing-only, hand-keyed. |
| Small prop, toy-assisted prostate play | **NONE** | 439 is hand-led, no prop. |
| Balloon / inflatable insertion | **NONE** | No clip. |
| Lemon / mouth-fill objects (O1–O3) | **NONE as objects** | Oral lane 397–401 tracks jaw/lip channels (jawOpen 0.775–0.852) but no object is tracked; the lemon/food mouth variant has no tracked source. |
| Strap-on (pegging prop) | Visible in framing, prop NOT tracked | 438: hip rhythm tracked (cleanest track in the set), but the prop itself has no object track and face is 0/250. |
| Restraint gear (bondage) | Posture tracked, gear NOT tracked | 441: seated held posture + face tracked; the restraint itself is not a channel. |
| Spanking/flogging implement | Category only, implement NOT tracked | 442: ~1 Hz cycle rhythm tracked; strike events are hand-keyed only; no implement track. |

**Bottom line for the sim:** the ONLY toy with measured timing is the
cucumber (oral, §5). Everything else the sim needs — dildo shapes, plug,
wand, fingers, sounding object — has at most a pose/face/hands track of the
PERSON while the toy is engaged, and no measurement of the OBJECT itself.
A second object track (plug in 432, dildo in 429's untracked prep) is the
highest-value next measurement; both need their source windows tracked
first (429 f0–10799 is owed; 432's window already exists).

---

## §7 — Limits, corrections to prior claims, and owed work

1. **Corrections to STARS-V2 / ACTS-25 status claims (from this pass):**
   - 408 "squirting TRACKED excerpt" → the tracked 60 s is a pre-act domestic
     scene; NO fluid event is in it (§3). Sub-variant 3-1 stays OWED as a
     tracked episode.
   - 409 "urine-drinking TRACKED excerpt (4-3)" → the tracked 60 s is a
     dating intro; NO act is in it (§3). Sub-variant 4-3 stays OWED.
   - v155 "hip 6.52 Hz" (batch-1 log) → cross-segment mixed run ending in a
     tracker jump; correct per-segment value is seg-5 hip_R_cy 2.51 Hz amp
     0.00165, jump-rope exercise (§2b). Do not cite 6.52 Hz.
   - v124 "6.0 Hz breast" → real number, posing motion, not a tremor (§2b).
   - v130 "breast amp 0.265" → real number, a turn/pose step in a dental ad,
     not a tremor (§2b).
2. **No body-region channels exist for any stimulation video.** The tremor
   numbers in §2 for 397–401/428–432/433–445 are hip-centre + mask-width
   proxies. Batch-2 backfill (body-mocap driver) on 397/401/408/429/432
   first would give the breast/mons channels this job actually needs.
3. **Face coverage is thin where it matters most:** 408 face 5/1711, 429
   face 32/2202, 399 face 1/2101 (blurred in source), 400 face 0/2101
   (occluded in source), 433/435/436/440/442 face 0. No K2 peak→decay face
   tail is measured anywhere.
4. **Hip tracks rejected for tremor use:** 407, 431, 433, 434, 437, 440, 443
   (§1, §2d). Their FFT numbers are not quoted anywhere in this file.
5. **Aperture timing is hand-keyed, sparse** (15/6/8 rows per video, every
   15 s + peaks). Hold durations between samples are interpolated by the
   labeller, not measured per frame — the 429 hold (f12150–13002) is the
   only hold with start AND end inside a tracked window, and it has no
   release.
6. **Owed measurements (highest value first):** (a) body-region backfill on
   397/401/429/432; (b) track 429 source f0–10799 (dildo prep/insertion) and
   408 source f185–625 / 409 act segment (fluid-event windows — only if Jay
   sends/confirms the act is in those ranges; do not guess); (c) object
   track v2-style for the 432 plug and the 429 dildo; (d) a fisting clip
   with the hand actually in frame (433 proves nothing); (e) a gaping hold
   WITH a release on camera (429's hold has none); (f) a clean
   build → peak → decay single take with face + hip together (none exists).
7. **Reproducibility:** analysis script `/tmp/bio_measure.py` (numpy + csv
   only; pandas is broken against system numpy 2.5.4) and per-video JSONs
   `/tmp/m124_130_155.json`, `/tmp/m_stim1.json`, `/tmp/m_gap.json`,
   `/tmp/m_horiz.json`. Frame checks: `/tmp/fluidcheck/` (v408_grid,
   v408_tail, v409_grid, v124_grid). Frame numbers in this file are
   excerpt/tracked-row relative unless labelled "source".

## Sources (files read, not links)

- `~/workspace/mocap-library/MASTER-INDEX.json` (418 entries; 398 absent,
  155 status FAILED, 430 FAILED)
- `~/workspace/body-mocap/BODY-CHANNELS-SPEC.md`, `~/workspace/body-mocap/batch1-top100/BATCH-LOG.md`
- `~/workspace/acts-25-work/ACTS25-CATALOG-UPDATE.md`, `~/workspace/stars-research/STARS-V2-EXPANDED.md`
- `~/workspace/top100-work/TOP100-RANKING.md`, `~/workspace/top100-work/top100.json`
- Per-video CSVs: `vNNN_pose.csv`, `vNNN_body_params.csv`,
  `vNNN_face_blendshapes.csv`, `vNNN_hands.csv`,
  `v124/v130/v155_body_regions.csv` (+ summaries), `v428/v429/v431/v432_aperture.csv`,
  `masturhub-109026/object_track.csv` + `object_track_summary.json` + `REPORT.md` + `PROP-DRIVE.md`
- REPORT.md / CLAIM.txt / window.json for 124/130/155/397–401/407–409/428–432/433–445
- Contact sheets + extracted stills for 408/409/124 (viewed, §3/§2b)
