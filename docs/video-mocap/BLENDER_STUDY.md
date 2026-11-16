# Blender study — three Facebook videos Jay sent for the deformation work

Private only. Nothing pushed to any repo. Tracking CSVs are tracking data,
not playable clips, and no retarget to any character is claimed.

Videos covered:
- **Video 133** — Dylan Brooks, "Create a soft, jiggly belly for Snorlax
  using Cloth + Surface Deform in Blender" (reel 1313908164140329).
- **Video 134** — Dylan Brooks, "Give Pikachu a soft, squishy belly using
  Cloth + Surface Deform in Blender" (reel 1011406481986427).
- **Video 132** — Charity Jacob Fitness, "Full body mobility and flexibility
  stretch" (reel 1115542341072794). Already tracked before this job; its
  tracks and REPORT.md in `video132/` are reused, not re-downloaded.

Download note (honest): both new share links first redirected to a
Facebook login / story page, and yt-dlp on the share link failed with
"This video is only available for registered users." The canonical reel
URLs were read from the share pages and downloaded directly with yt-dlp
on the first attempt each — no browser download was needed after all,
and no login or cookie was used.

---

## 1. Video 133 — Snorlax belly tutorial (47.1 s, 30 fps, 1413 frames)

What it actually shows, watched frame by frame:
- A Blender screen recording, not a real body. The creator builds a soft
  belly on a low-poly Snorlax model and bounces a Poké Ball off it.
- Mesh prep first: triangles converted to quads (on-screen count after
  conversion: Tris 804, Quads 5,057), then two levels of subdivision
  applied. Only after that is the belly touched. The belly mesh is an
  even quad grid — no long thin triangles in the sim area.
- Belly area: the whole big front belly is selected (shown orange),
  assigned to a vertex group called "belly", duplicated (Shift+D) and
  separated into its own object.
- The duplicate is made into a CLOSED volume: isolated, edge loop
  selected, extruded inward, and grid-filled. Its inner edges get a
  "pin" vertex group.
