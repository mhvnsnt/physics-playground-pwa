# TOP 100 — cross-clip research (Step 3)

**Staged only — nothing pushed, nothing landed. Research pass 2026-11-04 ~23:50 CST, on the Step 1 ranking in `TOP100-RANKING.md` / `top100.json`. No re-ranking. The sibling `TOP100.md` / `TOP100.json` in this directory are a different spec and were left alone.**

**Method note (read first):** every number below was measured from the folders on disk in this pass — face-blendshape peaks from each clip's `*_face_blendshapes.csv` (detected rows only), eye/gaze/jaw from `*_eyes_lips.csv`, hip/bounce from `*_body_params.csv` (`hip_cx`, `hip_cy`, `hip_width_pose_norm`, chest/waist mask widths), hands from `*_hands.csv` (`n_hands`, wrist landmark travel). Peak = max over detected frames only; frame numbers are the CSV `frame` column. Jiggle is reported as **detrended oscillation only** (linear detrend, p97.5–p2.5 amplitude, plus a median frame-to-frame step as a cut-robust check) — never tissue displacement, never a cm claim. Where a big number is tracker noise or a cut, that is said plainly next to the number.

## 0. Headline findings

1. **The top of the list is a face library; the tail is face-blind.** Ranks 1–20: median score 91.2%, **zero** clips with face 0%, total 345 s / 10,332 frames. Ranks 85–100: median score 28.9%, 4 clips face 0%, 9 clips hands <10%, 8 clips pose <60% — yet the tail is *longer* (802 s / 24,225 frames). Length in the tail is empty length.
2. **One clip carries the face work.** video139 (Miyah Tucker, rank 10, 123.83 s, 3,715 frames, face 90.1%) holds the top peak in 6 face channels at once (smile L/R, jawOpen, mouthPress L/R, mouthRollLower, mouthUpperUpRight). No other clip in the 100 does that.
3. **Three face channels are dead across all 100.** cheekPuff max 0.011, noseSneer max 0.002, cheekSquint 0.000 — and there is **no tongue channel at all** (no `tongueOut` column in the 52-blendshape CSVs; `tongue_column: false` in every motion-notes file checked).
4. **The biggest "jiggle" numbers are fake.** The top raw hip-width oscillation amps sit in clips with low-visibility pose rows (video131, hip visibility ~0.12, hip_y 1.10 — off-frame coordinates), a multi-woman compilation (video051), and a group clip with lead-subject switches (video146). The defensible jiggle proxies are five single-take clips (video048, video046, video130, video052, masturhub-109026).
5. **There is no walk in the 100.** Three clips mention walking (video371, video362, video374) — all short walks inside posing clips, none a sustained walk cycle with face visible.
6. **69 of the 100 have creator "unknown".** That is a data gap, not diversity (§7). The only dominant known creator is Miss Anjela — 173 entries in `MASTER-INDEX.json`, and 130 of the 135 FAILED index entries are hers.
7. **Sourcing this pass: 0 new clips collected.** 8 web queries, 2 concrete candidate posts, 1 verified creator whose download failed on TLS, 1 disqualified on uploader mismatch (§8). The honest reserve of "more like them" is already on disk: 39 capped-out Miss Anjela clips (§7).

## 1. Best face sources in the 100

70 of the 100 have any face-detected rows at all; 29 have face 0/… (face never detected); the remaining 1 is video030 (face 106/7,030 in its face-mesh CSV, but 0 detected rows in its 1,758-row blendshape CSV). Peaks below are the max over detected rows, with frame numbers.

### 1a. The all-round face champion: video139 (rank 10, Miyah Tucker)

123.83 s, 3,715 frames, face 3,347/3,715 (90.1%), pose 97.9%, hands 87.2% — the only ≥60 s clip in the 100 with face ≥90%.

| Channel | Peak | Frame | Note |
|---|---|---|---|
| mouthSmileLeft | 0.974 | f1150 | top in the 100 |
| mouthSmileRight | 0.979 | f2628 | top in the 100 |
| jawOpen (blendshape) | 0.762 | f3203 | top in the 100 |
| mouthPressLeft | 0.847 | f3116 | top in the 100 |
| mouthPressRight | 0.889 | f3089 | top in the 100 |
| mouthRollLower | 0.960 | f3116 | 2nd in the 100 (video153 0.971) |
| mouthFunnel | 0.759 | f2197 | 2nd in the 100 (video027 0.799) |
| mouthLowerDownRight | 0.945 | f3598 | top in the 100 |
| mouthUpperUpRight | 0.967 | f489 | top in the 100 |
| eyeWideLeft | 0.942 | f489 | 2nd in the 100 (video026 0.963) |
| browInnerUp | 0.997 | f3414 | 2nd in the 100 (video153 0.999) |

