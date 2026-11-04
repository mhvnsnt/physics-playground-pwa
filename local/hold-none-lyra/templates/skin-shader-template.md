# Skin shader template — layers + controls (original, pattern-only)

**What this is:** a list of material layers and controls for a real-time
skin shader, in plain words. It is built from the standard skin-shading
pattern (the layer list used by many character creators, including the
Honey Select 2 / Koikatsu pattern in the usable-list report). No title's
shader code, texture, or skin map was copied. Jay's own shader is written
from the controls below, with his own maps.

## Layers, in the order light meets them

1. **Base colour map** — the skin's colour, per area. Control: colour
   tint (a single colour multiplied over the map, so one shader can serve
   many skin tones without a new texture per tone).
2. **Roughness map** — how shiny or matte each area is. Low roughness =
   shiny (nose tip, lips, forehead in strong light); high roughness =
   matte (most skin). Control: roughness scale (0.0–1.0 multiplier).
3. **Subsurface layer** — light passing a little way into skin, so thin
   areas (ears, nose edge, fingers against a bright light) glow slightly.
   Control: subsurface strength (0.0 = off, 1.0 = strong) + subsurface
   colour (usually a warm red-pink tint, chosen by the artist, not copied).
4. **Normal / bump map** — fine surface detail (pores, small wrinkles)
   without extra geometry. Control: normal strength (how deep the detail
   looks). Too high looks cracked; too low looks flat — start at 0.5.
5. **Gloss / wetness control** — a separate, animatable gloss amount, on
   top of roughness. Control: gloss 0.0 (dry) to 1.0 (wet look). This is a
   single number, not a texture, so it can be driven by gameplay (rain,
   exertion, a lab slider) without swapping maps.
6. **Detail / blemish layer (optional)** — a second, tileable fine-detail
   map, blended lightly over the base colour. Control: detail strength
   (0.0 = off). Keep it subtle; this layer is the first to look wrong if
   it is too strong.

## Controls to expose in the lab (one slider each, in PL_Lab / PWA lab)
- Skin tint, roughness scale, subsurface strength, subsurface colour,
  normal strength, gloss / wetness, detail strength.
- Each control has a default (tint = neutral, roughness scale = 1.0,
  subsurface = 0.5, normal = 0.5, gloss = 0.0, detail = 0.0) and a safe
  range. A control outside its range is clamped on load — a bad preset
  can never break the shader.

## How to build on it
- Start with layers 1–3 only (colour, roughness, subsurface). That is a
  believable skin shader already. Add normal, then gloss, then detail,
  one layer at a time, testing on one character each time.
- In Unreal, build this as a material with one parameter per control
  above, in your own material — not by importing another game's material.
- In the PWA lab, the same controls become sliders that change a preview
  description / a simple material, so the preset numbers match between
  lanes even though the rendering code differs.

## What is NOT here
No shader code, no texture file, no skin map, no title-specific value.
If a value here looks like a title's exact number, it is not — the numbers
above are starting defaults chosen for this template, and Jay should tune
them by eye on his own models.
