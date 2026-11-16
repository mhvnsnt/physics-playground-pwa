# Teardown — Grand Theft Auto V, story mode (pattern-only, lawful route)

> **Scope and limits — read first.**
> This is a behaviour-pattern teardown written from public guides, not from
> game files. No commercial game file, code, art, audio, script, or
> leaked/ROM material was copied, extracted, or reproduced here. No GTA V
> asset, internal ID, mission script, or proprietary data structure is
> claimed. Everything below describes *what a player sees and does* in
> ordinary language, plus a generic pattern name and an own-code rebuild
> spec for Physique Lab. Anything not checkable from a public guide is
> marked **UNVERIFIED** — do not treat it as a fact about GTA V.
>
> **Private project, no purchase, no sign-in.** This doc is for a private,
> non-published Physique Lab rebuild of *patterns* (phone, minimap, wanted
> heat, character switch, weapon wheel, camera), not a clone of GTA V's
> city, story, characters, missions, or art. GTA Online is out of scope.
>
> **Physique Lab baseline used here (as supplied in the task):** a PWA with
> 24 labs including inspect / jiggle / softbody / face / morph / rig / mocap /
> moveset / fight / collection / touch / save / biomech / showcase /
> originalviewer / videodownloader; a main-menu lab with boot / main menu /
> character select / HUD / settings / save-load / pause; favourites Adri,
> original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi,
> Chun-li Summer; a Lyra UE 5.3 fork under a UE-Only licence, Unreal lane only.

## 1. Plain-language summary

GTA V story mode is a third-person / first-person open-city sandbox. In
plain words: you play as three different people, you can switch between
them whenever you are not locked in a mission, you drive and walk around a
big city and countryside, you take missions from markers on the map and
from phone messages, the police chase you when you break the law in front
of them, and your phone inside the game is a little computer for contacts,
messages, photos, and a web browser. The screen shows a small round map in
the corner, your health, your money, and how wanted you are.

## 2. How the system works, step by step

### 2.1 Main menu → story mode

1. **Main menu:** choose Story Mode (single-player) vs Online. This doc
   covers Story Mode only.
2. **Into the world:** you spawn as the current protagonist, in the world,
   with the HUD on. Pause (start/menu button, Esc on PC in public guides)
   opens the pause menu: map, game (save/load, mission replay in public
   guides), settings, and quit.
3. **Save:** public guides describe saving from the pause menu / game tab
   and via in-world save points. Exact save-point mechanics per platform
   are **UNVERIFIED** here and not needed for the pattern.

### 2.2 Character switch — the three-protagonist pattern

In plain words: three playable people share one world. You are only ever
one of them at a time, but the others keep living their lives while you
are away, so when you switch back they may be in the middle of something.

- **How you switch (public guides):** open the character-switch selector
  (a directional selector on the HUD in public descriptions), pick a
  protagonist, watch a short transition (camera rises / "switching"
  cover screen in public companion descriptions), then land as the new
  protagonist, wherever they are.
- **Each protagonist has (pattern level):** a distinct look, a distinct
  home/base area, a distinct special ability with its own meter, distinct
  contacts/missions, and a distinct HUD accent colour (public companion
  guides note the accent follows the protagonist).
- **Special abilities (public guides, pattern level only):**
  - One protagonist: time slows in gunfights (precision shooting).
  - One protagonist: time slows while driving (precise driving).
  - One protagonist: rage mode — more damage dealt, less damage taken,
    for a short time.
  In the rebuild these become three *ability templates* (slow-time-aim,
  slow-time-drive, damage-boost), not copies of GTA characters.
- **Mid-mission switching:** some missions involve two or three
  protagonists working as a team; the game switches between them, or lets
  the player switch, at scripted points. A protagonist's selector icon
  flashes red if they are in danger / need help, white if they have a
  strategic advantage (public guide wording). That flashing-icon signal
  is the pattern to copy: *teammate status at a glance*.
- **Data flow (generic):** `Protagonist { id, name, accent, ability,
  stats[8 skills], money, position, state } → ActiveProtagonist pointer →
  HUD + camera + phone contacts all rebind to the active one on switch.`
  The eight-skills-per-character count comes from public guides; the
  rebuild uses its own skill list (see §5).

### 2.3 In-world HUD — every element

From public guides (gtabase companion-style summaries and general
descriptions):