### 1b. Other best-per-channel face sources (all-round 100)

| Channel | Best clip | Peak @ frame | 2nd best |
|---|---|---|---|
| browInnerUp | video153 (DreamThru Sinz, r22, 63.90 s) | 0.999 @ f1438 | video139 0.997 @ f3414; video016 0.997 @ f1572 |
| browDownLeft | video354 (Miss Anjela, r15) | 0.991 @ f1 | video218 0.990 @ f73 |
| browDownRight | video161 (Canelita, r27) | 0.986 @ f541 | video354 0.962 @ f1 |
| mouthPucker | masturhub-109026 (r28, 92.82 s) | 0.999 @ f725 | video148 0.998 @ f263; video128 0.998 @ f254 |
| mouthFunnel | video027 (r13) | 0.799 @ f104 | video139 0.759 @ f2197 |
| mouthStretchLeft | video155 (r49, 127.13 s) | 0.902 @ f64 | video049 0.781 @ f15 |
| mouthStretchRight | video155 | 0.955 @ f65 | video341 0.942 @ f252 |
| mouthRollUpper | video153 | 0.945 @ f485 | video026 0.915 @ f53 |
| mouthShrugLower | masturhub-109026 | 0.979 @ f1993 | video160 0.977 @ f230 |
| mouthShrugUpper | video112 (r62) | 0.926 @ f304 | video146 0.872 @ f291 |
| jawLeft | video051 (r75, compilation) | 0.987 @ f2093 | video341 0.981 @ f262 |
| jawRight | masturhub-109026 | 0.802 @ f1998 | video045 0.404 @ f358 (next is far lower) |
| eyeBlinkLeft | video218 (r73) | 0.973 @ f73 | video341 0.961 @ f518 |
| eyeBlinkRight | video112 | 0.983 @ f296 | video045 0.981 @ f380 |
| eyeWideRight | video048 (r57) | 0.977 @ f753 | video163 0.910 @ f169 |
| eyeSquintLeft | video051 | 0.993 @ f2143 | video027 0.952 @ f3 |
| mouthDimpleLeft | video041 (r83) | 0.974 @ f373 | video048 0.946 @ f750 |
| mouthDimpleRight | video026 (r53, group) | 0.959 @ f680 | video152 0.940 @ f81 |
| mouthClose | video052 (r24, 71.81 s) | 0.703 @ f891 | video035 0.582 @ f34 |
| mouthFrownLeft / Right | video155 | 0.582 / 0.630 @ f6468 | masturhub-109026 0.502 / 0.569 |
| mouthLowerDownLeft | video016 (r29, 71.91 s) | 0.936 @ f1690 | video173 0.929 @ f65 |
| mouthUpperUpLeft | video146 (r96, group) | 0.951 @ f176 | video045 0.940 @ f359 |

**Dead channels (all 100):** cheekPuff max 0.011 (video045 @ f360); noseSneerLeft max 0.002 (video139 @ f2781); noseSneerRight max 0.000; cheekSquintLeft/Right max 0.000; jawForward max 0.024 (video016 @ f1689). These channels carry no usable signal anywhere in the 100 — any cheek/nose work must be authored from visible reference, not tracked data.

**Eye-look channels saturate — do not grade them:** eyeLookIn/Out/Up/Down hit exactly 1.000 in many clips (video155 f2212, video171 f340, video045 f380, video368 f0, video341 f512, video354 f1, video218 f1269, video139 f2627, video172 f448). Treat 1.000 as "direction present", not as a measured strength. Best *usable* eye-look peaks below saturation: eyeLookUpLeft video026 0.994 @ f680; eyeLookUpRight video013 0.995 @ f1262; eyeLookDownLeft video172 1.000 @ f448 (saturated).

