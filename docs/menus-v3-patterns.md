# Physique Lab menus v3 — patterns + design system

Worker 1/3: pattern researcher + art hunter. Date: 2026-11-03.
Scope: this file is SPEC ONLY for builders. It does not push to any repo
and it does not change any other job's paths. The builders (other workers)
own the code; this file tells them exactly what to build, how big things
may be, and what art/code they are allowed to use.

## 0. The two rules that outrank everything in this file

1. **Art-led, game always visible.** Jay rejected the current menus
   2026-11-03 ~10:46 as ugly hand-tooled prototype CSS-box menus, and
   ~10:47 added that menus take up too much of the screen — the game
   must stay visible. So: the live scene / live model is the screen.
   Menus are slim, translucent, art-framed layers over it, never a
   full-screen wall of buttons.
2. **Pattern only for commercial games; real code only from open
   licences.** How real games do it is how studios do it in practice:
   engine samples + open libraries + own code. No shipped file, code,
   art, logo, mesh, texture, animation, or save from any closed
   commercial game (Fortnite, Sims 4, Skyrim, GTA V, Koikatsu, Genshin,
   Star Rail, SF6, Tekken 8, BG3, Cyberpunk 2077, Elden Ring, or any
   other commercial game) is lifted into Physique Lab — not even
   privately, and owning a game does not transfer copy permission.
   What IS pulled is listed in §8, each item with its source URL and
   the licence verified on its own page/repo at pull time. Anything
   not in §8 was not pulled and must not be claimed as pulled.

Lyra note (UE-Only): Jay's Lyra fork (mhvnsnt/Lyra) is an Unreal
sample under a UE-Only licence. Lyra Content stays in the Unreal
lane. The phone app (PWA) gets an equivalent menu flow rebuilt from
scratch in own web code — no Lyra file, widget, or asset copied into
the PWA. This worker did not clone or copy anything from the Lyra
fork; the Lyra flow below comes from the local teardown doc
(`teardown-fortnite-lyra.md`), which is itself a pattern study.

## 1. What was ugly — what v3 must never repeat

Read from the v2 shots in `~/workspace/immersive-menus-push/shots/`
(looked at to describe, NOT reused as art):

- `main-portrait.png`: a tall stack of flat, dark, thin-bordered
  boxes filling the whole height — Pause / Settings / Save buttons
  across the top, a "Home" heading, three full-width bars, a compass
  box, then two tall "No model yet" cards, then a bottom pill row
  that runs off the edge ("On sc…" cut off). No depth, no gradient,
  no picture framing, no live model visible. It reads as a settings
  form, not a game.
- The same flat-box language repeats across boot / select / fight /
  game-start shots: full-height lists, plain text bars, boxy cards.
- v3 fixes, in one line: **scene first, art-framed slim layers over
  it, model centre always clear** (§3). A panel that hides the model
  is a bug, not a style choice.

## 2. Sources read first (not redone from scratch)

- `~/workspace/teardown-collection-push/docs/teardown-collection.md`
- `teardown-fortnite-lyra.md`, `teardown-sims4.md`,
  `teardown-skyrim-se.md`, `teardown-gta-v.md`,
  `teardown-koikatsu-party.md`, `teardown-pattern-catalogue.md`
- `~/workspace/immersive-menus-push/docs/immersive-menus-2026-11-03.md`
  (the 24-menu v2 set this rebuild replaces visually)
- `~/workspace/scaling-wiring-push/stage/docs/scaling-wiring-2026-11-03.md`
  (the 8 scaling menus/labs v3 must also cover)

## 3. The screen-share rule — measured and binding on builders

The model/scene is the screen. Menus borrow space at the edges and
give it back. All numbers below are hard caps, not suggestions.

### 3.1 The cap, in plain words

- **In-game HUD: at most ~15% of portrait height, edges only.**
  Top edge + bottom edge combined. It fades away when idle and comes
  back on tap.
- **Settings / Save / Pause / inventory / journal / moves / studio
  panels: translucent sheets OVER the live scene, at most ~70% of
  portrait width, never covering the character's face or the model
  centre.** The scene stays visible behind them (slight dim/blur
  only). Closing returns instantly to the same scene, same model,
  same camera — no reload, no reset.
- **Character Select / Maker / Studio may take more room, but the
  live model must dominate** and controls stay a slim side or bottom
  strip.
- **Main menu / boot: live model scene first.** The menu is a slim
  column or strip at the side or bottom, and it can collapse down to
  icons only.
- **Buttons: phone-first touch targets, but compact** — icon plus a
  short label, grouped, in collapsible sections. Never a giant
  stacked list filling the portrait height.

### 3.2 Exact targets — portrait 390 × 844

- Viewport: 390 wide × 844 tall. 15% of height = 126 px. HUD budget:
  **top edge bar 56 px + bottom edge strip 64 px = 120 px (14.2%)**,
  inside the cap. Nothing else persistent.
- Top edge bar (56 px tall, full width): character name (short),
  one status line, pause button at the right. Status bars live here
  as slim 6 px bars, not tall rows.
- Bottom edge strip (64 px tall): at most 5 icon+short-label buttons
  (Play, Character, Studio, Save, Menu), each at least 44 × 44 px
  touch area, labels at most 2 short words.
- Auto-hide: after **4 seconds idle** (no tap, no drag), HUD fades
  to 0 opacity over **0.35 s**. Any tap brings it back instantly.
  The fade is a tween (§8, tween.js), not a jump-cut.
