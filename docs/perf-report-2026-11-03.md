# Performance diagnosis + staged patch — Physique Lab, 2026-11-03

Plain words first: the site was slow and black for real, measurable reasons,
not because of the phone. The patch below fixes the biggest ones. It is
STAGED ONLY — not pushed, not live-measured yet. Do not call the site fast
until the parent pushes it, re-measures the served site, and records a
headed-browser video of it loading. This job cannot run a live browser
(generic subagent), so headed proof is owed by the parent.

## What Jay saw (2026-11-03 ~14:14, live test)

Nothing rendering, loads way too slow, black screens, doesn't play.

## Diagnosis — measured on the live site https://physics-playground-pwa.vercel.app

All numbers below were measured 2026-11-03 from the served site (HEAD
461b0c3a, cache v43), not guessed.

### 1. 87 scripts load on boot — 2.09 MB raw, 640 KB on the wire

- `index.html` (18,549 B) lists 87 `<script>` tags + 2 stylesheets, all
  parser-blocking, no `defer`, no lazy loading.
- Summed raw size of those 89 assets: 2,088,790 B (2,040 KiB).
  With Vercel's Brotli/gzip (proven: three.min.js 607,784 B raw →
  154,633 B gzipped; lab.js served with `Content-Encoding: br`), the wire
  total is 640,372 B (625 KiB). Vercel compression already works — the
  problem is how MUCH is loaded, not that it is uncompressed.
- Biggest boot files (raw): three.min.js 607,784 B; FBXLoader 99,881 B;
  GLTFLoader 103,311 B; matter 83,476 B; menus-v3 63,152 B;
  menus-v3-scaling 37,845 B; immersive-menus 35,588 B; menus-v5 33,689 B;
  menus-organized 30,924 B. Menus v3 + v4 + v5 ALL load on every boot
  (~160 KB raw combined) even though v5 supersedes v3/v4.
- Sequential fetch of all 89 assets took ~83 s summed (browsers fetch
  ~6 in parallel, so wall time is less, but on a phone connection with
  parse + execute of 2 MB of JS, first paint is still many seconds late).

### 2. The viewer auto-loads a 20 MB model before you pick anything

- `model-viewer.js` ends with `if (MODELS.length) selectModel(0);`.
  Model 0 is Scarlett: `examples/scarlett/Scarlett.glb`, 19,910,992 B raw,
  10,010,874 B on the wire (Brotli). That downloads on EVERY first visit,
  before the user taps anything.
- Other served models are the same scale: Megami 19.5 MB, Piranha Plant
  20.4 MB, O'rn 20.0 MB, Menajerii 13.9 MB, Essi 12.7 MB. None of these
  should ever download on boot.
- On top of the model, viewer init also downloads a 1,657,733 B HDRI
  (`content/env/blue_photo_studio_1k.hdr`) and brick floor textures
  (colour map alone 4,417,304 B, plus roughness + normal maps) — over
  6 MB of environment dressing, before any model is picked.

### 3. The service worker precaches 193 files / 7.5 MB on first visit

- `sw.js` (cache v43) precaches 193 entries totalling 7,528 KiB raw,
  including docs, test files (`.test.mjs`), Python tools, mocap JSON,
  profiles, and old menus — and it uses `cache.addAll()`, which fails
  the WHOLE install if any single file fails.
- That precache download competes with the page's own 87 scripts for
  bandwidth on first visit. The worker IS registered (app.js line 567),
  and its fetch handler is cache-first, so a stale v43 cache can also
  keep serving old files until the worker updates.
- All 193 real precache paths returned HTTP 200 when checked (the only
  "404s" in the check were false positives from the words install /
  activate / fetch / GET inside the worker code itself).

### 4. Why black screens, specifically

- Viewer canvas background is `0x0a0e14` (near-black), canvas-wrap
  background `#0a0e14`, boot overlay `#0d1117` full-screen dark.
  With no model loaded, the canvas is a dark rectangle by design.