**Eyes/lips file (`*_eyes_lips.csv`, different scale from blendshapes — do not mix):** eye_open min 0.002 = full close (video153 @ f947 and f1631); eye_open max 1.237 (masturhub-109026 @ f507) / 1.396 (video155 @ f368) — a ratio, >1 is possible. jaw_open (eyes/lips) max 0.262 (masturhub-109026 @ f1266) vs blendshape jawOpen max 0.762 (video139 @ f3203) — two different measures of the same motion. Gaze extremes (gaze_dx ±5.1, video045 @ f361; video155 @ f368) are single-frame spikes, not held gaze — see §6 gap "gaze held".

### 1c. Face-specialists (excluded from the 100 — the face-only bench)

These 23 folders are face-only by their own REPORTs, but their face peaks are the strongest in the library and are the right source for face-only retarget:

| Folder | Creator | Face det. | Best peaks |
|---|---|---|---|
| video332 | unknown | 1568/1568 (100%) | mouthPucker 0.984 @ f1140, mouthStretchRight 0.971 @ f782, browInnerUp 0.958 @ f1467 |
| video328 | unknown | 1251/1251 (100%) | mouthSmileLeft 0.981 @ f981, browInnerUp 0.972 @ f0, mouthSmileRight 0.967 @ f970 |
| video156 | unknown | 724/724 (100%) | browInnerUp 0.999 @ f388, mouthSmileRight 0.963 @ f167, mouthPucker 0.950 @ f700 |
| video373 | unknown | 538/538 (100%) | mouthPucker 0.968 @ f53, mouthSmileLeft 0.942 @ f501, mouthSmileRight 0.925 @ f423 (duplicate folder video387, same reel 1557688869716926) |
| video143 | cristongue22 | 457/457 (100%) | browInnerUp 0.991 @ f389, mouthPucker 0.984 @ f442, mouthStretchRight 0.952 @ f206 |
| video168 | Ahegao | 431/431 (100%) | mouthPucker 0.979 @ f35, browInnerUp 0.934 @ f159, **jawOpen 0.909 @ f332 — highest jawOpen among specialists** |
| video162 | cristongue22 | 457/485 (94.2%) | mouthSmileRight 0.984 @ f107, mouthPucker 0.956 @ f162, browInnerUp 0.947 @ f284 |
| video158 | cristongue22 | 298/298 (100%) | mouthSmileLeft/Right 0.972 @ f21/f22, mouthPucker 0.966 @ f276, jawOpen 0.822 @ f73 |
| video361 | unknown | 188/188 (100%) | browInnerUp 0.995 @ f133, mouthPucker 0.924 @ f104 |
| video378 / video364 | unknown | 300/468 / 294/468 | mouthSmileRight 0.943 @ f60 / 0.934 @ f56, mouthFunnel 0.839–0.910 @ f287 — **shared reel ID 1410348454540184 on disk with differing counts; verify before treating as one clip** |

## 2. Best walk / hip / bounce

**Walk: there is no sustained walk in the 100.** Only three clips mention walking at all in their content lines:
- video371 (r39, 12.40 s, face 136/372) — bedroom, walking toward camera, turning, posing. Best walk/turn proxy in the 100.
- video362 (r76, 29.95 s) — club/bar, posing then standing and walking.
- video374 (r80, 7.89 s) — axe-throwing venue, throw then walk to target.
No clip in the 100 is a genuine sustained walk cycle with face visible. A real walk source is OWED (§9).

**Hip sway (lateral, `hip_cx` detrended p97.5–p2.5 amplitude, frame-normalised units):** the raw top 10 is dominated by contaminated clips — video146 (r96, group, 2.91), video051 (r75, multi-woman compilation, 2.76), video131 (r58, 2.63; hip visibility ~0.12 at f0, hip_y 1.10 — off-frame extrapolated landmarks), video171 (r92, 2.35), video040 (r90, 1.90). **Do not use those numbers as sway.** The largest *clean* lateral sway in single-take, high-pose-visibility clips: video049 (r37, 1.30, pose 100%, 537f), video012 (r66, 0.93, pose 98.4%, 4,780f), video112 (r62, 0.92, pose 89.3%).

**Hip bounce (vertical, `hip_cy` detrended amplitude):** same contamination warning — raw top is video131 (4.34), video146 (3.67), video051 (2.78), all suspect for the reasons above. Cleanest vertical bounce: masturhub-109026 (1.26, pose 97.4%, 2,781f), video048 (1.06, pose 71.1%, 1,393f), video046 (0.94, pose 96.6%, 200f).

## 3. Best hand timing

