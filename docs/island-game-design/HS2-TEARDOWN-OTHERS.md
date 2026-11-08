# UI Teardown — Koikatsu Party, VR Kanojo, VR Paradise

Measured from public gameplay footage only. No commercial game code, art, models, audio, logos, or dialogue was copied, downloaded, or extracted. Measurements are panel/button bounds as % of the video frame, estimated from the frame grabs (±2–3%). Word counts count words visible in game UI only; platform overlays (Steam achievement toast, YouTuber facecam, uploader-added subtitles) are listed separately and excluded.

Method (same for all 3 games): 1 public video per game → `python3 -m yt_dlp` at ≤720p (VR Paradise: see source note) → ffmpeg frame grabs at fixed timestamps → each grab viewed and measured by hand.

## Source note — VR Paradise

The two YouTube VR Paradise gameplay videos found (`Jo2kcgzt0Rg`, `cNLJnRPmT9U`) are both YouTube age-gated ("Sign in to confirm your age"). No sign-in or age-gate bypass was used. VR Paradise was instead measured from the game's own official Steam store clips, fetched as public HLS streams from Steam's CDN via the public Store API (app 896890, no sign-in):

- "Tip the girls!" — Steam movie 256767753, 59.2 s, 1920×1080 — `steam_256767753_Tip_the_girls.mp4`
- "Models customization" — Steam movie 256767755, 51.6 s, 1920×1080 — `steam_256767755 __Models_customization_.mp4`
- "Trailer safe for work" — Steam movie 256835552, 84.4 s, 1920×1080 — `steam_256835552_Trailer_SFW.mp4` (checked; no extra UI beyond the two clips above)

Consequence: VR Paradise measurements come from short official clips, not a long uncut playthrough, so its interaction menu is measured at 1 timestamp only. The wrist-watch object menu described in published reviews was not visible in any of these clips → UNMEASURED (see below).

---

## 1. Koikatsu Party (Illusion, PC, flat screen)

- **Video:** https://www.youtube.com/watch?v=Dk1YhLhogT8
- **File:** `teardown-frames/koikatsu/koikatsu.webm` — 1280×720, 2063.7 s (34:24), 198,668,569 bytes
- **Video type:** Let's Play with facecam. The facecam (bottom-right, ~15% W × 24% H) is the YouTuber's overlay, NOT game UI; all measurements below exclude it.
- **Gameplay frames in this video are letterboxed:** the game viewport is y ≈ 110–570 of 720 (64% of frame height); black bars top ≈15% and bottom ≈21%. Menu screens (title, Character List, Map List, Character Status) are full-frame. Percentages below are % of the full 1280×720 frame.

### Frame 1 — Title screen, 0:01:00 (measured, not kept as a grab)

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=Dk1YhLhogT8 @ 0:01:00 |
| "Rankings" banner | 24% W × 12% H, top-right (x 950–1255, y 30–115) |
| Logo block ("3D Customizable Romance Simulator / Koikatsu Party") | 31% W × 35% H, centre (x 430–830, y 380–630) |
| Bottom menu | 6 text links in one row, y ≈ 625–665 (5.5% H): Start, Load, Character Creation, Extras, Settings, Quit |
| Button size | Text links only, no button boxes; font ≈28 px ≈ 3.9% of screen height |
| Total words in UI | 14 (Rankings 1 + logo 6 + menu 7) |
| Model/world focus | 6 full-height characters span 100% W, ~95% H; no world visible behind them |

### Frame 2 — Character List modal, 0:03:00 — `teardown-frames/koikatsu/frame_03m00_character-list.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=Dk1YhLhogT8 @ 0:03:00 |
| Modal panel | 66% W × 94% H, centred (x 195–1035, y 30–705) |
| Title bar | Full panel width, 5% H, red, "Character List" |
| Filter row | y 65–100: search box + "Club & Personality" checkbox + tabs Name / Date / Club Notes / Personality Notes |
| Card grid | 5 cols × 3 rows = 15 cards; each card ≈10% W × 26% H |
| Scrollbar | Right edge of panel, ≈1.2% W |
| Buttons | Confirm ≈9% W × 5% H; Cancel ≈9% W × 5% H, bottom-right |
| Total words in UI | 13 (Character List 2 + Club & Personality 3 + tabs 6 + Confirm/Cancel 2). Japanese text on cards not counted — illegible at 720p |
| Model/world focus | Panel covers 62% of frame area; blurred classroom visible at edges only |

