# Video 375 — RECOVERED via FDown browser route

## Recovery
- FDown.vn public link box, reel link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v375.mp4` — 11445221 B, h264, 720x1280, 30.0 fps, 62.761 s, SHA-256 `2a91e78ca087a868237bfda567c7a906e9aa9de908b845b07783df826abaca43`.
- Tracked: 1879 frames read, pose 1877, face 0, hands 711.

## Original pinned-route failure (preserved verbatim from FAILED.md)

# Video 375 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/reel/1800611914686298?mibextid=9drbnH&s=yWDuG2&fs=e
- Reel ID: 1800611914686298
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).
- Exact errors:

## share — https://www.facebook.com/reel/1800611914686298?mibextid=9drbnH&s=yWDuG2&fs=e
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1800611914686298?mibextid=9drbnH&s=yWDuG2&fs=e
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1800611914686298&_rdr
[facebook] 1800611914686298: Downloading webpage
[facebook] 1800611914686298: Downloading webpage
ERROR: [facebook] 1800611914686298: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/1800611914686298/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1800611914686298/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1800611914686298&_rdr
[facebook] 1800611914686298: Downloading webpage
[facebook] 1800611914686298: Downloading webpage
ERROR: [facebook] 1800611914686298: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## mfacebook — https://m.facebook.com/watch?v=1800611914686298
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=1800611914686298
[facebook] 1800611914686298: Downloading webpage
[facebook] 1800611914686298: Downloading webpage
ERROR: [facebook] 1800611914686298: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.

