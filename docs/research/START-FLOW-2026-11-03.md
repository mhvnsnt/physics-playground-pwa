# Start-flow research — Chimera Phase 1 (2026-11-03)

**Bottom line:** every reference we copy from either hands the player a ready-made character (Sims 4, Koikatsu, ZEPETO) or drops them into a scene that teaches one control at a time (Skyrim, GTA V). None makes the player sit through a separate lesson before the fun starts. For a phone sandbox, that means: **the served default girl should be live and pokeable within a couple of seconds of the first tap. The five tutorial steps should be contextual tips that tick off wherever the player does them, not a gate. The first goal should be a saved pose that shows up somewhere real, with no "tutorial complete" banner.**

Scope: this is a research doc only. No code changes, no `sw.js` changes, nothing deleted. It builds on `docs/game-start-flows.md` (the Phase 1 table in §3 there) and the `docs/teardown-*.md` files. Every claim below cites a page that was actually fetched on 2026-11-03/04. Anything not verified is marked **(judgment)** or **(not verified)**.

---

## 1. What the reference games actually do on first launch

### Lyra (Unreal sample)
- On launch you land on a main menu with **Play Game / Options / Credits / Quit**. "Play Game" opens Quickplay / Start a Game / Browse, and "Start a Game" is where you pick the mode (Control, Elimination, Exploder). — https://dev.epicgames.com/documentation/en-us/unreal-engine/tour-of-lyra-in-unreal-engine
- The **Press Start** screen (`W_LyraStartup`) comes before the main menu (`W_LyraFrontEnd`). Its job is to identify a controller on multi-user consoles. **On PC and mobile, Lyra tries to log in user_0 on controller_0 automatically.** In practice, the engagement screen is a console requirement, not a design rule. The docs add that a single-player game "may want to always show an engagement screen". — https://dev.epicgames.com/documentation/en-us/unreal-engine/common-user-plugin-in-unreal-engine-for-lyra-sample-game
- **Takeaway:** a phone build does not need a "tap to start" screen for Lyra's reasons. We do need one tap for a web reason (see §2, audio).

### Fortnite
- In the lobby, "each player in the party is displayed as their current selected Outfit". Players can emote, use emojis and play Jam Loops right in the Play tab. In other words, the menu is a live, interactive character stage. — https://fortnite.weirdgloop.org/w/Lobby
- Epic's former UX director on tutorials: players churn when they don't understand the game. The fix is contextual instruction plus affordances, and "the more good affordance we have … the less we need bossy tutorials." She lists taking camera control away and walls of tutorial text as the patches teams fall back on when onboarding gets planned too late. — https://www.rockpapershotgun.com/how-usability-testing-makes-games-better
- From Hodent's GDC 2016 onboarding talk (with Fortnite data):
  - In learning mode, **3 things to process at once is the maximum**.
  - Teach by doing, at the moment the player can act.
  - **Don't punish players while they are still learning.** Players who struggled during onboarding were less likely to stay, per Fortnite alpha analytics.
  - Loading-screen text should cover ≤3 things and focus on *why*.
  - A meaningful reward beats an "out-of-context achievement (tutorial completed! Congratz!)".
  - Tip: "show the locks before giving the keys".
  - A Warframe chart showed about 20% of players lost within the first hour.
  - Source: https://celiahodent.com/the-gamers-brain-part-2-gdc16/

### The Sims 4
- "When you first begin a game, The Sims 4 provides a Sim for you … this is just a starting place." A Smart Randomizer can redo the whole Sim or just chosen parts. — https://primagames.com/eguides/the-sims-4-eguide/make-a-new-you/creating-a-sim
- EA's 2022 onboarding update added a guide, Emily, who appears in Create-a-Sim when you start a New Game. **Finishing the Live Mode tips adds Simoleons to your balance**, so the tutorial pays out in something useful. A Help Center button brings tips back on demand. The guidance is on by default, can be switched off, and can be reset in *Game Options > Tutorial & Tips*. — https://www.ea.com/games/the-sims/the-sims-4/news/update-10-11-2022

