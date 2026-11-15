# GAP-FILL — consolidated report, 2026-11-04

Private only. NOTHING in this job was pushed to any repo, merged, or closed.
Originals untouched; all work on copies or staged text. No verbatim
commercial-game code, models, art, audio, logos, or dialogue copied in;
no leaked/cracked material; no guessed URLs; no faked files; no substituted
renders. Studio patterns were studied and REBUILT in our own code; open
tools/bases are cited with licence/attribution where they apply.

Starting point (read first, not redone): `land-fold-work/REPORT.md` Part 4,
`merge-land-work/REPORT.md`, `blender-first-work/REPORT.md`. NOT duplicated:
belly poke v3, Pond boots from the original, all-models fix from base blends,
the 12-model git push, and the 3-video Blender study — those jobs own their
files and are not touched here.

Unified stage: [stage/](sandbox://workspace/gap-fill-work/stage/) with
[stage/MANIFEST.md](sandbox://workspace/gap-fill-work/stage/MANIFEST.md).
Sub-job reports: [game-code/REPORT.md](sandbox://workspace/gap-fill-work/game-code/REPORT.md),
[blender-exports/REPORT.md](sandbox://workspace/gap-fill-work/blender-exports/REPORT.md),
[fb-method/REPORT.md](sandbox://workspace/gap-fill-work/fb-method/REPORT.md),
[other/OTHER-ITEMS.md](sandbox://workspace/gap-fill-work/other/OTHER-ITEMS.md).

## Verdict table

| # | Item | Verdict |
|---|---|---|
| 1 | In-world neighbour switch | FIXED-STAGED, NOT-PROVEN-LIVE |
| 2 | Building push-out | FIXED-STAGED, unit-proven, NOT-PROVEN-LIVE |
| 3 | True phone-sized proof | STAGED PROCEDURE ONLY (no live browser in this job) |
| 4 | 13 Toybox phone GLBs | FIXED-STAGED (2 with missing-texture caveats) |
| 5 | Lae'zel textured GLB | BLOCKED-OOM (no file staged, deliberately) |
| 6 | Recovery favorites finished 100% | BLOCKED (quiet window + named morph subsets needed) |
| 7 | PR #41/#42/#43 | STAGED RECONCILIATION; #42/#43 close-with-reason recommended |
| 8 | PR #19 vs #20 AGENTS.md | FIXED-STAGED (one reconciled file; 5 conflicts flagged for Jay) |
| 9 | 48 failed Facebook videos | BLOCKED — no working CLI method found on video 6 |
| 10 | 10 environments | BLOCKED — URLs not recovered, nothing guessed |
| 10b | Qhala complete headed check | OPEN — owed after parent lands it |
| 10c | "ChatGPT front end" | BLOCKED on a missing source (zero hits in audit) |

## 1. In-world neighbour switch — FIXED-STAGED, NOT-PROVEN-LIVE
Research: studio in-world character switching as a labelled selector plus a
camera blend in the same world, world never reloading (GTA 5 switch pattern,
studied from public guides, rebuilt in our own code — no Rockstar code used).
Root cause in the live v6 file: `switchToCharacter` existed, but there was no
in-world control (only a bare "Pick" inside Character Select), a 3D tap only
poked, Relationships had Talk/Poke only, and a switch never moved the camera
— so tapping changed Near only, exactly as reported live.
Staged fix (`stage/game-code/lab/lab-menus-v6-world.js`, diff included):
labelled in-world switch bar `#v6SwitchBar` ("Playing as … · Switch to …"),
3D tap records `tappedNeighbour` (poke unchanged), character cards relabelled
"Switch to <name>", Relationships cards gain Switch, switch runs the 900 ms
easeInOutCubic camera blend in the same world and records `world.lastSwitch`,
position/relationships preserved, unserved files leave the body untouched.
Tests: new `gap-fill.test.cjs` 20/20 PASS, existing menus-v6 suite 67/67 PASS
against the staged file, `node --check` PASS. Live proof still owed: headed
check tapping a neighbour → switch-bar switch (Qhala first, served).

## 2. Building push-out — FIXED-STAGED, unit-proven, NOT-PROVEN-LIVE
Research: studio collision handling — capsule vs building AABB bounds with a
minimum-translation-vector (MTV) push-out, slide-out rather than a world-edge
clamp (standard physics-engine pattern, e.g. Jolt/Blender-style AABB
resolution, rebuilt in our own code). Old code had an unnamed circle push-out
that did nothing at a building's exact centre.
Staged fix (same v6 file): named AABBs matched to `buildTown` geometry
(House 1, Cafe, Concert Stage, Boxing Ring), player radius 0.35, MTV
`resolveBuildingCollision` (centre-inside case handled), `movePlayer`
returns `pushed`/`building`/`buildingId`/`mtv`. Unit results: House 1
(−8,−5)→(−10.20,−5.00), Cafe (8,−5)→(5.80,−5.00), Stage (0,10)→(0.00,7.40),
Ring (0,−10)→(−2.35,−10.00), each named. Glass/D-pad/poke/save untouched.
Live proof still owed: headed check walking into each named building.

## 3. True phone-sized proof — STAGED PROCEDURE ONLY
No live browser exists in this job, so no headed result is claimed. Staged:
`stage/game-code/phone-proof/phone-proof.mjs` (syntax-checked, NOT RUN) +
`PHONE-PROOF-PROCEDURE.md`: fresh Playwright context (the true cache clear),
Pixel 7 / iPhone 14 / Galaxy S22 viewports, served `sw.js` cache-name check
first, full checklist (bright menu → glass over visible world → Lab
auto-enters v6 → Home/Pick/Fight/Studio/Close → Settings as glass panel →
no STUB SCENE, no pink Menus v3 button, no "Labs are still loading" →
served models live, Adri/Kiriko honestly device-only until landed), non-zero
exit on any fail, JSON + screenshots kept. A desktop screenshot or a claim
alone does not count as phone proof.

## 4. 13 Toybox phone GLBs — FIXED-STAGED
Proven Blender-first export settings (Blender 5.2, GLB/EXPORT/AUTO,
texcoords+normals, tangents off, apply off, yup on, no Draco/meshopt),
one Blender job at a time, sequentially. All 13 originals verified on disk
in `browser_downloads/sess-1547372171/`; AnalHook NOT re-exported (already
has a GLB). Total staged: 13,269,396 B; per-file bytes/SHA-256/meshes/
images/anims in `blender-exports/stage/MANIFEST.md`; re-import proof stills
(Cycles 128, denoised, bright) in `stage/blender-exports-proof/`.
Fixes found on inspection, not hidden: Sharpie widget-mesh leak removed and
Grip bake relinked; DoggyDong Diffuse relinked to Principled (AO/Gradient
have no single-slot glTF mapping without baking — recorded, not silently
dropped); HorseDilder is procedural/transmissive AS AUTHORED (hence its
near-invisible bright-background still — honest, not a missing model);
DoubleEnder is genuinely ~14.5 units long as authored; Corncob/FloorDildo
0 anims are source-faithful (static pose key / unassigned action — inventing
motion would be faked output). Proof-framing bug found and fixed on the way:
Blender's glTF importer creates phantom Icosphere meshes for skinned GLBs
that inflated framing boxes — proof stills were re-rendered with the
phantoms removed from the PROOF SCENE ONLY (staged GLBs never modified).
Caveats (2): CokeBottle GLB has 0 images — `CokeTexture2K.png` was never
downloaded and exists nowhere on disk (working copy already wired to use
it if Jay supplies it); CokeCan label texture likewise absent, and its
label chain is a node-group the exporter cannot traverse even with the file.

## 5. Lae'zel textured GLB — BLOCKED-OOM (no file staged, deliberately)
The landed clay GLB (0 images) was NOT re-shipped as textured, and no
partial file is staged. Source verified: original female blend
675,653,991 B, SHA-256 be0325e7… (working copy hash-identical); FUTA blend
never opened, no `futaAvailable` flag set. Two real bugs found and fixed on
the way: (1) the old clay cause — the old export script used
`export_image_format='NONE'`; this job uses AUTO throughout. (2) UDIM
creator paths — relinked by basename, including ALL tiled images
(GTY_, BG3Bump_, SkinnyNormal_, GoliathTattoo_, Tattoo1–9_, Stockings
A/B/C_ UDIM tiles 1001–1003, all present on disk); the v3 export got past
file loading into mesh extraction, proving the relink works. Blocker: export
OOM-killed twice, exit 137 — v3 during UDIM splitting of the BG3 Female
mesh, v4 (morphs off) even earlier at primitive extraction — while sibling
Blender jobs held ~3 GB and only ~2.8 GB was free on this 7.7 GB VM.
Still owed: a QUIET-WINDOW retry of `scripts/export_laezel_v3.py` (full
morphs, full-size textures, TILED relink, full 1–501 clip) with NO sibling
Blender jobs and ≥5 GB free, then GLB verification (images present or fail)
and front + 3/4 proof stills (`scripts/render_laezel_proof.py`, already
written). Do NOT retry in a busy window. Fallback if quiet-window still
OOMs: split export (body + hair merged mechanically) or a bigger-memory
machine — never a downscaled-texture or clay substitute. Note for the
record: the female blend's body material references an image literally
named "BG3 Futa Ass Normal.png" — a shared normal map inside the FEMALE
file's own material tree, not FUTA geometry; kept as authored.

## 6. Recovery favorites finished 100% — BLOCKED
Baseline re-verified (bytes + SHA-256 match the land-fold inventory exactly):
Conduit, Melanie, Kasumi, Chun-li Summer working versions are NOT claimed
as finished. Industry-standard finishing steps researched from the recovery
job's own measured notes + Blender-first rules: (1) full-size textures —
relink by filename to the archive's own texture folder (Conduit, Chun-li)
or repack packed images WITHOUT scaling (Melanie, Kasumi); re-apply
Principled replacements at full res, since the exporter only ships images
linked to a Principled Base Color. (2) Morph baking — the glTF exporter
ships shape keys as morph targets, but the phone-viable standard is a
CURATED subset, not every key (each target stores full per-vertex deltas).
Per model: Conduit — blocked: full-res relink needs the 467 MB texture
folder (vs 49 MB at 1024 px), a multi-GB-RAM job, AND 1,468 shape keys
(≈46M morph vertices) cannot all be baked; needs a quiet window AND a named
morph subset. Melanie — closest: only 113 keys (bakeable in full), but
needs a quiet-window full-res repack + 8 Principled replacements redone;
permanent gap recorded: 18 images are genuinely absent from the source
(creator-machine paths, never packed — Nike Air UDIM, glasses, necklace,
tee maps) and no finished version can contain them. Kasumi — blocked on
the on-file quiet-window plan (`keep-working-100/STAGED-NEW.md`: single
Blender, `-t 2`, morphs off first; if still OOM, a 1024 px working copy for
export ONLY with full-size still owed). Chun-li Summer — blocked like
Conduit: 442 MB texture folder needed, 1,646 keys need a named subset;
Summer-only confirmed (no Thick file in the archive).

## 7. PR #41/#42/#43 — STAGED RECONCILIATION, nothing merged
One reconciled 5-file set (`stage/game-code/pr41-reconciled/`, PR #41 files
verbatim): its CI diff is a pure addition (`test`/`e2e` untouched), so no
v48–v53 regression from the CI side; main's rsync already excluded teardown
paths but NOT `docs/`/`tools/`/`local/` — the allowlist closes that. Before
merging: re-run both e2e files against v53 (glass auto-entry may race the
escape-hatch `:visible` wait) and get CI actually green — #41's own body
says it hasn't. #42/#43: recommend CLOSE WITH REASON (owner only) — both
are v47 branches touching files rewritten by v48–v53; their still-valid
ideas are already live except the phone acceptance path (carried as item 3)
and an architecture doc (docs-only follow-up). Size warning, scope
unchanged: the allowlist copies `examples/` whole, so once the 12 staged
GLBs (~510 MB) land, Cloudflare copies them too — flagged, not changed
silently. Do NOT blind-merge #42/#43.

## 8. PR #19 vs #20 AGENTS.md — FIXED-STAGED
One reconciled `AGENTS.md` (`stage/game-code/pr19-20-reconciled/`, PR #20's
five laws in full + PR #19's eight rules + settled conflicts), plus PR #19's
rules file and deletion-guard workflow verbatim. Verified: no `WORKLOG.md`
exists on main, so the reconciled file notes the first merge must create
one. Genuine conflicts flagged FOR JAY, by rule: (a) PR closes — only the
owner may close a draft with a written reason (this is what permits the
#42/#43 recommendation); (b) clean-status vs own-the-tree — check first,
then push, never `git add -A`; (c) catch-up — merge, don't rebase, per #19;
(d) merge gate — the stricter #19 gate governs; (e) form — full text here,
pointer kept as the §2 link. Jay confirms the settlements; then a merge can
proceed without a second human pick.

## 9. 48 failed Facebook videos — BLOCKED, no working CLI method
Tested on video 6 ONLY (share `https://www.facebook.com/share/r/19cRHmRgeg/`,
canonical reel 1590163615644842, owner Daphaney Ramera); the other 47 were
NOT attempted; no cookies from Jay's browser, no sign-in, no gate/paywall
bypass. Tool 1 — gallery-dl 1.32.19: FAILED at URL matching, exit 64, both
forms. Its docs list Facebook Videos (auth: Cookies), but its extractor
pattern matches only `/<user>/videos/` and `/watch/?v=` — NOT `/reel/<id>`
or `/share/r/<code>`. Even a logged-in run could not route these URLs; do
not offer gallery-dl for the 48. Tool 2 — Cobalt API 11.7.1, self-hosted
locally (the one additional tool allowed; README lists Facebook as
video-supported, "public accessible videos content only", no pre-hosted
API): FAILED both forms, HTTP 400 `error.api.fetch.empty` (canonical
3.11 s, share 1.82 s). No file, so no ffprobe verification was possible.
Consequence: unauthenticated CLI downloading is now 0-for-3 on video 6
(yt-dlp cannot_parse_data previously, gallery-dl unsupported URL, Cobalt
fetch.empty). NO METHOD.md is staged — none worked. Cobalt's docs mention
a cookies file for auth-requiring services, but that was NOT tested (the
task forbade Jay's browser cookies) and would need Jay's own explicit
decision and cookie export — noted as a docs fact only, not a
recommendation. The method to offer Jay (his route decision still owed):
(1) he takes over the browser himself, signed in, and tries video 6 first
— with the plain caveat that the prior browser job found NO download
button on these reel pages and devtools would not open there, so this
route is still unproven; or (2) pause the 48-video job. The 82 tracked
videos are unaffected.

## 10. Other open items
- 10 ENVIRONMENTS — BLOCKED: 0 environment files on disk, URLs not
  recovered from Jay's sent links / queue docs. Nothing claimed on a name
  guess, nothing guessed as a URL. Next step is URL recovery from the
  original sent links only, then download one at a time, export, land.
- QHALA COMPLETE HEADED VIEWER CHECK — OPEN: staged `Qhala_complete.glb`
  (30,880,812 B) must NOT overwrite served `Qhala.glb` blindly; needs a
  headed viewer check after the parent lands it (no live browser here).
- "CHATGPT FRONT END" — BLOCKED on a missing source: the land-fold audit
  found zero ChatGPT hits across 70 commits / 43 PRs; nothing verifiable
  to fold or revert unless Jay names where he saw it (preview deploy /
  branch / screenshot).
- POND BOOTS — owned by the separate Pond-boots job (not duplicated here);
  still blocked on Jay until that job reports, per its own brief.
- BELLY POKE v3, ALL-MODELS FIX, 12-MODEL GIT PUSH, 3-VIDEO BLENDER STUDY
  — in flight elsewhere, not duplicated, not claimed here.

## Top tools / patterns pulled in, with licences
- GTA 5 in-world character-switch pattern (public guides) — PATTERN ONLY,
  rebuilt in our own code; no Rockstar code, art, or assets used.
- Capsule/AABB MTV push-out — standard physics-engine collision pattern
  (as in Jolt/Blender-style AABB resolution) — PATTERN ONLY, rebuilt.
- Unreal Lyra UE-only patterns, Godot, Three.js — cited as architectural
  references only; no code pasted wholesale. (Lyra is UE-only licensed;
  nothing from it was copied into the PWA.)
- Blender 5.2 glTF exporter (Blender licence, GPL) — the export pipeline
  itself, with the proven Blender-first settings.
- Playwright phone viewports (Apache-2.0) — referenced by the phone-proof
  script only; the script was syntax-checked, not run.
- gallery-dl 1.32.19 (GPL-2.0) and Cobalt API 11.7.1 (AGPL-3.0) — TESTED
  and REJECTED for Facebook reels (see §9); neither is recommended.
- SmutBase originals — creator licences per file as reported in the
  download inventory; Toybox exports keep their source licences.

## What still needs Jay (human decisions only)
1. Confirm the 5 AGENTS.md conflict settlements (§8).
2. Confirm the ~510 MB Cloudflare size warning before #41 ever merges (§7).
3. Post close reasons for #42/#43 if he agrees with close-with-reason (§7).
4. Facebook 48: take over the browser himself (try video 6 first) or pause
   the job (§9). No CLI method is proven.
5. Supply the 2 missing Coke texture files (`CokeTexture2K.png`,
   `CokeTextureLabel2K.png`) if he wants CokeBottle/CokeCan textured (§4).
6. Name a morph subset for Conduit (1,468 keys) and Chun-li Summer
   (1,646 keys), or accept curated subsets chosen by the parent (§6).
7. Accept that Melanie's 18 missing images can never be recovered (§6).
8. Name where he saw the "ChatGPT front end" if it exists outside the repo
   record (§10).
9. Pond boots decision (separate job) and the 48-video route decision remain
   his; nothing here overrides them.

## What the parent must do next (not Jay)
- Land the staged v6 file with a SINGLE cache bump (do not stack it blindly
  with the land-fold v54 bump), then headed-check: walk into each named
  building, tap a neighbour → switch-bar switch (Qhala first, served), and
  run the phone-proof script in a fresh phone-viewport context, keeping
  `phone-proof.json` + screenshots.
- Re-run #41 e2e against v53, get CI green, before any #41 merge.
- Retry Lae'zel + Kasumi + full-res recovery exports ONLY in a quiet
  window (no sibling Blender jobs, ≥5 GB free) — never in a busy window.
- Land the 13 Toybox GLBs (all under 25 MB, web-upload or git) with
  models entries per file only after each is verified served; CokeBottle/
  CokeCan entries must carry their missing-texture caveat honestly.