- The boot overlay is created by `lab-boot.js`, which loads near the
  END of the 87 scripts — so on a slow load the user sees dark/blank
  for a long time before any menu appears.
- `lab/lab.js` creates its WebGL renderer at top level with NO
  try/catch: if WebGL fails, the script dies silently and the Lab tab
  stays black with no message.
- There is no global error panel anywhere: a failed script or a failed
  model download shows only a toast for 1.6 s ("Could not load X") or
  nothing at all.
- 10 model-list entries reference root `.glb` paths that return 404
  when fetched directly (laezel_real.glb, jessy_phone.glb,
  yeahgal_phone.glb, spooki_phone.glb, htst_phone.glb, owtbp_phone.glb,
  speculum_phone.glb, fusta_phone.glb, candycorn_phone.glb,
  cum_geometry_phone.glb). The viewer code guards device-only entries
  before fetching, so the headed test must confirm tapping one shows
  the "load from this device" message, not a failed download.

### 5. What is NOT the problem

- Vercel compression works (Brotli/gzip proven above).
- The service worker file itself is small (6,453 B raw, 1,888 B wire).
- HTTP `Cache-Control: public, max-age=0, must-revalidate` means the
  browser revalidates each reload; the fix is the service-worker shell
  cache, NOT long HTTP caching of unversioned files (that would risk
  serving stale code after a push — deliberately NOT done).

## The patch (staged, text/code only, NOT pushed)

Staged in `stage/` (full files) plus `stage/base/` (the served originals
they were derived from). Parent pushes from a re-verified HEAD; this job
pushed nothing, to avoid sibling races.

