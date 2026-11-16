# Video 458 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/r/19dceSqwaQ/
- Reel ID: 2160721151498542
- Owner (from resolve): (unknown)
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v=.
- Exact errors:

## share — https://www.facebook.com/share/r/19dceSqwaQ/
```
ook.com/share/r/19dceSqwaQ/
[generic] 19dceSqwaQ: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/reel/2160721151498542?rdid=e3DusWJfcpXAHHI8&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fr%2F19dceSqwaQ%2F
[facebook:reel] Extracting URL: https://www.facebook.com/reel/2160721151498542?rdid=e3DusWJfcpXAHHI8&share_url=https%3A%2F%2Fwww....%2Fr%2F19dceSqwaQ%2F
[facebook] Extracting URL: https://m.facebook.com/watch/?v=2160721151498542&_rdr
[facebook] 2160721151498542: Downloading webpage
[facebook] 2160721151498542: Downloading webpage
ERROR: [facebook] 2160721151498542: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/2160721151498542/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/2160721151498542/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=2160721151498542&_rdr
[facebook] 2160721151498542: Downloading webpage
[facebook] 2160721151498542: Downloading webpage
ERROR: [facebook] 2160721151498542: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## mfacebook — https://m.facebook.com/watch?v=2160721151498542
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=2160721151498542
[facebook] 2160721151498542: Downloading webpage
[facebook] 2160721151498542: Downloading webpage
ERROR: [facebook] 2160721151498542: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.
