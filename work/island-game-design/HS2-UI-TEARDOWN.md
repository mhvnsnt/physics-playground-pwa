# HS2 UI Teardown — Interaction UI, Measured

Measured from public gameplay footage only. No commercial game code, art,
models, audio, logos, or dialogue was copied, downloaded, or extracted.
Sources: public YouTube gameplay videos + official Steam store clips.
All sizes are % of screen width (W) / height (H); visual measurements
carry ±2–3% tolerance unless a pixel-scan anchor is noted.

Full per-game reports:
- `HS2-TEARDOWN-HS2.md` — Honey Select 2 (2 videos, 8 frame grabs)
- `HS2-TEARDOWN-OTHERS.md` — Koikatsu Party, VR Kanojo, VR Paradise
  (3 videos + 3 Steam clips, 12 frame grabs)
- Frame grabs: `teardown-frames/hs2/`, `teardown-frames/koikatsu/`,
  `teardown-frames/vr-kanojo/`, `teardown-frames/vr-paradise/`

## The pattern, in hard numbers

| | Honey Select 2 | Koikatsu Party | VR Kanojo | VR Paradise |
|---|---|---|---|---|
| Words in talk UI | 23 max (dialogue) | 4 (Gossip/Romance/Sexy Talk) | 5 (YES/NO + bubble) | 7 (Call her / Offer her a drink) |
| Words in dialogue | 23 max incl. name | 11 (box + 2 choices) | 0 in-game (voice only) | 0 (no dialogue box) |
| Words in biggest menu | 84 (maker sliders) | 54 (Map/Call, 21 locations) | 26 (Scene Select) | 5 (customization) |
| Dialogue box | 60% W × 13–15% H, bottom-centre, ~8% of screen | 63% W × 25% H, bottom, 2 choices 34% W × 6% H | None | None |
| Action buttons | 14.5% W × 3.9% H, top-left stack, max 5 | ~11% W × 4% H, right stack, 3 | Face circles ~9% W, nod/shake | 30% W × 14–15% H, 2 buttons |
| Largest UI font | 3.6% H (headers) | 3.9% H | 7.6% H (YES/NO) | 5.6% H (name header) |
| Dialogue font | 2.8% H (~30 px @1080p) | 3.3% H | — | — |
| Model/world focus in dialogue | ~92% | ~50% world + 25% character | 100% (no UI) | 100% (no UI) |
| UI-free moments sampled | Character entrance: 0 UI, 0 words | 1 of 7 (free roam still has HUD) | 5 of 9 (0 panels, 0 words) | 4 of 7 (0 panels, 0 words) |
| Persistent HUD | None during dialogue | Portrait+bars top-left, 2 round buttons top-right, 3 icons right edge, back bottom-left | None | None |
| Locked options | Greyed out, no explanation text | Greyed out | "???" buttons | Greyed out |
| Exit | Small arrow icon ~2% W, bottom-left | Back button bottom-left | Disappears whole | Slides in from edge |

## What the pattern actually is

1. **During an interaction, the screen belongs to the model and the world.**
   HS2 dialogue: UI ≈ 8% of screen, model/world ≈ 92%. VR Kanojo and
   VR Paradise: most sampled moments have literally zero UI. Koikatsu's
   talk menu: UI ≈ 9% of frame, 4 words.
2. **Actions are a short stack of small buttons, not a panel of text.**
   HS2 hub: 14.5% W × 3.9% H, max 5, top-left. Koikatsu talk: 3 buttons
   ~11% W × 4% H. VR Paradise: 2 buttons, 30% W × 14–15% H. Words per
   button: 1–4. Locked options are greyed with NO explanation paragraph.
3. **Her reply is a short line in a bottom dialogue box, not panel text.**
   HS2: 60% W × 13–15% H, bottom-centre, 1–2 lines, max 23 words.
   Koikatsu: 63% W × 25% H, max 11 words. VR Kanojo: voice only, no box.
4. **Dialogue advances by clicking anywhere (HS2) or by a head nod/shake
   (VR Kanojo).** No "Continue" button exists in HS2's dialogue.
5. **The only header on an interaction panel is her name (1 word).**
   VR Paradise: "ANGELA" / "MELISSA". HS2 hub headers: 2 words max.
6. **Word counts swing hard by state, and the interaction state is always
   the lightest:** talk 4–7 words, dialogue ≤23, navigation screens up
   to 54–84 words — and navigation screens are the ONLY place big panels
   are acceptable (HS2 maker, Koikatsu Map/Call). Our interaction panel
   was built like a navigation screen and shown during the interaction.
7. **Exit is always a small icon, never a labelled button:** ~2% W arrow
   bottom-left (HS2, Koikatsu), X circles ~1.9% W (HS2 maker).

