# TOP 100 best all-round mocap clips — measured ranking (Step 1)

**Staged only — nothing pushed, downloaded, or re-tracked. Scanned 2026-11-04 ~23:39 CST (scan run 2026-11-05 05:30 UTC; folders video392-396 appeared during the scan as CLAIM-only).**

**Headline, read first:** the library only holds **101 eligible all-round clips** once face-only close-ups are excluded and the creator cap + duplicate-reel rule are applied (102 in Step 1; video44 dropped in the 2026-11-05 fix-up as a byte-identical duplicate of video173, so one eligible clip fewer), so this 'top 100' runs all the way down to a **5.3% score at rank 100** — and the rank-36 backfill video133 scores **3.07%**, the lowest in the 100 (see fix-up note). Ranks 1–~40 are genuinely strong (score ≥ ~65%); ranks ~85–100 are thin filler (score < ~35%) that only made the list because there was nothing better to backfill with. Step 2 should weight the top of the list, not treat rank 100 as 'best'. The two fixes that would actually raise the bar are (a) re-tracking the 82 loose pose-only clips and the 145 failed/claimed folders, and (b) sourcing new clips — not re-ranking the same 170.

## Counts

| Universe | Count |
|---|---:|
| Folder units scanned under `~/workspace/video-mocap/` (videoNNN + masturhub-109026) | 315 |
| Loose top-level clip stems scanned (no folder) | 82 |
| **Total units scanned** | **397** |
| Folders with all three tracks measured (pose + face mesh + hands CSVs) | 170 |
| Face-specialist folders excluded from the all-round pool | 23 |
| All-round pool (scored minus specialists) | 147 |
| **Top 100 (this ranking)** | **100** |
| UNKNOWN folders (no tracking CSVs) | 145 |
| Loose partial clips (pose-only, not ranked) | 82 |

Score range in the 100: **100.0% (video301) down to 3.07% (video133, rank-36 backfill)**; rank 100 is 5.3% (video134). Median score of the 100 is 54.8%. Long workhorses (≥1,000 frames) in the 100: video341 (1035f, 92.98%), video139 (3715f, 91.74%), video153 (1917f, 78.47%), video052 (2154f, 75.64%), masturhub-109026 (2781f, 70.15%), video016 (2154f, 67.56%), video141 (2353f, 64.7%), video017 (1739f, 56.53%), video155 (15256f, 55.33%), video013 (1319f, 49.33%), video048 (1393f, 48.58%), video375 (1879f, 45.91%), video329 (1268f, 44.27%), video144 (1343f, 39.86%), video012 (4857f, 39.49%), video164 (1770f, 38.23%), video218 (1588f, 35.05%), video051 (3053f, 33.89%), video006 (1920f, 32.9%), video030 (7030f, 32.43%), video033 (6182f, 29.03%), video146 (1223f, 26.33%), video035 (1240f, 24.46%), video099 (1544f, 24.03%), video134 (1617f, 5.3%), video133 (1413f, 3.07%).

## Method (exact — so anyone can reproduce this from disk)

1. **Units.** Every directory matching `videoNNN` under `~/workspace/video-mocap/` (314 at scan time, video006–video396 plus video44) plus `masturhub-109026` = 315 folder units. Plus 82 loose top-level clip stems (`*_pose.csv` with no folder). No separate Anjela 'chunk folders' exist on disk — the Anjela coverage is the video038–174 folders plus the chunk/assignment JSONs, which were used only for creator cross-checks. `batch15`, `demos`, `face-mocap`, `lib`, `retarget`, `stars-v2`, `thumbs` are not clip folders and were not ranked as clips.
2. **Counts, never row totals.** For each folder, the pose / face-mesh / hands CSVs were counted on the `detected` column only (value `1`), total = that CSV's own row count. Verified: every folder CSV uses header `frame,t,detected,...` with detected values strictly 0/1. A CSV's row total was never used as a detection count. Cross-checks against motion-notes `tracks` counts found **0 discrepancies** in the 170 scored folders; INFO.txt spot-checks (video380, video386) also agree exactly.
3. **Layouts handled.** Standard `vNNN_pose/face_mesh/hands.csv` (142 folders); bare `vpose/vface_mesh/vhands.csv` (28 folders: video211+, video361+, masturhub-109026 — these were invisible to the earlier top-15 scan, which covered only the 142 standard-format folders; e.g. video331, rank 7 here at 93.67%, is a bare-layout folder). Merged clips: video030/video033 base CSVs are the merged whole clip (q1–q4 are range parts, not separate clips); video155 base CSVs are the whole 15,256-frame clip (c1–c4b / `_ckpt` files are segment/checkpoint parts). Checkpoint (`_ckpt`) files were never counted. Motion-notes JSON counts were the fallback where a track CSV was missing — that fallback was needed **0 times** among scored folders (all 170 have all three CSVs).
4. **Score.** `SCORE = (pose% + face% + hands%) / 3`, each % = detected frames / that track's total rows. No gap bonus, no catalog bonus, no length bonus. Tie-break: score desc, then total frames desc, then folder name asc. Short perfect clips rank high on coverage alone — frame counts are shown beside every score, per the standing method.
5. **Creator.** Taken from the folder's motion-notes `owner`, else its REPORT.md Owner line, else a batch/chunk index entry for that video number — never guessed from a filename. Anjela tiles are credited 'Miss Anjela' from their REPORT identity lines ('Tile N, Miss Anjela Facebook Reels grid') even where the Owner line itself says 'not returned'. Values like 'unknown', 'not returned', 'none returned', 'not recorded' are recorded as `unknown`. **Cap: at most 4 clips per known creator.** `unknown` is uncapped (it is not a creator — there is no one to cap); 69 of the 100 are `unknown`, which is a data gap Step 2/3 should note, not a diversity win.
6. **Face-specialists (excluded).** A clip is a face-specialist when its own REPORT says the framing is head-and-shoulders / face-only / extreme close-up (body below the chest not in frame) and/or that its pose rows are close-up extrapolation, 'NOT usable body data'. Hands% is reported as supporting evidence, not the gate — video213 scores 97.66% with hands 92.97% yet its REPORT says 'no body below the chest in frame', so it is a specialist, not an all-rounder. 23 folders excluded (22 unique clips + duplicate folder video387).
7. **Duplicate reels.** One folder per canonical reel in the 100 (higher score kept, other listed, backfilled). 8 duplicate reel groups exist among scored folders; 6 dropped out during the fill, 1 pair sits inside the specialists (373/387), 1 pair shares a reel ID inside the specialists with differing counts (364/378 — flagged for Step 2 to verify, not merged).
8. **Duration.** From motion-notes `duration_s` first, else `download.duration_s`, else INFO.txt `duration=`, else ffprobe on the folder's mp4 (tracked copy preferred). Never from a label. All 100 in this ranking have a duration from one of those sources.
9. **Loose clips.** The 82 loose stems have pose CSVs only at top level, tracked sampled (e.g. video001: 432 pose rows for an 863-frame / 28.77 s mp4 — every 2nd frame), and face/hands exist only as 10 fps samples in `face-mocap/` (different detected columns, different denominator). Their full-frame detected counts cannot be determined at parity with the folder clips, so per the task rule they are UNKNOWN for this ranking and are listed separately below — not ranked, not guessed, not mixed in with sampled rates.
10. **What was NOT done.** Nothing pushed, downloaded, or re-tracked. No video watched end-to-end for this pass; content one-liners are the folders' own REPORT content lines (truncated), not new viewing. No creator was guessed from a filename. Segment splits inside a folder (e.g. video155's 18 segments) were NOT ranked as separate clips — the task's unit is the folder; segment-level ranking is Step 2 work.

## Top 100

Raw rank = rank in the 147-clip all-round pool before the creator cap and duplicate-reel rule. Duration source: motion-notes unless noted ffprobe (see `top100.json`, `duration_src`).