| HUD element | Plain meaning | Technical pattern |
|---|---|---|
| Minimap / radar (bottom-left, circular) | Small map around you, rotating so your facing direction is up; "N" = north; blips for missions, contacts, police, shops | Rotating local map: world → local transform, blips by type, zoom levels |
| Health bar (below minimap) | How hurt you are; below 50% it slowly refills back to 50% (public guides); empty = "wasted", respawn at hospital for a fee | Pool with partial regen floor (regen to 50%, not to full) |
| Armour bar (below minimap) | Extra protection that absorbs damage before health | Second pool, no regen, refilled by pickup/purchase |
| Special ability bar (below minimap) | How much special ability you have; drains while active, refills when you do skilful things | Meter: drain on use, charge on skilful actions |
| Money display | Cash on hand (and bank in the wider economy pattern) | Currency counter; changes animate, never silently jump |
| Wanted stars (top-right area in the generic pattern) | How hard the police are looking for you, 0–5 stars in story mode (public guides; some mods add a 6th — not base game) | Heat level 0–5 with search / cooldown phases |
| Weapon + ammo (bottom-right in the generic pattern) | Current weapon and bullets left | Equip readout, visible when a weapon is drawn |
| Vehicle info / speed, radio station | What you are driving, how fast, what station is on | Context readout, only while in a vehicle |
| Altimeter (over minimap) | Height, while flying or parachuting | Altitude readout, context-gated |
| Mission prompt / objective text | What to do next, in plain words, top area | Objective banner: current objective + key hint, dismissible |
| Character-switch selector icons | Who you can switch to, and their status (flashing red/white) | Teammate status strip, always available outside locked missions |

**Key HUD rule to copy:** the minimap is *the* navigation tool — missions,
police search areas, and waypoints all live on it, not only on the big
map. The big map is for planning; the minimap is for moment-to-moment
driving and escaping.

### 2.4 Wanted system — heat, search, cooldown

In plain words, step by step:

1. **Commit a crime in view of police / witnesses** → wanted level rises
   (stars appear). Higher stars = more, tougher responders (public
   guides: at 5 stars, helicopters and heavily armed units join).
2. **Escape the search area** (shown on the minimap) and stay out of
   officers' line of sight → the meter enters cooldown/search mode:
   police search where they last saw you.
3. **Stay hidden until cooldown ends** → stars clear, police stand down.
4. **Get caught / health empties while wanted** → "wasted" / "busted"
   outcome: respawn (hospital / police station in the generic pattern)
   with a fee, wanted level cleared.

*Technical pattern:* `Heat { level 0–5, state: Clear | Active |
Searching | Cooldown, lastSeenPosition, searchRadius, cooldownTimer }`.
Escalation is driven by *observed* crimes and by continuing crimes, not
by a timer alone. Hiding reduces the search radius over time; being seen
re-raises it. This is a generic pursuit-heat state machine, implementable
without any GTA data.

### 2.5 Missions — how you find and start them

Public guides list four overlapping routes, all worth copying as one
pattern:

1. **Map markers:** mission letters/icons on the big map and minimap.
   Walk/drive to the marker → prompt → mission starts. A flashing marker
   means you are close.
