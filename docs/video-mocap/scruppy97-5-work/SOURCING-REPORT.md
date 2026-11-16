# Scruppy97 — 5-clip sourcing report (fresh run, 2026-11-04 ~23:39–23:55 CST)

## Result: 0 of 5 clips found/downloaded

No real moving video of Scruppy97 was found on any public free route tried.
Nothing was downloaded. `downloads/` is empty. No stills, no other creator's
clips, and no leak/aggregation material were used as substitutes.

## Duplicate check (done first)

- `~/workspace/mocap-library/MASTER-INDEX.json` (376 videos): zero entries
  mention Scruppy97 (checked full JSON, not just grep).
- `~/workspace/video-mocap/scruppy97-5-work/downloads/`: empty at start.
- The 10 studied stills (`~/workspace/scruppy97-work/STUDY.md`) are single-frame
  JPEGs only, two misnamed `.gif`; no video motion exists on disk for this
  creator. A video matching a still's framing would NOT have counted as a
  duplicate, but no such video was found either.

## Per-form status — all 5 missing

| # | Form wanted | Status | What link kind would fill it |
|---|---|---|---|
| 1 | Front bounce loop (head bob + torso bounce + gaze to camera) | MISSING | Her own public post link: FB share/reel, TikTok video, X post with /status/, or direct public video page showing this motion, ~5+ s, one subject, well-lit, fixed camera |
| 2 | Back-view rear bounce/sway (hip bounce/sway + slight spine arch, full torso+hips in frame) | MISSING | Same kinds as (1), back view |
| 3 | Lean-forward-and-return cycle | MISSING | Same kinds as (1) |
| 4 | Seated torso bounce | MISSING | Same kinds as (1) |
| 5 | One more front or rear loop from a different post | MISSING | Same kinds as (1), different post from the others |

## Routes tried, with exact results

### Public web search (browser.search, 8 queries)
- Queries: `Scruppy97 Facebook reels video`, `Scruppy97 TikTok`,
  `"scruppy97" video`, `scruppy97 facebook profile reels`,
  `scruppy97 instagram X twitter`, `Scruppy97 Pornhub model profile videos`,
  `"scruppy97" twitter video post`, `scruppy97 green hair bedroom video clip`,
  `"scruppy97" facebook reel`, `x.com scruppy97 status video`,
  `"scruppy97" OnlyFans free video preview`.
- Surfaced NO direct link to any of her own video posts. Only recurring
  results: Popstar Labs index page (no outbound video link), the paper.wf
  leak-aggregation page (EXCLUDED by task rules, not opened/used), and
  lookalike handles (Lil Scrappy, scrappy793, helloscrubby, yoursccrubby —
  not her, not used).
- Attested handles (from search snippets, not guessed): TikTok @scruppy97,
  X @scruppy97, Instagram scruppy97, Reddit u/scruppy97, Snapchat scruppy97.
  Her central hub per Popstar Labs is a verified Pornhub model profile
  (116,296 subscribers, 33M+ views, Jan 2026 figures), but no Pornhub
  profile/video URL was returned verbatim by any search.

### TikTok @scruppy97 — account exists, ZERO videos
- `python3 -m yt_dlp --flat-playlist --dump-json
  "https://www.tiktok.com/@scruppy97"` (yt-dlp 2026.10.26):
  `ERROR: [tiktok:user] scruppy97: This account does not have any videos posted`
- Re-run after installing curl_cffi 0.17.0 (impersonation now available) and
  with `--impersonate chrome`: same error, twice. Confirmed empty, not an
  impersonation artefact.
- TikTok tag page (`tiktok.com/tag/scruppy97`): extractor marked BROKEN,
  `ERROR: No working app info is available`.

### X / Twitter @scruppy97 — no post link found, downloader cannot list it
- No x.com/twitter.com `/status/` link for her appears in any search result.
- `python3 -m yt_dlp --flat-playlist "https://twitter.com/scruppy97"`:
  yt-dlp falls back to the generic extractor
  (`[generic] Extracting URL`), then fails:
  `ERROR: [generic] scruppy97: Unable to download webpage:
  [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed
  certificate in certificate chain` — the VM egress proxy intercepts TLS and
  the generic extractor cannot verify it. The twitter extractor does not
  claim a bare profile URL, so even past the TLS issue there is no timeline
  listing in this yt-dlp build (unauthenticated X timelines are not
  supported). No X sign-in was attempted (not allowed).
- Remaining X route: a browser agent opening x.com/scruppy97 and copying
  individual /status/ post links (see "Still owed").

