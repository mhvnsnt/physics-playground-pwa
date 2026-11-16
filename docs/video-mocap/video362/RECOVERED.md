# Video 362 — RECOVERED via FDown browser route

## Recovery
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below, never the label). 1080P was Render-only, not counted.
- File: `v362.mp4` — 2481272 B, h264, 576x1024, 25.0 fps, 29.954 s, SHA-256 `bcb9d6d852d4ec922fe1a2ba00cb750cfac3d202cab6724cae836d209538b75e`.
- Tracked: 748 frames read, pose 397, face 8, hands 355.

## Original pinned-route failure (preserved verbatim from FAILED.md)

# Video 362 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/r/14sn4whtRVP/
- Reel ID: 1633995028468906
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).
- Exact errors:

## share — https://www.facebook.com/share/r/14sn4whtRVP/
```
.com/share/r/14sn4whtRVP/
[generic] 14sn4whtRVP: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/reel/1633995028468906?rdid=e759H8dcyS5gMyCa&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fr%2F14sn4whtRVP%2F
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1633995028468906?rdid=e759H8dcyS5gMyCa&share_url=https%3A%2F%2Fwww....2Fr%2F14sn4whtRVP%2F
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1633995028468906&_rdr
[facebook] 1633995028468906: Downloading webpage
[facebook] 1633995028468906: Downloading webpage
ERROR: [facebook] 1633995028468906: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/1633995028468906/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1633995028468906/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1633995028468906&_rdr
[facebook] 1633995028468906: Downloading webpage
[facebook] 1633995028468906: Downloading webpage
ERROR: [facebook] 1633995028468906: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## mfacebook — https://m.facebook.com/watch?v=1633995028468906
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=1633995028468906
[facebook] 1633995028468906: Downloading webpage
[facebook] 1633995028468906: Downloading webpage
ERROR: [facebook] 1633995028468906: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.

