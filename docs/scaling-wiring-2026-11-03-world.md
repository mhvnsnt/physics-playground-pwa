# Town & Quests — summary

This lab lets you walk around one small town, find places, fast-travel back to places you have already found, follow simple quests, hang out with a small party of friends, and watch how much attention you are getting. Everything works with numbers and words only, so it works even with no model loaded, and characters in the party are just named slots.

## Controls

- Places in town: Enter, Find this place, and Fast travel buttons for Home, Corner Shop, Corner Cafe, Photo Studio, Sunny Park, and Night Club. Fast travel is blocked for places not found yet and plainly says so.
- World map: a simple labelled grid of all lots, showing Found / Not found yet and where you are.
- Find your way: a turn slider with a compass readout (N, NE, E, SE, S, SW, W, NW) and Route buttons to each place.
- Quests and journal: Welcome Walk, First Party, and Studio Visit, each with steps, a Next step button, and a journal readout. Finishing a quest adds its reward as a label only.
- Party: Add a friend, Remove per person, and Dance together, Eat together, and Group photo buttons (group activities need at least 2 people).
- Attention: an attention slider, Make some noise (rises), and Quiet time (cools down), with a plain note that this is not a police system.

## Tests

8 tests passed with `node --test` (fast travel, quest order and unlock label, party and group activity, attention rise/cool, compass headings, GPS route, lab registration, and plain-DOM fallback with Lab.ui missing).

## Not done

- Direction 10 (Vehicles and travel) is HELD, not built: no vehicle, driving, car, bike, or boat system is in this lab. Travel here is walking plus fast travel to discovered lots only.
- No model, texture, clip, or outfit file is claimed or loaded by this lab; quest rewards are labels/records only.
- Nothing was pushed to GitHub and no phone test was run.
