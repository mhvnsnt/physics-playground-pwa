# HS2 UI Teardown — Honey Select 2 (Illusion, 2020)

Measured from public YouTube gameplay footage only. No game files, code, art, models, audio, logos, or dialogue were copied, downloaded, or extracted. All measurements are from 1280×720 video frames; percentages are of screen width (W) / height (H). Visual measurements carry ±2% tolerance unless a pixel-scan anchor is noted. Font px at 1080p are scaled equivalents from the 720p frames (×1.5), not native 1080p captures.

## Sources

| # | Video | URL | Length | Source file on disk |
|---|-------|-----|--------|---------------------|
| A | Rob Cram — "Honey Select 2 Libido DX Gameplay Preview (SFW Edit)" | https://www.youtube.com/watch?v=hMcCsplrPs0 | 11:07 | `teardown-frames/hs2/hs2-gameplay-preview-sfw.webm` (35 MB, 1280×720) |
| B | "Honey Select 2 : IDOL3D Character Creation" | https://www.youtube.com/watch?v=D6Erj6SOinw | 52:54 | `teardown-frames/hs2/hs2-maker-idol3d.mkv` (462 MB, 1280×720) |

Video B is modded: BepInEx plugin windows ("Advanced Bone Sliders", "Material Editor") appear on screen. Those overlays are flagged where they appear and are excluded from the vanilla numbers. All vanilla maker numbers come from video A; video B is used only for the slider-panel row geometry, which matches the vanilla maker layout.

## Frame measurements

### F1 — Character maker, Face Type — Video A @ 0:05 — `hs2-maker-face-type.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Left nav list (Face Settings…) | 20.7% W × 72% H (265×520 px) | left edge, x 0–20.7%, y 16–88% |
| Right "Face Type" panel | 27.3% W × 50.6% H (350×365 px) | right, x 70.7–98%, y 1.4–52% (pixel-scan anchor at y=100: dark run x 941–1258 = 73.5–98.3% W) |
| Right "Status" panel | 27.3% W × 16.7% H (350×120 px) | right, x 70.7–98%, y 53–70% |
| Top-left category icon row | 6 icons, each ~2.7% W (35 px) | x 0.4–19%, y 2.8–10.4% |
| Face Type thumbnails | ~6.6% W square each (85 px) | 3 across inside right panel |
| Tabs Outline / Skin / Wrinkles | each ~7% W × 3.5% H | top of right panel |
| Model (Miwa Igarashi) | centre gap x 21–71% W, full height | model visible ≈ 50% of screen area |
| Close buttons | ~1.9% W (24 px) circles, top-right of each right panel | — |

Words on screen: **71 total** — left list 43, right Face Type panel 10, Status panel 15, name "Miwa Igarashi" + "Face" header 3.
Font: list text ~17 px @720p = **2.4% of screen height** (~25 px @1080p).
Left-list items visible (top to bottom): Face Settings, Face Type, Whole Body, Jaw, Cheek, Eyebrows, Eyes, Nose, Mouth, Ears, Beauty Spots, Eye Settings, "Apply settings to both left and right eyes", Eye (Left), Eye (Right), Iris Settings, Eye Highlight, Eyebrow Type, Eyelash Type, Makeup, Eye Shadow, Cheeks, Lips (cut off at panel bottom — list scrolls).

### F2 — Character maker, eyebrow sliders, zoomed — Video B @ 1:00 — `hs2-maker-sliders.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Right slider panel ("Eyebrows") | 26.6% W × 51.4% H (340×380 px) | right, x 73–99.6%, y 1.4–53% |
| Slider row | label + track ~9.4% W (120 px) + numeric value + reset icon; row height ~3.9% H (28 px) | 9 rows visible in panel |
| "Side to edit" segmented control | 3 buttons, each ~4.7% W (60 px) | inside right panel |
| Left nav list | 16.4% W × 71% H (210×510 px) | left, x 0.4–16.8%, y 15–86% |
| Status panel (bottom-right) | 26.6% W, y 83–100% (cut off at frame bottom) | right bottom |
| Model face | fills ~70% W centre, full height | — |

Words on screen: **~84 total** — left list 40, right slider panel 33, Status panel 11 (excludes "IDOL3D" YouTuber watermark, top-left, not game UI).
Font: slider labels ~16 px @720p = **2.2% of screen height** (~24 px @1080p).
Slider values are 0–100 integers (e.g. Width 53, Height 53, Position X 54, Position Y 26, Angle 50; Scale values 100).

### F3 — Hub menu, My Room — Video A @ 3:05 — `hs2-hub-my-room.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Header banner "My Room" + sub-banner "Group 1 Active" | 19.5% W × 10.4% H | top-left, x 0–19.5%, y 1.4–11.8% |
| 5 purple buttons | each ~14.5% W × 3.9% H (185×28 px), gap ~1.4% H | left column, x 0.9–15.5% (pixel-scan anchor at y=125: purple run x 12–198 = 0.9–15.5% W), y 16–42% |
| Back/menu icon | ~2% W (25 px) | bottom-left corner |
| World (bedroom) | 100% of frame; UI column ≈ 12% of screen area | no model in frame |

