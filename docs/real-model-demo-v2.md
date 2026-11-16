# Real-model demo v2 — what was built, what was NOT

## Built (workspace only, no repo commit, no model file in a public repo)
- `index.html` — loads Lae'zel (REAL clip) by default, with a button to switch to Astra (AUTHORED).
  Needs internet for Three.js CDN and the .glb files next to the page.
- `laezel_real.glb` (4.6 MB) — Lae'zel body (25,367 polys) + eyes, BG3 Female Rig (417 bones),
  single embedded action `BG3 Female Rig.001|Scene`, excerpt frames 1–150 of 1–501 at 30 fps,
  1,251 animation channels, morphs stripped (235 morph targets were the 79 MB bloat).
  Clay only: 101/119 texture paths missing from the zip.
- `astra_animated.glb` (29 MB, copied from v1) — AUTHORED Tobi-timed keyframes, labelled as such.
- `INVENTORY.md` — full measured inventory, rig + real-clip status for every verified file.
- `goldentumbs_rig_test.glb` (354 KB) — TEST ONLY, NOT a usable rig (16/160 weight groups non-empty).

## NOT built / NOT claimed
- NO new video. Lae'zel rendering was OOM-killed on this VM (exit 137) in both Cycles CPU and
  Workbench, single frame and 60-frame animation — the 645 MB blend with 235 shape keys and
  driver cycles exceeds 7.7 GB RAM here. The v1 Astra video (astra-demo.mp4) is still the only
  rendered video, and it is the AUTHORED clip, not a real one. Do not present any video as a
  Lae'zel real-clip render until it is actually rendered elsewhere (cloud / more RAM).
- NO model is faked as moving. Jessy, Adri, Kiriko, Build-A-Bod have 0 embedded clips — they
  appear in the inventory only. GoldenThumbs / Blender Studio bases are unrigged.
- Phone-ready: only Lae'zel body (25,367 polys) and Build-A-Bod (21,556 polys) are under 50k
  polys. Astra, Adri, Kiriko, full Lae'zel are NOT phone-ready as-is.

## Still blocked
- Queued SmutBase downloads (all batches 17:48–18:25) — names/details not yet returned.
- Mixamo sign-in (Adobe ID, Jay's step) — the main lawful source of real full-body clips for
  the rigged-but-clipless models.
- Textures: Astra pack (163.85 MB) and Lae'zel texture folder not downloaded.
- Jay preview confirmation per character — none given for v2 yet.
- Fitted Rigify for GoldenThumbs / Blender Studio bases — joint-fit step still owed.
