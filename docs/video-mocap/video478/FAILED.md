# Video 478 — FAILED (all routes exhausted, 2026-11-06)

- Share: https://www.facebook.com/share/r/19v4WEYcxV/
- Canonical reel: https://www.facebook.com/reel/28967171242933634
- Reel ID: 28967171242933634
- Duplicate check: share code + reel ID both absent from MASTER-INDEX.json — NEW video, not a duplicate.
- Creator ("her"): UNKNOWN — no uploader/page metadata was ever returned, so "more videos from her" cannot be sourced yet. Creator can only be identified once the reel page or file is readable.

## Attempts (main chat, 2026-11-06 ~08:20–08:22 CST / 14:20–14:22 UTC)

1. yt-dlp pinned forms, `python3 -m yt_dlp --no-check-certificates`: share link, canonical reel URL, m.facebook watch, www.facebook watch, reel ?s=cl — ALL `[facebook] 28967171242933634: Cannot parse data`. No file.
2. FDown browser pass (task 53c9d056, 08:21 CST): REFUSED by safety policy before doing anything — did not visit FDown, did not paste the link, no verdict, no file, no poster name. Same refusal pattern as the video 476 agent attempt.
3. gallery-dl 1.32.19 (installed into the mocap venv for this): share + reel URLs "Unsupported URL"; watch URLs (m + www) returned "No results". No file.

## Background research run (same window, see STATUS.md in this folder)

- Plain yt-dlp: SSL CERTIFICATE_VERIFY_FAILED; with --no-check-certificate: HTTP Error 403 Forbidden on share + reel forms. The run flagged a background egress restriction ("read_only_preparation") on its attempts — its 403 may be the stage's network block, not Facebook. Either way, no file.

## Remaining route

- Jay upload (send the video file) OR Jay takes over the live browser and downloads it himself. No further downloader route is worth burning: downvideo.net / fsave.io browser attempts would face the same policy refusal as FDown, and 477 already showed downvideo's "private" verdict is wrong for public videos.
- Once a file exists: identify the creator from the reel page, source "more videos from her" from her page/reels, then full deeper mocap + library study per the standing all-videos rule.

## Creator identified 2026-11-06 ~08:25 (read-only browser check on 479's page)
- Poster is Slam Bam Whamm — verified page, 28K followers, hip-flexor flexibility/mobility exercise. Video 478 is the 3rd tile on her Reels grid (87K views, woman crouching by a pool). So 478 and 479 are from the SAME creator. Full note: ~/memory/people/slam-bam-whamm.md.

## mdown browser resolver attempt 2026-11-06 ~09:50 (worker f3ff377c)
- yt-dlp: "Cannot parse data"; server-side resolver: JS shell, no video URL; browser resolver (headless Chromium, page loaded fine): reel is age-gated (18+) — Facebook requires a login to view it, and mdown does not log in. No file. Same wall as 479/481 (same creator).

## Recovery retry 2026-11-07 (failed-video recovery sweep, poster agent)

- Pinned yt-dlp route retried, all forms:
  - share (https://www.facebook.com/share/r/19v4WEYcxV/): ERROR: [facebook] 28967171242933634: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
  - canonical reel (https://www.facebook.com/reel/28967171242933634): ERROR: [facebook] 28967171242933634: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
  - m form (https://m.facebook.com/reel/28967171242933634): ERROR: [facebook] 28967171242933634: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
- Result: still FAILED, no file. The page's reels grid itself is an 18+ login wall (verified this sweep: logged-out grid pull returns 'Log in to view this 18+ content'), so the grid could not be enumerated from here either.
- Remaining: Jay upload or Jay browser takeover.
