# 903 split — cut list (PySceneDetect, verified by stills)

Source: v903.mp4 (10,382,347 B, SHA c610fbd5…, 1080×1920, 30 fps, 1335f,
44.535 s). Whole-file v3 run: gate PASS (ok 0.724), viewer FAIL on old20
meters only, overlay v903_overlay_v2.mp4.

Detector: PySceneDetect 0.7.2, ContentDetector threshold 27.0,
min_scene_len 15f, run on v903_h264.mp4 (1335f, 1:1 frame map with the
AV1 source). 12 scenes. Labels verified from one mid-frame still per
scene (splits/probe/contact_sheet.png).

## Scenes

| scene | frames | len | label |
|---|---|---|---|
| 0 | 0–108 | 109f | BATTING grey — woman, grey top + grey leggings, barefoot, "Dude forgot he's the cameraman" |
| 1 | 109–233 | 125f | BATTING black — woman, black sports bra + grey shorts + black socks, "Send this to your teammate who skips practice" |
| 2 | 234–439 | 206f | MAN 1 — long locs + gold chains, indoors |
| 3 | 440–465 | 26f | BATTING grey (insert) |
| 4 | 466–536 | 71f | MAN 1 |
| 5 | 537–583 | 47f | MAN 2 — bearded, white T-shirt, in a car |
| 6 | 584–601 | 18f | BATTING black (insert) |
| 7 | 602–636 | 35f | MAN 2 |
| 8 | 637–766 | 130f | MAN 1 |
| 9 | 767–806 | 40f | BATTING grey (insert) |
| 10 | 807–901 | 95f | MAN 1 |
| 11 | 902–1334 | 433f | MAN 1 |

## Batting segments (Jay's pick: mocap JUST these)

| seg | global frames | len | outfit | file |
|---|---|---|---|---|
| B1 | 0–108 | 109f | grey | splits/v903_B1.mp4 |
| B2 | 109–233 | 125f | black | splits/v903_B2.mp4 |
| B3 | 440–465 | 26f | grey | splits/v903_B3.mp4 |
| B4 | 584–601 | 18f | black | splits/v903_B4.mp4 |
| B5 | 767–806 | 40f | grey | splits/v903_B5.mp4 |

Total batting: 318f. Talking heads: 1017f (skipped entirely — not tracked,
no face work, per Jay's pick).

Notes:
- Grey vs black may be the same woman in two outfits or two women —
  UNCONFIRMED from stills. Each cut is its own segment; nothing merged.
- The rough scene times from the earlier research (3.6, 7.8, 14.7, 15.5,
  17.9, 19.5, 20.1, 21.2, 25.6, 26.9 s) were NOT used as cuts. The real
  boundaries above are content-verified. (Two of the rough times happen
  to land on real cuts: 3.6 s = f108, 7.8 s = f234.)
- Scenes 2/4/8/10/11 are all MAN 1 — the detector may have split one
  continuous reaction take on head movement. Irrelevant here: no men's
  bits are used at all.
- Segment clips cut frame-exact with ffmpeg select filter + libx264 crf 18;
  frame counts verified equal to the scene lengths.
