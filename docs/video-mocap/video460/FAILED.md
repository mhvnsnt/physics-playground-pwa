# Video 460 — FAILED (pinned route)

- Share (verbatim): https://www.facebook.com/share/r/1Myjh6RqkS/
- Reel ID: 1151587437405513
- Owner (from resolve): (unknown)
- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v=.
- Exact errors:

## share — https://www.facebook.com/share/r/1Myjh6RqkS/
```
ook.com/share/r/1Myjh6RqkS/
[generic] 1Myjh6RqkS: Downloading webpage
[redirect] Following redirect to https://www.facebook.com/reel/1151587437405513?rdid=bd5iPWijJteBdeO2&share_url=https%3A%2F%2Fwww.facebook.com%2Fshare%2Fr%2F1Myjh6RqkS%2F
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1151587437405513?rdid=bd5iPWijJteBdeO2&share_url=https%3A%2F%2Fwww....%2Fr%2F1Myjh6RqkS%2F
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1151587437405513&_rdr
[facebook] 1151587437405513: Downloading webpage
[facebook] 1151587437405513: Downloading webpage
ERROR: [facebook] 1151587437405513: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

## reel — https://www.facebook.com/reel/1151587437405513/
```
[facebook:reel] Extracting URL: https://www.facebook.com/reel/1151587437405513/
[facebook] Extracting URL: https://m.facebook.com/watch/?v=1151587437405513&_rdr
[facebook] 1151587437405513: Downloading webpage
[facebook] 1151587437405513: Downloading webpage
ERROR: [facebook] 1151587437405513: Unable to download webpage: Remote end closed connection without response (caused by TransportError('Remote end closed connection without response'))
```

## mfacebook — https://m.facebook.com/watch?v=1151587437405513
```
[facebook] Extracting URL: https://m.facebook.com/watch?v=1151587437405513
[facebook] 1151587437405513: Downloading webpage
ERROR: [facebook] 1151587437405513: Unable to download webpage: 111489 bytes read (caused by <IncompleteRead: 111489 bytes read>); please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
```

Remaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.