| Rank | Raw | Folder | Score | Frames | Pose det/total | Face det/total | Hands det/total | Creator | Dur (s) | Why it ranked |
|---:|---:|---|---:|---:|---|---|---|---|---:|---|
| 1 | 1 | video301 | 100.00% | 523 | 523/523 (100.0%) | 523/523 (100.0%) | 523/523 (100.0%) | Miss Anjela | 17.43 | Near-perfect on all three tracks (weakest 100.0%) over 523 mid-length frames. - One woman, alone, indoors in front of a white curtain with a purple pattern, a dark room behind her. Blue-an |
| 2 | 2 | video151 | 100.00% | 160 | 160/160 (100.0%) | 160/160 (100.0%) | 160/160 (100.0%) | Mercedes Demon | 5.33 | Near-perfect on all three tracks (weakest 100.0%) over 160 short frames. Single woman, alone, filming herself in a mirror in what looks like a clothing store / dressing room |
| 3 | 3 | video367 | 99.88% | 578 | 578/578 (100.0%) | 576/578 (99.7%) | 578/578 (100.0%) | unknown | 19.27 | Near-perfect on all three tracks (weakest 99.7%) over 578 mid-length frames. - FEMALE single-subject, mirror selfie in a restroom, striped jumpsuit, phone in hand, slight posing/turning,  |
| 4 | 4 | video034 | 99.77% | 292 | 292/292 (100.0%) | 292/292 (100.0%) | 290/292 (99.3%) | unknown | 9.83 | Near-perfect on all three tracks (weakest 99.3%) over 292 mid-length frames. One woman with curly dark hair, wearing a striped off-shoulder long-sleeve top and black leggings, filmed fron |
| 5 | 5 | video372 | 96.60% | 451 | 451/451 (100.0%) | 448/451 (99.3%) | 408/451 (90.5%) | unknown | 15.04 | Strong all-round (weakest 90.5%) over 451 mid-length frames. - FEMALE single-subject, full-body dance indoors, white t-shirt, black waist trainer / shorts, arms up, hip mo |
| 6 | 7 | video295 | 94.20% | 92 | 92/92 (100.0%) | 92/92 (100.0%) | 76/92 (82.6%) | Miss Anjela | 3.07 | Good all-round (weakest 82.6%) over 92 short frames. - One woman, alone on a boat, with a coastal town across the water behind her. Pale yellow top, bright yellow  |
| 7 | 8 | video331 | 93.67% | 321 | 321/321 (100.0%) | 300/321 (93.5%) | 281/321 (87.5%) | unknown | 10.70 | Strong all-round (weakest 87.5%) over 321 mid-length frames. Woman in a red tee (white lettering) and black leggings, barefoot, in a carpeted living room (doorway, plant,  |
| 8 | 9 | video341 | 92.98% | 1035 | 1035/1035 (100.0%) | 817/1035 (78.9%) | 1035/1035 (100.0%) | Miss Anjela | 34.53 | Good all-round (weakest 78.9%) over 1035 long frames. - Single woman indoors, bathroom mirror selfie, cap, olive top, grey leggings, phone in hand. Posing, small da |
| 9 | 10 | video029 | 91.82% | 265 | 255/265 (96.2%) | 225/265 (84.9%) | 250/265 (94.3%) | unknown | 8.85 | Good all-round (weakest 84.9%) over 265 mid-length frames. One woman in a bathroom (shower curtain, plant, wall art) talking and gesturing to the camera, wearing a white |
| 10 | 11 | video139 | 91.74% | 3715 | 3637/3715 (97.9%) | 3347/3715 (90.1%) | 3240/3715 (87.2%) | Miyah Tucker | 123.83 | Strong all-round (weakest 87.2%) over 3715 long frames. One woman in a bathroom, facing the camera, dark tank top and light jeans |
| 11 | 12 | video070 | 90.73% | 259 | 259/259 (100.0%) | 259/259 (100.0%) | 187/259 (72.2%) | unknown | 8.82 | Good all-round (weakest 72.2%) over 259 mid-length frames. One woman in a white crop top and blue mini skirt, standing in a room with her hands on her head/hair, swaying |
| 12 | 13 | video333 | 90.52% | 102 | 102/102 (100.0%) | 73/102 (71.6%) | 102/102 (100.0%) | unknown | 3.40 | Good all-round (weakest 71.6%) over 102 short frames. One woman, alone, in a bedroom, filmed from a low angle. Black bodysuit with white-patterned neckline, sheer b |
| 13 | 14 | video027 | 90.10% | 276 | 276/276 (100.0%) | 273/276 (98.9%) | 197/276 (71.4%) | unknown | 9.20 | Good all-round (weakest 71.4%) over 276 mid-length frames. One woman dancing facing the camera in a doorway indoors, wearing a green cheerleader-style top and skirt with |
| 14 | 15 | video098 | 89.97% | 319 | 319/319 (100.0%) | 307/319 (96.2%) | 235/319 (73.7%) | unknown | 10.77 | Good all-round (weakest 73.7%) over 319 mid-length frames. One woman with long bright red hair, in a grey crop top and brown shorts, dancing and posing in a room — hands |
| 15 | 16 | video354 | 87.80% | 533 | 533/533 (100.0%) | 401/533 (75.2%) | 470/533 (88.2%) | Miss Anjela | 17.81 | Good all-round (weakest 75.2%) over 533 mid-length frames. - Single woman standing in a pool, yellow two-piece, flowers in curly hair. Posing, turning, hand gestures, tu |
| 16 | 17 | video111 | 87.77% | 376 | 373/376 (99.2%) | 353/376 (93.9%) | 264/376 (70.2%) | unknown | 12.53 | Good all-round (weakest 70.2%) over 376 mid-length frames. One woman with long red hair in a striped long-sleeve top and blue overalls-style bodysuit (horror-doll costum |
| 17 | 18 | video136 | 86.70% | 223 | 222/223 (99.5%) | 223/223 (100.0%) | 135/223 (60.5%) | Monique Allen | 7.43 | Mid all-round, weakest track still over half (weakest 60.5%) over 223 mid-length frames. One woman with red braids, green top, lying on a bed on her side/stomach, face to camera, expressive face (eye |
| 18 | 19 | video217 | 85.96% | 178 | 169/178 (94.9%) | 172/178 (96.6%) | 118/178 (66.3%) | unknown | 5.99 | Mid all-round, weakest track still over half (weakest 66.3%) over 178 short frames. Single woman indoors on an orange couch, white tank top, filmed from the side/front-side: she arches her back  |
| 19 | 22 | video160 | 83.99% | 254 | 254/254 (100.0%) | 253/254 (99.6%) | 133/254 (52.4%) | hilami2 | 8.47 | Mid all-round, weakest track still over half (weakest 52.4%) over 254 mid-length frames. Single woman indoors, frontal to camera throughout, long wavy blue hair, |
| 20 | 23 | video130 | 82.63% | 380 | 379/380 (99.7%) | 373/380 (98.2%) | 190/380 (50.0%) | unknown | 12.67 | Mid all-round, weakest track still over half (weakest 50.0%) over 380 mid-length frames. One woman in a dental-clinic advertisement (Deliadental logo on screen), showing her smile to the camera: poin |
| 21 | 24 | video148 | 79.10% | 335 | 335/335 (100.0%) | 306/335 (91.3%) | 154/335 (46.0%) | unknown | 11.17 | All-round by mean, but one track is thin - check before retarget (weakest 46.0%) over 335 mid-length frames. Single woman indoors (door and colourful curtain behind her), light blue |
| 22 | 25 | video153 | 78.47% | 1917 | 1905/1917 (99.4%) | 1324/1917 (69.1%) | 1284/1917 (67.0%) | DreamThru Sinz | 63.90 | Mid all-round, weakest track still over half (weakest 67.0%) over 1917 long frames. Single woman, alone, in a living room (large TV behind her, kettlebell on the floor), wearing a pink lip-print |
| 23 | 27 | video366 | 77.23% | 448 | 448/448 (100.0%) | 365/448 (81.5%) | 225/448 (50.2%) | unknown | 14.93 | Mid all-round, weakest track still over half (weakest 50.2%) over 448 mid-length frames. - FEMALE single-subject, full-body dance in a bathroom, leopard outfit, black bonnet, holding an orange cup, a |
| 24 | 29 | video052 | 75.64% | 2154 | 2047/2154 (95.0%) | 1276/2154 (59.2%) | 1565/2154 (72.7%) | unknown | 71.81 | Mid all-round, weakest track still over half (weakest 59.2%) over 2154 long frames. One woman with long curly hair, in a pink and black lingerie-style dress, dancing in what looks like a restaur |
| 25 | 31 | video085 | 71.57% | 272 | 272/272 (100.0%) | 88/272 (32.4%) | 224/272 (82.3%) | unknown | 9.12 | All-round by mean, but one track is thin - check before retarget (weakest 32.4%) over 272 mid-length frames. One woman in a white polka-dot jumpsuit, posing and slowly turning in a room with a treadmill — front, back an |
| 26 | 33 | video140 | 71.16% | 668 | 668/668 (100.0%) | 666/668 (99.7%) | 92/668 (13.8%) | ItsWynter | 22.29 | All-round by mean, but one track is thin - check before retarget (weakest 13.8%) over 668 mid-length frames. One woman in a bathroom, facing the camera, long floral dress (pink/black), |
| 27 | 34 | video161 | 70.76% | 798 | 798/798 (100.0%) | 163/798 (20.4%) | 733/798 (91.8%) | Canelita | 26.60 | All-round by mean, but one track is thin - check before retarget (weakest 20.4%) over 798 mid-length frames. Single woman outdoors on a sunny patio/balcony in front of sliding glass |
| 28 | 35 | masturhub-109026 | 70.15% | 2781 | 2709/2781 (97.4%) | 2534/2781 (91.1%) | 610/2781 (21.9%) | unknown | 92.82 | All-round by mean, but one track is thin - check before retarget (weakest 21.9%) over 2781 long frames.  |
| 29 | 37 | video016 | 67.56% | 2154 | 2154/2154 (100.0%) | 1961/2154 (91.0%) | 251/2154 (11.7%) | unknown | 71.91 | All-round by mean, but one track is thin - check before retarget (weakest 11.7%) over 2154 long frames. One woman posing and dancing indoors in a loose grey t-shirt dress, seen mostly from the side/back, turning he |
| 30 | 38 | video089 | 67.19% | 191 | 191/191 (100.0%) | 83/191 (43.5%) | 111/191 (58.1%) | unknown | 6.52 | All-round by mean, but one track is thin - check before retarget (weakest 43.5%) over 191 short frames. One woman with blonde hair, in a red and white polka-dot crop top and red pants, dancing and turning in a bath |
| 31 | 40 | video094 | 66.81% | 230 | 229/230 (99.6%) | 44/230 (19.1%) | 188/230 (81.7%) | unknown | 7.80 | All-round by mean, but one track is thin - check before retarget (weakest 19.1%) over 230 mid-length frames. One woman with a long braid, cow-ear headband and cow face paint/filter, in a black tank top and white pants,  |
| 32 | 41 | video250 | 66.77% | 325 | 325/325 (100.0%) | 325/325 (100.0%) | 1/325 (0.3%) | Melissa Coleman | 10.83 | All-round by mean, but one track is thin - check before retarget (weakest 0.3%) over 325 mid-length frames. - Single woman, alone, indoors (room with a white door, grey walls, wood floor). Green oversized hoodie, light |
| 33 | 42 | video138 | 66.67% | 783 | 783/783 (100.0%) | 0/783 (0.0%) | 783/783 (100.0%) | IamSugar | 26.11 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 783 mid-length frames. One woman on hands and knees on a pink yoga mat, side profile, black top, |
| 34 | 43 | video011 | 66.67% | 275 | 275/275 (100.0%) | 0/275 (0.0%) | 275/275 (100.0%) | Melissa Coleman | 9.29 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 275 mid-length frames. One woman in a home gym (dumbbells, resistance bands, exercise balls, blue mat) doing bent-over dumbbell work, |
| 35 | 44 | video173 | 66.67% | 92 | 92/92 (100.0%) | 92/92 (100.0%) | 0/92 (0.0%) | unknown | 3.20 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 92 short frames. - Single woman, alone, kneeling/posing on a bed/couch, back and side to camera, looking over her |
| 36 | 146 | video133 | 3.07% | 1413 | 67/1413 (4.7%) | 63/1413 (4.5%) | 0/1413 (0.0%) | unknown | 47.11 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 1413 long frames. BACKFILL (rank 101 under the canonical spec — see fix-up note): Blender screen-recording tutorial, Snorlax soft-belly (Dylan Brooks), NOT a live subject — pose/face detections are detector hits on on-screen imagery, never a body reference. |
| 37 | 46 | video049 | 66.60% | 537 | 537/537 (100.0%) | 536/537 (99.8%) | 0/537 (0.0%) | unknown | 18.16 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 537 mid-length frames. One woman in an orange bikini bottom and blue bikini top, leaning out of a car sunroof beside a lake, posing a |
| 38 | 48 | video121 | 66.35% | 315 | 315/315 (100.0%) | 0/315 (0.0%) | 312/315 (99.0%) | unknown | 10.50 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 315 mid-length frames. One woman in a striped long-sleeve top and blue bodysuit (horror-doll costume style), dancing facing the camer |
| 39 | 50 | video371 | 66.22% | 372 | 363/372 (97.6%) | 136/372 (36.6%) | 240/372 (64.5%) | unknown | 12.40 | All-round by mean, but one track is thin - check before retarget (weakest 36.6%) over 372 mid-length frames. - FEMALE single-subject, bedroom, blue outfit, walking toward camera, turning, posing. One continuous take, no |
| 40 | 51 | video007 | 66.10% | 294 | 294/294 (100.0%) | 0/294 (0.0%) | 289/294 (98.3%) | Calypsodreamsss | 9.80 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 294 mid-length frames. One woman dancing and posing facing the camera in a bedroom (bed, shoe shelf, leopard-print curtain), wearing  |
| 41 | 52 | video145 | 65.98% | 193 | 193/193 (100.0%) | 3/193 (1.6%) | 186/193 (96.4%) | jaylapage | 6.46 | All-round by mean, but one track is thin - check before retarget (weakest 1.6%) over 193 short frames. Two women, clothed throughout, in a hotel bedroom beside a bed. One woman (long pink hair, grey top, beige leg |
| 42 | 53 | video141 | 64.70% | 2353 | 1783/2353 (75.8%) | 1186/2353 (50.4%) | 1598/2353 (67.9%) | Krisavia Curry | 78.43 | Mid all-round, weakest track still over half (weakest 50.4%) over 2353 long frames. Baking a chocolate cake, mixed shots: close-ups of hands pouring liquid |
| 43 | 60 | video150 | 61.57% | 373 | 316/373 (84.7%) | 0/373 (0.0%) | 373/373 (100.0%) | Joan Matah | 12.48 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 373 mid-length frames. Single woman, seated in a salon chair, filming herself in a mirror with a phone |
| 44 | 61 | video046 | 61.35% | 207 | 200/207 (96.6%) | 112/207 (54.1%) | 69/207 (33.3%) | unknown | 6.90 | All-round by mean, but one track is thin - check before retarget (weakest 33.3%) over 207 mid-length frames. One woman with reddish curly hair in a red tank top and black shorts, indoors by a white door, with on-screen  |
| 45 | 62 | video059 | 61.33% | 450 | 450/450 (100.0%) | 0/450 (0.0%) | 378/450 (84.0%) | unknown | 15.14 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 450 mid-length frames. One woman with long braids, in a light blue cropped zip top, pink shorts and red shoes, dancing in a living ro |
| 46 | 65 | video132 | 59.83% | 512 | 512/512 (100.0%) | 0/512 (0.0%) | 407/512 (79.5%) | Charity Jacob Fitness | 17.07 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 512 mid-length frames.  |
| 47 | 68 | video045 | 58.01% | 381 | 381/381 (100.0%) | 17/381 (4.5%) | 265/381 (69.5%) | unknown | 12.70 | All-round by mean, but one track is thin - check before retarget (weakest 4.5%) over 381 mid-length frames. One woman in a white long-sleeve mini dress, hair in two buns, wearing sunglasses, dancing in a living room (s |
| 48 | 69 | video017 | 56.53% | 1739 | 1730/1739 (99.5%) | 184/1739 (10.6%) | 1035/1739 (59.5%) | unknown | 57.97 | All-round by mean, but one track is thin - check before retarget (weakest 10.6%) over 1739 long frames. One woman on the floor indoors (tiled floor, window with curtains) in a hands-and-knees / crouched stretch, he |
| 49 | 72 | video155 | 55.33% | 15256 | 15032/15256 (98.5%) | 840/15256 (5.5%) | 9453/15256 (62.0%) | unknown | 127.13 | All-round by mean, but one track is thin - check before retarget (weakest 5.5%) over 15256 long frames.  |
| 50 | 74 | video023 | 55.27% | 307 | 307/307 (100.0%) | 0/307 (0.0%) | 202/307 (65.8%) | unknown | 12.76 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 307 mid-length frames. One woman doing a standing leg stretch in a doorway indoors, wearing a white top and dark patterned pants: one |
| 51 | 76 | video137 | 54.76% | 182 | 182/182 (100.0%) | 0/182 (0.0%) | 117/182 (64.3%) | jaylapage | 6.08 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 182 short frames. Two women facing each other in a hallway, dancing with hip motion, side profile to camera; blue romper left, r |
| 52 | 77 | video142 | 54.05% | 486 | 474/486 (97.5%) | 0/486 (0.0%) | 314/486 (64.6%) | unknown | 16.20 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 486 mid-length frames. One woman in purple shorts and a dark top, kneeling on a mat in a gym beside an exercise bike, doing a right-s |
| 53 | 79 | video026 | 52.17% | 823 | 812/823 (98.7%) | 38/823 (4.6%) | 438/823 (53.2%) | unknown | 27.59 | All-round by mean, but one track is thin - check before retarget (weakest 4.6%) over 823 mid-length frames. GROUP VIDEO — two women dancing indoors (wooden floor, doorway, bottled water packs). Front/lead woman in a bl |
| 54 | 82 | video013 | 49.33% | 1319 | 1218/1319 (92.3%) | 65/1319 (4.9%) | 669/1319 (50.7%) | Daphaney Ramera | 43.97 | All-round by mean, but one track is thin - check before retarget (weakest 4.9%) over 1319 long frames. Close rear view of one woman dancing indoors, wearing a white tank top, with a towel wrapped on her head. The  |
| 55 | 83 | video368 | 49.22% | 661 | 661/661 (100.0%) | 102/661 (15.4%) | 213/661 (32.2%) | unknown | 22.03 | All-round by mean, but one track is thin - check before retarget (weakest 15.4%) over 661 mid-length frames. - FEMALE single-subject, gym dumbbell squat + overhead press, front camera then back camera, purple gym equipm |
| 56 | 84 | video124 | 48.93% | 812 | 809/812 (99.6%) | 0/812 (0.0%) | 383/812 (47.2%) | unknown | 27.07 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 812 mid-length frames. Behind the scenes in a photo studio: a woman with long curly red hair in a black outfit and heels posing on a  |
| 57 | 85 | video048 | 48.58% | 1393 | 990/1393 (71.1%) | 710/1393 (51.0%) | 330/1393 (23.7%) | unknown | 46.55 | All-round by mean, but one track is thin - check before retarget (weakest 23.7%) over 1393 long frames. One woman with red curly hair, in a white T-shirt and light-coloured underwear, dancing in a bedroom with purp |
| 58 | 91 | video131 | 47.81% | 366 | 277/366 (75.7%) | 216/366 (59.0%) | 32/366 (8.7%) | Barli Banks | 12.21 | All-round by mean, but one track is thin - check before retarget (weakest 8.7%) over 366 mid-length frames.  |
| 59 | 94 | video169 | 46.76% | 452 | 452/452 (100.0%) | 0/452 (0.0%) | 182/452 (40.3%) | Tahilah Carroll Carroll | 15.07 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 452 mid-length frames. Single woman in a gym (red beams, mirrors, punching bags behind her), dark long-sleeve top, light blue shorts, |
| 60 | 96 | video375 | 45.91% | 1879 | 1877/1879 (99.9%) | 0/1879 (0.0%) | 711/1879 (37.8%) | unknown | 62.76 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 1879 long frames. - FEMALE single-subject, living-room dance, mostly back-to-camera, turning, hip movement, long hair, 62.76 s.  |
| 61 | 97 | video329 | 44.27% | 1268 | 1254/1268 (98.9%) | 0/1268 (0.0%) | 430/1268 (33.9%) | unknown | 5.97 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 1268 long frames. Same woman throughout (black tee, grey leggings, cap), six shots in one gym session: |
| 62 | 98 | video112 | 43.48% | 588 | 525/588 (89.3%) | 58/588 (9.9%) | 184/588 (31.3%) | unknown | 19.60 | All-round by mean, but one track is thin - check before retarget (weakest 9.9%) over 588 mid-length frames. One woman with heavily tattooed legs in a black long-sleeve top and red shorts, dancing in a room with her bac |
| 63 | 100 | video363 | 42.29% | 491 | 320/491 (65.2%) | 53/491 (10.8%) | 250/491 (50.9%) | unknown | 19.73 | All-round by mean, but one track is thin - check before retarget (weakest 10.8%) over 491 mid-length frames. - TWO SEGMENTS. Segment A (frames 0 to ~182): FEMALE single-subject posing/turning indoors, black top and patt |
| 64 | 101 | video128 | 40.27% | 351 | 256/351 (72.9%) | 135/351 (38.5%) | 33/351 (9.4%) | unknown | 11.71 | All-round by mean, but one track is thin - check before retarget (weakest 9.4%) over 351 mid-length frames. One woman in a light t-shirt and light shorts dancing in a dim bedroom with shifting coloured LED lighting, tu |
| 65 | 102 | video144 | 39.86% | 1343 | 1323/1343 (98.5%) | 0/1343 (0.0%) | 283/1343 (21.1%) | Inari Kira | 44.77 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 1343 long frames. One woman alone in a blue-lit living room, dancing around a standing dance pole to music. She wears a long-sle |
| 66 | 103 | video012 | 39.49% | 4857 | 4780/4857 (98.4%) | 94/4857 (1.9%) | 880/4857 (18.1%) | Daphaney Ramera | 161.90 | All-round by mean, but one track is thin - check before retarget (weakest 1.9%) over 4857 long frames. One woman on a pink mat indoors (living room, marble-look floor) doing an inverted pose: the clip opens with h |
| 67 | 104 | video135 | 39.32% | 691 | 691/691 (100.0%) | 0/691 (0.0%) | 124/691 (17.9%) | Fit With Marylyn | 23.03 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 691 mid-length frames. One woman in a blue top and shorts on a bright green mat in a living room, demonstrating different arching var |
| 68 | 106 | video164 | 38.23% | 1770 | 1770/1770 (100.0%) | 0/1770 (0.0%) | 260/1770 (14.7%) | unknown | 59.14 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 1770 long frames. - Single woman, alone, rear view, standing/bouncing on a mini-trampoline in a pink-walled room, stepping and s |
| 69 | 107 | video384 | 37.90% | 299 | 209/299 (69.9%) | 0/299 (0.0%) | 131/299 (43.8%) | unknown | 9.97 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 299 mid-length frames. On-screen text throughout: "Winter Arc Loading...". One woman (same person across person segments, by outfit/r |
| 70 | 110 | video032 | 37.19% | 614 | 609/614 (99.2%) | 0/614 (0.0%) | 76/614 (12.4%) | unknown | 25.59 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 614 mid-length frames. One woman in a navy short-sleeve top and teal shorts, across two scenes with on-screen text 'It's Monday!' thr |
| 71 | 111 | video054 | 36.74% | 450 | 448/450 (99.6%) | 0/450 (0.0%) | 48/450 (10.7%) | unknown | 15.14 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 450 mid-length frames. One woman in light-coloured swimwear, bent forward at the waist with hands on the floor in a hallway in front  |
| 72 | 114 | video008 | 35.98% | 781 | 781/781 (100.0%) | 0/781 (0.0%) | 62/781 (7.9%) | Sasha Yogasha | 26.22 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 781 mid-length frames. One woman doing a long yoga-style stretch on a mat indoors (window blinds, plant, wooden floor), wearing a whi |
| 73 | 115 | video218 | 35.05% | 1588 | 1537/1588 (96.8%) | 22/1588 (1.4%) | 111/1588 (7.0%) | unknown | 52.93 | All-round by mean, but one track is thin - check before retarget (weakest 1.4%) over 1588 long frames. Single woman in a gym, full body, patterned sports top, black leggings, workout gloves, long braids. The camer |
| 74 | 116 | video166 | 34.38% | 574 | 488/574 (85.0%) | 16/574 (2.8%) | 88/574 (15.3%) | unknown | 19.20 | All-round by mean, but one track is thin - check before retarget (weakest 2.8%) over 574 mid-length frames. - Single woman, alone, bent-over on dip bars in a pink-walled room (large speaker, disco lights), hip movement |
| 75 | 117 | video051 | 33.89% | 3053 | 2614/3053 (85.6%) | 10/3053 (0.3%) | 480/3053 (15.7%) | unknown | 101.93 | All-round by mean, but one track is thin - check before retarget (weakest 0.3%) over 3053 long frames. A compilation of several short back-view dance clips of different women in swimwear/lingerie-style outfits, in |
| 76 | 118 | video362 | 33.87% | 748 | 397/748 (53.1%) | 8/748 (1.1%) | 355/748 (47.5%) | unknown | 29.95 | All-round by mean, but one track is thin - check before retarget (weakest 1.1%) over 748 mid-length frames. - FEMALE single-subject, indoor club/bar, bent-over back-to-camera posing then standing facing camera and walk |
| 77 | 119 | video365 | 33.57% | 556 | 535/556 (96.2%) | 0/556 (0.0%) | 25/556 (4.5%) | unknown | 18.83 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 556 mid-length frames. - FEMALE single-subject, stage/club pole area, crouched and kneeling back-to-camera posing, turning, squatting |
| 78 | 120 | video152 | 33.49% | 210 | 207/210 (98.6%) | 4/210 (1.9%) | 0/210 (0.0%) | Mercedes Demon | 7.00 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 210 mid-length frames. Single woman in a gym, back to camera throughout, dark long-sleeve top and dark |
| 79 | 122 | video113 | 33.33% | 355 | 355/355 (100.0%) | 0/355 (0.0%) | 0/355 (0.0%) | unknown | 11.83 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 355 mid-length frames. One woman on a mat in a room holding a static extended spine stretch (child's-pose-like: arms stretched forwar |
| 80 | 123 | video374 | 33.33% | 233 | 226/233 (97.0%) | 5/233 (2.1%) | 2/233 (0.9%) | unknown | 7.89 | All-round by mean, but one track is thin - check before retarget (weakest 0.9%) over 233 mid-length frames. - FEMALE single-subject, axe throwing venue, striped top, beige pants, back-to-camera throw at target, then wa |
| 81 | 124 | video369 | 33.33% | 184 | 184/184 (100.0%) | 0/184 (0.0%) | 0/184 (0.0%) | unknown | 6.13 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 184 short frames. - FEMALE single-subject, back-to-camera squat hold indoors, on-screen text about training 30 minutes 3-5x a we |
| 82 | 126 | video126 | 33.02% | 107 | 104/107 (97.2%) | 0/107 (0.0%) | 2/107 (1.9%) | unknown | 3.57 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 107 short frames. One woman in a black swimsuit crouching on a sandy beach, seen from behind, with a young child beside her play |
| 83 | 127 | video041 | 32.98% | 953 | 454/953 (47.6%) | 45/953 (4.7%) | 444/953 (46.6%) | unknown | 31.90 | All-round by mean, but one track is thin - check before retarget (weakest 4.7%) over 953 mid-length frames. One tattooed woman in white swimwear outdoors against a green foliage wall with a neon sign, filmed close and  |
| 84 | 128 | video006 | 32.90% | 1920 | 1874/1920 (97.6%) | 3/1920 (0.2%) | 18/1920 (0.9%) | Daphaney Ramera | 64.00 | All-round by mean, but one track is thin - check before retarget (weakest 0.2%) over 1920 long frames. One woman dancing in a gym/studio (GTX sign, exercise mat on a wooden floor), orange t-shirt and white knee-hi |
| 85 | 129 | video030 | 32.43% | 7030 | 5836/7030 (83.0%) | 106/7030 (1.5%) | 898/7030 (12.8%) | unknown | 234.33 | All-round by mean, but one track is thin - check before retarget (weakest 1.5%) over 7030 long frames. One woman with braids in a black hoodie and pink patterned pants grocery shopping in a supermarket produce sec |
| 86 | 130 | video031 | 32.02% | 406 | 232/406 (57.1%) | 0/406 (0.0%) | 158/406 (38.9%) | unknown | 13.56 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 406 mid-length frames. One woman in a blue bikini standing in a shallow river pool at the base of a waterfall, surrounded by trees. S |
| 87 | 131 | video163 | 31.10% | 837 | 757/837 (90.4%) | 3/837 (0.4%) | 21/837 (2.5%) | unknown | 33.55 | All-round by mean, but one track is thin - check before retarget (weakest 0.4%) over 837 mid-length frames. - Single woman, alone, in a garage (garage door, pink side wall, treadmill/elliptical in background), bent-ove |
| 88 | 132 | video057 | 30.85% | 255 | 236/255 (92.5%) | 0/255 (0.0%) | 0/255 (0.0%) | unknown | 8.63 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 255 mid-length frames. One woman with long dark hair and a tattooed arm, in a black and white bodysuit, dancing and posing indoors by |
| 89 | 134 | video172 | 30.25% | 529 | 278/529 (52.5%) | 53/529 (10.0%) | 149/529 (28.2%) | unknown | 17.63 | All-round by mean, but one track is thin - check before retarget (weakest 10.0%) over 529 mid-length frames. - Single woman, alone, mirror selfie indoors (doorframe, light switch, patterned rug and |
| 90 | 135 | video040 | 30.22% | 428 | 364/428 (85.0%) | 22/428 (5.1%) | 2/428 (0.5%) | unknown | 14.29 | All-round by mean, but one track is thin - check before retarget (weakest 0.5%) over 428 mid-length frames. One blonde woman in a pink heart-print long-sleeve outfit, bent forward with her back to a low camera indoors, |
| 91 | 136 | video033 | 29.03% | 6182 | 3563/6182 (57.6%) | 226/6182 (3.7%) | 1594/6182 (25.8%) | Sariah Brown | 206.14 | All-round by mean, but one track is thin - check before retarget (weakest 3.7%) over 6182 long frames. One woman in a white unicorn onesie (hood with horn and ears, tie-dye belly patch) in a garage at dusk, static |
| 92 | 137 | video171 | 28.92% | 468 | 229/468 (48.9%) | 45/468 (9.6%) | 132/468 (28.2%) | unknown | 15.67 | All-round by mean, but one track is thin - check before retarget (weakest 9.6%) over 468 mid-length frames. Frame checks: frames/check1.jpg (frame 0), check2.jpg (117), |
| 93 | 138 | video159 | 28.89% | 555 | 447/555 (80.5%) | 8/555 (1.4%) | 26/555 (4.7%) | Calypsodreamsss | 18.52 | All-round by mean, but one track is thin - check before retarget (weakest 1.4%) over 555 mid-length frames. Full-body dance in a living room, single lead woman in a pink long-sleeve |
| 94 | 139 | video047 | 28.36% | 939 | 348/939 (37.1%) | 1/939 (0.1%) | 450/939 (47.9%) | unknown | 31.33 | All-round by mean, but one track is thin - check before retarget (weakest 0.1%) over 939 mid-length frames. One woman in a colourful patterned outfit and a black head covering, on hands and knees on a blue rug in a pin |
| 95 | 140 | video042 | 28.12% | 672 | 565/672 (84.1%) | 2/672 (0.3%) | 0/672 (0.0%) | unknown | 11.20 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 672 mid-length frames. Group video, lead subject only: a woman in a white top and patterned shorts bent over a bed with her back to t |
| 96 | 141 | video146 | 26.33% | 1223 | 667/1223 (54.5%) | 25/1223 (2.0%) | 274/1223 (22.4%) | unknown | 40.77 | All-round by mean, but one track is thin - check before retarget (weakest 2.0%) over 1223 long frames. Group video — pose/face tracks are lead-subject-only, as with group video 4; |
| 97 | 142 | video035 | 24.46% | 1240 | 863/1240 (69.6%) | 31/1240 (2.5%) | 16/1240 (1.3%) | unknown | 41.33 | All-round by mean, but one track is thin - check before retarget (weakest 1.3%) over 1240 long frames. One woman dancing with her back to the camera in a bedroom (bed with patterned cover, wall lamps visible), fil |
| 98 | 143 | video099 | 24.03% | 1544 | 985/1544 (63.8%) | 3/1544 (0.2%) | 125/1544 (8.1%) | unknown | 51.47 | All-round by mean, but one track is thin - check before retarget (weakest 0.2%) over 1544 long frames. One woman in a white top and light-coloured shorts, filmed close from behind, dancing with rhythmic hip moveme |
| 99 | 144 | video119 | 16.67% | 300 | 150/300 (50.0%) | 0/300 (0.0%) | 0/300 (0.0%) | unknown | 10.00 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 300 mid-length frames. One woman filmed close from behind, wearing a jack-o'-lantern pumpkin head covering, a colourful bikini top an |
| 100 | 145 | video134 | 5.30% | 1617 | 232/1617 (14.3%) | 0/1617 (0.0%) | 25/1617 (1.6%) | unknown | 53.94 | All-round by mean, but one track is thin - check before retarget (weakest 0.0%) over 1617 long frames.  |

Below the cut (all-round pool, not in the 100): raw rank 147 — video120 (score 0.00%, 211 frames) — the fill stopped at 100 before reaching it. video133 (raw 146, score 3.07%, 1413 frames) was below the cut in Step 1 but entered the 100 in the 2026-11-05 fix-up as the rank-101 backfill for the dropped duplicate video44 (rank 36). Every other pool clip is either in the 100, capped out (below), or duplicate-dropped (below).

## Face-specialists — top 15 by face coverage

Excluded from the all-round 100 because their own REPORTs say the pose rows are close-up extrapolation / not usable body data. Sorted by face% desc, then face detected frames desc. Face peaks are from the folder's motion-notes (expression/peaks fields) where present on disk; '—' means no peaks field was on disk for that folder.

| # | Folder | Face det/total | Face% | Pose | Hands | Frames | Creator | Face peak | Evidence |
|---:|---|---|---:|---:|---:|---:|---|---|---|
| 1 | video332 | 1568/1568 | 100.0% | 100.0% | 77.7% | 1568 | unknown | — | REPORT: reclined face selfie; 'pose rows are close-up extrapolation, NOT usable body data'. |
| 2 | video328 | 1251/1251 | 100.0% | 100.0% | 6.2% | 1251 | unknown | — | REPORT label: FACE-ONLY + CLOSE-CROP; 'pose rows below the head are close-up extrapolation'. |
| 3 | video156 | 724/724 | 100.0% | 100.0% | 6.2% | 724 | unknown | — | REPORT: extreme face close-up; 'NOT a body/pose reference (no body in view)'. |
| 4 | video215 | 583/583 | 100.0% | 100.0% | 0.0% | 583 | unknown | — | REPORT: head-and-shoulders selfie; 'no body below' phrasing on disk. |
| 5 | video373 | 538/538 | 100.0% | 99.6% | 0.0% | 538 | unknown | mouthPucker 0.97 @f53 | REPORT: face close-up talking; 'Hands OUT OF FRAME (0/538). Body NOT in frame'. Duplicate folder video387 holds the same reel. |
| 6 | video143 | 457/457 | 100.0% | 99.6% | 1.3% | 457 | cristongue22 | — | REPORT: extreme close-up, head and shoulders filling the frame; face-expression clip, not a body clip. |
| 7 | video168 | 431/431 | 100.0% | 100.0% | 0.0% | 431 | Ahegao | — | REPORT: head-and-shoulders selfie close-up; 'not a body clip' phrasing on disk. |
| 8 | video158 | 298/298 | 100.0% | 92.3% | 0.0% | 298 | cristongue22 | — | REPORT: head-and-shoulders close-up; 'not a body clip' phrasing on disk. |
| 9 | video149 | 231/231 | 100.0% | 100.0% | 32.0% | 231 | SexyBaka Cosplays | — | REPORT: head-and-shoulders selfie close-up; 'a face-expression / talking clip, not a body clip'. |
| 10 | video361 | 188/188 | 100.0% | 100.0% | 2.7% | 188 | unknown | browInnerUp 0.99 @f133 | REPORT: head-and-shoulders selfie; 'Body below chest NOT in frame'. |
| 11 | video147 | 173/173 | 100.0% | 100.0% | 9.2% | 173 | Girls black sweet | — | REPORT: head-and-shoulders selfie close-up; 'not a body clip' phrasing on disk. |
| 12 | video211 | 165/165 | 100.0% | 100.0% | 0.0% | 165 | unknown | — | REPORT: car head-and-shoulders selfie; 'no body below' phrasing on disk. |
| 13 | video216 | 148/148 | 100.0% | 100.0% | 59.5% | 148 | unknown | — | REPORT: head-and-shoulders selfie; 'no body below the chest in frame'. |
| 14 | video213 | 128/128 | 100.0% | 100.0% | 93.0% | 128 | unknown | — | REPORT: head-and-shoulders selfie; 'no body below the chest in frame'. |
| 15 | video157 | 445/451 | 98.7% | 100.0% | 0.0% | 451 | Barli Banks | — | REPORT: head-and-shoulders close-up; 'face clip, not a body clip' phrasing on disk. |

### Face-specialists below the top-15 cut (same exclusion, lower face coverage)

| Folder | Face det/total | Face% | Pose | Hands | Frames | Creator | Face peak | Evidence |
|---|---|---:|---:|---:|---:|---|---|---|
| video170 | 403/411 | 98.0% | 99.0% | 0.0% | 411 | Elisa Fonseca | — | REPORT: cropped close-up; below-shoulder landmarks are extrapolations, not measurements; hands out of frame. |
| video162 | 457/485 | 94.2% | 97.5% | 6.8% | 485 | cristongue22 | — | REPORT: extreme face-only close-up throughout; 'the body below the head is never in frame'. |
| video154 | 1227/1321 | 92.9% | 94.5% | 4.3% | 1321 | unknown | — | REPORT: selfie framing, head + upper torso only; 'NOT a body/pose reference'. |
| video330 | 154/178 | 86.5% | 97.8% | 0.0% | 178 | unknown | — | REPORT: extreme face-only close-up selfie; 'pose rows are close-up extrapolation, not usable body data'. |
| video378 | 300/468 | 64.1% | 100.0% | 17.7% | 468 | unknown | mouthSmileRight 0.94 | REPORT: head-and-shoulders selfie; hip landmarks EXTRAPOLATED in this crop; body below shoulders NOT MEASURABLE. Shares reel ID 1410348454540184 with video364 on disk (counts differ) - verify in Step 2. |
| video364 | 294/468 | 62.8% | 100.0% | 25.9% | 468 | unknown | mouthSmileRight 0.93 @f56 | REPORT: head-and-shoulders indoors (pizza-dog eating; oral bite/chew). Shares reel ID 1410348454540184 with video378 on disk (counts differ) - verify in Step 2. |
| video214 | 0/334 | 0.0% | 99.4% | 0.0% | 334 | unknown | — | REPORT: EXTREME face close-up filling the whole frame (face track 0/334: pink chin/jaw mask occludes the lower face). |

Notes: video387 is the duplicate folder of video373 (same reel 1557688869716926, identical counts) and is not ranked separately. video364 and video378 both carry reel ID 1410348454540184 on disk but with different counts and different REPORT content — Step 2 must verify whether that ID is shared or misrecorded before treating them as one clip. video214 is a face close-up whose face track is 0/334 because a pink chin/jaw mask occludes the lower face; it is listed for completeness, not as face coverage.

## Creator-diversity cap — accounting

Final creator counts in the 100: {"unknown": 69, "Miss Anjela": 4, "Daphaney Ramera": 3, "Mercedes Demon": 2, "Melissa Coleman": 2, "Calypsodreamsss": 2, "jaylapage": 2, "Miyah Tucker": 1, "Monique Allen": 1, "hilami2": 1, "DreamThru Sinz": 1, "ItsWynter": 1, "Canelita": 1, "IamSugar": 1, "Krisavia Curry": 1, "Joan Matah": 1, "Charity Jacob Fitness": 1, "Barli Banks": 1, "Tahilah Carroll Carroll": 1, "Inari Kira": 1, "Fit With Marylyn": 1, "Sasha Yogasha": 1, "Sariah Brown": 1}. Only **Miss Anjela** hit the cap of 4. Kept Anjela clips: video301 (rank 1, 100.00%), video295 (rank 6, 94.20%), video341 (rank 8, 92.98%), video354 (rank 15, 87.80%). Every other known creator has ≤3 in the 100 (Daphaney Ramera 3, Mercedes Demon 2, Melissa Coleman 2, Calypsodreamsss 2, jaylapage 2, the rest 1 each). **69 of the 100 are creator `unknown`** — uncapped, because no creator is recorded on disk for them; if the coordinator wants unknown-creator clips capped too, that needs a rule decision (the sibling ranking in this same directory caps owner-unrecorded at 8 — see divergence note below).

Capped out during the fill (Miss Anjela clips that would otherwise have ranked, in pool order — all 39 dropped, backfilled from the next-ranked clips):

| Folder | Raw rank | Score | Frames |
|---|---:|---:|---:|
| video322 | 20 | 85.64% | 202 |
| video256 | 21 | 84.49% | 434 |
| video336 | 26 | 78.12% | 390 |
| video246 | 30 | 72.00% | 250 |
| video359 | 32 | 71.17% | 237 |
| video360 | 36 | 68.48% | 275 |
| video277 | 39 | 67.15% | 139 |
| video316 | 47 | 66.36% | 322 |
| video183 | 49 | 66.29% | 352 |
| video349 | 54 | 63.96% | 357 |
| video268 | 55 | 63.84% | 271 |
| video353 | 56 | 63.24% | 136 |
| video271 | 57 | 62.63% | 231 |
| video326 | 58 | 62.30% | 313 |
| video355 | 59 | 62.30% | 244 |
| video352 | 63 | 60.64% | 238 |
| video251 | 64 | 60.06% | 545 |
| video259 | 66 | 58.63% | 166 |
| video347 | 67 | 58.55% | 312 |
| video238 | 70 | 55.83% | 203 |
| video282 | 71 | 55.43% | 273 |
| video306 | 73 | 55.30% | 308 |
| video249 | 75 | 55.02% | 309 |
| video240 | 78 | 53.74% | 214 |
| video201 | 80 | 52.05% | 383 |
| video285 | 81 | 50.18% | 190 |
| video351 | 86 | 48.38% | 288 |
| video227 | 87 | 48.35% | 728 |
| video327 | 88 | 48.24% | 199 |
| video320 | 89 | 48.15% | 3038 |
| video292 | 90 | 47.94% | 162 |
| video233 | 93 | 47.08% | 456 |
| video196 | 95 | 46.27% | 420 |
| video179 | 99 | 42.36% | 336 |
| video325 | 105 | 38.80% | 1262 |
| video234 | 108 | 37.72% | 327 |
| video279 | 112 | 36.67% | 190 |
| video313 | 113 | 36.28% | 385 |
| video342 | 121 | 33.39% | 554 |

## Duplicate-reel accounting

8 duplicate reel groups exist among the 170 scored folders. 6 dropped out during the fill (kept folder shown):

| Dropped folder | Raw rank | Score | Reel | Kept folder |
|---|---:|---:|---|---|
| video386 | 6 | 96.23% | 4906840122883481 | video372 |
| video380 | 28 | 76.64% | 1109673922045884 | video366 |
| video382 | 92 | 47.78% | 1421948686271666 | video368 |
| video370 | 109 | 37.35% | 2244926882737722 | video384 |
| video383 | 125 | 33.33% | 1983113892608936 | video369 |
| video388 | 133 | 30.62% | 1092520250427696 | video374 |

Remaining 2 groups did not affect the all-round fill: video373/video387 (same reel, both face-specialists — 373 kept as the specialist primary, 387 listed as its duplicate) and video364/video378 (shared reel ID 1410348454540184 on disk with differing counts/content — both face-specialists, flagged for Step 2 verification).

A 9th duplicate group was found in Step 2, not by reel ID (video44 carries none): video44/video173 are the SAME FILE byte for byte (v44.mp4 and v173.mp4 both 735,155 B, SHA-256 `25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842`). Step 1 ranked them as two clips (ranks 35 and 36, both 66.67%). Fix-up 2026-11-05: video44 dropped, video173 kept (rank 35, reel `1338301478279506`), backfilled with video133 (rank 101, raw 146) at rank 36.

## UNKNOWN / excluded folders (145)

No tracking CSVs in the folder, so no detected counts can be determined. Not guessed, not ranked.

### Failed downloads — 140 folders (FAILED.md on disk, no tracking CSVs)

video165, video167, video174, video175, video176, video177, video178, video180, video181, video182, video184, video185, video186, video187, video188, video189, video190, video191, video192, video193, video194, video195, video197, video198, video199, video200, video202, video203, video204, video205, video206, video207, video208, video209, video210, video212, video219, video220, video221, video222, video223, video224, video225, video226, video228, video229, video230, video231, video232, video235, video236, video237, video239, video241, video242, video243, video244, video245, video247, video248, video252, video253, video254, video255, video257, video258, video260, video261, video262, video263, video264, video265, video266, video267, video269, video270, video272, video273, video274, video275, video276, video278, video280, video281, video283, video284, video286, video287, video288, video289, video290, video291, video293, video294, video296, video297, video298, video299, video300, video302, video303, video304, video305, video307, video308, video309, video310, video311, video312, video314, video315, video317, video318, video319, video321, video323, video324, video334, video335, video337, video338, video339, video340, video343, video344, video345, video346, video348, video350, video356, video357, video358, video376, video377, video379, video381, video385, video389, video390, video391

### Claimed, not yet tracked — 5 folders (CLAIM.txt only; these appeared during this scan)

video392, video393, video394, video395, video396

## Loose top-level clips — partial, NOT ranked (82)

Pose CSV only at top level, sampled tracking; face/hands exist only as 10 fps samples in `face-mocap/` (sampled rates shown where a summary exists). Full-frame detected counts cannot be determined at parity, so these are UNKNOWN for this ranking. Pose counts below ARE measured from the loose pose CSV's `detected` column.

| Stem | Pose det/total (sampled) | Face-mocap sampled rates |
|---|---|---|
| group-dance-step | 293/300 (97.7%) | sampled face=0.0 hands=0.075 pose=0.985 sampled_frames=200 |
| hip-glute-front-makyia | 189/189 (100.0%) | sampled face=0.0 hands=0.0 pose=1.0 sampled_frames=126 |
| hip-openers-aida | 1138/1138 (100.0%) | sampled face=0.0 hands=0.369 pose=1.0 sampled_frames=759 |
| mocap-jiggle-calypso | 128/130 (98.5%) | sampled face=0.874 hands=0.621 pose=0.989 sampled_frames=87 |
| spine-stretch-tasha | 432/432 (100.0%) | sampled face=0.0 hands=0.681 pose=1.0 sampled_frames=288 |
| v09-calypso-hampton | 271/271 (100.0%) | sampled face=0.58 hands=0.972 pose=1.0 sampled_frames=181 |
| v10-tahilah | 139/142 (97.9%) | sampled face=0.0 hands=0.916 pose=0.979 sampled_frames=95 |
| v100 | 201/201 (100.0%) | sampled face=0.993 hands=0.776 pose=1.0 sampled_frames=134 |
| v101 | 378/379 (99.7%) | sampled face=0.0 hands=0.285 pose=1.0 sampled_frames=253 |
| v102 | 709/709 (100.0%) | sampled face=0.0 hands=0.812 pose=0.998 sampled_frames=473 |
| v103 | 136/136 (100.0%) | sampled face=0.0 hands=0.473 pose=1.0 sampled_frames=91 |
| v104 | 680/856 (79.4%) | sampled face=0.018 hands=0.471 pose=0.807 sampled_frames=571 |
| v105 | 173/173 (100.0%) | sampled face=0.965 hands=0.965 pose=1.0 sampled_frames=115 |
| v106 | 234/234 (100.0%) | sampled face=0.0 hands=0.0 pose=1.0 sampled_frames=156 |
| v107 | 527/653 (80.7%) | sampled face=0.138 hands=0.11 pose=0.771 sampled_frames=436 |
| v108 | 109/109 (100.0%) | sampled face=0.959 hands=1.0 pose=1.0 sampled_frames=73 |
| v109 | 667/672 (99.3%) | sampled face=0.002 hands=0.051 pose=0.991 sampled_frames=448 |
| v110 | 146/146 (100.0%) | sampled face=0.722 hands=0.268 pose=1.0 sampled_frames=97 |
| v114 | 385/386 (99.7%) | sampled face=0.074 hands=0.597 pose=0.996 sampled_frames=258 |
| v115 | 124/133 (93.2%) | sampled face=0.371 hands=0.382 pose=0.933 sampled_frames=89 |
| v116 | 226/226 (100.0%) | sampled face=0.424 hands=1.0 pose=1.0 sampled_frames=151 |
| v117 | 135/135 (100.0%) | sampled face=0.989 hands=0.844 pose=1.0 sampled_frames=90 |
| v118 | 160/292 (54.8%) | sampled face=0.005 hands=0.021 pose=0.605 sampled_frames=195 |
| v122 | 198/199 (99.5%) | sampled face=0.955 hands=0.714 pose=0.992 sampled_frames=133 |
| v123 | 211/261 (80.8%) | sampled face=0.0 hands=0.006 pose=0.874 sampled_frames=174 |
| v125 | 1069/1120 (95.4%) | sampled face=0.829 hands=0.497 pose=0.95 sampled_frames=747 |
| v127 | 198/198 (100.0%) | sampled face=0.53 hands=0.879 pose=1.0 sampled_frames=132 |
| v129 | 250/450 (55.6%) | sampled face=0.003 hands=0.05 pose=0.603 sampled_frames=300 |
| v14-tatiana | 91/91 (100.0%) | sampled face=0.557 hands=0.557 pose=1.0 sampled_frames=61 |
| v15 | 133/154 (86.4%) | sampled face=0.0 hands=0.01 pose=0.874 sampled_frames=103 |
| v18 | 916/916 (100.0%) | sampled face=1.0 hands=0.26 pose=1.0 sampled_frames=611 |
| v19 | 188/195 (96.4%) | sampled face=0.269 hands=0.731 pose=0.962 sampled_frames=130 |
| v20 | 338/339 (99.7%) | sampled face=0.066 hands=0.942 pose=1.0 sampled_frames=226 |
| v21 | 233/233 (100.0%) | sampled face=0.0 hands=0.5 pose=1.0 sampled_frames=156 |
| v22 | 2500/2553 (97.9%) | sampled face=0.936 hands=0.388 pose=0.977 sampled_frames=1702 |
| v24 | 434/880 (49.3%) | sampled face=0.38 hands=0.426 pose=0.47 sampled_frames=587 |
| v25 | 164/164 (100.0%) | sampled face=0.0 hands=0.0 pose=1.0 sampled_frames=109 |
| v28 | 2022/2688 (75.2%) | sampled face=0.021 hands=0.469 pose=0.702 sampled_frames=1792 |
| v36 | 534/555 (96.2%) | sampled face=0.0 hands=0.0 pose=0.954 sampled_frames=370 |
| v37 | 128/128 (100.0%) | sampled face=0.0 hands=0.012 pose=1.0 sampled_frames=86 |
| v38 | 225/225 (100.0%) | sampled face=0.0 hands=0.973 pose=1.0 sampled_frames=150 |
| v39 | 104/105 (99.0%) | sampled face=0.857 hands=0.8 pose=0.986 sampled_frames=70 |
| v43 | 173/225 (76.9%) | sampled face=0.507 hands=0.987 pose=0.773 sampled_frames=150 |
| v50 | 1186/1192 (99.5%) | sampled face=0.629 hands=0.533 pose=0.992 sampled_frames=795 |
| v53 | 175/175 (100.0%) | sampled face=0.983 hands=0.957 pose=1.0 sampled_frames=117 |
| v55 | 199/200 (99.5%) | sampled face=0.746 hands=0.522 pose=0.993 sampled_frames=134 |
| v56 | 889/889 (100.0%) | sampled face=0.558 hands=0.904 pose=1.0 sampled_frames=593 |
| v58 | 193/193 (100.0%) | sampled face=0.0 hands=0.039 pose=0.992 sampled_frames=129 |
| v60 | 324/448 (72.3%) | sampled face=0.054 hands=0.368 pose=0.766 sampled_frames=299 |
| v61 | 105/105 (100.0%) | sampled face=0.0 hands=0.071 pose=1.0 sampled_frames=70 |
| v62 | 221/228 (96.9%) | sampled face=0.842 hands=0.539 pose=0.967 sampled_frames=152 |
| v63 | 322/871 (37.0%) | sampled face=0.0 hands=0.31 pose=0.484 sampled_frames=581 |
| v64 | 292/292 (100.0%) | sampled face=0.0 hands=0.672 pose=1.0 sampled_frames=195 |
| v65 | 138/138 (100.0%) | sampled face=0.924 hands=1.0 pose=1.0 sampled_frames=92 |
| v66 | 174/179 (97.2%) | sampled face=0.833 hands=0.85 pose=0.975 sampled_frames=120 |
| v67 | 225/225 (100.0%) | sampled face=0.0 hands=0.033 pose=1.0 sampled_frames=150 |
| v68 | 131/131 (100.0%) | sampled face=0.0 hands=1.0 pose=1.0 sampled_frames=88 |
| v69 | 115/117 (98.3%) | sampled face=0.5 hands=0.872 pose=0.974 sampled_frames=78 |
| v71 | 940/942 (99.8%) | sampled face=0.0 hands=0.689 pose=0.998 sampled_frames=628 |
| v72 | 524/548 (95.6%) | sampled face=0.0 hands=0.025 pose=0.888 sampled_frames=365 |
| v73 | 132/132 (100.0%) | sampled face=0.807 hands=0.591 pose=1.0 sampled_frames=88 |
| v74 | 65/75 (86.7%) | sampled face=0.76 hands=0.36 pose=0.86 sampled_frames=50 |
| v75 | 202/203 (99.5%) | sampled face=0.652 hands=0.481 pose=1.0 sampled_frames=135 |
| v76 | 330/333 (99.1%) | sampled face=0.0 hands=0.041 pose=0.991 sampled_frames=222 |
| v77 | 218/218 (100.0%) | sampled face=0.0 hands=0.483 pose=1.0 sampled_frames=145 |
| v78 | 87/88 (98.9%) | sampled face=0.271 hands=0.254 pose=1.0 sampled_frames=59 |
| v79 | 517/517 (100.0%) | sampled face=0.0 hands=1.0 pose=1.0 sampled_frames=345 |
| v80 | 201/201 (100.0%) | sampled face=0.0 hands=0.701 pose=1.0 sampled_frames=134 |
| v81 | 121/121 (100.0%) | sampled face=0.0 hands=0.407 pose=0.988 sampled_frames=81 |
| v82 | 519/519 (100.0%) | sampled face=0.436 hands=0.829 pose=1.0 sampled_frames=346 |
| v83 | 164/164 (100.0%) | sampled face=0.882 hands=0.609 pose=0.964 sampled_frames=110 |
| v84 | 148/149 (99.3%) | sampled face=0.0 hands=0.152 pose=1.0 sampled_frames=99 |
| v86 | 60/60 (100.0%) | sampled face=0.0 hands=0.825 pose=1.0 sampled_frames=40 |
| v87 | 140/140 (100.0%) | sampled face=0.892 hands=0.774 pose=1.0 sampled_frames=93 |
| v88 | 484/484 (100.0%) | sampled face=0.0 hands=0.297 pose=1.0 sampled_frames=323 |
| v90 | 292/860 (34.0%) | sampled face=0.003 hands=0.101 pose=0.293 sampled_frames=574 |
| v91 | 152/154 (98.7%) | sampled face=0.951 hands=0.0 pose=1.0 sampled_frames=103 |
| v92 | 75/75 (100.0%) | sampled face=0.7 hands=1.0 pose=1.0 sampled_frames=50 |
| v93 | 951/951 (100.0%) | sampled face=0.0 hands=0.517 pose=1.0 sampled_frames=634 |
| v95 | 273/277 (98.6%) | sampled face=0.0 hands=0.178 pose=0.978 sampled_frames=185 |
| v96 | 307/312 (98.4%) | sampled face=0.0 hands=0.389 pose=0.981 sampled_frames=208 |
| v97 | 349/350 (99.7%) | sampled face=0.262 hands=0.584 pose=0.996 sampled_frames=233 |

## Verification notes

- The top of this ranking reproduces the earlier top-15 (same clips, same counts) where the universes overlap: video301 100%, video151 100%, video034 99.77%, video295 94.2%, video341 92.98%, video139 91.74%, video136 86.7%. Differences are all explained by scope: the top-15 covered only the 142 standard-format folders, so it missed the 28 bare-layout folders (video331 rank 7 here; video367 rank 3 here) and it ranked video386 where this pass keeps its higher-scoring duplicate-reel twin video372 (96.60% vs 96.23%).
- video155 (15,256 frames, 120 fps) is ranked as ONE folder clip from its base CSVs (pose 15032/15256, face 840/15256, hands 9453/15256, score 55.33%) — placed at rank 49 in the 100. Its 18 segments are a reporting split, not separate clips, per the task's folder unit.
- Kept-in-pool judgement calls, all from REPORT text: video136 (lying face clip, body visible, hands 60.5%) stays in the pool; video250 (standing rear/side posing, hands 0.31% because hands are out of frame in a back view) stays; video44 (kneeling posing, body visible, hands 0%) was kept in the pool in Step 1 but DROPPED in the 2026-11-05 fix-up — it is a byte-identical duplicate of video173 (see fix-up note), backfilled with video133; video171 (rear close-up, full body never in frame) stays in the pool because it is a body crop, not a face-only clip — flagged here for Step 2 to check its usability; video131/video153/video218 stay despite partial-frame extrapolation notes, because their REPORTs describe them as body clips with usable segments, not face-only clips.
- Scan artifacts for audit: `scan_top100.py` (the counter), `scan_all.csv` (all 315 folders, counts + sources + creators), `scan_loose.csv` (82 loose stems), `top100.json` (machine-readable ranking + all lists). Re-run the counter to reproduce any number here.

## Fix-up note — video44 dropped, video133 backfilled (2026-11-05)

- **What changed:** video44 (rank 36, score 66.67%) was a byte-identical duplicate of video173 (rank 35) — v44.mp4 and v173.mp4 are both 735,155 B with SHA-256 `25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842`, the only size collision among the 100 mp4s. Step 1 missed it because video44 carries no reel ID (its folder is Jay's direct upload, labelled only as a *candidate* for video 44, identity UNCONFIRMED). video44 was dropped from the 100; video173 stays at rank 35 (it carries reel `1338301478279506`).
- **Backfill:** video133, the **rank-101** clip under the canonical spec — the next eligible pool clip when the Step-1 fill is continued past the 100th taken clip (raw 145, video134). Raw rank 146, score 3.07% (pose 67/1413, face 63/1413, hands 0/1413), creator unknown, reel `1313908164140329` (no reel duplicate in the 100), duration 47.11 s. It was placed at **rank 36** to preserve rank stability for every other clip (ranks are cited in the study and research files); it is therefore out of score order at rank 36, documented here, not hidden.
- **video128 is NOT the backfill.** video128 is rank 64 in this list (raw 101). Raw rank 101 != rank 101 — the 101st clip in the final fill order is video133 (raw 146).
- **What video133 is:** a Blender screen-recording tutorial (Snorlax soft-belly, Dylan Brooks), NOT a live subject. Its pose/face detections (67/1413, 63/1413) are MediaPipe hits on cartoon/on-screen imagery. Its study entry carries the tutorial CAUTION and a retarget NOTE (never retarget face from this clip); its sidecars (`v133_face_peaks.json`, `v133_jiggle_volume.json`, `v133_segments.json`) were computed by the same Step-2 pipeline. Eligible all-round clips after this fix-up: **101** (was 102); the next remaining eligible clip is video120 (raw 147, score 0.0%).
- **Files updated by this fix-up:** this file (row 36, headline, score range, median 55.3% → 54.8%, workhorses, judgement call, duplicate accounting, this note), `top100.json` (rank-36 entry + `fixup_2026_11_05` key), `top100-study-raw.json` (rank-36 row replaced), `TOP100-STUDY.md` + `top100-index-facts.json` (regenerated via `build_study.py`), and new sidecars in `~/workspace/video-mocap/video133/`. Backups of the pre-fix-up files: `*.pre-fixup-bak` in `~/workspace/top100-work/`. Sibling `TOP100.md` / `TOP100.json` untouched (different spec — see `CANONICAL-NOTE.md`).

## Divergence note — sibling ranking in this same directory (for the coordinator)

`TOP100.md` / `TOP100.json` / `build_top100.py` / `ranked.json` already in `~/workspace/top100-work/` are a different ranking built by a parallel pass, and this file deliberately does NOT overwrite them. It differs from this task's spec in four ways the coordinator should reconcile before Step 2 uses either list: (1) it adds a gap bonus (+0.02 per rare catalog entry, max +0.06) on top of the mean — this task's SCORE is the mean only; (2) it ranks the 82 loose clips from face-mocap sampled summaries (e.g. video108 pose shown as 73/219) — this pass treats sampled rates as not comparable to full-frame detected counts and excludes them as UNKNOWN; (3) its face-only rule is pose < 0.20 and face >= 0.50, which yields an EMPTY specialists list, so it keeps head-and-shoulders clips like video213 (rank 8 there) and video332 in the all-round 100 — this pass excludes them because their own REPORTs say the pose rows are extrapolation/not usable body data; (4) it caps owner-unrecorded at 8 — this pass leaves `unknown` uncapped and reports the 69/100 figure. The two rankings agree on the top of the list where the rules coincide (video301/video151 at the top).

## Files

- [TOP100-RANKING.md](TOP100-RANKING.md) — this file
- [top100.json](top100.json) — machine-readable 100 + specialists + capped-out + duplicate-dropped + UNKNOWN + loose lists
- [scan_all.csv](scan_all.csv) — full measured scan of all 315 folders
- [scan_loose.csv](scan_loose.csv) — 82 loose stems, pose-only counts + sampled face-mocap rates
- [scan_top100.py](scan_top100.py) — the counter (reproducible)
- [build_ranking_step1.py](build_ranking_step1.py) — ranking + JSON builder
- [build_md_step1.py](build_md_step1.py) — this MD renderer
- [CANONICAL-NOTE.md](CANONICAL-NOTE.md) — which ranking in this directory is canonical and why (2026-11-05 fix-up)
- Fix-up 2026-11-05: `top100.json.pre-fixup-bak`, `top100-study-raw.json.pre-fixup-bak`, `TOP100-RANKING.md.pre-fixup-bak`, `TOP100-STUDY.md.pre-fixup-bak`, `TOP100-RESEARCH.md.pre-fixup-bak`, `top100-index-facts.json.pre-fixup-bak` (pre-fix-up backups, same directory)
