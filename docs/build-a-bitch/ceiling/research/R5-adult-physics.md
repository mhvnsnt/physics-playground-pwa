# R5 — ADULT-PHYSICS STACK (sex-tech) — Research Report

**Lane:** R5, CEILING-100 program (Build-A-Bitch line). **Date:** 2026-11-16.
**Method:** public docs/pages/papers only (`browser.search` / `browser.open`). Nothing downloaded, bought, cracked, or signed into. A source that needs a login or paywall is logged LOGIN-GATED with its exact URL — none of the ranked sources needed one; the paid items below were verified from their public store/docs pages only.
**Scope rules in force for this lane (owner 2026-11-16 ~11:20 EST):** (1) DO NOT REMAKE ANY EXISTING VIDEOS — Life Cut films/re-shoots are the queue chat's lane; this lane is research only, and the program's later proof videos will be FRESH proof videos of the NEW fixes only. (2) Findings are written living-log style — each as **what + source + licence + status + gap** — so the coordinator can fold them into `docs/build-a-bitch/realism-stack/REALISM-STACK.md`. (3) Scope boundary: R6 (per-model packs), R7 (real rooms + props), R8 (clinical/scientific depth) are separate lanes — not covered here. Jiggle stays with the SquishyFX lane: their refs are studied, not re-surveyed.

**Read first (not re-derived):** program `CHECKPOINT.md`; SquishyFX lane survey `~/workspace/_squishyfx-native-20261116/survey/FREE-TOOLS.md` (RitTools cube-proxy = free mode, fails no-proxy bar; JiggleGen proxy-by-architecture + $15; Goo Physics $20, not free; Softbody PRO 3.0 $120 storefront, licence unstated, docs-only; EXea Jiggle GPL-3.0 bone springs; Blender 5.2 native GN + XPBD). PP jiggle state as briefed: physics-sandbox-playground PRs #10/#11 (KawaiiPhysics MIT + VRM SpringBone MIT, JiggleAreas/JiggleBoneSystem, per-area jiggle scales already exist) — the bone-spring tier is therefore ALREADY COVERED in our runtime, and is the baseline every candidate below is measured against.

**Defects this lane feeds:** 1 (cheek/fat soft tissue — needs volume-preserving deformation under the finger, tension propagating through the cheek), 2 (tongue/oral contact — must SLIDE over teeth/lips, not phase through), 3 (full-body collision — parts touch and bounce off, never clip). **Headline up front: no adult system below does tongue/oral collision.** What they offer defects 2–3 is the *contact model* (colliders + sliding/friction + deformation under contact), not a tongue solver.

---

## Ranked table