- Panels over the scene: **max width 273 px (70% of 390)**,
  anchored to the bottom edge OR the right edge, **max height
  440 px (52% of 844)**, content scrolls inside the panel — the
  panel never grows taller. Background: dark translucent
  (see §4 tokens), backdrop blur light, top edge of a bottom panel
  must stay **below the face zone**: the top 45% of the screen
  (0–380 px) is always clear of panels. If a panel's content needs
  the face zone, split it into a collapsible section instead.
- Model safe zone (never covered by any panel or HUD element except
  the 56 px top bar): **x 25%–75% (98–293 px), y 25%–70%
  (211–591 px)**. The camera frames the model so its face sits in
  the upper half of that zone.
- Main menu / boot: live scene fills 100%. Menu = a **bottom strip
  at most 112 px tall** OR a **right column at most 120 px wide**;
  expanded (tapped open) it may widen to **273 px** but must still
  leave the safe zone clear. Collapsed state = icons only, 56 px
  tall strip or 64 px wide column.
- Character Select / Maker / Studio: live model area at least **60%
  of the viewport area** (390 × 507 px or more). Controls = a
  bottom strip at most **96 px tall** or a side strip at most
  **88 px wide**. Character cards: at most 2 across, at most
  **300 px tall each**, in a strip the user can swipe — never a
  full-height card wall.
- Touch targets: **minimum 44 × 44 px**, gaps between targets at
  least **8 px**. Labels: short words only ("Play", "Save",
  "Studio", "Fight", "Back", "Close").

### 3.3 Exact targets — landscape 844 × 390

- Viewport: 844 wide × 390 tall. 15% of height = 58 px. A 44 px
  touch target does not fit twice, so the landscape rule is:
  **persistent HUD = one 44 px top bar only (11.3% of 390)** —
  name + pause + one status line. The bottom action strip appears
  on tap and **fades after 4 s idle**, like portrait. Persistent
  top + transient bottom together (88 px) are never both
  persistent.
- Panels over the scene: **max width 560 px (66% of 844)**,
  anchored right, **max height 300 px (77% of 390)**, and the model
  is framed in the left ~40% of the screen so the panel cannot
  cover it. Same face-zone rule: the model's face area (left
  half, upper half) stays clear.
- Main menu / boot landscape: menu = a **left column at most
  200 px wide**, collapsible to **64 px icons-only**. Scene fills
  the rest.
- Character Select / Maker / Studio landscape: model area at
  least **55% of viewport area**; controls = a right strip at most
  **120 px wide** or a bottom strip at most **72 px tall**.

### 3.4 Behaviour rules that go with the numbers

- **Close returns instantly** to the same scene/model/camera.
  Builders must snapshot camera + model + pose before opening a
  panel and restore them on close. A close that resets the camera
  fails acceptance.
- **Play keeps the SAME model.** Starting play, fighting, or
  opening Studio never swaps the character for a default.
- **No model = plain text card.** Exactly the words "No model yet"
  plus a "Load from this device" button. NO purple ghost, NO
  silhouette, NO other character's picture, NO AI-made figure,
  ever. This rule survived v2 and survives v3.
- **Live model background where loaded:** idle sway/breath always
  on; tap = poke; drag = orbit; pinch = zoom; double-tap = frame
  the model. These gestures work on the scene behind every panel
  except while a panel is being dragged itself.
- **One boot only.** No second boot screen, no boot inside a lab.
- **Debug in ONE collapsed section, closed by default**, per
  screen at most. Never the main view, never terminal-looking.
- **No headed/headless claim in v3 builder output.** The headed
  live check is done later by the main agent. Builders report
  code + sizes, not a browser claim.

## 4. Design system — builders must follow this, not invent their own

### 4.1 Repo art rule

**SVG only in the repo.** PNG binaries cannot be snapshot-pushed,
so builders must not claim PNGs were pushed. Every panel, frame,
icon, divider, and background in the repo is an **authored SVG**
(see §4.5 for the exact pieces) or a CSS gradient/shadow built from
the tokens below. If a PNG exists on a device, it stays on the
device; it is not repo art.

### 4.2 Colour / contrast tokens (dark, scene-friendly)

The scene behind menus is a live 3D model, often bright skin and
cloth against a dark room. Menus must read over both without
shouting. NOT terminal green-on-black.

| Token | Value | Use |
|---|---|---|
| `--pl-panel` | `rgba(16, 20, 28, 0.78)` | Panel fill over scene |
| `--pl-panel-solid` | `#141A24` | Panel fill where blur is off |
| `--pl-panel-edge` | `rgba(255,255,255,0.14)` | 1 px panel border |
| `--pl-panel-glow` | `rgba(120,170,255,0.18)` | Soft outer glow on focused panel |
| `--pl-text` | `#F2F4F8` | Main label text |
| `--pl-text-dim` | `rgba(242,244,248,0.68)` | Secondary labels, captions |
| `--pl-accent` | `#FFC46B` (warm gold) | Active tab, quest mark, primary button |
| `--pl-accent-ink` | `#241A08` | Text on gold buttons |
| `--pl-good` | `#7ED492` | Full/healthy bars, success lines |
| `--pl-warn` | `#FFB454` | Low bars (warn at 25), caution |
| `--pl-bad` | `#FF6B6B` | Critical bars (critical at 10), danger |
| `--pl-bar-track` | `rgba(255,255,255,0.16)` | Bar background |
| `--pl-scrim` | `rgba(8,10,16,0.35)` | Slight dim behind a panel, scene still visible |

