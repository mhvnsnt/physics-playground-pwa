# Physique Lab — Menu Organization (LANDED 2026-11-03)

**Landed in mhvnsnt/physics-playground-pwa, cache v40.** Code: `lab/lab-menus-organized.js`, registered as Lab lab `menusorganized` (last in `Lab.order`, after `scalingplatform`; `index.html` loads it last; `sw.js` caches it). Doc: this file. This landing supersedes the staging header in the original text below ("staging only, NOT pushed").

**Honest scope of this landing:** this is the organized-menu *structure* — 8 screens (Character Select, Maker, Animation Library, Pose Library, Wardrobe, Emotes, Collection, Saves) with search, tabs, filters, favourites, recent, sort, preview and named saved sets, in `LabMenus` (mount with `<div id="lab-menus">`). Preview figures in this file are labelled stand-ins (CSS idle breathing/sway), NOT real 3D renders — wiring a real 3D viewer is still the next step and is not claimed here. **Separately, Jay rejected hand-tooled prototype menus on 2026-11-03 (~10:46–10:47) as ugly and too screen-filling, and a menu rebuild v3 job is running** for art-led, minimal-overlay menus over the live scene (HUD at edges only, game/model always visible). Do not present this organized-menus lab as that final art-led menu — it is the structure/spec layer that v3 rebuilds from.

**Favourite status, updated 2026-11-03 (no-lazy-label rule):** the character notes in `lab-menus-organized.js` were corrected at landing — Adri, Qhala and Jessy 2.0 are NOT "no model file": their files are on disk and their portrait/pose sets are rendered (see `docs/portraits-library.md`); this menu still shows the labelled stand-in until a real 3D viewer is wired. Kasumi, Melanie Hazelton and Chun-li Summer have files on device 2026-11-03 (see portraits doc) but are not yet loaded/linked in this menu — load + render + link is queued, not done. Daldri (https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/) and Conduit (https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/) are download-queued/in-progress via parent live-browser delegation, one file at a time — temporary status with exact URL, source and next step, never a bare "no model" label.

**Animation library note:** the animation library itself was already landed at 214157fd (cache v34) — `lab/lab-animation-library.js`, `lab/lab-animlib.js`, `content/animation-library.json`, `docs/animation-library.md` — and is NOT re-pushed here. This menu lab's generic animation/pose/emote names are its own spec data, not that measured library.

---

## Original staging text (kept below; its "staging only" header is superseded by the landed note above)

# Physique Lab — Menu Organization

**Plain words first. Private use only. Staging only — this has NOT been pushed to the repo.**

This is our own organization, built from *patterns* — how top games sort things — not from
their files, art, or code. Nothing here was copied, pulled apart, or taken from a protected
game file. No paid purchase was made for this work. Research was public web search and
page text only, on 2026-11-03.

## The one idea that runs through every screen

Every screen works the same way, so Jay never has to relearn it:

1. **Pick something on the left / in the grid.**
2. **See it move on the right / in the big preview.** If the real model file is here, the
   preview moves. If it is not here yet, the card says so in plain words and shows a still
   portrait instead — it never pretends a missing model is moving.
3. **Star it, search it, or save it as a set.** A star means "I like this one thing."
   A saved set (a loadout) means "this whole look + pose + move, together, with a name I chose."
4. **Recent comes first when you come back.** The last things you used sit at the top of
   Recent, so you do not have to hunt for them again.

That is it. No hand-tooled words-and-boxes menus: every card is a picture first, with
words underneath, big tap targets for a phone, and one clear button that says what it does
("Use this", "Save this set", "Back").

## How things are named — so you can find them again

Every clip, pose, and outfit follows the same naming shape:

> **What it is — Where / Style — Feeling — Number**

