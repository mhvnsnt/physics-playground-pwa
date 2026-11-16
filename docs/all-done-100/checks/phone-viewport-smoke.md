# Phone-viewport smoke test — VIEWPORT SMOKE ONLY, real phone test pending

Status: **viewport smoke only. This is NOT a real phone test, and the real
phone test is NOT claimed as done.** Per the 2026-11-03 sequence correction:
Jay cannot do the phone live test until Muse gets the deployable build up, so
the order is **deployable build first, then phone test**. The real-phone test
is marked below as **pending deployable build, then Jay's step**.

No live browser was driven by this job (generic subagents cannot operate a
live browser). Nothing below claims a phone browser was opened.

## What was actually checked

### 1. Live repo HEAD files (GitHub connector reads, 2026-11-03)

All present at HEAD, so the served build is not missing its lab files:

- `index.html` (root), `app.js`, `styles.css`, `manifest.json`
- `lab/lab.js`, `lab/lab-jiggle.js`, `lab/lab-softbody.js`
- `lab/lab-original-viewer.js` (SHA `97fca67f…`), `lab/lab-biomech.js`
- `content/models-data.js`, `content/profiles/laezel.json`
- `sw.js` cache `physics-playground-v26`, ASSETS list includes all of the
  above labs

Live `Lab.order` (from `lab/lab.js` at HEAD):

> inspect, jiggle, softbody, fluid, ragdoll, face, faceparams, morph, rig,
> mocap, moveset, fight, funnel, autonomic, collection, touch, save,
> exertion, bulge, glbimport, biomech, showcase, originalviewer

So the served build's Lab tab really does include **Original Viewer** and
**Lae'zel Biomechanics**, plus jiggle, softbody, touch, exertion, bulge and
glbimport.

### 2. Local served-build smoke (python http.server, on this machine)

Because the repo is private, a plain `git clone` is not available in this
job (no git credentials here; it failed asking for a username), so there is
no full local checkout. The smoke therefore served the local snapshot
directories that hold earlier served builds and checked their own files
over plain HTTP:

| Served directory | index.html | lab/lab.js | lab-original-viewer.js | lab-biomech.js | sw.js | content/models-data.js |
|---|---|---|---|---|---|---|
| `push-friendideas-served` (sw v19) | 200 | 200 | — (not in this snapshot) | — | 200 | — |
| `original-first-push` | 200 | 200 | 200 | — (not in this snapshot) | 200 | — |
| `deployable-build-push` (sw v20) | 200 | 200 | — (not in this snapshot) | 200 | 200 | 200 |

Read the table honestly: each snapshot serves cleanly for the files it
contains, but **no single local snapshot contains every lab file** — they
are partial push payloads, not full checkouts. A snapshot's missing file
(such as `lab-jiggle.js` returning 404 from `push-friendideas-served`) is a
gap in that snapshot folder, NOT proof of a gap in the live repo — the live
HEAD reads above prove those files exist in the repo. The parent's single
push should be verified the same way after it lands (re-read HEAD, then
serve and re-check), not by trusting these old snapshots.

### 3. Phone-viewport dimensions, in code (no live browser claim)

- Live `index.html` viewport meta:
  `width=device-width, initial-scale=1, viewport-fit=cover`.
- Target phone size used for this smoke: **375 × 667** (a standard small
  phone screen). The build is a static page with a Lab tab viewport, so the
  layout is driven by that viewport meta and the page's own styles — no
  fixed desktop width was found blocking a phone viewport in the files
  checked.
- Tap/rotate behaviour, from the Original Viewer lab code checked earlier:
  tap/rotate/pinch are owned by OrbitControls, lights are added if the scene
  has none (so a model is never black just for missing lights), the camera
  fits the model on entering the lab, and a clip auto-plays on load where
  one exists. These are code facts, not a phone observation.

## Models actually present in the served build — read this before testing

From live `content/models-data.js` (generated from `content/models.json`),
the served model entries are: Scarlett, Madelyn, Pond, Ryusan, Tobi,
Menajerii, Megami, Chatur, Lae'zel, Jessy 2.0, Yeah!-Chan (gal), Spooki,
Baigo, BioFemale, Essi, KirillVolkov, Lestya, MrSmith, O'rn, Poppy, Qhala,
Succubus, Piranha Plant, plus props (Halloween toys, Overwatch themed
plugs, Speculum, Fusta, CandyShop candycorn, Cum Geometry v3) and Quaternius
/ KayKit practice bodies.

**Not in the served model list:** Kiriko and GoldenThumbs. Their phone GLBs
are local-only files (Kiriko: body-only phone GLB plus the full original
`.blend`; GoldenThumbs: canonical phone GLB 409,612 bytes, local only).
They are NOT served entries, so a Pages link alone will not load them.

**Lae'zel's entry is device-only:** `laezel_real.glb`, source
`device-only`, loaded from Jay's device (IndexedDB), NOT from the repo —
even though its entry and its draft profile are served. The same applies to
the other device-only entries. This is exactly why the phone test waits for
the deployable build AND Jay's device together: the Pages link gives him the
labs, and his device gives him the model files.

## One-tap preview instructions for Jay's phone

### Route A — Pages route (once live; needs Jay's Settings step first)

1. Jay does the Settings step in `pages-check.md` (Settings > Pages >
   Deploy from a branch > main / root > Save) and copies the link GitHub
   shows on that page.
2. On his phone, open that link (one tap from the chat once it is pasted).
3. Tap **Lab**, pick **Original Viewer** (or **Lae'zel Biomechanics**).
4. For a served model, pick it from Models. For Lae'zel / Kiriko /
   GoldenThumbs, load the phone GLB from his device first (device-only load),
   then pick the lab.

### Route B — local route (same Wi-Fi, before Pages is live)

1. On the machine serving the build: `python3 -m http.server 8000`
   from the build folder.
2. On Jay's phone browser (same Wi-Fi): open
   `http://<that-machine's-local-IP>:8000/` — the service worker needs
   `http://`, not `file://`.
3. Same taps as Route A from step 3 on. Device-only model files still have
   to be loaded from his device.

## What Jay checks on the real phone (still owed, after the build is up)

- [ ] Build opens on his phone, Lab tab shows, Original Viewer is listed.
- [ ] A model loads, is not black, is not stuck in a T-pose.
- [ ] Tap / rotate / pinch move the view as expected.
- [ ] A clip auto-plays where the model has one (Lae'zel: real clip,
      excerpt 1–150); where there is no clip, the lab says so plainly
      instead of pretending to move.
- [ ] Per-character profile confirm / change (see
      `../docs/all-done-profiles-preview.md`) — one tap per character.

**Real-phone test: PENDING deployable build, then Jay's step. Not done here.**
