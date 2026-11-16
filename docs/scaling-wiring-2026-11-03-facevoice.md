# Face & Voice — scaling directions 25–27

In plain words: this lab lets you move a face with simple sliders, make the eyes blink and look around, turn a feeling up and let it fade, pick a sound and see the mouth shape for it, play a short sample chat where your choices change flags and a friendship number, and turn phone face tracking on or off. It works with no model, voice file, or camera loaded — everything here is face numbers and labels only.

## Controls

- Face sliders: 14 main sliders (blinks, wide eyes, brow, jaw open, smiles, frowns, pucker, funnel, cheek puff, tongue), plus a "Show all face sliders" button that opens the rest, grouped as eyes, brows, mouth, jaw, cheeks, and tongue. A readout lists all 52 slider values.
- Blink and gaze: "Blink now", "Auto blink on/off", "New blink timing" (blinks every 3–6 seconds, eyes closed about 150 ms), plus look left/right/up/down/centre and a quick glance, all with timing and gaze readouts.
- Feeling strength: a strength slider, a fade-time slider (0.5–2 seconds), and a "Let feeling fade" button that fades the strength toward 0.
- Lip sync: sound buttons (P, F, TH, T, S, K, CH, AA, EH, IH, OH, UW) that show the mouth shape each sound maps to, using our own sound-to-mouth-shape list.
- Short chat: sample lines only, with choices that set flags and change the friendship number, a subtitles on/off button, and a re-readable history list.
- Phone face tracking: a camera tracking on/off button with a plain state readout. Default is off with "camera permission not asked". Turning it on only records a request — it does not start the camera and never says tracking is live unless a real stream is actually running (which this lab never starts). No video leaves the device.

## Tests

10 tests, 10 passed (`node --test scaling-facevoice.test.js`): lab registration and fallback rendering with no Lab.ui, exactly 52 unique blendshape names, 0–1 clamping, blink timing range and close length, gaze range, emotion decay to 0 within its window, phoneme-to-viseme mapping, dialogue flag/next-node/relationship changes, sample-node clip labels, and camera default off / never fake-live.

## Not done / not claimed

- No push to GitHub, no phone test, no live camera tracking, and no model, texture, or voice audio file exists or is claimed. Voice clips are label records only. Real phone-camera tracking (for example via MediaPipe Face Landmarker on-device) still needs wiring in the phone app itself; this lab only provides the on/off state, permission wording, and the same 52 sliders that tracking would drive.