**Most hands present (mean `n_hands` over detected frames):** video151 (r2, 1.94, 160f), video034 (r4, 1.86, 290f), video121 (r38, 1.83, 312f), video333 (r12, 1.82, 102f), video011 (r34, 1.80, 275f). Best *long* hands track: video139 (1.72 mean over 3,240 detected frames, r10) and video341 (1.66 over 1,035f, r8).

**Fastest hand movement (wrist landmark mean per-frame step, normalised units):** the raw top is sparse-detection artefact — video035 (r97, 0.124 over only 16 detected frames), video159 (r93, 0.121 over 26f), video365 (r77, 0.102 over 25f), video006 (r84, 0.061 over 18f). **Do not use those as timing.** Best sustained hand timing on solid detection: video160 (r19, 0.0744 over 133f), video366 (r23, 0.0645 over 225f), video026 (r53, group lead, 0.0609 over 438f — the best sustained hand-timing clip in the 100), video099 (r98, 0.0594 over 125f). Steadiest long hand track: video139 (0.0178 over 3,240f).

## 4. Best jiggle proxies (detrended oscillation only)

**Method:** `hip_width_pose_norm` (pose hip width) detrended with a linear fit, amplitude = p97.5–p2.5 of the residual; plus a cut-robust check (median absolute frame-to-frame change). This is a *width-oscillation proxy*, not tissue displacement and not a body measurement.

