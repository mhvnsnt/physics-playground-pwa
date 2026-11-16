# SquishyFX — Behavior Spec (clean-room reference)

**Project:** SQUISHYFX-NATIVE (Build-A-Bitch line)
**Date:** 2026-11-16
**Status:** Research only. Written from PUBLIC sources only. No download, purchase, or
cracking of the paid add-on. This spec states what the system must DO (observable
behavior); it says nothing about how the paid code implements it, and it must not be
used to reproduce the paid add-on's code — only to match its observable behavior with
our own original implementation / free-stack composition.

## Sources (primary first)

- **[S1] Superhive product page (official, vendor)** — SquishyFX – Real-Time Soft Body
  Made Simple, v3.49 (current listing, crawled 2026-11-16):
  https://superhivemarket.com/products/squishyfx?num=9&src=popular
- **[S2] YouTube video 1 (official, Auron3D)** — "SquishyFX Big Update: New Fat Jiggle in
  Real Time – No Bake Needed | Blender Add-on": https://youtu.be/uXpUckdw0Xo
  Description (as fetched 2026-11-16, truncated by YouTube): "SquishyFX just got a BIG
  update! 🎉 This is a quick test — a short preview of what you can do specifically
  with the brand-new Fat Jiggle. A full, in-depth vid…" (remainder not retrievable).
  Keywords include: fat jiggle, jiggle physics, soft body, Geometry Nodes, Superhive,
  Auron3D, flesh simulation, slap wave, no bake.
- **[S3] YouTube video 2 (official, Auron3D)** — "Tutorial: Jiggle efect in 1click no
  proxy needed! Tutorial": https://youtu.be/VfhFlsRk6kk
  Description (full, as fetched): "In this video I'm explaining the Ripple effect in my
  SquishyFX addon for Blender! This is one of the easiest and most satisfying effects
  included: just 1 click and you're done. No complicated setup, no proxies needed —
  pure real-time soft body magic powered by Geometry Nodes. Watch how simple it is to
  add beautiful ripple deformations to any mesh. Perfect for stylized animation,
  character work, secondary motion, and those super satisfying soft effects."
- **[S4] gfxplugin.com mirror page (THIRD-PARTY mirror, NOT the vendor)** — republishes
  the Superhive v3.49.0 copy; used only as corroboration, never as sole source:
  https://gfxplugin.com/product/43356/squishyfx
  (It also offers a download — NOT used, NOT downloaded. Research only.)
- **[S5] zonegfx.com v3.28.4 changelog mirror (THIRD-PARTY)** — reproduces the vendor's
  3.28.4 release notes; used only for version-history detail:
  https://zonegfx.com/squishyfx-version-3-28-4-real-time-soft-body-made-simple/
- **[S6] Superhive bundle page (official)** — SpringFX + SquishyFX + GanzoFX bundle:
  https://superhivemarket.com/bundles/springfx--squishyfx--ganzofx

No official standalone documentation site for SquishyFX / Auron3D was found via search
(2026-11-16). **UNVERIFIED:** whether any docs.auron3d / help site exists.

---

## 0. Product identity (verified)

- **Name:** SquishyFX. **Vendor:** auron3d. **Store:** Superhive (formerly Blender
  Market). **Price:** $15.00 USD; a free limited version exists ("try it risk-free").
  [S1]
- **Tagline:** "Live soft-body deformation for Blender — turn any mesh into soft,
  reactive flesh in seconds. Add the modifier, move a collider and watch the surface
  squish, bulge, jiggle and ripple in real time. No simulations to bake, no complicated
  setups, no waiting." [S1]
- **Compatibility (current listing):** Blender 4.2 LTS to 5.3, Windows, macOS, Linux.
  Free lifetime updates. [S1]
- **Current version at research time:** 3.49 — "the biggest update yet". [S1]
- **Underlying tech (vendor-stated):** Powered by Geometry Nodes; fully stackable with
  the rest of the user's modifiers. [S1, S3, S4]

---

## 1. Fat Jiggle (rebuilt in v3.49)

Vendor summary: "One impact, a mass that keeps moving. The wobble is thrown along the
direction of the hit and settles naturally. No noise, no simulation cache." [S1]

Required observable behavior for our build:

