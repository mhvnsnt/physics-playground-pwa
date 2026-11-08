# Relationships & Scenes — summary

This lab adds the adult and mature systems in plain, number-only form: you can track friendship and romance as two separate scores, always see the consent state at the top and stop at any time, save and swap outfits made from named shape sliders, build a scene from labelled steps and step through it, poke with a shown delay and settle time, check a labelled practice-fight sample in frames, and talk to party members at camp while a quest marker points you out. Everything works with no model loaded, so nothing here claims a model, texture, clip, outfit or voice line exists.

## Controls

- Consent readout always at the top, with given / paused / withdrawn / not-set buttons and a Stop button that always works.
- Friendship slider and romance slider (-100 to +100), plus gift, kind choice, date and time-passes buttons, and anniversary / rivalry notes.
- Outfit shape sliders (Body shape, Height, Hair length, Eye size, each 0 to 1), outfit name box, Save outfit, Swap to saved outfit, Favourite this outfit, and outfit-per-activity set / show.
- Scene builder: step label box, Add character / prop / light / camera-path step, Save scene, Play next step, Start playback again.
- Gaze toggle (Look at me), poke strength slider and Poke button with lag / settle readouts, phone gesture list (tap = poke, drag = turn around, pinch = zoom, double-tap = frame), and a plain note that WebXR VR is future only and does not work on the phone now.
- Practice fight sample only: startup, active, recovery, hitstun and next-startup inputs, Check advantage and combo button, with 1 frame = 16.7 ms at 60 per second shown.
- Camp: Talk to Alex / Sam / Jo buttons, Wait an hour — party collects button, Check quest marker button, quest-marker readout.

## Tests

11 tests, 11 passed (`node --test scaling-adult.test.js`): tracks clamp, decay only after grace, consent transitions and blocking, outfit save / swap round-trip, scene steps in order, poke numbers, frame advantage, combo rule, camp talk counts, lab registration, and controls rendering with stub DOM and no Lab.ui.

## Not done

- No push to GitHub was made, as ordered.
- No phone test, no VR on the phone, and no model, texture, clip, outfit or voice line is claimed to exist — playback steps through saved labels only.
- No commercial move is named or copied; the fight row is a labelled sample only.
- No real game files, art or code from other games were copied; behaviour is rebuilt in this file's own code.
