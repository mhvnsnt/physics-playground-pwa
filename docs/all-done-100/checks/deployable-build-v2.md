# Deployable build v2 — one-tap page summary (staging only, no push)

This file is staging only. This job did **NOT push** anything and did
**NOT publish** anything. Jay's push authorisation sits with the
parent agent; the parent does the push / publish.

**No public URL is invented here.** The line below is a placeholder
for the parent to fill in after it actually publishes — do not quote
any `github.io` address as live until the parent has pasted the real
one back from the publish step.

> **Published link (to be pasted by the parent after publishing):**
> `[NO LINK YET — parent pastes the verified link here]`

## What the deployable build contains

- A static PWA, no build step. `index.html` at the repo root.
- Previous all-done HEAD verified in this job:
  `23a846c91b1ed7a1ba067307c2800197d781ae2d` (2026-11-03).
- Service worker `sw.js`, cache `physics-playground-v26` at HEAD
  (local snapshots are older: v19 / v20 / v21 — do not quote those
  as the live version).
- Phone-ready viewport meta:
  `width=device-width, initial-scale=1, viewport-fit=cover`,
  PWA manifest "Physique Lab", `display: standalone`,
  `start_url: "."`.
- Phone-viewport parameters for the live check: **390 × 844**.
  (Stated as parameters here; no live-browser run is claimed.)

## Which labs it contains

Full Lab tab order at HEAD (`lab/lab.js`):

> inspect, jiggle, softbody, fluid, ragdoll, face, faceparams, morph,
> rig, mocap, moveset, fight, funnel, autonomic, collection, touch,
> save, exertion, bulge, glbimport, biomech, showcase, originalviewer

In plain words, the labs that matter most for the phone test:

- **Original Viewer** (`originalviewer`) — the Prisma-like phone
  viewer, built from public UX patterns only: drag to spin, pinch to
  zoom, lights added if the scene has none, camera fits the model,
  clip auto-plays on load where one exists.
- **Lae'zel Biomechanics** (`biomech`) — pulse, breath, fluids and
  soft-tissue deformation, on the model already loaded in the Lab tab.
  It does NOT load a model file itself and does NOT host a GLB.
- **Video Study** (`showcase`) — the owner's six-video study surface.
  The videos themselves are the owner's uploads and are NOT committed
  to the repo.
- Plus: Jiggle Bones, Soft Body, Fluids, Ragdoll, Face / Visemes,
  Face Parameters, Morph Studio, Rig & IK, Mocap Lab, Moveset Viewer,
  Fight & AI, Funnel Sandbox, Autonomic & Bio, Props & Scenes,
  Touch & Poke, Save & Load, Exertion & Intimacy Meter, Softbody
  Grab, Mobile GLB Check, Model Inspector.

All of those lab files were verified present at HEAD in
`phone-viewport-smoke-v2.md` (with SHAs). The local smoke run
(`python3 -m http.server`, curl per file) proved the files a snapshot
contains serve 200; every local 404 was a snapshot-partial gap, not a
repo gap.

## Which models load served vs device-only

### Served — load straight from the published link, no device file

From the snapshot `content/models-data.js` (grep-verified, 0 hits for
Kiriko / GoldenThumbs): Scarlett, Madelyn, Pond, Ryusan, Tobi,
Menajerii, Megami, Chatur, Jessy 2.0, Yeah!-Chan (gal), Spooki, plus
props Halloween toys (HTST), Overwatch themed plugs (OWTBP), Speculum,
Fusta, CandyShop candycorn, Cum Geometry v3.

Note: the snapshot list is the list this smoke could grep locally.
The HEAD `content/models-data.js` starts with the same entries
(Scarlett, Madelyn, Pond, Ryusan, Tobi …). The parent should re-list
the full HEAD model list after its push, rather than treating this
snapshot list as the complete live catalogue.

### Device-only — the link gives the labs, the device gives the file

- **Lae'zel** — served entry, but file `laezel_real.glb` is
  device-only (source `device-only`, IndexedDB, NOT in the repo).
  Her draft profile (`content/profiles/laezel.json`) IS served, but
  it is DRAFT ONLY — defaults + biomechanics systems, NOT confirmed,
  NOT auto-applied as final. Her phone GLB (4,756,452 bytes, Blender
  5.2) stays off the repo under the private-only rule.