2. **Phone messages:** a contact texts you about a new mission; the
   mission appears as a waypoint (white in public guides' wording).
3. **Phone calls / contacts:** call a contact to request work.
4. **Pause menu → mission replay:** replay a completed mission from the
   game tab (public guides). In the rebuild this is "replay a completed
   lab scenario" — same pattern, own content.

Mission structure (generic): briefing → objectives in order → optional
mid-mission switch (see §2.2) → success/fail → reward (money, unlock,
new contacts/markers) → world returns to free roam. Fail = retry from
the mission start or last checkpoint, not from the title screen.

### 2.6 In-game phone — a phone inside the game

Open with the phone button (D-pad Up on console in public guides). The
phone is a small screen over the world (world keeps running in the
generic pattern — pausing is a rebuild choice, see §5).

Apps/tabs in the public-guide shape:

- **Contacts:** list of people you know; call or text them.
- **Messages:** inbox; unread marked (blue dot in public guides);
  messages can unlock missions/waypoints.
- **Email:** longer messages with mission/background info.
- **Internet:** an in-world web browser for in-world sites, shops, and
  news — *in-world only*, never the real internet. This is the pattern:
  a fake web inside the game.
- **Camera / photos:** take in-world photos (pattern: screenshot to
  collection).
- **Settings / extras:** phone wallpaper, quick actions — rebuild choice,
  keep minimal.

*Data flow:* `PhoneApp { Contacts[], Messages[], Emails[],
InWorldSites[] } → selecting a message with a mission payload →
creates Waypoint + Quest entry → minimap/big map update.`
No real phone number, real contact, or real website is involved.

### 2.7 Map — big map and waypoints

- **Big map (pause menu):** full city/countryside map, zoomable, with
  icons for missions, shops, contacts, properties, activities. Place a
  custom waypoint → a GPS route line appears on the minimap, guiding
  turn by turn (in the generic pattern, a polyline along roads; in a
  simple rebuild, a straight bearing line + distance readout is
  acceptable and must be labelled as such, not as road routing).
- **Minimap zoom:** zoom out for a larger local area (D-pad Down in
  public guides). Rotation: facing direction always up.
- **Blip colours (pattern):** each blip type has a fixed colour/icon so
  the player learns "green = story mission" style reading at a glance.
  Exact GTA blip colours are not reproduced here; the rebuild defines
  its own legend and shows it on the map screen.

### 2.8 Weapon wheel + camera

- **Weapon wheel:** hold the weapon button (L1/LB on console in public
  guides) → a radial wheel of weapon classes appears, world slows (not
  fully pauses, in the generic pattern); right stick picks a class,
  D-pad steps within a class; release to equip. This is a *radial quick
  pick* pattern — copy the interaction, not the weapon list.
- **Camera:** third person by default; first person available (public
  guides: game played from either view). On foot: over-shoulder style
  follow camera. In a vehicle: chase camera behind the vehicle, with a
  look-around option. Camera behaviour: smooth follow, collision push-in
  (same rule as the Skyrim rig), and a switch transition, not a hard cut,
  where feasible.

### 2.9 Money / economy (pattern level)

Cash on hand + bank balance; earn from missions and activities; spend
on weapons, vehicles, clothes, properties in the generic pattern. The
rebuild needs only: earn → balance → spend → balance, with a transaction
log line per change ("Mission reward +$500" style, own numbers). No
real-money or GTA Online economy is in scope.

## 3. What Physique Lab already has

Mapped from the supplied baseline only:

- **Already has:** main-menu lab (boot, menu, character select, HUD,
  settings, save-load, pause); character select that can become the
  switch selector; collection lab (ownership = phone contacts/items
  analogue); save lab (save/load = pause-menu game tab analogue); touch
  lab (phone interaction — directly relevant to the in-game phone);
  fight / moveset / mocap labs (combat and movement actions); showcase
  (presenting a character/world).
- **Already has, in pattern terms:** a HUD concept, pause, settings, and
  a phone-first touch interaction model — so the GTA patterns are
  extensions, especially the phone-as-UI idea, which fits a phone app
  unusually well.

## 4. What is missing (for a GTA-like sandbox layer)

1. **No multi-protagonist switch** (active-character pointer + per-character
   money, ability, contacts, HUD accent, and "where are they now" state).
2. **No rotating minimap** with blips, zoom, search areas, and GPS routes.
3. **No wanted/heat state machine** (levels, search, cooldown, busted/
   wasted outcomes).
4. **No in-game phone** (contacts, messages, email, in-world internet,
   camera) that creates waypoints/quests.
5. **No weapon wheel** (radial quick pick with world-slow).
6. **No mission system** (markers + messages + replay) with success/fail/
   retry and rewards.
7. **No partial-regen health + armour pools** (regen-to-50% floor rule)
   and no special-ability meter charged by skilful actions.
8. **No vehicle camera / vehicle HUD** (speed, vehicle state) — even in a
   simplified on-foot-first rebuild, the camera/HUD split for "in vehicle"
   vs "on foot" is missing.

## 5. Own-code rebuild spec — no dead stubs

Rule: implement fully in one lab, with data + screen + test, or do not
list it as done. A phone screen with no messages behind it, or stars
that never change, counts as a stub and must not ship.

### Pattern G1 — Protagonist Switch
- **Pattern name:** Active-protagonist pointer with ambient off-screen state.
- **Parameters:** protagonists: 3 slots (own characters — e.g. three
  favourites, not GTA characters); each has {name, accentColour, ability,
  money, position, status: Free | InDanger | Advantage}; switch
  transition 1.0 s cover (fade + "switching" label, no fake loading bar
  that fills without work); switch blocked during locked missions.
- **Behaviour:** switch → save outgoing protagonist's position/state →
  load incoming protagonist's position/state → HUD accent, money, ability
  bar, and phone contacts rebind → camera moves to incoming protagonist.
  Off-screen protagonists advance a simple ambient state (position drifts
  to a nearby "hangout" point, status updates) — implemented as a timer
  tick, not as simulated full gameplay.
- **Maps to:** main-menu lab character select (becomes the switcher) +
  save lab (per-protagonist state) + touch lab (tap a portrait to switch).
  Test: switch A→B→A, money and position of each are exactly preserved.

### Pattern G2 — Rotating Minimap + Big Map + GPS Route
- **Pattern name:** Rotating local map with blips and waypoint routing.
- **Parameters:** minimap radius (default 150 m in-world units), zoom
  levels [1×, 2×, 4×], blip types {mission, contact, shop, police,
  custom, player} each with own icon+colour + a legend shown on the big
  map; GPS route = polyline, recomputed on waypoint change.
- **Behaviour:** minimap rotates so facing = up; blips positioned by
  world→local transform, clipped to the circle; custom waypoint → route
  line + distance readout ("320 m"); reaching the waypoint clears it
  with a chime/banner. Big map: pan/zoom, tap to place waypoint, tap a
  blip for its detail card.
- **Maps to:** main-menu lab HUD + showcase (world view). Phone: minimap
  is a native-feeling circular widget, big map is a full-screen sheet.
  Test: drive/walk a route, minimap rotation matches heading within 5°.

### Pattern G3 — Wanted / Heat State Machine
- **Pattern name:** Observed-crime heat with search and cooldown.
- **Parameters:** levels 0–5; search radius per level (e.g. L1 60 m,
  L2 100 m, L3 160 m, L4 240 m, L5 350 m — own numbers, tunable);
  cooldown per level (e.g. 20 s + 15 s × level while unseen);
  fee on busted/wasted (e.g. 5% of cash, min 50, own numbers).
- **Behaviour:** observed crime → level = f(crime severity, current
  level); leaving the search circle + staying unseen → Searching →
  Cooldown → Clear; being seen resets cooldown and re-centres the
  search circle on the new sighting; health empty while wanted →
  Wasted outcome (fee, respawn at save point, heat cleared); surrender/
  caught state → Busted outcome (same fee pattern, own wording).
  Heat UI: stars fill per level, flash during Searching, grey during
  Cooldown. Every transition logs one line in the debug section only
  (collapsed by default — see the clean-UI note in §6).
- **Maps to:** fight lab (crime/damage events feed heat) + main-menu lab
  HUD (stars) + save lab (respawn/fee). Test: scripted sequence
  crime → flee → hide → clear, asserting each state in order.

### Pattern G4 — In-Game Phone
- **Pattern name:** Diegetic phone (phone as in-world device UI).
- **Parameters:** apps [Contacts, Messages, Email, InWorldWeb, Camera];
  unread badge count; message payload types {text, missionOffer,
  waypoint}; in-world sites: own fictional pages only (shops, news,
  activities), never real URLs.
- **Behaviour:** open phone → world slows to 20% (rebuild choice, keeps
  urgency without full pause) or pauses — pick one, document it, test
  it; unread message → badge + minimap waypoint on open; accepting a
  missionOffer creates a quest + marker (Pattern G6); camera app saves
  the photo to the collection lab. Phone uses the *same* touch patterns
  as the real phone app (tap, scroll, back) so it feels native.
- **Maps to:** touch lab (phone UI) + collection lab (photos, contacts)
  + save lab (messages persist). Test: receive → read → accept → marker
  appears, end-to-end, with no other content.

### Pattern G5 — Weapon Wheel (Radial Quick Pick)
- **Pattern name:** Hold-to-open radial picker with world-slow.
- **Parameters:** classes [Melee, Handgun, Rifle, Heavy, Thrown] — own
  item list, not GTA's; hold time to open 0.25 s; world time scale while
  open 0.25×; selection by angle (stick or drag on phone).
- **Behaviour:** hold → wheel appears, world slows → drag/tilt to a
  segment → step within class with left/right taps → release to equip →
  HUD weapon readout updates, ammo counter shows. Cancel = release on
  empty centre or press back.
- **Maps to:** fight lab (weapon data) + touch lab (phone: hold a weapon
  button, drag radially, release). Test: every segment selectable by
  angle, and releasing outside a segment cancels without changing weapon.

### Pattern G6 — Missions: Markers, Messages, Replay
- **Pattern name:** Objective-chain missions with fail/retry and replay.
- **Parameters:** mission = {title, giver, objectives[], rewards{money,
  unlocks[]}, failConditions[]}; objective = {text, condition, hint};
  checkpoint per objective (auto-save state at each objective start).
- **Behaviour:** start via marker, message, call, or replay list →
  briefing banner → objectives in order, minimap markers move per
  objective → success → reward + unlock + new markers/messages →
  fail → "retry from checkpoint" (default) or "quit mission" (returns
  to free roam, mission stays available). Completed missions appear in
  the replay list with their best result (own stats: time, damage
  taken — not GTA's medal system).
- **Maps to:** moveset/fight labs (objective actions) + save lab
  (checkpoints, replay list) + main-menu lab (mission list screen).

### Pattern G7 — Health (Regen-to-Floor) + Armour + Ability Meter
- **Pattern name:** Partial-regen pool, absorb pool, skill-charged meter.
- **Parameters:** health max 100, regen floor 50, regen rate 2/s after
  5 s without damage; armour max 100, no regen, absorbs 100% until empty
  then health takes over; ability meter 0–100, drain rate per ability
  (own per-ability numbers), charge: +5 per skilful action (clean hit,
  clean turn, headshot-equivalent in own combat — defined in fight lab).
- **Behaviour:** damage → armour first, then health; health below floor
  → regen to floor only; ability active → drain, effects applied (see
  ability templates in §2.2); ability empty → auto-deactivate with a
  banner. All three bars sit below the minimap, in that order.
- **Maps to:** fight lab (damage/armour) + biomech lab (ability effects)
  + main-menu lab HUD. Test: damage to 20 → idle → health returns to
  exactly 50 and stops.

### Pattern G8 — On-Foot / In-Vehicle Camera + Vehicle HUD
- **Pattern name:** Context camera (foot vs vehicle) with shared rig.
- **Parameters:** foot camera = Pattern S7 third-person rig; vehicle
  camera = chase distance (default 6 units), height (2 units), FOV
  widening with speed (+10° at top speed, tunable); vehicle HUD = speed
  number + vehicle state (damaged / intact) + radio-equivalent label
  (own audio label, no real station).
- **Behaviour:** entering a vehicle switches camera + HUD context
  smoothly (0.3 s blend); exiting restores foot camera/HUD; speed
  readout updates every frame from vehicle velocity; vehicle damage
  state changes the HUD tint (normal → amber → red).
- **Maps to:** originalviewer lab (shared rig from Pattern S7 — reuse it,
  do not build a second camera) + moveset lab (enter/exit actions).

## 6. Presentation note (applies to both rebuilds)

Per the standing clean-professional-UI rule recorded 2026-11-03: the
player-facing view must look clean and professional, like an industry
game UI — never like a terminal or script log. Debug/technical detail
(numbers, state-machine logs, heat transitions) goes in **one collapsed
section, closed by default**, never as the main view. This applies to
every pattern above: HUD, phone, map, and mission screens show the clean
view first; the debug section is opt-in.

## 7. What was NOT verified — do not invent

- Exact GTA V pause-menu tab order, phone app list, or key/button per
  action beyond the public-guide shapes cited (D-pad Up = phone,
  L1/LB hold = weapon wheel, D-pad Down = minimap zoom). Other bindings
  are rebuild choices.
- Exact wanted-level responder composition per star, exact search/
  cooldown durations, exact money fees, or exact skill lists in GTA V.
  All numbers in §5 are **our own tunable defaults**.
- GTA Online systems, heists as a multiplayer mode, or any GTA V
  internal data, script, or file format — deliberately not researched
  and not used.
- Whether a feature differs between original / expanded / enhanced
  editions. Edition differences are out of scope for the rebuild.

## Sources (public, text only)

- GTA V features guide (public guide): three protagonists, HUD layout
  (bars below radar/minimap), health regen to 50%, weapon wheel, views.
  https://www.gtabase.com/articles/grand-theft-auto-v/gta-5-features-guide-gameplay-hud-combat-money
- General public descriptions of GTA V (open world, three protagonists,
  wanted meter, health regen, hospital respawn, character-switch
  selector with flashing status) — pattern-level summaries, no game
  text or data reproduced.
