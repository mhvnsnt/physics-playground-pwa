# Video 365 — RECOVERED via FDown browser route

## Recovery
- FDown.vn public link box: share link gave 'This is a private video. Please use the Private Video Downloader tool' — that tool was NOT used. Canonical user-video link https://www.facebook.com/steve.yell.1/videos/127354398202548/ in the same public box succeeded, highest DIRECT MP4. NOT a reel. No private-video bypass claimed.
- File: `v365.mp4` — 3448786 B, h264, 640x800, 30.0 fps, 18.83 s, SHA-256 `95aef7e22a450731c03d5852c7fb823f0ce93ad062beca7254ced143ba46a8e9`.
- Tracked: 556 frames read, pose 535, face 0, hands 25.

## Original pinned-route failure (preserved verbatim from FAILED.md)

# Video 365 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/v/14vnLatrUf2/
- Reel ID: None
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).
- Exact errors:

## share — https://www.facebook.com/share/v/14vnLatrUf2/
```
[generic] Extracting URL: https://www.facebook.com/share/v/14vnLatrUf2/
[generic] 14vnLatrUf2: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/steve.yell.1/videos/127354398202548/?rdid=6o1dIkrcW4fURFth&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fv%2F14vnLatrUf2%2F
[facebook] Extracting URL: https://www.facebook.com/steve.yell.1/videos/127354398202548/?rdid=6o1dIkrcW4fURFth&share_url=htt...2Fv%2F14vnLatrUf2%2F
[facebook] 127354398202548: Downloading webpage
[facebook] 127354398202548: Downloading webpage
ERROR: [facebook] 127354398202548: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.

## Update — additional distinct forms tried (not share retries)
- m.facebook.com/watch?v=127354398202548 — ERROR: [facebook] 127354398202548: Cannot parse data
- https://www.facebook.com/steve.yell.1/videos/127354398202548/ — ERROR: [facebook] 127354398202548: Cannot parse data
- Video ID (user video, not a reel): 127354398202548. All pinned forms now exhausted; remaining route is live-browser / FDown browser download (parent job).

