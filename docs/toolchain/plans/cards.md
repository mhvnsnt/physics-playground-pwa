# Build 3 — Character, outfit, and scene cards (PNGs with settings embedded)

Staged plan + format spec. No card was generated in this job (cards need
the Studio v1 scene state + the slimmed phone files first).

## Format (own code, no new dependency)

- A card is a PNG the player can save, load, and share. The settings live
  INSIDE the PNG as a `tEXt` chunk named `physique-lab-card` (JSON), plus
  the same JSON is kept as the card's sidecar record in localStorage for
  fast listing. If the chunk is missing, the card is treated as a plain
  picture — never as a broken save.
- Card JSON (versioned, forward-tolerant — unknown fields are ignored on
  load, never an error):

```json
{
  "cardVersion": 1,
  "kind": "character | outfit | scene",
  "model": "adri",
  "outfit": "default",
  "poseClip": "AUTHORED_idle_60",
  "light": "bright",
  "camera": "threeQuarter",
  "world": "town",
  "props": ["toybox:example-id"],
  "created": "2026-11-04T00:00:00.000Z"
}
```

## Rules

- Save: writes the PNG (canvas capture, same path as Studio photo mode)
  + the JSON chunk + a localStorage entry. The existing 3-slot save
  pattern in the staged game (`Save / Load` panel) is the model: cards
  extend it, they do not replace saves.
- Load: reads the chunk, applies model → outfit → pose clip → light →
  camera → world/props in that order, and reports any field it could not
  apply (e.g. a model with no served file yet) instead of silently
  loading a different character. No substitution, per the no-lazy-label
  rule: a missing model is "on the way", never a stand-in.
- Share: a card PNG shared outside the app carries only the picture +
  its own settings. Model files, URLs, and the live link are never
  embedded in a shared card (Jay is the only person with the live link).
- Outfit cards only list outfits the model file actually carries;
  scene cards only list props/environments actually on disk
  (Toybox files, real environments) — never block houses or capsules.

## Order of work

1. Studio v1 ships (lights/camera/photo/clip poses) — cards reuse its
   state object verbatim.
2. Card writer/reader module + tests (chunk round-trip, unknown-field
   tolerance, missing-model report).
3. Card UI: one small glass window over the live scene (dark-glass
   theme, HUD at edges only), never a full-screen card wall.
