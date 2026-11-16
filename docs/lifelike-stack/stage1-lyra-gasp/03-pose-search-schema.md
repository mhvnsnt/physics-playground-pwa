# 3. Pose Search schema design — OUR female heroine skeleton (STAGED)

**Status: STAGED.** A design on paper, not a created asset. A Pose Search
Schema is made in the Editor (Content Browser → Animation → Pose Search
Schema), one per skeleton. Nothing here has been created. The JSON draft
`pose-search-schema.json` is the checkable form of this design.

**Plain words:** the schema is the list of questions the game asks every
frame: "where is she heading, how fast, where are her feet, how fast are
they moving?" Each question has a weight (how much it matters). The
database holds every pose from every clip, already answered. The search
finds the stored pose whose answers are closest to the live questions.

## The skeleton question — decide this first in the Editor

GASP's animations are authored for the **UE mannequin skeleton**
(Manny/Quinn). Our heroines are NOT that skeleton:

| Heroine | Source rig (verified on disk) | Notes |
|---|---|---|
| Adri (favourite #1) | `Adrii_v5.2.blend`, "Adri Rig", 727 joints, 557 shape keys | Diffeomorphic/Genesis-based. Face mapping 47/52 ARKit channels verified. |
| Original Kiriko ("Kimiko") | `kiriko_work.blend`, Genesis armature `Kiriko`, 246 bones (Rigify 624-bone armature skins nothing — do not drive it) | Genesis is Rigify-driven: 258 COPY_TRANSFORMS / STRETCH_TO overrides must be muted at bake/render or the bake is cancelled. |
| Pond | `pond_boots_work.blend`, "tsuyu rig", 224 bones | Boots/goggles/suit are accessories, off in the nude base. |

**Recommendation (STAGED, Editor pass to confirm): one canonical heroine
skeleton in UE, based on the UE mannequin skeleton with female
proportions, and all three heroines retargeted onto it** via IK
Retargeter (see `04-`). That is what makes GASP's 500+ clips usable
directly and lets one Pose Search Schema + one database serve all three
heroines. If instead each heroine keeps her own skeleton, then each
needs her own Schema + Database + Chooser — three times the work and
three times the memory. Record the decision in the Editor pass; do not
assume it.

**What must NOT happen:** do not scale the heroine mesh to fit the male
mannequin, and do not squash her proportions onto Manny. Proportion
differences are handled in the IK Rig (bone lengths, pelvis width) and
in the schema weights, not by deforming the model.

## GASP-default vs what must change for a female skeleton

| Item | GASP default (male-presenting mannequin) | What changes for our heroine |
|---|---|---|
| Query shape | Classic 27-dim query: current pose + future trajectory (positions/facing 20/40/60 frames ahead), foot positions/velocities, hip velocity | Same shape, different numbers. Keep the 27-dim shape — it is the proven form — but re-measure every weight and range on female data (below). |
| Hip / pelvis | Male pelvis: narrower, stride driven by leg length | Wider pelvis relative to shoulders; pelvis rotation ~8–10° in walk vs ~5° male, lateral sway larger (research report §5). Hip velocity weight goes UP — her walk reads in the hips. Measure hip width + leg length from the heroine mesh in the Editor; do not copy GASP's numbers. |
| Stride | Longer stride, wider step width | Narrower step width, shorter stride at the same speed; heel strike softer, toe-off more pointed. Stride Warping scale (see `05-`) must be re-tuned or her feet will slide at every speed. |
| Arm swing | Larger amplitude, elbows in | Smaller amplitude, elbows slightly out. Arm bones are NOT in the search query (the query is hips/feet/trajectory) — but the DATABASE clips must be female walks or the picked pose will swing her arms like the mannequin. That is why the female dataset (`04-`) matters more than the schema. |
| Foot size / contact | Mannequin foot proportions | Foot position/velocity weights stay, but the foot-lock heights and the Foot Placement trace offsets must be re-measured to her foot length — a heel that is 2 cm off reads as floating. |
| Database content | 500+ male-presenting locomotion clips | GASP clips are the starter library only. The heroine database must be re-built with her retargeted clips (female walks, turns, starts/stops) weighted ABOVE the GASP defaults for locomotion, or the search will keep picking male-gait poses. See `04-`. |
| Schema asset | One schema per skeleton (Epic rule) | One schema for the canonical heroine skeleton. If a second skeleton appears later, it gets its own schema — never share one schema across skeletons. |

## The query — 27 dimensions (design allocation, verify in Editor)

From the research report §1: the classic query is current pose + future
trajectory (positions/facing 20/40/60 frames ahead), foot
positions/velocities, hip velocity — 27 dimensions total. The split
below is this stage's PROPOSED allocation (STAGED, not Epic's verbatim
schema — GASP's shipped schema is the starting point in the Editor and
this allocation is checked against it, not assumed to match it):