Contrast rule: main labels on panels must read at a glance over a
bright model — white `#F2F4F8` on `rgba(16,20,28,0.78)` passes this
in practice; builders check every label against a light and a dark
model backdrop before shipping. Gold `#FFC46B` is for accents and
marks only, never for body text.

### 4.3 Typography scale (plain words, one family)

Family: **Noto Sans** (OFL, §8) with system sans as fallback
(`system-ui, sans-serif`). Never a terminal/mono font for labels.

| Role | Size / weight | Use |
|---|---|---|
| Screen title | 28 px / 700 | "Home", "Studio", "Fight" — one per screen, top of its panel only |
| Section heading | 18 px / 700 | "Team", "Moves", "Lights" |
| Label (buttons, cards) | 15 px / 600 | Button text, card names |
| Caption / hint | 12 px / 400, dim | "Tap a card", counts, dates |
| Numbers (bars, frames) | 13 px / 600, tabular | Health numbers, frame counts |

Line height 1.35 everywhere. No label in all-caps except the single
word "PAUSED" and quest marks.

### 4.4 Spacing, corners, translucency, depth

- Spacing scale (px): **4, 8, 12, 16, 24, 32**. Panel padding 16,
  card padding 12, button gap 8, section gap 24.
- Corner radius: panels **18 px**, cards **14 px**, buttons
  **12 px**, bars **3 px** (bars stay slim and square-ish),
  icon buttons **50%** (round).
- Panel depth (this is what makes it art-led, not flat):
  `box-shadow: 0 12px 32px rgba(0,0,0,0.45), inset 0 1px 0
  rgba(255,255,255,0.10)` plus a top-edge gradient highlight
  (light at top fading to transparent by 40% height). Flat
  coloured rectangles with no gradient, shadow, or edge highlight
  are banned — that was the v2 look.
- Panel translucency: **0.78 alpha** fill + backdrop blur
  (about 10 px) where the device supports it; solid fallback
  `#141A24` where it does not. Scrim behind panels at most
  **0.35 alpha** — the scene must stay visible, never blacked out.
- Focus state: 2 px gold `#FFC46B` outline + soft glow; the
  focused element also lifts 1 px (shadow grows). Pressed state:
  scale to **0.96** over **0.08 s** + fill darkens by 10%.
  Disabled state: 40% opacity, no press effect, with a plain
  hint ("Pick a character first") — never a dead button with no
  explanation.
- Motion: panel open/close **0.30 s ease-out** slide + fade;
  tab switch **0.20 s** fade; HUD fade **0.35 s**; camera blend
  **0.25–0.50 s** (never a jump-cut). All motion from §8 tween
  code or CSS transitions with the same timings; reduced-motion
  setting (in Settings) turns all of it into instant changes.

### 4.5 Authored SVG pieces builders must create (own art)

Builders author these as inline SVG / SVG files in the repo.
Shapes are simple geometry — no copied game art, no logos.

- **Panel frame:** rounded 18 px rectangle, vertical gradient
  (top `rgba(255,255,255,0.08)` → transparent at 40%), 1 px edge
  stroke `rgba(255,255,255,0.14)`, soft drop shadow. One frame
  reused by every panel.
- **Divider:** 1 px horizontal line, gradient transparent →
  `rgba(255,255,255,0.18)` → transparent, with a 4 px gold diamond
  at centre for section breaks.
- **Background wash (behind boot/main menu only):** large soft
  radial gradients (deep blue-grey top, warm gold glow low and
  off-centre) drawn as SVG, UNDER the live scene, never over it.
  It must never hide the model; if a model is loaded, the wash is
  barely visible behind it.
- **Bar frame:** slim rounded track with an inner fill gradient
  (light top edge, solid body) — bars look like glass tubes, not
  flat strips.
- **Quest mark:** gold diamond ◆ (a rotated square, 10 px) with a
  soft glow; pulses (scale 1.0 → 1.15, 1.2 s loop) only for the
  active quest. Other quests use a dim diamond, no pulse.
- **Corner ornaments (optional, small):** 12 px L-shaped corner
  ticks on the main menu panel only, gold at 50% opacity. If they
  clutter, drop them — clean beats fancy.

### 4.6 Icon set (named, described, own/simple geometry)

Use the pulled Lucide icons in §8 where they exist (stroke icons,
24 × 24 grid, 2 px stroke, current-colour). Where a pulled icon
does not exist, draw the same simple geometry — never copy any
game's icon art. Each icon is shown at **24 px** inside its
**44 px** touch target, with a short label beside or below it.

| Icon | Shape (plain description) | Used for |
|---|---|---|
| play | filled right-pointing triangle | Play, Start, Fight now |
| pause | two vertical bars | Pause |
| settings (gear) | circle with 8 short teeth around it | Settings |
| save | floppy-disk outline: rectangle with a small top slot | Save |
| user / users | circle head + half-round shoulders; two for team | Character, Team |
| map | folded-map outline with a dot | World map, Town |
| compass | circle with a needle diamond | Compass strip |
| smartphone | rounded rectangle with a small bottom bar | In-game phone |
| message-circle | round speech bubble with a tail | Messages, chat |
| camera | rectangle body with a small bump on top + lens circle | Photo, Camera |
| zap | lightning-bolt zigzag | Ability, special meter |
| heart | simple heart outline | Health, favourites |
| star | five-point star outline | Favourites, team stars |
| home (house) | house outline: roof + walls | Home / Main menu |
| x | two crossing lines | Close |
| check | single tick | Done, confirmed |
| chevron-down | one downward V | Collapsible section |
| rotate-cw | curved arrow going clockwise | Orbit / turn-around |
| move | four arrows out from a centre | Move / drag |
| sword | diagonal sword outline with cross-guard | Fight |