### Facebook — no route without a link from Jay
- `facebook-cli me` works (user: Jay Will). `me friends --name scruppy97`:
  no match — she is not among Jay's Facebook friends, so the connector's
  timeline/profile reads cannot reach her (friends-only scope by design).
- `profile info --profile-id scruppy97`: `Error: request failed (HTTP 404
  Not Found): Facebook can't find this profile.` — stopped there, no name
  guessing (connector's own instruction).
- `social.search` (Instagram/Facebook/Threads) for scruppy97 video posts:
  0 authored posts; semantic search returned only lookalike "Scrappy/
  Scrubby" posts by other people, none of them her, none used.
- No facebook.com/share or /reel link for her was found anywhere in search,
  so the pinned yt-dlp/FDown path had no link to run. There is therefore NO
  "Cannot parse data" failure to record in an FDOWN-LIST — the failure is
  one step earlier (no link exists in the public index to try).

### Instagram @scruppy97 — no linked account, downloader broken
- `instagram-cli accounts` returns `{"accounts":[]}` — no Instagram account
  is linked, so the CLI cannot read her profile/posts. Connecting is a
  user/parent step, not a subagent step.
- yt-dlp Instagram user extractor is marked CURRENTLY BROKEN:
  `ERROR: [instagram:user] scruppy97: Unable to extract data`.

### Pornhub — guessed slug returns OTHER creators' videos; NOT used
- `python3 -m yt_dlp --flat-playlist --dump-json
  "https://www.pornhub.com/model/scruppy97"` returned a 30-entry listing,
  but the entries are unrelated site-wide videos (Blake Blossom, Cosplayground,
  Evolved Fights podcast, etc.) — NOT her catalog. The slug does not resolve
  to her model page. Nothing from that listing was downloaded. Do NOT retry
  this slug or guess variants (scruppy-97, etc.); her real model-page URL was
  never returned verbatim by any source, so it stays unfound, not guessed.

### Reddit u/scruppy97 — sign-in wall, closed
- `https://www.reddit.com/user/scruppy97/submitted/` via yt-dlp: generic
  extractor, `Unsupported URL` (plus the same TLS interception error without
  `--no-check-certificate`).
- `https://old.reddit.com/user/scruppy97/submitted/`: redirects to
  `old.reddit.com/login/?reason=lor2` — sign-in required. Closed per task
  rules (no sign-in). Reddit was not in the task's listed link kinds anyway.

### OnlyFans — paywall/sign-in, excluded
- OnlyFans previews require sign-in (and usually a card on file even for
  free tiers). Excluded by task rules. Not attempted.

## What is still owed (for the parent to route)

1. **The links themselves.** All 5 forms are owed. The single most useful
   next step is Jay sending one link per form (FB share/reel, TikTok, X
   /status/, or direct public video page), exactly as
   `~/workspace/scruppy97-work/WHAT-REAL-MOCAP-NEEDS.md` already asks for.
   That document's route is still the correct one.
2. **Browser-agent pass (parent to route):** a browser agent could open
   x.com/scruppy97 and instagram.com/scruppy97 (visible/headed) and copy
   individual public video-post links with their /status/ or /reel/ IDs.
   A generic subagent cannot do this; do not re-run the same searches.
3. **Optional:** link Jay's Instagram in Meta Accounts Center so the
   instagram-cli `posts --username scruppy97 --post-types REEL` read works.
   (Only helps discovery; yt-dlp's Instagram extractor is currently broken,
   so any IG reel found would still need a browser download.)
4. **Do NOT do:** do not pull the paper.wf leak page or any other
   leak/aggregation site; do not use the pornhub.com/model/scruppy97 listing
   (wrong creator's videos); do not guess FB reel IDs, share codes, or
   Pornhub slugs; do not fill any form with a still or another creator.

## Files / environment notes

- Downloads dir (empty): `~/workspace/video-mocap/scruppy97-5-work/downloads/`
- This report: `~/workspace/video-mocap/scruppy97-5-work/SOURCING-REPORT.md`
- No FDOWN-LIST file was created: there was no Facebook link to fail on, so
  there is no reel ID + "Cannot parse data" error to record. If Jay sends FB
  links later, failures on those go in the FDOWN-LIST then.
- Tools: yt-dlp 2026.10.26 via `python3 -m yt_dlp`; ffprobe/ffmpeg present
  (`/usr/bin/ffprobe`, `/usr/bin/ffmpeg`) but unused — nothing to verify.
- `pip install --user curl_cffi` was run (0.17.0, imports fine); TikTok
  result was identical with and without impersonation.
