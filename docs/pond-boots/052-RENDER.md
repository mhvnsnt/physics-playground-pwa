# Pond 052 — v5 bake + render (dance)

**Status: BAKE PASS, RENDER NOT DONE — DO NOT DELIVER.** The render has three verified defects (below). NOT delivered to Jay; parent verifies first. Nothing pushed.
Last item in the Pond queue — 295, 471 W1, 333, 471 W2 all done.

## Source (watched)

- Clip 052: one woman, long curly hair, pink-and-black lingerie-style dress, dancing in a restaurant/bar interior. Share https://www.facebook.com/share/v/1DANcEqDz2/ → reel 893416328381821.
- `v052.mp4`: 16,323,554 B, VP9, 720×1278, 29.997 fps, 71.8 s, **2,154 frames**, ONE segment. Pose 2047/2154, face 1276/2154, hands 1565/2154 (≥1 hand).
- Gate v2: **PASS**, pose ok-rate 0.714, worst median 4.0, teleports 0, flicker 0.031, face 1594.
- Source watch (15 frames, every 150f, `052_src_watch/src_sheet2.jpg`): opens with close-ups (f0 face, f150 chest), then full-body dance with turns — front (f300 arms up, f450, f750, f1050, f1500, f1800, f1950), side (f600, f1650, f2100 arms up), back (f1200, f1350). Detection 150/150 for blocks 300–1800; block 0 only 92/150, block 2100 only 32/150 (tail). d_norm median ~0.50–0.59 everywhere → **solidly standing (stand=1)** for the whole clip; no lying segments.
- **Render window: source f450–695 (Blender 451–696), 246 frames.** Front dance with arm gestures, then a turn to side/back at ~f600 — shows the most dance character in one window. Same 246-frame scale as the W2 render.

## Bake (v5)

- Script: `retarget_top15_v5.py` (43,951 B). Command pattern as 333/v5. Exit 0.
- Output: `out/v052-pond-v5.blend` 15,765,194 B + `v052-pond-v5.json` 3,916 B.
- Action: `RETARGETED_TOP15_v052_pond_v5`. Frames keyed 1995, Blender 1–2123 (source f0–2122; last 31 source frames undetected, no keys — outside the render window). Armature: tsuyu rig. Hidden: suit, boots, gloves, Body_mask.dmx, Body_belt.dmx, Body_google.dmx. Face rows keyed 1594, hand rows detected 1565. Face-axis 0, LIMB_SIGN table kept (L arm +1, R arm and both legs −1).

## Probe — PASS (window Blender 451–696, 123 samples)

