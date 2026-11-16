# Daily Life — summary

This lab lets you look after a character's everyday life using numbers and buttons only: daily needs that drop over time, work that earns money, rent and bills that take money away, a home you can furnish and save, care for a pet, plant, or second character, and a clock with seasons and events. Nothing here needs a 3D model, picture, or outfit file to work.

## Controls

- Daily needs sliders (hunger, energy, hygiene, fun, social, comfort), a "Pass 1 hour" button, and "use object" buttons (eat food, sleep in bed, take a shower, play a game, chat with a friend, relax on sofa). Needs warn at 25 or less and are critical at 10 or less.
- Routine queue: add a morning, work-day, or relax-evening routine, do the next step, or cancel any single step.
- Work and money: work-skill slider, work a shift, photo studio work, dance studio work, and pay rent and bills, with a money readout (shift pay is 15 plus 5 per skill point; reaching skill 5 marks a promotion).
- Home and lot: lot picker (small, medium, big), place bed, sofa, table, plant, or lamp, a home comfort score, and save this lot as a record.
- Care: pick a pet, plant, or second character, then feed, clean, play, or rest, plus a care hour-pass button; mood is the average of the four care bars.
- Clock and calendar: pause, normal, double, and triple speed buttons, a move-clock-1-hour button, and a readout showing day, time, season, and event (season festival, or a birthday every 50th day).

## Tests

9 tests passed, 0 failed (`node --test scaling-life.test.js`): needs decay and warn/critical flags, object use, routine queue add/next/cancel, job pay and bills arithmetic, room score, care decay and care action, clock pause/2x/3x and day rollover, season mapping, and rendering with the plain-DOM fallback when Lab.ui is missing.

## Not done

- Nothing in directions 1–5 is left undone in this file. Direction 10 (vehicles) was held by the brief and is not included here.
- Not claimed: no GitHub push was made, no phone test was run, and no model, texture, clip, or outfit is claimed to exist — this lab works with numbers and labels only.
