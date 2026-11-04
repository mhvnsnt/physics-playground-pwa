# Physics mod patterns — spring chains, limits, collisions (original, pattern-only)

**What this is:** the soft-body / jiggle pattern used by many character
physics mods, described in general terms (Honey Select 2 / Koikatsu
physics-mod pattern-only in the usable-list report). No mod file, mod
code, or character physics data was copied. The pattern is: springs,
damping, limits, collisions, profiles, fallback.

## The core idea, in one paragraph
A soft part of a character is a chain of points. Each point wants to
return to its rest position (where it sits when the character stands
still). A spring pulls it back (stiffness: how hard it pulls), damping
slows it down (so it does not bounce forever), and a limit stops it from
stretching too far. When the character moves, the points lag behind a
little, then settle — that lag-and-settle is the jiggle. That is the whole
pattern. Everything else below is controls on that idea.

## Controls (per character profile — see the profile shape below)
- **Stiffness** (0.0–1.0, default 0.5): how hard the spring pulls back.
  High = stiff, barely moves. Low = loose, swings a lot.
- **Damping** (0.0–1.0, default 0.5): how fast the motion settles.
  High = settles fast, almost no bounce. Low = bounces many times.
- **Limit / max stretch** (a distance, default small): how far a point
  may move from rest. Past the limit, it stops — it never stretches into
  a broken shape, no matter what the animation does.
- **Gravity scale** (default 1.0): how much gravity pulls the points down.
  0.0 = no gravity pull (points stay at rest height); higher = more sag.
- **Collision shapes:** simple capsules / spheres placed on the body
  (torso, limbs) that points may not pass through. Collision is checked
  per point, per frame, in the order: spring -> damping -> limit ->
  collision. A point that would pass through a capsule is pushed back out
  along the shortest path.
- **Exertion scale (lab only):** a lab slider that multiplies the motion
  (for example, after running, the jiggle is bigger for a few seconds,
  then settles). This is the same exertion idea as the PWA lab's exertion
  pattern — a multiplier, not a new physics system.

## Profile shape (one per character, in PL_Physics / PWA lab)
```json
{
  "character": "character_name_here",
  "parts": [
    {"damping": 0.5, "gravity_scale": 1.0, "limit": 0.15, "name": "part_name_here", "stiffness": 0.5}
  ],
  "safe_default": {"damping": 0.6, "gravity_scale": 1.0, "limit": 0.1, "stiffness": 0.6}
}
```
- A part with a missing or out-of-range value falls back to
  `safe_default` for that part — it never crashes, and it never stretches.
- A character with no profile at all uses `safe_default` for every part.
- Profiles are numbers only. They contain no model, no mesh, no animation.

## Order to build it (same as on-top wiring order, Layer 4)
1. Static pose holds (no physics, just the model) — prove the model first.
2. Jiggle / soft-body on idle + walk — one part, one character, then all parts.
3. Cloth on outfits that have cloth — cloth is a spring grid (the same
   spring idea, in two directions), not a separate system to learn.
4. Ragdoll on fall / impact — the whole body as linked capsules, with
   joint limits, following the ragdoll-wrestler *pattern* (fall, impact,
   settle — in our own code).
5. Interaction physics (tap / push response) — last, because it needs
   steps 1–4 stable. A tap adds a small push to the nearest points; the
   springs and limits do the rest.

## How to test it (honest, no fake numbers)
- Same animation, physics on vs physics off, on one character. Record:
  does it move, does it settle, does it stay inside its limit, does it
  pass through the body? Four yes/no answers, not a score.
- On a phone, use the reduced model path if the full model is too heavy
  (body-mesh-only, as in the earlier honest phone path) and say so.
  A phone test that only ran on a desktop browser is not a phone test.

## What is NOT here
No mod code, no mod file, no character physics data, no title-specific
part names or values. The part names above are placeholders on purpose —
Jay names the parts from his own models, in his own profiles.