Icon rule: one icon + one short label per button. No icon-only
buttons except Close (x) and Pause, which are universal.

## 5. Pattern table — per influence

For EACH influence: what Physique Lab copies as PATTERN (layout,
size, placement, behaviour, in plain words) and what it builds
itself. Nothing below claims a commercial file, art, or code was
used. Full specs live in the teardown docs (§2); this table is the
builder-facing summary.

### 5.1 Elden Ring — minimal HUD, sparse menu, auto-fade

- **Copy as pattern:** almost nothing on screen while playing.
  HUD elements are small, at the edges, and fade out when idle;
  menus are sparse (few items, lots of empty scene around them).
  Death / retry returns you to a known spot with one button.
- **Build itself:** Physique Lab's HUD fade (§3.2: 4 s idle →
  0.35 s fade), the sparse panel layout (one panel at a time, max
  273 px wide portrait), and a plain "Try again" retry button on
  fight fail that restarts the same fight with the same team.
- **Do NOT copy:** any Elden Ring art, font, wording, boss, place,
  or story. The "first boss you may lose" shape from the v2 doc
  becomes our own plain practice fight, clearly labelled practice.

### 5.2 Skyrim SE — compass, three bars, four-part menu, favourites, journal, map

- **Copy as pattern:** a thin compass strip across the top centre
  (direction + place/quest markers by bearing, 120° visible);
  three slim bars (Health / Magic / Stamina, each 0–100, regen
  when idle); a menu in four parts (Spells/Moves, Skills, Items,
  Map) reached by edge buttons; a favourites shortlist (cap 8)
  for quick picks; a staged quest journal (one active quest at a
  time, stages in order); a world map where you can fast-travel
  ONLY to places you have already found (undiscovered places say
  "not found yet" in plain words).
