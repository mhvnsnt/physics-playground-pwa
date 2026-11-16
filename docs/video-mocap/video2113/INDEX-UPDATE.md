# Video 2113 — INDEX UPDATE (2026-11-07)

- Share: https://www.facebook.com/share/r/1EJjcVcLPh/
- Canonical: https://www.facebook.com/reel/1682309483606227
- Reel ID: 1682309483606227
- Uploader: Andre Izzydre Williams
- Title: "Wit no hezi 😂" — 10K reactions, 989 shares
- Duplicate check: CLEAN (share code + reel ID, 0 hits in MASTER-INDEX + all INDEX-UPDATE/FAILED files)
- File: v2113.mp4, 2,869,096 B, SHA256 a8321fffc2778349532979389b4301f21bc5236b2c0f560c75215c2edebfb123
- Format: AV1 1440×2560, 30 fps, 405 frames, 13.5 s — yt-dlp first form (share link)
- Numbering note: sibling agents took 2111 (share 19yEZvgFhQ) and 2112 (share 1F32LeNjym) minutes earlier; 2113 is this video. Recovery sweep numbering is in the 2100s.

## Content — THREE-shot montage (the pipeline's segment detector missed BOTH cuts; it claims one segment [0,404])

- Shot A, f0–216: one woman in a leopard-print bikini walks out of a bathroom doorway toward the camera and poses. On-screen text: "How would you get on top of all of this?" + "6'7\" 290lbs".
- Shot B, f217–288: a man (grey "BOYZ N THE HOOD" t-shirt, teal pants, braids, steep top-down angle) walks toward the camera indoors on a wood floor.
- Shot C, f289–404: a game-show set — a man in dark clothes doing push-ups/planks on two giant orange spheres, big "M" structure in front, a second man standing at left. No skeleton drawn at all.
- Cuts measured by ffmpeg scene detection: f217 (7.23 s) and f289 (9.63 s), confirmed by watching the sheets.

## Mocap v3 — GATE FAIL / VIEWER PASS (honestly thin, not broken)

- Gate: FAIL on ok-rate only — pose ok-rate 0.367 < 0.60. Worst body median 4.0 (l_eye). Teleports 0. Flicker worst 0.025 (PASS). Pose 403/405, face 181/405 (72 main + 109 recovered, run kept f108–216), hands 103/405. Arms alive (both >60° for only 0.17 s).
- Viewer: PASS — 405/405 decoded continuously. Chest line 0 frames, face zigzag 0 frames (CSV + pixel). Flicker worst 10 toggles (limit 20). Bone CV max 0.378 (r_heel–r_foot), 0.364 (l_heel–l_foot) — under the 0.5 bar. 14/15 bone pairs measured (l_shoulder–l_elbow never co-ok).
- Watched: sheets f0, f105, f195, f210, f285, f300, f345, f390 + source frames f0/f100/f200/f300/f404. The three 498 faults ABSENT — thin, not wrong. Far stretch: no skeleton at all (she is small in the doorway). Mid stretch: torso + legs + face mesh, no arms. Close stretch: face mesh + shin bones only. Shot B: face mesh + shin/foot bone only. Shot C: nothing.
- Face piece: the 72 eyes/lips rows are the MAN's only (f217–288) — eyes open (0.21–0.22), no blinks, jaw closed (max 0.016), pucker low (mouthPucker max 0.349). The woman's face is mesh-only — the recovery stage writes no eyes/lips rows for recovered faces (known pipeline gap, same as 898).
- Verdict: NOT a retarget source as-is. Same family as 890/894/895/507/900/902 — needs better body tracking (RTMW candidate, not tried), not a bar change. Needs a segment split (3 shots) before any re-track.
- Pipeline note: the first full run died silently ~02:17 (no traceback — likely OOM kill with Blender + concurrent agents on the box); re-ran `--only clean,recover,regions,overlay,gate` and it completed.
- Overlay: v2113_overlay_v2.mp4, 14,219,951 B, SHA256 178c1d53226732aaf3a3e9cc87d527f95ad914a5299798a155c8a7e4b83cff76 (mpeg4 1440×2560, 405f, 13.5 s).
- Gate JSON: v2113_gate_v2.json. Viewer: viewer/viewer_gate.json + viewer_report.json, 27 contact sheets in viewer/sheets/.
- No bed/blanket/dim-light scene — no dark-gap zoom check applies.
