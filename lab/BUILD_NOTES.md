# Physics Lab — build notes

The LAB tab (`lab/`) is a native vanilla-JS port of the physics-lab
capabilities of two React apps. React cannot be embedded in this static
PWA (no build step, GitHub Pages), so every system below was reimplemented
from scratch in dependency-free ES5-style JS on top of the vendored
three.js r147 UMD build. No CDN, fully offline-capable.

## Port sources

- **mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-**
  (React 19 + R3F + custom WebGL shaders): the mass-spring soft-body engine
  (Hooke's-law vertex integration, hyper-elastic strain flush coloring,
  plasticity), skeletal jiggle-bone dynamics (secondary-motion inertia with
  spring restoration + kinetic impulse propagation), the FACS morph-target
  facial engine, and the formant-to-viseme mapping concept.
- **mhvnsnt/Physics-sandbox-playground**
  (React 19 + Rapier/Jolt WASM + XPBD): the XPBD deformable-mesh constraint
  set (distance / bending / volume / shape-matching — we port distance +
  volume-pressure), the active-ragdoll pipeline (15-capsule rigs,
  PhysicsRigGenerator), RigAnalyzer semantic bone discovery, the
  PhysicsAnimationBridge bone-arbitration pattern, the fluid/viscous
  material systems (droplets, viscosity, splats), and the ARKit-52 facial
  morph expression stage.

## The five labs

All labs register as `window.PhysicsLab.labs.<name>` with
`{ title, hint, enter(ctx), exit(ctx), update(dt), onPointerDown/Move/Up,
buildControls(el, ctx) }`. `lab.js` owns the single three.js scene,
model loading (Scarlett / Madelyn GLBs, cached, rest pose snapshotted and
restored on lab exit), the picker UI, and gesture routing.

**Touch model (documented):** OrbitControls always owns the camera.
Labs claim a one-finger gesture only when the pointer goes down *on* their
interactive target (capture-phase listener on the wrap div calls
`stopPropagation()` before OrbitControls sees it). Empty-space drags always
orbit. Exceptions: Jiggle uses tap-on-up (no claim — taps don't rotate);
Fluids disables `controls.enableRotate` so one finger paints emitters while
two fingers still pinch/pan.

### 1. Jiggle Bones (`lab-jiggle.js`)
Auto-detects bone chains by name regex (chest/breast, butt/glute, thigh,
hair/ponytail, tail, skirt), preferring `DEF-` deform bones on Rigify rigs.
Each chain is a verlet rope anchored at the chain-root bone; bones are
re-posed per frame by aligning rest direction to rope direction (quaternion
`setFromUnitVectors`), which is stable at any stiffness. Controls: per-chain
toggle chips, Stiffness (1–200 → constraint iterations), Damping (0.1–5),
Gravity (0–2), Impulse! button, Sway toggle (procedural idle motion so
chains react). Tap the model = impulse at the tap point.

### 2. Soft Body (`lab-softbody.js`)
Icosahedron blob (detail 5, 362 verts welded by position hash) as a verlet
mass-spring system: edge distance constraints (Stiffness = iterations
1–30), velocity damping (0–0.5), volume-preservation pressure term (0–2,
divergence-theorem volume vs rest volume applied along normals), ground
plane with friction. Drag the blob to poke/stretch it (grabs nearest
vertex, drags on a camera-facing plane). Per-vertex strain (mean edge
stretch) drives a blue→cyan→green→yellow→magenta stress ramp. Poke! and
Reset buttons.

### 3. Fluids (`lab-fluid.js`)
400-particle pool (`THREE.Points`, additive blending, vertex colors).
Drag with one finger to spray from an emitter raycast onto the z=0 plane;
pointer velocity flings droplets. Gravity, floor bounce, and a 14-ring
splash pool. Water/Slime toggle changes viscosity (drag), gravity,
droplet size, bounce, and color. Clear button. One finger always paints in
this lab — use pinch / two-finger drag for the camera.

### 4. Ragdoll (`lab-ragdoll.js`)
Discovers semantic bones by name (hips, spine, chest, neck, head,
upperArm/forearm/hand L/R, thigh/shin/foot L/R; `DEF-` preferred, sides
from `.L`/`.R`/`_L`/`_R` suffixes) and builds verlet point masses joined
by bone-length distance constraints. Each frame the model's *real* bones
are re-posed from the particles (direction alignment + hips translation),
so Scarlett/Madelyn themselves collapse. Pink bone lines + blue joint
spheres visualize the sim; drag any joint to throw. Controls: Drop
(bind-pose reset + lift), Pin hips toggle, Walk toggle (procedural leg
pump). If fewer than 8 bones map, falls back to a procedural box-limbed
humanoid dummy.

### 5. Face / Visemes (`lab-face.js`)
Scans for morph targets first (one slider per target if present — our GLB
exports strip them, so a note explains bone posing is the live path).
Otherwise finds facial bones (jaw, eyes, lids, brows, mouth, cheek,
tongue) and exposes X/Y rotation sliders per bone. Viseme preset buttons
(A E I O U M Rest) drive jaw/mouth poses; Reset face zeroes everything.

## Mobile laws honored
- 48px+ touch targets (buttons, chips, sliders), `touch-action` tuned per
  surface, `env()` safe-area padding via existing CSS vars.
- Zero horizontal overflow: all panels use flex/grid within the viewport;
  the controls live in a scrollable bottom sheet (portrait) / side panel
  (landscape).
- One screen, one job: lab picker → active lab with ‹ Labs back button;
  model chips only show for model labs (jiggle/ragdoll/face).
- Sim loops preallocate temps; no per-frame allocation in hot paths;
  the rAF loop skips rendering entirely while the tab is inactive.
