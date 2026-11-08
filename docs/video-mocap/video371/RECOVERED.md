# Video 371 — RECOVERED via FDown browser route

## Recovery
- FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted.
- File: `v371.mp4` — 2001280 B, h264, 720x1280, 30.0 fps, 12.4 s, SHA-256 `7fb4353a0936a08a41ab2edfc045081b85eaa3304832081cb59be700cb58eff9`.
- Tracked: 372 frames read, pose 363, face 136, hands 240.

## Original pinned-route failure (preserved verbatim from FAILED.md)

# Video 371 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/r/1EjGa16P4Q/
- Reel ID: 961645320106160
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).
- Exact errors:

## share — https://www.facebook.com/share/r/1EjGa16P4Q/
```
facebook.com/share/r/1EjGa16P4Q/
[generic] 1EjGa16P4Q: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/reel/961645320106160?rdid=qTUoFcBVq1INfyPL&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fr%2F1EjGa16P4Q%2F
[facebook:reel] Extracting URL: https://www.facebook.com/reel/961645320106160?rdid=qTUoFcBVq1INfyPL&share_url=https%3A%2F%2Fwww.f...%2Fr%2F1EjGa16P4Q%2F
[facebook] Extracting URL: https://m.facebook.com/watch/?v=961645320106160&_rdr
[facebook] 961645320106160: Downloading webpage
[facebook] 961645320106160: Downloading webpage
ERROR: [facebook] 961645320106160: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/961645320106160/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/961645320106160/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=961645320106160&_rdr
[facebook] 961645320106160: Downloading webpage
[facebook] 961645320106160: Downloading webpage
ERROR: [facebook] 961645320106160: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## mfacebook — https://m.facebook.com/watch?v=961645320106160
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=961645320106160
[facebook] 961645320106160: Downloading webpage
[facebook] 961645320106160: Downloading webpage
ERROR: [facebook] 961645320106160: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.