Examples (our own names, not any game's names):

- Animation: `Wave — Right hand — Friendly — 01`
- Animation: `Idle — Breathing — Calm — 01`
- Pose: `Sit — Chair — Relaxed — 01`
- Pose: `Stand — Hands on hips — Confident — 01`
- Outfit: `Outfit — Summer — Casual — 01`
- Emote: `Emote — Wave hello — Friendly — 01`
- Saved set: `My set — Kiriko — Summer — Wave — 01` (character + outfit + move, in that order)

Why this shape: you can read the first word and know what kind of thing it is, read the
middle and know the style or feeling, and the number lets you keep two similar ones apart
without renaming the first one. Search looks at every word in the name, plus its tags.

## Shared tools on every screen

These appear on *every* screen, in the same place:

- **Search box** — type any word from the name or a tag. Results update as you type.
- **Favourites (star)** — tap the star on any card. A "Favourites" tab on that screen shows
  only starred things. Favourites are per screen, so a favourite pose does not clutter
  your favourite outfits.
- **Recent** — the last 12 things you opened or used on that screen, newest first.
  Recent is stored on your own device only (see Saves).
- **Filters** — plain-word chips you can tap on and off, for example: All, Favourites,
  Recent, plus that screen's own groups (see each screen below). Only one extra rule:
  filters never hide the fact that something is missing — a card for a missing model
  stays visible, labelled "Not here yet", instead of silently vanishing.
- **Sort** — Name A–Z, Newest first, Most used first.
- **Preview** — the big area on the right (phone: below the grid). It shows the name,
  what it goes with, and one honest status line:
  - `Moving preview — stand-in figure` when a model file exists on disk but this staging
    page is not rendering the real 3D file, OR
  - `Still portrait only — no model file here yet` when no model file was verified here.
- **Loadouts / saved sets** — anywhere a full look can be saved, the button is always
  "Save this set", it always asks for a name you choose, and it always lands in Saves.
  Loading a set puts every part back at once: character, outfit, pose or animation, and emote.

## What the top games taught us (pattern only, in plain words)

### Fortnite / Lyra (Unreal sample game)
- One place called the Locker holds everything you own, split into clear sections:
  Character first (outfit, back piece, tool, glider), then Emotes, then Wraps, then Lobby extras.
- Inside a section, a sort/filter menu narrows by type and style (for example, emotes split
  into dances, greetings, and toys). You can star single items as favourites.
- The big lesson we took: **a named saved set**. You dress the character, pick "Save
  Character", choose an empty slot, give it a name you will remember, and the whole look
  comes back in one tap. Favourites are for single items; saved sets are for whole looks.
  Do not mix those two up.
- From Lyra itself, the sample-game lesson is structural, not visual: characters are built
  from swappable parts, and the menu that picks them should be separate from the game
  itself, so picking never breaks playing.

### The Sims 4 — Create a Sim (Maker) and the Gallery
- The maker is split by body part and by job: face, hair, body shape, then clothes.
  Clothes are split by *when you wear them*: Everyday, Formal, Sport, Sleep, Party, Swim.
  You can keep more than one outfit inside each of those groups (Outfit 1, 2, 3…).
- Tapping the clothing on the character opens the same menu as tapping the list — the
  character *is* the menu. Filters sort by pack and by clothing type.
- Saved Sims and outfits go to a Library / Gallery: a named thing you can bring back,
  share, or load onto a different Sim, with search and filters for what is popular or newest.
- Lesson we took: **outfits live in groups by occasion, and a character can hold several
  outfits per group**. Also: always let the player tap the character itself to change
  what it is wearing.

### Skyrim Special Edition
- The base game keeps it brutally simple: one Items list, filtered by kind —
  All, Weapons, Clothes (Apparel), Potions, Food, Books, Keys, Misc.
- Favourites are the real hero here: mark anything with one key, then open a short
  favourites list in play and jump straight to it, or pin it to a number key (1–8) for
  instant use. Community outfit tools add the missing piece: named outfit baskets/slots
  (up to a set number) that swap a whole outfit in one go, and a live preview of the
  outfit on the character before you wear it.
- Lesson we took: **favourites must work in play, not just in a menu**, and an outfit
  should be one named thing you swap whole, not six separate pieces you hunt for.

### GTA V
- One quick menu (the Interaction Menu) holds: change outfit, change walk style, change
  action/emote, and quick tools. Saved outfits live at home / in a clothes shop, and the
  quick menu only offers outfits you have already saved — it never offers to build a new
  outfit from scratch in the middle of play.
- Emotes sit under Style → Action, grouped in plain groups: greetings, taunts, feelings.
  Community character tools add what the base game lacks: a character list A–Z with live
  search, filters by kind, Recent, Quick Switch, Random, and saved character profiles
  (character + outfit + face + walk + mood together).
- Lesson we took: **a quick menu for "use it now" and a full menu for "build it" are
  two different jobs**. Physique Lab keeps both: a small quick bar on the main screen,
  and these full screens for building and saving.

### Koikatsu Party — Maker and Studio
- Two separate rooms: the Maker builds a character (face, body shape, hair, clothes,
  personality, voice), and the Studio stages a scene (bring characters in, pose them,
  set faces, add props and lights, animate, move the camera).
- In Studio, you pick a character from the workspace list, open Anim, browse animation
  categories until you find a pose you like, then fine-tune joints and hands by hand.
  Poses, faces, and animations are browsed by category first, not by scrolling one long list.
  Finished characters are saved as a file/card you can load again later.
- Lesson we took: **Maker and Studio are different screens, and poses are browsed by
  category, then fine-tuned**. Physique Lab follows that split exactly: Maker builds,
  Pose Library and Animation Library stage and move.

### Street Fighter 6
- Character Select shows the fighter big, and a small tab on that same screen switches
  Outfit (Outfit 1, Outfit 2…) and Colour (Colour 1, 2, 3…) for that fighter only.
  Outfits are whole sets — you do not mix parts from two outfits — and colours are
  numbered, so "Outfit 2, Colour 3" always means the same look.
- Lesson we took: **outfit + colour is chosen on the character screen itself**, as a
  numbered pair, and the name of the look should always say both parts.

### Tekken 8
- Customization is its own top-level menu, split three ways: Character (how a fighter
  looks), Player (health bars, titles — the frame around play), and Shop.
- Inside Character, you pick a fighter, then a numbered slot (presets/slots per fighter),
  then either a whole-body preset or single parts: Head, Glasses, Face extras, Upper body,
  Lower body, Shoes, plus that fighter's special items. Colours use full sliders, not
  just preset swatches. Saved presets can be switched right on the Character Select
  screen, without going back into the full editor.
- Lesson we took: **numbered slots per character, whole-body presets first, single
  parts second, and let a saved preset be picked from Character Select**. That is why
  Physique Lab's Character Select shows your saved sets for that character under her card.

### Baldur's Gate 3
- Character creation is a long, careful maker: race, body type, face, hair, voice, and
  background, all previewed live. After that, what a character wears is split into two
  wardrobes that never fight each other: armour (what you fight in) and camp clothes
  (what you relax in). You swap between those two sets, and a stored outfit can be kept
  for a special moment even when it is not currently worn.
- Saves are the safety net: named saves, quick saves, and autosaves, and a character who
  leaves the party is parked in a wardrobe (a named holding place) so they are not lost.
- Lesson we took: **keep "fighting look" and "relaxing look" as two separate saved sets
  per character**, and never delete a character — park them where you can bring them back.

### Cyberpunk 2077
- The Wardrobe is the transmog idea done cleanly: how you *look* is separate from how
  strong your gear is. You build up to six named outfits from clothes you own (head,
  face, upper body, lower body), and you can switch outfits from the Inventory screen
  without going back to a wardrobe in the world.
- Photo Mode is the pose library done cleanly: poses and facial expressions are browsed
  as searchable cards, grouped by category, and you can try an outfit on just for the
  photo without changing what you really wear.
- Lesson we took: **look is separate from stats/power, outfits are a short named list
  you can switch anywhere, and Photo Mode tries things on temporarily** — try-on never
  overwrites a saved outfit unless you press Save.

## The Physique Lab screens

There are 8 screens. The order below is the order a person uses them: pick who, build
her, move her, pose her, dress her, give her a quick gesture, look at everything you own,
then save it all.

### 1. Character Select — "Who do I want to play with?"
- **What you see:** a grid of character cards, big picture first, name underneath,
  one honest status line per card.
- **Tabs:** All | Favourites | Recent | Not here yet
  - "Not here yet" is deliberate: it shows characters whose model file was not verified
    in this staging folder, so Jay can see what is still missing instead of wondering
    where it went.
- **Filters:** Favourites only, Has model here, Portrait only, plus tags (for example:
  Favourite, Thick, Original character, Game character, Animal-like).
- **Search:** by name or tag.
- **Sort:** Name A–Z | Favourites first | Recently used first.
- **Preview:** tap a card and the big preview shows her. If her model file exists, the
  mini figure moves (idle breathing and gentle sway — a stand-in, labelled as such).
  If not, a still portrait shows and the label reads "Still portrait only — no model
  file here yet". Tapping the character itself also opens her saved sets (Tekken pattern).
- **Under each card:** her saved sets for quick loading, and buttons: "Use this
  character", "Open in Maker", star.
- **From here you can go to:** Maker, Wardrobe, Animation Library, Pose Library, Emotes.

### 2. Maker — "Build or change a character"
- **What you see:** the character in the middle, part lists on the side — the Sims /
  Koikatsu pattern, in our own words.
- **Tabs (in build order):** Body | Face | Hair | Skin | Clothes | Extras | Physics
  - Body: overall shape sliders (the shape system each model already has — we do not
    invent new shapes here, we expose the ones the file carries).
  - Face: eyes, mouth, expression starting point.
  - Hair: style and colour.
  - Skin: skin tone / base look.
  - Clothes: jump straight to Wardrobe for this character, or pick a whole outfit.
  - Extras: small add-ons (glasses, hats, and similar — only where the model has them).
  - Physics: jiggle / softness settings, shown as plain words (Soft, Medium, Firm) with
    a note that changes here are suggestions to try, never silently applied to a saved
    profile.
- **Filters:** by part kind; a "Show only parts this character has" switch, so you never
  stare at an empty list for a part she does not carry.
- **Search:** by part name.
- **Preview:** live — change a slider and the preview moves with it. First showing of a
  character may be a still standing pose; after that, she idles and breathes.
- **Save:** "Save as new character version" (asks for a name) or "Save over this version"
  (asks you to confirm). Every saved version lands in Saves and in Collection.

### 3. Animation Library — "How does she move?"
- **What you see:** a grid of moving cards. Each card plays its move on a loop in miniature.
- **Categories (tabs):** All | Idle | Walk & Move | Greet | Dance | Playful | Calm | Work & Action
- **Filters:** Favourites only | Has model here | Loop (repeats) vs One-shot (plays once)
  | Length: Short / Medium / Long.
- **Search:** by any word in the name or tags (for example "wave", "calm", "sit").
- **Sort:** Name A–Z | Newest first | Most used first.
- **Preview:** the big preview plays the full clip, with Play, Pause, Loop on/off, and
  speed (Slow, Normal, Fast). The clip name, length in seconds, and loop type are shown
  in plain words under it.
- **Use it:** "Use on current character" (applies it to whoever is selected), star,
  "Add to a saved set".
- **Naming:** see the naming shape above. A clip is never just called "anim_014".

### 4. Pose Library — "How does she stand, sit, or hold still?"
- **What you see:** a grid of still cards, each showing the pose shape.
- **Categories (tabs):** All | Stand | Sit | Lie down | Kneel | Action | Playful | Photo
- **Filters:** Favourites only | Needs a chair/prop vs No prop | One character vs Two characters
  (two-character poses are listed but marked "Needs a second character" until two are loaded).
- **Search:** by name or tag.
- **Sort:** Name A–Z | Most used first.
- **Preview:** the pose is held still on the character, with a small "Try it" button that
  eases her into the pose (a short move from her current pose into this one) instead of
  snapping. Face/expression for the pose can be picked from a short list under the preview
  (Calm, Happy, Shy, Confident, Surprised) — the expression spectrum idea, kept as a
  short plain list, not a wall of sliders.
- **Use it:** "Use this pose", star, "Add to a saved set", "Save as my pose" (asks for a name).

### 5. Wardrobe — "What is she wearing?"
- **What you see:** the character on one side, outfit cards on the other — the
  Cyberpunk / Sims pattern: look is separate from anything else.
- **Tabs (by occasion, Sims pattern):** All | Everyday | Formal | Sport | Sleep | Party | Swim | Special
- **Inside each occasion:** Outfit 1, Outfit 2, Outfit 3… — a character can hold several
  outfits per occasion, and each one is named, not just numbered in silence
  (for example: `Outfit — Summer — Casual — 01`).
- **Filters:** Favourites only | Whole outfit vs Single piece | Colour family.
- **Search:** by outfit name or piece name.
- **Colour:** pick an outfit, then pick a colour (Colour 1, 2, 3… — Street Fighter pattern).
  The full name of the look always says outfit + colour together.
- **Preview:** the outfit appears on the character in the preview. "Try on for photo"
  tries it temporarily without overwriting the saved outfit (Cyberpunk Photo Mode pattern);
  "Wear this" makes it her current outfit; "Save this set" saves character + outfit together.
- **Two looks per character (Baldur's Gate pattern):** every character also keeps a
  "Relaxing look" and an "Everyday look" as quick swaps, so you are never stuck rebuilding
  a comfortable outfit from pieces.

### 6. Emotes — "A quick gesture, right now"
- **What you see:** a small, fast grid — built for speed, the GTA / Fortnite pattern.
  Big tap targets, no long setup.
- **Categories (tabs):** All | Greet | Happy | Taunt & Tease | Feelings | Dance | Quick actions
- **Filters:** Favourites only | Short (under 3 seconds) | Loop.
- **Search:** by name ("wave", "laugh", "blow a kiss").
- **Quick bar:** your starred emotes become a quick bar on the main screen, so you can
  fire one without opening this full screen at all (GTA quick-menu pattern).
- **Preview:** plays the emote once on tap, then returns her to idle. Star it to put it
  on the quick bar. One-shot by default; hold-to-loop is a switch, not a hidden gesture.
- **Naming:** `Emote — Wave hello — Friendly — 01`, and so on.

### 7. Collection — "Everything I own, in one place"
- **What you see:** every character, outfit, pose, animation, and emote you have, in one
  browsable place — the Fortnite Locker idea, but for Physique Lab's own things.
- **Tabs:** All | Characters | Outfits | Poses | Animations | Emotes | Environments / Props
- **Filters:** Favourites only | Has model here | Portrait only | By tag | By source kind
  (Original character, Game character, Base mesh, Demo).
- **Search:** across everything at once.
- **Sort:** Name A–Z | Newest first | Most used first.
- **Preview:** tap anything and the right-hand preview shows it, with "Open in its home
  screen" (for example, an outfit jumps to Wardrobe with that character selected).
- **Counts, shown honestly:** the top of this screen shows how many things are in each
  tab, and how many are "Not here yet" — so a missing model is a visible number, not a
  silent gap.

### 8. Saves — "Bring it all back"
- **What you see:** a list of named saved sets and named character versions, newest first
  by default, with a search box.
- **Tabs:** All saved sets | Character versions | Outfits | Scenes (character + pose + outfit together)
- **Each saved item shows:** the name you chose, the character it belongs to, what is
  inside it (outfit + pose/animation + emote, in plain words), when you saved it, and
  whether every part is still here or something in it is now missing.
- **Actions on each save:** Load (puts everything back at once), Rename, Copy ("Save a
  copy under a new name"), Delete (asks "Are you sure?" first, and deleted sets are not
  recovered — the same warning Fortnite's own preset help gives).
- **Storage:** saved sets live on your own device first (browser storage in this staging
  file; the real app will use its own local save file). Nothing here uploads anything,
  and nothing here is shared or published. That matches the private-use-only rule for
  the whole project.
- **Safety rules:** loading a set never deletes the character you were using — it parks
  the old look as the previous set, so you can undo one step. A set whose model file is
  missing loads everything it can (outfit name, pose name) and labels the missing part
  "Not here yet" instead of failing silently or crashing.

## Mapping table — which top-game pattern each Physique Lab screen follows

| Physique Lab screen | Main pattern it follows | Second pattern it borrows | What is ours, not theirs |
|---|---|---|---|
| Character Select | Tekken 8: numbered presets per fighter, pickable from Select | Fortnite Locker: sections, favourites, named saved sets | "Not here yet" tab + honest portrait-only labels; saved sets listed under each character card |
| Maker | Sims 4 Create a Sim: part-by-part, tap-the-character editing | Koikatsu Maker: face/body/hair/clothes/personality in build order | Physics tab in plain words (Soft/Medium/Firm); "Show only parts this character has" switch |
| Animation Library | Koikatsu Studio: browse animations by category, then fine-tune | Fortnite Emotes: dances/greetings/toys split, favourites | Naming shape (What — Style — Feeling — Number); Loop vs One-shot filter; speed control |
| Pose Library | Koikatsu Studio: pose by category, adjust joints by hand | Cyberpunk Photo Mode: pose + expression cards, try-on | "Ease into pose" instead of snap; short expression list under the preview |
| Wardrobe | Cyberpunk Wardrobe: look separate, short named outfit list, switch anywhere | Sims 4: outfits grouped by occasion, several per group | Try-on-for-photo that never overwrites a save; Relaxing vs Everyday quick swaps |
| Emotes | GTA V Interaction Menu: quick Style → Action list | Fortnite Emotes: short, starrable, quick bar | Quick bar built only from starred emotes; hold-to-loop switch |
| Collection | Fortnite Locker: one home for everything owned, by section | Skyrim Items: filter by kind, favourites jump list | Honest counts including "Not here yet"; "Open in its home screen" jump |
| Saves | Fortnite presets: name it, pick an empty slot, bring the whole look back | Baldur's Gate 3: named saves + parked characters you can bring back | Park-the-old-look undo step; missing-part labels instead of silent failure |

## What is built in this staging pass, and what is NOT wired yet

### Built (staging only, in `~/workspace/menu-organization-work/`)
- This spec: `menu-organization.md`
- Working menu code: `lab-menus-organized.js` — all 8 screens, with search, tabs,
  filters, favourites, recent, sort, preview, and save/load of named sets in browser
  storage. Open it with the small demo page pattern described at the top of that file
  (a page that loads the script and gives it an empty `<div id="lab-menus">`).
  It needs no server, no purchase, and no sign-in.

### Model files actually verified on disk for this pass (2026-11-03 check)
- Kiriko phone model: `kiriko-phone-local/kiriko_phone_textured.glb` (plus baked/draco/meshopt copies) — animated mini.
- Astra demo model: `real-model-demo/astra_animated.glb` — animated mini.
- GoldenThumbs Feminine Humanoid Base Mesh: `local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend` — animated mini.
- Blender Studio Human Base Meshes: `local-models/primaries/human-base-meshes-bundle-v1.4.1.zip` — animated mini.
- MPFB system assets: `local-models/primaries/mpfb-system-assets-cc0.zip` — animated mini.

### NOT wired yet — said plainly
- Adri, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0, Kasumi, Chun-li Summer,
  and the other SmutBase favourites: their model files were **not** verified in this
  staging folder in this pass, so in the menu code they appear as **still portrait only,
  labelled "No model file here yet"**. That is a staging gap, not a claim that the files
  do not exist somewhere else. Do not present those cards as moving models until a file
  is verified and linked.
- No real 3D rendering is wired in this staging file: the "moving preview" is an
  animated stand-in figure (CSS idle breathing/sway), honestly labelled, not the real
  `.blend` or `.glb` rendered in 3D. Wiring a real 3D viewer (for the `.glb` files above)
  is the next step, and it is not claimed as done here.
- No outfits, poses, or animations from any commercial game are included. The library
  entries in the code are our own generic names (wave, idle breathing, sit, stand) with
  no copied clip data.
- Nothing in this pass was pushed to `mhvnsnt/physics-playground-pwa` or any repo.
  Staging only, as asked.
- Environments / props tab in Collection is a listed tab with a placeholder count of
  zero verified items in this pass — no environment file was verified here, so it says so.

## Next steps (in order, when Jay says go)
1. Link the five verified model files above to a real 3D preview, starting with the
   Kiriko phone `.glb` (it is already a phone-sized file), and replace its stand-in
   with the real moving model.
2. Verify one favourite at a time (Adri first, then original Kiriko's full file, then
   Qhala), and flip each card from "portrait only" to "moving" only when its file is
   actually checked on disk.
3. Fill Wardrobe with outfits that belong to a verified character, one character at a time,
   instead of listing outfits for characters with no model here yet.
4. Only after 1–3, wire Saves into the real app's save file (not just browser storage).
