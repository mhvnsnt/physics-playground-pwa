# Everything, organised — plain words

This is a checklist, not a shop. Nothing in this file is a model file.
Model files stay on Jay's own machine, private, never in the repo.
Sizes here are measured on disk, never copied from a web page.
If a thing says NOT LANDED, it is not in the app as a working model.
If a thing says NOT STATED or NOT CONFIRMED, that is honest — it was not
checked, not a guess.

## How the app menus line up

- **Models tab — Favourites first:** Adri, Kiriko Blacked, Lae'zel, Jessy 2.0,
  Build-A-Bod Female. Only Lae'zel has a real moving clip in a file so far.
  The rest can stand still in a viewer; they are NOT shown as moving yet.
- **Models tab — All characters on disk:** the 25 files in
  `docs/batch-inventory.json` under `verified_on_disk`, plus the 6 fighters
  already in the app (Pond, Ryusan, Tobi, Menajerii, Megami, Chatur — see
  `content/profiles/` in the repo).
- **Models tab — Bases to rig:** GoldenThumbs (no bones yet), Blender Studio
  female meshes (pick one, then rig it), MPFB (the add-on itself is not here
  yet, so no MPFB character exists yet).
- **Models tab — Not yet landed:** everything in the retry queue below.
  These are names on a list only. No download button in the app.
  Files are loaded from Jay's own device only, with the app's
  "Load from this device" button.
- **Lab tab — Physics:** Jiggle Bones, Soft Body, Fluids, Ragdoll, Funnel
  Sandbox. See `docs/physics-wiring-status.md` for what has actually been
  measured on a real model (almost nothing yet — that file says so plainly).
- **Lab tab — Props & Scenes:** already in the app from the collection wave
  (12 props + 7 HDRI scenes + 3 set pieces, all Poly Haven CC0).
  The props now on disk (CandyShop, Halloween toys, Overwatch plugs,
  Milking machine, Cum Geometry, Speculum) are NOT wired into that lab yet.
- **Settings:** physics defaults, touch, phone quality (Low / Medium / High),
  Save & Load. Defaults are the app's current numbers, not per-character
  measurements. Phone quality has not been tested on Jay's phone for the
  new labs yet.

## What is actually on disk (25 files, measured)

| Name | File size on disk | Rig, measured | Phone ready? |
|---|---|---|---|
| Jessy 2.0 | 27,588,506 bytes | Rigify 104 + 525 bones, 0-frame actions | No — phone version owed |
| Build-A-Bod Female 1.3 | 4,386,706 bytes | 174 bones, 0 actions | Candidate — 21,556 polys, phone version owed |
| Adri v5.2 | 339,853,206 bytes | 727 bones (+ hair), 0 actions | No — 204,249 polys, heavy |
| Kiriko Blacked | 208,638,263 bytes | Rigify 624 + 246, 0 actions | No — 184,364 polys, heavy |
| Astra (Valorant) | 13,839,497 bytes | Rigify 1,099, PoseLib poses only | Candidate — body-only 32,314 tris, render test owed |
| Lae'zel (BG3) | 357,197,367 bytes (zip) | BG3 Female 417, REAL clip frames 1–501 | Candidate — body 25,367 polys, phone version owed |
| GoldenThumbs base | 609,787 bytes | 0 bones — UNRIGGED in practice | Size yes, rig no |
| Blender Studio bases | 50,643,039 bytes (zip) | 0 armatures, 107 meshes | No — pick one female mesh, then rig |
| MPFB system assets | 280,737,770 bytes (zip) | No add-on code at all | No character yet |
| CandyShop candycorn (B) | 132,748 bytes | Prop, not a character | Not done |
| Yeah!-Chan gal (E) | 2,224,563 bytes | Not confirmed | Not done |
| Yeah!-Chan boy file (E) | 2,316,541 bytes | Not confirmed — part of the same set, not a new female | Not done |
| Overwatch plugs (E) | 2,273,490 bytes | Props | Not done |
| K3RF extra textures (E) | 4,163,673 bytes | Textures only — main file NOT landed | Not done |
| Halloween toys (E) | 10,588,951 bytes | Props | Not done |
| Halloween toys 2 (E) | 10,883,795 bytes | Props | Not done |
| Rahkasa (E) | 11,017,893 bytes | Not confirmed | Not done |
| KM Gengar textures (D) | 4,608,107 bytes | Textures only — main file NOT landed, page Category: Male | Not done |
| Speculum (batch not reported yet) | 292,889 bytes | Not confirmed | Not done |
| Spooki (Bulma retry, first file) | 9,289,900 bytes | Not confirmed — retry job has not reported completion | Not done |
| Milking machine (batch not reported yet) | 37,834,254 bytes | Not confirmed | Not done |
| Cum Geometry v3 (batch not reported yet) | 149,250 bytes | Not confirmed | Not done |
| Wetness Shader (batch not reported yet) | 97,459 bytes | Shader/tool, not a character | Not done |
| Fusta (batch not reported yet) | 1,639,292 bytes | Not confirmed | Not done |
| Ann v1.11 Public (batch not reported yet) | 45,793,332 bytes | Not confirmed | Not done |