| # | Behavior | Source |
|---|----------|--------|
| 1.1 | **Force-reactive amplitude.** The response scales with how hard the zone is hit: "a soft touch gives a soft wobble, a slap a big one." A gentle contact must NOT produce a slap-sized wobble, and a hard slap must NOT produce a timid one. | [S1] |
| 1.2 | **Directional throw.** The wobble is thrown ALONG THE DIRECTION OF THE HIT — the mass keeps moving in the impact direction after contact, not in a fixed axis or random direction. | [S1] |
| 1.3 | **Contact-area-weighted motion.** "The contact area moves most while the rest of the zone follows softly." Displacement peaks at/near the contact point and falls off across the masked zone; the far edge of the zone moves least. | [S1] |
| 1.4 | **Natural settle.** After the hit the mass oscillates and settles "naturally like real flesh" — decaying oscillation (overshoot then diminishing returns to rest), NOT a single damped slide and NOT perpetual motion. | [S1] |
| 1.5 | **Noise-free.** The settle contains no high-frequency jitter / noise — the surface returns to rest cleanly, with no visible shimmer on a static frame. | [S1] |
| 1.6 | **No simulation cache.** The effect is live; there is no bake step and no cache file to manage before it plays. | [S1] |
| 1.7 | **Mask-driven zones, bone-weight / DAZ-group compatible.** Works "out of the box on masks made from bone weights and DAZ groups" — i.e. the effect zone is defined by a vertex-group mask, and masks derived from armature bone weights or DAZ morph/group names must work without manual re-painting or conversion. | [S1] |
| 1.8 | **Secondary motion.** It is the post-impact continuation of motion ("a mass that keeps moving" after one impact) — the jiggle persists after the collider has stopped / left, then decays. | [S1, S4] |

**Acceptance probe (our build):** slap a masked glute zone with a hand collider at two
force levels; the hard slap's peak displacement must be visibly larger than the soft
touch's; the throw direction must match the slap direction; the zone must settle to
rest with visible decaying overshoot and zero residual jitter.

**UNVERIFIED:** numeric parameters for Fat Jiggle (slider names, ranges, defaults).
No public material lists them. Do NOT invent stiffness/damping numbers for Fat Jiggle
from this spec — they must be tuned by eye against the probe above.

---

## 2. Ripple

Vendor summary: "Waves radiate from the exact point where the hit lands and ring out
on their own, even after the collider has left." [S1]

Required observable behavior:

| # | Behavior | Source |
|---|----------|--------|
| 2.1 | **Point-origin waves.** Waves radiate outward from the EXACT point where the hit lands — not from the zone center, not from the mesh origin. | [S1] |
| 2.2 | **Self-ringing.** The waves "ring out on their own, even after the collider has left" — the wave train continues and decays after contact ends; it does not stop the instant the collider leaves. | [S1, S4] |
| 2.3 | **One-click setup, no proxy.** "Just 1 click and you're done. No complicated setup, no proxies needed." Applying Ripple to a mesh must be a single action; no proxy mesh / cage / duplicate mesh is required. | [S3] |
| 2.4 | **Real-time, Geometry Nodes.** Visible live in the viewport while animating; no bake. | [S3, S1] |
| 2.5 | **Surface interaction.** The wave travels ACROSS the surface of the mesh (a surface deformation, not a whole-mesh translation). | [S1, S3] |

**UNVERIFIED:** propagation speed (m/s or frames), wave count / frequency, decay time,
amplitude falloff with distance, and all Ripple slider names/ranges. The vendor
publishes no numbers for Ripple. Our build must expose speed/decay/amplitude as tunable
controls and tune them by eye against reference clips.

---

## 3. Slap Wave (NEW in v3.49)

Vendor summary: "The classic slap ripple, done for you. Slap Wave finds every moment
your collider hits the zone and sends a wave across the skin from that point." [S1]

Required observable behavior:

| # | Behavior | Source |
|---|----------|--------|
| 3.1 | **Auto-fired per slap.** On EVERY slap (every hit moment), a wave is fired automatically. The user does not keyframe the wave by hand. | [S1] |
| 3.2 | **Automatic hit detection from the collider's animation.** "Hits are detected from the collider's animation and found again when you change it, NLA strips included. Recalculate Hits does it on demand." Changing the animation re-detects hits (including NLA-strip animation); a manual "Recalculate Hits" operator re-times hits on demand. | [S1] |
| 3.3 | **Two trigger/collider types.** (a) **Plane:** "a plane that sweeps through the flesh in the same direction as the hit." (b) **Sphere:** "a sphere that expands from the impact." Both are plain viewport objects the user "can click and adjust." | [S1] |
| 3.4 | **Speed control.** "One Speed slider sets how fast it runs" — Speed is in m/s ("Speed (how fast the wave runs, in m/s)"). | [S1] |
| 3.5 | **Amplitude / width / duration controls.** Named controls: Amplitude, width, duration. (Ranges UNVERIFIED — see §7.) | [S1] |
| 3.6 | **Manual mode.** A Manual mode exists "if you want to animate the trigger yourself" — the user can drive the trigger object by hand instead of auto-detection. | [S1] |
| 3.7 | **Stacks with other effects.** "Stacks with Fat Jiggle and the other effects" — Slap Wave and Fat Jiggle can run on the same zone at once. | [S1] |
| 3.8 | **No collider penetration.** Slap Wave "never pushes the skin into the collider." | [S1] |
| 3.9 | **Renders without baking; bakes to Shape Keys exactly.** (See §6.) | [S1] |

