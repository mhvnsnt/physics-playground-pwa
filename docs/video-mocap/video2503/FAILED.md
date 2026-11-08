# Video 2503 — FAILED (could not download)

- **Share link:** https://www.facebook.com/reel/1598518478628461/?mibextid=CDWPTG
- **Reel ID:** 1598518478628461
- **Canonical URL:** https://www.facebook.com/reel/1598518478628461
- **Number:** 2503 (highest folder at claim time was video2502; verified on disk)
- **Date:** 2026-11-07 (sent by Jay ~22:13 CST)
- **Duplicate check:** CLEAN — 0 hits for the reel ID in ~/workspace/mocap-library/MASTER-INDEX.json and in every INDEX-UPDATE.md / FAILED.md / CLAIM.txt / *.json / *.jsonl under ~/workspace/video-mocap/.

## Download attempts (pinned route only)

`~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`

1. Canonical reel URL (`https://www.facebook.com/reel/1598518478628461`) — FAILED
2. Share link (`https://www.facebook.com/reel/1598518478628461/?mibextid=CDWPTG`) — FAILED
3. m form (`https://m.facebook.com/watch/?v=1598518478628461`) — FAILED

All three failed identically:

```
ERROR: [facebook] 1598518478628461: Cannot parse data; please report this issue on https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using yt-dlp -U
```

## Status

- No mp4, no mocap.
- mdown browser-info (logged-out): **reel is age-gated (18+) — Facebook requires a login to view it, no video served to a logged-out browser.** Uploader + content UNKNOWN (nothing served logged-out). Note: "age-gated" logged-out does NOT mean gated signed in — 899/901/904/2110/2112 all play fine signed in.
- Per the brief, no other downloader was tried (FDown, gallery-dl, and all other downloaders are exhausted/blocked for other reels).
- Remaining route: signed-in live browser check / Jay takeover (right-click save in the open tab) or Jay sends the file — same as 888/899/901/904/2110/2112. Joins the authenticated run list.

## Signed-in browser check — DONE 2026-11-07 ~22:24 (task fde8aa71, 2 min)

Loads + plays fine signed in, NO gate, NO login wall. Uploader: **Miss Anjela** (verified checkmark, Following). Content: a woman with long straight hair, filmed from behind, walking/dancing outdoors in a parking lot/street, wearing a bright orange crop top and a low orange skirt pulled down over a black thong, exposing her buttocks. ~18 s loop (slider seen reaching 17 before looping). No written caption. Audio: "Belly Gang Kushington · Friend Do Remix (feat. YKNIECE)". 45 reactions, 4 comments, 0 shares. Shared with Public. Reel left open and playing in the tab. No download attempted. IS a mocap clip (full-body walking/dancing from behind; not an explicit close-up). Remaining route: GetFVid pilot running on 2110 — if it works, 2503 goes through it too; mirror hunt to include Miss Anjela's Instagram.

## GetFVid WRONG-FILE incident — 2026-11-07 ~23:15
- The GetFVid download (browser task 544100c1, 22:44–22:47) returned the WRONG video: VP9 1920x1280, 30.797 s, 11,605,742 B, filename ID 1688838098865545. Parent checked frames at t=5 s and t=15 s — both show a Vietnamese forest music video ("CHÚNG TA CỦA HIỆN TẠI", lyrics on screen), NOT the Miss Anjela orange-outfit parking-lot reel. The file was DELETED from browser_downloads (never copied to video2503/) so it can never be mistaken for 2503.
- Likely cause: the task pasted the link WITH the ?mibextid=CDWPTG tracking parameter. Retry running (browser task d11ce90d, ~23:15) with the CLEAN canonical link https://www.facebook.com/reel/1598518478628461, with a pre-download check (site must show ~0:18, not 0:30).
- 2503 is still FAILED until a verified file lands.

## RECOVERED — 2026-11-07 ~23:21 (GetFVid clean-link retry)
- Retry with the CLEAN canonical link (no ?mibextid param) worked: site showed 0:18, HD 720p MP4, 8 formats. File: H.264 720x1280, 30 fps, AAC, 18.991 s, 5,698,761 B, SHA 436b1ed283c39fd188813143b87bfd0b35050d3f8ab7c26b3bbd2f89ec3060ab → video2503/v2503.mp4.
- Parent-verified content from a frame at t=9 s: woman from behind, long straight hair, orange crop top + low orange skirt over black thong, parking lot — matches the signed-in check exactly. This IS the right reel.
- Mocap agent spawned ~23:22.

## MOCAP — DONE 2026-11-08 ~05:48 UTC — FAIL / PASS, honestly thin, NOT a retarget source as-is
- Full v3 run (agent 1de64ff8): track → clean → regions → overlay → gate + 60 Hz viewer (38 sheets). The agent died on a runtime transport error (sqlx pool timeout) AFTER the pipeline finished; a finish agent verified the outputs on disk, watched 4 sheets, and wrote INDEX-UPDATE.md + ROLLOUT-2503-2026-11-07.md. No stage re-run.
- Gate FAIL on ok-rate only: **0.321 < 0.60**. Worst cleaned median 6.4 px/frame (r_ankle). Teleports 0 (raw 3,700 cleaned). Flicker worst 0.028 (l_pinky) — PASS. Pose 488/568, face 0/568, hands 307/568. One segment [0, 567], no cuts. Folded/occluded 390/568.
- Viewer PASS: 568/568 decoded, flicker worst 16 toggles (limit 28), bone cv max 0.422 (r_heel–r_foot; bar 0.5), chest-line CSV 0, face-zigzag CSV 0.
- Watched f0/f150/f300/f450: close-up windows (f0, f450) draw nothing — buttocks fill the frame, body cropped; mid-clip full-body walk (f150) draws a full on-body skeleton, stable; f300 is partial (one leg + hip line only, arms gone). The three 498 faults are absent. Thin, not wrong.
- Face 0/568 is correct — she faces away the whole clip. Regions: hip 88, buttock 88, breast/cleavage/mons 0 (correct — back view).
- Overlay: `v2503_overlay_v2.mp4` — 16,625,473 B, SHA `72c76066377a34f71b31c4ecf4fbb81f5fa3e277e003372a8e990014394f02b5`, MPEG-4 720×1280, 568f, 18.933 s.
- Next step: RTMW re-track candidate, same thin back-view family as 902/2111/2112. Do not lower the bar.
