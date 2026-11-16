# Mouth / tongue / orifice physics pass

The physics layer over PR #138's face-hand solve, per the owner's
2026-11-09 orders: real chin-in-palm contact, hook-stretch-reveal,
a living tongue (muscular hydrostat behaviour), and tongue collision
that drapes over teeth and lips instead of phasing through — wired as a
solve-stage pass any model in this pipeline can consume.

- **Full measured report:** [PHYSICS-REPORT.md](PHYSICS-REPORT.md)
- **Code:** `src/` — `pass.py` (hydrostat channels + XPBD tongue
  projection + chin seating + retraction fit, sweep/solve modes),
  `build_sets.py` (rig-native vertex sets), `measure_physics.py`
  (same-rig measurement), plus the repair/probe tools used on the way
  (`polish.py`, `chin_fix.py`, `teeth_probe.py`, `kiriko_shot.py`,
  `diag_ready.py`) and the shared capture/verify/encode/compose set.
- **Harnesses:** `harness_up/` (Adri; the GLB is the one already in
  `../harness/`, md5-identical, not duplicated), `harness_kiriko/`
  (Genesis-8 name-map shim; loads `kiriko_final_dec.glb` from the
  roster lane's holdings — model files are not committed from here).
- **Data + proof:** `examples/katyana-adri-physics/` —
  `render_data_physics.json` (the upgraded solve), vertex sets,
  calibration, pass reports, same-rig baseline-vs-physics measurements,
  proof plates, the side-by-side clip, and the Kiriko stills.

Honest-verdict summary: tongue collision resolved to the anatomical
floor on 21/109 previously-pending frames with the remainder named
(median excess 2 verts); chin seating closed the mean cup gap
4.74 → 1.59 mm with contact on 25+ frames; the tongue is measurably
alive (bend 14° → 49°, lateral-first exit reproduced at f240);
upper-teeth reveal did NOT move under either of two measured effectors
and is landed as a named geometric limit, not a silent claim.
