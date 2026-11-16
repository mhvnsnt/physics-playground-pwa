# Scruppy97 stills study — STILLS ONLY, NOT video mocap

Status: STUDY ONLY. No motion was tracked, no video mocap is claimed, no render was made.
All 10 files Jay sent were verified on disk as single-frame JPEG stills. The two files
named `.gif` are JPEGs, not GIFs. There is no gif motion on disk to extract, and a still
cannot become a mocap track.

## Verified file facts (measured on disk, 2026-11-04)

| File (as sent) | Format on disk | Size (px) | Bytes | Frames |
|---|---|---|---|---|
| 1000181403_7_9odr.jpg | JPEG | 588x330 | 29,740 | 1 |
| 1000181402_8_q6tg.jpg | JPEG | 588x330 | 47,605 | 1 |
| 1000181401_9_zlbv.jpg | JPEG | 588x330 | 27,660 | 1 |
| 1000181400_10_99br.jpg | JPEG | 588x330 | 36,188 | 1 |
| 1000181399_11_0hpf.jpg | JPEG | 588x330 | 24,652 | 1 |
| 1000181398_12_gs3x.jpg | JPEG | 430x241 | 22,359 | 1 |
| 1000181397_13_6mvb.jpg | JPEG | 430x241 | 22,503 | 1 |
| 1000181394_14_qh53.jpg | JPEG | 588x330 | 17,988 | 1 |
| 1000181393_15_ujc3.gif | JPEG (not a GIF) | 430x242 | 27,475 | 1 |
| 1000181385_16_f4kg.gif | JPEG (not a GIF) | 165x156 | 8,975 | 1 |

Framing labels below follow the order the images were sent/displayed. If the app
reordered two near-identical lean frames, the set-level findings are unchanged.
Descriptions are system-level only: pose, framing, camera angle, which channels are
visible. No explicit content is described or reproduced in this report.

## Per-still study table

| # | File | View / framing | Camera | Pose reference (system level) | Face channels visible | Body channels visible | Mocap value as a still |
|---|---|---|---|---|---|---|---|
| S1 | 1000181403_7_9odr.jpg | Front, head-and-shoulders close-up | Slightly low, direct to camera | Head upright, shoulders level, direct gaze | Eyes, brows, lips visible in one frame | Chest-up only; arms/hips/legs cropped out | Face pose reference only; 0 motion frames |
| S2 | 1000181402_8_q6tg.jpg | Front torso, seated on a bed | Eye level, bedroom background | Seated torso, arms down at sides, head in three-quarter view | Face in three-quarter view, one frame | Torso + arms; lower body cropped | Torso/arm pose reference only |
| S3 | 1000181401_9_zlbv.jpg | Front/side, leaning forward | Eye level, indoor | Spine leaning forward, shoulders forward, head pitched down-forward, hand near hip/waist | Face partly visible, head pitched down | Torso lean, shoulder line, arm placement | Lean-pose reference only |
| S4 | 1000181400_10_99br.jpg | Front/side, leaning over | Eye level, indoor | Forward lean, head lowered, arms forward/down | Face partly visible, head lowered | Torso lean, arm line | Lean-pose reference only |
| S5 | 1000181399_11_0hpf.jpg | Front/side, leaning | Eye level, living-room background | Forward lean, head lowered, one arm extended/down | Face partly visible | Torso lean, arm placement | Lean-pose reference only |
| S6 | 1000181398_12_gs3x.jpg | Front, leaning | Eye level, indoor | Forward lean, arms down | Face partly visible | Torso lean | Lean-pose reference only |
| S7 | 1000181397_13_6mvb.jpg | Front standing torso | Eye level, wooden-floor room | Standing, arms at sides, head forward | Face visible, one frame | Full torso + head; legs cropped | Standing-pose reference only |
| S8 | 1000181394_14_qh53.jpg | Rear close-up, back view | Eye level, indoor doorway background | Back view, arms at sides, torso-to-hips framing | Face NOT visible (0 face channels) | Back, hips, partial legs; arms at sides | Back-view pose reference only |
| S9 | 1000181393_15_ujc3.gif (JPEG) | Rear/side on a bed, back view | Eye level, bedroom | Back view, arms down, torso-to-hips framing | Face NOT visible (0 face channels) | Back, hips; legs partial | Back-view pose reference only |
| S10 | 1000181385_16_f4kg.gif (JPEG) | Full-body standing front, small frame | Eye level, plaid-bed background | Standing, arms at sides, head forward | Face present but too low-resolution for detail (165x156) | Whole body in frame, low detail | Whole-body pose reference only, lowest detail |

## Set-level findings

- Front set (S1–S7): 7 stills. Usable as pose references for front lean, standing,
  seated torso, and one head-and-shoulders face pose. No motion, no rhythm, no timing
  can be measured from any of them.
- Back set (S8–S9): 2 stills. These are the back-view references Jay asked about.
  They establish back framing (torso-to-hips, arms at sides) but contain no hip
  movement, no sway cycle, and no bounce timing — a back-view still is not back-view
  mocap.
- Small full-body still (S10): 1 still. Confirms a standing front pose at whole-body
  scale, but at 165x156 it cannot support face detail or joint-precision claims.
- Channels that are ZERO from stills, by definition: face motion over time,
  blink timing, lip/jaw motion, hand motion, hip sway cycle, bounce rhythm, and all
  jiggle proxies (jiggle needs oscillation over frames; one frame has no oscillation).
- What stills CAN do: define key poses, framing, and camera angles for an AUTHORED
  pose sequence (see AUTHORED-SEQUENCE.md), and define exactly what a real video
  needs to show (see WHAT-REAL-MOCAP-NEEDS.md).

## What was NOT used

- No leaked-content aggregation sites from web search were used, linked, or pulled.
  They appeared in search results only and are excluded from sources here.
- No third-party index is treated as creator-verified: one index lists a different
  hair colour than the stills show, so index appearance claims are not trusted.
- No video, GIF, or motion file was found on disk for this set, and none is claimed.
