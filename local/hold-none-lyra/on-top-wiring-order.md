# On-top wiring order — mechanics, models, skins, animations, physics, layered onto both lanes

**Plain-language rule for this whole file: patterns and original code only.**
Nothing from a commercial game — no game files, code, binaries or assets —
is copied into Physique Lab. No leaked material, no ROMs. Where another
project is useful, we take the *pattern* (how it works, in our own words)
and write our own code for it. If a repo is proprietary, its entry below
says so and says "pattern only, do not pull files" — and that is a hard stop,
not a suggestion.

**Template-first rule (new priority from Jay, applied here too):**
Do NOT chase full game animation files. Deliver small, buildable templates
first — a menu structure, a HUD layout, a settings structure, and animation
templates in keys and parts (timing, key poses, joint chains, loop structure)
that Jay can build on top of himself. The templates live in `templates/`
in this folder. A full animation clip is a later step, built from a template,
not a download to chase now.

**Two lanes, one order.** Every layer below is wired in this order:
Unreal Game Feature first in plan form (skeleton + spec, until the Editor
machine exists), then the PWA equivalent from scratch, then a shared test
(a real model, a real animation template, a real phone check) before the
next layer. The PWA is never a copy of the Unreal lane — it is an original
build of the same *job*.

## The usable repos, and what each one is allowed to give us

| Repo (Jay's own, public list checked 2026-11-02) | Allowed use here | NOT allowed |
|---|---|---|
| `mhvnsnt/Lyra` (UE 5.3 fork) | Frame, menus pattern, Experiences, Game Features, Manny / Quinn as test pawns — Unreal lane only (UE-Only licence) | Copying Lyra Content / UI / textures into the PWA or into another engine |
| `mhvnsnt/NightSkyEngine` (Unreal fighting-game framework, C++) | Fighting pattern: rounds, health, hit states, character select flow, move lists — re-implemented in our `PL_Fight` | Copying its code or assets into Physique Lab, or claiming it as ours |
| `mhvnsnt/SchwarzerblitzEngine` (3D fighting-game engine, C++) | 3D fight camera + movement pattern, stage pattern | Same as above — pattern only |
| `mhvnsnt/ragdoll-wrestler` | Ragdoll / fall / impact pattern, grapple-state pattern | Copying its code / characters |
| `mhvnsnt/western-heart` | Open-world town pattern: wandering characters, shops, day flow | Copying its story, characters or assets |
| `mhvnsnt/blend-physics-playground` | Blender physics practice: soft-body / cloth / jiggle settings pattern, Blender 5.2 measurement workflow | Copying a model file into a public repo (model files stay private / local only) |
| `mhvnsnt/physics-playground-pwa` (Physique Lab PWA, private / app-accessible) | Live labs: touch, exertion, bulge, GLB import, video viewer — the PWA lane's own code, extended — NOT copied from Unreal | Pushing model files to a public repo; copying Lyra UI into it |
| `mhvnsnt/M_Unity_FreeflowCombat` (Unity repo, separate) | Combat-flow pattern only (free-flow attack chaining, in our own words). Note the standing correction: this project is Unreal, not Unity — do not wire Unity code into the Unreal lane | Copying Unity code / assets into Unreal |
| Other own repos named in the 2026-11-02 GRE check (`ConcreteDragon`, `BioMechania`, `Breakbones-hall-of-meat`, `torbox-range-runner`) | Patterns only, where a pattern is actually named in that repo's own description | Pulling any data, binaries, or leaked / proprietary material — those repos were checked and are NOT wired in by file |
| Commercial games Jay owns (GTA V, RDR2, Sims 4, Cyberpunk 2077, Watch Dogs Legion, Saints Row, Yakuza Like a Dragon, Fallout 4, Skyrim SE, inZOI — user-stated ownership, not independently verified) | **Patterns only, from public docs and official mod tools inside the original game.** Example patterns: radial wheel, needs + clock, dialogue, Smart Objects, photo mode | Extracting / copying game files, binaries, code or assets into Physique Lab, or rebranding them as his — declined 2026-11-02, and still declined here |

## Wiring order — do layers in this order, test each one

### Layer 0 — Core frame + templates (already planned, not yet Editor-tested)
- Unreal: fresh 5.8 Lyra + `PL_Core` (settings, tags, loading wording).
- PWA: `pwa-equivalent-ui/` menus (main menu, settings, HUD shell, dialogs).
- Templates: `templates/` — menu, HUD, settings, animation key/part templates.
- Test: menus open, settings save and reload, back button walks back correctly,
  and one animation template plays as a skeleton pose list (no full clip needed).

### Layer 1 — Character wheel + roster (ours, both lanes)
- Unreal: `PL_CharacterWheel` Game Feature (see inventory section 3). Roster order:
  Kiriko, Adri, Qhala first, then the rest of the approved roster.
- PWA: wheel view + model menu view in `pwa-equivalent-ui/` (drag / arrows to
  spin, tap / Enter to pick, list fallback, greyed-out missing model).
- Models rule: models are imported as our own imports with their creator
  licence recorded (SmutBase licences, Blender base meshes, etc.). Model
  files never go into a public repo. A model that cannot be made
  bare-skinned for physics purposes, or that is not an adult female /
  anthropomorphic adult female under the standing collection rule, is
  not added — the wheel greys it out instead of silently including it.
- Test: pick each roster entry, confirm the right pawn / card loads,
  confirm a missing model cannot be picked.

### Layer 2 — Lab: models, skins, poses (the proving ground)
- Unreal: `PL_Lab` — model viewer pawn, pose playback from templates,
  skin / outfit switcher (our own skins, our own materials — never a copied texture).
- PWA: lab view — model card + pose controls + touch orbit / tap-rotate
  (the phone interaction Jay asked for: tap and rotate on screen, like
  the Prisma 3D *pattern* — built from public UX patterns only, no
  Prisma 3D code copied or reverse-engineered).
- Skins: a "skin" here means an outfit / material variant of OUR imported
  model, switched by our code. It does not mean copying another game's skin.
- Test: one real model, three template poses, two skins, on phone and on
  desktop, before adding more models.

### Layer 3 — Animations from templates (NOT chased full files)
- Start from `templates/animation-*.json`: timing, key poses, joint chains,
  loop structure. Build each clip in Blender / Unreal from the template,
  in keys and parts, one body part at a time if needed (hips, then spine,
  then legs, then arms, then head).
- Order inside this layer: idle -> walk -> wave -> dance -> fight moves.
  Each template is tested on one character before it is rolled out to all.
- Unreal: retarget the built clip to each roster skeleton in the Editor
  (IK Retargeter), store it in `PL_Lab` / `PL_Fight`, never in Lyra's base.
- PWA: play the same *named* animations from the template data (pose list
  + timing); the PWA does not need Unreal's retargeter, it needs the template.
- Test: template plays, loops cleanly, returns to idle, no stretched limbs
  (a stretched limb means the retarget is wrong — fix the retarget, do
  not ship it).

### Layer 4 — Physics: jiggle, soft-body, cloth, ragdoll (in that order)
- Unreal: `PL_Physics` — per-character physics profiles (stiffness,
  damping, limits), Chaos cloth / soft-body where the engine offers it,
  ragdoll on fall / impact (ragdoll-wrestler *pattern*).
- PWA: the lab's existing exertion / bulge pattern (served labs, cache
  v19 in the 2026-11-02 friend-ideas landing) extended to the wheel's
  chosen character; physics pause / reset always available.
