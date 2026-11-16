# Area A — Soft-body / flesh deformation (deep research)

**Status: PROPOSED / STAGED ONLY — nothing in this file has been applied live.**
**Gate: Jay must preview the baked result before any live use.**
**Scope: Physique Lab, private Blender / Three.js physics sandbox, adult female characters, private use only.**
**Date researched: 2026-11-04. No repo push was made by this task. No commercial game code, models, art, or audio was copied.**

This file answers one question: why did the Kiriko belly v2 fail, and what closed-volume
parameter set should replace it — with sources, not guesses.

The known v2 fault, as briefed for this task, is:

- an **open, triangulated patch**,
- **no pressure**,
- one patch **spanning pelvis to chest**,
- a **wrinkled settle** after a poke.

Every parameter below is traced to that fault, or explicitly marked as an
inference / starting point to be tested.

---

## 1. Sources — only pages actually fetched via browser.search / browser.open

Every URL below was returned by a search or opened in this task. No URL was
guessed, shortened, or reconstructed from a domain name.

### Blender official manual (read first — these define the method)

1. Blender 5.2 LTS Manual — Cloth, Physical Properties (opened)
   <https://docs.blender.org/manual/en/latest/physics/cloth/settings/physical_properties.html>
   - Internal Springs: surface-only springs vs 3D internal springs that make a mesh
     "behave similarly to a Soft Body"; Max Spring Creation Length, Max Creation
     Diversion, Check Surface Normals, Tension / Compression, Vertex Group control,
     Max Tension / Max Compression.
   - Pressure: "Cloth pressure allows the simulation of soft-shelled objects such as
     balloons or balls that are filled with a type of fluid"; fluid modelled as a gas;
     "to emulate an incompressible liquid set Pressure Scale as high as possible
     without breaking the simulation"; Pressure is uniform pressure in units of
     Pressure Scale, can be negative; Custom Volume / Target Volume; Pressure Scale
     is ambient pressure (kPa) inside and outside, balancing when volume matches
     target — "Increase the value to make the object resist changes in volume more
     strongly"; Fluid Density (kg/litre, 1 = water) creates a hydrostatic gradient;
     "The volume of the object is not preserved. If that is desired it should be
     used together with Pressure Scale"; suggested start: Fluid Density × object
     size × 50 for Scale, to keep volume change under ~10% at normal gravity.
   - **Critical sentence for v2:** "Non-manifold meshes will work with cloth
     pressure however, pressure will escape out of the mesh holes and cause drifting
     or propulsion forces." A vertex-group mask can exclude non-manifold parts, but
     that is a workaround, not a closed volume.

2. Blender Manual — Collision (opened, 2.81 English page; the Outer / Inner
   definition is unchanged in substance in later manual versions found in search)
   <https://docs.blender.org/manual/en/2.81/physics/collision.html>
   - Thickness is "a padding distance … added to the inside and outside of each
     face, to help to prevent intersections. The soft body will come to rest at
     this distance away from the face of the colliding object."
   - Outer = size of the outer collision zone; Inner = size of the inner zone.
     Outside / inside is defined by the face normal.
   - Collision damping: 0.0 = maximum bounciness, 1.0 = no bounce at all.
   - Friction, Single Sided (collisions only on the normal side), Override Normals.
   - Modifier order: the Collision modifier on the character mesh must be **after**
     any Armature / shape-key modifiers, so the sim sees the true deformed shape.
   - Warning: "Soft body collisions are difficult to get perfect. If one of the
     objects move too fast, the soft body will penetrate the mesh."

3. Blender Manual — Surface Deform Modifier (opened; content in English, page
   served under a 2.81 ru path)
   <https://docs.blender.org/manual/ru/2.81/modeling/modifiers/deform/surface_deform.html>
   - "The Surface Deform modifier allows an arbitrary mesh surface to control the
     deformation of another, essentially transferring its motion/deformation.
     One great use for this is to have a proxy mesh for cloth simulation, which
     will in turn drive the motion of your final and more detailed mesh, which
     would otherwise not be suitable for simulation."
   - Interpolation Falloff: "How much a vertex bound to one face of the target
     will be affected by the surrounding faces … This essentially controls how
     smooth the deformations are. While lower values result in smoother
     deformations, they may also introduce slight artifacts."
   - Strength = overall influence. Bind binds the current state; until Bind is
     executed the modifier has no effect. Meshes are bound in global coordinates;
     later object transforms are ignored; only changes to the target mesh itself
     are picked up. "The further a mesh deviates from the target mesh surface,
     the more likely it is to get undesirable artifacts" — so proxy and render
     mesh must match closely at bind time.
   - Target Mesh Validity (binding fails unless all hold): no edge with more than
     two faces; no concave faces; no overlapping vertices (doubles); no faces
     with collinear edges.

4. Blender Manual — Cloth Introduction (search result, Dutch 5.2 LTS page;
   same spring taxonomy as the English manual)
   <https://docs.blender.org/manual/nl/latest/physics/cloth/introduction.html>
   - "Cloth is commonly modeled as a 2D mesh" — i.e. plain cloth is a sheet by
     default. Flesh is not a sheet; that is why Internal Springs and Pressure
     exist. Internally cloth is virtual springs between vertices: Tension
     (stiffness), Compression (force to collapse/compress), Shear (angular
     deformation), Angular Bending (resilience to folding/crumpling), each
     controllable independently in Physical Properties.

5. Blender Manual — Soft Body Settings / Goal (search results)
   <https://docs.blender.org/manual/vi/2.83/physics/soft_body/settings.html>
   - Soft Body Goal: Use Goal makes the sim use animation (armature, F-curves)
     as the desired end position. Goal Stiffness: low = very weak spring / flexible
     attachment to the goal, high = stiff attachment. Goal Damping: higher =
     spring effect ends sooner, little jiggle. Vertex Group gives per-vertex goal
     weights (× Default). Edge Springs: Pull / Push, Damp (max 50), Bending.
   - This is the Blender-native alternative to cloth pinning when a whole soft
     volume, rather than a sheet, is wanted — see "What was rejected" for why
     cloth + pressure is still the staged first choice for the belly.

6. Blender Manual — Soft Body Introduction (search result, German 4.0 page)
   <https://docs.blender.org/manual/de/4.0/physics/soft_body/introduction.html>
   - "Soft body simulation is used for simulating soft deformable objects. It was
     designed primarily for adding secondary motion to animation, like jiggle
     for body parts of a moving character." That is the manual's own framing:
     soft-body / cloth-with-pressure is a secondary-motion system, not a
     replacement for the rig.

### The belly / breast proxy method (community, open tutorials — patterns only)

