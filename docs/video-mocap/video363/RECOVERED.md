# Video 363 — RECOVERED via FDown browser route

## Recovery
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v363.mp4` — 7513919 B, h264, 720x1280, 25.0 fps, 19.734 s, SHA-256 `84c6201aa1534a0d17481b920b3f4920700bcc3b010c4002a04a412f2762e9c7`.
- Tracked: 491 frames read, pose 320, face 53, hands 250.

## Original pinned-route failure (preserved verbatim from FAILED.md)

# Video 363 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/r/1JCPbsn782/
- Reel ID: 915484651531130
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).
- Exact errors:

## share — https://www.facebook.com/share/r/1JCPbsn782/
```
facebook.com/share/r/1JCPbsn782/
[generic] 1JCPbsn782: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/reel/915484651531130?rdid=BJvHL3tTxboCgIOm&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fr%2F1JCPbsn782%2F
[facebook:reel] Extracting URL: https://www.facebook.com/reel/915484651531130?rdid=BJvHL3tTxboCgIOm&share_url=https%3A%2F%2Fwww.f...%2Fr%2F1JCPbsn782%2F
[facebook] Extracting URL: https://m.facebook.com/watch/?v=915484651531130&_rdr
[facebook] 915484651531130: Downloading webpage
[facebook] 915484651531130: Downloading webpage
ERROR: [facebook] 915484651531130: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/915484651531130/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/915484651531130/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=915484651531130&_rdr
[facebook] 915484651531130: Downloading webpage
[facebook] 915484651531130: Downloading webpage
ERROR: [facebook] 915484651531130: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## mfacebook — https://m.facebook.com/watch?v=915484651531130
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=915484651531130
[facebook] 915484651531130: Downloading webpage
[facebook] 915484651531130: Downloading webpage
ERROR: [facebook] 915484651531130: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.

