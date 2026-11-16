# Adult 3D pattern templates — character creator, skin shading, VR touch, physics presets

Plain simple language. Original templates, written fresh for Physique Lab.
NOT copied from Honey Select, Koikatsu, VR Kanojo, VR Paradise, Steam VR titles, Daz,
or any physics mod. NOT game files. Build on top of these in original code.

## 1. Character creator template (the Honey Select / Koikatsu pattern, rebuilt)

Steps, in order:
1. Pick a base body (Jay's own base, or an approved SmutBase/Diffeomorphic model).
2. Shape sliders — each slider is one number, 0 to 100, saved in a preset (text):
   height, body fullness, waist, hips, chest, leg length, arm length, face shape.
   Add a slider by adding one number to the preset + one control in the panel.
3. Presets — a preset is a list of slider numbers + a name. Presets are text and can be
   shared as text. Model files stay local and are never in a preset.
4. Outfit layers — base skin layer, then underwear, then outer clothes, then accessories.
   Each layer can be hidden without deleting it. That layer order IS the template.
5. Mirror / preview room — a plain room with good light, a mirror, and a turntable
   (rotate the model, do not move the camera around a room). This is the customiser room.
6. Pose studio — save a pose as keys (see `animation-key-templates.json`). A saved pose
   is a list of joint angles + a name. No animation file needed for a still pose.

What NOT to copy: any game's slider names as a set, any game's character cards,
any game's preset files, any game's textures or morphs.

## 2. Skin shading template (the Daz render look, rebuilt as original shader nodes)

General approach only — no Daz shader, texture, or morph is copied:
- Base colour: one skin-tone colour + a roughness map (skin is not shiny like plastic;
  roughness high on skin, lower on lips and eyes).
- Soft light falloff: light wraps a little around curves instead of cutting hard.
  In Blender shader nodes, this is a soft falloff on the light, not a copied node group.
- Detail: a normal map for fine skin detail (pores, freckles as colour variation).
  Use Jay's own generated or painted detail, not a Daz texture.
- Rim light: a light behind the model so the silhouette reads clearly against the background.
- Eyes: separate material — higher gloss, a catchlight (a small bright spot from a light).
- Build on it: change the base colour, roughness numbers, and rim strength per model,
  and save those numbers in the model's profile. That profile IS the model's look preset.

## 3. VR interaction template (the VR Kanojo / VR Paradise / Steam VR pattern, rebuilt)

Phone-first today, VR-ready in structure:
- Touch zones: a model has named touch zones (hand, arm, shoulder, etc. — Jay's own zone
  names). Each zone has: a response (look, lean, jiggle impulse, line of dialogue),
  and a strength (light touch vs firm touch).
- Proximity: when a hand/controller/phone pointer gets close to a zone, the model
  reacts a little (head turn, glance) BEFORE touch. That pre-touch glance is what makes
  VR feel alive, and it works on phone too (pointer hover = proximity).
- Haptics: on touch, a short vibration pulse. Light touch = short pulse, firm touch =
  longer pulse. Phone vibration now; controller haptics later, same numbers.
- Gaze: the model's head/eyes follow the camera a little, within limits (never a full
  snap). Limits: head turns at most about 20 degrees from rest, eyes a little more.
- Seated vs standing: a mode flag. Seated = model stays in reach, camera stays put.
  Standing/room-scale = model can walk (walk template) and the player can move around it.
- Consent in the template: every touch zone has an on/off switch, and a "stop" action
  that always works and always returns the model to idle. A zone that is off does nothing.

## 4. Physics preset template (the Honey Select physics-mod approach, rebuilt)

A physics preset is JSON numbers, not mod code. Copy this shape, then tune it per model:

```json
{
  "preset_name": "soft (starting point — tune it)",
  "parts": {
    "chest": {"stiffness": 0.45, "damping": 0.30, "delay": 0.14, "max_swing_degrees": 12},
    "belly": {"stiffness": 0.40, "damping": 0.32, "delay": 0.16, "max_swing_degrees": 8},
    "hips": {"stiffness": 0.48, "damping": 0.30, "delay": 0.13, "max_swing_degrees": 10}
  },
  "collision": "soft parts push out of the body mesh, never clip through it",
  "toggles": {"chest": true, "belly": true, "hips": true},
  "notes": "Tune with bounce-jiggle-test, one number at a time. Save the tuned preset per model."
}
```

Preset ideas (all just number changes, not new code):
- Soft: lower stiffness, lower damping — more wobble, slower settle.
- Firm: higher stiffness, higher damping — small wobble, fast settle.
- Bouncy: medium stiffness, low damping — wobble lasts longer.
- Still: toggles off — no jiggle, for a formal pose or a photo.

## 5. How these templates connect to the existing templates

- Character creator sliders → body-shape morphs in PWA `lab/lab-morph.js`.
- Skin shading numbers → the model's profile (same place jiggle numbers live).
- VR touch zones → touch dots in `lab-template-touch-jiggle.js` (a zone is a dot with
  a name, a response, and a strength).
- Physics presets → jiggle parts in `animation-key-templates.json` (same three numbers,
  plus a max-swing limit and toggles).
- Pose studio → animation keys (a still pose is a clip with one key).
