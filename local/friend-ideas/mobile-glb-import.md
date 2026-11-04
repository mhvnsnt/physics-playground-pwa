# Mobile GLB check — plain words

## What was wrong in the friend's files
The friend's model-loading pages used a very old Three.js loader
(version 0.128 / 0.134) from a web link, with Draco only, and no
Meshopt decoder at all. They also patched texture loaders by hand
to cover missing textures.

On a phone, that breaks in a quiet way:
- A modern file that needs Meshopt will not open, and the screen
  just stays blank. There is no clear error.
- A file that needs Draco will not open unless a Draco decoder
  path is set up first.
- Big files and big textures run out of phone memory, or load
  very slowly, even if they open on a computer.

## What this module does instead
Before the phone tries to load anything, it reads only the
file header and the small JSON part at the start of the GLB:
- Is it really a GLB?
- Which version?
- Does it need Draco? Does it need Meshopt?
- How many clips does it list?
- Is it over 50 MB?

If Meshopt is needed, the app must set up MeshoptDecoder
first. If Draco is needed, it must set up a Draco decoder
first. If neither is set up, the check says so plainly,
instead of showing a blank screen.

## Phone budget (same as the rest of the project)
- Hero model: under 50,000 triangles
- Textures: 1K
- File: smaller is better; over 50 MB gets a warning

Triangle and texture sizes can only be checked after a real
load in Three.js, so this header check does not claim them.
It only checks size and extensions, which are known first.

## What is NOT done here
- No real phone test yet.
- No real model test yet (tested on a small made-up GLB
  in Node only, to prove the Meshopt warning works).
- This check does not load a model into the scene.
- No model files, textures, or downloads are in this module.
