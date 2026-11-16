# Mapping — Lyra screen -> PWA equivalent screen -> pattern vs original

**Rule:** the PWA column is NEVER a copy of Lyra. "Pattern" means: the
same *job* / same common game idea (a main menu, a settings page, a
pause screen). "Original" means: the words, layout, HTML, CSS and JS
in `pwa-equivalent-ui/` were written fresh for Physique Lab. No Lyra
asset, texture, widget file, Blueprint, or line of code was copied in.

| Lyra screen (Unreal lane, UE-Only) | PWA equivalent screen (this folder) | Pattern or original? |
|---|---|---|
| Loading screen (CommonLoadingScreen) | Loading overlay `#loading` in `index.html` | Pattern: a cover while content loads. Original: our HTML/CSS/JS, our wording |
| Main menu (front end) | Main menu view (`view-menu`) + labs register | Pattern: Play / Settings / Quit job. Original: our cards, order, wording, code |
| Experience / mode select | Mode cards on the main menu + tabs (Lab / Town / Fight) | Pattern: picking a mode. Original: our mode names and cards. Note: Lyra modes are Expanse / Convolution; ours are Lab / Town / Fight — different modes, not renamed Lyra modes |
| Model menu | Model menu view (`view-models`): search + roster grid | Original: our search, grid, and pick flow. No vanilla Lyra equivalent — the roster itself is ours |
| Settings — video | Settings view, Video section | Pattern: quality + camera-shake options. Original: browser-only settings, saved to `localStorage` |
| Settings — audio | Settings view, Sound section | Pattern: volume + captions. Original: our controls and code |
| Settings — controls / input | Settings view, Controls / touch section | Pattern: bindings + touch size. Original: our controls. Touch itself is NEW for Physique Lab (Lyra 5.3 had touch set to None) |
| Settings — gameplay / accessibility | Settings view, comfort toggles (reduce shake, captions) | Pattern: comfort options. Original: our toggles |
| Pause menu | Pause button in Lab view + Escape / back stack in `app.js` | Pattern: pause + resume / quit job. Original: our stack code |
| Confirm / modal dialog | Dialog box `#dialog` + `physiqueLabAsk()` in `app.js` | Pattern: "Are you sure?" dialog. Original: our dialog code and wording |
| Error / message dialog | Message lines (`.note`) + dialog box | Pattern: show a message. Original: our text |
| Credits / legal | Credits view | Pattern: a credits page. Original: our credits text. The Lyra licence line is quoted as a *fact* about the licence, not copied as an asset |
| HUD (UIExtension layout) | HUD bar `#hud` in Lab view, with named slots `#hud-left / #hud-center / #hud-right` | Pattern: named HUD slots that each mode fills (Lyra's UIExtension idea, in our own words). Original: our HTML/JS. Full HUD template: see `../templates/hud-layout.json` |
| Scoreboard / results | Results text in Fight view (`#fightMsg`) + Rematch | Pattern: a results display. Original: our fight results, not a shooter scoreboard |
| Session / lobby browser | **NOT BUILT in PWA** — private single-player first | N/A — no online lobby is promised in the PWA |
| Character select | **NO vanilla Lyra equivalent — ours.** Wheel view (`view-wheel`) + roster list | Original: our wheel code, roster order (Kiriko, Adri, Qhala first), greyed-out missing-model rule. The radial wheel *interaction pattern* (hold / drag / release) is a common game pattern, not copied art or code |
| Manny / Quinn demo pawns | **No PWA equivalent.** The wheel shows roster cards, not mannequins | N/A — Manny / Quinn stay in Unreal only |

## What to check before calling the PWA "equivalent"
- Open `index.html` in a browser. Every tab should open, the wheel
  should spin by drag and by arrow keys, a greyed-out roster entry
  should refuse to be picked, settings should save and reload, and
  Escape should walk back one screen.
- If any PWA screen starts looking like Lyra's exact layout, wording,
  colours or art, that is a bug in this mapping — rewrite that screen
  fresh. Similarity of *job* is fine; similarity of *expression* is not.
- The PWA pattern page loads NO model file, NO Lyra file, and NO
  commercial game file. That is deliberate: it proves the menus work
  without any of them, and the real game loads models through its own
  import path (see `on-top-wiring-order.md` Layer 1-2).

## How to test this PWA (exact steps — see also ../TESTING.md)
1. Open `index.html` straight from this folder — double-click it, or
   serve the folder with any static server and open the served link.
   No build step, no install, no login.
2. Main menu: click every card, then use the tabs. Every view must open.
3. Model menu: type "Adri" — only Adri's card should stay. Clear it —
   the full roster returns. Click a loaded card — you go to Lab with
   that name in the HUD. Click the greyed-out card — nothing happens
   (it is disabled), and the page does not crash.
4. Wheel: drag it, press ◀ ▶, press Enter on a loaded name — Lab opens.
   Press Enter on the greyed-out name — a "cannot be picked" note shows.
5. Lab: press Idle / Walk / Wave / Dance, then Template: Idle keys and
   Template: Walk keys — the template text appears below. Drag the
   stage — it rotates. Toggle Physics, press Reset physics.
6. Town: Pass an hour (clock moves), Eat / Rest / Talk (bars move the
   right way). Fight: Attack / Block / Dodge, then Rematch.
7. Settings: change a value, Save, reload the page — the value stays.
   Reset to defaults, reload — defaults return.
8. Back: press Escape from Lab — you return to the previous view.
   If any step above fails, that step is NOT done — report which step,
   on which browser / phone, with what you saw.