### Skyrim Special Edition
- The game opens in a scene: you wake bound in a prisoner cart. Character creation is the in-story moment Hadvar asks "Who are you?", and the quest "Unbound" starts "automatically after character creation". **You only get to move freely after the dragon attack knocks you down and Ralof urges you up.** — https://en.uesp.net/wiki/Skyrim:Unbound
- Controls come in when they're needed. For example, an on-screen message says "Press activate to open containers" (Hadvar path) or "…to loot bodies" (Ralof path) at the moment you're told to gear up. NPCs nag you if you dawdle ("hurry up"). Lockpicking is offered on a cage of loot, which the wiki calls "a safe chance to practice". — same URL
- **Cost:** a long stretch before free control. Our own teardown already flags this as the part not to copy (`docs/teardown-skyrim-se.md`, pattern S8).

### GTA V (story)
- The Prologue is a heist that doubles as the tutorial. Its objectives run in order:
  1. Go to the guard
  2. Aim at the hostages to make them move
  3. Use the phone to trigger the explosive charge
  4. Collect the cash
  5. Take out the guard
  6. Get to cover
  7. Open the shutter door
  8. Escape the cops
  9. Get to the car

  Each objective introduces one control. Completing it unlocks "Franklin and Lamar". **"No cutscenes can be skipped in a new playthrough."** — https://gta.fandom.com/wiki/Prologue
- **Takeaway:** one verb per objective, in context. The unskippable part is the bit not to copy on mobile.

### Koikatsu Party
- The Maker opens on a complete default character, Chika Haruno, never on a blank mesh. You edit from there and save a card. — https://ricedigital.co.uk/make-a-mascot-in-sex-game-koikatsu/

### Mobile references (character creator and sandbox)
- **ZEPETO** (mobile avatar app): the first step is "Select a default avatar or take a selfie", then body type, then a free Custom Mode. Defaults come first and depth comes later. — https://page.zepeto.me/u4EEl3wK89atkdyUiivGEck?lang=en
- **Melon Sandbox** (mobile ragdoll physics sandbox): a third-party guide says it "drops you into a physics playground … no tutorial, no objectives". It says the first hour decides whether players "bounce off frustrated". It recommends learning freeze and time controls (pause / slow-mo) before the content. — https://gamesnest.org/guides/melon-beginner-guide *(weak source: a guide that admits it has no first-hand play data. I use it only as a counter-example: no onboarding pushes the learning cost onto guides.)*

---

## 2. Mobile and web onboarding norms (platform guidance)

| Norm | Source |
|---|---|
| "Launch instantly … sometimes they don't want to wait more than a couple of seconds." **Restore the previous state** so people continue where they left off. | https://developer.apple.com/design/human-interface-guidelines/launching |
| Onboarding should be "fast, fun, and optional". **Teach through interactivity.** Prefer **context-specific tips** shown near the UI they refer to over a single flow. If the tutorial is skipped, **don't present it again**, but keep it findable in help or settings. **Postpone nonessential setup** and ship reasonable defaults. | https://developer.apple.com/design/human-interface-guidelines/onboarding |
| Touch targets **≥48×48dp (~9mm), with ≥8dp between them**. | https://support.google.com/accessibility/android/answer/7101858 |
| Web Audio can't start before a user gesture: an `AudioContext` created earlier starts "suspended" and needs `resume()` after a click or tap. Muted autoplay is always allowed. | https://developer.chrome.com/blog/autoplay |
| FTUE: use "a brief tutorial or contextual info like tooltips". "Deliver a joyful moment after users complete your core loop for the first time." Preview the progress to come. **Track the completion rate of each step.** Get users to the fun "ideally in 5 minutes or less". | https://create.roblox.com/docs/production/analytics/retention |
| Read the tutorial as a per-step funnel, filtered by device and OS. **"The biggest relative dropoff always occurs once the tutorial ends."** Don't announce that the tutorial is over; always prompt a next thing. In his data, the 25th-percentile first session lasts 1–2 min and the median about 5 min. Moving a name-entry step later can reduce drop-off. | https://alexandremacmillan.com/2018/11/28/optimizing-your-tutorial-and-your-first-session/ |