7. Open3DLab — "Simulating Volume tracked boob physics [Blender]" (opened in full)
   <https://open3dlab.com/tutorials/view/4c103c44-df5b-429e-a39a-5bdd328d7943/>
   - Proxy first, render mesh second: "make a model that encases the area to be
     simulated, the proxy mesh should have even distribution of polygons, not
     too many and not too few." Copy-pasting the uneven render mesh is explicitly
     discouraged. Method shown: subdivided cube (level 3), shaped to the area,
     back face pinned at weight 1.
   - "make sure to use Real life proportions and sizes for your model, otherwise,
     you will have vastly different effects for all the parameters." **All numbers
     in this file assume a real-life-scale character (~1.6–1.7 m tall, metres in
     Blender). If Kiriko's file is not at that scale, rescale first — do not just
     paste the numbers.**
   - Parameters reported from testing: Quality Steps 10+ ("the simulation broke
     sometimes" below that); Vertex Mass ~1–2 kg for snappy, 2+ kg for heavier /
     longer jiggle; Tension Stiffness 1.6–2 (higher "will prevent the Volume
     tracking / Compression effect"); Shear Damping at max (50) in the author's
     test; Air Viscosity as a whole-sim damper ("boobs don't jiggle for 5 minutes
     after they moved"); **Pressure Scale 6000–10000 (max), recommended 10000;
     Pressure 0, or 0.1 for a little extra volume; Fluid Density 1**; shrinking
     factor ~0.1 (0 for floppier); collision distances ~0.001 for proxy and
     collider; proxy bound to the rig by Armature + Data Transfer, render mesh
     driven by Surface Deform with a vertex group limiting the affected area,
     plus Corrective Smooth on the rim only.
   - Inflation variant (different goal, do not confuse): Pressure Scale back to 1,
     Pressure ~30, Tension 0, Tension Damping max — that is for growing a shape,
     not for a resting belly that must return to volume.

8. Peanar-style belly method — video + teardown (search results; see honest gap
   in §6 about the full video transcript)
   - Video description, "It Actually Reacts When You Touch It — Create a soft,
     jiggle-style belly deformation using Cloth + Surface Deform in Blender 5.2":
     <https://www.youtube.com/shorts/4pzM6QR6h4A>
     Settings quoted in the description: Quality Steps 12; Speed 0.4; Vertex Mass 6;
     Bending Stiffness 5, Bending Damping 5; Internal Springs On, Compression 30;
     Pressure On, Pressure 1.5, Pressure Scale 300, Fluid Density 150. Plus the
     author's own warning, quoted because it governs this whole file: "These
     settings can behave very differently depending on your mesh. Mesh density,
     topology, scale, and geometry can significantly affect the simulation, so
     you may need to adjust the values for your own model."
   - Teardown of the Peanar workflow:
     <https://www.reelpantry.com/teardown/peanar3d>
     Steps as summarised there: grow a vertex selection around the belly button;
     assign belly faces to a vertex group; duplicate the mesh and separate it;
     isolate the duplicate patch, extrude the outer edges, Grid Fill, set a pin
     vertex group; apply cloth settings to the inner belly patch; add Surface
     Deform on the character targeting the patch and bind to a vertex group;
     add Collision to the hand/prop and press play. Also notes: collision shape
     set to Mesh, Deforming checked, margin reduced; cloth preset then stiffness /
     damping / pressure / self-collision tweaked; pin group assigned; cloth baked;
     Subdivision Surface added after.
   - **Reading of the two regimes (important):** the Peanar belly numbers and the
     Open3DLab breast numbers are NOT contradictory once the manual is applied.
     Pressure Scale = how hard volume is defended; Pressure = how much extra
     inflation is forced. Peanar: moderate Scale (300) + positive Pressure (1.5)
     + heavy Fluid Density (150) = a plump belly that stays plump and has weight.
     Open3DLab: extreme Scale (10000) + Pressure ~0 + Density 1 = a shape that
     defends its existing volume as hard as possible without inflating. The
     staged Kiriko belly below starts from the Peanar regime (it is belly-specific)
     and escalates toward the Open3DLab regime only if volume loss is measured.
     Never set Fluid Density to 10000 — see the correction in source 9.

9. Kris Stone breast cage tutorial via Internet Archive (search result)
   <https://archive.org/details/youtube-9g1nW6yRiyM>
   - Same cage + Surface Deform architecture as source 7. Correction carried in
     the archive note: "use Pressure / Fluid Density as 1 or 0 and NOT 10000 as
     shown in the video." This is the classic Scale-vs-Density confusion: the
     10000 belongs (if anywhere) on Pressure Scale, never on Fluid Density.

10. Blender production workflow note — Cloth Production (open, GitHub)
    <https://github.com/xliuxjianx/blender-production-skills/blob/HEAD/blender-simulation-effects/references/cloth-production.md>
    - "Use pressure for closed or intentionally masked soft shells such as
      balloons and inflated cushions. Verify normals and leaks; holes can create
      drift or propulsion." "Use pressure scale and target volume to resist
      volume loss, then test stability." "Use internal springs for shell-like
      volumetric resistance only after standard surface Cloth proves
      insufficient." "Do not enable Dynamic Mesh as a generic fix for sliding
      cloth."

### Soft-body in games — XPBD, Verlet, spring bones

11. Macklin, Müller, Chentanez — "XPBD: Position-Based Simulation of Compliant
    Constrained Dynamics", MIG 2016 (search result; PDF mirror)
    <https://github.com/matthias-research/pages/raw/edccf60cccc2880421b981343e4e4fbe22c907b9/publications/XPBD.pdf>
    - Problem solved: in classic PBD, constraint stiffness depends on iteration
      count and time step, so the same material behaves differently at different
      frame rates — "particularly problematic when creating scenes with a variety
      of material types, e.g. soft bodies interacting with nearly rigid bodies."
    - Fix: derive XPBD from an implicit time discretisation, introduce a total
      Lagrange multiplier and a per-constraint compliance α (inverse stiffness),
      so stiffness is a material property, not an iteration-count accident.
      Correction form (from the secondary XPBD explainer, source 12):
      Δλ = (−C − α̃λ) / (∇C·M⁻¹·∇Cᵀ + α̃), α̃ = α / Δt², λ accumulated across
      iterations. Constraints covered include stretch, shear, volume conservation
      and shape matching; the paper's own demo includes an inflatable balloon
      where interior air is a volume constraint.
    - **Transfer to Physique Lab:** the Three.js runtime must not be a PBD clone
      whose jiggle changes with FPS. Use XPBD-style compliance + fixed substeps,
      with an explicit volume constraint per closed area — that is the runtime
      analogue of Blender's Pressure Scale.

12. XPBD explainer / soft-body recipe — "Soft Body — how it works" (search result)
    <https://softbody.esenca.app/docs.html>
    - Recipe in one line: static mesh → volumetric tetrahedral mesh → layered
      fat/core material → XPBD + Stable Neo-Hookean elasticity → rigid skeleton
      + jiggling flesh. Notes the same three-bug warning that matters here:
      a sim can run, look plausible, and still be wrong by a large factor.
      Cites Müller et al. 2007 (PBD), Macklin et al. 2016 (XPBD), Macklin &
      Müller 2021 (Stable Neo-Hookean), Müller et al. 2005 (shape matching).

13. VRM SpringBone system (search result, DeepWiki summary of the public spec)
    <https://deepwiki.com/vrm-c/vrm.dev/4.3-springbone-physics-system>
    - "The SpringBone Physics System provides physics simulation for dynamic
      elements … The system uses a verlet integration approach with constraints
      to simulate spring-damper behavior on bone chains." Collision via
      colliders (including inside-sphere), angle limits in VRM 1.0, job-system
      parallel Verlet in current implementations. Pattern only: bone chain,
      Verlet, constraint, collider — no VRM code is copied here.

14. Rodolphe Vaillant — "Introduction to Jiggle physics and related mesh
    deformation" (search result)
    <http://mobile.rodolphe-vaillant.fr/entry/138/introduction-jiggle-physics-mesh-deformer>
    - Single-point recipe: spring toward a target + damping factor in [0, 1]
      multiplying velocity each step, so a still target settles to rest instead
      of oscillating forever; whole-mesh version attaches vertices to springs;
      explicit Verlet form given; warning that "large time step are unstable
      with any explicit integration scheme such as explicit Euler or explicit
      Verlet" — hence substeps / fixed dt in the runtime, not a bigger dt.

15. Jiggle-physics implementation guide (search result)
    <https://www.wayline.io/blog/jiggle-physics-implementation-guide>
    - "The core of jiggle physics is the spring-mass system … Configure spring
      constants (stiffness), damping factors … Higher spring constants result in
      stiffer movement, while higher damping reduces oscillations … Verlet
      integration is often preferred for its stability and performance, while
      Euler integration is simpler but can be less stable." Integrates with
      skeletal animation: base animation drives overall movement, jiggle adds
      secondary motion. Same failure modes as everywhere else: under-damped =
      endless wobble, over-damped = stiff / dead.

16. Animation-systems research note — spring-bone practice (search result)
    <https://github.com/rondorkerin/gamestack/blob/HEAD/plugins/gamestack/skills/animation-systems/GUIDE.md>
    - "Drive hair, cloth, tails, pouches, soft tissue with lightweight
      spring/jiggle bones (base animation moves the root; a spring/damper drags
      the rest), integrated stably (Verlet) so it doesn't diverge at low FPS.
      Budget the bone count." Test: "stop abruptly → elements overshoot and
      settle (follow-through), don't snap; drop FPS → simulation stays bounded."
      Failure mode: "under-damped springs at low FPS diverge and fling the mesh;
      over-damped read as stiff."

17. Wiggle Bones — Blender Extensions (opened in full)
    <https://extensions.blender.org/add-ons/wiggle-bones/>
    - "Wiggle Bones is a physics simulation add-on for Blender. It enables the
      bones to behave like dynamic springy rigid bodies, allowing for real time
      simulation of wiggly physics." GPLv3, fork of Wiggle 2 (shteeve3d lineage).
    - Features used as the bake path in §4: pinning (a wiggle bone follows a pin
      target, affecting the whole chain; accuracy depends on Quality; Forward /
      Backwards / Mixed / Dual solvers trade pinning accuracy vs cost);
      collision with meshes/collections (friction, bounce, stickiness; full-bone
      collision option); one-click Bake converting visible wiggle bones to
      keyframes, with Preroll so the sim can settle and a loop option.
    - Wiggle 2 user guide / core physics (search results):
      <https://deepwiki.com/shteeve3d/blender-wiggle-2/3-user-guide>
      <https://deepwiki.com/shteeve3d/blender-wiggle-2/4.1-core-physics-system>
      Mass-spring-damper per bone head/tail point; defaults Mass 1.0, Stiffness
      400, Stretch 0.0, Damping 1.0; "Higher values [of Stiffness] make the bone
      return faster to rest"; "Higher values [of Damping] reduce oscillation
      and velocity"; velocity damped as velocity × (1 − damp × dt) in the
      reference implementation. **Wiggle units are not Blender cloth units and
      not XPBD compliance — do not copy a number across systems.**

### Unreal Chaos Cloth + Unity Obi (patterns, not code)

18. Chaos Cloth practice — 80.lv artist breakdown (search result)
    <https://80.lv/articles/cool-limping-skeleton-warrior-motion-test-in-unreal-engine>
    - "He used low poly proxy geometry to represent the layers of cloth and
      reduce the number of simulated verts, and the secondary motion was done
      with Chaos Cloth at a baseline of 1 iteration per frame." Same proxy
      principle as Blender Surface Deform.
    - Friction Coefficient default 0.8 ("allows your cloth to drape realistically");
      "Turn this down to 0.3 if your cloth is getting stuck on your mesh and not
      resetting." Gravity default 1: "Turn this down to 0.1 or lower for anything
      you want to appear springy or more reliably hold its shape." "Combine
      lower gravity with Animation Stiffness Low to .5 or higher to achieve a
      rigid look … Pair Animation Stiffness with Animation Damping Low to .3 or
      higher to soften the result."

19. Chaos Cloth setup guide — cgguru (search result)
    <https://www.cgguru.com/unreal-cloth-and-hair-simulation>
    - "Chaos cloth has a built-in low res sim mesh to hi res render mesh pipeline."
      Sim mesh skinned to the rig; render mesh bound to sim mesh. Max Distance:
      "A setting of 0 causes the full rig to drive the vert, no simulation is
      calculated. A setting greater than 0 allows the vert to sim based on how
      far you set your max distance." Backstop "keep[s] the cloth from going past
      the skinned cloth opposite of the normal." Physics assets = capsule
      colliders per bone, isolatable per cloth object. Bend stiffness high +
      "Use Bending Elements" for leather-like resistance; "crank up the
      Iteration Count" for stiffness; Density / Drag / Lift tuned for wind and
      movement response.

20. Chaos Cloth low-budget setup — Epic forums (search result)
    <https://forums.unrealengine.com/t/how-to-setup-low-budget-chaos-cloth-sim/2701370>
    - Budget recipe: sim vertices under 300, PBD constraints only, substeps and
      iterations set to 1, ~0.35 ms per asset at LOD0 in the author's test; set
      unused stiffnesses to 0 so those constraints are disabled at runtime;
      "Try using the Backstop constraint instead of collision capsules if you
      can, it reduces collision complexity to an O(1) problem instead of an
      O(n)"; limit kinematic points (Max Distance 0); MaxIterations to 1, or
      iteration count rises as FPS drops under 60.

21. Obi — Volume Constraints tutorial (search result; the Obi docs page itself)
    <https://obi.virtualmethodstudio.com/tutorials/volumeconstraints.html>
    - "Volume constraints can be used to simulate some sort of softbody physics,
      though they are not suitable for very stiff softbodies. Volume constraints
      are better suited for very soft, blobby bodies like a partially deflated
      beach ball and, in the case of cloth, they require the cloth mesh to be
      closed (that is, no holes on it). Also note that pressure constraints
      must usually be used together with distance constraints."
    - Pressure: "Percentage of the original mesh volume that the constraints
      must strive to maintain. 1 means 100% of the original volume, 0.5 equals
      50% of the original volume, and 2 = 200% (overpressure)." Inflation demo:
      pressure ramped 0.1 → 2 on a ground-fixed sphere.
    - Obi forum pattern (search result): overpressure 0 → 70 combined with
      distance stretching scale 0 → 4 to inflate a yolk — i.e. volume and
      distance constraints are tuned together, never volume alone.

22. Obi Softbody setup context (search result — asset-store review thread, used
    only for the architecture pointer, not for numbers)
    <https://assetstore.unity.com/packages/tools/physics/obi-softbody-130029/reviews>
    - Publisher's own doc list confirms the Obi architecture: solver, collisions,
      softbody setup, blueprint editor, skinner (mesh bound to softbody particles),
      convergence. The transferable pattern is particles + constraints + skinner,
      identical in shape to Blender's proxy + Surface Deform.

---

## 2. What was learned

### 2.1 The architecture that works everywhere is the same, in three layers

1. **Rig / animation layer** — bones move the body. Never replaced by the sim.
2. **Low-resolution closed proxy layer** — a small, even, all-quad, watertight
   volume per body area, pinned at its rim / back, carrying Cloth + Internal
   Springs + Pressure (Blender), or particles + distance + volume constraints
   (Obi / XPBD), or a low-poly sim mesh with Max Distance + Backstop (Chaos).
3. **High-resolution render layer** — the original mesh, driven by Surface
   Deform (Blender) / skinner (Obi) / render-mesh binding (Chaos), limited to
   the area's vertex group, with Corrective Smooth on the rim only.

Simulating the render mesh directly fails for the reason the Surface Deform
manual states: the final mesh "would otherwise not be suitable for simulation"
— uneven density, too many vertices, triangles from import, and detail (eyes,
hair, accessories) that must never be simulated.

### 2.2 Why an open flat patch fails — five separate mechanisms, not one

| # | Mechanism | What the source says | What it looks like in v2 |
|---|-----------|----------------------|--------------------------|
| 1 | **Pressure escapes** | Manual: non-manifold holes → "drifting or propulsion forces". Obi: volume constraints "require the cloth mesh to be closed (that is, no holes on it)". | A dent pushes air / volume out of the open edge. Nothing pushes it back, so the dent stays or the patch drifts. |
| 2 | **No volume to conserve** | Manual: volume is preserved only with Pressure Scale + Target Volume together; Fluid Density alone does not preserve volume. XPBD: volume conservation is its own constraint, separate from stretch/shear. | With Pressure off, the patch is a sheet. A poke stretches the sheet; the sheet has no reason to return to its original volume. |
| 3 | **No through-thickness springs** | Manual: surface springs "only apply to 2D surfaces"; Internal Springs are what make a mesh "behave similarly to a Soft Body". | A flat patch has no front-to-back springs, so a poke dents locally and the surrounding area does not bulge / rebound as flesh does. |
| 4 | **Wrong boundary** | Open3DLab: pin the back face at weight 1; the proxy "encases the area". Peanar teardown: pin group on the patch rim, then Grid Fill to close it. | An open patch's free edge is a boundary that can flap, slide, and leak. A closed volume's rim is anchored to the body, so force is contained. |
| 5 | **Coupling across areas** | One torso patch couples belly, chest, and pelvis into one Target Volume and one spring network. | A belly poke moves the chest and pelvis, and chest/pelvis motion feeds back into the belly. Settle becomes a whole-torso wobble, not a local jiggle. |

### 2.3 Why a triangulated patch wrinkles and settles wrinkled

- Triangles are not forbidden by the Surface Deform manual, but the manual's
  target-validity rules (no doubles, no concave faces, no collinear edges, no
  edge shared by >2 faces) are far harder to satisfy on an imported triangulated
  patch, and uneven triangle sizes mean uneven spring lengths.
- Cloth springs live on edges. Uneven edge lengths = uneven local stiffness:
  short edges act stiff, long edges act floppy, so a poke folds along the
  weakest lines and the fold lines persist. That is the wrinkled settle.
- Low bending stiffness + low bending damping lets folds form; low quality
  steps lets them jitter instead of resolving. Open3DLab's "Quality Steps 10+
  as the simulation broke sometimes" and the Peanar belly's Quality 12 / Bending
  5 / Bending Damping 5 are both responses to exactly this.
- A hard pin step (weight 1 next to weight 0 with no gradient) creates a crease
  line at the rim. Pin falloff must be a gradient over 2–3 rings, and the rim
  needs Corrective Smooth — Open3DLab's rim-only corrective group exists for
  this reason.

### 2.4 Pressure, Internal Springs, and Fluid Density are three different knobs

Confusing them is the most common failure in the tutorials surveyed:

- **Pressure (uniform, in units of Pressure Scale):** forced inflation.
  0 = no forced inflation, defend existing volume only. 1.5 (Peanar belly) =
  gently plump. 30 with Scale 1 (Open3DLab inflation variant) = grow the shape.
- **Pressure Scale (kPa, ambient):** how hard volume change is resisted.
  300 (Peanar belly) = moderate defence + plumpness. 6000–10000 (Open3DLab
  volume tracking) = near-rigid volume defence. Higher is not "better" in
  general: too high fights the poke itself and explodes at low quality steps.
- **Fluid Density (kg/litre):** weight / hydrostatic gradient inside the volume.
  1 = water-like. 150 (Peanar belly) = deliberately heavy, weighted flesh.
  10000 on this knob is a documented mistake (source 9), not a setting.
- **Internal Springs Tension / Compression:** through-thickness shape memory.
  Peanar belly Compression 30 holds the belly's depth; Open3DLab keeps surface
  Tension low (1.6–2) precisely so volume tracking / compression can still happen.
  If surface tension is too high, the volume constraint cannot do its job.

### 2.5 Pin / falloff is a gradient, not a switch

- Cloth pinning: a vertex group, weight 1 = pinned to the animated position,
  weight 0 = fully simulated, partial weights = softer pinning (Blender cloth
  panel behaviour, confirmed in the production note and the pinning guides).
- Soft Body Goal is the same idea as a spring: weight × Default × Stiffness,
  with Damping controlling how fast the goal spring settles.
- Surface Deform has its own vertex group (which render verts follow the proxy)
  and its own Interpolation Falloff and Strength. The staged pipeline value
  inherited from the project is Falloff 4.000, Strength 1.00. The manual says
  lower falloff = smoother, but may introduce slight artifacts — so 4.000 is
  kept as the staged default, with 2–3 as the first fallback if a rim crease
  appears. Do not change both the pin gradient and the Surface Deform falloff
  in the same test, or the cause of any change is unknowable.

### 2.6 Collision: small, after the armature, on the right object

- The hand / prop is the Collision object. The body core (a low-poly duplicate
  of the torso, or the original body mesh itself where it is clean) must also
  be a Collision object, or the proxy can sink into the torso instead of
  denting against it. Its Collision modifier must sit after Armature.
- Effective collision distance = cloth collision distance + collider
  Outer/Inner. Defaults are "way too high" in community practice (Daz forum
  thread, search result: set Distance to 0 and let Blender bump it to the
  minimum, same for Thickness Outer/Inner, then raise Collision Quality if
  penetration persists). The staged values below start small and are raised
  only if penetration is observed — never start large, or the poke will stop
  centimetres before the skin and read as "no dent".
- Damping on collision: 1.0 = no bounce, 0.0 = maximum bounce. Flesh wants
  high collision damping (little bounce) plus spring damping for the jiggle
  itself — the two damps are not interchangeable.

### 2.7 Spring physics for secondary motion: the pattern top games use

In spirit (patterns only, no copied code, no claimed per-game values):

- **Chain, not blob, for appendages:** base animation moves the root; a
  spring/damper drags each following point (Wiggle / SpringBone / spring-bone
  guides). For flesh areas, the equivalent is a small set of proxy control
  points or bones, not one giant spring.
- **Verlet, fixed dt, substeps:** Verlet is preferred over explicit Euler for
  stability and performance (sources 13, 14, 15, 16); large steps destabilise
  even Verlet, so the runtime uses fixed substeps and clamps dt.
- **Lag + overshoot + settle, in that order:** a good secondary motion lags
  behind the root, overshoots once or twice, then settles. The test in source 16
  is the acceptance test: stop abruptly, confirm overshoot-and-settle, not a
  snap; drop FPS, confirm the sim stays bounded.
- **Settle-time design target (derived, not quoted):** for a damped oscillator,
  settle time ≈ 4 / (ζ·ω), where ω = √(k/m) and ζ = c / (2√(k·m)).
  A ~1 s settle with one visible overshoot means ζ ≈ 0.3 and ω ≈ 13 rad/s
  (≈ 2 Hz). Softer areas sit lower (ω ≈ 10–11, longer lag, more overshoot);
  firmer areas sit higher (ω ≈ 15–18, faster settle, less overshoot). If a
  baked jiggle settles in under 0.3 s it reads as stiff; if it is still visibly
  moving after 2 s it reads as jelly. Both are tuning failures, not "more
  jiggle".
- **Max excursion as a safety rail:** Chaos Max Distance and Obi-style max
  offsets are the same idea — a hard cap on how far a simulated point may leave
  its animated position. Every area below gets one. Without it, a fast poke or
  a low-FPS frame flings the proxy.
- **XPBD compliance as the runtime material:** one compliance per constraint
  type (stretch, shear, volume) per area, not one global "softness". Belly =
  high volume compliance (soft) + low stretch compliance (skin resists
  stretching); thigh = the reverse. That separation is exactly what the XPBD
  paper's balloon / volume-vs-stretch figure demonstrates.

### 2.8 Kiriko belly, specifically: what "narrow the belly area" means in sim terms

The brief for this file notes the old poke point read as upper back, and that
the dent area spanned pelvis to chest. In sim terms that is three errors at once:

1. The proxy covered too much anatomy, so its Target Volume and spring network
   were torso-scale, not belly-scale.
2. The poke target was defined on the render mesh, not on the proxy's belly
   region — so the dent centre and the sim centre disagreed.
3. No rim gradient separated belly from chest/pelvis, so force propagated.

The fix is therefore geometric before it is numeric: a new closed belly proxy
whose rim sits inside the belly (below the lower-belly / navel line at the
bottom, below the ribcage at the top, inside the side waist lines), pinned at
that rim, with its own Target Volume, before any number is tuned. Tuning a
pelvis-to-chest patch cannot fix a pelvis-to-chest patch.

---

## 3. Proposed parameter sets — STAGED, not applied

**How to read this section.** "Blender" values are Blender Cloth panel values
for a real-life-scale character in metres. "Wiggle / runtime" values are the
bake / Three.js fallback for the same area, in their own units — never copy a
Blender number into Wiggle or XPBD or vice versa. "Start" is the first test
value; "If … then …" is the only approved adjustment ladder. Change one knob
per test bake.

**Common to all areas (do not vary these per area in the first pass):**

- Proxy: closed, manifold, all-quad, normals outward, no doubles, no concave
  faces, no collinear edges (Surface Deform validity, source 3). Check with
  Select Non-Manifold; fix the mesh, do not mask the error with a vertex group.
- Proxy follows the rig: Armature modifier + Data Transfer of the area's
  weights (Open3DLab method), placed before Cloth in the stack.
- Render mesh: Surface Deform, Target = proxy, Vertex Group = area group,
  Interpolation Falloff 4.000, Strength 1.00 (staged pipeline value; fallback
  2–3 if a rim crease appears), Bind at the rest pose, frame 0.
- Corrective Smooth: rim ring only, never the whole simulated area.
- Bake, do not just play: bake the cloth cache, then bake Wiggle (if used) with
  Preroll so the sim settles before frame 0, then review the baked clip.
- Bright, plain-background proof stills + motion clip per area before any
  landing decision (project rule; not a physics parameter, but a gate).

### 3.1 Per-area table

| Parameter | Belly (Kiriko first) | Breast (each side, separate proxy) | Buttock (each side, separate proxy) | Thigh (each side, separate proxy) |
|---|---|---|---|---|
| **Proxy shape** | Closed belly volume: front belly surface + back plate just inside the torso core, rim inside belly bounds (see §2.8) | Closed breast volume: front breast surface + back plate on the chest wall, never crossing the centreline | Closed buttock volume: rear surface + back plate on the pelvis / upper-leg core | Closed thigh volume: sleeve around the upper leg, closed at top (hip) and bottom (above knee) — not an open tube |
| **Target edge length (quad)** | 1.5–2.5 cm | 1.0–1.5 cm (more curvature, needs finer mesh) | 1.5–2.0 cm | 2.0–2.5 cm |
| **Topology** | All-quad, even distribution; no tris, no n-gons | Same; mirror, do not merge across centreline (Open3DLab centreline warning) | Same; separate left/right proxies, do not share a centre seam | Same; separate left/right |
| **Quality Steps** | 12 | 12 (10 minimum per Open3DLab) | 12 | 10 |
| **Collision Quality** | 4–6, raise only if penetration | 4–6 | 4–6 | 4 |
| **Speed** | 0.4 (Peanar belly value; slows the sim so a poke reads as flesh, not cloth) | 1.0 (volume-tracked breast is tuned at full speed; slow it only if it explodes) | 0.7 | 1.0 |
| **Vertex Mass (kg)** | 6 (Peanar belly) — heavy, weighted belly | 1–2 (Open3DLab; 2+ for heavier / longer jiggle) | 3–4 | 2–3 |
| **Tension Stiffness** | 2–5 (low: must not fight volume return) | 1.6–2 (Open3DLab; higher blocks volume tracking) | 5–8 (firmer) | 8–12 (firmest; thigh skin is tauter, excursion smallest) |
| **Compression Stiffness** | 5–8 | 2–4 | 8–12 | 10–15 |
| **Shear Stiffness** | 2–5 | 2–4 | 5–8 | 8–12 |
| **Bending Stiffness** | 5 (Peanar belly) | 2–3 (low: breast must fold softly, not crease) | 5–8 | 8–10 |
| **Tension Damping** | 5 | 10–20 (raise toward 50 only if wobble persists; shear damping 50 was Open3DLab's max) | 10–15 | 10–15 |
| **Compression Damping** | 5 | 10–20 | 10–15 | 10–15 |
| **Shear Damping** | 10–20 | 50 max in Open3DLab's test; start 30, raise if needed | 20–30 | 20–30 |
| **Bending Damping** | 5 (Peanar belly) | 10 | 10 | 10 |
| **Air Viscosity** | 1–2 | 2–5 (whole-sim damper; the "don't jiggle for 5 minutes" knob) | 2–3 | 1–2 |
| **Internal Springs** | On. Max Creation Length: belly depth × 1.5 (so front-to-back springs form, side-to-side springs do not span the whole torso). Check Surface Normals On. Tension 5, **Compression 30** (Peanar belly) | On. Max Creation Length: breast depth × 1.5. Tension 2, Compression 10–15 (softer than belly: breast must compress) | On. Max Creation Length: buttock depth × 1.5. Tension 8, Compression 20 | On. Max Creation Length: thigh radius × 1.5. Tension 10, Compression 20–30 (firmest shape memory) |
| **Pressure** | **1.5** (Peanar belly; gentle plumpness) | **0** (Open3DLab; 0.1 only for a touch more volume) | **0.5** (slight plumpness, less than belly) | **0** (thigh volume defended by Scale + internal springs, not inflation) |
| **Pressure Scale (kPa)** | **300** start (Peanar belly). Escalation ladder if volume loss measured: 300 → 1000 → 3000 → 10000 (Open3DLab regime), raising Quality Steps first at each step | **10000** start (Open3DLab volume tracking; breast must not lose volume when squashed) — if it fights the poke, drop to 3000, do not drop Pressure below 0 to compensate | **1000** start; escalate to 3000 if squashed flat | **1000** start |
| **Fluid Density** | **150** (Peanar belly; heavy flesh) — only with Scale 300. If Scale is escalated to 10000, drop Density to 1 (Open3DLab regime); never run Scale 10000 + Density 150 together untested | **1** (Open3DLab; water-like) | **1–5** | **1** |
| **Target Volume** | Custom Volume Off first (compute from the closed proxy at bind). Turn On only if the proxy is deliberately scaled at bind time | Same | Same | Same |
| **Shrinking Factor** | 0 (belly must not pre-shrink; test 0.1 only if the rest shape sags) | 0.1 (Open3DLab) | 0–0.1 | 0 |
| **Pin group (Cloth Shape)** | Rim + back plate = 1.0, gradient to 0 over 2–3 rings (~3–5 cm) into the front belly; centre 0. Pin Stiffness 1.0 | Back plate (chest wall) = 1.0, gradient to 0 toward the apex; apex 0 | Upper + inner attachment rim = 1.0, gradient to 0 toward the outer / lower curve; fullest point 0 | Top rim (hip) + bottom rim (above knee) = 1.0, gradient to 0 over 2–3 rings; mid-thigh front/outer 0 |
| **Surface Deform group** | Belly verts only, feathered 1–2 rings past the proxy rim (rim-only Corrective Smooth covers the seam) | Breast verts only, feathered at the chest-wall edge | Buttock verts only, feathered at the hip / leg seam | Thigh verts only, feathered at hip and knee seams |
| **Collider: hand / prop (Collision)** | Outer 0.003, Inner 0.001, Damping 0.8, Friction 0.5, Single Sided Off (prop must push from any side) | Same | Same | Same |
| **Collider: body core (Collision, after Armature)** | Outer 0.002, Inner 0.001, Damping 0.8, Friction 0.3 (so the proxy slides, not sticks, on the core) | Same | Same | Same |
| **Cloth collision distance** | 0.001 (Open3DLab) — raise only if penetration | 0.001 | 0.001 | 0.001 |
| **Self-collision** | Off for the first belly pass (one closed volume, no cloth-on-cloth). On only if the proxy folds onto itself, with distance 0.001 | Off first; left/right proxies must never self-collide across the centreline | Off first | Off first |
| **Max poke excursion (design cap)** | ~4–6 cm dent at centre, rebound overshoot ≤ 1 cm past rest, settle ~1 s (see §2.7) | ~3–4 cm squash, overshoot ≤ 0.5 cm, settle ~0.8–1 s | ~3–4 cm, overshoot ≤ 0.5 cm, settle ~0.7–1 s | ~2–3 cm, overshoot ≤ 0.5 cm, settle ~0.5–0.8 s |
| **Wiggle / spring-bone fallback (own units, NOT Blender units)** | Stiffness ~200–300 (softer than Wiggle default 400), Damping ~1.0–1.5, Mass 1.0, Stretch 0 | Stiffness ~250–350, Damping ~1.5–2.0, Mass 1.0, Stretch 0 | Stiffness ~350–450, Damping ~1.5, Mass 1.0, Stretch 0 | Stiffness ~400–500, Damping ~1.0, Mass 1.0, Stretch 0 |
| **Runtime XPBD analogue (Three.js, patterns only)** | Volume compliance high (soft), stretch compliance low (skin resists stretch), shear mid; substeps ≥ 4/frame at 60 fps, fixed dt | Volume compliance very low (near-rigid volume defence, mirroring Scale 10000), stretch mid | Volume mid, stretch low | Volume mid-low, stretch very low (firm) |

### 3.2 The same sets as JSON (staged, machine-readable)

```json
{
  "status": "PROPOSED_STAGED_ONLY",
  "gate": "Jay preview required before any live use; nothing here has been applied",
  "assumptions": {
    "character_height_m": "1.6-1.7",
    "units": "Blender metres; Blender cloth values are NOT Wiggle/XPBD values",
    "proxy": "closed, manifold, all-quad, normals outward, no doubles/concave/collinear faces",
    "surface_deform": { "interpolation_falloff": 4.0, "strength": 1.0, "fallback_falloff": "2-3 if rim crease appears" },
    "common": { "corrective_smooth": "rim only", "bake": "cloth cache first, then Wiggle with preroll if used" }
  },
  "areas": {
    "belly": {
      "priority": "first (Kiriko)",
      "rim": "inside belly bounds only; below ribcage, above lower-belly line, inside waist lines",
      "edge_length_cm": "1.5-2.5",
      "quality_steps": 12, "collision_quality": "4-6", "speed": 0.4, "vertex_mass_kg": 6,
      "stiffness": { "tension": "2-5", "compression": "5-8", "shear": "2-5", "bending": 5 },
      "damping": { "tension": 5, "compression": 5, "shear": "10-20", "bending": 5, "air_viscosity": "1-2" },
      "internal_springs": { "on": true, "check_surface_normals": true, "max_creation_length": "belly depth x 1.5", "tension": 5, "compression": 30 },
      "pressure": { "uniform": 1.5, "scale_kPa": 300, "fluid_density": 150, "escalation_ladder_scale": [300, 1000, 3000, 10000], "escalation_note": "if scale goes to 10000, drop fluid_density to 1 and raise quality steps first" },
      "shrinking_factor": 0,
      "pin": "rim + back plate 1.0, gradient to 0 over 2-3 rings (~3-5 cm), centre 0, pin_stiffness 1.0",
      "collision": { "cloth_distance": 0.001, "hand_outer": 0.003, "hand_inner": 0.001, "core_outer": 0.002, "core_inner": 0.001, "damping": 0.8, "hand_friction": 0.5, "core_friction": 0.3, "self_collision": false },
      "design_cap": { "max_dent_cm": "4-6", "max_overshoot_cm": 1, "settle_s": "~1" },
      "wiggle_fallback": { "stiffness": "200-300", "damping": "1.0-1.5", "mass": 1.0, "stretch": 0 },
      "xpbd_analogue": { "volume_compliance": "high", "stretch_compliance": "low", "shear_compliance": "mid" }
    },
    "breast": {
      "per_side_proxy": true, "never_cross_centreline": true,
      "edge_length_cm": "1.0-1.5",
      "quality_steps": 12, "collision_quality": "4-6", "speed": 1.0, "vertex_mass_kg": "1-2",
      "stiffness": { "tension": "1.6-2", "compression": "2-4", "shear": "2-4", "bending": "2-3" },
      "damping": { "tension": "10-20", "compression": "10-20", "shear": "30-50", "bending": 10, "air_viscosity": "2-5" },
      "internal_springs": { "on": true, "max_creation_length": "breast depth x 1.5", "tension": 2, "compression": "10-15" },
      "pressure": { "uniform": 0, "uniform_alt": 0.1, "scale_kPa": 10000, "scale_fallback": 3000, "fluid_density": 1 },
      "shrinking_factor": 0.1,
      "pin": "back plate (chest wall) 1.0, gradient to 0 toward apex, apex 0",
      "collision": { "cloth_distance": 0.001, "hand_outer": 0.003, "hand_inner": 0.001, "core_outer": 0.002, "core_inner": 0.001, "damping": 0.8, "hand_friction": 0.5, "core_friction": 0.3, "self_collision": false },
      "design_cap": { "max_squash_cm": "3-4", "max_overshoot_cm": 0.5, "settle_s": "0.8-1" },
      "wiggle_fallback": { "stiffness": "250-350", "damping": "1.5-2.0", "mass": 1.0, "stretch": 0 },
      "xpbd_analogue": { "volume_compliance": "very low", "stretch_compliance": "mid", "shear_compliance": "mid" }
    },
    "buttock": {
      "per_side_proxy": true,
      "edge_length_cm": "1.5-2.0",
      "quality_steps": 12, "collision_quality": "4-6", "speed": 0.7, "vertex_mass_kg": "3-4",
      "stiffness": { "tension": "5-8", "compression": "8-12", "shear": "5-8", "bending": "5-8" },
      "damping": { "tension": "10-15", "compression": "10-15", "shear": "20-30", "bending": 10, "air_viscosity": "2-3" },
      "internal_springs": { "on": true, "max_creation_length": "buttock depth x 1.5", "tension": 8, "compression": 20 },
      "pressure": { "uniform": 0.5, "scale_kPa": 1000, "scale_escalation": 3000, "fluid_density": "1-5" },
      "shrinking_factor": "0-0.1",
      "pin": "upper + inner attachment rim 1.0, gradient to 0 toward fullest point, fullest point 0",
      "collision": { "cloth_distance": 0.001, "hand_outer": 0.003, "hand_inner": 0.001, "core_outer": 0.002, "core_inner": 0.001, "damping": 0.8, "hand_friction": 0.5, "core_friction": 0.3, "self_collision": false },
      "design_cap": { "max_squash_cm": "3-4", "max_overshoot_cm": 0.5, "settle_s": "0.7-1" },
      "wiggle_fallback": { "stiffness": "350-450", "damping": 1.5, "mass": 1.0, "stretch": 0 },
      "xpbd_analogue": { "volume_compliance": "mid", "stretch_compliance": "low", "shear_compliance": "mid" }
    },
    "thigh": {
      "per_side_proxy": true,
      "edge_length_cm": "2.0-2.5",
      "quality_steps": 10, "collision_quality": 4, "speed": 1.0, "vertex_mass_kg": "2-3",
      "stiffness": { "tension": "8-12", "compression": "10-15", "shear": "8-12", "bending": "8-10" },
      "damping": { "tension": "10-15", "compression": "10-15", "shear": "20-30", "bending": 10, "air_viscosity": "1-2" },
      "internal_springs": { "on": true, "max_creation_length": "thigh radius x 1.5", "tension": 10, "compression": "20-30" },
      "pressure": { "uniform": 0, "scale_kPa": 1000, "fluid_density": 1 },
      "shrinking_factor": 0,
      "pin": "top rim (hip) + bottom rim (above knee) 1.0, gradient to 0 over 2-3 rings, mid-thigh front/outer 0",
      "collision": { "cloth_distance": 0.001, "hand_outer": 0.003, "hand_inner": 0.001, "core_outer": 0.002, "core_inner": 0.001, "damping": 0.8, "hand_friction": 0.5, "core_friction": 0.3, "self_collision": false },
      "design_cap": { "max_squash_cm": "2-3", "max_overshoot_cm": 0.5, "settle_s": "0.5-0.8" },
      "wiggle_fallback": { "stiffness": "400-500", "damping": 1.0, "mass": 1.0, "stretch": 0 },
      "xpbd_analogue": { "volume_compliance": "mid-low", "stretch_compliance": "very low", "shear_compliance": "low" }
    }
  },
  "test_ladder_per_area": [
    "1. Bind at rest; play 30 frames with no poke — proxy must not drift, inflate, or sag (drift = leak / open mesh / wrong Target Volume).",
    "2. Slow poke to design cap depth, hold 10 frames, release — measure dent, rebound overshoot count, settle time.",
    "3. If volume loss: raise Pressure Scale one ladder step AND Quality Steps first; never raise Fluid Density to compensate.",
    "4. If wrinkled settle: raise Bending Damping, then Bending Stiffness, then Quality Steps — one knob per bake.",
    "5. If rim crease: widen pin gradient by one ring, then drop Surface Deform falloff 4 -> 3 -> 2.",
    "6. If poke stops before skin: lower collider Outer/Inner toward 0.001; if proxy sinks into torso: add/raise body-core collider, raise Collision Quality."
  ]
}
```

### 3.3 Kiriko belly — staged build order (geometry before numbers)

1. Measure Kiriko's file first: height, belly depth, and whether the file is at
   real-life scale. If not, rescale the working copy (original untouched) — all
   numbers above assume real-life scale (source 7).
2. Build a new closed belly proxy from scratch (subdivided-cube method, source 7)
   or from a clean all-quad retopology of the belly region — not by patching the
   v2 triangulated patch. Rim inside the belly bounds (§2.8). Back plate just
   inside the torso core so front-to-back internal springs have something to
   connect to, with Check Surface Normals on.
3. Pin gradient, Armature + Data Transfer, Surface Deform bind at rest.
4. Apply the belly column of §3.1 exactly as the first bake. No other area
   active in that bake, so belly behaviour is measurable on its own.
5. Run the six-step ladder in the JSON. Only after the belly passes (no drift,
   dent 4–6 cm, one overshoot, settle ~1 s, no persistent wrinkles, no rim
   crease) is the same method cloned to breast / buttock / thigh with their
   own columns — never by reusing the belly proxy or its Target Volume.

---

## 4. What was rejected and why

| Rejected approach | Why it fails / why it is not used |
|---|---|
| Open flat patch, no pressure (v2) | Pressure escapes through holes (manual); no volume constraint; no through-thickness springs; free edge flaps. See §2.2. |
| Triangulated imported patch as sim mesh | Uneven edge lengths → uneven spring stiffness → fold lines that persist; Surface Deform validity harder to satisfy; render-mesh density is wrong for sim (sources 3, 7). |
| One pelvis-to-chest patch | One Target Volume + one spring network couples unrelated areas; poke propagates; belly centre and sim centre disagree (§2.8). |
| Pressure = 0 + no internal springs, for flesh | That is a sheet, not a volume. Flesh needs either Pressure Scale + Target Volume, or Internal Springs, and in practice both (manual §Pressure + §Internal Springs). |
| Fluid Density = 10000 | Documented mistake (source 9). The large number belongs, if anywhere, on Pressure Scale. Density 10000 makes the volume enormously heavy and unstable. |
| Pressure Scale = 10000 + Fluid Density = 150 together, untested | Two extreme regimes stacked. Peanar (Scale 300 / Density 150) and Open3DLab (Scale 10000 / Density 1) are separate regimes; mixing their extremes is not a "best of both". Escalate one ladder at a time (§3.2). |
| Simulating the render mesh directly | Manual's Surface Deform rationale: the final mesh "would otherwise not be suitable for simulation". Same in Chaos (low-res sim mesh) and Obi (particles + skinner). |
| Copying a commercial game's flesh/cloth code or values | Out of scope for this task and against project rules. Only public patterns are used: proxy + volume + spring/damper + max-distance cap. No per-game values are claimed here. |
| Explicit Euler at variable frame dt in the Three.js runtime | Unstable at large steps even for Verlet (source 14); PBD stiffness becomes iteration/FPS-dependent without XPBD compliance (source 11). Runtime must use fixed substeps + compliance. |
| Dynamic Mesh as a generic fix for sliding | Production note (source 10): only when modifiers/shape keys above Cloth intentionally change rest shape per frame. Not a poke fix. |
| Raising collision Outer/Inner to "fix" penetration | Large padding makes the poke stop before the skin and hides the real problem (usually missing body-core collider or low Collision Quality). Start small, raise Quality first (manual + community practice). |
| Hard pin step (1.0 next to 0.0) | Creates a crease line at the rim. Pinning is a gradient; the seam is finished with rim-only Corrective Smooth (source 7). |
| Baking Wiggle without Preroll | The sim starts unsettled, so frame 0 already contains a transient. Wiggle's own bake guidance is Preroll to settle + loop option (source 17). |
| Dark / moody proof renders | Project rule (not physics): bright, well-lit, plain background by default. A dark render hides wrinkles, rim seams, and volume loss — the exact faults this file exists to catch. |

---

## 5. Limits / honest gaps — what this file does NOT establish

1. **No Kiriko mesh was measured in this task.** Height, belly depth, existing
   vertex groups, and current scale are unknown here. Every number is a staged
   starting point for a real-life-scale character, not a measured fit to Kiriko.
   The first build step (§3.3 step 1) exists because of this gap.
2. **No Blender test bake was run in this task.** The parameter sets are
   derived from the sources above, not verified against Kiriko's mesh. A set
   that fails its six-step ladder is a failed set, and the ladder — not
   enthusiasm — decides the next value.
3. **Peanar video numbers come from the video description / teardown summary
   found in search, not from a full transcript of the video itself.** The
   workflow steps (duplicate → Grid Fill → pin → cloth → Surface Deform →
   hand Collision) are corroborated by the teardown; the exact on-screen values
   beyond the description's list were not independently re-verified here.
4. **No separate "Dylan Brooks" source page was located as its own fetched page
   in this task.** The belly method is therefore cited as the Peanar-style
   Cloth + Surface Deform method (sources 8, 7, 10), not attributed to a
   specific Brooks page or value set. If a Brooks page is later fetched, its
   values should be added as a new source row, not merged silently into the
   Peanar numbers.
5. **Blender, Chaos, Obi, Wiggle, and XPBD numbers are not interchangeable.**
   Blender Pressure Scale (kPa), Obi Pressure (fraction of original volume),
   Chaos Max Distance / Animation Stiffness, Wiggle Stiffness (default 400),
   and XPBD compliance α live in different unit systems. §3.1 keeps them in
   separate rows for that reason. Any "conversion" between them would be a
   fresh derivation, not a source quote.
6. **Chaos and Obi values here are patterns from artist / forum / tutorial
   pages, not from the official Epic / Virtual Method Studio reference pages
   fetched in full.** The official-manual pages that were fetched in full are
   the Blender ones (sources 1–3). Before any Unreal or Unity build, the
   current official Chaos Cloth Panel reference and Obi manual should be
   fetched and their values re-checked.
7. **Settle-time / frequency targets (§2.7) are derived from damped-oscillator
   theory, not quoted from a game or paper.** They are design targets for the
   acceptance test ("~1 s, one overshoot"), not measurements of any shipped game.
8. **The thigh and buttock columns are the least sourced.** Breast (Open3DLab)
   and belly (Peanar) have direct tutorial sources; buttock and thigh values
   are extrapolations of the same method (firmer, smaller excursion, higher
   tension/compression, lower pressure) and must be treated as the weakest
   part of this file until their own bakes pass.
9. **Runtime (Three.js) behaviour is not covered by a Blender bake.** A Blender
   cloth bake proves the offline look; the phone runtime needs its own XPBD /
   Verlet implementation with fixed substeps, volume constraints, and max-distance
   caps, tuned separately. Do not present a Blender bake as runtime proof.
10. **Nothing here is live.** This file is research + staged parameters only.
    No file was pushed, no live model was changed, and Jay's preview gate still
    applies to every area before any landing decision.