**Wayup (`probe_471_wayup.py`) — PASS:**
- Spine from vertical: median **7.62°** (0.34–11.2) — upright, standing (same as 333's 7.72°).
- Pelvis Z: median **2.09** (2.05–2.12) — standing height.
- Feet Z: L median 0.27 (0.18–1.12), R median 0.31 (0.20–0.98) — on the floor; max ~1.0 = dance steps lifting off, not a defect.
- Root rot Y: median **−0.0°** (all −0.0) — v5's stand discriminator working: standing → Root ~0.
- Root loc Z: ~0.01.

**Limbs (`probe_295_limbs.py` vs source CSV, Blender f451/573/696 = source f450/572/695) — PASS, NO MIRROR:**
- Upper arms + thighs match the source to **0.0–0.5°** at all three frames (both arms, both thighs). No mirroring.
- Forearm.R at f573 off by ~60° and shins off by 17–39° — **explained, not a defect:** the v5 script skips keying a limb row when either endpoint's visibility is < 0.5, and at those frames the endpoints are below the gate (r_wrist_v 0.323 at f572; ankles 0.07–0.46; ankle_ok only 51/246 L, 24/246 R in the window). The bake correctly holds/interpolates instead of keying garbage. My source-angle comparison used those unreliable endpoints anyway. Same situation as the 295 check (right arm + legs below the gate, held, "NOT a reliable test").
- Spine ~8–11° off the source hip→shoulder angle at near-vertical — wraparound noise (atan2 is hypersensitive near ±180°); the wayup probe (7.62° from vertical) is the reliable measure.

**Aliveness (`probe_471.py`) — PASS with explanation:**
- Arm angle: L median 157.0° (113.7–179.7), R median 151.4° (117.0–172.0) — in this meter's convention 180° = straight down, so arms are mostly down/sideways = natural dance, not T-pose.
- Knee bend: L 8.0–8.2° (nearly constant), R exactly 29.4° (constant) — the shin is held (low ankle visibility) while the thigh swings, so the relative bend stays at the held value. Consistent with a standing dance (no squats); the lower legs may read slightly stiff where the source knee bends — judge from the rendered frames, not the numbers.
- Hip Z range 0.0698 (dance bounce/weight shift). Spine twist 0.0. Dead fcurves 0, no euler flips. Face_channels_keyed 0 in the probe is vacuous (layered-action walk finds no fcurves — same as the 471 reports; the bake JSON says 1594 face rows keyed).

**Verdict: bake cleared to render. No mirroring, no v5 bug. The shin hold is the correct response to bad ankles, not a defect.**

## Render

- Driver: `scripts/run_chunks_052.sh` (copy of run_chunks_471w2.sh, cam 451..696). Recipe: render_clip_v2.py, fixed camera `--cam-start 451 --cam-end 696 --frame-max-extent`, 540×960, 32 samples, bright plain background, anatomy keyframed. 16 chunks of 16 frames. Frames: `out/v052-pond-v5-frames/`. Logs: `052_render.log` + `052_render2.log`.
- **246/246 frames rendered.** 16 chunks, ~14.1 s/frame, ~60 min total. Zero failed chunks. **Incident (recovered, no frames lost):** the first driver session was killed by the runtime reaper mid-chunk (log stuck at "CHUNK 691..696 start", session record vanished, 240/246 frames done) — same pattern as the W2 run. Relaunched; the driver resumed by frame existence and rendered only the missing 6 frames (691–696) in 88 s. Driver exit 0.
- MP4: `out/v052-pond.mp4` — H.264, 540×960, 30 fps, 246 frames, 8.2 s, **442,452 B**, SHA `6b6ccfb35c868f09a3a8e2675c064c2c9ecb9ff08c6adb8ebeec7895e99474a7` (ffprobe-verified).

## Verification — FAIL (three defects, all confirmed by watching consecutive frames + source comparison)

**What passes:**
- Camera does not jump: frame-diff over 245 pairs median 0.49, mean 0.61, max 2.61 (pair 585→586). All 15 chunk-boundary diffs 0.12–1.12, inside normal motion.
- She stands upright throughout (spine 7.62°, pelvis 2.09, Root 0.0 — probe).
- Anatomy: **vulva visible, no dark blob, no clothes, nipples visible, bright plain background** — confirmed on full-res `frame_0573.png`.
- Arms match the source (0.0–0.5°) and read as dance gestures. Front-view sections match the source's facing and pose.

**Defect 1 — 3-frame leg splay (f586–588), NOT in the source. VISIBLE GLITCH.**
- Render: her legs snap wide open (123° spread) with feet in the air for exactly 3 frames (f586–588), then snap shut. Seen in `052_watch/sheet_573.png` (last 2 frames) and `sheet_586.png` (first 3 frames).
- Source images at f586–588: her legs are CLOSE together, feet on the floor, gently swaying (back view, peace signs). No splay anywhere.
- Root cause (measured): the SOURCE TRACKING misplaced her knees during the back-view turn — CSV thighL 57.0°, thighR −66.3° at f586 — while knee visibility (~0.5–0.66) still passed the 0.5 gate, so the v5 bake faithfully keyed a bad track. **This is a tracking error, not a v5 mirror/bug.** The bake is not at fault; the track is.
- Spike scan (thigh angle jumps >40°/frame): my window f450–695 has **13 spikes**; the worst cluster is f550–590 (10 spikes in 40 frames, the turn). The early clip (f54–184, close-ups) is also full of spikes.

**Defect 2 — back-view turn renders front-facing (~f573–620, ~50 frames, 20% of the window).**
- Source f573–587: her BACK is to the camera (turning, hands up in peace signs, showing her back/buttocks), swaying gently. Source f586–600: she turns through 3/4 back view.
- Render f573–600: she faces the CAMERA throughout (front view, arms up near her face). The turn is lost.
- Cause: the 2D retarget has NO yaw signal — it cannot reproduce a turn. The limbs follow the image angles, but the model's facing stays fixed toward the camera. **Method limitation, not a bug** — but it misrepresents a central part of this dance (the turn to show her back is the point of the section).

**Defect 3 — she's small in the frame + reads nearly frozen.**
- She occupies ~1/3 of frame height with large empty gray margins top and bottom. The camera was set by the full window's extent (including the splay), pushing it back.
- Frame-diff: 124/245 pairs near-frozen (<0.5), median 0.49 — vs the source's median 3.57 (but the source number is inflated by handheld camera shake). In each 15-frame window she is nearly still; the motion reads as slow pose-holds, not a dance. Partly faithful (the source IS a slow, swaying dance), but the fixed camera + held legs (low ankle visibility) make her read MORE still than the source.

**Verdict: NOT DONE. Do not deliver. The bake is good; the render is not clean.**

## Recommended next step (parent's call)

- **Re-render a FRONT-ONLY window from the SAME v5 bake — no re-bake needed: source f300–545 (Blender 301–546), 246 frames.** It avoids the back-view turn (no facing problem) and has only ONE thigh spike (f518 R, 41°) vs thirteen in the current window. The camera would frame her tighter (no splay in the extent). Front window content: full-body front dance, arms up (f300) → arms down (f450); detection 150/150; d_norm ~0.59 (standing).
- **Caveat (measured, not a guess):** no window of 052 is fully clean of turn artifacts, because she turns throughout. The f518 event is a TURN, not a tracking error — source frames f518/f524 show her turning 3/4 sideways (hand up in peace sign), and the thigh's image angle jumps because her body rotated. In a front-window render it would read as a brief right-leg step (~30° for 7 frames, f518–524). The bake faithfully reproduces it (baked thighR −12.0 at f518 → +29.5 at f519, staying ~+21–35). One 41° event is far better than the current window's 123° splay, but it is still there.
- The alternative is to re-track 052 with better knee tracking (the f585–587 knees are genuinely misplaced), or accept turn artifacts as a method limit. That call is the parent's, not this job's — this job does NOT fix v5 and does NOT re-track.

## Watch sheets (all in `~/workspace/pond-boots-work/052_watch/`)

- Render: `sheet_451.png` (f451–465, nearly still, arms at chest, legs crossed), `sheet_573.png` (f573–587, arms up, legs snap wide in last 2 frames), `sheet_586.png` (f586–600, splay 3 frames then snap shut), `sheet_682.png` (f682–696, nearly still, arms down).
- Source (same windows, for comparison): `src_sheet_451.png`, `src_sheet_573.png`, `src_sheet_586.png`, `src_sheet_682.png`, plus `src_sheet2.jpg` (15-frame overview, every 150f).
- Source frame-diff (same window f450–695, 540×960): median 3.57, mean 3.62, max 10.64, near-frozen 4/245 — vs render median 0.49, near-frozen 124/245. The source number is inflated by handheld camera shake; the body-motion comparison is the sheets, not the numbers.
