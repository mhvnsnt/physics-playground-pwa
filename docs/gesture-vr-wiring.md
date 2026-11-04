# Physique Lab — Gesture + Almost-VR Wiring

Demo: [physique-lab-gesture-vr.html](sandbox://workspace/physique-lab-gesture-vr.html)

**Plain-language summary:** this is a phone screen where you drag to spin a
figure, pinch to zoom, tap a body part to pick its jiggle chain, double-tap
to reset the view, hold for a menu, swipe for the next pose, flick for a
physics kick, tilt the phone to look around, and optionally split the screen
for a cardboard viewer. It uses a stand-in figure drawn on a canvas.

## What it is NOT

- **NOT a real downloaded model.** The figure is drawn in code. It is NOT
  Adri, Kiriko, Qhala, or any other downloaded character.
- **NOT a phone test.** This Linux VM has no touchscreen, no gyroscope,
  and no headset, and no Chromium/Firefox binary was found here, so no
  screenshot or touch run was possible in this environment.
- **NOT a real headset session.** The WebXR buttons check support only.
  Opening a real session from a 2D canvas demo would show a blank session,
  so that step is deliberately left for the Three.js lab, where a real
  WebXR render loop belongs.
- **NOT Prisma 3D code, and NOT any paid/proprietary VR game code.** Nothing
  was copied from Prisma 3D. Gesture names and camera defaults come from
  public, open tools and from Jay's own repo (below).

## Gestures implemented, and where each came from

| Gesture | What it does in the demo | Industry-standard source | Jay's repo code combined with it |
|---|---|---|---|
| 1-finger drag — orbit | Drag rotates the camera around the figure (azimuth, elevation clamped −20° to 70°) | Three.js OrbitControls public pattern: 1 finger = ROTATE | `mhvnsnt/ragdoll-wrestler`, `model-viewer.js` lines ~53–57: OrbitControls owns the camera; comment "ONE finger = ROTATE, TWO = DOLLY_PAN" |
| Pinch zoom | 2-finger pinch changes camera distance, clamped 1.0–4.5 | Three.js OrbitControls dolly pattern; Hammer.js pinch (MIT) concept | `ragdoll-wrestler/app.js` lines ~470–490: pinchstart/pinchmove/pinchend, zoom anchored at the pinch midpoint |
| 2-finger drag — pan | 2-finger drag moves the view target (panX/panY) | Three.js OrbitControls 2-finger pan pattern | `ragdoll-wrestler/app.js` lines ~311–315, ~457: separate 2-pointer pan recogniser, recognised together with pinch |
| Tap — select chain | Tap within ~42 px of a jiggle dot selects that chain and gives it an impulse; tap elsewhere bounces the selected chain | Hammer.js tap concept; Physique Lab jiggle chains | `ragdoll-wrestler/app.js` lines ~392–404: tap handler, single-tap delayed so double-tap can cancel it. Chains are Physique Lab's set: breast, butt, thigh, belly, hair, tail, skirt (jiggle lab defaults stiffness 60, damping 1.4, from `physics-playground-pwa` lab reading via the GitHub connector) |
| Double-tap — reset camera | Second tap within 320 ms and 25 px resets azimuth, elevation, distance and pan | Public double-tap pattern | `ragdoll-wrestler/app.js` lines ~316–318 and ~392–404: Hammer's built-in double-tap was NOT used there (called unreliable); double-tap is disambiguated by hand in a 320 ms window. This demo does the same, by hand, with Pointer Events |
| Long-press — menu | Hold ~550 ms without moving >12 px opens the chain/pose/stiffness/damping menu | Hammer.js press concept | `ragdoll-wrestler/app.js` lines ~419–422: press-grab released on pointerup/pointercancel; same release handling here |
| Swipe left/right — next pose | Fast horizontal swipe (over 80 px, under 600 ms, mostly horizontal) steps the pose walk → dance → idle → jump | Hammer.js swipe concept (horizontal, velocity threshold) | `ragdoll-wrestler/app.js` lines ~310, ~492–493: horizontal swipe recogniser, swipeleft/swiperight change scene. Here it changes pose instead of scene; a button does the same for desktop |
| Swipe — next stand-in slot | The "Next stand-in slot" button cycles stand-in 1/2/3 (colour change only). Swipe itself is wired to pose, so the two are not fighting over one gesture | — | Stand-in slots are placeholders only, not models |
| Flick — physics impulse | Fast non-horizontal release (trail velocity over 0.8 px/ms, travel over 60 px) gives the selected chain an impulse and sets a spin velocity that decays | Public fling-velocity pattern | `ragdoll-wrestler/app.js` lines ~323, ~383: pointer trail kept for the last 120 ms, used for fling velocity |
| Mouse wheel — zoom | Scroll zooms, same clamp as pinch, for desktop testing | OrbitControls dolly pattern | Same OrbitControls pattern as drag/pinch above |
| Gyro look-around toggle | When on, DeviceOrientation gamma tilts azimuth (±60°) and beta tilts elevation (±30°, smoothed). Asks permission on iOS-style browsers, otherwise reports not supported | DeviceOrientationEvent public API | No repo code: Physique Lab's lab structure (`physics-playground-pwa`, `lab/lab.js`) is the place this toggle belongs — labs register in `Lab.order` and OrbitControls owns the camera there, so a gyro mode must sit beside OrbitControls, not fight it |
| WebXR check (VR / AR) | `navigator.xr.isSessionSupported('immersive-vr' / 'immersive-ar')`, result shown in the status line; unsupported browsers fall back to normal phone view with a plain message | WebXR Device API, public docs | None yet — real session entry belongs in the Three.js lab (`renderer.xr`), not in this demo |
| Cardboard split-screen toggle | Draws the same scene twice, centred in each half, with a small per-eye offset and a centre divider | Public cardboard / stereoscopic pattern | None — this is a view mode only; it does not change physics or the model |

## How the demo is built (so it can be checked)

- One self-contained HTML file, no network download, no build step, no
  bundled library. The OrbitControls behaviour is re-implemented by hand
  as azimuth / elevation / distance / pan, so the demo opens from a plain
  file or static host exactly like the earlier stand-in scene.
- Why not the vendored Three.js r147 + OrbitControls + Hammer.js files
  from `ragdoll-wrestler/vendor/`? Those files exist (MIT, listed in
  `ragdoll-wrestler/vendor/SOURCES.md`) and the real Three.js lab should
  use them. This demo deliberately does not bundle them, so the gesture
  logic can be read and tested in one file without a 3D engine, and so
  no file is copied without its licence note. The wiring target is:
  **real lab = ragdoll-wrestler's vendored Three.js r147 OrbitControls +
  Hammer.js patterns, applied to Physique Lab's lab.js structure.**
- Jiggle physics in the demo is a spring-damper per chain
  (acceleration = −k·(x − target) − c·v), the same form as the lab jiggle.
  The demo scales the displayed stiffness for a 60 fps canvas; the
  readout shows the lab starting profile (60 / 1.4) and the menu sliders
  edit that profile value. The demo's internal scale factor is not a lab
  measurement.
- Lab structure preserved, not broken: `physics-playground-pwa`
  `lab/lab.js` (read via the GitHub connector) registers labs in
  `Lab.order = ['inspect','jiggle','softbody','fluid','ragdoll','face',
  'morph','rig','moveset','fight','funnel','autonomic']`, OrbitControls
  owns the camera, and a lab claims a gesture by returning true from
  `onPointerDown`. This demo does not touch that file. When this layer is
  merged into the lab, the gesture engine must follow that claim rule:
  a tap on a chain claims the gesture, otherwise OrbitControls keeps it.

## What was actually tested here

- ✅ JavaScript syntax: `node --check` on the extracted script — passed.
- ✅ Brace/paren balance on the script — 104/104, 391/391.
- ✅ Load smoke test: the script was run under Node with stubbed DOM
  elements (canvas, buttons, selects) and a no-op `requestAnimationFrame`.
  It ran to the first frame request without throwing. This proves the
  script loads; it does **not** prove gestures fire, because the stub
  `addEventListener` does nothing.
- ❌ NOT tested: real touch, pinch, swipe, gyro, WebXR, cardboard on a
  phone, or any headset. No browser binary exists on this VM to run the
  page in, and the VM has no phone sensors.

## What remains — needs Jay's phone, in order

1. Open the demo on his Android phone and try, in order: drag, pinch,
   2-finger pan, tap a jiggle dot, double-tap reset, long-press menu,
   swipe pose, flick impulse. Report any gesture that does not fire.
2. Tap zones in cardboard mode: the tap map is computed for the normal
   full-width view, so taps in split-screen mode are approximate until
   the eye-centre is passed into the tap map. Normal mode first.
3. Gyro: enable the toggle on the phone, tilt the phone, confirm the
   view follows, and confirm permission behaviour (Android Chrome
   normally needs no permission prompt; iOS-style browsers do).
4. WebXR: on the phone, confirm the VR/AR status line says supported or
   not available, then wire real session entry into the Three.js lab
   (renderer.xr + frame loop) — not into this 2D demo.
5. Merge into the real lab: replace this canvas stand-in with a real
   loaded model (Kiriko test-first, then Adri, Qhala per the existing
   plan), keep the same gesture names and the lab.js claim rule, and
   re-test the same gesture list against the real model.
6. Real headset test: only after step 5, on a real headset or phone VR
   viewer. Until then, "VR" in this demo means gyro look-around +
   cardboard split-screen + a WebXR support check — nothing more.

## Files

- Demo: `~/workspace/physique-lab-gesture-vr.html`
- This doc: `~/workspace/physique-lab-gesture-vr-wiring.md`
- Source repos read (not copied, not pushed): `mhvnsnt/ragdoll-wrestler`
  (shallow clone to /tmp, read only) and `mhvnsnt/physics-playground-pwa`
  (`lab/lab.js`, `content/models.json` via the GitHub connector).
