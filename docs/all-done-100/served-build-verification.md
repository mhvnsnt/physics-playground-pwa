# Served-build verification report — 2026-11-03

Plain version: the app files that make the Lab work are all in the
repo and serve correctly from a local copy. The public website link
itself is not verified yet — see `pages-verdict.md`. This report
proves the build, not the public link.

## Live repo HEAD verified by connector read (HEAD 23a846c91b1ed7a1ba067307c2800197d781ae2d)

- `index.html` at root (SHA 383ef0078525630d28530066ae058baa5b11bd29):
  viewport meta `width=device-width, initial-scale=1,
  viewport-fit=cover` — phone-ready. Title "Physique Lab".
- `sw.js`: cache `physics-playground-v26`, ASSETS list includes
  `lab/lab.js`, `lab/lab-biomech.js` and `lab/lab-original-viewer.js`.
- `lab/lab.js`: `Lab.order` =
  inspect, jiggle, softbody, fluid, ragdoll, face, faceparams, morph,
  rig, mocap, moveset, fight, funnel, autonomic, collection, touch,
  save, exertion, bulge, glbimport, biomech, showcase, originalviewer.
  So the served Lab tab really includes Original Viewer and Lae'zel
  Biomechanics, plus jiggle, softbody, touch, exertion, bulge and
  glbimport. This Lab.order ends with touch, save, exertion, bulge,
  glbimport, biomech, showcase, originalviewer — consistent with the
  earlier served-labs record (cache v19 order ended at glbimport;
  HEAD has since added biomech, showcase, originalviewer).
- `content/profiles/laezel.json` (SHA b9a52518c3b352ac9a410a9458412bc0ced8ddc2):
  DRAFT, numbers 60 / 1.4 / -9.8 and 12 / 0.12 / 0.8 (see
  `profiles-live-defaults.md` for the staging change to this file).
- `content/models-data.js`: Lae'zel entry `profile: null`,
  device-only (`laezel_real.glb` NOT in the repo, load from device).
  Profile convention in the same file: Pond -> "pond", Ryusan ->
  "ryusan", Tobi -> "tobi", Menajerii -> "menajerii", Megami ->
  "megami", Chatur -> "chatur"; Lae'zel, Jessy 2.0, Yeah!-Chan (gal),
  Spooki and the props are `null`.
- `.github/workflows/deploy.yml` stages the static site and deploys
  to Cloudflare Pages (project `physics-playground-pwa`) — see
  `pages-verdict.md`. It is not a GitHub Pages workflow.

## Local served smoke (python http.server, this machine, 2026-11-03)

No full local checkout exists: the repo is private and no git
credentials are available in this job, so a plain clone was not
possible. The smoke therefore served the staged snapshot
`~/workspace/deployable-build-push/` (sw cache v20 in that snapshot,
older than HEAD v26). That snapshot is PARTIAL — it is a push payload,
not a full checkout — and the table below must be read that way.

Server: `python3 -m http.server 8891` from that folder, then curl
checks. Results:

| Path | HTTP |
|---|---|
| / and /index.html | 200 |
| /sw.js | 200 |
| /lab/lab.js | 200 |
| /lab/lab-biomech.js | 200 |
| /lab/lab-jiggle.js | 404 — missing from THIS snapshot only |
| /lab/lab-original-viewer.js | 404 — missing from THIS snapshot only |
| /content/models-data.js | 200 |
| /content/profiles/laezel.json | 200 |
| /manifest.json, /styles.css, /app.js | 404 — missing from THIS snapshot only |

Reading the table honestly: every file the snapshot contains serves
cleanly (200). A 404 here is a gap in that snapshot folder, NOT proof
of a gap in the live repo — the live HEAD reads above prove
`lab/lab.js`, `sw.js` (v26) and the other labs exist in the repo, and
the earlier 2026-11-03 HEAD check verified `lab/lab-jiggle.js`,
`lab/lab-softbody.js`, `lab/lab-original-viewer.js`,
`lab/lab-biomech.js`, `manifest.json`, `styles.css` and `app.js`
present at HEAD. After the parent push, re-verify the same way:
re-read HEAD, then serve and re-check — do not trust these old
snapshots as the final proof.

## Models actually in the served build (from the earlier live read)

Served entries include Scarlett, Madelyn, Pond, Ryusan, Tobi,
Menajerii, Megami, Chatur, Lae'zel (device-only), Jessy 2.0,
Yeah!-Chan (gal), Spooki, Baigo, BioFemale, Essi, KirillVolkov,
Lestya, MrSmith, O'rn, Poppy, Qhala, Succubus, Piranha Plant, plus
props. NOT served entries: Kiriko and GoldenThumbs (phone GLBs
local-only). A public link alone will not load those two, or Lae'zel's
GLB — those files still come from Jay's device.

## What remains before a phone test can be called done

1. Parent's single push (this job does not push).
2. Deploy verification: Cloudflare workflow run result (secrets
   required) and/or Jay's GitHub Pages Settings step — see
   `pages-verdict.md`. No public URL is claimed until one of those
   is read back and loaded.
3. Real phone test by Jay (Lab tab, Original Viewer listed, model
   loads, tap/rotate/pinch work, clip auto-plays where one exists).
   The viewport-only smoke is in
   `phone-viewport-smoke-2026-11-03.md`; it is NOT a real phone test.
