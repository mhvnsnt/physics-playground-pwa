# 5. Quality switch + warping order (STAGED)

**Status: STAGED.** A design, not a built AnimBP. No switch exists yet,
no warping node has run, no cost has been measured on our character or
on any phone.

**Plain words:** two ways to pick her next move, sharing the same clips.
On a strong phone she gets the clever search (motion matching). On a
weak phone, or when many characters are on screen, she gets the simple
switchboard (state machine). Either way her feet must not slide — that
is what the warping chain is for.

## The quality switch

| Path | When it runs | How it picks | Cost (see note below) |
|---|---|---|---|
| **High — motion matching** | The heroine, on High quality only | Pose Search + Chooser + BlendStack, every frame, 27-dim query (see `03-`) | Selection ~0.25 ms / character |
| **Low — state machine + BlendSpace** | Crowds / NPCs always; the heroine on Low quality | Explicit states (Idle / Walk / Run / Turn / Start / Stop) with transition rules + 1D/2D BlendSpaces (speed / direction) | Selection ~0.008 ms / character |
| **Shared** | Both paths | The SAME clip library. The Chooser (`03-`) picks the path; the clips do not fork. A clip fixed for one path is fixed for both. | — |

**The numbers, with their label attached (do not drop it):** 0.25 ms vs
0.008 ms per character for locomotion *selection* (~31×) was measured
on **UE 5.7 on PC, with Unreal Insights, single character vs a 19-char
game** (Epic forums, see sources). Total worker cost in that same
measurement was 0.50 vs 0.43 ms/char (the state-machine game spent its
budget on PoseDriver/ControlRig instead), game-thread 0.14 vs 0.07
ms/char. **These are PC-measured numbers, NOT phone-measured.** The
research report flags this explicitly: no phone measurement of GASP
motion matching for this character exists. With ONE heroine on screen,
0.25 ms is affordable on a flagship phone but wasteful on low-end; with
several NPCs, state machines win. **Phone budget must be measured on a
real phone before motion matching is committed to any quality level
below High.**

**How the switch is wired (STAGED):**

- A quality setting (reuse the mobile scalability presets already in
  `~/workspace/lyra-mobile-project-skeleton/Config/` — Low = 30 fps,
  ≤4 world characters; Medium = 60 fps if the device allows, ≤6;
  High = 60 fps, ≤8, only if the device qualifies). Motion matching
  for the heroine is a **High-only** feature. NPCs are state machine
  on every quality level.
- The switch lives in the Chooser (`03-`): one column runs the Pose
  Match (motion matching), the other runs the state machine /
  BlendSpace. Switching quality swaps the column, not the character.
- Never switch paths mid-step: the swap happens at a pose boundary
  (idle or a planted foot), or the swap itself will cause the pop it
  was meant to avoid.

**State machine (Low path) — what must be authored:** Idle, Walk,
Run, Turn-in-place (45/90/180 L/R), Start, Stop, Jump/Fall/Land if
the world needs them. Every transition is wired by hand, every
start/stop/turn variant made. That authoring cost is the price of the
31× saving — it is real work, not free. The state machine uses the
same retargeted clips as the database, so building the database first
(`03-`/`04-`) pays for both paths.

## Warping order — the chain that stops feet sliding (STAGED)

From the research report §5. **Order matters. Do not reorder it.**
In the AnimGraph, after the locomotion pose is picked (either path),
the nodes run in this order:

```
1. Distance Matching          (Animation Locomotion Library)
   Syncs playback speed to the actual distance the capsule travelled,
   so starts / stops / lands don't slide.
   ↓
2. Orientation Warping
   Rotates the lower body toward the travel direction, counter-rotates
   the spine (tapered list) so she keeps facing the player/camera.
   ↓
3. Stride Warping
   Scales foot spacing: StrideScale = LocomotionSpeed / RootMotionSpeed.
   Re-tune this for her stride (narrower, shorter — see 03-), or her
   feet slide at every speed.
   ↓
4. Foot Placement
   Locks feet when the source foot speed/height is low (per-foot
   speed curves baked with the Motion Extractor), traces each foot to
   the ground, drops the pelvis so the planted foot reaches.
   ↓
5. Leg IK  (AFTER warping — never before)
   Pins the FK legs to the IK foot positions. If Leg IK runs before
   warping, warping moves the body out from under the pinned feet.
```

**Footplacement Control Rig node (GASP 5.7+):** GASP 5.7 adds a
dedicated Footplacement Control Rig node as the first step toward UAF.
In 5.8, use the Footplacement Control Rig node for the foot-placement
step where GASP ships it, in the same position in the chain (step 4,
before Leg IK). If the node is not present in the migrated 5.8 GASP,
use the Animation Locomotion Library Foot Placement node instead and
record which one is in use — do not claim the Control Rig node is
running when it is not.

**Slope Warping: do NOT trust it.** The warping reference used by the
research report says Slope Warping is "still in development, don't
trust a project to its functionality". Ship Foot Placement + Leg IK
instead. Slopes are handled by per-foot ground traces + pelvis drop,
not by Slope Warping.

**Turns (part of the same chain):** never rotate the capsule and the
mesh together instantly. Real turns go eyes → head → shoulders → hips
→ feet (a step-turn / pivot step). Tools: Orientation Warping +
turn-in-place clips, the Steering node, and — in motion matching — the
trajectory query naturally picks a pivot clip IF the database contains
turns. That is why `04-` says capture turns, not just straight walks.

**Transitions / start-stop (the hardest 0.5 s):** the database or the
state machine needs idle → walk (~0.3–0.4 s, weight shift + first
step), walk → idle (settle step + weight shift + exhale, NOT a
freeze), walk → run, run → stop (2–3 braking steps, torso leans back
then settles, hair/breast follow-through). For montages that must land
exactly on a target (sit on a chair, step to a counter), Motion
Warping warps the root to the target — that is the `MotionWarping`
plugin's job (`02-`).

## AnimGraph node order (STAGED, write it on the AnimBP)

```
Motion Matching node (Pose Search + Chooser)
  OR State Machine + BlendSpaces        <- quality switch picks one
    → Distance Matching
    → Orientation Warping
    → Stride Warping
    → Foot Placement (or Footplacement Control Rig node)
    → Leg IK
    → (Stage 2 adds here: procedural life layers — breath/blink/gaze)
    → Output Pose
```

## Acceptance test (owed, on the Windows machine + on a phone)

1. She walks a straight line at walk, jog and run speed: no foot
   slide visible, no floating, no sinking. Video, not a still.
2. She stops from a run: 2–3 braking steps, no freeze, no slide.
3. She turns 180° in place: pivot foot stays planted.
4. She walks up a slope: feet meet the ground, pelvis drops
   correctly.
5. Quality switch High → Low mid-game: no pop, same clips.
6. Phone cost measured on device (Unreal Insights, on the phone):
   record selection ms/char for both paths. Until that number exists,
   the PC numbers above are the only numbers, and they are labelled
   as PC numbers.

## Sources

- Research report §1 + §5 (costs, warping order, Footplacement node,
  Slope Warping warning, turn/transition needs).
- State machine vs motion matching cost, Epic forums:
  https://forums.unrealengine.com/t/state-machine-vs-motion-matching-demo-performance-analysis-share/2721152
- Warping node reference: https://github.com/johan-p/unreal-claude-template/blob/HEAD/.claude/skills/ue-anim-warping-locomotion/SKILL.md
- GASP 5.7 blog (Footplacement Control Rig node, +400 anims):
  https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7
