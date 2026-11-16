# Phone-viewport smoke test v2 — SMOKE ONLY, real phone test NOT claimed

Status: **viewport smoke only. This is NOT a live-browser phone test, and
it is NOT a real phone in Jay's hand.** No live browser was driven by this
job — generic subagents cannot operate a live browser — and nothing below
claims a phone browser was opened, a tap was made, or a model was seen
moving on a phone.

This job did **NOT push** anything. These are staging files only. Jay's
push authorisation sits with the parent agent; the parent does the push.
No homework is assigned to Jay in this file.

## Repo HEAD verified first (GitHub connector reads, 2026-11-03)

Previous all-done HEAD, re-confirmed in this job:

- HEAD: `23a846c91b1ed7a1ba067307c2800197d781ae2d`
  (2026-11-03T13:38:39Z, "Get it all done 100%: textured+compressed Kiriko
  phone GLB, USD test, Diffeomorphic install (import blocked on .duf/.dbz),
  Wiggle 2 bake unblocked, GoldenThumbs 93/160 reconciled, profiles draft,
  Pages check, phone-viewport smoke")
- `index.html` (root) — SHA `383ef0078525630d28530066ae058baa5b11bd29`
- `sw.js` — SHA `44b0f3ca9442d2472bb3a924e9b38473e004231e`,
  cache `physics-playground-v26`
- `lab/lab.js` — SHA `0fa61e751a439463e862db0905949533416c6d39`
- `manifest.json` — SHA `a2e4731c2e2ebffa0da01e996cac1379b3323ed9`
- `content/models-data.js` — SHA `56a9dd1c7db404ed9f148278ab8884e1cd62e539`
- `lab/lab-biomech.js` — SHA `5b150a7a1cce2673c6d61304f7ef550d90a540e5`
- `lab/lab-original-viewer.js` — SHA `97fca67f0702e3684b2fd794a64afa5f5949ac80`
- `lab/lab-showcase.js` — SHA `2d8e314100e35bdea63edd40f586c430ef9321c0`
- `lab/lab-jiggle.js` — SHA `fe4e4414bd81f3baa58aa250c0d9b26a2d237194`
- `lab/lab-softbody.js` — SHA `f1f102183407d5c562e48e7d60e2a607c0d7e7f1`
- `lab/lab-touch.js` — SHA `29b1986084af5752c95a038e5bb7c0ba5a76dc4b`
- `lab/lab-exertion.js` — SHA `7824095de436e8e775f8cb9df23a40f2bd9a7ed4`
- `lab/lab-bulge.js` — SHA `c81236c1a19146d2853e5bb7c0ba5a76dc4b`
- `lab/lab-glbimport.js` — SHA `e6ebf9da78709186e471380aa0d48bd51ef0d59a`
- `styles.css` — SHA `fa18bb968719945a7fa96260ddb767c514b1fc07`
- `app.js` — SHA `c739ae40d5ee0a04a4a0d0ba4675181bffada236`
- `content/profiles/laezel.json` — SHA `b9a52518c3b352ac9a410a9458412bc0ced8ddc2`
  (DRAFT ONLY — defaults + biomechanics systems, NOT confirmed, NOT
  auto-applied as final)

Live `Lab.order` (from `lab/lab.js` at HEAD):

> inspect, jiggle, softbody, fluid, ragdoll, face, faceparams, morph, rig,
> mocap, moveset, fight, funnel, autonomic, collection, touch, save,
> exertion, bulge, glbimport, biomech, showcase, originalviewer

Titles at HEAD: `biomech` = "Lae'zel Biomechanics",
`showcase` = "Video Study", `originalviewer` = "Original Viewer".
So the served build's Lab tab really does end in
**biomech, showcase, originalviewer**, as the task brief states.
The served build is a static PWA: `index.html` at the root, no build step.

## Phone-viewport parameters used in this smoke (no live browser)

- Viewport parameters: **390 × 844 CSS pixels** (width × height).
  This is the phone size the parent's live check should use; it is stated
  here as parameters only, not as a rendered screenshot or a browser run.
- Viewport meta, verified in HEAD `index.html` and in both local
  snapshots below:
  `width=device-width, initial-scale=1, viewport-fit=cover`
- PWA markers at HEAD: `manifest.json` (name "Physique Lab",
  `display: standalone`, `start_url: "."`), `mobile-web-app-capable`,
  `apple-mobile-web-app-capable`. The layout is driven by that viewport
  meta and the page's own mobile-first styles — no fixed desktop width
  was found blocking a phone viewport in the files checked.
- Tap / rotate / pinch, from code read (not a phone observation):
  the Original Viewer lab leaves pointer handling to OrbitControls —
  drag to spin, pinch to zoom — lights are added if the scene has none
  (so a model is never black just for missing lights), the camera fits
  the model on entering the lab, and a clip auto-plays on load where
  one exists. These are code facts, not phone observations.

## Local served-build smoke (python http.server, measured 2026-11-03)

Method: `python3 -m http.server` bound to 127.0.0.1, one port per
snapshot, then `curl` for each path. A 404 body from this server is
335 bytes (the server's own error page) — that size is how a missing
snapshot file shows up, versus a real file's byte count.

Best available served-build snapshot, primary: `deployable-build-push`
(sw cache v20, Lab.order ending `biomech`). Cross-check snapshot:
`original-first-push` (sw cache v21, Lab.order ending
`biomech, originalviewer`, and the only local snapshot that actually
contains `lab-original-viewer.js`). Third snapshot:
`push-friendideas-served` (sw cache v19).

**No single local snapshot matches HEAD.** None of them is v26, and
none contains every lab file. They are partial push payloads, not full
checkouts. That is a snapshot limitation, stated plainly below — it is
NOT a repo gap, because every file below that 404s locally was
re-verified present at HEAD in the section above.

### Primary snapshot: deployable-build-push (port 8891)

| Path | HTTP | Bytes | Verdict |
|---|---|---|---|
| `/` | 200 | 16551 | Served |
| `/index.html` | 200 | 16551 | Served |
| `/lab/lab.js` | 200 | 28947 | Served |
| `/lab/lab-biomech.js` | 200 | 12721 | Served |
| `/lab/lab-original-viewer.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `97fca67f…`) |
| `/lab/lab-showcase.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `2d8e3141…`) |
| `/lab/lab-jiggle.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `fe4e4414…`) |
| `/lab/lab-softbody.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `f1f10218…`) |
| `/lab/lab-touch.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `29b19860…`) |
| `/lab/lab-exertion.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `7824095d…`) |
| `/lab/lab-bulge.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `c81236c1…`) |
| `/lab/lab-glbimport.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `e6ebf9da…`) |
| `/content/models-data.js` | 200 | 10932 | Served |
| `/content/models.json` | 200 | 10848 | Served |
| `/manifest.json` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `a2e4731c…`) |
| `/styles.css` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `fa18bb96…`) |
| `/app.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `c739ae40…`) |
| `/sw.js` | 200 | 2964 | Served, but cache v20 in this snapshot, NOT the HEAD v26 |

### Cross-check snapshot: original-first-push (port 8892)

| Path | HTTP | Bytes | Verdict |
|---|---|---|---|
| `/` | 200 | 16608 | Served |
| `/index.html` | 200 | 16608 | Served |
| `/lab/lab.js` | 200 | 29002 | Served |
| `/lab/lab-biomech.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD (SHA `5b150a7a…`) |
| `/lab/lab-original-viewer.js` | 200 | 5114 | Served here; proves the viewer file serves cleanly over HTTP |
| `/lab/lab-showcase.js` | 404 | 335 | Snapshot-partial ONLY — present at HEAD |
| `/lab/lab-jiggle.js`, `/lab/lab-softbody.js`, `/lab/lab-touch.js`, `/lab/lab-exertion.js`, `/lab/lab-bulge.js`, `/lab/lab-glbimport.js` | 404 | 335 each | Snapshot-partial ONLY — all present at HEAD |
| `/content/models-data.js`, `/content/models.json` | 404 | 335 each | Snapshot-partial ONLY — present at HEAD |
| `/manifest.json`, `/styles.css`, `/app.js` | 404 | 335 each | Snapshot-partial ONLY — all present at HEAD |
| `/sw.js` | 200 | 2996 | Served, cache v21 in this snapshot, NOT the HEAD v26 |

