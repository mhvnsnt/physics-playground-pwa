# W17 Knee Fix — Mae Okyra + Megami v25 (follow-up to PR #221)

**PR #223** — branch `ceiling/w17-knee-fix`.

**Status: DONE, both knees bend. Videos re-shot at the proof standard
(1280x720, 24 fps, textures on).**

W17 (PR #221) left two knee failures: Mae Okyra's and Megami v25's knees
did not bend visually in the proof videos (f0024 vs f0027 identical legs).
The W17 report blamed "FK controls on IK-driven legs" (`c_leg_fk.l` /
`shin.fk.L`). That diagnosis is **half wrong** — measured below — and the
fix is a re-point of the tools to the bone that actually carries the shin
weights, not a re-roll of the roll-out. Elbows and everything else in the
W17 payload are untouched (verified byte-identical on every re-run number).

## The fix (measured, not assumed)

| Model | W17 child (broken) | Fixed child | Axis | Sign | End bone (sign probe) | Follower (shoot) |
|---|---|---|---|---|---|---|
| Mae Okyra | `c_leg_fk.l` | **`leg_stretch.l`** | Z | −1 | `c_leg_twist.l` | `c_leg_fk.l` |
| Megami v25 | `shin.fk.L` | **`shin.bend.L`** | X | +1 | `shin.twist.L` | `LeftLeg` |

- **No "DEF shin" exists on either rig.** The W17 report's "DEF shin"
  does not exist for Mae (no `*shin*` bone, no `shin` vertex group) or
  for v25 (no `DEF-shin` bone). The shin weights live on:
  - Mae: `c_leg_stretch.l` (412v) + `c_leg_twist.l` (473v) +
    `c_leg_twist_2.l` (397v) + `c_leg_twist_3.l` (277v), all hanging
    under **`leg_stretch.l`** (parent `c_traj`, static after GLB import
    — its driving constraints did not survive the import).
  - v25: `shin.bend.twk.L` (728v) + `shin.twist.twk.L` (600v), under
    **`shin.bend.L`** / `shin.twist.L` (children of `LeftUpLeg`).
- **W17's diagnosis is half wrong.** v25's `shin.fk.L` truly moves **0
  verts on all axes** (FK control, no weights) — that half is right.
  But Mae's `c_leg_fk.l` DOES move the foot (304 verts, max 1210 mm);
  Mae's failure is that the **shin weights hang off the static
  `leg_stretch.l` chain**, not that the FK bone is "on an IK-driven
  leg". Rotating `c_leg_fk.l` swings only the foot — Z−90 swings it
  sideways out of frame (the diagonal object in the W17 video); X+90
  swings it forward out of the tight frame. The shin never moves.
- **Measured bend axis/sign** (visual matrix + numeric probes, 261–302
  shin verts each):
  - Mae `leg_stretch.l`: Z−90 mean d=(−0.124, **−0.478**, +0.354) —
    strongest backward (−Y) displacement, smallest lateral of the four
    (X+90 is mostly lateral +0.394; Z+90 is forward +0.346). Visual:
    Z−90 = shin horizontal pointing backward (anatomical fold).
  - v25 `shin.bend.L`: X+90 mean d=(+0.005, **−0.052**, +0.084) —
    backward; X−90 forward (+0.084); Z±90 lateral only. Visual: X+90
    = shin horizontal pointing backward; combo with `LeftLeg` X+90 =
    clean fold with the foot attached.
- **The shoot needs a follower.** The foot weights live on a separate
  chain that does not follow the shin bone (Mae `foot.l` under
  `c_leg_fk.l`; v25 foot under `LeftLeg`). Posing only the child leaves
  the foot floating at the rest ankle position while the shin folds.
  The shoot now poses a per-joint **follower** bone alongside the child
  at the same axis/sign/angle (Mae `c_leg_fk.l`, v25 `LeftLeg`), logged
  in `tools.json` (`follower` field). The tools build itself poses only
  the child (corrective keys/fans are knee-zone only; the foot is
  irrelevant there).

## Tools re-run (same driver as W17, only the two knee CFGs changed)

| Model / joint | Child | Axis / sign | Sign end dy | Mixed | Tool 1 | Tool 3 (fans) |
|---|---|---|---|---|---|---|
| Mae knee | `leg_stretch.l` | Z / −1 | −0.6088 m | 365 | 4 entries, resid **0.000776 mm** | 5 fans, on **97.34%** / off 51.64%, **pass** |
| Mae elbow | `forearm.l` (unchanged) | Z / +1 | +0.4645 m | 193 | 2 entries, resid 0.0008 mm | 5 fans, on 96.59% / off 77.99%, pass |
| v25 knee | `shin.bend.L` | X / +1 | −0.2001 m | 40 | 4 entries, resid **0.000358 mm** | 5 fans, on 276.62% / off 276.60%, **fail (pre-existing)** |
| v25 elbow | `forearm.fk.L` (unchanged) | X / +1 | +0.0974 m | 97 | 2 entries, resid 0.000358 mm | 5 fans, on 1.30% / off 1.30%, fail (pre-existing) |

- Sign auto-detection picked the measured axis/sign exactly (Mae
  trials: Z−90 −0.6088, Z+90 +0.5327, X−90 +0.1007, X+90 −0.1767;
  v25 trials: X+90 −0.2001, X−90 +0.2161, Z±90 ~0.01).
- **No regression anywhere.** Every re-run number matches W17 exactly
  where the joint is unchanged, and matches W17 on the changed knees
  except the child bone itself: Mae tool-3 97.34/51.64 and tool-1 resid
  0.000776 are identical to W17; v25 tool-3 276.62/276.60 and resid
  0.000358 are identical to W17; v25 slab-front-restored 7.73 mm vs
  W17's 7.67 mm (negligible). Elbows are byte-identical on every field.
- **v25 volume gate still fails — pre-existing, NOT a regression.**
  Knee on 276.62% / off 276.60%, elbow on 1.30% / off 1.30% —
  identical to W17, which recorded it as "knee/elbow on==off (shirt
  slice)": the apex slice polygon is dominated by the shirt/armor
  mesh, so the fans' effect on the leg is invisible to that
  measurement. The fans ARE built (5 each) and drivers staged; the
  video is the proof of whether they read.