### Frame 3 — Talk menu (interaction open), 0:07:00 — `teardown-frames/koikatsu/frame_07m00_talk-menu.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=Dk1YhLhogT8 @ 0:07:00 |
| Character | Centre, 32% W (x 420–830), full viewport height |
| Top-left cluster | Portrait medallion 7% W + mood bar 18% W, y 0–45; favour bar directly below |
| Top-right | 2 round icon buttons (hand, eye), each ≈3.5% W × 6% H |
| Right text buttons | 3 stacked: "Gossip", "Romance", "Sexy Talk"; each ≈11% W × 4% H (stack y 295–375) |
| Right icon buttons | 3 squares (≈3.5% W each) beside the text buttons: cursor, lightning, heart |
| Back button | Bottom-left, ≈3% W × 5.5% H |
| Total words in UI | 4 (Gossip 1 + Romance 1 + Sexy Talk 2) |
| Font size | ≈28 px ≈ 3.9% of screen height |
| Model/world focus | Character 32% W; world (hallway) ≈55% of frame area; letterbox bars ≈36% of frame height; UI ≈9% of frame area |

### Frame 4 — Dialogue choice, 0:10:00 — `teardown-frames/koikatsu/frame_10m00_dialogue-choice.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=Dk1YhLhogT8 @ 0:10:00 |
| Dialogue box | 63% W × 25% H, bottom-anchored (x 210–1010, y 540–720) |
| Dialogue text | Name "Meiko" (1 word) + line "Dost thou practice the culinary arts?" (6 words) |
| Dialogue bottom strip | Pink, y 680–720, 5 icon buttons (play, fast-forward, log, mute, settings), each ≈2.3% W × 4% H; close X top-right of box |
| Choice buttons | 2 centred white rounded rects, each 34% W × 6% H: "I cook, yeah." (3 words, y 330–375), "Nope." (1 word, y 390–435) |
| Persistent HUD | Same as Frame 3: top-left portrait+bars, top-right hand/eye buttons, right-edge 3 icon buttons, bottom-left back button |
| Total words in UI | 11 (Meiko 1 + line 6 + choices 4) |
| Font size | Dialogue ≈24 px ≈ 3.3% H; choice text ≈28 px ≈ 3.9% H |
| Model/world focus | Character (Meiko) 25% W centre; world (window/garden) ≈50% of frame area; UI ≈30% (dialogue box + choices) |

### Frame 5 — Map / Call screen, 0:15:00 — `teardown-frames/koikatsu/frame_15m00_map-call.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=Dk1YhLhogT8 @ 0:15:00 |
| Left panel "Club Member List" | 35% W × 83% H (x 25–470, y 40–640); red title bar 4% H; black search box below it |
| Centre panel | 23% W × 65% H (x 480–775, y 90–560), semi-transparent dark; 2 "None" slots, each ≈16% W × 18% H; down arrow; "Call" button ≈13% W × 6% H |
| Right panel "Map List" | 36% W × 83% H (x 790–1245, y 40–640); grid 3 cols × 7 rows = 21 location thumbnails, each ≈11% W × 10% H |
| Location labels (all 21) | 1F Hallway, 2F Hallway, 3F Hallway, Class 1-1, Class 2-1, Class 2-2, Class 3-1, 1F Girls' Bathroom, 2F Girls' Bathroom, 3F Girls' Bathroom, Faculty Room, Mens' Bathroom, Nurse's Office, School Library, Club Room, Manga Club Room, Tatami Room, Gym Storeroom, Gym, School Entrance, Field |
| Back button | Bottom-left, ≈10% W × 5% H, "Back" |
| Total words in UI | 54 (titles 5 + None 2 + Call 1 + Back 1 + 21 labels 45) |
| Font size | Thumbnail labels ≈16 px ≈ 2.2% H; panel titles ≈22 px ≈ 3.0% H |
| Model/world focus | 0% model; world (club room) visible only as blurred backdrop ≈15% of frame; UI panels cover ≈85% |

