# Adri does the 454 walk — aliveness gate (measured from tracked CSVs, NOT from a screenshot)

Source: video 454, Karilicous Lilicous, pool/waterpark, walking toward camera holding a drink, talking/posing. 547f, 18.4 s, one continuous take. Pose CSV fixed by the lock-on job (542/547 detected, opening 30/30). Files: ~/workspace/video-mocap/video454/v454_pose.csv, v454_face_blendshapes.csv, v454_hands.csv, v454_body_params.csv, v454_body_regions.csv.

## Gate — measured from the tracked pose CSV (542 detected frames)

Arm angle = at the shoulder, between shoulder→elbow and shoulder→hip. 0° = arm hanging at side, ~90° = T-pose horizontal, ~180° = arm straight up. (Same frame as the Qhala T-pose probe.)

| Body part | Measurement (full clip) | Verdict |
|---|---|---|
| Left arm | angle min 0.3° / max 167.8° / median 40.3° | PASS — relaxed, moves; raises to pose |
| Right arm | angle min 0.0° / max 77.4° / median 33.5° | PASS — relaxed, moves |
| Hips | X 0.24–0.844, Y 0.509–1.107 (image-normalised; she crosses frame as she approaches) | PASS — big translation, weight shift |
| Legs | knees visible 542/542, ankles visible 542/542; ankle X range L −0.123–0.845, R −0.192–0.819; ankle Y range L 0.537–1.775, R 0.633–1.757 | PASS — full leg track, stepping present |
| Torso/chest | chest oscillation proxy amp 0.0017, dominant freq 1.71 Hz | PASS — moves with the walk |
| Feet / foot-slide | NOT measurable from CSV (2D-plane retarget keys segment angles) | CHECK VISUALLY on the render — feet must step, not slide |
| Breast jiggle proxy | amp L 0.0018 / R 0.0016 (vertical), peak disp 0.0106/0.0089 @f314; freq 1.71 Hz | PRESENT, small — walking cadence, not running; proxy only, never cm |
| Hip jiggle proxy | amp 0.0024 vertical, peak disp 0.0315 @f315; hip sway (X) amp 0.0035 @0.85 Hz | PRESENT |
| Mons pubis | visible 524/547 (95.8%), amp 0.0012, peak disp 0.0054 @f281 | PRESENT where visible |
| Buttock channels | buttock_L/R cx,cy + widths tracked in v454_body_regions.csv (all 547 rows) | PRESENT (tracked; oscillation stats in CSV) |
| Walk cadence | dominant freq 1.71 Hz across breast/hip/chest channels ≈ 103 steps/min | Real walking cadence |
| Approach (distance) | shoulder width median 0.065 (first 10f) → 0.088 (last 10f); peaks 0.55–0.57 @f475–482 (close-up), eases back to ~0.2 by f520+ | She approaches in stages, ends close-up, then eases back |
| Hips out of frame | hip Y > 1.0 on 8 frames only (f479–480, f541–546) | Minor — hips dip just below frame bottom at the closest moments |

## Face (thin — recorded honestly)

Face detected f420–538 only (106/547). First face lock is late because she is far away + shadowed at the start (face ~25 px wide). Peaks: mouthPucker 0.969 @f503 (held pout), jawOpen max 0.082 (mouth mostly closed — talking/pout, not open-mouth), eyeBlinkLeft 0.871 @f495, eyeBlinkRight 0.764 @f476. Where face is not detected (f0–419, f539–546), Adri's face stays neutral — never filled in.

## Hands

Hands detected f174–518 (125/547). Fingers are NOT keyed by the retarget script (2D-plane method) — wrists follow the lower-arm bones; fingers stay in the model's natural relaxed pose. The drink in her hand is a PROP, not part of any rig — no matching prop on disk; Adri's arms follow the tracked holding pose, no drink rendered, noted plainly.

## Render plan

- Bake: full 547f action RETARGETED_TOP15_v454_adri from the original Adrii_v5.2.blend (own rig, Adri Rig 727 joints, bone-check already passed: all 18 body-map bones TRUE). Hide: Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane.
- Face test still: Blender frame 504 (= source f503, pucker peak) BEFORE the full render is accepted. Adri's face axis is still PROVISIONAL (axis 1, 0.35 rad) — Kiriko 151 measured axis 0; if the test still shows twist instead of a pout, re-bake with --face-axis 0.
- Render camera: render_clip.py frames a FIXED front camera per chunk from the chunk-start bbox — so the approach stays full-body in frame, reframing every 16-frame chunk. Front view throughout (she walks toward camera).
- Windows (Blender frames = source frame + 1): A f360–479 (Blender 361–480, 120f) — approach + face lock + blinks; B f480–546 (Blender 481–547, 67f) — close-up + pout peak; then remainder f1–359 (Blender 1–360, 360f) to complete the full 547f clip. Cycles 32 samples, denoised, bright plain background, 540x960, 30 fps.
- Render rate estimate: Kiriko v151 ran ~76 s/frame at these settings; Adri may be slower (hair 1+2 = ~150k verts). Window A ≈ 2.5–3.5 h. Full clip ≈ 12–15 h. Deliver window A first, then B, then the full clip.