| File | Change |
|---|---|
| `lab/lab-perf-boot.js` (NEW, 7.5 KB) | First script in `<head>`. Global error panel + Retry (never a black page), WebGL probe with a plain message if 3D is unavailable, lazy loader `window.PerfLoad` with groups (lab-menus = v5 only, physics, face, anatomy, scaling, extras, demos), phone pixel-ratio cap 1.5, boot-shell hide logic (first frame, or 8 s max — never traps the user). |
| `index.html` | Bright inline first-paint CSS + bright boot shell with a real progress bar and a `<noscript>` message, in the HTML itself (shows before any JS). Boot scripts cut from 87 to 19, all `defer`. Everything else becomes a `PerfLoad` lazy group, loaded when its tab/feature opens. Menus v3/v4 are NOT on boot (v5 is current). |
| `sw.js` → cache v44 | Precaches ONLY the app shell: 28 files (index, styles, manifest, perf-boot, boot scripts, icons). No docs, no tests, no tools, no `.glb` ever. Per-file install (one bad file no longer kills the whole cache). Models + content JSON are network-first with cache fallback. |
| `model-viewer.js` | Bright canvas background `0xdfe8f2` (bright, per Jay's no-dark rule). HDRI + brick floor deferred to 1.5 s AFTER the first frame (procedural room + grid render instantly). NO auto-load: the list renders, the bright grid scene renders, and nothing downloads until a row is tapped (plain text "Pick a model — nothing loads until you pick it", never a placeholder figure). Pixel-ratio cap 1.5. First-frame flag `window.__viewerReady`. |
| `lab.js.patch.txt` | One-spot patch for `lab.js`: wrap WebGLRenderer creation in try/catch, show a readable error via `__perfError`, cap pixel ratio. Apply by hand; the file itself was not rewritten here. |

Behaviour changes the parent must confirm at push time (not hidden):
- Menus v3/v4 no longer load on boot (v5 only; legacy group exists for
  manual load). If any screen still needs a v3/v4-only function, it must
  call `PerfLoad.loadGroup('menus-legacy')` first — the headed test must
  check every Lab menu, not just the main one.
- Nothing auto-loads on the Models tab. Users who expected Scarlett to
  appear on open will now see the list + bright empty scene until they
  tap a row. That is the intended fix, not a regression.
- Matter/Hammer/Marked STAY in boot on purpose: `app.js` exits early if
  Matter is missing, so deferring them would break tab switching. This
  was caught while staging the patch and fixed before delivery.

## Before / after (after = calculated from staged files, NOT live-measured)

| Measure | Before (measured live) | After patch (calculated) |
|---|---|---|
| Scripts on boot | 87 + 2 CSS | 19 + perf-boot + 2 CSS |
| Boot JS/CSS wire (Brotli/gzip) | 640,372 B (625 KiB) | ~300 KB (258,471 B measured for 16 of the boot files + ~45 KB estimated for matter/hammer/marked + ~3 KB perf-boot wire) — about half |
| Model downloaded on boot | Scarlett 10,010,874 B wire | 0 B — nothing until tapped |
| Environment textures on boot | HDRI 1,657,733 B + bricks 4,417,304 B+ | 0 B until 1.5 s after first frame |
| Service-worker precache | 193 files, 7,528 KiB raw, all-or-nothing install | 28 files, app shell only, per-file install |
| First paint | Dark overlay/canvas, late (boot script is ~60th of 87) | Bright shell in the HTML itself, instant |
| Failure mode | Silent black canvas / 1.6 s toast | Readable error card + Retry, WebGL message |

## Industry-standard methods used (open licences only)

- Lazy loading / code splitting (load on demand by tab/feature) — the
  standard web-performance pattern (web.dev / MDN guidance), own code.
- Service-worker app-shell caching + stale-while-revalidate for content
  (Google Workbox pattern, rebuilt here in plain vanilla JS, no Workbox
  dependency added — Workbox itself is Apache-2.0 if a later step wants it).
- Deferred scripts (`defer`, order preserved) — standard HTML.
- Compressed delivery already on (Vercel Brotli/gzip) — kept, not changed.
- meshopt: already wired in the viewer (MeshoptDecoder set on GLTFLoader).
  KTX2/Basis textures: NOT yet wired — the viewer has no KTX2Loader;
  that is the next step, with budgets: phone textures 1024/2048 px,
  4096 px masters offline only (from the other-methods research).
- LODs, instancing for repeated world objects, frustum/occlusion culling,
  draw-call budgets: documented as budgets for the world/menus v6 job
  (the v5 town is simple boxes, so draw calls are already low); they are
  NOT claimed as wired by this patch.
- Real progress + readable errors instead of a fake spinner or a black
  screen — the boot shell bar is an honest "loading" indicator, and the
  model loader already shows real % while a model downloads.

## Tests run on staged files (all pass, 14/14)

`node stage/perf.test.mjs` — boot scripts ≤ 20, perf-boot first,
boot shell present, no auto-load, bright canvas, HDRI deferred, viewer
ready flag, SW v44, shell ≤ 40 files, no `.glb` precached, per-file
install, PerfLoad groups present, error panel + WebGL probe, v3/v4 not
in boot. Plus `node --check` on perf-boot, sw.js, model-viewer.js.
These prove the staged files are consistent. They do NOT prove the live
site is fast.

## Still owed (plainly, not claimed done)

1. Parent push from a re-verified HEAD (cache v43 → v44 ONLY with this
   patch; docs-only pushes must not bump it).
2. Live re-measurement on the served site (same table as above, measured
   again after deploy) + a headed-browser video: open the live link,
   show the bright shell, show the Models list rendering with NO model
   downloading, tap a model and show it actually loading with real %,
   open Lab and show menus v5 + world rendering, and show a failure
   path (e.g. offline / bad model) giving a readable message, not black.
3. If the headed test shows any Lab menu broken by lazy loading, fix the
   group trigger for that menu before claiming the patch done.
4. Next performance steps (not in this patch): KTX2 loader + texture
   budgets on phone GLBs, meshopt-compressed GLB pipeline, LODs for
   big characters, and a real phone timing run (not just this VM's
   curl timings).
