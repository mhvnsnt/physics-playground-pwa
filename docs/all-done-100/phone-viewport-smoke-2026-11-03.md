# Phone-viewport smoke — VIEWPORT SMOKE ONLY, real phone test pending

Status: viewport smoke only. This is NOT a real phone test, and the
real phone test is NOT claimed as done. No live browser was driven by
this job (generic subagents cannot operate a live browser). Nothing
below claims a phone browser was opened.

## What was actually checked (2026-11-03)

1. Live repo HEAD `index.html` viewport meta (connector read, SHA
   383ef0078525630d28530066ae058baa5b11bd29):
   `width=device-width, initial-scale=1, viewport-fit=cover`.
2. Local served smoke: `python3 -m http.server 8891` from the staged
   snapshot `~/workspace/deployable-build-push/` (PARTIAL snapshot,
   sw v20; see `served-build-verification.md` for the full table).
   `/`, `/index.html`, `/sw.js`, `/lab/lab.js`,
   `/lab/lab-biomech.js`, `/content/models-data.js` and
   `/content/profiles/laezel.json` all returned 200.
   `/lab/lab-jiggle.js`, `/lab/lab-original-viewer.js`,
   `/manifest.json`, `/styles.css`, `/app.js` returned 404 from this
   snapshot only — they are verified present at live HEAD by the
   connector reads, so those 404s are snapshot gaps, not repo gaps.
3. Phone-viewport dimensions, in code (no live browser claim):
   target phone size 375 x 667 (a standard small phone screen). The
   build is a static page with a Lab tab viewport, driven by the
   viewport meta above and the page's own styles; no fixed desktop
   width was found blocking a phone viewport in the files checked.
   Tap/rotate/pinch behaviour, from the Original Viewer lab code
   checked earlier: tap/rotate/pinch are owned by OrbitControls,
   lights are added if the scene has none (so a model is never black
   just for missing lights), the camera fits the model on entering
   the lab, and a clip auto-plays on load where one exists. These
   are code facts, not a phone observation.

## One-tap preview instructions for Jay's phone (after the build is up)

Route A — Cloudflare deploy (already wired): after the parent push,
the deploy workflow runs (needs the Cloudflare secrets in the repo);
use the URL that workflow / project reports, once it is read back.
Route B — GitHub Pages (needs Jay's Settings step first): Settings >
Pages > Deploy from a branch > main / root > Save, then use the link
GitHub shows on that page. Route C — local, same Wi-Fi, before either
is live: `python3 -m http.server 8000` from the build folder, then on
the phone open `http://<that-machine's-local-IP>:8000/` (the service
worker needs `http://`, not `file://`).

On the phone: tap Lab, pick Original Viewer (or Lae'zel
Biomechanics). For a served model, pick it from Models. For Lae'zel /
Kiriko / GoldenThumbs, load the phone GLB from the device first
(device-only load), then pick the lab.

## What Jay checks on the real phone (still owed, after the build is up)

- [ ] Build opens on his phone, Lab tab shows, Original Viewer listed.
- [ ] A model loads, is not black, is not stuck in a T-pose.
- [ ] Tap / rotate / pinch move the view as expected.
- [ ] A clip auto-plays where the model has one (Lae'zel: real clip,
      excerpt 1-150); where there is no clip, the lab says so plainly
      instead of pretending to move.
- [ ] Per-character profile confirm / change — the staged live
      defaults are 60 / 1.4 / -9.8 and 12 / 0.12 / 0.8 (see
      `profiles-live-defaults.md`); Kiriko jiggle chains are still
      NULL and are not confirmed by this smoke.

Real-phone test: PENDING parent push + deploy verification, then
Jay's step. Not done here.
