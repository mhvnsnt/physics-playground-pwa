# VR interaction template — point, grab, move, comfort (original, pattern-only)

**What this is:** a room-scale VR interaction pattern, in plain words,
built from the general VR pattern (VR Kanojo / VR Paradise / SteamVR
pattern-only in the usable-list report — no title's scenes, characters,
or scripts). VR is an optional lab tool in Physique Lab, never a
requirement to play.

## Actions (one controller input each — remappable, see bindings below)

| Action | Default input (pattern) | What it does |
|---|---|---|
| Point | Controller ray (a line from the hand) | Highlights the object the ray touches; the highlight is the only feedback needed before a grab |
| Grab | Grip button, hold | Picks up the highlighted object; release drops it. A grabbed object follows the hand, with a little lag so it feels weighted, not glued |
| Touch / interact | Trigger press, or touch with a hand | Uses the highlighted object (opens it, presses it, sits on it — whatever that object does in the lab / town) |
| Move — teleport | Thumbstick click / button, then point + release | Jumps to the pointed floor spot. Teleport is the default, because it causes the least motion sickness |
| Move — smooth walk | Thumbstick tilt | Walks in the pointed direction. Optional, off by default — turn it on only if the player asks for it |
| Turn | Snap-turn buttons, or head turn | Snap-turn turns in fixed steps (for example 30 degrees per press). Smooth turn is optional and off by default |
| Pause / stop | Menu button, or a clear hand gesture | Opens pause immediately, from anywhere. This must always work, even mid-grab |

## Comfort layer (on by default, player can change it in settings)
- **Vignette on movement:** edges of the view darken a little while
  moving, then clear when still. Reduces motion sickness for many players.
- **Snap-turn on, smooth turn off** by default.
- **Teleport on, smooth walk off** by default.
- **Seated mode:** play-area height set from a seated position, so the
  game works without standing or walking around a room.
- **Boundary warning:** when the player nears the edge of their play
  area, a soft wall / grid fades in. The game never lets a player walk
  through a real wall without warning them first.

## Bindings list (settings structure — same shape as settings-structure.json)
Each action above is one entry: `action name, input, can be remapped: yes`.
Changing a binding changes only that action; it never changes another
action by accident. A binding that conflicts (two actions, one button)
is refused with a message, not silently accepted.

## Play-area setup (pattern, SteamVR-standard idea)
1. Player stands (or sits) in the center, presses "set center".
2. Player walks the boundary (room-scale) or accepts a fixed rectangle
   (seated / standing mode).
3. Game stores center + rectangle, shows the boundary warning at the edge.
4. If tracking is lost, the game pauses — it never keeps moving a blind player.

## How to build on it
- Start with point + grab + teleport + pause only. That is a usable VR
  lab already. Add smooth walk, snap-turn options, and seated mode after.
- In Unreal, build this in your own `PL_Lab` VR feature with Unreal's
  own VR / OpenXR input — not by importing another title's VR scripts.
- In the PWA, VR is not built here: the pattern page is touch + mouse.
  The VR template is for the Unreal lane only, and it is a template, not
  a VR build — no VR test is claimed here.

## What is NOT here
No title's scenes, characters, animations, scripts, or adult-specific
interaction detail. The pattern is controller / gaze / grab / teleport /
comfort only. Anything beyond that is Jay's own later work on his own
private content, not part of this template.
