# Honeybebou Face — Performance Study

Source: Facebook reel 2375345066557785 by Honeybebou, posted 2026-11-17 08:19 EST,
caption "cosplay #clowngirl #ahegao". 1440x2560, AV1, 30 fps, 216 frames, 7.2 s.
Repo release: `honeybebou-face-20261117`, reel.mp4 sha256
`e53b30083cc155f9ac802c5cca214695091a0e3e6adfd8ca85cbaf9212525e42` (pull-back verified).
Method: filmstrip + 7 full-res key frames watched by eye; MediaPipe Face Landmarker
(478 pts + 52 ARKit) + Hand Landmarker tracked on all 216 frames (tracked.json);
tongue measured by green segmentation (tongue.json); curves W5-cleaned
(pop repair first, gap fill, One Euro) into drive.json. All numbers below are
measured, not estimated.

## The performance, beat by beat (30 fps)

The reel STARTS in the beat — there is no slow build-up. The tongue is out
from frame 0.

| Frames | Time | Beat | What happens (seen + measured) |
|---|---|---|---|
| 0–47 | 0.00–1.57 s | BEAT 1 — tongue out + hook | Index fingers hooked inside the mouth corners, mouth pulled wide. Long green tongue fully out, hanging past the chin. Eyes rolling/crossed: one eye up-in, the other rolled up showing mostly white (ahegao cross). Green present throughout (118k–161k green px/frame). |
| 48–59 | 1.60–1.97 s | Transition — tongue retracts | Tongue pulls back in (green 86k → 46k → ~3k). Mouth stays wide. |
| 60–71 | 2.00–2.37 s | Widest mouth, tongue hidden | Mouth at its widest with NO tongue visible. mouthStretchRight 0.899 @f58, mouthSmile L/R ~0.99 @f71–75. The lateral pull is the dominant signal, not jaw drop. |
| 72–95 | 2.40–3.17 s | BEAT 2 — tongue out again | Tongue comes back out (green patch visible inside the mouth @f72, then full extension). Eyes squinting. |
| 96–107 | 3.20–3.57 s | Mid-wiggle, tracker blind | Face tracking lost for 12 frames (fastest motion + finger occlusion). Gap-bridged, not tracked — flagged, not faked. |
| 108–143 | 3.60–4.77 s | BEAT 2 continued — wiggle | Tongue fully out, hanging straight down over the collar, wiggling side to side (lateral centroid oscillation, measured). Eyes crossing/rolling (eyeLookInRight 0.531 @f127). Tongue extension peaks @f142. |
| 144–155 | 4.80–5.17 s | Tongue out, hands emerging | Tongue still out; jawOpen peaks 0.602 @f156. Hands start becoming trackable (f153+). |
| 156–179 | 5.20–5.97 s | RELEASE | Tongue in (green = 0 from f156). Fingers leave the corners, mouth closes toward a smile. Eyes roll up (eyeLookUp 0.558 @f178), blink @f182 (0.51–0.56). |
| 180–215 | 6.00–7.17 s | FINAL POSE | Gentle closed-lip smile, hot-pink glossy lips with orange-red painted smile extensions at the corners. Eyes on camera. Brows up (browInnerUp 0.849 @f202). Gold hoops, flower clips, collar full. |

## The mouth pull (the hook beat, measured)

- The pull is LATERAL, from the fingers, not from the jaw: mouthStretch L 0.888 / R 0.853,
  mouthSmile ~0.99, while jawOpen averages 0.035 and peaks only 0.602.
  Adri's hook v3 (katyana source) peaked at corner drag +8.0 mm; this pull is
  visibly wider — the corners go past the cheek line and the mouth opens into a
  near-rectangle. The drive must carry the stretch channels at full gain, not
  just the jaw.
- Fingers: INDEX fingers hooked INSIDE the mouth corners, pulling outward;
  other fingers curled below the chin. Both hands at once, symmetric.
  A thin silver ring on her right ring finger.
- Teeth: braces (metal brackets) on BOTH upper and lower front teeth,
  visible whenever the mouth is open. A likeness model needs them.

## The tongue (measured, not assumed)

- It is her REAL tongue, coated vivid green on the top surface (candy/food
  colouring), pink at the edges and underneath, glossy/wet. It is NOT a prop
  tongue: it bends, wiggles, and retracts like a tongue.
- Extension: from inside the mouth to well below the chin, over the collar —
  roughly 400 px of travel in a 2560-px-tall frame (~16% of frame height).
- Wiggle: lateral (side-to-side) oscillation while fully extended, measured
  as the green centroid's x-deviation from its slow trend.
