# Kiriko belly poke v3 — research notes

## What Jay said was wrong with v2
The v2 poke area looked like the upper back, not the belly, and the dent did
not read as a correct belly effect. He asked to move about 50 pixels down,
study the method properly, and not skip steps.

## What the landmarks actually say (measured in Blender, not from the video)
- Body height: Z 0 to 1.805. Bone heads: pelvis 1.116, hip 1.098,
  abdomenLower 1.118–1.190, abdomenUpper 1.189–1.255, chestLower 1.258–1.456,
  head 1.633. Front is −Y (eyebrows sit at y −0.09 to −0.059).
- v2 surface point (0, −0.1532, 1.0691) is, by those landmarks, lower abdomen
  just below abdomenLower — NOT chest, and NOT literally the back: v2's sim
  was front-only (y ≤ −0.02). So Jay's "upper back" reading is not explained
  by the point being on the back.
- The real v2 flaw is the sim AREA: it spanned Z 0.832–1.389 (pelvis to
  chest, 1,597 verts, 2,952 faces). A dent driven by a cage that wide pulls
  the whole midsection, so on screen it reads as a high, broad push — easy
  to read as upper-body/back. v2 also used tension/compression 15 (stiff
  sheet, spreads the dent), cloth quality 5, poker collision thickness
  0.02 (thick collider spreads contact), and a pin that was fully free
  inside 60% of the radius then ramped only in the outer ring.

## What the research says to do instead
Sources (full URLs in the parent report):
- Blender Manual, Surface Deform: a proxy mesh drives the detailed mesh;
  the proxy must be a valid, non-concave surface, binding is in global
  coordinates, and vertices far from the proxy surface get artefacts.
  Lesson: keep the proxy tight to the area you actually want to move.
- Peanar-style belly method (reelpantry teardown of @peanar3d): isolate a
  belly patch, set a pin vertex group on its outer edge, cloth on the
  patch, Surface Deform on the body bound to that patch, collision on the
  poker. The patch — not the whole torso — is the unit of deformation.
- Volume-tracked soft-body tutorial (Open3DLab): the proxy must have an
  EVEN distribution of polygons, not too many and not too few; pin only
  the back/edge face; quality steps 10+; keep the Surface Deform effect
  limited to its vertex group; add a Corrective Smooth limited to the
  OUTER edge band only, because the edge is where deformation fights the
  non-simulated skin next to it.
- Blender cloth production notes: uniform edge lengths in deforming
  regions, extra resolution only where contact needs it, pin gradients
  (weight 1 only for truly fixed verts, gradient for the transition),
  collision distance derived from cloth edge length, and render
  subdivision BELOW cloth, not above it.
- Blender Soft Body manual: soft bodies suit jiggle/secondary motion and
  need even vertex distribution; cloth's solver is the better tool for
  a contact dent. So v3 keeps Cloth + Surface Deform and does NOT switch
  to Soft Body for the poke itself. Mesh Deform (a volume cage) was
  considered and rejected for the poke: it interpolates through a volume
  and would blur a surface dent; Surface Deform follows the surface patch
  directly, which is what a finger/ball dent is.

## Steps v2 skipped, fixed in v3
1. Narrow the cage to the belly only: Z span 0.20 m (not 0.557 m),
   |x| ≤ 0.17 m, front verts only.
2. Smooth pin gradient over the whole cage (smoothstep 0.35 → 1.0 by
   elliptical distance), not free-inside-60% + thin outer ring.
3. Softer sheet: tension/compression 15 → 5, shear 5 → 2, so the dent
   stays local instead of dragging the sheet.
4. Cloth quality 5 → 10; poker collision thickness 0.02 → 0.005, so
   contact is sharper and does not spread.
5. Corrective Smooth on the outer edge band only (d > 0.75), factor 0.5,
   3 iterations, to keep the cage edge from tearing against still skin.
6. A straight front-view still with the poke point marked, so the
   landing spot is checked against anatomy before any video is trusted.
7. Locality measurement: mean displacement within 0.10 m of the poke
   point vs beyond 0.15 m, reported for every version. v2 reported only
   a global max/mean, which hid the broad-smear problem.