### Other Koikatsu moments measured (not saved as grabs)

- **Free roam, 0:20:00:** top-centre time pill "Mon / After-school / NEXT" ≈18% W × 4% H; top-right 3 stat bars (Fitness 0/100, Smarts 0/100, Sensuality 0/100) ≈16% W × 8% H + portrait; bottom-left radar circle ≈13% W diameter. 11 words.
- **Character Status grid, 0:25:00:** full-screen grid, 3 cols of character cards; each card has portrait + Name/Birthday/Blood Type/Club + right column (Location, Personality, Koikatsu Club, Relationship, Date); top-right tabs Name / Affection / Switch Info; Back button bottom-left. ≈9 cards visible, ≈35 words per card row-set — not fully counted (cards scroll off-screen).

### Koikatsu — UNMEASURED

- **Collapsed state:** no collapsing/minimising control for any panel is shown in this video; the talk-menu HUD has no collapsed form visible → UNMEASURED (no collapsed state appears in the footage).
- **Character List card text:** Japanese text on the 15 cards is illegible at 720p → word count excludes it (see Frame 2).

### Koikatsu — synthesis

1. Flat-screen UI is panel-heavy: full-screen or near-full-screen panels (Character List 66% W × 94% H; Map List 36% W + Club Member List 35% W = 85% of frame covered).
2. Talking UI is the lightest state: 4 words total (Gossip / Romance / Sexy Talk) in 3 buttons of ≈11% W × 4% H, plus 3 icon-only buttons; the character keeps 32% W and the world ≈55% of the frame.
3. Dialogue is a bottom-anchored box, 63% W × 25% H, with exactly 2 choices of 34% W × 6% H each; dialogue font ≈3.3% of screen height, choice font ≈3.9%.
4. Persistent HUD is small and corner-anchored: portrait+mood/favour bars top-left (≈25% W total), 2 round buttons top-right (≈3.5% W each), 3 icon buttons right edge, back arrow bottom-left.
5. Word counts swing 4 → 54 between states: talk menu 4 words, dialogue 11, title 14, Character List 13, Map/Call 54 (driven by 21 two-to-three-word location labels).

---

## 2. VR Kanojo (Illusion, VR, single-eye mirror view)

- **Video:** https://www.youtube.com/watch?v=-OAmhAu25qE — "VR Kanojo Gameplay Full Game (English Subs No Commentary)", Rob Cram
- **File:** `teardown-frames/vr-kanojo/vr-kanojo.webm` — 1280×720, 851.1 s (14:11), 109,348,511 bytes
- **Video type:** single-eye VR mirror capture, full-frame (no letterbox, no facecam).

### Frame 1 — Clothing drawer, no UI, 0:00:30 — `teardown-frames/vr-kanojo/frame_00m30_drawer-no-ui.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=-OAmhAu25qE @ 0:00:30 |
| Panels | 0 |
| Buttons | 0 |
| Total words in UI | 0 |
| Other | 2 small cyan in-world markers (selection reticles, no text); VR hand fingertip at right edge (x 1210–1280) |
| Model/world focus | World 100%; no character in frame |

### Frame 2 — Scene Select, 0:01:30 — `teardown-frames/vr-kanojo/frame_01m30_scene-select.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=-OAmhAu25qE @ 0:01:30 |
| Panel | 70% W × 92% H, right-anchored floating in-world screen (x 380–1280, y 55–720), slight perspective tilt |
| Header pill | "Scene Select", 47% W × 11% H, centred on panel top (x 530–1130, y 95–175) |
| Button grid | 4 cols × 3 rows = 12 buttons; each ≈12% W × 12.5% H; rows y ≈215–310, 375–465, 520–610 |
| Button texts | Row 1: "From the Beginning" (3), "Textbook Hunt (watch from behind)" (5), "???" (1), "???" (1). Row 2: "Sleepy" (1), "Working Out" (2), "After Eating Bocky" (3), "???" (1). Row 3: "The Black Monster Appears!" (4), "???" (1), "The End" (2) |
| Selected state | "Textbook Hunt" button is pink/red; all others blue gradient |
| Total words in UI | 26 (header 2 + buttons 24) |
| Font size | Button text ≈28 px ≈ 3.9% H; header ≈45 px ≈ 6.3% H |
| Model/world focus | Panel covers 70% W; room (door, shelves, fan) visible in left 30% W only; character not in frame |

