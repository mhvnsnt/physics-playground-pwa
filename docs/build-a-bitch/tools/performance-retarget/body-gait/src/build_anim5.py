#!/usr/bin/env python3
"""build_anim5.py — the v5 drive is the AUDITED drive, verbatim.
anim2.json (solve.py from MediaPipe world landmarks) measured clean
against the reel (audit A: every frontal channel 0-11%). V4 replaced
parts of it with fitted scalars (GIR/GAIN/G_roll) and a phase-
contaminated image-roll series and broke the body. V5 applies ZERO
repairs, ZERO gains: frames copied byte-for-byte, provenance block
added. Roll under-read (8.3 vs 10.7 deg image GT) is a property of
the world-landmark reconstruction — named in DELTA-REPORT-V5, not
gained away."""
import json
V3="/home/hatch/workspace/_adri-waddle-v3-20261109"; OUT="/home/hatch/workspace/_adri-waddle-v5-20261109"
anim=json.load(open(f"{V3}/anim2.json"))
anim["v5_drive"]={"source":"anim2.json verbatim (solve.py, MediaPipe world landmarks)",
 "gains_applied":"NONE — no GIR, no DRIVE_GAIN, no G_roll, no roll injection, no giration injection",
 "audit":"frontal channels vs reel solved series 0-11% (measure_pelvis4.py, pelvis4.json)"}
json.dump(anim, open(f"{OUT}/anim5.json","w"))
print("anim5.json written:", len(anim["frames"]), "frames, pelvis channels identical to anim2:",
      all(anim["frames"][i]["pelvis"]==json.load(open(f"{V3}/anim2.json"))["frames"][i]["pelvis"] for i in range(188)))
