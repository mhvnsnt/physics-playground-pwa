# Adri 143 v1 — diagnosis (measured, 2026-11-05)

Jay watched `adri_face_test.mp4` (153 frames, 384×384, 24 fps, 6.375 s,
rendered on Colab T4, `--surgery none`) and said: teeth moving, jaw
moving, mouth NOT opening, lips just moving, eyes twitching and not
closing. "Kind of good — like she can't control her lips and eyes —
but her mouth must open, and eyes rolled back a little would look sexy."
He ordered (1) a better version, (2) a separate O-face branch — eyes
rolled back, jaw open and moving, orgasm face ("O face not old face").

## What the source actually shows (viewed frames)

- Source f0: mouth WIDE open, tongue fully out. CSV jawOpen at f0 is
  only 0.042 — the tracker reads the open mouth as mouthUpperUp
  (0.88/0.93) + smile, not jawOpen. The tracker under-reads jaw at
  extreme open poses; the blendshape values are not the mouth.
- Source f367 (jawOpen peak 0.871): mouth open in an O shape, tongue
  out, eyes up-left. The v1 render at the same frame shows lips nearly
  closed with a sliver of teeth.
- Source f442 (pucker peak 0.984, sustained f428–456): strong pucker.
  The v1 render shows a decent pucker — lips pushed forward, slightly
  parted.
- Eyes: eye_open_l/r stays 0.08–0.20 the whole clip; eyeLookDown
  median ~0.8. Her eyes are open-but-downcast with heavy lids, never
  shut except brief blinks (eye_open dips to 0.07–0.11 at f143, f338).

## Root cause 1 — the div2 clamp (jaw + everything): MEASURED

v1 keyed every `_div2` shape key at `min(1.0, 2×value)`
(`apply_face_timeline.py`). A `_div2` key at 1.0 is only HALF the Daz
morph — the compensation needs the key to reach 2.0 at full value, and
the v1 clamp threw away the top half of every channel:
- jawOpen 0.871 → key 1.0 = half the jaw morph. 177 frames have
  jawOpen > 0.5, i.e. the jaw key is PINNED at half-open for 177
  frames. The jaw moves (teeth shift) but the mouth never opens.
  No full-strength `facs_cbs_JawOpen` key exists on Adri Mesh — the
  div2 key is the only jaw-open key (verified by decompressing the
  Zstd .blend and listing its 340 facs strings).
- mouthClose is ~0 everywhere (max 0.024) — nothing in the data holds
  the mouth shut. The shut mouth is purely the under-driven jaw key.
- Blink keys likewise capped at half: blink 0.34 baseline × 2 = 0.68
  key, i.e. ~1/3 closure at best, so eyes never close.

Fix (v2): `_div2` keys keyed at `2×value`, cap **2.0** (not 1.0), in
`apply_face_timeline_v2.py`. Non-div2 keys stay capped at 1.0.
Test stills (jaw f368, pucker f443, smile f175) are the control: if a
channel looks overdriven at 2×, cap it per-channel and re-bake.

## Root cause 2 — blink baseline (eyes twitch, never close): MEASURED

Tracked eyeBlinkLeft median 0.340 (mean 0.329), eyeBlinkRight median
0.111. The signal sits on a high floor because the subject looks down
with heavy lids — the "episodes" > 0.3 run 48–81 frames (f3–50,
f142–222, f249–307). Those are NOT blinks; they are downcast gaze.
Real blinks are fast rises of ~0.1–0.3 above the floor (f141–143,
f228–230, f355–356, f370–371, f405–411, f423–427, f431–438). Keyed raw
at 2×, the lids jitter around 2/3 closed for half the clip and no
closure ever reads — exactly Jay's "twitching, not closing". The
every-3rd-frame render sampling makes it worse (a 3-frame blink can
land between rendered frames).

Fix (v2, in `build_timeline_v2.py`): event-based conditioning.
Detect blink events from fast rises (prominence ≥ 0.08 over the
preceding 10 frames), render each as a 7-frame closure profile
(rise 2f, hold 2f, fall 3f — always covers ≥ 2 rendered frames).
12 left events, 7 right events; every one cross-checked against an
eye_open dip in `v143_eyes_lips.csv` (min 0.07–0.21 near each event).
Event TIMES are tracked; closure DEPTH is a mapping correction, same
honesty class as the div2 fix. Everywhere else blink = 0 (eyes open;
the downcast is carried by the untouched tracked eyeLookDown keys).

## Root cause 3 — teeth (consequence, not a separate bug)

The jaw morph moves the lower teeth while the lips stay shut (cause 1)
and the upper-lip keys are saturated (mouthUpperUp 0.88 → key 1.0 from
frame 0), so teeth slide behind closed/pulled lips. No separate teeth
fix: opening the jaw properly (cause 1) parts the lips with the jaw,
so the teeth read naturally. Lip parting is additionally carried by
the tracked mouthUpperUp/mouthLowerDown keys (medians 0.61/0.71 and
0.29/0.37 — the lips DO lift/drop in the data).

## What v2 changes, per channel

| Channel | v1 | v2 |
|---|---|---|
| jawOpen (`facs_cbs_JawOpen_div2`) | min(1.0, 2×v) → 1.0 at peak (half morph) | min(2.0, 2×v) → 1.74 at peak (87% of full morph) |
| All other `_div2` keys | min(1.0, 2×v) | min(2.0, 2×v) |
| Non-div2 keys | v | v (unchanged) |
| eyeBlink L/R | raw signal × 2 (floor 0.34 → lids 2/3 shut) | event-based closures (12 L / 7 R events, tracked times); 0 elsewhere |
| Everything else | tracked | tracked, unchanged |

## O-face branch (AUTHORED)

`face_timeline_oface.json` = v2 + an authored pose blended in over
f300–330 (smoothstep), held to f456: eyeLookUp → 0.9 (eyes rolled
back), blink floor 0.45 (heavy lids), jawOpen → max(tracked, 0.95)
with slow authored sway ±0.06 at 1.5 Hz ("jaw open and moving"),
pucker ×0.4, funnel → 0.55, lowerDown → 0.6, upperUp → 0.5,
eyeWide ×0. Jaw stays ≥ 0.89 over f350–456. Labelled AUTHORED in the
file, the report, and the video name. Never presented as tracked.

## Still open / not fixed by v2

- Tongue: NO tongue channel in the tracker data (MAPPING.md). The
  source has her tongue out the whole clip; Adri's rig HAS
  `facs_bs_TongueOut` keys. v2 leaves the tongue still (stated
  limitation, as in v1). An authored tongue-out is available on
  request — it was NOT added because Jay's spec was eyes + jaw.
- The div2 2.0 cap is principled (half-strength morphs need 2×) but
  UNVALIDATED on this rig until the stills are viewed: smile
  (0.95 → 1.90) and upper-lip (0.93 → 1.86) could overdrive. The
  stills set includes the smile peak (Blender f175) exactly for this.
- Blink event detection found 12 L / 7 R events; if a still shows a
  missed blink or a false closure, the event list in
  `timeline_v2_report.json` is the place to correct it.
