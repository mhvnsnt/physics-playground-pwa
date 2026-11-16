# Open animation sources — verified at pull time, 2026-11-03
## Used
- CMU Graphics Lab Motion Capture Database, subject 07 trial 01, file 07_01.bvh
  (also downloaded 07_02, 35_01, 35_04, 39_01 for comparison; only 07_01 used for the walk).
  Mirror used for download: una-dinosauria/cmu-mocap (BVH conversion by Bruce Hahne),
  original at mocap.cs.cmu.edu.
  Kind: motion-capture data (BVH, academic dataset).
  Licence: CMU — "free for all uses", may be copied/modified/redistributed, including
  in sold products, but may NOT be resold as motion data directly, even converted.
  Attribution required on publication: "The data used in this project was obtained
  from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
  Use here: private, non-commercial, not resold, not published as data — compliant.
  Conversion places no additional restrictions (Hahne).
## Not used, and why
- Mixamo: free clips exist, but sign-in with an Adobe ID is required to download;
  that step belongs to the user/parent browser task, not a generic subagent, and was
  not bypassed. Mixamo licence is also not an open licence (Adobe terms), so it is
  not counted as an open pack here.
- Bandai Namco mocap set: CC BY-NC-ND — No Derivatives blocks retargeting/baking,
  so it was NOT used for a baked walk, despite having feminine walk styles.
- Commercial NSFW / M-rated game animations: pattern/technique research only
  (walk timing, arm swing opposite legs, hip sway, weight shift). No files copied,
  decrypted, extracted, or bought from any closed game, no leaked/ROM material.
## Tracked mocap videos on disk — walk check
- Videos 1-14 (motion-notes.json): spine stretch, hip/glute sway (standing), upper-body
  dance, group step dance, hip openers (kneeling exercise), standing bounce, body-care
  movements. NONE is a walk. Do not retarget any of them as a walk.
- Videos 15-58 (batch results + captions): pole dance, twerk/dance, cooking, mobility
  exercise, talking-head, cleaning — none identified as a walk. Spot visual checks:
  v22 = talking head in a car (ankle data is tracker noise, not steps),
  v28 = crouch/squat dance in a bathroom (not a walk).
  Conclusion: no tracked video on disk contains a usable walk. The CMU walk above
  is the real walk source for this job.
