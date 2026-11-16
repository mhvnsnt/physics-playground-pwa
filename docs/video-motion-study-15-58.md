# Video Physics Motion Study — videos 15–58 (+ 1–14 retarget reuse)

Same study as videos 1–14: download with the Physique Lab Video Downloader (yt-dlp 2026.10.26 + ffmpeg 8.1.2, public reels only, no gate bypass), transcode AV1/vp9 originals to H.264, track with MediaPipe PoseLandmarker Full at ~15 fps, then retarget the pose CSV to a model via the 21-job universal bone map (rotations for all bones, location only for root/hip, baked, labelled RETARGETED).

Counts, videos 15–58 (44 unique: 20 in 15–34, 24 in 35–58 after de-duplication): 19 downloaded + tracked, 25 failed. Kiriko retargets baked for all 19 tracked videos in 15–58, plus all 8 tracked videos from 1–14 reused (27 Kiriko clips total). Lae'zel + Adri clips baked for reference videos 1, 2, 5 only (6 clips). Total retarget GLBs: 33, all parsed, all local/device-only.

## What these clips are — and are not

- RETARGETED 2D-proxy clips, NOT embedded clips and NOT full 3D mocap. The source is a single-camera 2D pose track; spine/chest/neck/head rotate from torso lean, legs from segment angles, hips carry the only location. They show the rhythm, bounce and lean of the source — they do not reproduce exact 3D joint angles.
- Arm bones are NOT driven in these clips. The pose CSVs have no elbow/wrist columns (track.py's output key list drops them), so arm segment angles cannot be computed and the retarget script skips them silently. Arms stay near rest pose. A full-landmark re-track would be needed to drive arms; it has not been done.
- ARM-SWING WARNING (Jay's 2026-11-03 walk rejection): Jay rejected a walk for zombie-like arm motions and wants natural arm swing, arms opposite legs, relaxed elbows. These clips do NOT solve that — with arms undriven they must NOT be presented as sexy walks with natural arm swing. The real-mocap-walk retarget to Adri (separate job) is the route for that; these video clips are rhythm/bounce/lean references.
- Retarget log note: the Adri-retry run overwrote retarget_log.json with only its 2 entries; the log was rebuilt from parse_log.json (frames = animation time_max x 15, cross-checked against the earlier log: v02 189, v05 1138, v22 662).
- Skeleton joints do NOT measure soft-tissue jiggle in millimetres. Jiggle notes are hip-centre oscillation only; butt/thigh jiggle must be driven by Verlet/XPBD chains on retarget with Jay's preview, not read off the skeleton.
- Demos are Workbench clay previews (front camera, minus-Y, 12 frames, 6 fps, 2 s), NOT textured renders. They prove the clip moves; they do not show the textured model.
- GLB clips are LOCAL/DEVICE-ONLY (1.4 GB total). They are NOT in this repo push: the snapshot push accepts UTF-8 text only. Load a clip on a device through the served Original Viewer lab (device file import); the served build does not serve these clips.
- Lae'zel and Adri retarget GLBs also carry their source clips (Lae'zel Scene, Adri AUTHORED_idle_60). The RETARGETED action must be selected explicitly — a plain import activates the source clip first. Kiriko clips carry ONLY the RETARGETED action.
- Low-detection videos (22: 25.9% filtered, 28: 44.9%, 24: 45.7%) were filtered to in-frame rows before retarget, so their clips are shorter than the source videos (22: 662 frames = 44.1 s from a 170.2 s source; 28: 1207 frames = 80.5 s from 179.2 s). Single-pose tracking follows one person only; group videos are lead-dancer tracks.
- Video 56 was first recorded with 0 tracked frames because its H.264 transcode was truncated (missing moov atom) when an earlier run was interrupted. It was re-transcoded from the intact original and re-tracked: 889 sampled, 100.0% detected. The 0-frame entry was corrected, not kept.

## Per-video 15–58

| # | Owner | Dur / size / res / fps | Pose sampled / detected | Retarget (Kiriko) | Demo |
|---|---|---|---|---|---|
| 15 | Anna Fernandes | 10.285011 s / 7,263,728 B (6.93 MiB) / 1080x1920 / 30 fps | 154 / 86.4% | 133 frames, 40,426,576 B (38.55 MiB), RETARGETED_v15_kiriko | 12 frames, 20,170 B (0.02 MiB) |
| 16 | — | FAILED | — | NOT retargeted | — |
| 17 | — | FAILED | — | NOT retargeted | — |
| 18 | The Mafiaa Edge | 61.069002 s / 19,095,090 B (18.21 MiB) / 1080x1920 / 30 fps | 916 / 100.0% | 916 frames, 46,039,956 B (43.91 MiB), RETARGETED_v18_kiriko | 12 frames, 19,224 B (0.02 MiB) |
| 19 | Calypsodreamsss | 12.979002 s / 5,467,342 B (5.21 MiB) / 1080x1920 / 30 fps | 195 / 96.4% | 188 frames, 40,815,396 B (38.92 MiB), RETARGETED_v19_kiriko | 12 frames, 22,154 B (0.02 MiB) |
| 20 | Johnnitta Jackson | 22.6 s / 10,279,916 B (9.80 MiB) / 1080x1920 / 30 fps | 339 / 99.7% | 338 frames, 41,894,452 B (39.95 MiB), RETARGETED_v20_kiriko | 12 frames, 19,952 B (0.02 MiB) |
| 21 | ThatGirl  | 15.533991 s / 5,014,987 B (4.78 MiB) / 1080x1920 / 30 fps | 233 / 100.0% | 233 frames, 41,143,492 B (39.24 MiB), RETARGETED_v21_kiriko | 12 frames, 19,990 B (0.02 MiB) |
| 22 | Briana Young | 170.2 s / 45,111,963 B (43.02 MiB) / 720x1280 / 30 fps | 2553 / 25.9% | 662 frames, 44,219,940 B (42.17 MiB), RETARGETED_v22_kiriko | 12 frames, 22,979 B (0.02 MiB) |
| 23 | — | FAILED | — | NOT retargeted | — |
| 24 | Ke� | 58.633333 s / 33,286,406 B (31.74 MiB) / 1080x1920 / 30 fps | 880 / 45.7% | 402 frames, 42,344,008 B (40.38 MiB), RETARGETED_v24_kiriko | 12 frames, 22,270 B (0.02 MiB) |
| 25 | Tahilah Carroll Carroll | 10.9 s / 3,932,930 B (3.75 MiB) / 1080x1920 / 30 fps | 164 / 100.0% | 164 frames, 40,647,916 B (38.76 MiB), RETARGETED_v25_kiriko | 12 frames, 15,695 B (0.01 MiB) |
| 26 | — | FAILED | — | NOT retargeted | — |
| 27 | — | FAILED | — | NOT retargeted | — |
| 28 | Jada Mone't | 179.2 s / 35,263,364 B (33.63 MiB) / 720x1280 / 30 fps | 2688 / 44.9% | 1207 frames, 48,105,784 B (45.88 MiB), RETARGETED_v28_kiriko | 12 frames, 24,361 B (0.02 MiB) |
| 29 | — | FAILED | — | NOT retargeted | — |
| 30 | — | FAILED | — | NOT retargeted | — |
| 31 | — | FAILED | — | NOT retargeted | — |
| 32 | — | FAILED | — | NOT retargeted | — |
| 33 | — | FAILED | — | NOT retargeted | — |
| 34 | — | FAILED | — | NOT retargeted | — |
| 35 | — | FAILED | — | NOT retargeted | — |
| 36 | Princess Ahkeebha Ali | 36.969131 s / 3,178,142 B (3.03 MiB) / 1080x1920 / 30 fps | 555 / 96.2% | 534 frames, 43,302,756 B (41.30 MiB), RETARGETED_v36_kiriko | 12 frames, 22,978 B (0.02 MiB) |
| 37 | Damali.Mwende | 8.533333 s / 975,266 B (0.93 MiB) / 720x1280 / 30 fps | 128 / 100.0% | 128 frames, 40,392,528 B (38.52 MiB), RETARGETED_v37_kiriko | 12 frames, 17,512 B (0.02 MiB) |
| 38 | Fredo Bang | 15.021995 s / 2,391,350 B (2.28 MiB) / 1080x1920 / 30 fps | 225 / 100.0% | 225 frames, 41,083,440 B (39.18 MiB), RETARGETED_v38_kiriko | 12 frames, 20,724 B (0.02 MiB) |
| 39 | alexa lee | 6.988005 s / 2,350,158 B (2.24 MiB) / 1080x1920 / 30 fps | 105 / 81.9% | 86 frames, 40,087,472 B (38.23 MiB), RETARGETED_v39_kiriko | 12 frames, 25,779 B (0.02 MiB) |
| 40 | — | FAILED | — | NOT retargeted | — |
| 41 | — | FAILED | — | NOT retargeted | — |
| 42 | — | FAILED | — | NOT retargeted | — |
| 43 | Sha Rackks | 15.033575 s / 3,647,867 B (3.48 MiB) / 1080x1920 / 30 fps | 225 / 76.9% | 173 frames, 40,714,372 B (38.83 MiB), RETARGETED_v43_kiriko | 12 frames, 21,533 B (0.02 MiB) |
| 44 | — | FAILED | — | NOT retargeted | — |
| 45 | — | FAILED | — | NOT retargeted | — |
| 46 | — | FAILED | — | NOT retargeted | — |
| 47 | — | FAILED | — | NOT retargeted | — |
| 48 | — | FAILED | — | NOT retargeted | — |
| 49 | — | FAILED | — | NOT retargeted | — |
| 50 | Kasha Vannessa Johnson | 79.480998 s / 10,912,512 B (10.41 MiB) / 720x1280 / 30 fps | 1192 / 99.5% | 1186 frames, 47,974,772 B (45.75 MiB), RETARGETED_v50_kiriko | 12 frames, 23,373 B (0.02 MiB) |
| 51 | — | FAILED | — | NOT retargeted | — |
| 52 | — | FAILED | — | NOT retargeted | — |
| 53 | Twerk for life  mama Africa | 11.633333 s / 1,670,535 B (1.59 MiB) / 720x958 / 30 fps | 175 / 100.0% | 175 frames, 40,728,676 B (38.84 MiB), RETARGETED_v53_kiriko | 12 frames, 20,327 B (0.02 MiB) |
| 54 | — | FAILED | — | NOT retargeted | — |
| 55 | Meghan Miller | 13.375011 s / 3,928,322 B (3.75 MiB) / 1080x1920 / 30 fps | 200 / 99.5% | 199 frames, 40,891,208 B (39.00 MiB), RETARGETED_v55_kiriko | 12 frames, 21,718 B (0.02 MiB) |
| 56 | Leaira Roberts | 59.281995 s / 20,363,104 B (19.42 MiB) / 1080x1920 / 30 fps | 889 / 100.0% | 889 frames, 45,846,528 B (43.72 MiB), RETARGETED_v56_kiriko | 12 frames, 22,403 B (0.02 MiB) |
| 57 | — | FAILED | — | NOT retargeted | — |
| 58 | 𝑮𝒓𝒐𝒐𝒗𝒆𝒔 𝑻𝒘𝒆𝒓𝒌 | 12.889002 s / 2,203,256 B (2.10 MiB) / 576x1024 / 30 fps | 193 / 100.0% | 193 frames, 40,857,412 B (38.96 MiB), RETARGETED_v58_kiriko | 12 frames, 21,194 B (0.02 MiB) |

## Failed downloads 15–58 (exact errors, no clip claimed)

- **16** https://www.facebook.com/share/r/1M4fDqKGX6/ → no canonical resolved: `ERROR: [facebook] 1040538555493062: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **17** https://www.facebook.com/share/r/18pz6pA87D/ → no canonical resolved: `ERROR: [facebook] 1782113012955625: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **23** https://www.facebook.com/share/r/1EECR6gXxE/ → no canonical resolved: `ERROR: [facebook] 1406876701350483: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **26** https://www.facebook.com/share/r/1B8cTft2Ee/ → no canonical resolved: `ERROR: [facebook] 1417578293571570: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **27** https://www.facebook.com/share/r/1D9z6qB5dH/ → no canonical resolved: `ERROR: [facebook] 1087746660515924: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **29** https://www.facebook.com/share/r/1DfwBbEQtn/ → no canonical resolved: `ERROR: [generic] 1DfwBbEQtn: Unable to download webpage: timed out (caused by TransportError('timed out'))`
- **30** https://www.facebook.com/reel/723574550742664/?mibextid=9drbnH&s=yWDuG2&fs=e → no canonical resolved: `ERROR: [facebook] 723574550742664: Unable to download webpage: timed out (caused by TransportError('timed out'))`
- **31** https://www.facebook.com/share/r/1AAU9fsJtE/ → no canonical resolved: `ERROR: [generic] 1AAU9fsJtE: Unable to download webpage: timed out (caused by TransportError('timed out'))`
- **32** https://www.facebook.com/share/r/1Db6nao268/ → no canonical resolved: `ERROR: [facebook] 1577149444079318: Unable to download webpage: Remote end closed connection without response (caused by TransportError('Remote end closed connection without response'))`
- **33** https://www.facebook.com/share/v/19wjFGWRTX/ → https://www.facebook.com/reel/1428713222743780: `ERROR: [facebook] 1428713222743780: Unable to download webpage: 177631 bytes read (caused by <IncompleteRead: 177631 bytes read>); please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **34** https://www.facebook.com/share/r/1CWkJoWdqS/ → no canonical resolved: `ERROR: [facebook] 2977444842597724: Unable to download webpage: Remote end closed connection without response (caused by TransportError('Remote end closed connection without response'))`
- **35** https://www.facebook.com/reel/1240589228184482/?mibextid=9drbnH&s=yWDuG2&fs=e → no canonical resolved: `ERROR: [facebook] 1240589228184482: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **40** https://www.facebook.com/share/r/1DWiQADCov/ → no canonical resolved: `ERROR: [facebook] 201716421827779: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **41** https://www.facebook.com/share/r/1Cjp9BABBw/ → no canonical resolved: `ERROR: [facebook] 273697292215987: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **42** https://www.facebook.com/share/r/1EtcFthoVa/ → no canonical resolved: `ERROR: [facebook] 1337550523479988: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **44** https://www.facebook.com/share/r/1CskxjfySA/ → no canonical resolved: `ERROR: [facebook] 3269914576536422: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **45** https://www.facebook.com/share/r/1FVzUB6qZH/ → no canonical resolved: `ERROR: [facebook] 3081168382086204: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **46** https://www.facebook.com/share/r/1FFTZLSoQA/ → no canonical resolved: `ERROR: [facebook] 865640553077419: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **47** https://www.facebook.com/murdamurda.williams.2025/videos/1625948772130944/?mibextid=9drbnH&s=yWDuG2&fs=e → no canonical resolved: `ERROR: [facebook] 1625948772130944: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **48** https://www.facebook.com/share/r/1LReJP36n6/ → no canonical resolved: `ERROR: [facebook] 2576833822705709: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **49** https://www.facebook.com/share/r/1CZhGjbJuu/ → no canonical resolved: `ERROR: [facebook] 2011705146085502: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **51** https://www.facebook.com/share/r/1CanyCCRwn/ → no canonical resolved: `ERROR: [facebook] 1700013287305335: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **52** https://www.facebook.com/share/v/1DANcEqDz2/ → no canonical resolved: `ERROR: [facebook] 893416328381821: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **54** https://www.facebook.com/share/r/1DfGBXvD34/ → no canonical resolved: `ERROR: [facebook] 2545098445947587: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`
- **57** https://www.facebook.com/share/r/1A7RyNaJjK/ → no canonical resolved: `ERROR: [facebook] 683417310993857: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U`

## 1–14 retarget reuse

| Video | Kiriko frames | Lae'zel frames | Adri frames |
|---|---|---|---|
| 1 | 432 | 432 | 432 |
| 2 | 189 | 189 | 189 |
| 3 | 121 | — | — |
| 4 | 293 | — | — |
| 5 | 1138 | 1138 | 1138 |
| 9 | 271 | — | — |
| 10 | 139 | — | — |
| 14 | 91 | — | — |

Lae'zel/Adri for other videos are NOT claimed — the validation subset was 1, 2, 5 only. Adri v01/v02 first failed with rc −9 (process killed, RAM contention with other Blender jobs running); both succeeded on retry once the contention cleared.

## Still not done

- Real phone test in Jay's hand (deployable build first, per sequence). Served build check is a headed-browser job for the parent: open the served Physique Lab, Original Viewer lab, import a device retarget GLB, confirm the RETARGETED action plays and the camera/poke controls respond. Headless screenshots are NOT accepted as proof (Jay's 2026-11-03 headed-browser rule).
- No deployed URL is claimed here. Vercel dashboard import is the pending route (MCP create-git-project failed 403 on team scope; do not retry unchanged).
- Failed videos (25 in 15–58) need a user-uploaded file or a live-browser download; they are not retargeted and no homework list beyond this line is given.
- Arm driving needs a full-landmark re-track (elbow/wrist columns in track.py output).
- Per-character jiggle tuning + Jay's preview confirmation per clip.
- The 5 unique new video links recorded 2026-11-03 (shares 1E2pryQGJg, 1LufuqBzKZ, 1Fx1QPPjnD, 1H9gYJQc7c, 1HZYTF72M8 sent twice) are NOT in this batch; they await a parent steer, not silently added.

## Files (local only unless pushed here)

- `~/workspace/video-mocap/motion-notes.json` — full notes, videos 1–58 (this job appended 15–58).
- `~/workspace/video-mocap/batch15_34_results.json`, `batch35_58_results.json` — download/track records.
- `~/workspace/video-mocap/retarget/*.glb` — 33 clips, device-only.
- `~/workspace/video-mocap/retarget/retarget_log.json`, `parse_log.json` — bake + parse records.
- `~/workspace/video-mocap/demos/*-demo.mp4` — 33 Workbench demos, 2 s / 12 frames each.
- `tools/video-mocap/*.py` in this push — retarget.py, retarget_batch.py, demo_batch.py, render_demo.py, parse_retarget.py, append_notes_15_58.py, batch56_58.py, check_action3.py.
