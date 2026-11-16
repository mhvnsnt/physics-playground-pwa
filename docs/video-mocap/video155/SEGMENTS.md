# Video 155 — segment map (Jay's segment rule)

Source: FDown recovery, 15,256 frames at 120 fps, 127.133 s, 720×1280 working copy.
Method: ffmpeg scene detection at threshold 0.4 (16 cut times) PLUS a 2-second
sample sweep (64 frames, e001–e064) viewed by eye, PLUS direct frame checks
after tracking (see correction note). The 0.4 threshold MISSED several cuts
between similar-looking gym clips, so boundaries marked "~" are bracketed by
the 2 s samples (cut falls between the two named sample times), not
frame-exact. Never average subjects or outfits across a cut. The tracker
runs on the full file; segments are a reporting split, not a tracking split.
Lead subject only in every segment; men appearing at the edge or behind are
background, never tracked as the subject.

Times are seconds; frames = time × 120.

| # | Frames (approx) | Time (s) | Label | Content (from samples) |
|---|---|---|---|---|
| 1 | 0–~1320 | 0–~11 | FEMALE, single | Curly hair, brown "07" jersey + pink leggings, posing/turning on gym turf, close-up then side/back |
| 2 | ~1320–2529 | ~11–21.08 | FEMALE, single | Black "WANDERER" tube top + black skirt, frontal posing + hand gestures, mirror gym (mirror figures are reflections) |
| 3 | 2529–~3120 | 21.08–~26 | FEMALE, single | Light purple tee + light blue shorts, back to camera, bent over / walking away, JERA Fitness Club mirror wall (other people visible in mirror only) |
| 4 | ~3120–~3600 | ~26–~30 | FEMALE, single (man at edge) | Snakeskin jumpsuit, barbell squat, man partially at frame edge in some frames — lead female only |
| 5 | ~3600–~4560 | ~30–~38 | FEMALE, single | Black "FITJAZZ" crop + black shorts, jump rope in hand, back/side views |
| 6 | ~4560–5249 | ~38–43.74 | FEMALE, single | Patterned sports bra + light pink leggings, arm stretch beside a barbell |
| 7 | 5249–5669 | 43.74–47.24 | FEMALE, single | Yellow crop top + dark leggings + yellow leg warmers, back view, walking/posing |
| 8 | 5669–6433 | 47.24–53.61 | GROUP, lead female | Woman in pink bra + pink shorts standing, man in UCLA jersey doing step exercise beside her — lead-subject-only (woman). WARNING: silhouette-mask widths in this segment span BOTH people (see REPORT.md), so its mask medians are not one person's widths. |
| 9 | 6433–7005 | 53.61–58.38 | FEMALE, single | Yellow tie-dye romper + yellow leg warmers, side view, walking/posing |
| 10 | 7005–~7560 | 58.38–~63 | FEMALE, single | Dark grey crop + leggings, braids + glasses, frontal posing |
| 11 | ~7560–7947 | ~63–66.23 | FEMALE, single | Beanie + black sports bra + yellow leggings, standing on turf, drinking from a bottle |
| 12 | 7947–8818 | 66.23–73.48 | GROUP-background, lead female | Green set, agility-ladder drill, man in red standing behind — lead female only |
| 13 | 8818–9532 | 73.48–79.43 | FEMALE, single | Light grey set, long dark hair, walking/posing |
| 14 | 9532–10272 | 79.43–85.60 | GROUP-background, lead female | White bra + pink leggings, medicine-ball lift, man in red behind — lead female only |
| 15 | 10272–10792 | 85.60–89.93 | GROUP-background, lead female | Black Nike bra + black shorts, frontal posing on turf, man behind — lead female only |
| 16 | 10792–11585 | 89.93–96.54 | FEMALE, single | White crop top + brown leggings, glasses, frontal standing/posing, hands on hips |
| 17 | 11585–12720 | 96.54–106 | FEMALE, single | Grey leggings + strappy-back top, walking/posing, lunge/stretch, hands on hips. Includes a brief (~0.5 s) camera pan-away to empty turf around 105 s, after which the same woman is back in frame — the pan-away is a cutaway inside this clip, NOT its own segment (see correction note). |
| 18 | 12720–13451 | 106–112.09 | FEMALE, single | Dark grey jumpsuit + head covering + glasses, frontal posing |
| 19 | 13451–15256 | 112.09–127.13 | FEMALE, single | Blue set + white headphones, posing/dancing in a modern gym (cable machine), back/side/front turns; final frame fades to black |

Scene-detection cut times at threshold 0.4 (seconds): 12.558, 21.075, 32.808,
43.742, 47.242, 53.608, 58.375, 66.225, 73.483, 79.433, 85.600, 89.933, 96.542,
101.333, 112.092, 127.125 (fade to black).

CORRECTION (after tracking, frame-checked 2026-11-05): the first draft of
this map listed a standalone empty-gym segment 18 at 101.33–106 s. That was
wrong. Direct frame checks proved it: at 102 s and 104 s the grey-strappy-set
woman is in frame (lunge, then standing), at 105 s the camera swings to
empty turf, and at 105.5 s she is back in frame (standing, hands on hips).
The empty bit is a sub-second pan-away inside the grey-set clip, so the
final map has 19 segments, not 20: old 17 + old 18 merged into seg 17
(11585–12720), old 19 → seg 18, old 20 → seg 19. Per-segment counts in
REPORT.md and v155_segments_counts.json use this corrected map.

No poke, press, or dent appears in any sampled segment. No segment is a
walk cycle, a dance routine, or a face close-up: this reel is a gym
posing / fitness montage. Use per segment only, never as one person's
measurements and never as one continuous motion.