## UNMEASURED (not guessed) — applies to all four games

- **Collapsed panel state: UNMEASURED in all four games.** No collapsed
  panel, minimised bar, or peek tab appears in any footage. HS2's maker
  has a small ▼ chevron that is never used on camera; Koikatsu's HUD has
  no collapsed form; VR Kanojo's panels appear whole and disappear whole;
  VR Paradise's panels slide in from the edge with no collapsed state.
  The collapse-to-edge-tab in our rebuild is therefore DESIGNED FROM
  PATTERN (small, edge-anchored, icon-only, in HS2's size language), not
  measured from a real collapsed state. Labelled as such in the rebuild.
- **In-dialogue choice list (HS2):** no multi-choice screen appears in
  the HS2 footage; choices happen via map icons / hub buttons / partner
  grid. Koikatsu's 2-choice dialogue (34% W × 6% H each) is the measured
  reference for choices instead.
- **H-scene interaction UI (HS2):** not in the SFW edit; maker-only
  second video. Not measured.
- **VR Kanojo in-headset layout:** single-eye mirror only; true
  stereoscopic placement unmeasurable from it. Touch feedback UI: none
  appears in sampled frames.
- **VR Paradise after choosing an option / wrist-watch menu / full
  uncut gameplay:** not in the Steam clips; YouTube gameplay is
  age-gated and no bypass was used.

## Rebuild targets (derived from the numbers above)

For the island interaction UI on a 390×844 phone (percentages of the
phone viewport; fonts as % of screen height, same as the games):

1. **Panel is never centred and never covers the middle of the screen.**
   Docked bottom-right edge; expanded max ~68% W × ~46% H; collapsed by
   default to a small edge tab (~12% W × ~6% H, name + stage dot only).
2. **Expanded panel shows ≤25 words at once** (HS2 dialogue ceiling 23;
   Koikatsu talk 4; VR Paradise 7). One tab at a time; ~5 short action
   buttons max visible (HS2 hub ceiling 5); buttons 1–4 words each.
3. **Her reply leaves the panel:** it shows in a bottom-centre dialogue
   strip, 60% W × ~13% H (HS2 box geometry), 1–2 lines, tap anywhere to
   dismiss. The panel itself carries no greeting, no blurb, no notes, no
   lock-reason paragraphs. Locked acts are greyed, no explanation (HS2).
4. **Lust/stage is a tiny indicator, not words:** a small stage dot on
   the tab (colour = stage) + the one hint line at Curious, in the
   dialogue strip, ≤8 words. Stage name / meter / number stay in the
   collapsed debug section only (unchanged rule).
5. **Stop is a small fixed button, always visible:** 44×44 px, bottom-left
   (HS2 back-arrow position), icon only, no label.
6. **Panel header is her name only (1 word)** + close ×. Tabs are 4
   one-word labels (Talk / Act / Gift / Studio).
7. **Phone adaptation, stated honestly:** HS2's 3.9%-tall buttons are PC
   mouse targets (~33 px on a 844 px tall phone). The rebuild keeps HS2's
   proportions but raises buttons to the 48 px touch floor (~5.7% H on
   phone). Widths and word counts follow the measured games; heights
   follow the touch floor.
8. **Systems underneath do not change:** stages, gates, consent flow,
   memory flags, caps, and all logic in island-interaction.js stay
   exactly as they are. Only the presentation changes.

## Our old UI, for the before/after record

- Panel: centred, `width:min(92vw,420px)`, `max-height:78vh` — on a
  390×844 phone, 359×658 px = 92% W × 78% H, sitting over the middle of
  the screen. The model/world behind it is covered, not in focus.
- Talk tab on open: ~68 words (name, blurb 14, hearts, day, 4 tabs,
  5 topic buttons, 14-word note, debug summary, Rest button). Act tab:
  250+ words (13 act buttons with catalog + status + lock reasons,
  skyrocket heading + note + 3 rows of name/what/whyNot, owed note).
- The old Adri unlock demo video is text-only: heading, beat paragraphs,
  six buttons, debug block — zero visual scene, ~70–90 words on screen.
- Rendered before/after numbers (same harness, same viewport) are in
  the rebuild report, not this file.

## Files

- This file: `~/workspace/island-game-design/HS2-UI-TEARDOWN.md`
- Per-game reports: `HS2-TEARDOWN-HS2.md`, `HS2-TEARDOWN-OTHERS.md`
- Frame grabs: `teardown-frames/{hs2,koikatsu,vr-kanojo,vr-paradise}/`
- Source videos: same folders (YouTube downloads + Steam clips)

Staged only. Nothing pushed, nothing live.
