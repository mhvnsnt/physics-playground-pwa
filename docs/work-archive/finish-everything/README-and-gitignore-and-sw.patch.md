# Patches ready to land — NOT applied by this subagent, no push made here
## 1. Root README.md (audit item 1) — new file, plain language
What Physique Lab is, how to open it (index.html, no build step), Models / Lab / Library / About,
how to load a local model (device-only, IndexedDB, never uploaded), labs list (12 + gesture demo),
and links to docs/gesture-vr-wiring.md, docs/fullstack-adult-10-wiring.md, docs/physics-sandbox-kinetic-pullin.md.
## 2. Root .gitignore (audit item 25) — new file, MUST land before any further model/video landing
local-models/, downloaded videos, private-refs/, *.blend/.fbx/.glb model downloads in workspace,
cookies, keys, credentials, *.rar/.7z model archives, private/ and assets-private/.
This controls WHAT goes to the repo; it does not block the user's "everything to repo" directive for docs/code.
## 3. sw.js v18 -> v19 + gesture demo in precache (audit item 23) — edit, not a cosmetic bump
Change CACHE 'physics-playground-v18' -> 'physics-playground-v19' AND add 'lab/gesture-vr-demo.html' to ASSETS.
Verify offline load after a cache clear. Do NOT bump without the asset change.
## 4. Gesture demo entry point (audit item 2) — edit index.html
Add a visible link to lab/gesture-vr-demo.html in Lab nav / About, keeping its stand-in warning banner.
Do NOT claim it is a real model.
## 5. docs/ASSET_SOURCES.md (audit item 24) — new file, generated from content/models.json notes
One row per model in examples/ + content/models.json, with source, licence, defect flags.
