# Video 2503 — INDEX UPDATE

- **Reel:** 1598518478628461 — https://www.facebook.com/reel/1598518478628461
- **Uploader:** Miss Anjela (verified, Following)
- **Sent by Jay:** 2026-11-07 ~22:13 CST (re-sent ~22:41)
- **Content:** One woman, long straight hair, filmed from behind, walking/dancing outdoors in a parking lot/street. Bright orange crop top + low orange skirt pulled down over a black thong. ~19 s loop. Audio: "Belly Gang Kushington · Friend Do Remix (feat. YKNIECE)". 45 reactions, 4 comments, 0 shares. Public.
- **Download:** RECOVERED 2026-11-07 ~23:21 via GetFVid clean canonical link (first attempt with the ?mibextid param returned a wrong Vietnamese forest video — deleted, see FAILED.md). File: H.264 720×1280, 30 fps, AAC, 18.991 s, 568f, 5,698,761 B, SHA `436b1ed283c39fd188813143b87bfd0b35050d3f8ab7c26b3bbd2f89ec3060ab`.
- **Mocap (v3, full run 2026-11-08 ~05:24–05:48 UTC):** FAIL / PASS — honestly thin, NOT a retarget source as-is.
  - Gate FAIL on ok-rate only: 0.321 < 0.60. Worst cleaned median 6.4 px/frame (r_ankle). Teleports 0 (raw 3,700 cleaned). Flicker worst 0.028 (l_pinky) — PASS. Pose 488/568, face 0/568, hands 307/568. First second pose 22/30, face 0/30. Arms alive (both-above-60° longest 0.27 s). One segment [0, 567], no cuts. Folded/occluded 390/568 frames.
  - Viewer PASS: 568/568 decoded, flicker worst 16 toggles (limit 28), bone cv max 0.422 (r_heel–r_foot; bar 0.5), chest-line CSV 0, face-zigzag CSV 0.
  - Watched 4 sheets (f0/f150/f300/f450): close-up windows (f0, f450) draw nothing — buttocks fill the frame, body cropped; mid-clip full-body walk (f150) draws a full on-body skeleton, stable; f300 is partial (one leg + hip line only, arms gone). The three 498 faults are absent. Thin, not wrong.
  - Face 0/568 is correct — she faces away the whole clip, not a tracker failure to fix.
  - Regions: hip 88/568, buttock 88/568, breast/cleavage/mons 0 (correct — back view).
- **Overlay:** `v2503_overlay_v2.mp4` — 16,625,473 B, SHA `72c76066377a34f71b31c4ecf4fbb81f5fa3e277e003372a8e990014394f02b5`, MPEG-4 720×1280, 568f, 18.933 s.
- **Gate JSON:** `v2503_gate_v2.json` (11,392 B). Viewer: `viewer/viewer_gate.json` + `viewer/viewer_report.json` + 38 sheets.
- **Next step:** RTMW re-track candidate — same thin back-view family as 902/2111/2112. Do not lower the bar.
- **Pipeline note:** the pipeline agent (1de64ff8) died on a runtime transport error (sqlx pool timeout) AFTER the pipeline finished; a finish agent verified the outputs on disk, watched the sheets, and wrote the reports. No stage was re-run.
- **Dark-gap check:** not applicable — outdoor parking lot, bright daylight, no bed/blanket/dim light, nothing in shadow.