**Acceptance probe (our build):** animate a hand collider slapping a zone 3 times at
different times; a wave must fire at each hit, traveling in the hit direction (plane)
or expanding from the impact point (sphere); changing the slap timing and pressing
recalculate must re-time the waves to the new hits, including hits inside NLA strips.

---

## 4. The other effects + the shared collision core

### 4.1 The six effects (vendor list, "Six effects, one collision core") [S1]

| # | Effect | Vendor behavior |
|---|--------|-----------------|
| 01 | **Squish** | "Pure compression. The surface flattens exactly where the collider presses and a volume ring flows around it. Live in the viewport, no playback needed." [S1] |
| 02 | **Squish & Inflate** | "Pressure has to go somewhere: the volume the contact pushes in inflates the rest of the mesh, so it reads full instead of deflated." [S1] |
| 03 | **Squish Organic** | "Skin tension. The displaced volume travels across the surface as a raised rim that follows the collider, with soft creases in the compressed band." [S1] |
| 04 | **Fat Jiggle** | See §1. [S1] |
| 05 | **Ripple** | See §2. [S1] |
| 06 | **Penetration** | "The opening dilates and grips around the inserted collider, without clipping through it." [S1] |

(S4's table corroborates all six with the same wording.)

### 4.2 Shared collision core [S1, S4]

- **One modifier + one collider.** Workflow: "Add the modifier, move a collider" —
  one modifier on the mesh, a collider object driving deformation. "One modifier, a
  collider, done." [S1]
- **Collider types supported:** animated, parented, and rigged colliders — "Reliable
  contact that follows animated, parented and rigged colliders." [S1, S4]
- **Region masking:** "Paint a vertex group to limit the effect to a region" / "On a
  character, a mask keeps the rest of the body firm." [S1, S4]
- **Contact quality:** contact follows the collider surface; no clipping through the
  collider (stated for Penetration; Slap Wave "never pushes the skin into the
  collider"). [S1]
- **Effect demos are WYSIWYG:** "The six effect demos were captured straight from the
  Blender viewport (Solid shading, nothing rendered): exactly what you see while you
  animate." [S1] — our proofs must meet the same bar (viewport = render).

### 4.3 Soft Bodies — mutual collision (since v3.28) [S1, S4]

- **Behavior:** "Meshes with effects now squish each other. Breast against breast,
  glute against glute, two characters hugging: both give way, meet on one smooth, flat
  contact face and keep their volume. Live in the viewport, no simulation, no bake."
  "Even pressed deep into each other the contact stays flat and clean, with no
  jumping vertices and no clipping." [S1]
- **Setup (4 steps, vendor):** 1) Give each mesh an effect (Apply Effect > Squish;
  any SquishyFX effect works; a mask keeps the rest of the body firm). 2) Select both,
  Soft Bodies > Add Selected — each mesh gets a Mutual Contact modifier. 3) Move them
  together — both give way and keep volume, live. 4) Tune (optional). [S1, S4]
- **Mutual Contact modifier controls (named):** Yield ("sets which body is firmer"),
  Volume Preservation, Bulge Spread, Cushion ("shape the contact"). Ranges/defaults
  UNVERIFIED. [S1, S4]
- **Analogy (vendor):** contact behaves "like two balloons pressed together." [S1]

---

## 5. Presets

- **Count:** **14 ready-made presets** in v3.49. [S1] (v3.25 and v3.28 listings said
  **12** — the count grew by 2 in the 3.49 update; which 2 were added is UNVERIFIED.)
- **Named in public material (7 of 14):** Soft Flesh, Memory Foam, Glute Jiggle,
  Heavy Fat, Squishy Jelly, Water Surface, Bouncy Rubber. [S1]