| Clip | Rank | Hip-width detrended amp | Why it is (or isn't) trusted |
|---|---|---|---|
| video131 | 58 | 0.928 | **NOT trusted** — hip visibility ~0.12, hip_y 1.10 off-frame; tracker noise |
| video048 | 57 | 0.640 | Trusted — single take, 1,393f, pose 71.1%, bedroom dance, hip/shake motion |
| video046 | 44 | 0.590 | Trusted — single take, pose 96.6%, 200f, red tank, hip sway by a door |
| video171 | 92 | 0.586 | Weak — tail clip, pose 48.9%, low visibility |
| video130 | 20 | 0.570 | Trusted — pose 99.7%, 379f, dental-clinic smile clip, head/body turns |
| video146 | 96 | 0.565 | **NOT trusted** — group clip, lead-subject switches |
| video035 | 97 | 0.520 | Weak — tail clip, pose 69.6%, back-to-camera dance |
| video099 | 98 | 0.481 | Weak — tail clip, pose 63.8%, close rear hip dance |
| video051 | 75 | 0.448 | **NOT trusted** — multi-woman compilation, cuts |
| video052 | 24 | 0.431 | Trusted — 2,154f, pose 95.0%, 71.81 s restaurant/bar dance |
| masturhub-109026 | 28 | 0.300 | Trusted — 2,781f, pose 97.4%, 92.82 s, the longest trusted proxy |

**Robust check (median |frame-to-frame change| of hip width):** top values are again tail clips — video119 (r99, 0.0426), video040 (r90, 0.0397), video051 (0.0214), video047 (r94, 0.0209). Chest/waist mask widths are worse: video047 chest p90 step 0.360, video171 waist median step 0.079 — segmentation flicker, not tissue. **Conclusion: the 100 has no clean isolated jiggle measurement.** Use video048 / video046 / video130 / video052 / masturhub-109026 as the jiggle-proxy set, always detrended within a single take, and never quote a whole-clip amplitude from a compilation, group, or low-visibility clip.

## 5. Best ahegao / face-work (system-level face channels)

"Ahegao" here means only the measurable face channels: eye roll (eyeLookUp), tongue-out **visible-not-tracked** (no channel exists), jaw open, head tilt (no tilt metric was computed in this pass — pose nose/ear landmarks exist, so a tilt metric is computable in Step 2; it is OWED as a number, §9).

- **Eye roll (eyeLookUp):** video026 0.994 @ f680; video013 0.989 @ f1267; video041 0.986 @ f489. All near saturation — usable as "roll present at frame", not graded.
- **Jaw open:** all-round video139 0.762 @ f3203; specialist video168 (creator "Ahegao") 0.909 @ f332 — the strongest jaw-open in the library; video158 0.822 @ f73; video162 0.758 @ f409.
- **Tongue-out visible-not-tracked:** no tracked channel in any clip. The only tongue-lane creators in the library are cristongue22 (video143/158/162 — face 94–100%, pucker 0.956–0.984) and the "Ahegao"-credited video168. Whether the tongue is actually visible in any of those frames was **not** verified by watching in this pass — a watch check is OWED before any of them is claimed as a tongue reference.
- **Head tilt:** not measured. Best candidates to measure first (face-forward + head movement in content): video130 (head turns, face 98.2%), video139 (long, face 90.1%), video136 (r17, bed, expressive face, face 100%).
- **Face-work pairing (face + body together, not face-only):** video139 is the only long pairing; video136 (r17, 223f, face 100%, pose 99.5%) is the best short pairing; video029 (r9, talking + gesturing, face 84.9%, hands 94.3%) is the best talking-face pairing; video217 (r18, couch back-bend/arch, face 96.6%) is the best arch+face pairing — the exception to the usual body/face split.

## 6. Best group lead-subject examples

Six group/multi-subject clips are in the 100. **All are lead-subject-only tracking** — the second subject is never tracked in any of them.

| Clip | Rank | Score | Subjects | Face | Hands | Frames | Use |
|---|---|---|---|---|---|---|---|
| video026 | 53 | 52.17% | 2 women dancing indoors, lead front | 4.6% | 53.2% | 823 | **Best group example** — highest group score, best sustained hand timing (0.0609 over 438f), eyeLookUp 0.994 @ f680, eyeWideLeft 0.963 @ f681 |
| video145 | 41 | 65.98% | 2 women, hotel bedroom | 1.6% | 96.4% | 193 | Best group hands; face near-absent |
| video137 | 51 | 54.76% | 2 women facing each other, hallway hip dance | 0.0% | 64.3% | 182 | Hip pairing, no face |
| video124 | 56 | 48.93% | Photo studio + second woman | 0.0% | 47.2% | 812 | Posing, no face |
| video042 | 95 | 28.12% | Group, lead bent over bed | 0.3% | 0.0% | 672 | Tail — teaches almost nothing |
| video146 | 96 | 26.33% | Group, lead-subject-only | 2.0% | 22.4% | 1,223 | Tail — lead switches inflate hip amps (§2/§4) |

No group clip in the 100 pairs two faces, or a face with a second subject's body. Two-person timing is entirely OWED (§9).

## 7. Best long workhorse clips for retarget

Duration + coverage (all from `top100.json`):

| Clip | Rank | Duration | Frames | Pose | Face | Hands | Best for |
|---|---|---|---|---|---|---|---|
| video155 | 49 | 127.13 s | 15,256 | 98.5% | 5.5% | 62.0% | Longest clip; pose+hands only — face is 840/15,256, use its 18 segments, not the whole |
| video139 | 10 | 123.83 s | 3,715 | 97.9% | 90.1% | 87.2% | **Best all-round workhorse — face+body+hands together** |
| video012 | 66 | 161.90 s | 4,857 | 98.4% | 1.9% | 18.1% | Longest duration; pose only in practice (inverted pose, pink mat) |
| video030 | 85 | 234.33 s | 7,030 | 83.0% | 1.5% | 12.8% | Longest duration in the 100; grocery-shopping walk — face/hands thin |
| video033 | 91 | 206.14 s | 6,182 | 57.6% | 3.7% | 25.8% | Long garage clip; pose thin |
| video051 | 75 | 101.93 s | 3,053 | 85.6% | 0.3% | 15.7% | Compilation — do not retarget as one take |
| masturhub-109026 | 28 | 92.82 s | 2,781 | 97.4% | 91.1% | 21.9% | Long face+pose workhorse; hands thin (21.9%) |
| video052 | 24 | 71.81 s | 2,154 | 95.0% | 59.2% | 72.7% | Best long dance workhorse |
| video016 | 29 | 71.91 s | 2,154 | 100% | 91.0% | 11.7% | Long face+pose; hands thin |
| video153 | 22 | 63.90 s | 1,917 | 99.4% | 69.1% | 67.0% | Long living-room dance, balanced |
| video141 | 42 | 78.43 s | 2,353 | 75.8% | 50.4% | 67.9% | Baking/cake — hands + mixed shots, not dance |
| video341 | 8 | 34.53 s | 1,035 | 100% | 78.9% | 100% | Best mid-length all-rounder |
| video301 | 1 | 17.43 s | 523 | 100% | 100% | 100% | Best short perfect clip |

Retarget priority from this table: video139 first (only long clip with all three tracks strong), then video341 / video301 (short perfect), then video052 / video153 (long dance), then masturhub-109026 / video016 (long face+pose, hands filled from elsewhere). video155 / video012 / video030 / video033 are long but single-track in practice — segment them before use.

## 8. Top vs tail — what the tail cannot teach

| | Ranks 1–20 | Ranks 85–100 | All 100 |
|---|---|---|---|
| Median score | 91.2% | 28.9% | 55.0% |
| Face 0% clips | 0 | 4 | 29 |
| Hands <10% clips | 0 | 9 | 24 |
| Pose <60% clips | 0 | 8 | 10 |
| Total duration | 345 s | 802 s | 3,054 s (~51 min) |
| Total frames | 10,332 | 24,225 | 103,718 |

The tail (ranks 85–100: video030, video031, video163, video057, video172, video040, video033, video171, video159, video047, video042, video146, video035, video099, video119, video134) cannot teach: **face** (4 clips face 0%, the rest ≤10% except video172 10.0% and video171 9.6%); **hands** (9 of 16 under 10%, video042/video057/video119 at 0.0%); **reliable hip/bounce** (its big amplitudes are cuts, compilations, group lead-switches, and low-visibility landmarks — §2/§4); **walk** (video030 is the only tail clip with sustained locomotion and it is grocery shopping with face 1.5%); **group timing** (video042/video146 are lead-only with face ≤2%). What the tail *can* teach, narrowly: back-view hip dance (video099, video035), bent-over posing (video040, video047, video163), and static holds (video119 pumpkin-head, video057 bodysuit posing). Step 2 should weight ranks 1–40 and treat ranks 85–100 as filler that only made the list because the pool ran out — per the Step 1 headline, the fixes are re-tracking the 82 loose pose-only clips and the 145 failed/claimed folders, and sourcing new clips, not re-ranking.

## 9. Creator picture — 69 "unknown" is a data gap, not diversity

Final creator counts in the 100: unknown 69; Miss Anjela 4 (capped); Daphaney Ramera 3; Mercedes Demon 2; Melissa Coleman 2; Calypsodreamsss 2; jaylapage 2; and 16 creators at 1 each (Miyah Tucker, Monique Allen, hilami2, DreamThru Sinz, ItsWynter, Canelita, IamSugar, Krisavia Curry, Joan Matah, Charity Jacob Fitness, Barli Banks, Tahilah Carroll Carroll, Inari Kira, Fit With Marylyn, Sasha Yogasha, Sariah Brown).

What diversity the 100 actually achieves: **none that can be claimed.** 69% of the list has no creator recorded, so no statement about creator diversity, style diversity, or representation is supported. What is known: the library is dominated by one creator's pool — Miss Anjela has 173 entries in `MASTER-INDEX.json` (376 total), and 130 of the 135 FAILED index entries are hers. The cap (4 per known creator) hides that dominance in the 100 but does not fix it: **39 further Miss Anjela clips were capped out** (raw ranks 20–121, scores 85.64% video322 down to 33.39% video342) — the largest ready reserve of "more like the best" already on disk, all from the same creator.

What would be needed to do better:
1. **Recover owners for the 69 unknown** — the owner name is on each clip's Facebook reel page; that is a live-browser job (open each reel/share URL, read the page owner). Until that is done, "unknown" must stay uncapped-but-flagged, never counted as a creator.
2. **Do not deepen the Anjela pool as the diversity fix** — re-tracking her 130 failed reels adds volume from one creator, not diversity.
3. **Source outside the current pool** — the 82 loose clips and 145 failed folders are the same pool. New creators must come from new public posts (see §10 — this pass found none collectable).
4. Face-specialist creators add a little breadth outside the 100: cristongue22 ×3, Ahegao ×1, SexyBaka Cosplays ×1, Elisa Fonseca ×1, Girls black sweet ×1 — face-only, not all-round.

## 10. Sourcing more like them — attempt log (this pass)

**Cap kept:** 8 web queries, 2 concrete candidate posts examined, 0 clips collected, 0 clips tracked, 0 folders created. No Facebook share/reel was retried (all 135 FAILED index entries are "Cannot parse data" on all pinned forms — retrying the same forms is banned). No private-video route, no paywall/sign-in bypass, no leak/repost page, no guessed URL.

| # | Candidate | How found | Duplicate check | Outcome |
|---|---|---|---|---|
| 1 | TikTok @jaylapage_ video 7604619907921202462 — "Who is winning the Superbowl????", 16 s | Web search; account verified as Jayla Page by two bio pages (TikTok https://www.tiktok.com/@jaylapage_, 650K followers, dancing/lip-sync/POV) | Not in MASTER-INDEX (grep 0 hits), not in any video folder | **FAILED to download** — metadata OK (uploader `jaylapage_`, 16 s), video data failed: `ERROR: unable to download video data: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate in certificate chain`. No cert bypass was used. **OWED** — retry via live-browser download or a clean network; do not retry the same yt-dlp form blindly |
| 2 | TikTok @daphena86 video 7605681458757340447, 10 s, 21.5K likes | Web search "Daphaney Ramera TikTok" | Not in MASTER-INDEX | **DISQUALIFIED — uploader is `daphealensky`, not Daphaney Ramera.** Not downloaded, not attributed. Handle similarity ("Daphe") is not identity |
| — | Miss Anjela / Mercedes Demon Facebook reels | Web search | — | No usable creator reel URLs returned (generic/celebrity results only). Facebook profile reel lists need a live browser |
| — | Miyah Tucker TikTok; cristongue22 TikTok; DreamThru Sinz TikTok; Mercedes Demon TikTok | Web search | — | No matching creator account found (Miyah results are different people named Miyah; DreamThru → @0drms0 "DreamS", a different person; cristongue22 → no results; Mercedes → unrelated Mercedeses) |

**FDown list (for the parent's browser job):** the 135 FAILED reels already in `MASTER-INDEX.json` — 130 Miss Anjela, 4 owner blank, 1 PRTY DEPT. — all "Cannot parse data" on share + canonical reel + m.facebook.com/watch forms. The FB log already names video142 (reel 1099140799782558) and videos 362/363/365/367/371/375 as browser-remaining; the other 129 are the same class. **Browser requirements for the parent:** (a) open the Miss Anjela Facebook page reel grid and list reel URLs not already in the index (new-Anjela sourcing and owner recovery for the 69 unknown both need this); (b) FDown/browser recovery of the 135 failed reels, starting with the capped-out Anjela reserve's neighbours; (c) download the jaylapage TikTok 7604619907921202462 (TLS failure above) via browser if yt-dlp keeps failing; (d) Scruppy97 real-video sourcing is already 0-of-5 in a parallel pass (TikTok zero videos, X no links, FB not accessible, IG extractor broken) and per Jay's 2026-11-04 ~23:49 correction she is on Google/Twitter, NOT Facebook — do not search Facebook for her.

**Sourcing scratch:** `~/workspace/top100-work/sourcing-tmp/` (empty error log only — no video file landed).

## 11. Gaps list — what the 100 still cannot teach

Each gap names the exact clip kind that would fill it and where it comes from. "OWED" means no clip in the 100 (or the specialists) teaches it by tracked data.

| # | Gap | Evidence in the 100 | Clip kind that would fill it | Source lane |
|---|---|---|---|---|
| G1 | Tongue (out / tip / flat / curled) | No `tongueOut` column in any blendshape CSV; `tongue_column: false` everywhere | Face close-up, tongue out held 2+ s, face detector not dropping out; visible-reference only (no tracked channel exists) | cristongue22 lane first (video143/158/162 need a watch check to confirm tongue is visible); else a new public face close-up from a top face creator |
| G2 | Cheek suck / puff / raise | cheekPuff max 0.011, cheekSquint 0.000, noseSneer max 0.002 — dead everywhere | Close-up face clip with visible cheek hollow / puff / nose wrinkle held 2+ s; authored-control reference only | New public face close-up; no existing clip qualifies |
| G3 | Lip bite, isolated | mouthPress max 0.889 (video139 @ f3089) is press, not bite; no bite channel | Face close-up, lip bite held 2+ s, no talking over it | New public face close-up from a face-strong creator (video139's creator Miyah Tucker lane, or a specialist) |
| G4 | Head tilt-back (+ face) | No head-tilt metric computed in this pass; no clip labelled tilt-back | Face+body clip, head tilted back, face visible throughout | New public clip; first measure tilt from pose nose/ear landmarks on video130 / video139 / video136 |
| G5 | Solo-act clips (S1–S3) | None in the 100 by tracked data | Seated / reclined / kneeling solo-act clip, public free route | Acts-25 lanes (separate job) — do not back-fill from top-100 clips that do not show the act |
| G6 | Two-person + face pairings | All 6 group clips face ≤4.6% (video145 1.6%, video137 0%, video026 4.6%, video124 0%, video042 0.3%, video146 2.0%); second subject never tracked | Two-person clip where both subjects stay in frame with faces visible; needs a two-person tracking pass, not just a clip | jaylapage lane (her 2 group clips are the closest) or a new public two-person post |
| G7 | Sustained walk / walk cycle | Only video371 / video362 / video374 mention walking; no sustained walk with face | Genuine walk toward/away from camera, full body, face visible at least part of the time | Miss Anjela lane (walk/turn was her flagged next-look in SOURCING-CANDIDATES.md) or Daphaney Ramera gym lane |
| G8 | Talking + sway (face + hip together) | Best talking clip video029 (face 84.9%, hands 94.3%) has no hip motion; best hip clips are back-view/face-away | Talking to camera with hip sway / weight shift, hands visible | Miyah Tucker lane (video139 is talking-adjacent) or DreamThru Sinz lane |
| G9 | Kneeling + face pairing | video138 (hands/knees, face 0%), video142 (kneeling hip stretch, face 0%) — body without face | Kneeling clip with face to camera the whole time | New public clip; Melissa Coleman lane (video011 gym) is adjacent |
| G10 | Arching + face pairing | **Partially filled** — video217 (couch back-bend, face 96.6%) is the exception | One more arching clip, different angle, face visible | Monique Allen lane (video136 bed posing) or new public clip |
| G11 | Gaze held (side / down / crossed) | eyeLook channels saturate at 1.000; gaze_dx spikes ±5.1 are single frames (video045 @ f361, video155 @ f368) | Face close-up, eyes held left / right / down / crossed, head still, 2+ s per direction | New public face close-up; cristongue22 lane |
| G12 | Half-lidded / dazed hold | eye_open min 0.002 is a blink (video153 @ f947), not a hold | Face close-up, half-lidded hold 3+ s | New public face close-up |
| G13 | Brow furrow / frown, sustained | browDownLeft 0.991 is a single frame (video354 @ f1); mouthFrown max 0.630 (video155 @ f6468) | Face close-up with brow furrow / frown held, no smile over it | New public face close-up; video155's f6468 neighbourhood is the only existing lead |
| G14 | Lip suck, sustained | mouthRollLower 0.971 is a single peak (video153 @ f484) | Face close-up, lip suck / press-roll held 5+ s | Miyah Tucker lane (video139 press peaks) or new public clip |
| G15 | Eye wide, held | Only video026 @ f681 (0.963) and video048 @ f753 (0.977) | Face close-up, eyes wide held 2+ s | New public face close-up |
| G16 | Breathing rhythm | No breath analysis done; chest/waist mask widths exist but are segmentation-flicker noisy (video047 chest p90 step 0.360) | Clip with chest visible, still torso, 10+ s, for a chest-expansion track | New public clip; video139 (long, frontal, still) is the first candidate to measure |
| G17 | Back-view + face in one take | Top clips are either frontal+face or back-view+faceless | Turn-through clip: back view turning to face, continuous take | Miss Anjela lane (most of her top clips are back-view or face-away; a turn-through is the flagged gap) |
| G18 | Group second-subject motion | Second subject never tracked in any of 6 group clips | Any two-person clip + a two-person tracking pass | Pipeline work first, then clip sourcing (jaylapage lane) |

## 12. Files and reproducibility

- This report: `~/workspace/top100-work/TOP100-RESEARCH.md`
- Source ranking: `~/workspace/top100-work/TOP100-RANKING.md`, `~/workspace/top100-work/top100.json` (read, not modified)
- Sibling spec untouched: `~/workspace/top100-work/TOP100.md`, `~/workspace/top100-work/TOP100.json`
- Sourcing scratch: `~/workspace/top100-work/sourcing-tmp/` (empty error log only)
- Analysis scripts (scratch, not landed): `/tmp/t100.py`, `/tmp/hip_rows.json`, `/tmp/hand_rows.json`, `/tmp/robust_jiggle.json`
- Reproduce the peaks: for any folder, max over `detected==1` rows of `*_face_blendshapes.csv` / `*_eyes_lips.csv`; hip numbers from `*_body_params.csv` with a linear detrend on detected rows. Face CSVs use the 52 MediaPipe blendshapes (no tongue column). `hip_cy` values above 1.0 in some folders (e.g. video131 f0 hip_y 1.1016 at visibility 0.116) are off-frame extrapolated landmarks — treat those rows as noise, not motion.
