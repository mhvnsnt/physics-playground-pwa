# Video 367 — RECOVERED via FDown browser route

## Recovery
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v367.mp4` — 3085043 B, h264, 720x1280, 30.0 fps, 19.267 s, SHA-256 `abbcef90b83afa5d2e7341ed2560104baa6be32ea6b7346d0510840f664270ea`.
- Tracked: 578 frames read, pose 578, face 576, hands 578.

## Original pinned-route failure (preserved verbatim from FAILED.md)

# Video 367 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/r/1ETRcTJCHA/
- Reel ID: 1605145504690598
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).
- Exact errors:

## share — https://www.facebook.com/share/r/1ETRcTJCHA/
```
ook.com/share/r/1ETRcTJCHA/
[generic] 1ETRcTJCHA: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/reel/1605145504690598?rdid=umx8EF9xYFHKIZ6w&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fr%2F1ETRcTJCHA%2F
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1605145504690598?rdid=umx8EF9xYFHKIZ6w&share_url=https%3A%2F%2Fwww....%2Fr%2F1ETRcTJCHA%2F
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1605145504690598&_rdr
[facebook] 1605145504690598: Downloading webpage
[facebook] 1605145504690598: Downloading webpage
ERROR: [facebook] 1605145504690598: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/1605145504690598/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1605145504690598/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1605145504690598&_rdr
[facebook] 1605145504690598: Downloading webpage
[facebook] 1605145504690598: Downloading webpage
ERROR: [facebook] 1605145504690598: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## mfacebook — https://m.facebook.com/watch?v=1605145504690598
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=1605145504690598
[facebook] 1605145504690598: Downloading webpage
[facebook] 1605145504690598: Downloading webpage
ERROR: [facebook] 1605145504690598: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.