| Rank | System | What it is | Licence | Pullability | Contributes that the free stack lacks | Must be built ourselves |
|---|---|---|---|---|---|---|
| **1** | **FSMP — Faster HDT-SMP** (+ BodySlide port) | Skyrim SE/AE/VR skinned-mesh physics plugin; the adult-game physics standard. XML-driven physics bones + Bullet solver + body colliders, stepped once per frame after animation, simulated bones written back | **GPL-3.0** (repo LICENSE file; Nexus page: forks must stay GPL-3.0) | **FETCH-VERIFIED — pullable.** Public repo, active, 984 commits, v4.2.0 (Aug 2026). Cleanest reuse path is the BodySlide port, not the SKSE plugin | The only candidate that is BOTH open-source AND production-proven at adult-physics scale: an authoring format (physics XML + XSD/Schematron validation), a per-frame solver loop, constraint/collider model, and a proven decoupling from its host game (BodySlide port, Aug 2026) | The solver itself, re-targeted at our runtime (see §HDT-SMP port plan). No tongue content; no dense-surface sim (it sims bone chains/grids, mesh follows by skinning) |
| **2** | **CBP / CBPC** (CBP Physics + Physics with Collisions) | Skyrim breast/butt/belly bounce + sphere-collision with hands, body parts, genitals. "Not pre-calculated or fake physics — calculations every frame", spheres instead of vertices | **CBP original: MIT** (per CBPC's own README, polygonhell released the source under MIT). **CBPC itself: source NOT LOCATED** — distribution is Nexus only | **FETCH-VERIFIED (CBP core, MIT, via CBPC README + `github.com/cbpphysics/CBPSSE` cited in community sources — repo itself not opened this lane). CBPC: NOT-RANKABLE as code** (no public repo found; treat as methods-only) | The simplest proven contact model in the field: per-zone spring bounce PLUS collision spheres fitted to the body (with 0-weight/100-weight sphere interpolation), and — uniquely — collision of flesh zones against *hands and other body parts*, which is defect 3's exact interaction, and the closest existing analogue to defect 2's sliding contact | Sphere authoring per model (fit spheres to Adri/Kiriko/etc.), the spring solver in JS, friction/sliding response. No surface deformation — bounce moves bones, mesh follows |
| **3** | **Virt-A-Mate (VaM, MeshedVR) + Naturalis docs** | Unity adult VR sandbox; soft-body + joint sim + "skin-accurate collisions"; buttocks flatten on a bed, penetration deforms instead of clipping. Genesis 2 base (G8 planned). Naturalis (everlaster) is the community TittyMagic/BootyMagic plugin with full public docs of the technique | **Proprietary** (VaM core, no source). Naturalis docs are public; its licence was not stated on the docs page read | **METHODS-ONLY — NOT PULLABLE.** VaM core is paid/proprietary (free version is view-only; Creator Key $8 via one-time Patreon sub). Naturalis docs are FETCH-VERIFIED and citable as a spec | The single best public spec of **volume-preserving flesh under grab/contact** — the exact thing defect 1 lacks: a soft-physics mesh of joints over the breast/glute volume, mass estimated from actual volume, **Local Distortion Physics** (fat spring rises as skin compresses), **Depth Physics** (stiffness rises as skin is pushed in), **Mesh Pressure** (internal pressure force prevents volume loss when grabbed/collided with), collider friction tied to skin gloss. Nothing in the free stack has this behaviour written down anywhere | Everything: the soft-physics mesh, the pressure/distortion rules, the solver — clean-room, in our own code, on Blender XPBD (offline) / Ammo.js (web). VaM's own engine internals were NOT verified (no public source confirms which solver it uses — do NOT claim Obi or any other engine) |
| **4** | **PhysBones / SquishyBones (VRChat) + Dynamic Bones family** | VRChat's native secondary-motion bones (Apr 2022), free replacement for the paid Unity Dynamic Bones asset. SquishyBones (PhysBones 1.1, May 2023) adds stretch/squish — bone length changes with motion | **Spec public, code proprietary.** PhysBones lives in the VRChat SDK (proprietary); its full parameter spec is published in VRChat's official docs/wiki. Dynamic Bones is a paid Unity Asset Store asset (price not verified this lane — do not quote one) | **SPEC-VERIFIED, CODE NOT PULLABLE.** The parameter model is fully documented and re-implementable; the solver source is not public | A complete, battle-tested **tuning spec** for bone springs (Pull / Spring / Momentum / Stiffness / Gravity / Gravity Falloff / Immobile; Angle / Hinge / Polar limits; sphere/capsule/plane colliders; grab & pose interaction), plus SquishyBones' stretch/squish as the bone-level analogue of volume preservation. But: PP already has this family (KawaiiPhysics + VRM SpringBone, MIT) — marginal value is the spec + SquishyBones, not a new capability | A SquishyBones-equivalent length-change term on top of our existing spring bones, if wanted. No surface deformation; no flesh contact model |
| **5** | **Koikatsu / Honey Select 2 (Illusion)** | Unity adult character games. Breast physics = Unity **Dynamic Bones** on Bust01/02/03 bones; community BepInEx editors expose the parameters live | **Game + Dynamic Bones: proprietary/paid.** Community editors are public GitHub repos (IllusionMods org; BepisPlugins listed LGPL-3.0 — per-plugin licences not individually verified this lane) | **METHODS-ONLY.** Nothing pullable except parameter-editor code (which edits a paid asset's parameters — useless without that asset) | Confirmation that the whole Illusion line is bone-spring + colliders, and the community tooling pattern (live per-bone parameter editing, per-zone distribution curves via DynamicBoneDistributionEditor, BreastPhysicsController). No new solver idea beyond what PP already has | Nothing to pull; at most, copy the *editor UX* idea (live per-zone distribution curves) for our own jiggle tuning UI |
| **6** | **DAZ dForce cloth** | Cloth/hair simulation engine bundled with Daz Studio since 4.10 (Oct 2017). Per-surface sim attributes, collision against the posed/animated figure, memorized-pose workflow. Runs on OpenCL 1.2 | **Proprietary (Daz Studio is freeware/proprietary). Engine itself $0 — bundled free.** No source. Game/interactive use needs a separate Daz Interactive Licence | **NOT PULLABLE — methods-only, and limited.** Free to *use* inside Daz Studio, but nothing to wire into Blender or three.js | Teaches the collision-with-body model on our exact bases (Genesis 8/9 — Scarlett G9, Kiriko G8): garments/hair sim against the figure, per-surface material params, sim-from-memorized-pose. But it is **cloth/hair only — no flesh soft-body, no jiggle, no contact deformation of skin**. Directly relevant only if/when we sim garments or hair in Daz | A cloth path in our own stack (Blender Cloth / XPBD Cloth Dynamics already covers this — dForce adds no capability there). No flesh contribution |

### Also found (adjacent, not in the brief — one line each)
- **Obi Softbody (Virtual Method, Unity Asset Store, $55, proprietary):** oriented-particle XPBD solver, volumetric softbodies with self-collision and rigid-body interaction, skinned-mesh skinning. Methods reference only. Notable because it is the closest commercial analogue to what our Blender-5.2-XPBD clean-room build should do — and because it proves XPBD + shape-matching is the right solver family for defect 1. Do not buy; study its public manual's solver description if needed.
- **Ammo.js / Jolt (web):** Ammo.js is Bullet compiled to WASM — the only web physics option with a soft-body/cloth solver (three.js ships an `AmmoPhysics.js` helper; `btSoftRigidDynamicsWorld`). JoltPhysics.js is the maintained modern alternative with soft bodies. These are the *carriers* for the FSMP port plan below, not adult systems themselves.

---

## Per-system detail

### 1. FSMP — Faster HDT-SMP (Rank 1 — the pullable one)

**What it is.** Skinned-mesh physics for Skyrim SE/AE/VR, the actively maintained continuation of HDT-SMP (original author hydrogensaysHDT, MIT-released on retirement; current maintainer DaydreamingDay/DaymareOn). Nexus mod page: "an SKSE plugin allowing advanced physics, movements and collisions, to be applied to actors via XML configuration files." Last updated 26 Aug 2026; repo v4.2.0 adds physics-from-config for any race/creature.

**Published mechanism (verified from repo + Nexus + the BodySlide/NV ports).** Per frame, after the game has animated every actor and before drawing, FSMP: (1) finds items carrying the `HDT Skinned Mesh Physics Object` tag naming a physics XML; (2) builds a physics system from that XML (reader, templates, constraints); (3) reads the animated pose, steps Bullet with FSMP's solver setup and time-stepping, and writes the simulated bones back so the bones rendered this frame are the simulated ones. The physics content is authored as: physics bones (chains, or cloth bone grids generated by the `smpify` tooling), collision shapes fitted to the body, constraints, and wind. It uses Bullet 3.25 with FSMP's own patches (non-Hookean springs, profiler gate) and multithreaded Bullet classes. **One sub-claim NOT verified:** whether the deformable part is literally Bullet's `btSoftBody` class or a custom spring/constraint network over bone chains — the pages I could read describe "FSMP's solver set-up", "templates and constraints", and a "collision merge buffer", but none names `btSoftBody`. Do not assert it either way until a build lane reads `src/hdtSkinnedMesh`. The port plan below does not depend on the answer.

**Licence / pullability: FETCH-VERIFIED, GPL-3.0.** Repo: https://github.com/DaymareOn/hdtSMP64 — public, default branch `dev`, 984 commits, 81 stars, 43 forks, 115 releases, LICENSE file present, GitHub metadata "GNU General Public License v3.0". Nexus page states forks must be licensed GPL-3.0 (or compatible) and provide their code. **Copyleft consequence: any code ported or adapted from FSMP must itself be GPL-3.0.** That is a real constraint on our repo — the build lane must either (a) accept GPL-3.0 for the physics module, or (b) clean-room reimplement solver *semantics* (studying FSMP as reference) and only reuse the XML *format* (data, not code). Decide before building.

**What it contributes that we lack.** (i) A proven authoring format: physics XML validated against XSD/Schematron, with a validator (`smp report`) and a modder guide — our per-zone tuning currently has no equivalent declarative format (the SquishyFX lane's PRESET SCHEMA v1 is the start; FSMP's XML is the mature version). (ii) A per-frame loop contract (animate → step → write back) proven at adult-physics scale on real bodies. (iii) The BodySlide port proves the core decouples from Skyrim.

**The BodySlide port — the key finding.** BodySlide and Outfit Studio (ousnius, GPL-3.0) ported FSMP's `hdtSkinnedMesh` core in Aug 2026 (`src/physics/hdt/README.md`, read directly): "The simulation, collision and constraint code is ported as-is. Only the dependencies on the game and its engine were replaced" — Skyrim `RE::` types and Intel TBB replaced with standard C++, Bullet multithreaded classes replaced with single-threaded equivalents (stock Bullet lacks the `BT_THREADSAFE` task scheduler), skeleton I/O rebound from the game's `NiNode` tree to Outfit Studio's own skeleton, XML reimplemented on tinyxml2. It previews the *same XML files the game consumes, with the same behavior*, including collider visualisation, wind controls, and a grab-the-mesh collision probe ball. **This is the proof that FSMP's core is portable, and the reference implementation a build lane should study first** — it is a smaller, decoupled, single-threaded C++ core with a README documenting every change made during the port.

**What must be built ourselves.** The runtime target (three.js web + Blender offline), the skinning bridge (our GLB models, not NIF), per-model physics authoring (XML per model/zone), and all tongue/oral content (FSMP has none).

### 2. CBP / CBPC (Rank 2 — simplest proven contact model)

**What it is.** CBP Physics (polygonhell) = basic breast/butt/belly bounce from a simple physics model. CBPC (Shizof) = CBP + collisions: breasts, butt, belly, vagina (and more) collide with NPC/player hands, genitals, and (VR) weapons; "CBPC is not Pre-Calculated or Fake Physics. It just uses spheres instead of vertices to make its calculations. Calculations are made every frame."

**Published mechanism.** Spring bounce per flesh zone driven by bone motion, plus **collision spheres fitted to the body** — config files give sphere centre + radius per zone, with separate 0-weight and 100-weight values interpolated by body weight (e.g. `[NPC L Breast] -0.5,6.0,-5.0,7.1 | -1.0,7.0,-6.0,6.5`). The 3BBB body family splits the work: SMP handles breasts, CBPC handles belly/butt/legs — i.e. the field's own standard practice is *two solvers cooperating per zone*, which matches our stack shape (bone springs + surface solver + collision).

**Licence / pullability.** CBP original: **MIT** — verified via CBPC's own README ("He released the source code with MIT license, which allowed me to continue on his work") and a community comparison page listing both HDT-SMP and CBP as MIT. The original CBP repo (`github.com/cbpphysics/CBPSSE`, cited in community sources) was **not opened this lane** — a build lane should open it and confirm the LICENSE file before pulling. CBPC itself: **source NOT LOCATED** (Nexus distribution only, no public repo found in search) — treat CBPC as methods-only; only the CBP core is claimed pullable, and only after that repo check.

**What it contributes.** The only system here where *hands and body parts collide with flesh zones* is a first-class, shipped feature — that is defect 3's interaction and the nearest existing analogue to defect 2's sliding contact. And the sphere-fitting authoring (per-zone spheres, weight-interpolated) is directly portable: our models already have per-zone anatomy, and fitting collision spheres per zone is a small, well-specified authoring job. Its lesson for defect 1 is negative but useful: spheres + bone bounce give jiggle and contact, but **no surface deformation** — a grabbed cheek would move as a rigid-ish zone, not tent. That is exactly the gap Naturalis's mesh pressure fills (rank 3).

### 3. Virt-A-Mate + Naturalis (Rank 3 — best methods reference for defect 1)

**What it is.** VaM (MeshedVR) is a Unity adult VR/desktop sandbox: "MeshedVR combines soft-body physics, joint simulation and skin-accurate collisions, so characters bend, jiggle and react when you or an object touches them." Bodies are Genesis 2 based (Genesis 8 support planned). "When you're sitting your character on a bed, the buttocks will flatten in response" — flattening under contact, not clipping, is the shipped behaviour. Naturalis (everlaster) is a free community plugin (BootyMagic/TittyMagic) with full public documentation of how VaM's soft physics is driven.

**Published mechanism — Naturalis docs (read directly, the most valuable single source this lane found).** A **soft-physics mesh**: a lattice of joints laid over the breast/glute volume, driven by VaM's physics, plus the rigid skeleton's joint physics. Mass is calculated automatically by estimating the actual glute/breast volume. Then four rules that nothing in our free stack has written down:
- **Local Distortion Physics** — soft-physics parameters adjust dynamically from local skin compression/stretching (distance of each soft joint from its neighbours); e.g. "Fat Spring increases as skin is compressed, causing the local area to resist further compression."
- **Depth Physics** — parameters adjust from local skin depth (distance of each joint from the centre of the glute/breast); e.g. "Fat Spring increases as skin is pushed in by collision, causing the local area to become more rigid."
- **Mesh Pressure** — "expands the overall glute/breast soft physics mesh with an internal pressure force in response to skin being pushed towards the center — this prevents the mesh from losing volume when grabbed or collided with, and helps produce more realistic shapes when collision is occurring." This is the volume-preservation rule defect 1 needs: the cheek must tent and stretch under the hook finger *without losing volume*.
- **Collider Friction** — skin becomes more slippery automatically as skin gloss increases.
- Plus: physics rate must be synchronised with frame rate, or the sim feels unresponsive — a real-time tuning note for our web runtime.

**Licence / pullability: METHODS-ONLY.** VaM is proprietary; no source. Free version is view/interact-only; editing needs a Creator Key ($8 via a one-time MeshedVR Patreon subscription — subscribe once, keep the key; latest builds need a current sub). VaM + vamX bundle is $39.99 on itch.io. **Do not buy, download, or crack — methods reference only, per program law.** Naturalis's docs are public and citable as a spec; the plugin itself lives on the VaM Hub (not pulled, not needed — the docs are the deliverable).

**What it contributes.** The behaviour spec for defect 1 (volume-preserving flesh under a grabbing/colliding finger) and for defect 3's contact deformation (flattening under contact). No other source in this survey describes *how* to keep flesh volume under contact — Softbody PRO's docs say "volume-preserving" but not how; Naturalis says how (pressure + distortion + depth rules).

**What must be built ourselves.** All of it, clean-room, in original code: a soft-physics joint lattice over a flesh zone, volume-from-mesh mass estimation, the three adaptive rules, on Blender 5.2 XPBD offline and Ammo.js (or Jolt) in the web runtime. **Unverified — do not claim:** which solver VaM itself uses internally. No public source I read names it; the Obi Softbody results that surfaced are about Obi, not VaM.

### 4. PhysBones / SquishyBones + Dynamic Bones (Rank 4 — spec, not a new capability)

**What it is.** PhysBones (VRChat, 21 Apr 2022) are the native, free replacement for the paid Unity Dynamic Bones asset; Dynamic Bones uploads are now auto-converted and no longer permitted for new avatars (VRChat 2024.3.1). SquishyBones (PhysBones 1.1, 3 May 2023) let bone length change with motion — "the illusion of a mesh or physbone being stretched or compressed, affecting bone length, compared to being moved around like a standard Physbone."

**Published mechanism (VRChat official docs/wiki, read via search).** Per-chain Verlet-style secondary motion with two integration types: **Simplified** (Pull = force returning bones to rest; Spring = wobble while returning) and **Advanced** (Pull, Momentum, Stiffness). Gravity acts as a ratio of rest rotation; Gravity Falloff reduces gravity near rest orientation; Immobile damps locomotion-driven motion. Limits: None / Angle (cone) / Hinge (single plane) / Polar (spherical segment, costlier). Colliders: sphere / capsule / plane. Grab Movement controls how grabbed bones follow the hand; a `Parameter` prefix exposes `IsGrabbed / IsPosed / Angle / Stretch / Squish` animator values. Hard limits: 256 transforms per component; never put PhysBones on humanoid bones.

**Licence / pullability: SPEC-VERIFIED, CODE NOT PULLABLE.** The parameter model is fully public; the solver ships inside the proprietary VRChat SDK/client. Free to use *inside VRChat only*. Dynamic Bones itself is a paid Unity Asset Store asset — its price was **not verified this lane** (the $30 figure that surfaced is DOTS Dynamic Bone, a different product — do not quote it as the Dynamic Bones price).

**What it contributes.** The most complete public *tuning spec* for bone springs anywhere — parameter names, ranges (0–1), and behaviours a build lane can copy verbatim as our own preset schema. SquishyBones' stretch/squish is the bone-level version of the volume story. **But the honest ranking note:** PP already has this capability (KawaiiPhysics MIT + VRM SpringBone MIT, PRs #10/#11). PhysBones adds a spec and a length-change term, not a new solver. It contributes nothing to defect 2 (no oral contact) and nothing to defect 1's surface deformation.

### 5. Koikatsu / Honey Select 2 (Rank 5 — confirms the pattern, nothing to pull)

**What it is.** Illusion's Unity adult character games. Breast physics is Unity **Dynamic Bones** on bones Bust01/02/03 (plus butt via HSPE's "butt physic" and similar). The community ecosystem is BepInEx plugins: **BreastPhysicsController** (control DynamicBone parameters for breasts), **DynamicBoneDistributionEditor** (edit base values — Damping, Elasticity, Inertia, Radius, Stiffness — *and their distributions along the chain*, plus EndOffset, gravity/force vectors; drop-in replacement for DynamicBoneEditor), **TitiYureEditor** (on-the-fly breast Dynamic Bones adjustment), **Boop V2** (jiggle on mouse hover over chest/butt, incl. hair/items with dynamic bones), **ModBoneImplantor** (inject physics bones into clothing at runtime).

**Licence / pullability: METHODS-ONLY.** Game and Dynamic Bones are proprietary/paid. The editors are public GitHub repos under the IllusionMods org; BepisPlugins is listed LGPL-3.0, but **per-plugin licences were not individually verified** — a build lane must check each repo's LICENSE before reusing code. And the editors are only useful with the paid asset they edit.

**What it contributes.** Two transferable ideas, both small: (1) **distribution curves** — physics parameters varying along a bone chain (stiffer at root, looser at tip), which is a better tuning model than one value per zone; (2) the live-editor UX (adjust while the scene runs). No solver, no surface deformation, no contact model beyond Dynamic Bones' own colliders.

### 6. DAZ dForce cloth (Rank 6 — free engine, wrong problem)

**What it is.** dForce is the physics engine included with Daz Studio since 4.10.0.x (Oct 2017): "the first thing we are introducing with this new engine is the simulation of cloth" — objects designated cloth simulate physical collision and interaction with other objects in the scene, including a posed or animated figure. It uses OpenCL 1.2. Later uses cover hair as well as cloth. It is free (bundled; Daz Studio itself is freeware) and "the easiest" of the Daz cloth options (vs OptiTex Dynamic Cloth, paid plugin, and VWD).

**Licence / pullability: NOT PULLABLE.** Proprietary, no source. Free to *run* inside Daz Studio; nothing to wire into Blender or three.js. Note the licence trap: using Daz content in an interactive game needs a separate Daz Interactive Licence — dForce being free does not make its output game-usable.

**What it contributes.** The collision-with-body model on our exact figure bases (Genesis 8 Female, Genesis 8.1, Genesis 9 — Scarlett is G9, Kiriko is G8): a garment/hair mesh sims against the posed figure, with per-surface simulation attributes saved on the surface, and a memorized-pose workflow (pose at frame 30, sim over the timeline range). **But: cloth/hair only. No flesh soft-body, no jiggle, no skin deformation under contact.** For defects 1–3 it contributes a reference collision workflow and nothing else. Our cloth path is already covered by Blender Cloth / XPBD Cloth Dynamics — dForce adds no capability there.

---

## Key questions — answered

**(a) Actually pullable vs methods-only?**

| Pullable (code + licence) | Methods-only (spec/docs, no code) |
|---|---|
| FSMP core — GPL-3.0, public repo, plus the BodySlide decoupled port (GPL-3.0) | VaM core — proprietary; Naturalis docs are the pullable *spec* |
| CBP original — MIT (repo LICENSE to be confirmed by build lane before pulling) | CBPC — no public source located |
| — | PhysBones — spec public, solver proprietary (VRChat SDK) |
| — | Koikatsu/HS2 + Dynamic Bones — proprietary/paid; community editors public but dependent on the paid asset |
| — | dForce — proprietary, no source (free to run in Daz Studio only) |
| (Already in PP: KawaiiPhysics MIT, VRM SpringBone MIT) | (Already studied: Softbody PRO docs, SquishyFX behaviour — paid, docs-only) |

Only **one** adult-physics solver in this survey is both open-source and production-proven: **FSMP**. Everything else is a spec to learn from or a dead end for pulling.

**(b) What does each contribute that the free stack (SquishyFX survey + PP jiggle) lacks?**
- FSMP: a declarative authoring format + per-frame solver loop + proven decoupling — the *system* around the solver, which the free stack does not have.
- CBPC: hand/body-part ↔ flesh-zone collision as a shipped feature + sphere-fitting authoring.
- VaM/Naturalis: volume preservation under grab/contact, written down as implementable rules (pressure + local distortion + depth) — the free stack's biggest missing behaviour for defect 1.
- PhysBones: a complete tuning spec + SquishyBones stretch/squish — incremental over PP's existing spring bones.
- Koikatsu: distribution curves along a chain + live-editor UX — incremental.
- dForce: collision-with-Genesis-body workflow for cloth/hair — out of scope for defects 1–3.

**(c) HDT-SMP port plan — concrete, or the concrete reason it can't port.**

It **can** port — with a clean-room reimplementation, not a verbatim port. The verbatim port is blocked on three concrete points; each has a concrete answer:

| Blocker to a verbatim port | Answer |
|---|---|
| SKSE / Skyrim coupling (game hooks, `NiNode` tree, actor/weather queries) | **Already solved by the BodySlide port (Aug 2026).** Study `ousnius/BodySlide-and-Outfit-Studio/src/physics/hdt/` — it documents every replacement. Our equivalent glue: read/write our GLB skeleton instead of `NiNode`; wind becomes a scene control. |
| Patched Bullet (non-Hookean springs need FSMP's Bullet patches; stock Bullet lacks the `BT_THREADSAFE` scheduler for the multithreaded classes) | **Drop non-Hookean params** (exactly what the BodySlide preview does — it parses them, warns, and uses ordinary springs) **and use single-threaded Bullet**. In the web runtime that means Ammo.js (stock Bullet 3.x in WASM — the same lineage, soft-body included) or Jolt. No patched Bullet in the browser. |
| GPL-3.0 copyleft on any adapted FSMP code | **Decide first.** Option A: accept GPL-3.0 for the physics module and port the BodySlide core directly (fastest, honest). Option B: clean-room reimplement the solver semantics in original code, reusing only the XML *format* (data) and the documented loop contract (slowest, no copyleft). Do not port code and keep it closed — that violates the licence. |

**Concrete port plan (Option B assumed; Option A skips steps 3–4):**
1. **Authoring:** adopt FSMP's physics-XML format (XSD/Schematron-validated) as our per-model/per-zone physics declaration — bone chains/grids, collision shapes, constraints, wind. Write one XML per model (Adri first), validated by FSMP's own validator rules.
2. **Authoring tooling:** build the `smpify` equivalent for our pipeline — generate cloth/flesh bone grids over a zone from the dense mesh (zone masks already exist in the SquishyFX lane's preset schema), fit collision spheres/capsules per zone (CBPC's sphere-fitting method), emit the XML.
3. **Solver (web):** implement the FSMP loop contract on Ammo.js (`btSoftRigidDynamicsWorld`, soft-body path): read animated pose → step Bullet → write simulated bones back → skin follows. Flesh zones get a soft-body patch/volume; hair/cloth get rope/cloth. Run in a worker (Ammo is CPU-heavy; the three-mmd Ammo package is the prior art for the three.js + Ammo wiring pattern).
4. **Solver (offline/authoring):** the same XML drives Blender 5.2 XPBD (GN Simulation Zones + XPBD Solver node) for bake/verification — one format, two solvers, same behaviour target.
5. **Flesh rules:** layer Naturalis's three rules on top of the solver (mesh pressure for volume, local distortion + depth for adaptive stiffness) — this is what turns "bone bounce" into defect 1's cheek tent.
6. **Contact:** CBPC-style collision spheres per zone + finger/hand colliders, with friction/sliding response — this is the shared substrate for defects 2 (tongue sliding over teeth/lips: same collider-plus-friction model, different geometry) and 3 (full-body self-collision).
7. **Proof:** per-model, per-defect video vs source (Adri first), fresh proof videos only — never a re-render of an existing film.

**What FSMP does NOT solve, even ported:** the dense surface is never simulated directly — FSMP sims bone chains/grids and the mesh follows by skinning, so deformation resolution equals grid density (a cheek tent needs a dense local grid — budget it). It has no tongue/oral content, no face-expression coupling, and no answer to mocap jitter (defect 4, R4's lane). Performance on dense meshes in WASM is unproven — the build lane must benchmark a single zone before committing to full-body.

---

## #1 recommendation

**Port FSMP's system — via the BodySlide decoupled core as reference, clean-room reimplemented on Ammo.js (web) + Blender 5.2 XPBD (offline), authored in FSMP's XML format — and spec the flesh behaviour from Naturalis's mesh-pressure / local-distortion / depth rules, with CBPC's sphere-fitting for contact.**

Reasoning: FSMP is the *only* candidate that is open-source, actively maintained, production-proven on adult bodies at scale, and already proven portable out of its host game (BodySlide, Aug 2026). Every other system is methods-only, and the methods that matter most (Naturalis volume preservation, CBPC contact spheres) are *complements* to FSMP, not alternatives — they plug into its loop as flesh rules and colliders. The free stack already covers bone springs (PP) and the XPBD build surface (Blender 5.2); what it lacks is exactly what FSMP supplies — the authoring format, the per-frame loop contract, and a decade of tuned adult-physics behaviour — plus what Naturalis supplies, the volume rule. No purchase, no crack, no licence violation is needed for any of this; the one licence decision (GPL-3.0 on adapted code vs clean-room) must be made before the build lane starts.

**Order of work for the build lane:** (1) licence decision (Option A vs B above); (2) one XML + one zone on Adri (cheek — defect 1 is the hardest, prove it first); (3) Ammo.js single-zone benchmark before any full-body commitment; (4) Naturalis rules layered on the cheek; (5) CBPC spheres for arm/body contact (defect 3); (6) tongue sliding as a collider-plus-friction special case of the same contact substrate (defect 2, with R2's findings).

---

## Living-log findings (fold-in form: what + source + licence + status + gap)

- **FSMP core is GPL-3.0 and actively maintained** — what: skinned-mesh physics, XML-driven, Bullet-based; source: https://github.com/DaymareOn/hdtSMP64 (984 commits, v4.2.0, Aug 2026); licence: GPL-3.0; status: FETCH-VERIFIED, pullable; gap: needs licence decision (GPL vs clean-room) + runtime retarget + no tongue content.
- **BodySlide port proves FSMP decouples from Skyrim** — what: `hdtSkinnedMesh` core ported as-is, game deps replaced, single-threaded Bullet; source: https://github.com/ousnius/bodyslide-and-outfit-studio/blob/HEAD/src/physics/hdt/README.md; licence: GPL-3.0; status: FETCH-VERIFIED, reference implementation; gap: still C++/NIF-side; GLB bridge not built.
- **CBP original is MIT; CBPC source not located** — what: spring bounce + per-zone collision spheres, hands/body parts collide with flesh; source: CBPC README via https://github.com/rucadi/newsky (README for Nexus mod 21224) + https://www.gamespecifications.com/smp-vs-cbpc/; licence: CBP MIT (per CBPC README), CBPC unknown; status: CBP FETCH-VERIFIED via secondary source (repo LICENSE to confirm), CBPC NOT-RANKABLE as code; gap: no surface deformation.
- **Naturalis docs give the volume-preservation rules** — what: soft-physics mesh + mesh pressure + local distortion + depth physics + mass from volume; source: https://everlastervr.github.io/docs/naturalis/v1_3/; licence: docs public, plugin licence unstated; status: FETCH-VERIFIED as spec, methods-only; gap: entire implementation must be clean-room built; VaM's own solver internals unverified.
- **VaM core is proprietary, paid, methods-only** — what: Unity adult sandbox, soft-body + joint sim + skin-accurate collisions, Genesis 2 base; source: https://vrporngames.io/games/virt-a-mate/ + https://www.patreon.com/meshedvr (via community pages); licence: proprietary; status: FETCH-VERIFIED as methods-only (free version view-only, Creator Key $8 one-time Patreon); gap: no code, no solver internals published.
- **PhysBones spec is public, solver is not** — what: VRChat secondary-motion bones, Pull/Spring/Momentum/Stiffness, Angle/Hinge/Polar limits, colliders, grab/pose; SquishyBones stretch/squish (1.1, May 2023); source: https://creators.vrchat.com/common-components/physbones/ + https://wiki.vrchat.com (PhysBones); licence: spec public, SDK proprietary; status: FETCH-VERIFIED as spec; gap: PP already has this family (KawaiiPhysics/VRM SpringBone MIT) — marginal value only.
- **Koikatsu/HS2 breast physics is paid Dynamic Bones + open editors** — what: Dynamic Bones on Bust01/02/03, BepInEx editors (BreastPhysicsController, DynamicBoneDistributionEditor, TitiYureEditor); source: https://github.com/orgs/IllusionMods/repositories + https://github.com/Njaecha/DynamicBoneDistributionEditor; licence: game/asset proprietary; editors public (BepisPlugins LGPL-3.0; per-plugin licences unverified); status: FETCH-VERIFIED as methods-only; gap: editors useless without the paid asset; no new solver.
- **dForce is free to run, proprietary, cloth/hair only** — what: cloth/hair sim bundled with Daz Studio since 4.10 (Oct 2017), OpenCL 1.2, collision vs posed figure; source: Daz forums "dForce - Start Here" + https://en.wikipedia.org/wiki/Daz_Studio; licence: proprietary freeware; status: FETCH-VERIFIED as methods-only; gap: no flesh, no source, no runtime path; game use needs separate Interactive Licence.
- **Ammo.js is the web carrier for a Bullet-based port** — what: Bullet in WASM, only web option with soft-body/cloth; source: https://deepwiki.com/kripken/ammo.js/4.3-soft-body-simulations + https://www.mysimulator.uk/content/references/physics-engines-comparison.html; licence: Bullet zlib (Ammo.js itself: see repo — not re-verified this lane); status: FETCH-VERIFIED as a carrier option; gap: stock Bullet drops FSMP's non-Hookean springs; WASM perf on dense meshes unproven.
- **Obi Softbody (adjacent find)** — what: Unity XPBD oriented-particle volumetric softbody, self-collision; source: https://assetstore.unity.com/packages/tools/physics/obi-softbody-130029 + https://obi.virtualmethodstudio.com/manual/7.0/convergence.html; licence: proprietary, $55; status: FETCH-VERIFIED as methods-only; gap: paid, Unity-only; useful as solver-family confirmation (XPBD + shape-matching) only.

## Unverified / not-ranked log
- Whether FSMP's deformable part is literally Bullet `btSoftBody` vs a custom constraint network — **UNVERIFIED** (no page read named `btSoftBody` in connection with `hdtSkinnedMesh`; targeted search returned only generic Bullet soft-body docs). Build lane to confirm from `src/hdtSkinnedMesh` before asserting.
- CBPC's own source repository — **NOT LOCATED** (Nexus distribution only). Only the CBP original (MIT, via CBPC README + community sources) is claimed pullable, pending a direct LICENSE check on `github.com/cbpphysics/CBPSSE`.
- VaM's internal soft-body solver (which engine) — **UNVERIFIED**; do not claim Obi or any other engine.
- Dynamic Bones (original Unity asset) price — **UNVERIFIED** (the $30 figure found is DOTS Dynamic Bone, a different product).
- Per-plugin licences in the IllusionMods org (BreastPhysicsController, DynamicBoneDistributionEditor, etc.) — **NOT INDIVIDUALLY VERIFIED** (only BepisPlugins LGPL-3.0 seen in the org listing).
- Ammo.js repo licence — **NOT RE-VERIFIED this lane** (Bullet itself is zlib; the Ammo.js wrapper licence needs a check at build time).

## Sources (all visited 2026-11-16; public pages only, no logins)
- https://github.com/DaymareOn/hdtSMP64
- https://www.nexusmods.com/skyrimspecialedition/mods/57339 (FSMP)
- https://www.nexusmods.com/skyrimspecialedition/mods/30872 (HDT-SMP original; MIT release note)
- https://github.com/ousnius/bodyslide-and-outfit-studio/blob/HEAD/src/physics/hdt/README.md
- https://github.com/Balebandro/NV-SMP-Physics
- https://github.com/rucadi/newsky/blob/HEAD/mod/skyrimspecialedition/categories/51%20-%20Animation/21224%20-%20CBPC%20-%20Physics%20with%20Collisions%20for%20SSE%20and%20VR/README.md
- https://www.gamespecifications.com/smp-vs-cbpc/
- https://everlastervr.github.io/docs/naturalis/v1_3/
- https://vrporngames.io/games/virt-a-mate/
- https://creators.vrchat.com/common-components/physbones/
- https://wiki.vrchat.com/index.php?title=PhysBones
- https://github.com/orgs/IllusionMods/repositories
- https://github.com/Njaecha/DynamicBoneDistributionEditor
- https://github.com/Frostation/KK-Plugins-Compendium/blob/master/Plugins%20Compendium.md
- https://www.daz3d.com/forums/discussion/comment/2904906/ (dForce — Start Here)
- https://en.wikipedia.org/wiki/Daz_Studio
- https://assetstore.unity.com/packages/tools/physics/obi-softbody-130029
- https://obi.virtualmethodstudio.com/manual/7.0/convergence.html
- https://deepwiki.com/kripken/ammo.js/4.3-soft-body-simulations
- https://www.mysimulator.uk/content/references/physics-engines-comparison.html
- https://en.wikipedia.org/wiki/Bullet_(software)
- SquishyFX lane survey (read, not re-derived): ~/workspace/_squishyfx-native-20261116/survey/FREE-TOOLS.md
- Program checkpoint: ~/workspace/_ceiling-100-20261116/CHECKPOINT.md
