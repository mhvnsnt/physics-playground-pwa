# SmutBase — get them all in, inventory + download queue

Source: 186 unique SmutBase project URLs sent by Jay in 15 bare-URL batch messages, 2026-11-02 18:00–18:46 CST.
File: ~/workspace/failed-unverified-2026-11-03/user-sent-smutbase-urls.json (verified by parent).

## Counts (verified, not estimated)
- Total URLs: 186
- With a snapshot title on record (matched by project UUID): 82
- Without a snapshot title: 104 — these MUST be titled in a live browser first (page title, creator, licence), then downloaded. No title was invented here.
- URL also in queue v2: 13
  - Of those, queue status DOWNLOADED: 2 (Lae'zel, Chun-li Summer — files already on disk, do NOT re-download)
  - Queue status NOT DOWNLOADED: 11 (Ultimate Cum Library v2, D.va set, Domina 1.0, Dara-San, KinoPeach/Wii-fit trainer, Fluid Painter NSFW, Widowmaker Spider v4.6, NaughTyRig, Toybox: Rigged Insertables, Nyotengu v1.2, Pharah v2.0)
- Not in queue v2 at all: 173
- Already downloaded under queue v2 (32 names, separate from the 186 URL set, verified in earlier work — do NOT re-download): Adri, Kiriko Blacked, Qhala, Daldri, Kasumi, Melanie Hazelton, Lae'zel, Chun-li Summer, Conduit, Jessy 2.0, Astra, Rahkasa, GoldenThumbs, Build-A-Bod, Studio Female, Wolf versions, Spooki, YeahGal, YeahBoy, HTST/HTST2, Milking v1.02/v1.03, Ann, candycorn, Speculum, Fusta, Cum Geometry v3, OWTBP, MPFB system assets.
- Strict title matches to old "NOT RECOVERED" rows (verified earlier): 3 — Wetness Shader, Colette Tatou 2.0, Ahsoka Tano. Weak matches were rejected (e.g. Cum launcher is NOT Cum Geometry v3).

## Downloads completed in THIS job: 0
Reason, plainly: smutba.se text fetch is blocked by policy for a generic subagent (browser.open returned "Domain smutba.se is blocked by policy", one attempt only, not repeated), and SmutBase downloads in this project have always gone through the live browser (download button, one at a time). A generic subagent cannot do that route. This is a BROWSER REQUIREMENT for the parent, not a completed download.

## What the parent live-browser task must do, in order
1. Title the 104 untitled URLs: visit each, record page title, creator, licence, file name — one at a time, never parallel.
2. Download, one at a time, SmutBase never parallel, adult free route only, no gate bypass:
   - First the 80 titled URLs that are not already downloaded (82 titled in total, minus Lae'zel and Chun-li Summer, which are already downloaded — check title at download time before assuming a match).
   - Then the 11 URL-overlap NOT DOWNLOADED queue items.
   - Then the newly titled 104, matched against queue rows by exact title only, never by a similar name.
3. At download time, record per item: name, creator, licence, file name, size, SHA-256, page URL verbatim. If a page is dead/blocked, record URL + error plainly, do NOT fake a file.
4. Stage files, do NOT claim "in repo" until verified:
   - Phone GLB / model files <25 MB: staged for parent browser web upload, exact dest paths under examples/, keep staged filenames, never rename via GitHub's file editor (that corrupted a binary before).
   - Files >25 MB: listed for credentialed direct git push, with size/SHA.
   - NEVER use MCP create_or_update_file or snapshot push for binaries (proven corrupt / text-only).
   - NEVER push .blend originals as phone files.

## Files in this job
- smutbase-download-queue.json — all 186 URLs with first-sent time, snapshot title or null, queue-v2 match, and download action per URL.
- fb-study-report.md — consolidated Facebook study (separate part of this job).

## Still needs Jay / parent
- Live-browser download task for the 184 not-yet-downloaded URLs in this set (186 minus 2 URL-overlap downloaded). No resend needed from Jay — all links are in the queue file above.
- For Facebook failed videos: live-browser download or Jay upload (see fb-study-report.md).