### Frame 3 — Subtitle line, no game UI, 0:04:00 — `teardown-frames/vr-kanojo/frame_04m00_subtitle.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=-OAmhAu25qE @ 0:04:00 |
| Panels | 0. No game panel, no buttons |
| Subtitle text | "Uhh, I'm sure it was around" — 7 words, white with drop shadow, x 0–560 (44% W), y 350–390 (5.5% H), font ≈32 px ≈ 4.4% H |
| Subtitle source | Uploader-added English subtitles ("English Subs" video) — NOT in-game UI; in-game UI word count = 0 |
| Model/world focus | Character close-up 32% W (x 580–990), 83% H; bedroom 100% of background |

### Frame 4 — YES / NO prompt, 0:10:00 — `teardown-frames/vr-kanojo/frame_10m00_yes-no.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | https://www.youtube.com/watch?v=-OAmhAu25qE @ 0:10:00 |
| Speech bubble | Blue, 45% W × 17% H, top-centre (x 370–950, y 55–175): "Please eat some!" (3 words), font ≈30 px ≈ 4.2% H |
| YES | Label ≈8% W (x 460–560, y 200–260) over blue smiling-face circle ≈9% W × 17% H (x 455–565, y 255–375) |
| NO | Label ≈6% W (x 720–800, y 185–250) over red frowning-face circle ≈9% W × 19% H (x 715–830, y 240–375) |
| Answer method | Head nod/shake in VR (no button press); the two face circles are the only targets |
| Total words in UI | 5 (bubble 3 + YES 1 + NO 1) |
| Font size | YES/NO ≈55 px ≈ 7.6% of screen height — the largest text measured in any of the 3 games |
| Model/world focus | Character partial at right edge, 18% W; world (bedroom) ≈85% of frame; UI ≈15% |

### Other VR Kanojo moments measured (not saved as grabs)

- **0:02:30, 0:06:00, 0:08:00:** 0 UI panels, 0 words in all three. Character standing / on bed / close interaction with VR hand visible; world 100%.
- **0:12:00:** pure white fade/transition frame — 0 UI, 0 content.

### VR Kanojo — UNMEASURED

- **Collapsed state:** there is no persistent HUD to collapse; Scene Select and YES/NO appear whole and disappear whole → UNMEASURED (no collapsed state exists in the footage).
- **In-headset layout:** the video is a single-eye mirror; true stereoscopic panel placement/scale in the headset cannot be measured from it → UNMEASURED.
- **Touch/grope feedback UI:** no on-screen meter or label appears during touch in the sampled frames → UNMEASURED from this footage.

### VR Kanojo — synthesis

1. Almost no UI at all: 5 of 9 sampled moments have 0 panels, 0 buttons, 0 words — the room and Sakura fill 100% of the frame during play.
2. Only 2 real UI states exist in the footage: Scene Select (1 floating panel, 70% W × 92% H, 12 buttons of ≈12% W × 12.5% H, 26 words) and the YES/NO prompt (5 words total).
3. The YES/NO prompt is the whole interaction language: 1 speech bubble (45% W × 17% H) + 2 face-icon circles (≈9% W each) + head nod/shake instead of buttons; YES/NO type is ≈7.6% of screen height, the biggest text in this teardown.
4. Dialogue has no in-game text box: speech is voice-only, and the only on-screen words during talk are the uploader's subtitles (7 words, 44% W, not game UI).
5. Selection is by gaze/point at world-anchored panels, not screen-space chrome: the Scene Select panel floats in the room at a tilt, and the YES/NO circles float mid-air in front of the player.

---

## 3. VR Paradise (Totem Entertainment, VR)

