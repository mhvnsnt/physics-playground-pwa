# GLASS RESTORE — REBASED ONTO MAIN 96aef375, READY TO PUSH (NOT PUSHED)

## Status
- Main HEAD re-verified via GitHub read API: `96aef375a3b9723a845c830ea07aa291868ec482` — "Models entry 2026-11-03: AnalHook, cache v52".
- Live Vercel check (pre-push): `sw.js` still serves `physics-playground-v52`.
- Rebased patch is complete, tested, and ready. **It was NOT pushed** — the push step requires the browser web-upload route, which a generic subagent cannot operate. The parent agent must run that step via a browser task.

## Why the rebase was clean
Live main files `index.html`, `lab/lab.js`, `lab/lab-mainmenu-v2.js`, `lab/lab-menus-v3.js` are byte-identical to the v51 audit copies in `~/workspace/restore-glass-work/audit/`. Only `sw.js` moved since v51 (header + cache v51 → v52, AnalHook entry). So the staged edits apply unchanged, except sw.js.

## Rebased files (in ~/workspace/glass-rebase-100/rebased/)
Exactly 6 files, text only, no models.json change, no GLB, no .blend, no Pond file, no PR merge:
- `index.html` — loads `lab/lab-glass-entry.js` (defer) after `lab-mainmenu-v2.js`. SHA-256 `0130fdc295e7b75bbfee62d545a6d6cdc2ee3945dc4b6c8bf0e4f46bfd785c4d` (identical to staged).
- `lab/lab.js` — `Lab.order` starts `menusv6, menusv5, ...`; `menusv3scaling` and `menusv4` removed from the order line (their names remain only in a labels map and an explanatory comment — that is the staged patch as-is). SHA-256 `9f7ce4761ef6a178e7eda3446dd9239dd411039d982c233a0ab71f5aea3cc68a`.
- `lab/lab-mainmenu-v2.js` — root transparent, glass panel recipe (`rgba(10,16,28,0.55)`, blur 16px saturate 160%, radius 20px, 86% × 78%, 300ms), dismiss calls `enterGlassWorld()`. SHA-256 `4843ce81f34d35c486973631a88e6ca863da06c47cb85eb83696ae65cba3fce8`.
- `lab/lab-menus-v3.js` — pink launch button removed (`var launch = null`), `open()` gated to `#menus-v3` hash, scene label "NOT WIRED — no live model here. Use Live World v6." SHA-256 `c360ba6da939217c8772189858b2ce385b4803dcbf52a2bc8d0f3df203c6083c`.
- `lab/lab-glass-entry.js` (NEW) — enters menusv6, hides legacy v3. SHA-256 `07daeb195280cb5327039efdc5a295f0a21602f1cfda90310e9ac6b0faa08830`.
- `sw.js` — **bumped to v53, not v52** (v52 is already taken by the AnalHook commit). Header notes v53 glass + v52 AnalHook; CACHE `physics-playground-v53`; SHELL gains `lab/lab-glass-entry.js` after `lab-mainmenu-v2.js`. SHA-256 `0dd28db5a2b9c2bf055ff801be0c0e5285cbd741eea315bb1fce3c9d2687dc95`.

## Tests (all on the rebased files)
- `node --check` on all 5 rebased JS files: PASS.
- `lab/menus-v6.test.mjs`: 67 passed, 0 failed (against the unchanged v6 file, as in the original report).
- Custom assertions: 13/13 real checks PASS (glass recipe, transparent root, dismiss→glass entry, v6 first, order line free of menusv3scaling/menusv4, v3 button gone, v3 hash gate, NOT WIRED label, sw v53, sw shell gains glass entry, index loads glass entry, glass entry enters menusv6 + hides v3, Adri device-only note kept).
- NOT re-run (as in original report): nav test, chain test, real-systems test verbatim — they assert against repo paths and superseded behaviour; re-run against the merged tree after push, do not claim here.
- NOT claimed: headed phone proof — that is the parent's browser job after push.

## Push steps for the parent browser task (exact filenames, web-upload route only)
1. Re-verify HEAD is still `96aef375` before pushing; if it moved, stop and rebase again — do not push over a moved base.
2. Upload exactly the 6 rebased files above to main, at their exact repo paths, via browser web upload. Never rename via the GitHub editor. Do not touch `content/models.json` / `content/models-data.js` (Adri and Kiriko original stay device-only: both over the 25 MB web-upload cap, direct git push still owed separately).
3. Verify read-back SHAs match the hashes above, then verify Vercel serves `physics-playground-v53` (first check may still show v52 — wait and re-check, do not claim from a stale check).
4. Headed phone proof, fresh tab (old service worker must be flushed): bright menu → glass panels over a visible world → Lab tab auto-enters v6 → Home/Pick/Fight/Studio/Close work → Settings as a glass panel over the world → no "STUB SCENE", no pink "Menus v3" button, no "Labs are still loading" as the front end → served models show live, Adri/Kiriko honestly still device-only.
5. If the phone still shows the old shell or v3 stub after v53 is served, that is a stale service worker on the phone (fresh tab / clear site data), not a new code bug — say so with the v53 evidence, do not re-push the same patch.

## Live files fetched at HEAD (for audit)
`~/workspace/glass-rebase-100/live-main/` — index.html, lab_lab.js, lab_lab-mainmenu-v2.js, lab_lab-menus-v3.js, sw.js as served at 96aef375.
