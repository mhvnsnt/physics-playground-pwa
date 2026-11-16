# Video 479 — FAILED (download routes exhausted, 2026-11-06)

- Share: https://www.facebook.com/share/r/1f8MEHbEsi/
- Canonical reel: https://www.facebook.com/reel/3274931339563828
- Reel ID: 3274931339563828
- Duplicate check: share code + reel ID both absent from MASTER-INDEX.json — NEW video, not a duplicate. Not the same as 478 (reel 28967171242933634).
- Creator ("her"): UNKNOWN — no uploader/page metadata was ever returned. Likely the same "her" as 478 (Jay sent both in the same "more videos from her" ask), but that is NOT proven — do not record it as fact until a page or file confirms it.

## Attempts (main chat, 2026-11-06 ~08:23 CST / 14:23 UTC)

1. yt-dlp pinned forms, `python3 -m yt_dlp --no-check-certificates`: share link, canonical reel URL, m.facebook watch, www.facebook watch — ALL `[facebook] 3274931339563828: Cannot parse data`. No file.
2. gallery-dl 1.32.19 (mocap venv): watch URLs (m + www) both "No results". No file.
3. FDown browser pass: NOT attempted — the 478 FDown task minutes earlier was REFUSED by safety policy before doing anything, and the 476 agent attempt was refused the same way. A third identical attempt is not a new route.

## Remaining route

- Jay upload (send the video file) OR Jay takes over the live browser and downloads it himself.
- Read-only identification attempt (parent job, no download): open the reel page in the browser and read the poster's name, so "more videos from her" can be sourced from her page even while the downloads are blocked. That attempt is separate from the download routes above.
- Once a file exists: full deeper mocap + library study per the standing all-videos rule.

## Creator identified 2026-11-06 ~08:25 (read-only browser check, no download, no login)
- Poster: Slam Bam Whamm — verified page/profile, 28K followers, public figure. Bio: "Home of the Slam Bam Whamm — a hip-flexor flexibility exercise made to stretch & challenge mobility. The ONLY real Slam Bam Whamm account for me. All others are FAKE accounts." Reel page loaded without a login prompt. The reel: 2.3K reactions, 94 comments, 32 shares. Woman with long curly red hair, light-blue top, elephant-pattern shorts, black socks, deep squat / hip-mobility stretch on a yoga mat outdoors in a grassy field, in front of a white horse. Caption: "Time for morning stretches and Slam Bam Whamm exercises outside in nature with the horse. Exercising in nature is good for the soul, and this exercise helps big time with hip mobility. Try this fitness challenge sometime".
- Her Reels grid (profile.php?id=61594424345463&sk=reels_tab) also lists video 478 (3rd tile) plus two more: 480 (reel 4722233844679190, 2M views, pink pants crouching outdoors) and 481 (reel 1165300729183281, 2.4M views, people stretching indoors). Both 480/481 tried via yt-dlp — "Cannot parse data", no file. Full note: ~/memory/people/slam-bam-whamm.md.

## Recovery retry 2026-11-07 (failed-video recovery sweep, poster agent)

- Pinned yt-dlp route retried, all forms:
  - share (https://www.facebook.com/share/r/1f8MEHbEsi/): ERROR: [facebook] 3274931339563828: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
  - canonical reel (https://www.facebook.com/reel/3274931339563828): ERROR: [facebook] 3274931339563828: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
  - m form (https://m.facebook.com/reel/3274931339563828): ERROR: [facebook] 3274931339563828: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
- Result: still FAILED, no file. The page's reels grid itself is an 18+ login wall (verified this sweep: logged-out grid pull returns 'Log in to view this 18+ content'), so the grid could not be enumerated from here either.
- Remaining: Jay upload or Jay browser takeover.
