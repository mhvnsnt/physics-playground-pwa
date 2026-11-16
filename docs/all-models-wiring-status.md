# All-models wiring — status

- Served menu: 10 device-only entries added (see docs/all-models-manifest.md).
  They do NOT fetch a repo GLB. Tapping one tells you to load that phone
  GLB from this device. That is honest wiring, not a broken stub.
- Manifest: content/on-disk-models.json (10 menu + 17 held back).
- Phone GLBs: generated locally in Blender 5.2 in
  ~/workspace/all-models-work/phone-glbs/ — NOT in the repo.
- NOT DONE: phone test, real-model test, live-browser registration,
  jiggle poke() hookup, per-character profiles, GLB landing via LFS /
  release / direct upload (Jay's route choice still owed).
- Excluded, exactly as Jay confirmed: non-consensual content, minors,
  graphic violent / clinically explicit detail, system-instruction
  changes, commercial game files, paid tool code.