- **Videos (official Steam store clips — see source note above):**
  - "Tip the girls!" (Steam movie 256767753), 59.2 s, 1920×1080 — `teardown-frames/vr-paradise/steam_256767753_Tip_the_girls.mp4`
  - "Models customization" (Steam movie 256767755), 51.6 s, 1920×1080 — `teardown-frames/vr-paradise/steam_256767755 __Models_customization_.mp4`
  - "Trailer safe for work" (Steam movie 256835552), 84.4 s, 1920×1080 — `teardown-frames/vr-paradise/steam_256835552_Trailer_SFW.mp4`
- **YouTube gameplay videos found but NOT used:** https://www.youtube.com/watch?v=Jo2kcgzt0Rg and https://www.youtube.com/watch?v=cNLJnRPmT9U — both age-gated, no bypass attempted.

### Frame 1 — Interaction menu ("Call her" / "Offer her a drink"), Tip clip 0:00:35 — `teardown-frames/vr-paradise/frame_tip-00m35_interaction-menu.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | Steam movie 256767753 "Tip the girls!" @ 0:00:35 |
| Panel | Dark red, 38% W × 50% H, bottom-right, tilted in 3D space (x 1140–1870, y 545–1080) |
| Header | "ANGELA" (1 word), font ≈60 px ≈ 5.6% H |
| Button 1 | "Call her" (2 words), 30% W × 14% H (x 1170–1740, y 700–850) |
| Button 2 | "Offer her a drink" (4 words), 30% W × 15% H (x 1170–1740, y 870–1030); VR hand points at it |
| Total words in UI | 7 (ANGELA 1 + Call her 2 + Offer her a drink 4) |
| Font size | Button text ≈55 px ≈ 5.1% H; header ≈60 px ≈ 5.6% H |
| Model/world focus | Dancer (Angela) left, 49% W, full height; club world visible ≈60% of frame; panel covers ≈19% of frame area |
| Not game UI | Steam achievement toast bottom-right ("Succès déverrouillé! / Change my mind") — platform overlay, excluded from counts |

### Frame 2 — Customization panel, Customization clip 0:00:25 — `teardown-frames/vr-paradise/frame_cust-00m25_customization-panel.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | Steam movie 256767755 "Models customization" @ 0:00:25 |
| Panel | Dark red, 30% W × 67% H, right-anchored, tilted in 3D space (x 1340–1920, y 360–1080) |
| Header | "MELISSA" (1 word), font ≈35 px ≈ 3.2% H |
| Icon button 1 (face/hair) | Gold icon on dark, ≈9% W × 17% H (x 1410–1590, y 580–760) |
| Icon button 2 (body) | Red-highlighted = selected, ≈12% W × 17% H (x 1620–1850, y 530–710) |
| Labels below buttons | "SKIN COLOR" (2 words), "BREAST SIZE" (2 words), font ≈30 px ≈ 2.8% H |
| Total words in UI | 5 (MELISSA 1 + SKIN COLOR 2 + BREAST SIZE 2) |
| Text buttons | 0 — both actions are icon-only |
| Model/world focus | Model (Melissa) centre-left, 27% W, 87% H, with mirror reflection; panel covers ≈20% of frame area |

### Frame 3 — Money gun, no UI, Tip clip 0:00:55 — `teardown-frames/vr-paradise/frame_tip-00m55_money-gun.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | Steam movie 256767753 "Tip the girls!" @ 0:00:55 |
| Panels | 0 |
| Buttons | 0 |
| Total words in UI | 0 |
| Other | VR hand + money-gun prop bottom-right, ≈21% W × 42% H (x 1290–1700, y 630–1080); dancers on stage at right |
| Model/world focus | Club world 100% |

### Frame 4 — Model close-up, no UI, Customization clip 0:00:05 — `teardown-frames/vr-paradise/frame_cust-00m05_model-closeup.jpg`

| Item | Measurement |
|---|---|
| Video / timestamp | Steam movie 256767755 "Models customization" @ 0:00:05 |
| Panels | 0 |
| Buttons | 0 |
| Total words in UI | 0 |
| Model/world focus | Model centre, 31% W (x 800–1400), 94% H; mirror at right; dark club background |

### Other VR Paradise moments measured (not saved as grabs)