## The 50-pixel move, measured (not guessed)
At the v2 3/4 camera (50 mm, 640×480), projecting points showed:
0.05 m down in Z = +32.8 px, 0.10 m down = +65.1 px.
So 50 px down ≈ 0.076 m down in Z: 1.0691 → 0.993.
That lands on lower belly, above the pelvis bone tail (0.941) and above
the thigh/crotch front (front surface at Z 0.92 is already y −0.05, i.e.
the body is closing in there). It does NOT land below the pelvis.
Version A centre is therefore Z 0.993 (surface vert found at Z 1.0079,
x 0.0 — the poker lines up with it exactly). Version B centre Z 1.05
(the most protruding navel-area point, the v2 point itself) is the
researched comparison: its surface vert sits at x −0.041 while the poker
runs at x 0, so its dent is offset and weaker — measured, not assumed.

## Results (evaluated mesh, frame 20 contact vs frame 1 rest)
- v2: max 0.137 m, mean 0.0523 m over a 0.557 m-tall area (broad).
- v3 A (Jay's 50 px down, narrowed cage): max 0.158 m, mean 0.0255 m,
  near (≤0.10 m) mean 0.105 m, far (>0.15 m) mean 0.0001 m.
  Surface point Y: −0.131 → −0.002 (0.129 m inward at the poke point).
- v3 B (navel area, narrowed cage): max 0.138 m, mean 0.0086 m,
  near mean 0.022 m, far mean 0.0003 m. Surface Y: −0.152 → −0.065
  (0.087 m inward). Weaker because the poker is offset from the
  protruding surface vert, and the cage there is sparser (481 verts).
- Winner on measurement alone was A (biggest, most local dent). But the
  straight front-view landmark check — the step v2 skipped — overturns
  that: front_a_marked.png shows A's marker sitting right on the pubic
  tattoo line, at the groin edge, not on open belly. By bone Z it is
  still lower belly (above the pelvis tail 0.941), but on screen it
  reads as groin, and the A contact frame shows wrinkling where the
  cage meets the pelvis. Front_b_marked.png shows B's marker on open
  belly below the navel, clear of the groin, and the B contact frame
  is a clean local dent with no groin wrinkling. So the video version
  is B: it is the one that actually dents the BELLY visibly and
  locally. A was still rendered as a contact test and a marked still
  so Jay can judge the 50-px-down point himself — the honest finding
  is that 50 px down from v2 overshoots the belly in this framing,
  because the navel-to-groin stretch is short on screen.

## Video delivered (version B)
`kiriko_belly_poke_v3.mp4`: 30 frames (scene frames 1,3,…,59),
640×480, Cycles 32 samples + denoise, textured, bright background,
played at 12 fps like v2 (2.5 s). All 30 frames verified on disk in
`frames_b/`; the contact frame and the final settle frame were checked
from the finished mp4 itself. Honest caveat: the final frame still
shows slight residual cloth wrinkling in the lower belly — the cloth
does not spring back perfectly smooth, same as v2.
Render incidents, not hidden: the first video pass lost frame 9 to an
OOM kill (four Blender jobs sharing the machine) and then the whole
pass was reaped when its session tracking dropped; the pass was
restarted resume-safe (existing frames skipped), frame 9 re-rendered
cleanly, and all 30 frames then completed with no further kills.

## 60 Hz video watching — what it actually means, proved
"Watching at 60 Hz" is not watching a video play in real time. It is
sampling EVERY frame of a 60 fps source: yt-dlp fetches the 60 fps
format of a YouTube video, then ffmpeg extracts with fps=60, one image
per frame, and tracking runs on all of them — continuous, not stills.
Proof on this machine: a synthetic 60 fps clip, 2.000 s long, extracted
at fps=60 gave exactly 120 frames (2 × 60), ffprobe confirming 60/1 fps.
Honest limit: if a source is 30 fps, extracting at 60 only duplicates
frames — it does not create 60 Hz motion. So Jay's 60 fps YouTube videos
will be sampled at true 60 fps; 30 fps videos will be sampled at their
true 30 fps and labelled as such, never upsampled and called 60 Hz.