- **Kiriko** — NOT a served entry. Phone GLB is local/device-only.
  The published link alone will NOT load her.
- **GoldenThumbs** — NOT a served entry. Phone GLB is
  local/device-only (canonical phone GLB 409,612 bytes, local only).
  The published link alone will NOT load her.

For those three, the in-app route is: Models / Load from this device,
pick the file already on the device, then go to the Lab tab. That is
ordinary use of the app, not a setup task — and it needs no repo
upload and no re-download.

## Exact one-tap open steps — once the parent publishes

These steps start only after the parent has pasted the real published
link. Until then there is nothing to tap, and no step below should be
presented as already done.

1. **One tap:** open the published link the parent pastes
   (`[NO LINK YET — see top of this file]`).
   Open it over `http://` / `https://`, NOT as a `file://` page —
   the service worker needs a real web address to work.
2. **Tap Lab** (the Lab tab at the bottom of the page).
3. **Pick a lab:** tap **Original Viewer** for a plain phone viewer,
   or tap **Lae'zel Biomechanics** for the biomechanics lab.
4. **Pick a model:**
   - For a served model (for example Scarlett or Madelyn), pick it
     from Models — it loads from the link.
   - For Lae'zel, Kiriko or GoldenThumbs, first use Models / Load
     from this device and pick that file on the device, then pick
     the lab in step 3.
5. **Use it like a phone viewer:** 1 finger drag to rotate, 2 fingers
   pinch to zoom / pan. That is the whole interaction — no other
   setup step is part of opening the build.

If the parent instead publishes by serving the same static folder
from a machine on the same Wi-Fi (the pre-Pages route), the same
steps apply, with step 1 replaced by that machine's local address
(`http://<that-machine's-local-IP>:<port>/`) as pasted by the parent.
Again: no address is invented here; the parent pastes the real one.

## What the parent still owes (not Jay homework)

1. **Publish.** Push the staging build (Jay's authorisation is for
   the parent) and publish the static files through the deploy route
   the parent controls, then paste the real link back. The GitHub
   connector cannot flip the Pages source switch itself — that is a
   connector limit, not a gap in the build, and it is parent-side
   work to route around, not a task handed to Jay.
2. **Live check at 390 × 844.** A parent-delegated live-browser /
   real-phone confirmation that: the build opens, the Lab tab shows,
   Original Viewer and Lae'zel Biomechanics are listed, a served
   model loads, tap / rotate / pinch move the view, and a clip
   auto-plays where the model has one (Lae'zel: real clip, excerpt
   1–150; where there is no clip, the lab says so plainly instead of
   pretending to move). This smoke file proves HTTP + viewport meta
   + lab order; it does NOT prove those visible results.
3. **Per-character profile confirmation.** Lae'zel's profile is
   DRAFT ONLY. Confirmation happens in the app's profile preview
   (one tap per character in the preview flow) — recorded here so
   the parent does not present the draft as final.
4. **Post-push re-verification.** After the parent's push, re-read
   HEAD, then serve a fresh full checkout (not the old partial
   snapshots used in v2) and re-run the per-file path list in
   `phone-viewport-smoke-v2.md`. The v2 verdict — no repo gap found
   — must be re-checked against the new HEAD, not carried forward
   on trust.

## What is technically impossible Muse-side (with workaround)

- **Live-browser phone test** — impossible for a generic subagent.
  Workaround: parent-delegated live check above; v2 smoke is the
  pre-check.
- **Pages switch via connector** — no such connector tool exists.
  Workaround: parent-controlled publish route above.
- **Repo-hosting the three device-only GLBs** — barred by the
  private-only / device-only rule. Workaround: served labs +
  in-app device load, as above.
- **Visible "not black / not T-posed / clip plays" proof without
  rendering** — code facts only (lights added if none, camera fits,
  clip auto-plays). Workaround: parent live check confirms it.

## Files in this staging set

- `phone-viewport-smoke-v2.md` — measured HTTP statuses per file,
  HEAD SHAs, snapshot-partial vs repo-gap classification, viewport
  smoke verdict (this file's companion).
- `deployable-build-v2.md` — this file: what the build contains,
  labs, served vs device-only models, one-tap steps, parent-owed
  items. No public URL invented; no push made.
