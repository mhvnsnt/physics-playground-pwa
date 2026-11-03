# Deployable build — Lae'zel, in the build (not a standalone demo)

Private, consensual adult NSFW sandbox, adults only. This replaces the
standalone workspace / published HTML demo route for Lae'zel. Do not use a
standalone demo file as the delivery route for her any more — use this build.

## First screen flow (plain words)

1. Open the Physique Lab build (`index.html` — see Deployment below).
2. Lab tab: pick **Lae'zel** from the model list.
   - Lae'zel is **device-only**: the phone GLB `laezel_real.glb`
     (4,756,452 bytes, body 28,997 verts, ~49,058 tris, under 50,000 tris)
     is NOT in this repo. Load it from this device (Models / Load from
     this device, IndexedDB). It stays on the device, never uploaded.
   - If no model is loaded, the Biomechanics lab shows
     "Pick a model first, then return to this lab" and does nothing else.
3. Lab tab: pick **Lae'zel Biomechanics** (last in Lab.order, after
   Mobile GLB Check). It does NOT claim the pointer, so the camera keeps
   working: drag to spin, pinch/scroll to zoom.
4. Controls, simple labels only: Play / Pause, Skin: Clay / Procedural,
   Organs: Off / On, Heartbeat: On / Off, Pelvic pulse: On / Off, Poke,
   Exertion input slider.
   - Play plays the model's embedded clip if one is loaded
     (Lae'zel: BG3 Female Rig.001|Scene, frames 1-501 in the blend).
   - Organs are 9 own-build low-poly ellipsoid proxies, cutaway OFF by
     default, so the normal view is unchanged.
   - Skin is clay by default. Procedural is an own-built colour
     (#c98a6b) + wetness roughness shader, NOT her real textures.
   - Technical detail (formulas, organ anchors, measured numbers) is in
     `docs/laezel-biomechanics.md` and `docs/laezel-wiring.md`, not in
     the lab's main controls.

## What is in the build

- `lab/lab-biomech.js` — served lab, registered as `biomech`.
- `lab/lab.js` — Lab.order ends `..., 'glbimport', 'biomech'`;
  Lab.titles adds `biomech: 'Lae'zel Biomechanics'`.
- `index.html` — loads `lab/lab-biomech.js` after `lab/lab-glbimport.js`.
  No existing lab script was removed or reordered.
- `sw.js` — cache `physics-playground-v20` (was v19), ASSETS adds
  `lab/lab-biomech.js` and `content/profiles/laezel.json`, so a served
  build does not keep serving the old cache.
- `content/models.json` + `content/models-data.js` — Lae'zel entry only:
  licence corrected to CC BY-NC-ND 4.0 (MuscleWomanEnjoyer via SmutBase,
  page-confirmed 2026-11-02), notes updated to the served lab and to
  clay/procedural only. `profile` stays `null` on purpose.
- `content/profiles/laezel.json` — DRAFT profile reference only
  (jiggle defaults, softbody defaults, biomechanics systems, phone
  version, texture-blocked note). It is NOT auto-applied as final:
  `loadProfileFor` in `lab/lab.js` only applies a profile when the
  model entry has a `profile` field, and Lae'zel's entry does not.
  Jay confirms a per-character profile in preview first.
- Already landed, not re-pushed here: `docs/model-ranking-best.md/.json`,
  `docs/laezel-wiring.md`, `docs/laezel-biomechanics.md`,
  `docs/laezel-bone-map.json`, `local/laezel-biomechanics/` system + test.

## GLB route — device-only, with evidence

- Snapshot push (GitHub connector) rejects binary contents, so no GLB,
  blend, rar, texture, or video was pushed in this job.
- No Git LFS route and no release asset route is established in this
  repo for Lae'zel (checked: no LFS config and no Lae'zel release asset
  was found in the repo files read for this job). Do not claim a GLB
  is repo-hosted.
- Route used: device-only, exactly as the 10 all-models entries already
  in `content/models.json` (`source: 'device-only'`, `deviceOnly: true`).

## Deployment — NO verified live URL yet (blocker, read this)

- This repo is a static PWA with no build step: README says
  "open `index.html`". The repo has a CI workflow only
  (`.github/workflows/ci.yml`: unit + syntax tests, then a headless
  browser smoke test served locally with `python3 -m http.server`).
  There is NO deploy job, NO GitHub Pages workflow, and NO CNAME in
  the repo files checked for this job.
- Therefore NO deployable URL is claimed here. A URL in the form
  `mhvnsnt.github.io/physics-playground-pwa` was NOT verified live
  and is NOT presented as the build link — guessing it would be faking
  a link, which this job does not do.
- Exact step Jay must take to get a live Pages link (his repo, his
  Settings — Muse cannot do this step from the connector):
  GitHub repo Settings > Pages > Build and deployment > Source:
  "Deploy from a branch" > Branch: `main`, folder: `/ (root)` > Save.
  After Pages builds, the link GitHub shows on that same Settings page
  is the verified deployable link. Until that page shows it, run the
  build locally: `python3 -m http.server` in a checkout of this repo,
  then open `http://127.0.0.1:8000/` (or open `index.html` directly;
  service-worker caching needs http, not file://, to behave normally).
- If Jay enables Pages, the next job should read back the exact URL
  GitHub shows and verify it loads (Lab tab, Lae'zel Biomechanics
  listed) before reporting it as live.

## Still NOT verified (plainly)

- Phone live test: NOT done.
- Live-browser poke on a real model: NOT done (Poke button code is in
  the lab; the live test is pending).
- Jay per-character profile confirmation: NOT done (profile is DRAFT).
- Real textures: STILL BLOCKED. Her zip contains only the blend,
  101/119 images missing, no separate texture pack on the SmutBase
  page. Clay / procedural only in this build.
- Unreal Editor / Blender retarget application of the 21-job bone map:
  NOT done (needs a GPU/RAM Editor machine; Blender is not installed
  on this VM now). The map itself is ready to apply, not claimed
  as applied.
- Live Pages URL: NOT verified (see Deployment blocker above).
