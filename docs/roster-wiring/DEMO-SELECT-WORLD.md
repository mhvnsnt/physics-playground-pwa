# Demo script — new select + full world (staged build)

Serve the staged build locally (from ~/workspace/integrated-rebuild/):
  python3 -m http.server 8901
Then, in a headed browser (phone-sized), run these steps in order:

## Select (index.html)
1. Tap to start → Menu → "Pick a character".
2. SEE: a live 3D Qhala idling in the viewport — breathing, swaying, arms
   relaxed, never frozen in T-pose. Status line names her idle clip.
3. Tap "Adri" → SEE: the viewport swaps to Adri, idling, without reloading
   the page or resetting the game. Tap "Kiriko Original" → same for Kiriko.
4. SEE: under the carousel, an "On the way" list (Daldri, Conduit, Melanie
   Hazelton, Jessy, Kasumi, Chun-li Summer) — honest, not tappable, no
   placeholder figure, no "Load from this device".
5. Tap "Enter the full world" → world.html opens with your last-picked
   character as the player.

## World (world.html)
6. SEE: a full-scale place — wide ground, full-size houses, paths, trees —
   not a diorama. The player character idles at the center.
7. WATCH (30+ seconds): the other playable favorites walk the paths, stop
   and dwell at spots, then walk again — multiple characters alive at once.
   Status line counts them ("World: N of 3 characters alive").
8. Drag to look around, pinch to zoom (orbit controls). Tap "Back to game"
   to return to index.html.

## Pass marks (all must hold)
- No character rests in T-pose at any point.
- No text-only row presents itself as a character select.
- No "Load from this device" appears for any favorite.
- No purple ghost placeholder, no silhouette stand-in.
- A failed character file never blanks the world — the status line says
  which file failed and the rest keeps running.

## If the browser cannot open tabs (known failure mode)
Do not substitute old screenshots. Report the failure plainly and keep this
script + the staged code as the demo until a browser run succeeds.