- **Build itself:** our own compass strip (top bar, §3.2), our own
  three bars in the HUD, our own four tabs as a bottom/side strip
  of 4 icon+label buttons, our own journal data (title, stages,
  active marker ◆), our own map as a panel over the scene with
  tap-to-place custom markers. Skills improve by use (own skill
  list: body, movement, interaction — not Skyrim's 18).
- **Sizes:** compass strip inside the 56 px top bar (strip itself
  20 px tall); journal/map panels follow §3.2 panel caps.

### 5.3 GTA V story — minimap/GPS, phone, radial wheel, mission chains

- **Copy as pattern:** a small round rotating map in a corner
  (facing = up, blips for missions/contacts/shops, zoom 1×/2×/4×);
  a GPS line to a chosen waypoint with a distance readout
  ("320 m"); a phone inside the game (Contacts / Messages /
  Email / Camera as tabs in a small panel, unread dots);
  a hold-to-open radial wheel (hold 0.25 s, world slows to 0.25×,
  pick by angle, release to choose); mission chains (briefing →
  objectives in order → checkpoint retry → replay list).
- **Build itself:** our own circular minimap widget (max 120 px
  diameter portrait, bottom-left inside the HUD strip — it must
  NOT float over the model centre); our own phone panel (max
  273 px wide portrait, tabs across the top); our own 8-segment
  radial wheel for fight moves (see §5.5); our own mission data
  (title, giver, objectives, rewards as labels). Wanted heat in
  v2 becomes our own "attention" meter: it rises, cools, and
  clears — it is not a police system and uses no GTA wording.
- **Online is out of scope.** Story/solo patterns only.

### 5.4 Genshin / Star Rail — side nav, quest marks ◆, team of up to 4

- **Copy as pattern:** a slim side navigation (icons down one
  edge); quest marks ◆ on the map and compass for the active
  story step; a team of up to 4 characters picked on Character
  Select, with the team shown as a small portrait strip; menu
  characters idle live (gentle sway/breath) behind the menu.
- **Build itself:** our own side nav (portrait: bottom strip of
  icons; landscape: left column — side nav never covers the
  model centre); our own gold ◆ marks (§4.5); our own team strip
  (up to 4, favourites order §6, tap a portrait to switch the
  active character, others wait off-screen with a saved spot).
  Idle sway is our own animation on the loaded model, not a
  copied clip.

### 5.5 SF6 / Tekken 8 — fight HUD, 60 fps frame table, 8-action move wheel

- **Copy as pattern:** a clean fight HUD (two health bars top,
  timer centre, small portrait names); frame data shown as a
  table at 60 fps (1 frame = 16.7 ms) with three columns —
  Startup / Active / Recovery — in frames AND ms; a hold-to-open
  wheel with 8 actions (hold 0.25 s, pick by angle, release).
- **Build itself:** our own fight HUD inside the §3.2 caps
  (health bars as 6 px bars in the top bar area, timer as a
  number, not a big banner); our own frame table as a collapsible
  panel section (never the full screen); our own 8-action wheel
  (segments: Punch, Kick, Block, Dodge, Grab, Special 1,
  Special 2, Taunt — own move names, own numbers, labelled
  SAMPLE until a real move is measured on a loaded model).
  Fight starts with a live frame counter the player can start
  and stop.
- **Do NOT copy:** any fighter's moves, names, art, or frame data.
  Every number in our table is measured on our own models or
  labelled as a sample.

### 5.6 BG3 — maker-first, camp/hub, party bar, first goal gather party

- **Copy as pattern:** making a character is the FIRST big job,
  before the story; a camp/hub where party members idle and you
  walk up and talk to them; a party bar (portraits along an edge)
  showing who is with you; a first goal stated in plain words
  ("gather your party") that finishes in minutes, then free play.
- **Build itself:** our own Maker-first flow (boot → Maker →
  story, with "skip Maker, use a favourite" always offered);
  our own hub screen (live scene, party members idle, tap one to
  talk); our own party bar (bottom strip, up to 4 portraits);
  our own first goal (move, poke, jiggle, camera, save a pose —
  the scaling doc's five-step first goal) with a progress line,
  then free play. Tutorial is told inside the story in short
  steps (move, meet someone, small fight, reach a goal), never a
  separate manual.

### 5.7 Sims 4 — needs bars at edge, action queue, build panel

- **Copy as pattern:** needs as slim bars at an edge (Hunger,
  Energy, Fun, Friends, Hygiene, Comfort — 0–100, warn at 25,
  critical at 10); a small action queue strip (queued actions
  shown in order, tap one to cancel it); a build panel (catalogue
  by room/function, place an object, it stays where put).
- **Build itself:** our own needs bars collapsed to small icons
  at the HUD edge until tapped (tap expands them into a panel
  under §3.2 caps); our own queue strip (bottom edge, at most
  48 px tall, inside the HUD budget when shown, fading with the
  HUD); our own build view (one small lot first, catalogue of
  bed/table/chair/light/mirror/backdrop, wall-cutaway camera so
  you can see inside). One clock only (pause / 1× / 2× / 3×) that
  every system reads; no second clock anywhere.
- **Do NOT copy:** Sims characters, houses, object art, or names.
  Our lot and catalogue are own records (numbers + ids).

### 5.8 Koikatsu Party / Studio — workspace panel, three-light panel, pose library

- **Copy as pattern:** a Workspace panel that IS the scene (a
  list: characters, props, lights, cameras — if it is not in the
  list, it is not in the picture); a three-light panel in order
  Key → Fill → Rim (each with colour, strength, shadow on/off);
  a pose library (save a pose, reuse it on anyone); face kept
  separate from pose (face = its own set of sliders, saveable
  alone); a timeline with three curve kinds (smooth, straight,
  stepped = hard cut for camera cuts); saved camera slots.
- **Build itself:** our own Workspace as a slim side panel
  (landscape: right strip ≤ 120 px collapsed, ≤ 273 px open;
  portrait: bottom sheet under §3.2 caps) with rename, hide,
  duplicate, delete per item; our own light panel (three rows,
  Key first); our own pose library (name, character, source
  label REAL / RETARGETED / AUTHORED); our own face sliders
  (52 blend-shape sliders 0–1 from the scaling doc, own names);
  our own timeline strip (bottom, collapsible, never covering
  the model centre). Phone gestures throughout: tap = select,
  drag = orbit, pinch = zoom, two-finger drag = pan,
  double-tap = frame. No keyboard-only Studio feature.
- **Scope note:** Maker/Studio creative tools only. Adult
  interaction mechanics are out of scope for this pattern doc.

### 5.9 Lyra / Fortnite — menu → mode → load, locker

- **Copy as pattern:** boot → front menu → mode cards (pick what
  kind of session: solo / practice / showcase, each card with a
  name + 1–2 plain lines + tags) → lobby (character shown in a
  slow orbit, one big Start button, Start disabled until Ready)
  → play → pause stack (pause → settings → back → resume to the
  exact same lab/character/pose/camera). A "locker" = our
  Collection: characters, outfits, poses, props you own, in
  favourite order.
- **Build itself (PWA, own code):** our own mode cards as a
  horizontal swipe strip (never a full-screen grid wall); our
  own lobby record (mode + character + ready flag, survives a
  settings change); our own panel stack (only the top panel
  takes taps, panels below stay visible but dimmed); our own
  fixed-corner HUD contract (§3.2 corners, same in every lab);
  our own fading event feed (max 5 lines, fade after 4 s,
  newest first, never blocks taps on the model). Settings save
  immediately to the device and reload with the same values,
  plus a "Reset to defaults" button.
- **Unreal lane only:** any Common UI / Lyra-based equivalent is
  built in Jay's Lyra fork from engine samples, referencing only
  own content. Nothing from that lane is copied back into the PWA.

### 5.10 Cross-game rules builders must keep across all patterns

- One camera rig, one HUD shell, one quest/mission data shape,
  one clock, one panel stack. Labs do not invent their own
  corners, clocks, or cameras.
- State is the source of truth; the HUD only displays it. A
  button that changes the HUD without changing saved state is a
  stub and must not ship.
- Every pattern ships only with its data + its screen + a test,
  or it is not listed as done.

## 6. Menus and rules builders must keep (full list)

### 6.1 All 24 immersive menus (v2 set, v3 visuals)

Boot/Start, Main Menu (Home), Character Select, Studio/Maker,
Settings (panel), Save/Load (panel), Pause (panel), HUD,
Lab picker, Models, Collection/Library, Archive, About, Demos,
Drills/Practice, Life-sim (Daily life), Fight, Animation Library
(Moves), Expansion Layers, Game Start/Tutorial Sandbox, Video
Downloader (Video saver), Anatomy (Body), Anatomy Layers, Top Five.
Every one keeps its v2 function; v3 changes only the look, size,
and placement to §3–§4. None may become a full-screen button wall.

### 6.2 All 8 scaling menus/labs

Daily Life, Town & Quests, Relationships & Scenes, Pose & Photo
Studio, Soft Body & Motion, Face & Voice, Saves & Collection,
Add-ons & Worlds. Same §3–§4 rules. Vehicles stay HELD (scaling
doc direction 10: no vehicles unless Lyra already has them — it
does not, so no vehicle menu, no vehicle HUD).

### 6.3 Standing rules (non-negotiable)

- **ONE boot.** Favorites order everywhere: Adri, original
  Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy,
  Kasumi, Chun-li Summer. (v2 doc writes "Jessy 2.0"; same person.)
- **Lae'zel gate:** female by default, with a switch to futa
  mode. The futa switch does something ONLY when a real FUTA
  model file is actually loaded. It never substitutes another
  character's model, never shows a placeholder body, and when no
  FUTA file is loaded the switch shows plain "No model yet".
- **Live model background where loaded** (idle/breath, tap =
  poke, drag = orbit, pinch = zoom, double-tap = frame). Play
  keeps the SAME model.
- **No model = plain "No model yet" text card.** No purple
  ghost, no silhouette, no other character's picture, no AI
  figure, ever.
- **Plain simple label words.** No tech jargon on buttons.
- **Debug in ONE collapsed section, closed by default.**
- **Consent always visible** on relationship/scene screens
  (given / paused / withdrawn / not set) with a Stop button
  that always works; nothing romantic or touch-based goes ahead
  unless consent is "given" (scaling doc rule, kept).
- **No headed/headless claim** from builders (main agent checks
  later, headed).

## 7. Open / free art hunt — what was actually obtained

### 7.1 Kenney UI Pack — NOT obtained (stated plainly)

- Page checked 2026-11-03 by text fetch: Kenney UI Pack page
  (https://kenney.nl/assets/ui-pack) lists Licence CC0, 430
  files, tags button/panel/slider/interface. The page text
  exposes NO free direct zip link — only an All-in-1 bundle
  link (paid, itch.io) and a donation flow.
- A hashed direct zip URL from a third-party catalogue
  (kenney_ui-pack.zip) was tried once from this VM: it returned
  HTTP 200 but the body was an 18,526-byte HTML page, NOT a zip
  (the site's interstitial/donation page). The file was deleted
  from /tmp, not kept, not claimed.
- **Result: ZERO Kenney PNGs/SVGs are on disk for this job.**
  Builders must use the SVG system in §4. Do NOT list Kenney
  art as obtained, and do NOT claim Kenney PNGs were pushed.
  Kenney remains a lawful future option ONLY if a builder later
  downloads the pack through the site's own download flow on a
  machine where it works, verifies the zip (real zip, PNGs
  inside), and records the file list then. CC0 means no credit
  is required, but crediting "Kenney / kenney.nl" in About is
  good practice if it is ever used.

### 7.2 Fonts actually on this VM (verified, not copied into a repo)

Checked with `fc-list` 2026-11-03. These are system fonts on the
VM; builders bundle their own copy under the font's licence if
they ship one, or use the system stack. The two Noto Sans files
in §8 ARE copied into this job's pulled folder.

- **Noto Sans** (Regular + Bold present at
  `/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf` and
  `NotoSans-Bold.ttf`) — SIL Open Font License 1.1, per the
  `fonts-noto-core` copyright file on this VM ("This Font
  Software is licensed under the SIL Open Font License").
  Use as the v3 UI family (§4.3).
- **Liberation Sans** (Regular + Bold present) — SIL OFL 1.1
  per the `fonts-liberation` copyright file on this VM.
  Fallback family only.
- **DejaVu Sans** — permissive Bitstream Vera licence (plus
  public-domain DejaVu changes) per `fonts-dejavu-core`
  copyright. Fallback only; not the v3 family.

### 7.3 Art actually on disk for v3 (complete list)

See §8, "PULLED" rows. Nothing else is claimed. In particular:
no Kenney files, no commercial game art, no AI pictures, no
v2 screenshots reused as art (the v2 shots were only looked at
to describe what was ugly, §1).

## 8. PULLED CODE — real open pieces, verified at pull time

How studios do it, stated once, plainly: **closed commercial
games' techniques are rebuilt from open pieces + teardown specs
(engine samples + open libraries + own code) — no shipped file,
code, or art from a closed commercial game is lifted into the
repo.** Everything below is either (a) PULLED — a real file on
disk in this job's folder, with its licence — or (b) VERIFIED
REFERENCE — licence checked on its own page/repo, but no file
copied, because the piece is a structure/layout reference for
builders to rebuild in own PWA code. The two groups are kept
separate on purpose. Nothing in group (b) may be described as
"pulled code" by builders.

Pulled files live in:
`~/workspace/menus-v3-work/patterns/pulled/`
(js / icons / fonts subfolders). Builders copy from there into
the app with the licence notices kept beside the files.

### 8.1 PULLED — files on disk

| # | Piece | Source URL | Licence verified | What it does in Physique Lab | Disk path + check |
|---|---|---|---|---|---|
| P1 | tween.js 18.0.0 (min + full) | https://cdnjs.com/libraries/tween.js/18.0.0 — files https://cdnjs.cloudflare.com/ajax/libs/tween.js/18.0.0/Tween.min.js and .../Tween.js | MIT — cdnjs page states "MIT licensed" and links the SPDX MIT entry; the full file itself opens with the header "Tween.js - Licensed under the MIT license"; tweenjs GitHub org lists tween.js as MIT | Menu transitions, button press, panel slide/fade, camera blends (0.25–0.50 s), HUD fade (0.35 s), quest-mark pulse, minimap rotation smoothing. Builders drive ALL §4.4 motion through this (or CSS with identical timings) — no hand-rolled jump-cuts. Easing: Penner equations built into tween.js (Linear, Quadratic, Cubic, Quartic, etc.); use ease-out for panels, ease-in-out for camera. | `pulled/js/tween-18.0.0.js` (15,285 B, sha256 2f3c92ef…e91ae5b1b) and `pulled/js/tween-18.0.0.min.js` (8,323 B, sha256 3fac2b30…90bcbe02886a) — both verified as JavaScript by `file` on download |
| P2 | Lucide icons (stroke SVG set, 21 icons) | https://github.com/lucide-icons/lucide — licence ISC, confirmed on the repo's own Licence section and in independent licence records ("ISC License, Copyright © Lucide Contributors"; Feather-derived icons also MIT) | ISC (permissive, MIT-like; keep the ISC notice beside the icons) | The §4.6 icon set, drawn as 24 × 24 stroke SVGs: play, pause, settings, save, user, users, map, compass, smartphone, message-circle, camera, zap, heart, star, house, x, check, chevron-down, rotate-cw, move, sword. Shown at 24 px in 44 px targets with short labels. These are generic geometric icons, NOT any game's icon art. Note: the first fetch of `lu-home.svg` returned an HTML page, not an SVG — that file was deleted, not kept. Lucide renamed the icon to "house", so the pulled file is `lu-house.svg` (verified SVG). | `pulled/icons/lu-*.svg` (21 files) — every file verified as SVG by `file` and by its opening `<svg … viewBox="0 0 24 24"` tag on download |
| P3 | Noto Sans Regular + Bold | System copies from `/usr/share/fonts/truetype/noto/` on this VM; upstream Noto project under SIL OFL | SIL Open Font License 1.1 — verified in `/usr/share/doc/fonts-noto-core/copyright` on this VM | The §4.3 UI type family (titles 28/700 use Bold, labels 15/600 use Bold or Regular, captions 12/400 use Regular). Builders ship these two files (with the OFL notice) or fall back to system-ui. | `pulled/fonts/NotoSans-Regular.ttf` (512,672 B, sha256 89c3c497…d2909d) and `pulled/fonts/NotoSans-Bold.ttf` (515,752 B, sha256 e83493c9…a00a46e00272ac5) — both verified as TrueType font data by `file` |

### 8.2 VERIFIED REFERENCE — licence checked, no file copied

| Piece | Source URL | Licence verified | What builders take from it (rebuild, not copy) | What was NOT taken |
|---|---|---|---|---|
| Maaack Godot Game Template (structure) | https://github.com/Maaack/Godot-Game-Template — Godot Asset Library lists it as MIT | MIT — Asset Library entry ("License: MIT") and GitHub repo licence. Carve-outs found at the same time: the template's plugin logo is CC BY-NC-ND 4.0, the Godot logo CC BY 4.0, its font SIL OFL 1.1 — those assets are NOT MIT and are NOT used. | Menu structure ONLY: main menu → options menus → pause menu → credits, persistent settings, scene/level loader, loading screen. Builders rebuild this flow in own PWA code (§5.9). | No GDScript, no template scenes, no logos, no font files copied. |
| gohud (Godot 4.7+ HUD/UI kit) | https://github.com/thruthesky/gohud — its own SKILL.md states "license: MIT" | MIT (per the project's own skill doc) | HUD layout ideas ONLY: corner anchors, top/bottom edge bars, side bars, dialogs/sheets/drawers, HP/MP bars, quick slots, safe-area awareness. These map directly onto §3.2 (top 56 px bar, bottom 64 px strip, panels ≤ 273 px). | No GDScript classes copied into the PWA. Godot code cannot run in the PWA; the layout is rebuilt in own HTML/CSS/JS. |
| Godot 4 engine + UI system | https://github.com/godotengine/godot | MIT — GitHub reports MIT for godotengine/godot; engine docs ("Complying with licenses") require only that the licence text be included. | UI layout patterns: panel-over-scene layout, grouped settings (not dumped), anchored controls. Same rebuild-not-copy rule as gohud. | No engine code, no editor files. Physique Lab PWA stays web code; Godot is a reference for layout, not a dependency. |
| Three.js + examples (viewer/camera/orbit) | https://github.com/mrdoob/three.js — LICENSE file on master/dev | MIT — repo LICENSE text reads "The MIT License, Copyright © 2010-2026 three.js authors", permission to use/copy/modify/distribute with the notice kept. | The live 3D viewport itself: WebGL scene, orbit camera (drag = orbit, pinch = zoom, two-finger = pan, double-tap = frame), camera blends. The v2 immersive doc already records Three.js as the app's vendored viewer; builders REUSE that existing vendored copy (with its LICENSE beside it) — this job does not re-download or re-vendor it. Three.js examples are the reference for orbit-control behaviour. | No new Three.js file pulled by this job; no example art/models copied (examples' models are not used). |
| Unreal Common UI + Lyra UI flow | Jay's own fork mhvnsnt/Lyra (UE-Only) — flow studied via the local teardown doc, NOT by copying from the fork in this job | UE-Only (Epic sample licence) — Unreal lane only | Flow ONLY for the Unreal lane: menu stack (activatable panels, top panel takes input), mode → lobby → play, settings-as-panel, locker/collection flow. The PWA rebuilds the equivalent flow in own code (§5.9). | No Lyra Content, widget, asset, or code file copied into the PWA or into this folder. This worker did not clone the fork. |

### 8.3 What could NOT be verified or obtained — stated plainly

- **Kenney UI Pack PNGs/SVGs:** licence CC0 verified on the
  pack page, but NO files obtained (§7.1). Not pulled. Builders
  use §4 SVG instead.
- **A single "open easing library" beyond tween.js:** not needed
  — tween.js already contains the Penner easing equations, so no
  second easing file was pulled and none is claimed.
- **Material Design Icons (Google):** licence Apache 2.0 verified
  on Google's own Material Icons guide ("available under the
  Apache License Version 2.0") and the repo README — but NO
  Material SVG files were pulled, because the Lucide set (§8.1
  P2) already covers every icon in §4.6 and pulling a second
  overlapping set would only add weight. Builders who want a
  filled (non-stroke) variant may pull Material icons later
  under Apache 2.0 and must record the file list then; until
  then, Material icons are NOT in this job's pulled set.
- **Any closed commercial game as a code source:** not pulled,
  not listed, by design (§0). Genshin, Star Rail, SF6, Tekken 8,
  BG3, Cyberpunk 2077, Elden Ring, Skyrim, GTA V, Sims 4, and
  Koikatsu shipped builds appear in §5 as pattern influences
  only — their techniques arrive via the open pieces above plus
  the teardown specs, never as copied code.
- **Lyra fork files:** not accessed or copied in this job (§8.2).
  If the Unreal-lane builder needs Common UI, they work inside
  Jay's fork under its UE-Only licence and keep every Lyra file
  there.

### 8.4 Builder rules for pulled code

- Keep each licence notice beside the file it covers
  (MIT notice with tween.js, ISC notice with Lucide icons, OFL
  notice with Noto Sans). MIT/ISC/OFL all require the notice to
  travel with the work — dropping the notice breaks the licence
  even though the code is free.
- Do not re-licence pulled files as Physique Lab's own. Own code
  stays own; pulled code stays under its licence, credited in
  the About screen ("Uses tween.js (MIT), Lucide icons (ISC),
  Noto Sans (OFL)").
- If a pulled file is updated, record the new version + source
  URL + licence re-check here. A licence is verified at pull
  time; a later re-issue can change terms, so re-check before
  re-pulling.
- No pulled file may be committed to a public repo together
  with model files. Model files stay local/device-only, always.

## 9. Acceptance checklist for builders (v3 ships only if all pass)

1. Portrait 390 × 844: persistent HUD ≤ 120 px total; panels ≤
   273 px wide, ≤ 440 px tall, face zone (top 45%) clear, safe
   zone (§3.2) uncovered. Landscape 844 × 390: persistent HUD =
   44 px top bar only; panels ≤ 560 px wide, model framed left.
2. Live model visible on every screen where one is loaded;
   idle/breath moving; tap/drag/pinch/double-tap all work behind
   panels.
3. No model → exactly "No model yet" + load button. No ghost,
   no silhouette, no substitute picture anywhere (search the
   build for purple placeholder figures: zero allowed).
4. All 24 + 8 menus present, each opening as a §3 panel or strip,
   each closing back to the same scene/model/camera instantly.
5. One boot. Favorites order correct on every screen. Lae'zel
   futa switch gated on a real loaded FUTA file.
6. SVG art only in repo; no PNG claimed as pushed; panels show
   gradient + shadow + edge highlight (not flat boxes).
7. Typography/spacing/colour/tokens exactly §4; touch targets
   ≥ 44 × 44 px; labels plain words; debug in ONE collapsed
   section, closed by default.
8. Pulled code used only as §8 allows, licence notices kept,
   About credits list tween.js (MIT), Lucide (ISC), Noto Sans
   (OFL). No commercial game file/code/art in the tree
   (searchable: zero hits for commercial asset names).
9. No headed/headless claim in builder output — the main agent
   runs the headed live check later.

## 10. What this worker could not verify

- Live tap behaviour, real-phone rendering, and headed-browser
  appearance: NOT checked by this worker (no live browser in
  this role). The main agent's headed check is still owed.
- Whether the builders' implementation matches §3 pixel caps:
  NOT verified here — this file is the spec they build to, and
  §9 is the test list for whoever checks their work.
- Kenney download on another machine/network: the failure here
  (§7.1) is this VM + this page-fetch route, not proof the pack
  is unavailable everywhere. A future builder may retry through
  the site's own download flow and must verify the zip then.
- Maaack/gohud/Godot details beyond licence + structure: this
  worker verified licences and layout patterns, not every class
  or scene in those projects. Builders use them as structure
  references only (§8.2).
- Model-file readiness (which favourites have a loadable GLB
  today) was not re-checked in this job; the "No model yet"
  rule covers every not-loaded case regardless.