---

## 3. Patterns across all sources

1. **Start from a provided character, never a blank one:** Sims 4, Koikatsu, ZEPETO. Our "served default pick" matches this, so keep it.
2. **The first interaction is with the character, in the menu itself:** Fortnite's lobby has live outfits and emotes. A menu idle you can't touch is a missed first interaction **(judgment)**.
3. **One verb per beat, at the moment it's needed:** GTA V objectives, Skyrim activate prompts, Hodent's ≤3 items, Apple's context tips.
4. **Skippable, re-findable, never re-forced:** Apple HIG, the Sims 4 toggle and reset. GTA's unskippable prologue is the anti-pattern for mobile.
5. **The reward must be something real:** Sims 4 pays Simoleons, and Hodent says meaningful beats "Congratz!". **Don't close the tutorial with a "done" moment:** Macmillan.
6. **No failure state while learning:** Hodent. Skyrim also makes you effectively safe while you follow your guide.
7. **Measure every step:** Roblox, Macmillan.

---

## 4. Recommendations mapped to each Phase 1 step

Step numbers follow the table in `docs/game-start-flows.md` §3.

### Step 0 — Boot
- **Keep exactly one tap, and make it do real work.** It unlocks audio (`AudioContext.resume()` per Chrome's policy) and doubles as the first interaction. Lyra's console reason for Press Start doesn't apply on mobile, so don't add a second gate.
- Make the boot screen look almost identical to the main menu so there is no flash between them (Apple launch-screen guidance).
- **Run asset loading behind the tap, not after it:** start fetching the default character's GLB while the boot screen is showing **(judgment)**.
- **Measure:** cold-start time to boot screen; tap-to-menu-interactive time. Target **≤2 s** on a mid-range phone, following Apple's "couple of seconds".

### Step 1 — Main menu, live idle
- The served default character (or the last one used, per Apple's "restore previous state") idles live. **Let a tap on her body poke her right here**, the Fortnite lobby pattern. That makes time-to-first-interaction the menu, not the tutorial.
- Pre-tick tutorial step 2 (poke) if the player pokes on the menu, and show the tick in passing.
- Keep the honest fallback: no model, no fake figure. That rule already exists in our doc.
- Primary button: **Play**. Character Select, Studio, Settings and Save/Load are secondary. All targets ≥48dp with ≥8dp gaps.
- **Measure:** % of first sessions that touch the character on the menu; time from menu-visible to first touch; menu frame time.

### Step 2 — Character select, live minis
- **First run: skip this screen.** The served default is already selected and Play goes straight in. Show Select on later visits or when the player taps it. This follows Apple's "postpone nonessential setup" and Sims/ZEPETO's provided-default pattern.
- Live minis: animate only the minis on screen, or just the focused one. The rest show a still frame or portrait, which helps phone performance **(judgment, not measured)**. Keep the existing "?" and not-playable labels.
- A tap selects and previews. A second tap, or a big Play button, confirms. Never auto-start a load on a single tap **(judgment)**.
- **Measure:** select-screen frame time with N minis; rate of switching away from the default; time spent on Select.

### Step 3 — Play → loading
- Keep the Lyra rule: no play on a half-loaded model.
- If loading takes more than a beat, show one line of *why* and an animated progress bar. Hodent: ≤3 items, focus on *why*, and an animated bar that accelerates feels shorter.
- **Measure:** load time per character (p50/p90); load failures by character; abandons during loading.

### Step 4 — Tutorial sandbox (move, poke, jiggle, camera, save pose)
- **Make it contextual, not a separate level.** The five steps become a small checklist chip over the normal viewer. Each one ticks when the player does the action anywhere, including on the menu. That is Apple's context tips plus Hodent's learning by doing. The "small closed space" can stay as the default scene, but **it should not lock anything** (Skyrim's restricted opening is the part to drop).
- **Reorder for the hook first:** Poke → Jiggle → Move → Camera → Save pose.
  - Poke is the entertainment value. Macmillan: lead with what is cool.
  - **Jiggle is the result of poking, so tick it automatically on the first poke that settles visibly.** Don't ask for a second action. That turns five asks into four and keeps every beat within Hodent's 3-item limit **(judgment)**.
- **Move and Camera overlap.** Drag-to-spin and pinch-zoom versus orbit, follow and close-up both use the same two-finger vocabulary. Teach drag and pinch as "Move". Then the Camera step only introduces the mode switch (follow / close-up) as one button **(judgment)**.
- **One prompt at a time:** a pointing hand or glow on the exact thing, at most a few words, and the next prompt only after the current one is done. This follows the GTA V objective chain.
- **No fail states.** Poking can't break anything, and the reset button is always visible (Hodent).
- **Skip is always offered.** If skipped, never re-prompt; keep "Replay tutorial" in Demos/Settings. That matches our existing doc, Apple HIG and the Sims 4 toggle.
- **Measure:** per-step completion funnel (event per tick, sliced by device and OS); time per step; skip rate and the step where skip is pressed; stuck rate (no progress for 20 s, then show a recall hint, per Hodent's recall-deficit point).

### Step 5 — First sandbox goal (save pose)
- **Make the reward concrete and visible elsewhere:** the saved pose becomes a thumbnail card in the character's row on Select, and the main-menu idle can open on that pose next launch. This mirrors the Sims 4 Simoleon payout and Koikatsu's saved card. It is not a "First sandbox goal complete!" banner (Hodent).
- **Don't close the loop:** right after saving, offer the next thing in one line, such as "Try her in Studio" or "Pick another girl". Macmillan's biggest drop-off happens at the tutorial's end.
- Ask for the pose name *after* the save, with a default name pre-filled. Typing is friction (Macmillan's name-entry note), so don't block on it.
- **Measure:** % of new players who save a first pose in session 1; time from first launch to first save (target ≤5 min, per Roblox); **drop-off within 60 s after the first save** (the end-of-tutorial cliff); return for a second session the same day.

### Step 6 — Free play
- Restore the exact lab, character, pose and camera on the next launch, which we already do via Pause (Apple: restore state).
- Show the next "lock" without forcing it, for example greyed Studio tools with a one-line hint (Hodent).
- **Measure:** D1 return; second-session start rate on day 0; which lab the player opens first after the tutorial.

---

## 5. The five key recommendations
1. **Time-to-first-interaction is the main menu.** The served default character is live and pokeable within ~2 s of the single boot tap, which also unlocks audio. A poke there pre-ticks the tutorial.
2. **Skip Character Select on first run.** Ship the served default straight into Play, and show live minis (on-screen ones only animating) from the second visit on.
3. **Make the five steps contextual ticks, not a gated level.** Reorder to Poke → Jiggle (auto-ticked) → Move → Camera → Save. Use one prompt at a time, no fail states, Skip always available, and never re-forced.
4. **The first goal pays out something real.** The saved pose becomes a card on Select and the next-launch menu pose. There is no "tutorial complete" banner, and the next action is offered immediately.
5. **Instrument the funnel before tuning it.** Track per-step tick events by device, skip point, time to first touch, time to first save, the 60-second post-save drop, and same-day second session. Keep every target ≥48dp.

## 6. What could not be verified
- Exact time-to-control for Skyrim or GTA V: no fetched source gave a measured number, so none is stated.
- Whether Lyra's frontend shows a live character: the Tour page shows a menu GIF, but its contents aren't described in text, so this is not claimed.
- The Sims 4 main-menu animation: the source page did not load (HTTP 400), so this is not claimed.
- All phone performance claims about live minis are **judgment** until measured on a device.
- The Melon Sandbox source is a weak third-party guide and is used only as a counter-example.