- Cloth is added to the duplicate with the pin group set, and pressure
  enabled (per the tutorial's own description). The original body gets
  a Surface Deform modifier targeting the cloth copy ("BellyCloth"),
  bound to the "belly" group. Panel seen on screen: Target BellyCloth,
  Interpolation Falloff 4.000, Strength 1.00, Vertex Group belly.
- The cloth copy is hidden and the Poké Ball gets Collision physics.
- Demo: the ball presses deep into the belly and the belly WRAPS AROUND
  the ball — a wide dent about the ball's width, with the belly bulging
  around the contact, not a small pinprick dimple. About 2 seconds after
  the press frame, the ball has bounced away and the belly is round and
  smooth again. Between press and settle the belly wobbles; the exact
  wobble frequency is NOT claimed here because the frames I sampled were
  1 second apart, which cannot resolve it.

What it teaches for the Kiriko belly poke:
- The dent must be WIDE (poker-sized, plus a margin) and
  volume-preserving: squash in the middle, bulge around the edges.
  A flat patch that only dimples is the wrong look.
- The sim mesh must be a closed, evenly subdivided quad cage with
  pressure — not a flat patch of surface triangles. The creator's own
  caption says it outright: "Simulation results depend on mesh density,
  topology, scale, and geometry" and "Pressure and collision settings
  require further tuning for your model." Density is not a detail —
  it is the result.
- The pin must hold the rim/inner edges only, so the middle of the
  belly moves freely.
- Surface Deform falloff 4.0 / strength 1.0 are the tutorial's own
  numbers — the old v2 poke already used those, so they were NOT the
  problem. The problem was the cage and the patch size (see §4).

## 2. Video 134 — Pikachu belly tutorial (53.9 s, 30 fps, 1618 frames)

What it actually shows, watched frame by frame:
- The same method on a different character: a chubby Pikachu. Steps
  shown with on-screen text: select the central belly vertices, expand
  the selection (Ctrl+Numpad+), assign a "Belly" vertex group, duplicate,
  separate, extrude and grid-fill the boundary, make a "Pin" group, add
  Cloth to the duplicate with the Pin group set, add Surface Deform to
  the original body targeting the duplicate and bind it, hide the
  duplicate, add Collision to the Poké Ball, then hit play.
- Demo: the ball hits the belly (on-screen text "AND HIT PLAY") and the
  belly dents around it; the belly wireframe is an even quad grid.
- The ball is a hard sphere with Collision — the dent shape follows
  the poker shape. A big ball makes a big dent; a small round poker
  (like a finger) should make a smaller, rounder dent. Dent width
  should scale with the poker, not be fixed.

What it teaches for the Kiriko belly poke:
- This is the standard technique, confirmed on two different characters
  by the same creator — not a one-off trick. If Kiriko's poke does not
  use a closed cage + pressure + collision poker, it is not following
  the method Jay sent.
- The belly patch in both tutorials covers the WHOLE belly, and the
  poke lands in the MIDDLE of that patch. A patch that is too big
  (pelvis to chest) puts the "middle" in the wrong place.

## 3. Video 132 — real-body stretch (17.1 s, 30 fps, 512 frames)

What it actually shows (from its existing tracks and report):
- A woman in a gym on a mat: kneeling child's-pose-style stretch, then
  supine hip/leg stretches. Clothed throughout (black top, purple
  shorts, black leg sleeves).
- NO poke, NO contact, NO press anywhere in this video — stated
  plainly. It teaches general soft-motion timing only, not poke shape.
- Hands tracked 407/512 frames (mat, then gripping legs/feet). Face,
  eyes and lips: 0/512 frames — her back is to the camera throughout,
  nothing was filled in.
- Body parameters (adapted filter, 503/512 frames pass): shoulder width
  median 0.2216 normalised, hip width 0.1395; silhouette row widths are
  dominated by the stretch transitions, not by jiggle. Hip centre moves
  with the whole-body transitions (cx range 0.264–0.411) — that is gross
  motion, not tissue jiggle.
- Thigh width L/R and calf width: NOT MEASURABLE per frame (left knee
  never tracks well enough). Thigh gap: NOT MEASURABLE per frame.
  Buttock separation: NOT VISIBLE as a line in the silhouette (clothed).
  Circumferences are pixel silhouette estimates only, NOT centimetres.
  Jiggle numbers are detrended-motion PROXIES, not tissue displacement.

What it teaches for the Kiriko belly poke:
- Timing for a SLOW press is different from a ball impact. A stretch
  moves slowly and soft areas follow with a lag, then settle after the
  move stops — no sharp bounce. A finger poke should behave the same
  way: press in over roughly half a second, hold, release, settle over
  about a second with one or two small overshoots. Not a cartoon bounce
  that goes on and on, and not a dent that freezes wrinkled (the old
  v2 poke's last frame stayed wrinkled instead of springing back
  smooth).
- Orientation check first: the video 131 upright filter (hip below
  shoulder) would have thrown away this whole horizontal video, so an
  adapted filter was used instead. Same lesson for Blender: check which
  way the body actually faces before building anything on it — and then
  do not undo that check with a patch that covers half the torso.

## 4. What the old Kiriko v2 poke got wrong, ranked

Measured facts from the v2 build (not from the videos):
- v2 surface point (0, -0.1532, 1.0691); bone heads: pelvis 1.116, hip
  1.098, abdomenLower 1.118–1.190, abdomenUpper 1.189–1.255, chestLower
  1.258–1.456. By the bones, the v2 point is lower abdomen — but the
  v2 sim patch spanned Z 0.832–1.389, pelvis to chest, so the dent
  spread up the torso and read as high/wrong.
1. Patch far too big (pelvis to chest). Narrow it to the belly only.
2. Open flat patch of triangulated surface verts — no closed volume,
   no pressure. The tutorials' closed cage + pressure is the skipped
   step that makes the belly wrap and bulge instead of just dimpling.
3. Uneven triangle density instead of an even subdivided quad grid —
   this is the likely cause of the last-frame wrinkling that never
   sprang back smooth.
4. Falloff 4.0 / strength 1.0 were already the tutorial numbers — do
   not "fix" those; fix the cage and the patch.
5. Judging a midline poke from a 3/4 view alone makes the spot hard to
   read. Judge poke position from a straight front view as well.

## 5. What v3 must do (checklist from these three videos)

- [ ] Even quad grid in the belly area (convert tris, subdivide, apply)
      before any simulation.
- [ ] Belly vertex group covering the belly only, poke point in the
      middle of it — including Jay's 50-pixels-down correction, judged
      from a straight front view.
- [ ] Closed sim cage: duplicate belly, extrude inward, grid fill,
      pin group on rim/inner edges only, Cloth with pressure.
- [ ] Surface Deform on the body targeting the cage, bound to the
      belly group, falloff 4.0, strength 1.0.
- [ ] Round poker with Collision; dent width scales with poker size.
- [ ] Motion: press in, hold, release, settle smooth within about a
      second, one or two small overshoots, no frozen wrinkle at the end.
- [ ] Deliverable judged from a straight front view AND the 3/4 view,
      with the poke point marked, before/after frames, and measured
      displacement (max + mean at contact vs rest).

## 6. Tracking counts (screen recordings — read with care)

Videos 133 and 134 are Blender screen recordings, not real people. The
MediaPipe tracks below record what the detectors found on a screen
full of Blender UI and cartoon characters; they are NOT body
measurements of a person, and the body-parameter columns for these two
videos must not be quoted as human measurements. The value of these two
videos is the watched tutorial content in §1–§2, not the tracker output.

- Video 133: 1,413 frames at 30 fps. Pose detector hits 67/1,413,
  face 63/1,413, blendshapes 63/1,413, eyes/lips 63/1,413, hands 0/1,413.
  Detector hits on a screen, not a human track.
- Video 134: 1,617 tracker rows at 30 fps (nominal 1,618 frames; one
  frame short, stated plainly). Pose detector hits 232/1,617, face 0,
  blendshapes 0, eyes/lips 0, hands 25/1,617 (presenter's hands in the
  opening section). Detector hits on a screen, not a human track. Note:
  the first tracking run on the AV1 original returned 0 frames, so the
  successful run used the H.264 working copy.
- Video 132: pose 512/512, face 0/512, blendshapes 0/512, eyes/lips
  0/512, hands 407/512, silhouette 512/512 (from its existing report).

No centimetre measurements, no 3D geometry, no tissue displacement in
mm, and no ARKit/Rokoko/face-suit capture are claimed anywhere in this
study. All widths are normalised or pixel units unless stated otherwise.
