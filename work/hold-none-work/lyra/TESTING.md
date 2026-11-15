# Testing — exactly how to test this delivery (no Editor, no fake passes)

## A. PWA equivalent UI — self-contained, loadable (do this first)

**What you need:** any modern browser (desktop or phone). No server,
no build step, no install, no login, no model file.

**How to open it (two ways, both work):**
1. **Straight from the folder (simplest):** open
   `pwa-equivalent-ui/index.html` — double-click it, or open it from
   your browser's File > Open. It works this way on purpose: the labs
   register and roster are embedded in `app.js`, so the page does not
   fetch any outside file.
2. **Served (for the parent's deployable build link):** serve the
   `pwa-equivalent-ui/` folder with any static server (for example,
   `python3 -m http.server` in that folder, or any static host), then
   open the served link. Same page, same tests. The parent's final
   delivery link should point at this folder's `index.html`.

**Step-by-step checklist — tick each one, report failures by step number:**

- [ ] **T1 Main menu:** every card opens its view; every tab opens its view.
- [ ] **T2 Labs register:** on the main menu, 8 labs are listed; clicking
      each one goes to its view.
- [ ] **T3 Model menu:** type "Adri" — only Adri's card stays. Clear the
      search — the full roster returns. Type a name that matches nothing
      — a "no match" note shows, no crash.
- [ ] **T4 Model pick:** click a loaded card — Lab opens, HUD shows that
      name. Click the greyed-out card — nothing happens (disabled), no crash.
- [ ] **T5 Wheel drag:** drag the wheel left / right — the focused name changes.
- [ ] **T6 Wheel keys:** press ◀ ▶ — focus moves. Press Enter on a loaded
      name — Lab opens. Press Enter on the greyed-out name — a
      "cannot be picked" note shows, no crash.
- [ ] **T7 Lab poses:** Idle / Walk / Wave / Dance change the HUD pose line
      and the message below the stage.
- [ ] **T8 Lab templates:** Template: Idle keys and Template: Walk keys
      show their keys, timing and joint chains below the stage.
- [ ] **T9 Lab stage:** drag the stage — it rotates. Toggle Physics on/off
      — HUD changes. Reset physics — a "safe default" message shows.
- [ ] **T10 Town:** Pass an hour — clock moves 08:00 -> 09:00. Eat raises
      Hunger and lowers Energy a little. Rest raises Energy. Talk raises
      Mood and shows a fresh dialogue line.
- [ ] **T11 Fight:** Attack lowers opponent health; Block stops the next
      hit; Dodge recovers a little; Rematch resets both to full.
- [ ] **T12 Settings save:** change quality / volume / a toggle, Save,
      reload the page — the values stay. Reset to defaults, reload —
      defaults return.
- [ ] **T13 Back stack:** from Lab, press Escape — you return to the
      previous view (not straight to the main menu, unless that was previous).
- [ ] **T14 Adults gate:** press "Adults only: confirm 18+" — a confirm
      dialog appears; confirming shows "Confirmed 18+".
- [ ] **T15 Phone (real phone, not desktop resized):** repeat T1–T6 and T9
      by tap + drag on a real phone. Note the phone model + browser with
      the result — a desktop-only pass is not a phone pass.

**What was actually checked on this VM (honest scope):**
JSON files in this folder were syntax-checked, and `app.js` was syntax-
checked with Node (see REPORT.md). The page was **not** opened in a live
browser by this subagent (generic subagents cannot operate a live browser),
so T1–T15 above are the parent's / Jay's live test, not a claim already
passed. If a step fails, that step is NOT done — report the step number,
browser / phone, and what you saw.

## B. Templates — how to check them without a game
- [ ] Every `.json` in `templates/` parses (checked on this VM — see REPORT.md).
- [ ] Menu tree: follow `menu-structure.json` from main menu — every
      `goes_to` target exists as a screen in the same file.
- [ ] HUD: every mode in `hud-layout.json` fills all six slots, or leaves
      a slot out deliberately (not as a blank box).
- [ ] Settings: every setting in `settings-structure.json` has a key,
      type, and default; the PWA settings form covers video, sound,
      controls, and comfort.
- [ ] Animation: for each animation template, last key matches first key
      (loops) or starts/ends in idle/guard (one-shots) — checked by reading
      the file, not by playing a clip. Building a clip from a template is
      the next step (see `templates/animation-how-to-build.md`), not done here.

## C. Unreal skeleton — what can and cannot be checked here
- [ ] `unreal-skeleton/PhysiqueLab.uproject` parses as JSON and says
      `EngineAssociation 5.8` (checked on this VM — see REPORT.md).
- [ ] Config files contain the Lyra 5.3 frame classes + the touch note
      (DefaultTouchInterface was None in 5.3; phone build must set it).
- [ ] **Cannot be checked here:** opening in the Editor, compiling,
      running Expanse / Convolution, retargeting, packaging. Those need
      a Windows / macOS Editor machine or cloud Windows PC, plus Jay's
      Fab claim for fresh 5.8 Lyra — all still owed, none claimed.

## D. Usable-list patterns — how to check them
- [ ] `usable-list-report.md` has one row per item, with a verdict:
      pulled in (pattern-only) or skipped with a reason. Daz Genesis is
      skipped until ownership is proven — that is the correct result, not a gap.
- [ ] No file in this folder came from Honey Select 2, Koikatsu, VR Kanojo,
      VR Paradise, any SteamVR title, or Daz. Check: search this folder for
      a game file, model, texture, or mod archive — there should be none.
      The templates contain words and numbers only, written originally.