- **Tip clip 0:00:05:** club wide shot, 0 UI, 0 words, world 100%.
- **Tip clip 0:00:15:** money flying, ceiling shot, 0 UI, 0 words.
- **Customization clip 0:00:45:** both VR hands on model, 0 UI panels, 0 words — interaction is by hand contact, no buttons.
- **Trailer 0:00:50:** 1 small cyan circular icon at left (≈2.6% W, unreadable at 1080p, likely a locomotion/teleport marker); 0 readable words; model legs foreground ≈60% W.

### VR Paradise — UNMEASURED

- **Collapsed state:** panels slide in from the screen edge when approaching a dancer / opening customization; no collapsed tab, minimised bar, or peek state is visible in any clip → UNMEASURED (no collapsed state appears in the footage).
- **Wrist-watch object menu:** published reviews describe a watch on the left wrist opening an object menu; it does not appear in any of the 3 Steam clips → UNMEASURED (not visible in available footage).
- **Interaction menu after choosing an option:** what the panel shows after "Call her" or "Offer her a drink" is pressed is not shown in the clips → UNMEASURED.
- **Full uncut gameplay UI:** the YouTube gameplay videos that would show this are age-gated; no bypass was used → UNMEASURED.

### VR Paradise — synthesis

1. UI is a single dark-red diegetic panel, bottom-right, tilted in 3D space: interaction menu 38% W × 50% H with exactly 2 text buttons (30% W × 14–15% H each); customization panel 30% W × 67% H with 2 icon-only buttons (≈9–12% W × 17% H) and 2 text labels.
2. Word counts are the lowest of the 3 games in UI states: 7 words on the interaction menu, 5 on customization, 0 everywhere else sampled.
3. Buttons are the largest of the 3 games in relative terms: 30% of screen width and 14–15% of screen height, with text at ≈5.1–5.6% of screen height — built for pointing with a VR hand, not a mouse.
4. Interaction is mostly buttonless: 4 of 7 sampled moments have 0 UI — tipping is done with a money-gun prop in hand, touching is by hand contact, and the world stays 100% visible.
5. The model's name is the only header on every panel (ANGELA, MELISSA — 1 word each); there is no dialogue box, no subtitle line, and no persistent HUD in any clip.

---

## Cross-game headline numbers

| | Koikatsu Party | VR Kanojo | VR Paradise |
|---|---|---|---|
| Platform / view | PC flat screen, 1280×720 | VR single-eye mirror, 1280×720 | VR, 1920×1080 (Steam clips) |
| Words in talk UI | 4 (Gossip/Romance/Sexy Talk) | 5 (YES/NO + bubble) | 7 (Call her / Offer her a drink) |
| Words in dialogue | 11 (box + 2 choices) | 0 in-game (7 uploader subtitle words) | 0 (no dialogue box) |
| Words in biggest menu | 54 (Map/Call, 21 locations) | 26 (Scene Select, 12 buttons) | 5 (customization) |
| Largest button | 34% W × 6% H (dialogue choice) | 12% W × 12.5% H (scene button) | 30% W × 15% H ("Offer her a drink") |
| Largest UI font | ≈3.9% of screen height | ≈7.6% (YES/NO) | ≈5.6% (dancer name header) |
| UI-free moments sampled | 1 of 7 (free roam still has HUD) | 5 of 9 (0 panels, 0 words) | 4 of 7 (0 panels, 0 words) |
| Dialogue box | Yes, bottom 63% W × 25% H | None | None |
| Persistent HUD | Yes (portrait+bars, 2 round buttons, 3 icons, back) | None | None |
| Collapsed state | UNMEASURED | UNMEASURED (none exists in footage) | UNMEASURED |

## Files

- `teardown-frames/koikatsu/koikatsu.webm` + 4 frame grabs
- `teardown-frames/vr-kanojo/vr-kanojo.webm` + 4 frame grabs
- `teardown-frames/vr-paradise/steam_256767753_Tip_the_girls.mp4`, `steam_256767755 __Models_customization_.mp4`, `steam_256835552_Trailer_SFW.mp4` + 4 frame grabs
- This file: `HS2-TEARDOWN-OTHERS.md`

Status: staged only. Nothing pushed, nothing live.
