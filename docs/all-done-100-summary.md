# No-homework push — staging summary (2026-11-03)

Plain version: everything Jay asked to be done the industry-standard
way, with no homework left for him, is staged here and ready for the
parent's single push. This task did NOT push anything to GitHub. The
parent pushes once at the end; until then, nothing below is live in
the repo.

Previous all-done HEAD (verified, unchanged by this task):
23a846c91b1ed7a1ba067307c2800197d781ae2d.

## 1. Pages — verdict: NOT live, and no URL is claimed

- No GitHub Pages tool exists in the connector (40 tools checked,
  2026-11-03; none enables Pages, sets a Pages source, or changes
  repo settings). No Pages tool is claimed.
- `CNAME`: does NOT exist at repo root.
- `.github/workflows/` at HEAD has exactly two files: `ci.yml`
  (tests + headless smoke) and `deploy.yml` — which deploys to
  **Cloudflare Pages** (project `physics-playground-pwa`, needs repo
  secrets CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID), NOT to
  GitHub Pages. Do not present a `github.io` address as live.
- Full detail: `docs/all-done-100/pages-verdict.md`.

## 2. Served build — verified as far as Muse can verify it

- Live HEAD by connector read: `index.html` at root (viewport
  `width=device-width, initial-scale=1, viewport-fit=cover`),
  `sw.js` cache `physics-playground-v26`, `Lab.order` = inspect,
  jiggle, softbody, fluid, ragdoll, face, faceparams, morph, rig,
  mocap, moveset, fight, funnel, autonomic, collection, touch, save,
  exertion, bulge, glbimport, biomech, showcase, originalviewer.
- Local smoke: `python3 -m http.server 8891` on the staged snapshot
  `~/workspace/deployable-build-push/` — PARTIAL snapshot (sw v20),
  not a full checkout. `/`, `/index.html`, `/sw.js`, `/lab/lab.js`,
  `/lab/lab-biomech.js`, `/content/models-data.js`,
  `/content/profiles/laezel.json` = 200. The 404s in that snapshot
  (`lab-jiggle.js`, `lab-original-viewer.js`, `manifest.json`,
  `styles.css`, `app.js`) are snapshot gaps, NOT repo gaps — those
  files are verified present at live HEAD.
- Full detail: `docs/all-done-100/served-build-verification.md` and
  `docs/all-done-100/phone-viewport-smoke-2026-11-03.md`.
  The phone-viewport smoke is NOT a real phone test.

## 3. Profiles — live defaults staged (values unchanged from drafts)

All three: jiggle stiffness 60, damping 1.4, gravity -9.8; softbody
XPBD stiffness 12, damping 0.12, pressure 0.8.

- Lae'zel: staged profile + models-data.js patch `profile: null` ->
  `"laezel"` (existing convention: Pond -> "pond", etc.). Chains:
  breast Pectoral.L/R, butt Butt.L/R, belly abdomenLower/Upper,
  thigh ThighBend.L/R, tail Tail0–Tail15.
- GoldenThumbs: NEW profile file staged; measured DEF chains only
  (breast, butt, spine, thigh). No model entry created — its phone
  GLB is local-only.
- Kiriko (original / normal, SultryRenders — NOT curvy): NEW profile
  file staged; jiggle chains NULL, no names invented. No model entry
  created — its phone GLB is body-only / local-only.
- Revert = restore Lae'zel `profile: null` + DRAFT status, delete the
  two new profile files. Full revert steps:
  `docs/all-done-100/profiles-live-defaults.md`.
- Staged files: `docs/all-done-100/profiles/goldenthumbs.json`,
  `docs/all-done-100/profiles/laezel.json`,
  `docs/all-done-100/profiles/kiriko.json`.

## 4. Wiggle route — CHOSEN, no decision left for Jay

**Wiggle Bones 1.1.2 in Blender 5.2** (GPL-3.0, Blender Extensions).
Why: it is the only route that is simultaneously working, 5.2-native,
and distributed through a maintained channel. Original Wiggle 2 2.2.4
fails in 5.2 (line 666 `Bone.select` error, nothing baked); PR #116
works but is unmerged; 4.2.3 + original works but splits the pipeline
to an older Blender. Baked settled pose matches across all working
routes (f60 [0, -0.6369, -0.6228], 1.8868 m vs rigid). Adaptation:
old flat-property scripts must move to grouped
`pose_bone.wiggle.*` (enable / tail / stiff / damp / chain).
Full detail: `docs/all-done-100/wiggle-choice.md`.

## What remains technically impossible Muse-side

1. Flipping the GitHub Pages switch: no connector tool can do it.
   It is Jay's Settings step (Settings > Pages > Deploy from a
   branch > main / root > Save), and the link GitHub then shows is
   the verified link. (Cloudflare route is already wired, but its
   secrets cannot be read or verified through the connector, and no
   deployed URL was verified from it.)
2. A full local checkout / full served smoke: the repo is private
   and no git credentials are available in this job, so only partial
   staged snapshots could be served locally.
3. A real phone test: needs the parent push + a verified deployed
   URL + Jay's device (Lae'zel / Kiriko / GoldenThumbs GLBs are
   device-only). The viewport smoke here is not that test.
4. Per-character jiggle tuning and Kiriko jiggle chains: tuning
   needs Jay's preview per character; Kiriko chains must be measured
   from the full original .blend at preview time, not invented.
5. No push was made by this task, by design — the parent pushes once.

## Staged files (this job, text only, no model files)

- `docs/all-done-100-summary.md` (this file)
- `docs/all-done-100/pages-verdict.md`
- `docs/all-done-100/served-build-verification.md`
- `docs/all-done-100/phone-viewport-smoke-2026-11-03.md`
- `docs/all-done-100/profiles-live-defaults.md`
- `docs/all-done-100/profiles/goldenthumbs.json`
- `docs/all-done-100/profiles/laezel.json`
- `docs/all-done-100/profiles/kiriko.json`
- `docs/all-done-100/wiggle-choice.md`

All paths are under `~/workspace/no-homework-push/`. No user action
was requested by this task.