- Order inside this layer, because each step depends on the last:
  1. Static pose holds (no physics, just the model) 2. Jiggle / soft-body
  on idle + walk 3. Cloth on outfits that have cloth 4. Ragdoll on fall
  5. Interaction physics (tap / push response) — last, because it needs
  1-4 to be stable.
- Safety rule: a bad physics profile falls back to a safe default. It
  never crashes the game, and it never stretches a model into a broken shape.
- Test: same animation, physics on vs physics off, on phone and desktop;
  record frame-rate honestly (the earlier honest phone path was a
  body-mesh-only reduced model — keep that honesty for phone claims).

### Layer 5 — World + town (life-sim pattern)
- Unreal: `PL_World` + `PL_LifeSim` — explore map, town map, clock +
  needs pattern (hunger, energy, mood, hygiene — in our own words, Sims
  *pattern* only), dialogue pattern (Yarn Spinner *pattern*: node-based
  dialogue, written in our own tooling), Smart Objects pattern (a chair
  knows it can be sat on, a bed knows it can be slept in — implemented
  with Unreal Smart Objects in our features, not by copying another
  game's objects).
- PWA: town view — clock, needs bars, dialogue box, place list.
- Test: a full in-game day: wake, eat, talk, sit, sleep, with needs
  moving in the right direction for each action. If a need moves the
  wrong way, the rule is wrong — fix the rule, do not hide the bar.

### Layer 6 — Fight (fight pattern, not shooter code)
- Unreal: `PL_Fight` — rounds, health, attack / block / dodge, move list,
  results (NightSkyEngine + SchwarzerblitzEngine *patterns*).
- PWA: fight view — on-screen attack / block / dodge buttons, health bars,
  round timer, results card.
- Test: a full round against a test opponent, rematch works, quit works,
  results show the right winner. No shooter weapons are used as fight moves.

### Layer 7 — Capture + extras (only after Layers 0-6 work)
- MediaPipe Pose / Face + VRM capture pattern: use a phone camera to
  drive a pose in the lab (pattern from the Extra 3 work) — only as an
  optional lab tool, never as a requirement to play.
- Video viewer: the lab's local-video viewer (continuous playback,
  motion notes) stays a lab tool; it does not become a game mode.
- Photo mode: a clean screenshot / pose-freeze tool in lab and town
  (photo-mode *pattern* only).

### Layer 8 — Phone packaging + performance (last, on purpose)
- Unreal: touch interface (deliberately set, not left at None), virtual
  joysticks, mobile HUD scaling, reduced phone models (body-mesh-only
  path where the full model is too heavy — say so honestly).
- PWA: touch controls already in `pwa-equivalent-ui/`; test on a real
  phone, not only a desktop browser resized small.
- Test: wheel, lab, town and fight all usable by tap + drag on a real
  phone, with frame-rate recorded, not guessed.

## What is NOT wired in, and why (so nobody re-adds it by accident)
- Lyra Content / UI / textures into the PWA — UE-Only licence.
- Any commercial game's files, code, binaries or assets — ownership of a
  game does not transfer ownership of its code or assets.
- Leaked material, ROMs, or "GRE" extraction data — checked 2026-11-02,
  no such repo exists under that name, and leaked material is not wired in.
- Prisma 3D code — only its tap / rotate *pattern*, rebuilt originally.
- Any model file into a public repo — private / local only, always.
- Any Editor build, Fab claim, or live Unreal test — none was done on
  this VM, none is claimed here. The Editor machine's log is the only
  proof that counts.
- Full game animation files chased as downloads — template-first now.
  A clip that is not built from a template in this folder is not part
  of this delivery, and its absence is honest, not a gap to fake.