### Third snapshot: push-friendideas-served (port 8893)

| Path | HTTP | Bytes | Verdict |
|---|---|---|---|
| `/`, `/index.html` | 200 | 16508 | Served |
| `/lab/lab.js` | 200 | 28900 | Served |
| `/lab/lab-biomech.js`, `/lab/lab-original-viewer.js`, `/lab/lab-showcase.js`, `/lab/lab-jiggle.js`, `/lab/lab-softbody.js`, `/lab/lab-touch.js`, `/lab/lab-exertion.js`, `/lab/lab-bulge.js`, `/lab/lab-glbimport.js` | 404 | 335 each | Snapshot-partial ONLY — all present at HEAD |
| `/content/models-data.js`, `/content/models.json`, `/manifest.json`, `/styles.css`, `/app.js` | 404 | 335 each | Snapshot-partial ONLY — all present at HEAD |
| `/sw.js` | 200 | 2906 | Served, cache v19 in this snapshot, NOT the HEAD v26 |

Note on cache versions: this v2 run confirms the cache strings are
v19 (`push-friendideas-served`), v20 (`deployable-build-push`) and
v21 (`original-first-push`) — matching the v1 table. In every case
the local cache version is older than HEAD v26, so the parent must
not quote a local snapshot's cache version as the live version. The
live version is v26, from the HEAD read above.

