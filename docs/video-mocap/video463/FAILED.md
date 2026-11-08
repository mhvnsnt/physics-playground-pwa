# Video 463 — FAILED (pinned route)

- Share (verbatim): https://x.com/bedras/status/2118032735096787387
- Reel/Status ID: 2118032735096787387
- Owner (from resolve): bedras
- Forms tried, in order: yt-dlp status, gallery-dl status.
- Exact errors:

## ytdlp-status — https://x.com/bedras/status/2118032735096787387
```
[twitter] Extracting URL: https://x.com/bedras/status/2118032735096787387
[twitter] 2118032735096787387: Downloading guest token
ERROR: [twitter] 2118032735096787387: Unable to download JSON metadata: The read operation timed out (caused by TransportError('The read operation timed out'))
```

## gallerydl-status — https://x.com/bedras/status/2118032735096787387
```
[twitter][info] Requesting guest token
/usr/lib/python3/dist-packages/urllib3/connectionpool.py:1112: InsecureRequestWarning: Unverified HTTPS request is being made to host 'hatch-egress-proxy'. Adding certificate verification is strongly advised. See: https://urllib3.readthedocs.io/en/latest/advanced-usage.html#tls-warnings
  warnings.warn(
[twitter][warning] HTTPSConnectionPool(host='api.x.com', port=443): Read timed out. (read timeout=30)
[twitter][error] An unexpected error occurred: KeyError - 'guest_token'. Please run gallery-dl again with the --verbose flag, copy its output and report this issue on https://codeberg.org/mikf/gallery-dl/issues .
```

Remaining route: browser pass on the X post (parent job — account may be age-restricted/login-gated). No sign-in, no cookies, no bypass used here.