Button texts, top to bottom: **Leave Room / Manage Characters / Call Fur / Options / Sleep**. Each button has a small white square icon at its left edge (~0.9% W).
Words on screen: **13 total** (header 2 + "Group 1 Active" 3 + buttons 8).
Font: button text ~18 px @720p = **2.5% H** (~27 px @1080p); header ~26 px = **3.6% H** (~39 px @1080p).

### F4 — Call Fur menu — Video A @ 3:35 — `hs2-call-fur.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Header banner "Call Fur" (phone icon) | 17.6% W × 6.2% H | top-left, x 0–17.6%, y 1.4–7.6% |
| 5 buttons | same geometry as F3: ~14.5% W × 3.9% H, x 0.9–15.4%, y 10–43% | left column |
| Model (Fur) | x 37–70% W, full height | centre-right; world fills the rest |

Button texts: **Search for Partner / Achievements/Rewards / Help / Request Sex / Visit the VIP Lounge** — the last is greyed out (locked).
Words on screen: **13 total**.
Note: at A @ 3:25 (Fur's entrance, frame in `scan/gp-205.jpg`) there is **zero UI and 0 words** — full-screen model, 100% world/model.

### F5 — Select Map — Video A @ 3:45 — `hs2-select-map.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Header banner "Select Map" | 17.6% W × 6.5% H | top-left, x 0–17.6%, y 1.1–7.6% |
| Location pills (5 visible) | each ~15.6% W × 6.25% H (200×45 px) | left, x 5–22%, y 24–76% |
| Round status icon per pill | ~4.3% W diameter (55 px) | left end of each pill |
| Scroll arrows (up/down triangles) | ~2% W | x ~24%, y ~26% and ~72% |
| Map preview image | ~78% W × 65% H ≈ 51% of screen area | x 22–100%, y 35–100% |
| Character portrait card | ~10.5% W × 23.6% H (135×170 px), name below | top-right, x 85–95.7%, y 4–33% |
| Location label "GIRLS' ROOM" | caps, ~28 px tall | bottom-right |
| Back arrow | ~2.3% W | bottom-left |

Locations visible: **Lobby, My Room, Fur's Room, Girls' Room, Public Bath**. Icon code: pink heart = available, green speech bubble = talk available, grey minus = locked/greyed. Selected entry (Girls' Room) is highlighted yellow; others white/grey.
Words on screen: **15 total** (header 2 + 5 location names 9 + "Yuri Amamiya" 2 + "GIRLS' ROOM" 2).

### F6 — Dialogue, classroom — Video A @ 4:15 — `hs2-dialogue-classroom.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Dialogue box | 60.5% W × 13.2% H (775×95 px) ≈ 8% of screen area | bottom-centre, x 19.5–80%, y 83–96.5% |
| Speaker name "Anna King" | ~2.5% H | above box, left, y ~79–83% |
| Model (Anna King) | centre, x 37–62% W, full height | world (classroom) fills 100% of frame |
| Other UI | none — no buttons, no HUD, no icons | — |

Text: "I apologize, but I have no desire to form an...intimate relation with you, so to speak." — **17 words; 19 total incl. name**.
Font: dialogue text ~20 px @720p = **2.8% of screen height** (~30 px @1080p). Two lines max in the box.
**Advance method:** no advance button is visible in any dialogue frame. The mouse cursor is visible and moves between lines (A @ 4:15 cursor ≈ x 58%, y 64%; A @ 4:28 cursor ≈ x 72%, y 91%), and the next line appears in the identical box — dialogue advances on mouse click anywhere.

### F6b — Dialogue, second line — Video A @ 4:28 — `scan/gp-268.jpg` (scan frame, not a final grab)

Same box geometry as F6. Text: "...I only wish I'd read the rule about having to accept all offers before I set foot in this ridiculous place..." — **21 words; 23 total incl. name "Anna King"**. This is the highest dialogue word count measured.

### F7 — Dialogue, bath — Video A @ 6:05 — `hs2-dialogue-bath.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Dialogue box | 60% W × 14% H | bottom-centre, x 20–80%, y 80–94% |
| Model (Yuri Amamiya) | centre, x 33–64% W, full height | world (bath) fills 100% |

Text: "So? Got anything interesting to say?" — **6 words; 8 total incl. name "Yuri Amamiya"**. Confirms the box geometry is fixed across scenes; only the line length changes.

### F8 — Meet Up (partner select) — Video A @ 6:55 — `hs2-meet-up.png`

| Element | Size (% of screen) | Position |
|---|---|---|
| Header banner "Meet Up" | 17.6% W × 6.9% H | top-left, x 0–17.6%, y 1.4–8.3% |
| 3 left buttons | each ~14.5% W × 4.2% H, x 0.4–14.8%, y 9–31% | left column |
| Character grid panel | 19.1% W × 57.6% H (245×415 px) | x 17.6–36.7%, y 3.5–61% |
| Portrait cards | 3×2 grid, each ~5.9% W × 15.3% H (75×110 px) | inside grid panel |
| "Change Appearance" button | full panel width, ~2.5% H | bottom of grid panel |
| Back arrow | ~2.3% W | bottom-left |

Button texts: **Select Partner** (highlighted orange = active step), **Select Second Partner**, **Initiate Sex** (greyed). Each portrait card has a small mood icon (green/pink square, ~1.2% W) at its top-left corner.
Words on screen: **11 total**.
World (reception/lobby) fills the rest; no model in frame.

## Synthesis — the hard numbers that define HS2's UI pattern

1. **Maker side panels: 17–27% W each; together they cover ~48% of screen width, model keeps ~50% centre.** Left nav list 16–21% W × 71–72% H; right detail panel 27% W × 51% H; right Status panel 27% W × 17% H below it.
2. **Hub buttons: 14.5% W × 3.9% H, stacked top-left, max 5 per menu.** Same geometry in My Room, Call Fur, and Meet Up. Selected = orange highlight; unavailable = greyed out.
3. **Dialogue box: fixed 60% W × 13–15% H, bottom-centre, y 80–97% H.** Same box in classroom, bath, and outdoor scenes; name label sits just above its left edge. UI covers only ~8% of screen area during dialogue.
4. **Max words on screen: ~84 (maker, slider view); ~71 (maker, face-type view); 23 (dialogue); 15 (map select); 13 (hub menus); 11 (Meet Up); 0 (character entrance, no UI).**
5. **Font sizes (as % of screen height): dialogue 2.8% (~30 px @1080p); hub buttons 2.5% (~27 px); maker list 2.4% (~25 px); slider labels 2.2% (~24 px); section headers 3.6% (~39 px).**
6. **Model/world focus: dialogue ~92% of screen is world + model (UI ≈ 8% area); maker ~50% model; hub menus ~88% world (UI column ≈ 12% area); Meet Up ~79% world; Select Map preview alone is 51% of screen area.**
7. **Dialogue advances by mouse click anywhere — no advance button exists on screen.** Cursor visible and repositioned between lines; successive lines reuse the identical box.
8. **Map list: pills 15.6% W × 6.25% H with a 4.3%-W round status icon (heart = available, speech bubble = talk, minus = locked); 5 entries visible with up/down scroll arrows; selected entry highlighted yellow.**
9. **Maker slider rows: label + ~9.4%-W track + 0–100 integer value + reset icon, row height 3.9% H, 9 rows visible per panel; Both/Left/Right segmented buttons ~4.7% W each.**
10. **Back/exit is always a small icon, never a labelled button: ~2–2.3% W arrow bottom-left in hub/map/meet-up screens; door icon bottom-left in the maker; X circles (~1.9% W) close the right maker panels.**

## UNMEASURED (not guessed)

- **Collapsed panel state — UNMEASURED.** No collapsed panel or collapsed tab appears in either video. Maker panels are either open or closed via their X button; the right maker panel has a small ▼ chevron at its top-right that is never used on camera, so no collapsed-tab size or position could be measured.
- **In-dialogue choice list — UNMEASURED.** No multi-choice selection screen appears in either video. Choices in this footage happen before dialogue: map status icons, hub buttons (Talk vs. activity), and the Meet Up partner grid. How a branching choice list looks, if one exists, could not be measured from this footage.
- **H-scene interaction UI — UNMEASURED.** The SFW edit of video A cuts before any such UI; video B is maker-only. No numbers taken.
- **Dialogue auto-advance / timing — UNMEASURED.** Stills show lines changing between timestamps with cursor movement (click-to-advance), but whether lines also auto-advance after a delay cannot be determined from stills.
- **Exact native font point sizes — UNMEASURED.** All font numbers are % of screen height measured from 720p frames; px @1080p are scaled equivalents.
- **Modded overlays excluded:** video B's "Advanced Bone Sliders" popup (x 1–35% W, y 43–97% H, 33.6% W × 54% H) and "Material Editor" windows are BepInEx plugin UI, not vanilla HS2 UI, and are not part of the numbers above.

## Files

- Report: `~/workspace/island-game-design/HS2-TEARDOWN-HS2.md` (this file)
- Frame grabs (1280×720 PNG): `~/workspace/island-game-design/teardown-frames/hs2/hs2-maker-face-type.png`, `hs2-maker-sliders.png`, `hs2-hub-my-room.png`, `hs2-call-fur.png`, `hs2-select-map.png`, `hs2-dialogue-classroom.png`, `hs2-dialogue-bath.png`, `hs2-meet-up.png`
- Source videos: `~/workspace/island-game-design/teardown-frames/hs2/hs2-gameplay-preview-sfw.webm`, `hs2-maker-idol3d.mkv`
- Scan sheets/frames: `~/workspace/island-game-design/teardown-frames/hs2/scan/`
- Staged only. Nothing pushed, nothing live.