## How to read every 404 in this file

- **404 in a local snapshot + present at HEAD = snapshot-partial gap.**
  Every 404 in the tables above falls in this bucket. It proves nothing
  about the live repo.
- **404 in a local snapshot + absent at HEAD = repo gap.** There are
  **zero** such cases in this run: all 18 paths checked were verified
  present at HEAD (index, all listed labs, models-data, models.json is
  in the HEAD sw ASSETS list, manifest, styles, app, sw).
- The parent's post-push verification should therefore be: re-read HEAD
  (it should still be v26 / the new push HEAD), then serve a fresh
  full checkout — not one of these old partial snapshots — and re-run
  this same path list. Do not trust these old snapshots as the live
  build.

## Models: served vs device-only (read this before any phone test)

Snapshot `content/models-data.js` grep (0 hits for Kiriko, 0 hits for
GoldenThumbs) lists, in order: Scarlett, Madelyn, Pond, Ryusan, Tobi,
Menajerii, Megami, Chatur, Lae'zel, Jessy 2.0, Yeah!-Chan (gal),
Spooki, plus props Halloween toys (HTST), Overwatch themed plugs
(OWTBP), Speculum, Fusta, CandyShop candycorn, Cum Geometry v3.

- **NOT in the served model list: Kiriko and GoldenThumbs.** Their
  phone GLBs are local/device-only files. GitHub code search for
  `Kiriko` and for `GoldenThumbs` in this repo returned total_count 0
  (with `incomplete_results: true`, so that search is supporting
  evidence only, not the sole proof — the grep + the task brief + the
  v1 served list all agree). A published link alone will NOT load them.
- **Lae'zel's served entry is device-only:** file `laezel_real.glb`,
  source `device-only`, loaded from Jay's device (IndexedDB), NOT from
  the repo — even though her entry and her draft profile
  (`content/profiles/laezel.json`) are served. Her phone GLB
  (4,756,452 bytes, generated locally in Blender 5.2) is not in the
  repo. The same device-only rule applies to the other device-only
  entries in that file.
- Consequence for the phone test: the published link gives Jay the
  labs; his device gives him the model files for Lae'zel, Kiriko and
  GoldenThumbs. Served models (Scarlett, Madelyn, Pond, and the rest
  above) should load from the link with no device file.

## Viewport smoke verdict

- **PASS as a smoke, NOT as a phone test:** every file a snapshot
  actually contains serves 200 over plain HTTP; the viewport meta is
  phone-ready (`width=device-width, initial-scale=1,
  viewport-fit=cover`); the HEAD Lab.order ends in biomech, showcase,
  originalviewer; and all locally-404ing files are proven present at
  HEAD, so there is no repo gap found by this smoke.
- **NOT DONE, and not claimed:** live-browser rendering at 390 × 844,
  tap / rotate / pinch on a real phone, a model visibly not black and
  not stuck in a T-pose, and a clip visibly auto-playing. Those need a
  live browser / real phone, which this subagent cannot do. See
  `deployable-build-v2.md` for what the parent still owes and how it is
  covered without giving Jay homework.

## What remains technically impossible Muse-side (with workaround)

1. **Live-browser / real-phone rendering.** Impossible for this
   subagent (no live-browser operation). Workaround: parent delegates
   a live-browser check at 390 × 844 once it publishes; this smoke is
   the pre-check, not a substitute.
2. **Flipping the GitHub Pages switch via connector.** No GitHub
   connector tool enables Pages or sets a Pages source (verified in
   the v1 pages check from the live tool catalogue). Workaround: the
   parent publishes the same static files through the deploy route it
   controls — see `deployable-build-v2.md`. This is parent-side work,
   not a task handed to Jay.
3. **Putting Kiriko / GoldenThumbs / Lae'zel GLBs into the repo.**
   Barred by the private-only / device-only rule for those files.
   Workaround: served labs + in-app "Load from this device" for those
   three; no repo upload, no re-download step for Jay beyond picking
   the file already on his device inside the app.
4. **Proving "not black / not T-posed / clip plays" without rendering.**
   Code facts only (lights added if none, camera fits model, clip
   auto-plays where one exists). Workaround: parent live check
   confirms the visible result; this smoke does not pretend to.
