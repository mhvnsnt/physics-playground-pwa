# Live Minis — REAL 3D only, and the missing-favorites download queue

## Correction applied 2026-11-03 (Jay)

The Live Minis demo screenshot showed little purple ghost / CSS figures.
Those are NOT acceptable as select art and are NOT shipped. The corrected
lab (`lab/lab-live-minis.js`) contains NO CSS figure code at all
(grep-verified: no mini-figure, mini-face, mini-eye, mini-body). A mini is
a real loaded GLB in a real canvas, or nothing at all.

## What rendered live in the headless demo (real 3D, not pictures)

Demo page (chat delivery only, not pushed): Three.js canvases, Chrome for
Testing with SwiftShader, 390 px phone width. Models loaded from their
real GLB files on disk.

- **Lae'zel — RENDERED, perfectly framed, hero + mini.** Real GLB
  `laezel_real.glb` (4,756,452 B), BG3 Female Rig, REAL clip 1–501
  (excerpt in this GLB) playing in the menu. Honest limit: this local
  phone copy is untextured/clay — it is NOT presented as a textured
  showcase. Textured Lae'zel needs the original .blend loaded with its
  textures linked.
- **Jessy 2.0 — RENDERED, textured, live.** Phone GLB (15 MB), Rigify
  525+104. Framing is small in the demo canvas (its bounding box is
  inflated by outlying geometry, so the fit scales it down) — visible and
  real, framing imperfect, noted not hidden. AUTHORED idle (its 7 actions
  are all 0 frames).
- **Madelyn — RENDERED intermittently in SwiftShader** (legs visible in
  one run, blank in another). Served model, 522 bones, phone GLB 926 KB.
  Framing/load in the headless SwiftShader run is unreliable; it is NOT
  claimed as a clean demo render. Madelyn DID render in the full app's
  single-canvas viewer in earlier work, and her profile is cached.
- **Pond — DID NOT RENDER in this 5-canvas headless demo.** Pond DID
  render in the full app's single-canvas viewer in the favorites shots
  (Pond portrait, textured, lights on) — that is the app proof for Pond.
  In this demo, Pond's meshopt-compressed GLB (6.8 MB, EXT_meshopt +
  KHR_mesh_quantization) stayed blank in SwiftShader even after the
  Meshopt decoder was wired in and startup was reordered to wait for it.
  Cause not proven (concurrent 5-canvas load vs. SwiftShader texture
  time vs. decoder timing). NOT claimed as proven by this demo.

## Real live minis vs. honestly not-yet — and the no-lazy-label rule

Jay's rule, logged 2026-11-03 in AGENTS.md: "No model" is NOT a finished
answer. Do NOT just label it and stop. Go get it, from the URLs Jay
already sent / the repo all-URLs todo, one file at a time, SmutBase
never parallel, personal private use only, model files never into a
public repo. A "no file" label is only a temporary status WHILE the
download is actually running, with the exact URL, status, and next step.

All six URLs below were recovered VERBATIM from Jay's original sent
links (transcript snapshots / collection manifest) — none guessed:

| Character | SmutBase project (Jay's link) | Size on page (verify at download) | Queue order (smallest first) | Status |
|---|---|---|---|---|
| Daldri 2.0 | https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ | 36.32 MB (one check) / 103.7 MB (another) — verify | 1 — FIRST | Queued; needs live-browser download (see below) |
| Kasumi | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ | 334.39 MB | 2 | Queued after Daldri |
| Melanie Hazelton | https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/ | 339.19 MB | 3 | Queued |
| Chun-li Summer (preferred, NOT Thick) | https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/ | 459.87 MB | 4 | Queued |
| Conduit | https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ | 515.92 MB | 5 | Queued |
| Qhala Blender Upgrade | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ | 1.32 GB rar (one check) / 111.65 MB .blend (first check) — verify | 6 — LAST (largest) | Queued; served models entry exists, local file not on disk |

Next step, named: a live-browser download job (parent/root delegation —
generic subagents cannot operate a live browser) downloads Daldri FIRST,
one file at a time, verifies size on disk, then the chain for that model
runs: load original as-is → textured Pass 1 showcase → motion Pass 2 →
live mini in menu/character select → land docs in repo. A download alone
is not done. If a URL is dead, report WHICH one plainly and recover it
from Jay's original links — never guess, never substitute another
character's render or a generic/AI image.

## Characters with real live minis (file on disk, live when GLB loaded)

Adri (727-bone Rig, AUTHORED idle), Kiriko original (Genesis 246 +
Rigify 624, textured phone GLB 39,333,284 B, AUTHORED_idle_60),
Lae'zel (REAL clip), Scarlett (Rigify 1,111, served), Madelyn (522,
served), Pond / Ryusan / Tobi / Menajerii / Megami / Chatur (served),
Wolf derivatives (AUTHORED_idle_60), GoldenThumbs (Rigify 706),
Studio Female (Rigify 706), Astra (Rigify 1,099, 4 AUTHORED clips),
Build-A-Bod Female (174 bones).

## Demo video honesty

The demo video is 3 stitched screenshots (2 s each, 6 s), NOT a live tap
recording. Real motion videos already delivered separately: Kiriko Pass 2
AUTHORED_LIFE (3.1 s) and Lae'zel Pass 2 REAL clip (3.2 s). A live tap
recording still needs live-browser delegation by the parent.