- **Remaining 7 preset names: UNVERIFIED.** No public source lists them. Do not guess
  them; our preset set must be built from the 7 verified names plus our own
  clearly-labelled additions.
- **Preset character (BEHAVIOR, as the names imply — vendor publishes no parameter
  values, so the character below is an interpretation of the NAME, not a verified
  vendor claim):**

| Preset (verified name) | Intended behavior character |
|---|---|
| Soft Flesh | Default soft human flesh: moderate throw, moderate settle, the baseline everything else deviates from. |
| Memory Foam | Slow to respond, slow to return — heavily damped, almost no overshoot; holds the dent briefly then creeps back. |
| Glute Jiggle | Heavy, slow, deep throw — large soft mass, long settle, pronounced overshoot. The project's reference preset for glute zones. |
| Heavy Fat | Heavier/slower than Glute Jiggle: deepest throw, longest settle, most mass feel. |
| Squishy Jelly | Light, very bouncy, fast wobble with many visible oscillations — low damping, high springiness. |
| Water Surface | Ripple-dominant: waves travel far and ring longest; jiggle secondary. |
| Bouncy Rubber | Snappy and elastic: fast return, strong overshoot, short settle — rubber, not flesh. |

- **What a preset IS (behaviorally):** a one-click bundle of the effect's tuning that
  produces the named feel on a masked zone. **UNVERIFIED:** whether presets in the
  paid tool are per-effect or global, and what parameters each preset actually sets
  (stiffness / damping / mass values are NOT published). Our presets must therefore be
  defined by OBSERVED behavior (throw depth, settle time, overshoot count) and tuned
  by eye — never by copying numbers that do not exist in public.

---

## 6. Real-time / no-bake / no-proxy / non-destructive + export paths

| Property | Vendor statement |
|---|---|
| Real-time / live viewport | "See the result instantly as you work. No baking required, not even to render." "Live in the viewport, no playback needed." [S1] |
| No bake | "No simulations to bake" — repeated across all effects; "renders without baking". [S1, S3] |
| No proxy | Ripple: "no proxies needed" [S3]. (No proxy mesh/cage is part of the workflow anywhere in the public material.) |
| Non-destructive | "Clean and non-destructive. Powered by Geometry Nodes and fully stackable with the rest of your modifiers. Disable it and the mesh is exactly as it was." [S1, S4] |
| Faster playback / exact bakes (3.49) | "Plus: renders without baking, faster playback, exact bakes and full support for Blender 5.3." [S1] |
| Bake to Shape Keys | "bake to Shape Keys" — Slap Wave "bakes to Shape Keys exactly." [S1] |
| Export | "export to Alembic, OBJ sequence and PC2 for Unreal Engine, Unity, Godot and DAZ Studio." [S1] |
| Stackable | Effects stack with each other (Slap Wave + Fat Jiggle explicitly) and with the user's other modifiers. [S1] |

**Consequences for our build (requirements, not vendor claims):**
- The mesh/rig/topology must be byte-identical before/after applying the effect
  (disable = exactly as it was). Any bake/export must be an explicit, separate step.
- The effect must evaluate live in the viewport at interactive rates — no pre-bake
  before the animator can see it.
- Export must be able to produce per-frame deformed geometry (shape keys / Alembic /
  OBJ sequence / PC2-equivalent) for Unreal / Unity / Godot / DAZ-style runtimes.

---

## 7. Numeric parameters visible in public material

Only these parameter names/units are published anywhere public. **No slider ranges,
no defaults, and no per-effect parameter lists were found.**

| Parameter | Where | Unit / note | Source |
|---|---|---|---|
| Speed (Slap Wave) | Slap Wave | **m/s** — "how fast the wave runs, in m/s"; "One Speed slider sets how fast it runs" | [S1] |
| Amplitude (Slap Wave) | Slap Wave | Named only; range UNVERIFIED | [S1] |
| Width (Slap Wave) | Slap Wave | Named only; range UNVERIFIED | [S1] |
| Duration (Slap Wave) | Slap Wave | Named only; range UNVERIFIED | [S1] |
| Yield | Mutual Contact (Soft Bodies) | "sets which body is firmer"; range UNVERIFIED | [S1, S4] |
| Volume Preservation | Mutual Contact (Soft Bodies) | Named only; range UNVERIFIED | [S1, S4] |
| Bulge Spread | Mutual Contact (Soft Bodies) | "Adjusts how the deformation spreads around the contact"; range UNVERIFIED | [S1, S4] |
| Cushion | Mutual Contact (Soft Bodies) | "Shapes the contact between the surfaces"; range UNVERIFIED | [S1, S4] |