| Group | Dims | What it asks |
|---|---|---|
| Future trajectory | 9 | 3 samples (20 / 40 / 60 frames ahead) × (X position, Z position, facing angle). This is the "where is she going" half — the most important group. |
| Hip velocity | 3 | Hip velocity vector (X, Y, Z). How fast her centre is moving, including up/down (stairs, slopes). |
| Left foot position + velocity | 6 | Foot position (X, Y, Z) + foot velocity (X, Y, Z), in character space. |
| Right foot position + velocity | 6 | Same for the right foot. |
| Current pose (root-relative) | 3 | Root-relative heading + pelvis orientation (yaw/pitch/roll of the pelvis vs the root). Keeps the search from picking a pose facing the wrong way. |
| **Total** | **27** | |

Weights (STAGED starting values, tune by watching her walk — never
ship untuned weights):

- Trajectory: highest (1.0). If the future path is wrong, nothing else
  matters — she will pick a pose going the wrong way.
- Foot velocity: high (0.8). This is what kills foot sliding: a planted
  foot must match a stored planted foot.
- Foot position: medium-high (0.6).
- Hip velocity: medium (0.5), raised for the heroine vs GASP default
  because her walk reads in the hips (see above).
- Pelvis orientation: medium (0.5).

Sampling note: "20/40/60 frames ahead" is at the database's sample
rate. Confirm the sample rate in the Editor (GASP samples the database
at fixed intervals; if our clips are 30 fps and GASP expects a different
rate, the trajectory samples land at the wrong times — check, do not
assume).

## Database structure (STAGED)

- **One Pose Search Database per locomotion set**, per skeleton:
  `PSDB_Heroine_Locomotion` (walk/run/turn/start/stop/idle), built from
  the female dataset in `04-` + selected GASP clips retargeted to the
  heroine skeleton.
- **Separate databases for separate jobs** (GASP 5.8 pattern — a Chooser
  can hold several internal databases): `PSDB_Heroine_Interactions`
  (sit/lie/get-up, Pose Search Interaction Assets in 5.8),
  `PSDB_Heroine_Play` (dance, exercise — later, not stage 1).
- **What goes in the database:** animation sequences ONLY, already
  retargeted to the heroine skeleton, already cleaned (see the cleanup
  bar in `04-`). Never put a raw tracked clip, a T-posed file, or an
  uncleaned retarget in the database — the search will pick its flaws
  and play them.
- **Motion Extractor pass:** run the Motion Extractor over every clip
  going in, so each pose carries baked foot speed/height curves. Foot
  Placement (`05-`) depends on those curves; without them it guesses.
- **Continuity + search settings:** start from GASP's shipped database
  settings (search interval, continuity bonus, blend times). Change one
  setting at a time and watch her walk — never re-tune the whole
  database at once.

## Chooser tables (STAGED)

- **One Chooser asset for locomotion:** `CH_Heroine_Locomotion`.
  Columns: movement state (idle / walk / run / turning / starting /
  stopping), speed, direction, slope, carrying/prop state. In 5.8 the
  Chooser holds a **Pose Match Column**: it runs a motion match on any
  valid animation that uses it and outputs the best one. The Chooser
  also holds the internal Pose Search Databases (one per column group,
  per the 5.8 blog).
- **The quality switch lives here** (see `05-`): the Chooser picks the
  motion-matching column on High and the state-machine/BlendSpace
  column on Low — same clip library underneath, different picker.
- **BlendStack setup:** the Chooser's output feeds a BlendStack (the
  5.8 Mover pawn pattern). Blend Spaces can sit inside the Chooser +
  BlendStack too — GASP 5.8 demonstrates slope BlendSpaces this way.
  Keep the BlendStack's blend times short for locomotion (snappy
  response) and longer for idle → walk (weight shift reads).

## What the Editor pass must record (owed)

1. The canonical heroine skeleton decision (one skeleton vs per-heroine)
   + its bone count + hip width / leg length measured from the mesh.
2. The shipped GASP schema values it started from, and every weight
   changed from them, with the reason.
3. The database clip list with counts (GASP clips vs our retargets),
   and the first video of her walking with motion matching.
