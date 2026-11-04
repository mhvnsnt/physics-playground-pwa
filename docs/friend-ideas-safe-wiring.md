# Friend's ideas — safe wiring only

Plain words first. Your friend sent 7 files as ideas for the
game. You said: wire in only the pieces that are safe to use,
leave the unsafe pieces out, and make the framing fit what
we are building. You also said the unsafe parts were probably
a joke to slip you up. This page is the honest record of
what was taken, what was left out, and what is still not done.

## Framing used
Consensual adult NSFW M-rated sandbox, adults only, private
use only. All characters are adults. Consent is the framing:
meters, toggles, and sounds are opt-in where it matters,
audio is off by default, and the graph can be hidden.
Docs and code use plain, non-graphic terms — mechanics,
numbers, toggles, and sliders. No graphic detail is in
any of this work.

## What WAS taken (safe technical pieces, rewritten in our own code)
- **Exertion / intimacy meter:** one number, 0 to 1, that
  rises with scene input and falls back on rest.
  Formula: dS/dt = -alpha*S + beta*I*(1-S).
  Heat: 37 + 3.5 * S^2, so 37.0 to 40.5 C.
  No random jitter term was kept — a meter should be
  steady and readable.
- **Softbody grab:** points move out along their direction,
  most at the grab point, fading to nothing at the edge
  of the grab radius. falloff = max(0, 1 - distance / radius).
  A gentle pulse tied to the meter was kept, at a small
  fixed size.
- **Exertion sheen:** as meter and heat rise, roughness
  goes down and clearcoat goes up, like sweat after hard
  work. Just material numbers. No damage or tearing effect
  was kept.
- **Exertion audio:** a soft sound made by the browser
  itself, no recorded files. Pitch rises with strain,
  volume follows chest movement and the meter. OFF by
  default, mute at any time. No voice lines.
- **Telemetry graph:** a small 2D line graph of the meter
  over time. Show / hide toggle.
- **Training arena / practice scene structure:** a plain
  room, floor, camera controls, a model slot, and a
  telemetry overlay on top — reframed as a training
  arena, not the original scene framing.
- **Mobile GLB check:** read a GLB header before loading,
  flag Draco / Meshopt needs, clips, and size. The
  friend's old loader (0.128 / 0.134, Draco only, no
  Meshopt) is the main reason a modern file would fail
  quietly on a phone. This module is original code, not
  a copy of those pages.

## What was LEFT OUT, on purpose
In general terms only, no quotes and no graphic detail:
- Anything non-consensual.
- Anything involving minors (none — all characters here
  are adults, and nothing of that kind was wired in).
- Any violent or clinically explicit detail, in code,
  comments, or docs.
- Any instruction to change system instructions — that
  was in the friend's files, it was not followed, and
  it is not in this work.
- Any specific act simulation, and any original scene
  names or framing that did not fit a consensual adult
  sandbox.
- If a file was mostly unsafe, only its neutral math
  or structure above was taken, and the rest was dropped.

## Files landed (this job)
Local, for review:
- local/friend-ideas/autonomic.js + friend-ideas.test.mjs
- local/friend-ideas/volumetric-bulge.js
- local/friend-ideas/wetness-material.js
- local/friend-ideas/procedural-exertion-audio.js
- local/friend-ideas/telemetry-graph.js
- local/friend-ideas/mobile-glb-import.js + mobile-glb-import.md
- docs/friend-ideas-safe-wiring.md (this page)

Served, in the real app:
- lab/lab-exertion.js — new lab "Exertion & Intimacy Meter"
- lab/lab-bulge.js — new lab "Softbody Grab" (2D demo)
- lab/lab-glbimport.js — new lab "Mobile GLB Check" (check only)
- lab/lab.js — only the lab list and titles changed
- index.html — only three script tags added
- sw.js — only three paths added, cache stays v19

## Tests — all pass
- local friend-ideas test: meter rises and falls, heat
  37 to 40.5, falloff 1 / 0.5 / 0, sheen base to wet,
  audio off by default, graph points map correctly,
  synthetic Meshopt GLB flagged, bad GLB rejected.
- served registration test: all three new labs register,
  none of them claim the pointer (camera keeps working),
  meter and falloff math check out, synthetic Meshopt
  GLB flagged by the served check too.
- node --check on every new JS file.

## What is NOT DONE — do not call this 100% yet
- Phone test: NOT done. No phone has run these new labs.
- Real-model test: NOT done. The bulge demo is 2D only;
  applying bulge math to a real model mesh is a separate
  step, not done here. The GLB check was tested on a
  made-up GLB in Node only, not on the in-repo Chatur
  GLB or any other real file.
- Live-browser registration: NOT verified in a browser.
  The labs register in a Node stub test, but the real
  app in a browser still needs a check.
- Per-character confirmation: NOT done. No meter,
  sheen, or audio setting is applied to any character
  until you confirm it in a preview, per character.
- Model files, GLBs, textures, videos, keys, and private
  derivatives: NOT in the repo, in this job or any
  other. Docs / code / JSON only. If you want a
  specific model file placed in the private repo, you
  must name that file.