- MediaPipe tongueOut reads 0.000 on every frame (confirmed, same as the
  Nov 8 katyana take) — the tongue envelope here is measured from the video
  by green segmentation (tongue.json), not from the blendshape.

## The eyes

- The ahegao cross: the two eyes do NOT look the same way. One eye looks
  up-in, the other rolls up showing mostly white; they swap and roll through
  the tongue beats. eyeLookUp peaks 0.558 @f178; eyeLookInRight 0.531 @f127.
- Heavy black spiky false lashes, top AND bottom. Silver glitter on the
  lower lids. The lashes + paint make the eye tracking noisy — eyeLook
  channels are the least clean curves in the set (flagged in metrics.json).

## Likeness notes — face paint, hair, collar

- Base: matte WHITE over the whole face.
- Brows: natural brows visible under pink/orange/purple blended shadow; thin
  HOT-PINK arched lines painted ABOVE the brows (drawn-on clown brows).
- Eyes: heavy black spiky false lashes (top + bottom); silver glitter lower
  lids; pink/orange/purple shadow blended up to the brow; small black dots
  at the outer eye corners; a thin black swirl line from the outer left eye
  down the cheek.
- Nose: bright CYAN-BLUE glossy painted tip (a circle on the nose tip).
- Cheeks: small blue/teal teardrop dots on each cheek.
- Lips: HOT-PINK, glossy, overlined (painted beyond the lip line); in the
  final pose, orange-red painted smile extensions at the corners.
- Teeth: braces, upper + lower.
- Hair: curly/wavy brown, shoulder-length, with small flower clips
  (pink, orange, yellow).
- Collar: WHITE pleated ruff, fan-shaped, pink inner lining.
- Accessories: thin silver ring (right ring finger); gold hoop earrings.
- Skin (neck/chest/shoulders): light-medium tone.

## Connection to the Adri hook beat

This is the real-world version of the Adri finger-cheek hook (katyana source,
facebook.com/reel/1671531537709193): same gesture — index fingers hooked in
the mouth corners, mouth pulled wide, tongue out. Differences that matter
for the drive:
1. The pull here is WIDER (mouthStretch 0.89 vs hook v3's +8.0 mm corner drag).
2. The tongue here is LONG and green-coated, and it WIGGLES while out —
   the hook v3 tongue was kinematic and clipped the teeth/lips (Child B's
   finding, still open). This performance is the test case for the XPBD
   tongue sliding over teeth/lips without clipping.
3. The eyes cross/roll AT THE SAME TIME as the pull — the hook v3 had no
   eye component. The eyeLook channels must drive Adri's eye bones, not
   sit idle.

## Mocap findings (measured)

- Face tracked 151/216 (70%). Missing: f27–50 (24f, hook-in + early tongue),
  f96–107 (12f, mid-wiggle) + scattered singles. Gap-bridged (W5 stage 1).
- Hands tracked 9/216 (f153–161, release only). Palms are out of frame during
  the hook, so the Hand Landmarker cannot find them. The finger-hook drive
  reuses the landed W6 hook_hands clip — stated plainly, not re-tracked.
- tongueOut: 0.000 all clip (MediaPipe gives no tongue). Tongue envelope
  measured by green segmentation: present 155/216f, extension peak @f142.
- cheekSquint: 0.000 all clip. eyeWide: max 0.06 (negligible).
- W5 cleanup (mandatory order): pop repair FIRST — 38 frames across 9 channels
  (mouthStretchLeft 3, mouthLowerDown 5/4, browOuterUp 2/6, eyeBlink 3/3,
  eyeLookDown 6/6); gap fill 65 frames; One Euro face profile (2.0/0.10).
  Gains per retarget.py (jawOpen 1.30, stretch 1.05, blink clip-0.05*1.30).
  No AMP anywhere.
- Drive: drive.json {fps 30, count 216, frames: [{i, t, ch: {52 ARKit},
  tongue: {ext, wiggle, green_px, present}, head: {yaw, pitch, roll}}]}.
  Head pose from the face transformation matrix (yaw/pitch/roll, One Euro).
- Mapping: mapping.json (ARKit-52 → Adri bones, 47 mapped / 4 candidate /
  1 unmapped — cheekPuff). Live 557-morph chain BLOCKED (no Adri source
  blend exists) — the drive is bone-based + FSMP/XPBD layers, NOT a live
  morph drive. What is live vs baked is stated in the render report, not
  here — this study records the performance, not the render.

## Files
- Source reel: repo release `honeybebou-face-20261117` (reel.mp4, sha256 e53b3008…)
- tracked.json (2,130,289 B), tongue.json, drive.json (330,120 B), metrics.json
- Filmstrip: filmstrip.png (6x4 @ 3 fps); key frames: key_f01–f07 (f0/36/72/108/144/180/215)