## Re-shot videos (proof standard: 1280x720, 24 fps, textures on)

Harness: the p2 proof harness (`shoot_proof.py`) + follower support —
Workbench TEXTURE (the models' real embedded textures), neutral grey
world, framing gate (projection check), clean-frame gate (Rigify helper
cubes deleted). EEVEE was measured at 53.7 s/frame vs 6.3 s Workbench
TEXTURE with no visible gain (p2 measurement) — Workbench TEXTURE is
the default. Segments: walk 48f + knee 12f (0/60/90/full × 3 holds) +
elbow 9f (0/45/90 × 3) + hand 12f (hook take, tracked). 81 frames,
3.375 s each.

| Video | Size | sha256 | Decode |
|---|---|---|---|
| `w17-kneefix-mae-okyra-20261116.mp4` | 174,650 B | `2d01300a912366b123713afa2545326001d247cde2160890eab57fb225661246` | clean |
| `w17-kneefix-megami-v25-20261116.mp4` | 198,647 B | `154c148d39a49bc303474e1688536d3955ce9ecc818df582b69b29b97c5f5dd4` | clean |

### Own-eyes verdicts (frames from the actual renders)

**Mae — knee PASS.** f0048 (0°) legs straight; f0051 (60°) shin
swings back, foot follows; f0054 (90°) shin horizontal backward, foot
attached; f0057 (120°) full fold, boot up behind the thigh, right leg
straight. Textures on (pink boots/white stripes, grey shorts, black
top, white hair), no stray cubes. Walk PASS (full figure, textured,
small like W17). Elbow PASS (0/45/90 bend; f0060→f0066: 18,936 px
changed). Hand PASS (fingers visible, curls across the take).

**v25 — knee PASS.** f0048 (0°) leg straight; f0051 (60°) shin swings
back, foot follows; f0054 (90°) shin horizontal backward, foot
attached; f0057 (120°) full fold, boot up behind the thigh, right leg
straight. Textures on (leather pouches, green leggings, brown boots),
no stray cubes, no black patch. Walk PASS (full figure mid-walk, small
like W17). Hand PASS-weak (gloved hand, fingers visible, slight curl;
517 px changed f0069→f0080).

**Before/after knee numbers** (pixel diff, rest vs full bend):
- W17 Mae f24 vs f27: mean 6.033, 16,263 px — the FOOT swinging
  sideways in (the diagonal object); the shin/knee itself identical,
  straight. The knee did NOT bend.
- W17 v25 f24 vs f27: mean 0.008, 1 px — truly identical. Nothing moved.
- Knee-fix Mae 0° vs 120°: mean 3.12, **36,435 px** — shin folds 120°,
  foot follows.
- Knee-fix v25 0° vs 120°: mean 1.12, **13,432 px** — shin folds 120°,
  foot follows.

## Residuals (named, not hidden)

1. **Mae black patch at the knee fold (60°+).** A glossy black patch
   appears at the inside/back of the knee fold when the knee bends.
   Diagnosed: present with keys+fans muted (a-live == b-muted — NOT
   the tools); absent in MATERIAL shading (clean grey fold — NOT a
   geometry defect); still present with the boot hidden (NOT the boot);
   hiding boot+undies turns the whole leg glossy black. Conclusion:
   Mae's base body mesh carries a glossy **black texture**; the grey
   undie layer covers it; when the knee bends, the undie layer gaps
   at the fold and the black base body shows through. Pre-existing
   model layering, revealed by the knee now bending (W17 never bent
   the knee, so it was never visible). Fixing it = re-weighting /
   repairing the undie mesh at the knee — a model fix, out of this
   lane's scope.
2. **v25 elbow does NOT bend — pre-existing W17 error, NOT a
   regression.** f0060/f0063/f0066 pixel-identical (mean_abs_diff
   0.000, 0 px). W17's v25 elbow frames (n=28/29/30) are ALSO
   pixel-identical (0.000) — W17's "elbow PASS" was wrong. Cause
   (same class as the knee): the elbow tools point at `forearm.fk.L`;
   the skinning lives on `forearm.bend.twk.L` under `forearm.bend.L`.
   The elbow CFG is byte-identical to W17 (all numbers identical), so
   this lane did not touch it. Fix = re-point to `forearm.bend.L`
   (same pattern as the knee) — a follow-up lane, out of this lane's
   briefed scope ("do not touch anything else"). Mae's elbow DOES bend.
3. **v25 volume gate** (above) — pre-existing shirt-slice failure,
   identical numbers to W17.
4. **Walk figures read small** in both videos (same as W17's "small"
   pass) — the framing gate pulls the camera back to fit the walk's
   full range of motion, so the figure is fully in frame but small.
   Head-to-feet, nothing cropped.

## Out of scope (not touched)

Da'Ree's knee (dress-covered) and the served Megami video failure
(morphs mis-evaluating — owner's call) are out of scope, per the brief.
The v25 elbow re-point is the identified follow-up (same pattern as
this lane's knee fix).

## Files in this PR

- `mae-okyra-jcm.json`, `mae-okyra-fans.json`, `mae-okyra-tools.json`
  (re-run log) — corrected knee (`leg_stretch.l`), elbow unchanged.
- `megami-v25-jcm.json`, `megami-v25-fans.json`, `megami-v25-tools.json`
  (re-run log) — corrected knee (`shin.bend.L`), elbow unchanged.
- `W17-KNEEFIX-REPORT.md` — this report.
- No GLB/video bytes in the PR (W17 precedent). Videos + knee stills
  are in `~/workspace/your_files/` as
  `w17-kneefix-mae-okyra-20261116.mp4`,
  `w17-kneefix-megami-v25-20261116.mp4`,
  `w17-kneefix-mae-knee-rest-20261116.png`,
  `w17-kneefix-mae-knee-120-20261116.png`,
  `w17-kneefix-v25-knee-rest-20261116.png`,
  `w17-kneefix-v25-knee-120-20261116.png`.

## Method notes (for the next lane)

- Workdir: `~/workspace/_ceiling-100-20261116/build/w17-knee-fix/`
  (CHECKPOINT.md, tools/, out/, probe_*.py, diag_*.py, matrix_*).
  Driver: `tools/tools_w17_kneefix.py` (W17 driver, only the two knee
  CFGs changed + `follower` logged). Shoot:
  `tools/shoot_proof_kneefix.py` (p2 harness + follower in chain /
  fit-points / render loop). Finish script: `shoot_finish.py`
  (elbow+hand only — the Mae full shoot OOM-killed at f0059 under
  memory pressure from other lanes; the finish script resumed it).
- The v25 GLB import OOMs while other lanes hold memory (484k verts +
  6,678 morphs); the `.blend` route (load a W17 tools `.blend`) is the
  light path for probes/matrices. Do NOT kill other lanes' work.
- The follower is shoot-only metadata (the foot chain does not follow
  the shin weights). The tools build poses only the child.