**UNVERIFIED (do not guess):** Fat Jiggle / Ripple / Squish / Squish & Inflate /
Squish Organic / Penetration slider names and ranges; any stiffness / damping / mass
numbers; Slap Wave Speed/Amplitude/width/duration numeric ranges and defaults;
Mutual Contact numeric ranges; the 7 unnamed presets; the full v3.49 changelog
beyond the Fat Jiggle / Slap Wave / faster-playback / exact-bakes / Blender 5.3 items
on the product page.

---

## 8. Version history (as publicly traceable)

| Version | Public note | Source |
|---|---|---|
| v3.25 | Listing with 12 presets; "Squish – Classic soft compression and bounce", "Fat Jiggle – Lively secondary motion for soft tissue" (older Fat Jiggle, pre-rebuild). | Search-indexed copy of the v3.25 listing (heroturko.cz mirror of Superhive copy) |
| v3.28 | **Soft Bodies** added: mutual mesh-vs-mesh collision ("the most requested feature"). 12 presets. | [S1] ("SINCE 3.28"), search-indexed v3.28 listing |
| v3.28.4 | Bug-fix release: full QA pass (every operator driven headless on Blender 5.2 and 4.2, 29 cases, plus independent code review); fixes to Soft Bodies rest-copy sync, duplicated-body collections, linked-data loss, collider-collection dependency cycles, stale-operator state reuse, accented bone-name mask merges. (Detail only — confirms the tool keeps private "rest copies" of meshes internally; that is an implementation detail, recorded here only because the vendor published it.) | [S5] |
| v3.49 (current) | **Biggest update yet:** Fat Jiggle rebuilt (force-reactive, contact-weighted, noise-free, bone-weight/DAZ-group masks); **Slap Wave new** (auto per-slap ripple, plane/sphere triggers, Speed in m/s, Recalculate Hits incl. NLA); renders without baking; faster playback; exact bakes; Blender 5.3 support; **14 presets** (up from 12). | [S1] |

**UNVERIFIED:** versions between 3.28.4 and 3.49, and any changelog beyond the items
above. The Superhive page carries no dated changelog section.

---

## 9. What this spec deliberately does NOT contain

- No internal node-tree / code structure of the paid add-on (never inspected).
- No parameter values copied from the paid tool (none are public).
- No download, install, or use of the paid add-on or of any mirror's copy (the
  gfxplugin/zonegfx/heroturko pages were read as TEXT only; nothing was downloaded).
- No YouTube transcripts: neither video's transcript was retrievable through the
  available text-fetch tools (only descriptions + metadata). **UNVERIFIED:** full
  spoken content of both videos. Video 1's description is truncated mid-sentence in
  the fetch ("A full, in-depth vid…") — the remainder is UNVERIFIED.
- No claim about the free limited version's limits (the vendor says only that a free
  limited version exists; which effects/presets it includes is UNVERIFIED).

---

## 10. Acceptance checklist for our native build (derived from this spec)

1. [ ] One modifier + collider turns any mesh soft; vertex-group mask limits the zone;
    masks from bone weights and DAZ groups work unconverted.
2. [ ] All six effects present with the §4.1 behaviors; Squish & Inflate conserves
    visible volume; Squish Organic shows a travelling raised rim + creases;
    Penetration dilates/grips without clipping.
3. [ ] Fat Jiggle passes the §1 probe (force scaling, directional throw,
    contact-weighted falloff, decaying natural settle, zero noise).
4. [ ] Ripple radiates from the exact hit point, rings after the collider leaves,
    one click, no proxy.
5. [ ] Slap Wave auto-fires per slap with plane + sphere triggers, Speed in m/s,
    Amplitude/width/duration, Manual mode, Recalculate Hits incl. NLA.
6. [ ] Soft Bodies: two effected meshes meet on one flat contact face, keep volume,
    Yield/Volume Preservation/Bulge Spread/Cushion tune the contact.
7. [ ] 7 verified presets behave per §5; remaining presets are ours, labelled as ours.
8. [ ] Live viewport, no bake to render, non-destructive (disable = original mesh),
    bake to shape keys, export Alembic / OBJ sequence / PC2-equivalent.
9. [ ] Proof per model: video (slap → jiggle + ripple, real-time, no bake) + peak
    stills; own-eyes gate vs this spec.