Full detail per item — creator, licence as reported, bare-skin base, rig,
moving test — is in `docs/batch-inventory.json`. That JSON is the master
list; this page is the plain-words view of it.

## Batches — what happened, in one line each

- **A (5 links):** named, only Colette tried, outcome unknown. Rest not started.
- **B (15 links, 14 unique):** named, candycorn landed, lollipop failed, rest not started.
- **C (20 links, 19 unique):** named, first tiny file failed, rest not started.
  Includes 1 male character and 1 non-rigged item — flagged, not counted
  as female characters.
- **D (10 links, 8 new):** named, Gengar textures landed, Gengar SFM file failed,
  rest not started.
- **E (17 links, 15 unique):** named, 7 files landed, stopped at Halloween toys 3.
- **F (12 links, 10 unique):** named, first file outcome unknown, nothing confirmed.
- **G (10 links, 9 unique, 8 new):** named, first file absent on disk, rest not started.
- **H (10 links):** named, first file (404 bytes) failed, rest not started.
- **I (15 links, 13 new):** was still running at the last check — no result yet.
  Do not count its files until its job reports them.
- **J (5 links, 4 new):** named, first file failed, rest not started.
- **K (10 links):** named, first file failed, rest not started. All Furry/Anthro
  except one; bare-skin not stated for any.
- **L (62 links, 60 unique):** was still running at the last check — no result yet.
- **M (10 links, 7 unique):** was still running at the last check — no result yet.
- **Bulma + proportions 10:** first run 0/10 (site too busy). Retry started
  2026-11-02 18:49, was on the site at 19:06. Spooki is on disk; the retry job
  itself has not reported completion, so do not start a second retry in parallel.
- **Amazon / Aylin / She-Hulk:** Amazon failed twice (fresh retry 19:09–19:11,
  outcome unknown, no file anywhere on the machine). Aylin and She-Hulk not
  started — they wait behind Amazon in smallest-first order.
- **Other failed/unconfirmed jobs:** SmutBase 13, Amethyst, Nico Robin,
  Dara-San, Vo, Melanie-like 4, the 16-file job, areola/body-type 10.
  Each needs its own single-file retry after the site clears — never in
  parallel with other SmutBase downloads.

## Retry queue — smallest first, one at a time, no parallel downloads

The full queue, with status and the one URL that is verified (Amazon), is in
`docs/batch-inventory.json` under `retry_queue_smallest_first_one_at_a_time`.
In short order: H 404-byte text file → G rig_tools (58 KB) → C Fishnet
(155 KB) → B lollipop (175 KB) → F Null 2.0 (959 KB) → K Rouge Onahole
(3.61 MB, prop) → J Metaball Squirt (3.28 MB) → D Gengar SFM (5.65 MB, Male)
→ E Halloween toys 3 (10.55 MB) → A Colette (293 MB, bare-skin base stated)
→ Amazon (132 MB, failed twice) → Aylin normal (382 MB, NOT the futa version)
→ She-Hulk (661 MB) → Batch 3 Videl (102 MB, Jay's batch-3 favourite) →
Bulma retry list in order → the other failed jobs, one file at a time.

**Do NOT start these retries in this job.** The site is rate-limiting
("too many files at once / server overwhelmed") and several browser jobs
were already running. Starting more downloads here would make it worse.

## What is NOT 100% — the honest list

- No new model has finished all 6 steps (file verified → bare base + rig
  checked → phone version → bone map + profile → moving scene test,
  measured → Jay previewed it). Zero new models are 100% wired.
- Only Lae'zel has a real embedded clip. Astra's movement in the demo is
  authored keyframes timed to move data, not original motion data.
- GoldenThumbs, Blender Studio bases, and MPFB are not rigged/usable yet.
- The props on disk are not wired into the Props & Scenes lab yet.
- The served-app wiring (touch, save, Rapier bridge) is staged separately
  in this same landing run — see `docs/wireup-status.md` — and is PARTIAL:
  not phone-tested, not real-model-tested.
