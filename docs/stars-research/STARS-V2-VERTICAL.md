# Stars research v2 — VERTICAL branching doc

Staged research only. Nothing downloaded from a paywalled or leak source,
nothing pushed, nothing claimed collected that is not on disk with a REPORT
behind it. Adults only. Public names/handles only. System-level technical
language only (posture, framing, rhythm, body type, tracker channels).
No porn video links, no scraped paywalled material, no guessed URLs,
no gate/paywall/sign-in bypass. This file does NOT overwrite `STARS-V2.md`
(v2) or `STARS.md` (v1) — it branches DOWN from every v2 lane into
sub-variants, depth, and more performers, with the same status rules.

## Status key (same as v2, same as the faces/acts catalogs)

- **OWED** = no video by that person / for that lane in the library; needs
  a Jay-sent link, duplicate-checked by share code AND reel/post ID, then
  the pinned download route, then full deeper mocap.
- **TRACKED** = real channel data in a library CSV (blendshape, pose, or
  hand track with a real peak). A visible action in frames is NOT tracked
  until a channel measures it.
- **AUTHORABLE** = a model control exists (bone or morph) so the action
  can be driven, but no tracked source segment exists yet.
- **List-level only** = a public list associates a name with a lane.
  That is NOT a claim about any single scene, and NOT a claim a clip
  by that person is collected. Jay's clip is what verifies a lane.
- Handles are given ONLY where a public source verified them; otherwise
  "handle not verified — do not guess".
- **Model first:** Adri — thick, physics-ready; first for bounce, hip
  sway, jiggle-heavy and thick-proportioned motion, and for all body-led
  act timing (rhythm, weight shift, posture changes, hand phase).
  Original Kiriko (SultryRenders) — leaner build; first for face, lean
  posing, and lighter versions of the same motion; thick bounce is
  adapted down to her proportions, never presented as her native build.
  First for all face-led work.

## Tracker rules reused from the faces/acts catalogs (do not re-invent)

- Pose is single-subject (`num_poses=1`); face is single-subject
  (`num_faces=1`); hands are 2×21 landmarks. A two-/multi-person clip
  yields ONE pose track and ONE face track: the lead subject only
  (ACTS-CATALOG P6). Partner timing is a SEPARATE track, never averaged.
- Segment-split rule: cuts = separate mocaps, labelled. Partner changes
  are segment boundaries. Subject-switching (hip-centre x range spanning
  the frame, as in video 183) means the track is rejected as
  single-subject motion and kept only as a group layer.
- Occlusion is never filled in. Visibility < 0.5 drops; gaps are
  framing/occlusion, never interpolated across long gaps.
- No tongue column in any tracker CSV. Tongue visible in frames is
  visible-never-tracked. Cheek channels (cheekPuff, cheekSquint) and
  noseSneer read 0.0 in every video checked (40/40) — dead channels.
  EyeBlink, eyeSquint, eyeLook, brow, mouth, jaw channels move and peak
  above 0.8 in several videos.
- Contact timing, object timing, and fluid timing are HAND-KEYED timing
  tracks (frame → event), labelled HAND-KEYED with frame ranges, never
  merged into a body CSV and never presented as a body measurement.
  2D proximity is NOT contact.
- Intensity envelope everywhere: attack → hold → decay. Decay
  0.5–2.0 s is the starting range to verify against real clips, not a
  measured constant. A face/body that snaps peak → neutral in one frame
  reads as a glitch, not a reaction.
- Language reused, not re-invented: posture, rhythm (cycle rate from
  hip-centre or hand oscillation, phase 0–1), timing, hold/release,
  weight shift, hand phase, face channels, jiggle proxy, arch (B3),
  hip sway (B4), kneeling (B5), head tilt-back (B2/S5), breathing proxy
  (S6, OWED — unbuilt, unvalidated).

---

## 1. Background lanes — Black / Latina / Asian / other thick/curvy stars

Definition: v2 §2 put Black, Latina, Asian, and other backgrounds at the
centre, correcting v1's mostly-white skew. This section branches each
background lane deeper: more performers per group where publicly verified,
and sub-variants by build lane and by best motion to mocap. Every name
below is list-level only until a Jay-sent clip exists for that person.
No name here means a clip is collected.

### 1A. Black thick/curvy — vertical additions

V2 carried (B1–B25): Moriah Mills, Ebony Mystique, Jada Stevens,
Ana Foxxx, Sarah Banks, Diamond Banks, Lala Ivey, Osa Lovely,
Daya Knight, Jada Fire, Chanell Heart, Skyy Black, Layton Benton,
Lessy Devoe, Jasmine Webb, Teanna Trump, Anya Ivy, Dani Dolce,
Kiki Minaj, Jenna Foxx, Barbie Crystal, Gogo Fukme, Imani Seduction,
Nia Lynn, Nikki Blackwell. All OWED as clips.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, handle not verified — do not guess, unless
noted):

| # | Name | Verification basis (public list, 2026-11-04 search) | Build lane | Best motion to mocap | Model first |
|---|------|------------------------------------------------------|------------|----------------------|-------------|
| B26 | Victoria Cakes | Cast list, "Big A.. Black Beauties V8" (TV Passport cast listing) | BBW, thick | Bounce, hip sway, group framing | Adri |
| B27 | Yumtheeboss | Same cast listing as B26 | Thick/curvy | Bounce, hip sway | Adri |
| B28 | Breyana Moore | Same cast listing as B26 | Thick/curvy | Posing, hip sway | Adri |
| B29 | Cher Adele | Cast list, "35YO Ebony Mommas!" (TV Passport) | Thick, mature | Posing, bounce, paired framing | Adri |
| B30 | Misty Stone | Same cast listing as B29 | Thick, veteran | Posing, walk, paired framing | Adri |
| B31 | Sara Jay | Fisting-lane cam/creator lists name her as a veteran thick performer with deep-stretch timing; also a thick-build reference in her own right | Thick, veteran, hip focus | Hip sway, bounce, stretch-and-hold timing (cross-ref §12) | Adri |
| B32 | London Rivers | Fisting-lane lists name her for depth/flexibility timing | Thick/curvy, flexible | Hip motion, stretch timing, paired framing | Adri |

Sub-variants inside this lane, and how they differ (system level only):

- **BBW bounce lane** (Moriah Mills, Ebony Mystique, Skyy Black,
  Victoria Cakes): hip-centre vertical oscillation is the core channel;
  cycle rate slower, amplitude larger in normalised units; jiggle proxy
  reads highest here. Posture: upright to reclined; weight shift is
  whole-body, not just hip. Face layer is secondary.
- **Hip-focus / twerk-style lane** (Jada Stevens, Sarah Banks, Daya
  Knight, Applee cross-ref): hip-centre lateral + rotational travel
  dominates; cycle rate faster; shoulder centre stays steadier than in
  the bounce lane — the contrast (steady shoulders, fast hips) is the
  readable signal. Hand phase: hands on hips / thighs as a timing
  anchor, not free.
- **Walk / posing lane** (Lala Ivey, Layton Benton, Anya Ivy, Nikki
  Blackwell): weight-shift cycle (P4) is the deliverable — shift →
  peak → return per step; arm swing opposite legs, relaxed elbows
  (per the 2026-11-03 walk rule: sexy with natural arm swing, not
  zombie arms). Face layer: frontal posing clips give the face track;
  walk clips usually give face 0 in side view — pair separately.
- **Group / paired-framing lane** (Barbie Crystal, Gogo Fukme, Imani
  Seduction, Ebony Mystique + Gogo Fukme + Barbie Crystal + Imani
  Seduction together in "All Black Threeways 2" cast listing):
  lead-subject-only rule applies; partner changes are segment
  boundaries; group clips are ALSO cut per motion (motion 1, 2, 3…).
- **Veteran / paired lane** (Jada Fire, Chanell Heart, Misty Stone,
  Nikki Blackwell): slower attack, longer holds, more posture changes
  between positions; face channels across a long take matter more
  than peak amplitude.

Trackable vs timing-only: posing, walk, hip sway, bounce — TRACKED
channels exist in the library for these motions in general (B4 hip sway:
152, 151, 333, 153; B5 kneeling; P4 weight shift in dance/posing
clips), but NOT for any named performer in this lane — every performer
slot is OWED until a Jay-sent clip of that person exists. No performer
timing is claimed from a dance/posing clip of someone else.

Clip kind that would prove the missing pieces: one Jay-sent clip per
performer slot, in this order — (1) frontal posing + hip sway, face
visible; (2) walk toward camera, full body; (3) bounce/hip-motion clip,
side view for the cleanest rhythm axis + a separate frontal face clip.
Melanin Beauties reels (§2A source in v2) are the first source to try.

### 1B. Latina thick/curvy — vertical additions

V2 carried (L1–L15): Luna Star, Abella Danger, Romi Rain, Mandi May,
Luna Lark, Mell Blanco, Francys Belle, Sheila Ortega, Ana Lorde,
Aleja Vidal, Alexis Texas, Lela Star, Nikki Delano, Kissa Sins,
Sofie Gostosa (cross-lane Asian-Latina, also §1C). All OWED as clips.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, handle not verified — do not guess):

| # | Name | Verification basis | Build lane | Best motion to mocap | Model first |
|---|------|--------------------|------------|----------------------|-------------|
| L16 | Veronica Rodriguez | Latina top-45 list (KultureVulturez); squirting-lane lists also name her (cross-ref §3) | Venezuelan, curvy | Hip sway, posing, squirting-lane timing | Adri, Kiriko (face) |
| L17 | Gina Valentina | Latina top-45 / top-10 lists (KultureVulturez, Lovulu) | Brazilian, curvy | Posing, paired framing, face layer | Adri, Kiriko (face) |
| L18 | Julianna Vega | Latina top-45 list; described there as Cuban, short and curvy | Cuban, short-curvy | Posing, hip sway | Adri |
| L19 | Miss Raquel | Latina top-45 list; Dominican with Italian/Portuguese heritage, redefined as curvy MILF in the 2020s | Dominican, curvy MILF | Walk, posing, paired framing | Adri |
| L20 | Canela Skin (Johanna Gonzalez) | Latina top-10 list (Lovulu) | Latina, curvy | Hip motion, posing, face layer | Adri, Kiriko (face) |
| L21 | Sophia Leone | Latina lists (Vocal) — large bust, big booty, tiny waist framing in the list | Latina, hourglass | Posing, hip sway, bounce | Adri |
| L22 | Victoria June | Latina top-10 list (Lovulu); Dominican + Puerto Rican heritage, athletic build | Dominican/Puerto Rican, athletic-curvy | Walk, athletic hip motion, posing | Adri |
| L23 | Ruth Lee | Squirting-lane creator list (Village Voice) — Latina creator, squirting + hardcore framing | Latina, tattooed, small frame | Squirting-lane timing, hip motion | Adri |

Sub-variants:

- **Cuban-American hourglass lane** (Luna Star, Lela Star, Julianna
  Vega): hip sway with a slower, wider lateral travel; torso stays
  upright; face layer is strong in frontal clips (Kiriko first for
  face). Cycle rate mid-range; hold at the sway peak is longer than
  in the twerk lane.
- **Brazilian / Colombian lane** (Francys Belle, Mell Blanco, Gina
  Valentina): dance/hip motion with faster cycle rate; shoulder
  counter-rotation is the readable secondary channel; group/triple
  framing appears in this lane more than in the Cuban lane (Francys
  Belle triple-pen framing, §7).
- **Twerk-style hip lane** (Ana Lorde, Aleja Vidal, Alexis Texas):
  fast hip-centre oscillation, knees bent, torso pitched forward;
  hand phase on thighs/hips; face usually 0 in the bent posture —
  ship the rhythm track without a face layer and pair a frontal face
  clip separately, labelled as a separate source.
- **MILF / veteran lane** (Miss Raquel, Romi Rain): slower attack,
  longer holds, posture changes between positions; paired framing
  dominates over solo bounce.

Trackable vs timing-only: same as §1A — hip sway / posing / walk
channels are TRACKED in general, OWED per named performer.
Clip kind that would prove it: frontal hip-sway clip with face
visible (Luna Star, Mandi May, Luna Lark first, per v2 §7), plus a
side-view rhythm clip for the twerk lane.

### 1C. Asian thick/curvy — vertical additions

V2 carried (A1–A16): Anri Okita, Maria Nagai, Hitomi Tanaka, Kianna
Dior, Lotus Bombb, Dani, Tymwits, Kala, Miss Mahleesah, Reyna, Applee,
Meah, Tokyoleigh, Yayoi, Kotomi Asakura, Chichi Asada. All OWED.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, handle not verified — do not guess):

| # | Name | Verification basis | Build lane | Best motion to mocap | Model first |
|---|------|--------------------|------------|----------------------|-------------|
| A17 | Ruri Saijo | Big-busted Asian list (Vocal); AV career, large bust | Japanese, busty | Posing, bounce, paired framing | Adri |
| A18 | Julia Kyoko | Same list as A17 | Japanese, busty | Posing, paired framing | Adri |
| A19 | Nana Fukada | Same list as A17; AV debut 2016 | Japanese, busty | Posing, hip motion | Adri |
| A20 | Nami Hoshino | Same list as A17 | Japanese, busty | Posing, paired framing | Adri |
| A21 | Nanami Matsumoto | Same list as A17 | Japanese, busty | Posing, bounce | Adri |
| A22 | Marica Hase | Big-boobs Asian list (10 stars); Japanese, active 2010s–present | Japanese, busty/curvy | Posing, paired framing, anal-lane timing (cross-ref §2/§6) | Adri |
| A23 | Ai Uehara | Same list as A22 | Japanese, busty | Posing, hip motion | Adri |
| A24 | Avy Scott | Same list as A22; Philippines origin | Filipina, busty/curvy | Posing, paired framing | Adri |
| A25 | Yui Hinata | G-cup-or-larger Japanese AV table (Suki Desu); L-cup, 105 cm bust listed | Japanese, very busty | Posing, bounce | Adri |
| A26 | Yuki Sakurai | Same table as A25; K-cup, 120 cm bust listed | Japanese, very busty | Posing, hip sway | Adri |

Sub-variants:

- **Tall / large-frame busty lane** (Anri Okita, 168 cm, large frame;
  Maria Nagai petite + thick): the same bounce timing reads
  differently by frame — tall-frame bounce has a longer vertical
  travel and slower cycle; petite-thick bounce is shorter travel,
  faster cycle. Never present one frame's timing as the other's.
  Adri first for frame (thick), Kiriko first for face.
- **Busty-icon lane** (Hitomi Tanaka, Ruri Saijo, Julia Kyoko):
  bounce is the core channel; chest jiggle proxy is the secondary
  read; posture upright, arms used as a timing anchor (hands at
  sides / on hips). Face layer frontal.
- **Hourglass / hip lane** (Lotus Bombb, Applee, Kala): hip sway
  dominates over bounce; lateral hip-centre travel is the primary
  axis; twerk-style sub-variant (Applee) is faster, knees bent.
- **Cosplay / face-forward lane** (Maria Nagai, Dani, Meah): face
  channels lead — eye roll, tongue-out timing (visible, never
  tracked), jaw open, brow — Kiriko first; body motion is posing,
  not bounce.

Trackable vs timing-only: posing/bounce/hip channels TRACKED in
general; OWED per named performer. Clip kind: frontal posing +
bounce (Anri Okita, Maria Nagai, Lotus Bombb first, per v2 §7),
plus a face-forward clip for the cosplay/face lane.

### 1D. Other backgrounds — vertical additions

V2 carried (O1–O9): Claudia Adams, Ambra Dolce, Ellen Betsy,
Becky Berry, Nicole Love, Candela X, Ulli Weiss, Silvia Dellai,
Chanel Grey. All OWED.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, handle not verified — do not guess):

| # | Name | Verification basis | Build lane | Best motion to mocap | Model first |
|---|------|--------------------|------------|----------------------|-------------|
| O10 | Angel Dark | Cast list, "2 Kinky for Dudes" (TV Passport) with Claudia Adams | European, curvy | Paired framing, group framing | Adri |
| O11 | Elle Brook | Same cast listing as O10 | European, curvy | Paired framing, group framing | Adri |
| O12 | Liliane Tiger | Same cast listing as O10 | European, curvy | Paired framing | Adri |
| O13 | Adriana Chechik | Wikitia / IMDb title records (see §7–§9); American, extreme-lane performer, NOT thick-BBW — carried for act lanes, not build, same as Chanel Grey in v2 | Athletic, extreme-lane | Gangbang / DP / DAP / triple-pen / triple-anal / gaping / squirting timing (cross-ref §2, §3, §6, §7, §8, §9) | Adri (timing), Kiriko (face) |
| O14 | Dani Daniels | DP/DAP group title record (fuqstick/IMDb-adjacent listing) with Adriana Chechik, Vicki Chase, Jasmine Jae | American, curvy | DP/DAP timing, group framing | Adri |
| O15 | Vicki Chase | Same record as O14 | American, curvy | DP/DAP timing | Adri |
| O16 | Jasmine Jae | Same record as O14 | British, curvy | DP/DAP timing | Adri |

Sub-variants: European veteran gonzo lane (Claudia Adams, Angel Dark,
Elle Brook — slower attack, longer holds, group framing); Italian
busty lane (Ambra Dolce, Silvia Dellai — bounce + DP/DAP timing);
Russian natural-curves lane (Ellen Betsy — gaping + DP/DAP timing);
German group lane (Candela X, Ulli Weiss — group framing, watersports
timing). The American extreme-lane names (Chanel Grey, Adriana
Chechik, Dani Daniels) are act-lane carriers, not build references —
their timing transfers to Adri's thick build by adaptation, never
presented as her native build.

Trackable vs timing-only: posing/paired/group channels TRACKED in
general; OWED per named performer. Clip kind: one clip per performer
slot, frontal + side pair where the lane is a rhythm lane.

---

## 2. Gaping

Definition (v2 §3A): sustained stretch-and-hold timing — ramp →
hold → release — at a body opening, with hip/spine posture during
the hold and face channels during the hold. System level only:
what is tracked is the TIMING of the stretch and the POSTURE that
holds it, never an anatomical measurement.

### Sub-variants

| Sub-variant | How it differs in timing / posture / rhythm |
|---|---|
| **2A-1. Anal gaping, held** | Ramp is slow (gradual stretch, pause at each step as a timing event); hold is long (2+ s at plateau, cf. lemon-hold rule O2: a hold is only a hold if it lasts 2+ s at a stable plateau); release is slow decay, not a snap. Posture: hips low / kneeling or bent-over (B3 arch family), spine arched, hands as anchors (on hips / thighs / surface). Face: jaw open mid, brow per clip, eyeLookUp rising into the hold (K1 build → K2 peak). |
| **2A-2. Anal gaping, pulse / release** | Ramp → brief hold (< 2 s) → release → re-ramp, in a cycle. Cycle rate is the deliverable (peaks per second from hip-centre or hand oscillation). Posture oscillates with the pulse; face channels pulse with it (jaw opens/closes per pulse). Differs from held by the absence of a plateau: no 2+ s stable segment. |
| **2A-3. Vaginal gaping, held** | Same ramp → hold → release envelope as 2A-1, but posture differs: hips open / reclined or kneeling-upright rather than bent-over; leg angle (hip/knee/ankle) is the primary pose channel, spine less arched. Hand phase: hands hold the posture open (timing signal = when hands move, phase changes). Face layer as 2A-1. |
| **2A-4. Vaginal gaping, pulse / release** | Same pulse cycle as 2A-2, leg-angle channel instead of arch channel. Cycle rate faster than the held variant; decay between pulses is partial (does not return to neutral). |
| **2A-5. Size classes (relative, timing classes — never anatomical units)** | Small / medium / large / extra stretch classes, defined ONLY by hold duration + ramp-step count + posture range in normalised units: small = short ramp, 1 step, short hold; medium = 2-step ramp, 2+ s hold; large = multi-step ramp with a pause at each step, long hold; extra = longest ramp, most steps, longest hold. No centimetre/inch claim is made from any clip; a size class is a timing vocabulary, never averaged across classes (cf. §3J odd-insertion rule: each shape is its own timing vocabulary). |

### Performers

V2 carried: Chanel Grey, Becky Berry, Ellen Betsy, Ambra Dolce,
Claudia Adams (all §1D). Public lists associate Chanel Grey with a
large anal-scene count and gaping as a signature lane (v2 §3A).

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Chanel Preston** — cast, "6 Anal Ass Gapers Stretched Out"
  (TV Passport cast listing: Chanel Preston, Ashley Blue); official
  personal site confirms anal specialties in her genre range.
  Anal gaping, held + pulse.
- **Ashley Blue** — same cast listing as Chanel Preston. Anal gaping.
- **Victoria Voxxx** — title record, "Victoria Voxxx And Chanel
  Camryn: Anal Stretching, Gaping, and Fisting" (IMDb title record,
  2024-02-07). Anal stretching/gaping + fisting cross-ref (§12).
- **Chanel Camryn** — same title record as Victoria Voxxx. Anal
  stretching/gaping.
- **Adriana Chechik** — title record, "Adriana Chechik's Extreme
  Gangbang" (IMDb): "when her butt hole gapes" is named in the
  synopsis; gaping is a named beat inside a gangbang, not a solo
  held-gap clip — the held-gap clip is still OWED separately.
- **Alex Grey / Elena Koshka** — cast, "Anal Gaping Hot Teens!"
  (TV Passport). Listed here ONLY as list-level names; both are
  recorded as NOT thick/curvy build references and their lane slot
  is OWED — do not use a teen-framed title as a build reference.
  (Adults-only rule: anything teen-coded is excluded even where 18
  is claimed; these names are carried only as gaping-lane list
  entries, with that exclusion restated.)

### Trackable vs timing-only

- TRACKED: hip/spine posture during hold (pose hip/knee/ankle +
  shoulder/hip centres); face channels during hold (jawOpen TRACKED:
  143 at 0.87, 168 at 0.91; eyeLookUp TRACKED: 168 at 0.84; brow
  TRACKED). Ramp/hold/release timing as a phase track (frame →
  phase 0–1) is AUTHORABLE from pose + jaw channels once a clip
  exists.
- TIMING-ONLY (never a body measurement): the stretch itself — there
  is no stretch channel in any CSV; stretch is read as hold duration
  + posture range in normalised units, never as an anatomical size.
  Deformation reference for the deformation pipeline (surface deform
  + jiggle) is AUTHORABLE from a held-gap clip, never measured from
  it.

### Clip kind that would prove the missing pieces

One Jay-sent held-gap clip per sub-variant: frontal-or-rear view
showing hip/spine posture through the full ramp → hold (2+ s) →
release, face visible for at least the hold (or a separate frontal
face clip, labelled as a separate source). A pulse clip must show
at least 3 full pulse cycles to establish cycle rate. Adri first
(stretch timing on a thick build), Kiriko second (face layer).

---

## 3. Squirting

Definition (v2 §3B): build-up rhythm, peak timing, body arch/spasm
timing as posture oscillation, hand phase. **Fluid itself is a sim
parameter, never tracked** — it stays PROPOSED until Jay confirms
it. This section is timing / episode structure ONLY.

### Sub-variants (episode structure)

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **3-1. Single-episode, solo** | One build → one peak → decay (K1 → K2). Attack 2–5 s (build ramp, per K1), peak held 1–2 s, decay 0.5–2.0 s back toward neutral (K2). Posture: arch (B3) rises into the peak, hip-centre oscillation amplitude peaks at the peak, then decays. Hand phase: hand oscillation cycle rate rises with the build. |
| **3-2. Multi-episode / repeated peaks** | Two or more peaks in one continuous clip, separated by partial decays (never fully back to neutral between peaks). Each peak is its own segment; peak-to-peak interval is the deliverable. Posture does not reset between peaks — hip-centre baseline stays elevated. Face: jaw/brow/eye channels re-peak per episode; a face that snaps to neutral between peaks is a cut, not a decay — split by the segment rule. |
| **3-3. Paired / two-person episode** | Lead-subject-only rule (P6). The lead's build → peak → decay is the track; the partner's timing is a separate track, never averaged. Camera: side view gives the cleanest rhythm axis; frontal gives the face layer but the worst depth separation — accept a face-less rhythm track + a separate face clip. |
| **3-4. Toy-triggered episode** | Same episode structure as 3-1, but hand phase is the trigger channel: hand oscillation (toy hand) cycle rate + grip/angle changes are timing events. The episode's attack is paced by hand phase, not by hip rhythm alone. Cross-ref §11 (big toys) for the hand-phase vocabulary. |
| **3-5. Arch-dominant episode** | Peak is carried mainly by back arch (B3) + head tilt-back (B2/S5) rather than hip oscillation. Hip-centre travel is small; shoulder-centre travel + head pitch are the primary channels. Face layer is usually strong here (frontal or 3/4 view). |

### Performers

V2 carried: Chanel Grey, Luna Lark (§1B), Luna Star (§1B), Lotus
Bombb (§1C), plus cam-lane creators (handles not verified — do not
guess; cam rooms are live-only, NOT a download route).

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Cytherea** — "Queen of Squirt" in squirting reviews (Legacy List);
  600+ credits since 2003. Single + multi-episode.
- **Jessa Rhodes** — squirting reviews name her as a top squirting
  performer since her 2016 debut. Single + multi-episode.
- **Anna Bell Peaks** — same reviews; tattooed/alternative lane.
  Single-episode.
- **Flower Tucci, Kinzie Kenner, Lexi Love, Annie Cruz, Keeani Lei,
  Mia Rose** — cast, "10 Hot Squirters" (TV Passport, 2012).
  Jada Fire (already v2 §1A) is also in that cast.
- **Veronica Rodriguez** — Latina list + squirting reviews name her
  for squirting scenes (cross-ref §1B L16).
- **Riley Reid** — squirting creator lists (OnlyGuider, Village
  Voice) name her for high-energy squirting performances.
  List-level only; her page is paid — a paid page is NOT a free
  route, clip OWED for Jay to send.
- **Skylar Mae** — same creator lists; live + solo squirting.
  List-level only.
- **Bonnie Rotten, Adriana Chechik** — squirting reviews name both
  among frequently-mentioned squirt performances; Adriana Chechik is
  also named "Squirt Queen" in a 2019 Jezebel-noted account
  (via Wikitia). Multi-episode + paired.
- **Ruth Lee** — Latina squirting creator list (Village Voice).
  Solo + paired.

### Trackable vs timing-only

- TRACKED: arch (B3: video 135; 152 bent-over-to-standing), hip sway
  (B4), jaw/eye/brow face channels at peak (168 @f332 jawOpen 0.91;
  eyeLookUp 0.84). Build ramp (K1) and decay tail (K2) are
  AUTHORABLE as combos — no single clip is verified as a clean
  build ramp or a verified peak-to-neutral decay tail in one
  continuous clip (ACTS-CATALOG K1/K2).
- TIMING-ONLY: episode boundaries, peak-to-peak intervals, and the
  fluid event itself. Fluid volume / distance / duration is NEVER
  a tracked channel and NEVER quoted from a CSV. The fluid event is
  a hand-keyed timing event (frame → event) on a separate timing
  track, labelled HAND-KEYED.

### Clip kind that would prove the missing pieces

One Jay-sent clip per sub-variant: solo single-episode first (full
build → peak → decay in one continuous take, frontal or 3/4, face
visible, at least 5 s of build before the peak); then a multi-episode
clip (2+ peaks, no cuts between them, or cuts labelled as segments);
then a paired clip (side view, both subjects visible). Adri first
(body/arch timing), Kiriko first for the face layer.

---

## 4. Urine drinking / watersports

Definition (v2 §3C): stream timing (start/stop/duration as a timing
track), posture during the act, mouth/face channels for the drinking
variant (jaw, lip seal, swallow timing as a face-channel sequence —
never a fluid measurement). The act itself is a timing track, not a
fluid sim.

### Sub-variants

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **4-1. Golden shower, receiving posture** | Receiver holds a posture (reclined / kneeling / standing) while the stream runs. Stream start/stop/duration is the timing track. Posture is near-static during the stream — the readable signal is the HOLD (stillness + face channels), not motion. Hip/spine channels stay flat; face (jaw, brow, eye) carries the reaction. |
| **4-2. Golden shower, giving posture** | Giver's posture + stream timing. Standing / squat posture; hip-centre + leg channels are the track. Stream is a hand-keyed timing event, not a pose channel. |
| **4-3. Urine drinking, mouth variant** | Mouth/face channels lead: jawOpen ramp (mouth opens to receive), mouthClose + mouthPress (lip seal, TRACKED channels in 151's range), swallow timing as a face-channel sequence (jaw + lip + head pitch in sequence). Phases mirror the oral fill/hold/release model (O1–O3): fill (jaw opens) → hold (jaw plateau, lips sealed) → release/swallow (jaw + lip change within a few frames). Cheek channels are dead — cheek inflation/hollow in this variant is OWED, never read from cheekPuff. |
| **4-4. Wetting / holding, solo** | Solo hold-then-release timing: a long hold (stillness, tension in posture — shoulder/hip centres held, breathing proxy OWED) then a release event. The hold duration is the deliverable; the release is a single timing event. Differs from 4-1 by being solo and by the hold being the act, not the stream. |
| **4-5. Watersports in a group / paired scene** | Lead-subject-only rule; partner stream timing is a separate track. Segment boundaries at every position change. Face layer usually belongs to the receiver; the giver's face is often 0 (side/rear view) — pair a frontal receiver face clip separately. |

### Performers

V2 carried: Becky Berry, Ellen Betsy, Ambra Dolce, Ulli Weiss (§1D).
Public lists associate Becky Berry and Ellen Betsy with piss-themed
studio work and Ambra Dolce with piss scenes in her debut year.
V2's honest note stands: public lists document watersports far more
than the specific drinking variant, so the drinking-variant slot is
the weakest-attributed in this lane.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips; creator-list level is
weaker than studio-title level — flagged per name):

- **Ambra Dolce, further title verification** — title record, "My
  first DP Goes Wet, Ambra Dolce, 3on1, Balls Deep Anal, DP, Almost
  ButtRose, Pee Drink, Cum in Mouth, Swallow GL699" (IMDb title
  record, 2022-08-01) names "Pee Drink" in the title itself; and
  "Busty redhead Ambra Dolce assfucked by 3 BBC with DP and Piss
  Drinking SZ2911" (IMDb title record, 2022-07-11). This is the
  strongest drinking-variant title evidence found in this pass —
  still list/title-level, still OWED until a Jay-sent clip exists.
- **Ruby Soho** — watersports creator list (EliteMeetsBeauty):
  1.3M+ subs, free page, daily watersports. Creator-list level.
  Golden shower + wetting.
- **Zara** — same list; volume lane. Creator-list level.
- **LillithGODDESS** — same list; femdom watersports, drinking
  named in the list copy. Creator-list level; drinking variant.
- **Skylar Mae** — same list; top-rated watersports creator.
  Creator-list level.
- **HotKinkyJo** — same list; "piss drinking challenge" series
  named in the list copy. Creator-list level; drinking variant.
- **Livvalittle** — same list; 2.6M+ subs, free page.
  Creator-list level.

### Trackable vs timing-only

- TRACKED: jawOpen / mouthClose / mouthPress (lip seal — 151:
  rollLower 0.87, press 0.73/0.65); jawOpen ramp + plateau (O1/O2
  model); head pitch (pose, full-body framing). Posture hold
  (stillness) is readable from pose centres staying flat.
- TIMING-ONLY: stream start/stop/duration; swallow timing (a
  sequence, hand-keyed); fluid volume/distance — never a channel,
  never quoted. Cheek part OWED (dead channel).
- AUTHORABLE: the drinking variant as a whole (jaw/lip parts
  TRACKED, cheek part OWED, swallow sequence hand-keyed).

### Clip kind that would prove the missing pieces

One Jay-sent clip per sub-variant, in this order: (1) drinking
variant, frontal, face visible, full fill → hold (2+ s) → swallow
sequence in one continuous take; (2) golden-shower receiving clip,
receiver frontal, stream timing hand-keyed; (3) solo wetting/hold
clip. Adri first (posture/hold timing), Kiriko first (face layer).

---

## 5. Vomiting / gagging

Definition: two lanes that v2 grouped together and this vertical
pass SPLITS, because their verification status is opposite.
**Gagging** has publicly-verified performers. **Vomiting has NO
confirmed performer** — that stays OWED, exactly as v2 recorded it.

### 5A. Gagging — sub-variants (performers VERIFIED at list level)

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **5A-1. Gag reflex, throat-led** | Head pitch + jaw channels lead: jawOpen jumps high (AU26/27 family, TRACKED), then a gag pulse — jaw + head pitch oscillate in short cycles (0.5–1.0 s per pulse). Eye squint (TRACKED: 168 0.81, 158 0.78) rises with each pulse; browDown (TRACKED rare: 168/157) may rise. Nose wrinkle (AU9) is the defining channel of the sour/gag face and it is DEAD (noseSneer 0.0) — the nose part is OWED, never read from the channel. |
| **5A-2. Gagging, hand-led (hand in mouth)** | Hand phase leads: hand landmarks (2×21) move to the mouth and hold; jaw + head follow. Hand timing (when the hand moves, phase changes — S4) is the deliverable. Occlusion warning: a hand at the mouth occludes face landmarks — expect face gaps exactly where the act is most active; gaps are framing, never filled. |
| **5A-3. Deepthroat gag, sustained** | Long hold with repeated gag pulses inside it; attack slow, hold long, decay slow. Posture: kneeling (B5) or bent-over; head pitch is the primary pose channel. Face: jawOpen high plateau + eyeSquint + browDown, all TRACKED channels, pulsing together. |
| **5A-4. Gag-spit / expel** | Release phase: jaw drops, lip seal releases (mouthClose → 0, TRACKED), head tilts forward (pose head pitch, TRACKED in full-body framing). Mirrors the lemon-release model (O3): the release is the highest-value phase because jaw, lips, head, and (hand-keyed) expel timing all change within a few frames. |

Performers — gagging, publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Rocky Emerson** — title record, "Gagging, Spitting Rocky
  Fuck-Dominated" (IMDb, 2018-10-27): gag-spit named in the
  synopsis; hand-in-mouth gag named. 5A-2 + 5A-4.
- **Alektra Blue, Mia Malkova** — cast, "5 Top Swallowers"
  (TV Passport, 2017): "gag, dribble, spit, swallow" named in the
  synopsis. 5A-1 + 5A-4.
- **Aurora Monroe, Emily Grey, Selma Sins, Tia Cyrus** — cast,
  "Gagging Cheerleaders" / "Gagging Petite Cheerleaders" (TV
  Passport, 2014). List-level only; teen-coded framing in the
  title is EXCLUDED as a build reference (adults-only rule) —
  carried only as gagging-lane list entries, OWED.
- **Alina West, Iris Rose** — cast, "Gagging Petite Teens"
  (TV Passport, 2016). Same exclusion note as above.

Trackable vs timing-only (gagging): jaw/eye/brow/head-pitch channels
TRACKED; nose part OWED (dead channel); hand phase TRACKED where
hands are in frame (151: 160/160; 183: 352/352); gag pulse cycle rate
AUTHORABLE from jaw + head-pitch oscillation once a clip exists.
Clip kind: frontal face clip, 5–10 s, well-lit, gag pulses visible
with jaw + eyes in frame; plus a kneeling full-body clip for 5A-3.

### 5B. Vomiting / emetophilia — NO confirmed performer, stays OWED

What was searched 2026-11-04: "emetophilia vomiting gagging adult
performers list". What came back:

- A shock-video wiki entry ("4 Girls 6 Nostrils", MFX Media, 2006)
  naming Latifa, Raquel, Leslie, Mary Castro — a shock-video
  source, not a performer list, not a studio title record, and the
  entry itself says the video "has been deleted from most of the
  sites". **NOT accepted as verification.** No performer is claimed
  from it.
- A horror/fetish art-film record ("Majestic Flesh Faucet of
  Projectile Bile", Erotic Grotesque Nonsense series) naming Regan
  Fox for "puking with no hands" — a horror art-film record, not
  an adult-performer lane record. **NOT accepted as a vomiting-lane
  performer.** Named here only so the search is auditable, not as
  a claim.
- A fetish art-film record naming Filthina Pig / LucyFur Dahmer
  ("The Pig Who Vomits Her Guts Out…") — same status: art-film,
  not a performer-lane verification. **NOT accepted.**
- No studio performer list, no verified-model page, and no
  creator page found in this pass names a thick/curvy adult
  performer for vomiting as a lane.

**Status: vomiting stays OWED, performer UNCONFIRMED, exactly as
v2 recorded it. No name is added for vomiting in this vertical pass.**
The sub-variants below are DEFINITIONS ONLY (what a clip would need
to show), not claims that any performer does them:

| Sub-variant (definition only) | What would differ, if a clip ever arrives |
|---|---|
| 5B-1. Vomit, single expel | One expel event: torso heave (hip/spine oscillation, one sharp cycle) → jawOpen jump → head pitch forward → expel (hand-keyed timing event) → decay. Face: eyeSquint + browDown + nose wrinkle (OWED channel) + mouth open. |
| 5B-2. Vomit, repeated / heaving | Repeated heave cycles (cycle rate = deliverable); posture oscillates per heave; face channels re-peak per heave; decay between heaves is partial. |
| 5B-3. Vomit, received / onto a partner | Lead-subject-only rule; receiver posture is the track; the expelling subject's timing is a separate track. Segment boundaries at every position change. |
| 5B-4. Gag-to-vomit transition | Attack is the gag sequence (5A-1), hold is the heave, release is the expel — the transition frame (gag pulse → heave) is the key timing event, hand-keyed. |

Trackable vs timing-only (vomiting, hypothetical): torso heave
(pose hip/shoulder centres) + jaw/head-pitch channels would be
TRACKED channels IF a clip existed; the expel event itself would be
timing-only (hand-keyed, separate track); nose part OWED. None of
this is tracked today — zero clips, zero channels, zero performers.

Clip kind that would prove it: one Jay-sent clip, frontal, face +
torso visible in one continuous take, full heave → expel → decay,
or a correction from Jay that the lane has no performer / should be
dropped. Until then it is OWED, not described from a title.

---

## 6. Gangbangs

Definition (v2 §3D): lead-subject rhythm under partner rotation
(partner changes are segment boundaries, never averaged), weight
shift, posture changes between positions, face channels across a
long take. Group clips are ALSO cut per motion (motion 1, 2, 3…).

### Sub-variants

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **6-1. Small group (3–4 partners, "3-on-1" / 4-on-1)** | Partner rotation is slow enough that each partner's rhythm is its own segment (2+ minutes per segment in a long take, or one segment per cut). Lead's hip-centre rhythm changes per partner (cycle rate + amplitude per segment, never averaged across partners). Posture changes between positions are the segment boundaries. |
| **6-2. Large group (5–7 partners)** | Rotation is faster; segments are shorter; the lead's rhythm is a sequence of short segments. Weight shift (P4) is the most robust channel — hip centre survives occlusion best. Face layer: face 0 in most segments (rear/side views, occlusion) — ship rhythm tracks without face layers and pair a frontal face clip separately. |
| **6-3. Large group (8+ partners, marathon)** | Endurance structure: attack is slow, holds are long, decay is partial between rotations (never back to neutral). The deliverable is the ROTATION TIMING (when partners change, hand-keyed) + the lead's sustained rhythm across rotations. Subject-switching risk is highest here — verify lead stability by hip-centre x range per segment; a range spanning the frame means switching, reject as single-subject motion. |
| **6-4. Airtight / all-orifices group** | Three-track rhythm (lead + two partners as separate tracks, cf. §7 triple-pen) PLUS a mouth/oral track (jaw/lip channels, TRACKED). The oral track and the two body tracks are never averaged; each is its own timing track. Face channels are the oral track's read. |
| **6-5. Gangbang with a named finale beat (gaping / squirting inside the group)** | The finale beat (gaping §2, squirting §3) is a separate sub-segment inside the gangbang, with its own ramp → hold → release or build → peak → decay. It is labelled as its own segment, not folded into the group rhythm. |

### Performers

V2 carried: Claudia Adams (farewell gangbang per public lists),
Ambra Dolce (7-on-1 gangbang per public lists), Francys Belle
(§1B, group triple-pen framing), Skyy Black (§1A, group framing),
Candela X (§1D).

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Adriana Chechik** — title record, "Adriana Chechik's Extreme
  Gangbang" (IMDb, 2020-06-07): six partners, DP + DVP + DAP +
  squirting + triple penetration named in the synopsis. 6-2 + 6-4 + 6-5.
  Also Wikitia: first gangbang + first double anal for Digital Sin's
  *This Is My First... A Gangbang Movie* (2013-11-07).
- **Angela White** — gangbang cam/creator lists name her as a
  gangbang performer (8+ partners in the list copy). List-level only.
  6-2 / 6-3.
- **Abella Danger** — same lists; gangbang + anal-train framing in
  the list copy. List-level only. 6-2.
- **Ava Addams** — same lists; veteran gangbang framing. List-level
  only. 6-2.
- **Mia Malkova** — same lists; flexibility / multi-angle framing.
  List-level only. 6-2.
- **Jenna Haze** — same lists; 7–9 partner marathon framing.
  List-level only. 6-2 / 6-3.
- **Riley Reid** — gangbang creator lists (Tijolaco top-10 gangbang
  OnlyFans) name her as a gangbang performer. Creator-list level.
  6-1 / 6-2.
- **Charlotte Sins** — awards record (XMAs 2026): Best
  Career-First Performance for "Charlotte Sins: First Gangbang".
  6-1 (first-gangbang structure: slower attack, longer holds).
- **Kazumi** — XMAs 2026 host quote: "I love gangbangs" (host
  statement, not a scene record). Named here ONLY as a host
  statement, NOT as a gangbang scene verification — her gangbang
  slot is OWED and weaker than the title records above.
- **Bryce Adams, Kleio Valentien, Molly Markova** — gangbang
  creator lists (EliteMeetsBeauty top-17). Creator-list level.
  6-1 / 6-2.

### Trackable vs timing-only

- TRACKED: lead hip-centre rhythm + weight shift (P4/P5 in general,
  dance/posing clips only — act-context cycle OWED); posture changes
  between positions (pose channels); face channels across a long take
  where the lead faces the camera (jaw/eye/brow TRACKED).
- TIMING-ONLY: partner rotation timing (hand-keyed, segment
  boundaries); second/third subject motion (never tracked from a
  continuous two-person shot — P6); contact timing (hand-keyed only).
- The second subject's motion is OWED unless a per-person cut exists.

### Clip kind that would prove the missing pieces

One Jay-sent gangbang-lane clip, in this order: (1) small-group
clip with clean cuts per partner (each cut its own segment, lead
stable per segment); (2) large-group clip, side view, both/all
subjects visible, lead stability verified by hip-centre x range;
(3) airtight clip with a frontal face track for the oral part.
Adri first (lead rhythm under rotation), Kiriko first (face layer).

---

## 7. Double penetration (DP)

Definition (v2 §3E): two-rhythm timing (lead subject + partner as
separate tracks), hip/spine posture under two contact points, hand
phase, face channels. Never averaged across subjects; never filled
where occluded.

### Sub-variants

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **7-1. DP, vaginal + anal (classic)** | Two rhythms at different cycle rates: the two tracks are read separately (each with its own phase 0–1), and their PHASE RELATIONSHIP (in-phase vs out-of-phase) is the deliverable — never averaged into one rhythm. Posture: hips/spine under two contact points; arch (B3) + hip-centre travel are the primary channels. |
| **7-2. DP, double-vaginal (DVP)** | Both rhythms drive the same hip-centre channel, so the hip track alone cannot separate them — the separation comes from hand phase + partner segment timing (hand-keyed), not from the hip track. Flagged as the hardest DP sub-variant to track honestly; a hip-only track is NOT a DVP track. |
| **7-3. DP, vaginal + oral (airtight-lite)** | One body rhythm + one oral rhythm (jaw/lip channels, TRACKED). The oral track is read from jawOpen/mouthClose/mouthPress; the body track from hip-centre. Two tracks, two phase series. |
| **7-4. DP, toy + partner** | One rhythm is a hand-phase rhythm (toy hand: grip, angle, depth control — §11 hand vocabulary); the other is a body rhythm. Hand oscillation cycle rate is the toy track's deliverable. |
| **7-5. DP, position-change sequence** | The DP holds across a position change: the position change is a segment boundary; rhythm before and after the change are separate segments with separate cycle rates. Posture change (not rhythm change) is the boundary marker. |

### Performers

V2 carried: Chanel Grey, Ambra Dolce, Ellen Betsy, Becky Berry,
Sofie Gostosa (§1B), Claudia Adams.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Adriana Chechik** — title records: "Adriana Chechik: Airtight,
  DAP, Squirt" (IMDb, 2022-03-06) and "Adriana Chechik's Extreme
  Gangbang" (DP named in the synopsis). 7-1 + 7-3.
- **Dani Daniels, Vicki Chase, Jasmine Jae** — group title record
  ("Anal Four-Some Ruckus with DP, DAP, and Ass Fucking — Dani
  Daniels Involved"): DP + DAP named with all four performers.
  7-1.
- **Abella Danger, Kendra Lust** — DP creator lists
  (BerkeleyWellbeing top-50 DP) name both for DP. Creator-list
  level. 7-1.
- **Bryce Adams, Mia Monroe, Kayla Bumsy, Brianna Bums** — DP
  creator lists (EliteMeetsBeauty top-17 DP; Histipp top-31 DP).
  Creator-list level. 7-1 / 7-4.
- **Heidi Mayne, Dana DeArmond, Carrie** — cast, "Double
  Penetration Tryouts 4" (TV Passport, 2008). 7-1.
- **Nikita Bellucci, Tiffany Doll, Eloa Lombard** — title record,
  "Double Anal Made: French Pornstars" (TMDB, 2019): DP & DAP
  named for all three. 7-1 (DP + DAP cross-ref §8).

### Trackable vs timing-only

- TRACKED: lead hip-centre rhythm (P5 in general), hand phase
  (S4, AUTHORABLE in act context), face channels (jaw/eye/brow).
- TIMING-ONLY: the second rhythm (partner track — separate, never
  averaged); phase relationship between the two rhythms (a timing
  comparison, hand-keyed from frame peaks); contact timing
  (hand-keyed only). DVP (§7-2) is timing-only for the separation
  itself.
- OWED: act-context DP rhythm for every performer slot; no DP clip
  is tracked today.

### Clip kind that would prove the missing pieces

One Jay-sent DP clip per sub-variant, side view first (cleanest
rhythm axis, both subjects visible), with at least 3 full cycles
per rhythm so cycle rate + phase relationship can be read; plus a
frontal face clip for the face layer. Adri first (two-contact
posture), Kiriko first (face).

---

## 8. DAP (double anal)

Definition (v2 §3G): sustained double-contact timing, stretch-and-
hold timing (as §2, doubled), hip/spine posture, face channels
during hold.

### Sub-variants

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **8-1. DAP, held** | Ramp → hold → release, doubled: ramp is slow with a pause at each step; hold is long (2+ s plateau); release is slow decay. Posture: bent-over / kneeling, arch (B3) held; hands as anchors. Face: jawOpen high plateau + eyeLookUp + brow per clip, all TRACKED channels, held together (K2 peak envelope). |
| **8-2. DAP, pulse / alternating** | Two rhythms alternating (one track pulses while the other holds, then they swap) — the ALTERNATION timing is the deliverable, read as two separate phase series. Posture oscillates with the alternation; face pulses with it. |
| **8-3. DAP, simultaneous rhythm** | Both tracks pulse together (in-phase); hip-centre oscillation is the combined read, but the two tracks are still reported separately (never averaged) — the in-phase relationship is the deliverable. |
| **8-4. DAP + oral (airtight)** | DAP body tracks + an oral track (jaw/lip channels). Three tracks total (two body + one oral), each with its own phase series. Face channels are the oral track's read. |
| **8-5. DAP, first-time / debut structure** | Slower attack, more ramp steps, longer pauses at each step, longer hold; face channels show the build (K1 ramp) more than the peak. The ramp-step count is the deliverable. |

### Performers

V2 carried: Ambra Dolce (6 DAP credits per public lists), Ellen
Betsy, Becky Berry (first DAP per public lists), Claudia Adams
(double-anal scenes per public lists).

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Adriana Chechik** — title record, "Adriana Chechik: Airtight,
  DAP, Squirt" (IMDb, 2022-03-06): DAP named in the title; Wikitia:
  first double anal for *This Is My First... A Gangbang Movie*
  (2013). 8-1 + 8-4 + 8-5.
- **Dani Daniels, Vicki Chase, Jasmine Jae** — group title record
  (see §7): DP + DAP named. 8-2 / 8-3.
- **Nikita Bellucci, Tiffany Doll, Eloa Lombard** — title record,
  "Double Anal Made: French Pornstars" (TMDB, 2019): DP & DAP
  named for all three. 8-1.
- **Ambra Dolce, further title verification** — title record, "My
  first DP Goes Wet, Ambra Dolce, 3on1, Balls Deep Anal, DP, Almost
  ButtRose, Pee Drink…" (IMDb, 2022-08-01) names balls-deep anal +
  DP in a 3-on-1; DAP is the v2 list-level attribution (6 credits),
  not re-verified by this title — the 6-credit figure stays
  list-level, OWED until a Jay-sent DAP clip exists.

### Trackable vs timing-only

- TRACKED: hip/spine posture during hold; face channels during hold
  (jaw/eye/brow); ramp/hold/release phase track (AUTHORABLE from
  pose + jaw once a clip exists).
- TIMING-ONLY: the stretch itself (no stretch channel — hold
  duration + posture range in normalised units only); the second
  track's separation (hand-keyed phase comparison); contact timing
  (hand-keyed only).
- OWED: act-context DAP rhythm for every performer slot.

### Clip kind that would prove the missing pieces

One Jay-sent DAP clip per sub-variant: held first (full ramp with
visible pauses → 2+ s hold → slow release, rear or side view for
posture + a frontal face clip for the hold); then a pulse/alternating
clip (at least 3 alternation cycles). Adri first (double-contact
posture on a thick build), Kiriko first (face layer during hold).

---

## 9. Triple penetration

Definition (v2 §3F): three-track rhythm timing (lead + two partners,
separate tracks), posture under three contact points, segment
boundaries at every position change. Rare lane — v2 had two names
only, both OWED.

### Sub-variants

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **9-1. Triple pen, vaginal + anal + oral (airtight)** | Three tracks: two body rhythms (different cycle rates, separate phase series) + one oral rhythm (jaw/lip channels). The phase relationship among all three is the deliverable. Posture: lead under two body contact points + head/oral posture; face channels are the oral track's read. |
| **9-2. Triple pen, vaginal + double-anal (2 anal + 1 vaginal)** | Two anal tracks + one vaginal track. The two anal tracks are read as in §8 (alternating vs simultaneous — state which); the vaginal track is a third phase series. Hip-centre oscillation alone cannot separate the two anal tracks — separation comes from partner segment timing (hand-keyed). |
| **9-3. Triple pen, double-vaginal + anal (2 vaginal + 1 anal)** | Mirror of 9-2: two vaginal tracks + one anal track. Same separation rule — hip track alone cannot separate the two vaginal tracks. Flagged as the hardest triple-pen sub-variant to track honestly. |
| **9-4. Triple pen, position-change sequence** | Triple hold across a position change: the change is a segment boundary; rhythms before and after are separate segments. Posture change is the boundary marker. |

### Performers

V2 carried: Francys Belle (§1B, triple-penetration group framing
per public lists), Claudia Adams (§1D, triple-penetration scenes
per public lists). Both OWED.

New in this vertical pass — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips):

- **Adriana Chechik** — title record, "Adriana Chechik's Extreme
  Gangbang" (IMDb, 2020-06-07): "triple penetration — first two
  boners in her bunghole and one in her snatch, then vice versa"
  named in the synopsis. That synopsis names BOTH 9-2 and 9-3 in
  one scene (order swaps mid-scene) — the swap itself is a segment
  boundary. Strongest triple-pen title evidence found in this pass;
  still list/title-level, still OWED until a Jay-sent clip exists.
- **Emily Willis, Riley Reid, Jessa Rhodes, Abella Danger** —
  triple-penetration creator list (Wedio top-150 triple-pen
  OnlyFans) names all four for triple-penetration content.
  Creator-list level, weaker than the Adriana title record.
  9-1.
- **Dani Daniels** — group title record (see §7/§8) names DP +
  DAP in a four-person group; triple pen is NOT named there —
  Dani is NOT claimed for triple pen, only cross-referenced for
  DP/DAP. Stated so the cross-ref is not over-read.

### Trackable vs timing-only

- TRACKED: lead hip-centre rhythm (P5 in general), face channels
  for the oral track (jaw/lip), posture under multiple contact
  points (pose channels).
- TIMING-ONLY: second and third tracks (separate phase series,
  never averaged); phase relationships among three tracks
  (hand-keyed comparison); DVP/DAP separation inside triple pen
  (hand-keyed, §9-2/§9-3 rule); contact timing (hand-keyed only).
- OWED: every triple-pen sub-variant; zero triple-pen clips
  tracked today.

### Clip kind that would prove the missing pieces

One Jay-sent triple-pen clip: side view, all subjects visible,
at least 3 full cycles per track, position changes labelled as
segments; plus a frontal face clip for the oral track. If the clip
swaps 9-2 ↔ 9-3 mid-scene, the swap frame is a segment boundary
and each side of the swap is its own mocap. Adri first (three-
contact posture), Kiriko first (face/oral track).

---

## 10. Triple anal

Definition (v2 §3H): three-contact timing, stretch-and-hold timing
(same channels as §8, third track added), posture. **V2's honest
status is kept: triple anal is the weakest-attributed lane in v2.**
Public sources checked in v2 document double-anal thoroughly and
triple anal barely at all. The v2 entry — Candela X, "triple anal"
in a low-quality public list entry, attribution WEAK, flagged, not
trusted — **stays flagged exactly as v2 recorded it. No performer
is claimed for triple anal on the strength of that single
low-quality list entry.**

### What this vertical pass found (new, stronger, still OWED)

A public search 2026-11-04 ("triple penetration triple anal
performers Adriana Chechik list") returned a materially stronger
source than the v2 low-quality entry:

- **Adriana Chechik — first triple anal scene, 2014 film
  *Gangbang Me***, per Wikitia's biography (which cites her first
  gangbang + first double anal for *This Is My First... A Gangbang
  Movie*, 2013-11-07, and her first triple anal scene for the 2014
  film *Gangbang Me*). This is a biographical record, not a single
  low-quality list line, and it names the film and the year.
  **Status: list/biography-level candidate, still OWED until a
  Jay-sent clip exists.** It does NOT convert the lane to TRACKED,
  and it does NOT retroactively confirm the v2 Candela X entry —
  that entry stays WEAK/UNCONFIRMED as v2 flagged it.
- The same search's title record ("Adriana Chechik's Extreme
  Gangbang", IMDb) names triple penetration (9-2/9-3) and DAP, but
  does NOT name triple anal in that synopsis — triple anal is
  claimed ONLY from the Wikitia biography line above, not from
  that title. Stated so the two sources are not conflated.

### Sub-variants (definitions only — zero clips tracked)

| Sub-variant | Timing / posture / rhythm (if a clip ever arrives) |
|---|---|
| **10-1. Triple anal, held** | Ramp → hold → release, tripled: slowest ramp, most ramp steps, longest hold (2+ s plateau, cf. §2/§8 hold rule). Posture: bent-over / kneeling, arch held; hands as anchors. Face: jawOpen high plateau + eyeLookUp, held together. |
| **10-2. Triple anal, pulse / alternating** | Three tracks alternating — the alternation timing (which track pulses while the others hold) is the deliverable, read as three separate phase series. |
| **10-3. Triple anal, simultaneous rhythm** | All three tracks pulse together (in-phase); hip-centre oscillation is the combined read, but the three tracks are still reported separately — the in-phase relationship is the deliverable. |
| **10-4. Triple anal + oral (airtight)** | Three anal tracks + one oral track (jaw/lip channels). Four tracks total, each with its own phase series. |

### Trackable vs timing-only

- TRACKED (if a clip existed): hip/spine posture during hold;
  face channels during hold; ramp/hold/release phase track.
- TIMING-ONLY: the stretch itself (no stretch channel); track
  separation among three anal tracks (hand-keyed); contact timing
  (hand-keyed only).
- Today: zero clips, zero channels, zero confirmed performers.
  **Slot OWED, performer UNCONFIRMED — Candela X entry stays
  WEAK, Adriana Chechik is a stronger list-level candidate, still
  OWED.**

### Clip kind that would prove the missing pieces

One Jay-sent triple-anal clip (held first: full ramp with visible
pauses → 2+ s hold → slow release), or a correction from Jay that
the lane has no performer / should be dropped. Adri first (posture),
Kiriko first (face). Until then the lane is OWED, not described
from a title.

---

## 11. Big toys

Definition (v2 §3I): slow insertion timing is the core channel —
gradual ramp, pause at each texture/bulge/knot as a timing event;
stretch/deformation reference for the deformation pipeline; hand
phase (grip, angle, depth control); hip/spine response timing;
face channels during insertion. **V2 is a toy table only with NO
performer claimed — that is kept in this vertical pass. No studio
performer is claimed here as "the Bad Dragon performer". The toy
is the reference; the clip is what teaches.**

### 11A. Shape classes (each shape is its own timing vocabulary — never averaged across shapes, cf. §3J)

| Shape class | Timing / posture / rhythm — what differs |
|---|---|
| **Knotted** | Ramp has a distinct pause AT the knot: approach (slow ramp) → pause at the knot (hold, 1–2 s) → pass the knot (short faster ramp) → hold. The knot-pass is the key timing event, hand-keyed. Hand phase: grip tightens before the knot, angle adjusts at the knot. Hip/spine response: a visible response pulse at the knot-pass (hip-centre oscillation peak). |
| **Horse-style** | Longest ramp of the realistic classes; ramp steps are longer; hold is longer. Posture: reclined / kneeling, legs as the primary pose channel; hand phase: two-hand grip is common (both hand tracks, 2×21 each, read separately). Face: jawOpen + eyeLookUp rise through the long ramp (K1 build). |
| **Tentacle** | Texture is the timing vocabulary: ramp pauses at each sucker/ridge band (multiple small pauses, not one knot pause). Cycle: ramp → micro-pause → ramp → micro-pause. Hand phase: rotation (twist) is a timing event alongside depth — rotation angle is read from hand/wrist landmarks, not from the toy. Ika (Bad Dragon, tentacle) is the named reference in v2. |
| **Oversized (realistic, large)** | Ramp is the slowest overall; pauses are longer; hold is longest. Posture: hips low, spine arched (B3), breathing proxy (S6, OWED) would matter most here — the breathing ramp is part of the build, but it is OWED until the proxy is built. Face: sustained jawOpen + half-lid (G4, AUTHORABLE) during the long hold. |
| **Inflatable / expandable** | Two-phase timing: insertion phase (ramp, as oversized) THEN inflation phase (a second ramp — the toy grows while held in place; hip/spine response is a slow expansion, not a thrust rhythm). The inflation start/stop are hand-keyed timing events. Hand phase: one hand holds position, the other operates the inflation — two hand tracks, different jobs. |
| **Double-ended** | Two insertion rhythms (one per end) OR one insertion + one external rhythm — state which in the clip report. If both ends are inserted, the two rhythms are separate phase series (never averaged), as in DP (§7). Hand phase: grip is mid-shaft; angle control is the timing event. |

### 11B. Named toy references (v2 §3I, product names only, no links, no prices quoted as facts)

Bad Dragon models named in public toy guides: Flint (thick,
studded, fantasy), Ika (tentacle), Chance (longest in the line per
public guides), Stan (very thick), Tempestt (wide, ridged), Orochi
(dragon, ribbed), Nøkken (textured, wide ring). Other big/strange
lanes: knotted toys, horse-style toys, tentacle toys, oversized
realistic toys, inflatable/expandable toys — all as toy SHAPES,
not performer claims.

### 11C. Size bands (product-guide bands, not measured per model)

From public dildo size guides searched 2026-11-04 (general guide
bands, not Bad Dragon's own per-model table — no per-model size is
quoted as a fact here):

| Band | Insertable length | Girth (circumference) | Timing read |
|---|---|---|---|
| XS | 7–10 cm (2.7–4 in) | < 8 cm (3.1 in) | Short ramp, 1 step, short hold |
| S | 11–13 cm (4.3–5 in) | 8–10.5 cm (3.1–4.1 in) | Short ramp, 1–2 steps |
| M | 14–16 cm (5.5–6.3 in) | 10.6–12.5 cm (4.2–4.9 in) | Mid ramp, 2 steps |
| L | 17–20 cm (6.7–7.9 in) | 13–15 cm (5.1–5.9 in) | Long ramp, multi-step, long hold |
| XL | 21 cm+ (8+ in) | 15+ cm (6+ in) | Longest ramp, most steps, longest hold |
| Extreme / fantasy | 25–40+ cm (10–16+ in) | 17–30+ cm (6.5–12+ in) | Slowest ramp, pauses at every texture/bulge/knot; hold longest; deformation reference for the pipeline |

Bands are timing classes: a band is defined by ramp-step count +
hold duration, never by an anatomical measurement from a clip.
A clip's band is assigned from the toy's published band (where the
toy is named in the clip report) or left UNBANDED if the toy is
not identified — never guessed from frames.

### 11D. Performers — none claimed

V2: public cam/creator lists associate large-toy solo work with
several cam creators (handles not verified — do not guess; cam rooms
are live-only, NOT a download route). **No studio performer is
claimed here.** This vertical pass adds NO performer names to this
lane — the cam-list names found in the squirting/watersports
searches are creator-list level and are NOT carried into the toy
lane, because a cam list naming a creator for squirting does not
verify them for a specific toy shape. The toy-shape clip is what
teaches; the performer slot stays OWED per shape class.

### Trackable vs timing-only

- TRACKED: hand phase (grip, angle, depth control — hands 2×21
  landmarks; 151: 160/160; 183: 352/352); hip/spine response timing
  (pose hip/shoulder centres); face channels during insertion
  (jaw/eye/brow TRACKED).
- AUTHORABLE: slow-insertion ramp as a phase track (frame → phase
  0–1) from hand + hip channels once a clip exists; deformation
  reference (surface deform + jiggle) from a held-insertion clip —
  pairs directly with the Adri deformation video work (large prop +
  surface deform + jiggle).
- TIMING-ONLY: knot/texture-pass events (hand-keyed); inflation
  start/stop (hand-keyed); the stretch/deformation itself (no
  stretch channel — hold duration + posture range only).
- OWED: every shape class; zero big-toy clips tracked today.

### Clip kind that would prove the missing pieces

One Jay-sent big-toy solo clip per shape class, in this order:
(1) knotted (knot-pass visible, hand + hip in frame);
(2) tentacle (micro-pauses at texture bands visible);
(3) oversized (long ramp, full build → hold);
(4) inflatable (insertion phase + inflation phase, both visible);
(5) horse-style; (6) double-ended. Each clip: solo, frontal or
3/4, hands + hips + face visible, at least 3 ramp steps visible.
Adri first (deformation + jiggle pairing).

---

## 12. Odd insertions

Definition (v2 §3J): object-timing track (object present → insert
→ hold → withdraw as separate timing events), stretch/deformation
timing per object shape, hand phase, face channels. Each object
shape is its own timing vocabulary — never averaged across objects.

### Sub-variants

| Sub-variant | Timing / posture / rhythm |
|---|---|
| **12-1. Balloon insertion** | Object is soft + expandable: insertion ramp is slow (balloon deforms on entry — the deformation is the timing signal, read as a slow ramp with micro-pauses); hold is a plateau (balloon held in place); withdraw is a slow release. Inflation (if the balloon inflates inside) is a second ramp (cf. §11 inflatable). Hand phase: grip is gentle + two-hand; angle control is the timing event. V2 attribution: Becky Berry per public lists (list-level, OWED). |
| **12-2. Food / object insertion** | Object is rigid or semi-rigid with a known shape (cucumber, lemon — Jay's own precedents: cucumber clip sent 2026-11-04, lemon fill/hold/release from the acts catalog O1–O3). Timing follows the object shape: a cucumber is a smooth-ramp object (no texture pauses); a lemon is a fill/hold/release object (jaw + cheek, O1–O3). Each food/object shape gets its own timing vocabulary; the lemon model (jaw ramp + plateau + drop + object stagger) transfers to O9 (multi-object mouth fill) only when labelled as a transfer. V2 attribution: Francys Belle, object warm-up timing per public lists (list-level, OWED). |
| **12-3. Fisting, vaginal** | Hand-as-object timing: insertion ramp is paced by hand phase (fingers → knuckles → wrist as successive timing events, hand-keyed from frames); hold is a plateau with the hand held in place; withdraw is a slow release. Posture: reclined / kneeling; hip/spine response is a slow oscillation, not a thrust rhythm. Face: jawOpen + eyeLookUp + brow per clip. Hand track is BOTH the object and the hand — the hand landmarks ARE the timing signal (2×21, TRACKED where in frame). V2 attribution: Ellen Betsy, Claudia Adams per public lists (list-level, OWED). |
| **12-4. Fisting, anal** | Same hand-as-object timing as 12-3, but posture is bent-over / kneeling (B3 arch family) and the ramp is slower with more pauses. Hand track + hip/spine track are the two primary channels. Face layer as 12-3. |
| **12-5. Fisting, double / two-hand** | Two hand tracks, separate phase series (never averaged) — one hand's rhythm vs the other's. The phase relationship between the two hands is the deliverable. Occlusion is highest here (hands + torso overlap) — expect hand gaps; gaps are framing, never filled. |
| **12-6. Object warm-up / stretching sequence** | A sequence of objects in increasing size band (§11C bands): each object is its own segment (insert → hold → withdraw), and the SEGMENT SEQUENCE (small → medium → large) is the deliverable. Segment boundaries at every object change. Never averaged across objects. |

### Performers — fisting cross-ref (new in this vertical pass)

V2 carried for odd insertions: Becky Berry (balloon), Francys
Belle (object warm-up), Ellen Betsy + Claudia Adams (fisting),
plus Jay's cucumber clip (parent's job, separate) and the lemon
fill/hold/release model (ACTS-CATALOG O1–O3).

New fisting names — publicly verified in public lists searched
2026-11-04 (list-level only, OWED as clips; cam/creator-list level
is weaker than studio-title level — flagged per name):

- **Ana Foxxx** — fisting cam lists name her for deep-stretch
  fisting timing (already v2 §1A B4, Black lane). 12-3.
- **Sara Jay** — same lists; veteran, forearm-deep framing,
  prolapse-tease timing named in the list copy. 12-3 / 12-4.
  (Also §1A B31.)
- **London Rivers** — same lists; double-fist + inflatable framing.
  12-5. (Also §1A B32.)
- **Sinn Sage** — same lists; lesbian fisting, mutual-fist framing.
  12-3 / 12-5.
- **Lena Paul** — same lists; curvy, wrist-deep + toy-fist hybrid
  framing. 12-3 / 12-4.
- **Adriana Chechik** — same lists; fisting icon framing, multi-
  fist gangbang framing. 12-3 / 12-5. (Also §6/§7/§8/§9/§10.)
- **Veronica Leal** — same lists; double-fist framing. 12-5.
- **Bailey Paige, Kitana Lure** — same lists; fisting phenom /
  tight-to-gape framing. 12-3.
- **Victoria Voxxx / Chanel Camryn** — title record (see §2):
  "Anal Stretching, Gaping, and Fisting" names fisting alongside
  gaping. Title-level, stronger than cam-list level. 12-4.

No new balloon-insertion performer was found in this pass beyond
v2's Becky Berry — balloon stays a single-name slot, OWED.
No new food/object performer was found beyond v2's Francys Belle
+ Jay's cucumber/lemon precedents — food/object stays OWED per
shape.

### Trackable vs timing-only

- TRACKED: hand phase (2×21 landmarks, where in frame); hip/spine
  posture (pose channels); face channels (jaw/eye/brow); jawOpen
  ramp + plateau for the lemon/food mouth variant (O1–O3).
- AUTHORABLE: object-timing track as a phase track (frame → phase
  0–1) from hand + hip channels once a clip exists; cheek-bulge
  proxy for the lemon variant (OWED — mesh proxy unbuilt).
- TIMING-ONLY: object entry/hold/withdraw events (hand-keyed,
  separate timing track — MediaPipe tracks people, not objects;
  there is NO object track in any CSV); object stagger (the fall
  stagger between objects in a release, O3); the stretch itself
  (no stretch channel).
- OWED: every object shape; zero odd-insertion clips tracked today
  beyond Jay's cucumber clip (parent's job, separate).

### Clip kind that would prove the missing pieces

One Jay-sent clip per object shape: balloon (insert → hold →
withdraw, hands + hips visible); food/object (one shape per clip,
full insert → hold 2+ s → withdraw); fisting vaginal (hand
insertion steps visible, frontal or 3/4); fisting anal (rear or
side view, hand + hip in frame); double-fist (both hands visible,
at least 3 cycles per hand). Adri first (stretch/deformation
timing on a thick build).

---

## 13. Ahegao and related exaggerated face / look work

Definition (v2 §4, verified from public reference pages, not from
a clip): an exaggerated face of intense arousal/orgasm, defined by
rolled or crossed eyes (whites visible), tongue stuck out, flushed
cheeks, open mouth, and loss of controlled expression. Related term:
ikigao (orgasm face, the realistic variant). Origin: Japanese porn
magazines (1990s) and hentai manga/anime (2000s); later a meme form
(ahegao + double peace sign) and a mainstream-creator form (Belle
Delphine's 2018 ahegao expressions, covered in mainstream press —
she is NOT thick, NOT an adult star in this list's sense, and is
included ONLY as a face-reference name, flagged as such).

### 13A. Face sub-types — status per sub-type (faces catalog)

Each sub-type states whether it is TRACKED, AUTHORABLE, or OWED,
using CATALOG.md + ACTS-CATALOG.md. A combo is labelled per part —
never "combo TRACKED" when any part lacks data (CATALOG C1 rule).

| Sub-type | Channels | Status | Evidence / note |
|---|---|---|---|
| **Rolled eyes** (eyes rolled up, whites visible) | eyeLookUpLeft/Right (ARKit); + eyeWide as the eye turns up (G12/G13) | **TRACKED** | 168: lookUp 0.84 @f179, sustained from ~f257; 022/056/092: 0.98 in the backfill pool. CAVEAT: 170 under-reads a visibly full roll (0.38 vs frames) — key by hand where the tracker under-reads; frame-check every slow-roll candidate. Slow roll = ramp in lookUp over 0.5–1.5 s (G12). Sustained roll = lookUp held high 1+ s with jaw open (G13, 168 ~f257+ is the reference). Snapped roll (< 0.3 s to peak) = AUTHORABLE timing, no verified snap segment isolated. |
| **Crossed eyes** (eyes turned inward) | eyeLookInLeft/Right (ARKit inward-gaze pair, G3) | **AUTHORABLE** | Channel exists; no crossed-gaze segment measured anywhere. A crossed look is easy to misread from a 2D tracker when the head is turned — frame-check any candidate segment before using it. FULL models mapped for look channels; Jessy via eye bones; Rahkasa eye candidate; Madelyn look mapping to verify. Verified segment OWED. |
| **Tongue out** (tip only / flat-extended / curled-inside) | tongueOut (ARKit, out-vs-not only — cannot distinguish tip-only from flat-out; the variant is a bone-pose difference, G9/G10/G11); F8/F9 | **AUTHORABLE — visible, never tracked** | No tongue column in any tracker CSV; videos 143/158/162/168 all show tongue visible-not-tracked. 168 from ~f257 is the sustained tongue-out reference (frames only). Tip-only (G9): tip protrusion, lips parted. Flat/extended (G10): full extension, jaw open wider (jawOpen mid/high, TRACKED channel). Curled/inside-mouth (G11): AU36 family, no channel, bone-pose only; closest visible moment 158 @f149. Rule (proven in the Qhala face proof): reads on camera only with parted jaw/lips; tongue direction local +Y forward, verify per model. Models: Qhala tongue00–14 best; Adri 18; Kiriko original 19 unique; Daldri 13+3; Kasumi 15; Pond 17; Madelyn 20 without lip/jaw pairing (partial). Jessy morph candidates unverified. Rahkasa OWED (no tongue bones, no tongue morphs). |
| **Flushed cheeks** (cheek raise / flush) | AU6 cheek raiser; ARKit nearest cheekSquintLeft/Right (approximation, labelled — F17/G5) | **OWED — dead channel** | cheekSquint reads 0.0 in every video checked (40/40). The flush/raise itself is visible in smiling/laughing frames (e.g. 170) but unmeasured. Fix route: a 478-mesh cheek-height measurement validated against DISFA AU6 intensity curves, or a different official face model. More clips alone do not fix this. FULL models have cheek-region bones that could approximate it (deformation unverified); Jessy/Madelyn cheekSquint UNMAPPED. |
| **Open mouth** (jaw open, lips parted) | jawOpen (F6/F7: AU26/27); lips part via jawOpen low-range + mouthClose near 0 (F18/G6) | **TRACKED** | jawOpen: 143 at 0.87 @f367, 168 at 0.91 @f332, 170 at 0.77 @f327, 050 at 0.86, 125 at 0.87. Low-range jawOpen (lips part) is present in every face video; 147's closed-pout (jawOpen max 0.05) is the closed end of the scale. F6 and F7 are one channel read at two intensities. |
| **Head tilt-back** | Head pitch track + neck angle (B2/S5); pose head pitch (nose vs ears) in full-body clips; face-mesh orientation in close-ups | **AUTHORABLE** | Pose channel exists; NO verified tilt-back segment exists in the checked reports — 143 tilts side to side, not back. Dedicated clip OWED. Pairing (tilt back + peak face, K1/K2) is OWED twice over. Models: all with neck/head bones. |
| **Brow relaxed** (brow deliberately NOT raised during a peak — the ahegao combo's brow state, C1/G16) | Brow channels near zero WHILE jaw is open and eyes are up or half-lidded — a negative state, read from brow channels staying low during a peak elsewhere | **AUTHORABLE** | Brow-low-during-peak segments exist inside 168's sustained section, but the "relaxed" reading must be checked frame by frame — 168 also carries browDown peaks 0.42/0.54, so "relaxed" cannot be assumed for the whole section (C1 caveat). Verified relaxed-during-peak segment OWED. Rahkasa OWED — no brow bones at all, so "relaxed" vs "lowered" is indistinguishable there. |
| **Half-lidded / dazed hold** (part of the ahegao tail) | eyeSquint mid (0.3–0.6) + eyeLookUp partial + jawOpen slack (0.1–0.3) + slow blink rate + brow relaxed (G4/C5) | **AUTHORABLE** | Squint/blink/look/jaw channels all move, but no HELD half-lid segment is isolated in any checked report. This is a HOLD state, not a peak — entered slowly (attack 1–2 s), decays slowly. A half-lid in one frame is a blink, not a hold. Madelyn squint/blink UNMAPPED — OWED there. |
| **Brow raised, pleading / open** (ahegao variant with brow up, not relaxed) | browInnerUp + browOuterUpLeft/Right (AU1+2, F14/G14) | **TRACKED** | Most saturated channel family in the library — 156 (1.00), 143/157/162 (0.99), 147 held (0.91). This is the variant that differs from the C1 ahegao recipe (which wants brow relaxed) — state which brow state a clip shows; do not merge them. |
| **Lip bite / lip suck / cheek suck** (related face/look lanes, v2 §4) | Lip bite AU32 (G7/F10): mouthPress + mouthRollLower (approximation). Lip suck AU28 (G8/F5): mouthRollLower/Upper + mouthPress. Cheek suck AU35 (F1): NO channel. | **Lip bite AUTHORABLE** (dedicated clip OWED; frame-check for teeth-on-lip). **Lip suck TRACKED** (via 151: rollLower 0.87 @f116, rollUpper 0.69 @f122, press 0.73/0.65; sustained-hold reading in 151's late frames; a longer 5+ s hold is still OWED). **Cheek suck OWED** (dead channel, no mesh measurement yet). | Cheek suck is the sibling F1 gap — needs a mesh-based hollow measurement or a new cheek control, then a deformation test. |

### 13B. Ahegao combos — how the sub-types combine

- **C1 ahegao-style combo** (CATALOG C1): tongueOut + eyeLookUp +
  jawOpen + brow relaxed. Status: **AUTHORABLE** (eye/jaw parts
  TRACKED, tongue part authored, brow-relaxed part AUTHORABLE —
  labelled per part, never presented as fully tracked). Reference:
  168 from ~f257 (jawOpen 0.91 @f332, eyeLookUp 0.84 @f179,
  tongue visibly out in frames but NOT in any CSV).
- **K1 pleasure-build combo** (ramp): browInnerUp rising +
  eyeLookUp rising + jawOpen rising from closed toward mid +
  mouthSmile or pucker per clip + blink rate slowing. Attack 2–5 s.
  Status: **AUTHORABLE** (every channel except tongue is TRACKED
  in isolation in 143/156/168, but no single clip is verified as a
  clean build ramp from neutral to peak).
- **K2 peak + decay combo** (release tail): all channels at peak,
  then decay 0.5–2.0 s back toward neutral, blink rate recovering
  first and jaw closing last (order to verify against a real peak
  clip — starting hypothesis, not a measured constant). Status:
  **AUTHORABLE** (peak frames exist: 168 @f332, 143 @f367; a
  verified peak-to-neutral decay TAIL in one continuous clip is not
  isolated).
- **K4 dazed-after combo** (post-peak tail): G4 half-lidded hold +
  jaw slack + gaze unfocused (look channels mid, drifting) + slow
  blink recovery. Status: **AUTHORABLE** (no verified post-peak
  dazed tail in any checked report).
- **Torogao variant** (related, from the ahegao reference pages):
  flushed face, eyes slightly opened, slightly teary — a softer,
  understated variant vs the exaggerated ahegao. Face channels:
  same as ahegao but at lower intensity (0.3–0.6 driver scale) +
  flushed cheeks (OWED channel). Status: **AUTHORABLE for the
  eye/jaw parts; OWED for the flush part.** Named so the two
  variants are not merged.
- **Ahegao double peace** (meme form: ahegao + double peace sign
  with both hands): face combo (C1) + hand phase (both hands in
  V-sign, 2×21 landmarks, TRACKED where in frame — B6). Status:
  **AUTHORABLE** (face parts as C1; hand part TRACKED in general,
  OWED as a combined clip). The hands are the proof the meme form
  is present — a face-only clip is not a double-peace clip.

### 13C. Performers — ahegao-lane names

V2 carried: Japanese AV lane (Anri Okita §1C, Maria Nagai §1C —
face-forward work in their public lists), plus any thick performer
in §1 whose face-forward clips show the look (Luna Star, Abella
Danger, Kissa Sins — face layer to Kiriko first). Library reference:
video 168 (face close-up, sustained tongue-out + eye roll from
~f257) — a FACE reference, not a performer attribution.

New in this vertical pass — publicly verified in public reference
pages / lists searched 2026-11-04 (list-level only, OWED as clips;
ahegao is a FACE lane, not a build lane — thick build is NOT
required for a face reference, but a thick performer's ahegao clip
is still the preferred mocap target):

- **Yume Kana** — ahegao reference page (NamuWiki): "the AV
  actress who most closely resembles it" (live-action ahegao).
  Face-reference level.
- **Ema Kisaki, Yuu Kawakami** — same page: "frequently perform
  extremely exaggerated ahegao". Face-reference level.
- **Melody Marx** — same page: American performer who works in
  Japan, recreates ahegao in AV; in the US she was told not to do
  it, in Japan directors were satisfied with it. Face-reference
  level; cross-lane (American + Japanese AV).
- **Yuuki Moon** — ahegao creator list (EliteMeetsBeauty): ranked
  #1 ahegao pioneer in that list, eyes-rolling-back + tongue-out
  customs. Creator-list level.
- **Kayla Pufff, Ana Vavx, Yumi Eto, Princess Lily** — same creator
  list: Kayla (tongue long, eyes crossed); Ana Vavx (thick queen,
  intense tongue — the only thick-framed name in that list's top
  entries, flagged as such); Yumi Eto (eye-roll intensity named);
  Princess Lily. Creator-list level.
- **Belle Delphine** — carried from v2 §4 as a face-reference name
  ONLY (2018 ahegao expressions, mainstream press). NOT thick, NOT
  an adult star in this list's sense. Flagged as such; not a mocap
  target for the thick lanes.

### Trackable vs timing-only (ahegao)

- TRACKED: eye roll (eyeLookUp), open mouth (jawOpen), brow raise
  (browInnerUp/OuterUp), lip suck (roll/press via 151), smile/grin
  parts. Best mocap for the lane: a face-forward clip with a held
  ahegao beat (eye roll + tongue out + jaw open together, 2+ seconds
  held). Kiriko first (face), Adri second (same face channels on
  her mapping).
- AUTHORABLE: tongue out (all three variants), crossed eyes, head
  tilt-back, brow relaxed, half-lidded hold, the C1/K1/K2/K4 combos
  as wholes.
- OWED: flushed cheeks (dead channel — tracker fix, not a footage
  fix); cheek suck; the held ahegao beat as a clip (168 is the
  closest reference and it is a face close-up, not a held-beat
  performance clip); the snap eye-roll timing; the verified
  relaxed-during-peak segment; the post-peak dazed tail.

### Clip kind that would prove the missing pieces

One Jay-sent ahegao-lane clip: face-forward, frontal, well-lit,
held ahegao beat 2+ s (eye roll + tongue out + jaw open together),
then a decay tail (K2) and a dazed tail (K4) in the same continuous
take if possible. A second clip for the crossed-eyes variant
(frontal, head still — frame-check required). A third clip for the
double-peace form (face + both hands in frame). Kiriko first.

---

## 14. Cross-lane map — which sub-variants share a timing vocabulary

Reuse, do not re-invent: these transfers are LABELLED as transfers,
and the first mocapped variant in each family is the one Jay named.

- Ramp → hold → release (stretch family): §2 gaping (held) = §8 DAP
  (held) = §10 triple anal (held) = §11 knotted/inflatable insertion
  = §12 balloon/fisting hold. Same envelope, different posture
  channels and different ramp-step counts. Transfer the ENVELOPE,
  never the posture.
- Build → peak → decay (episode family): §3 squirting (single /
  multi-episode) = K1 → K2 face combos = §13 ahegao beat + decay
  tail. Same envelope, different channels (hip/arch vs face).
- Fill → hold → release (oral family): O1–O3 lemon = §4-3 urine
  drinking (mouth variant) = O9 multi-object mouth fill. Same
  phases, different contents; cheek part OWED in all three.
- Two/three-track rhythm (group family): §6 gangbang rotation =
  §7 DP = §8 DAP = §9 triple pen = §10 triple anal = §11
  double-ended = §12 double-fist. Same rule (separate tracks, never
  averaged; segment boundaries at every change), different track
  counts and different posture channels.
- Hand-phase vocabulary (hand family): §11 big toys (grip/angle/
  depth) = §12 fisting (hand-as-object) = §3-4 toy-triggered
  squirting = §13 double peace (V-sign). Same hand channels (2×21),
  different jobs per lane.

---

## 15. OWED list — per lane

Everything below is OWED until a Jay-sent clip exists for it, with a
REPORT behind it. Nothing in this file is collected, tracked, or
landed. "Performer OWED" means no clip by that person; "clip OWED"
means no clip for that sub-variant at all.

### 15.1 Background lanes

- **Black (§1A):** one clip per performer slot, B1–B32 (v2 B1–B25 +
  vertical B26–B32). First: Moriah Mills, Ebony Mystique, Ana Foxxx
  (bounce/walk); then Victoria Cakes, Yumtheeboss, Breyana Moore,
  Cher Adele, Misty Stone, Sara Jay, London Rivers. Source to try
  first: Melanin Beauties reels; FDown recovery of reel
  26826713750359432 (v2 §1/§6 — lane decided by its recovered
  owner/caption).
- **Latina (§1B):** one clip per performer slot, L1–L23 (v2 L1–L15 +
  vertical L16–L23). First: Luna Star, Mandi May, Luna Lark
  (hip/twerk); then Veronica Rodriguez, Gina Valentina, Julianna
  Vega, Miss Raquel, Canela Skin, Sophia Leone, Victoria June,
  Ruth Lee.
- **Asian (§1C):** one clip per performer slot, A1–A26 (v2 A1–A16 +
  vertical A17–A26). First: Anri Okita, Maria Nagai, Lotus Bombb
  (posing); then Ruri Saijo, Julia Kyoko, Nana Fukada, Nami Hoshino,
  Nanami Matsumoto, Marica Hase, Ai Uehara, Avy Scott, Yui Hinata,
  Yuki Sakurai.
- **Other (§1D):** one clip per performer slot, O1–O16 (v2 O1–O9 +
  vertical O10–O16). First: Ambra Dolce, Claudia Adams; then Angel
  Dark, Elle Brook, Liliane Tiger, Adriana Chechik (act lanes, not
  build), Dani Daniels, Vicki Chase, Jasmine Jae.

### 15.2 Gaping (§2)

- One held-gap clip per sub-variant: 2A-1 anal held, 2A-2 anal pulse,
  2A-3 vaginal held, 2A-4 vaginal pulse, 2A-5 each size class
  (small/medium/large/extra as timing classes).
- One clip per performer slot: Chanel Grey, Becky Berry, Ellen
  Betsy, Ambra Dolce, Claudia Adams (v2) + Chanel Preston, Ashley
  Blue, Victoria Voxxx, Chanel Camryn, Adriana Chechik (vertical).
  Alex Grey / Elena Koshka slots are list-only with the teen-framing
  exclusion restated — no clip is sought from a teen-framed title.

### 15.3 Squirting (§3)

- One clip per sub-variant: 3-1 single-episode solo, 3-2
  multi-episode, 3-3 paired, 3-4 toy-triggered, 3-5 arch-dominant.
- One clip per performer slot: Chanel Grey, Luna Lark, Luna Star,
  Lotus Bombb (v2) + Cytherea, Jessa Rhodes, Anna Bell Peaks,
  Flower Tucci, Kinzie Kenner, Lexi Love, Annie Cruz, Keeani Lei,
  Mia Rose, Veronica Rodriguez, Riley Reid, Skylar Mae, Bonnie
  Rotten, Adriana Chechik, Ruth Lee (vertical).
- Fluid sim stays PROPOSED until Jay confirms it — never tracked.

### 15.4 Urine drinking / watersports (§4)

- One clip per sub-variant: 4-1 receiving, 4-2 giving, 4-3 drinking
  (mouth variant — weakest-attributed, first priority), 4-4 solo
  wetting/hold, 4-5 group/paired.
- One clip per performer slot: Becky Berry, Ellen Betsy, Ambra
  Dolce, Ulli Weiss (v2) + Ruby Soho, Zara, LillithGODDESS,
  Skylar Mae, HotKinkyJo, Livvalittle (vertical, creator-list level).
  Ambra Dolce drinking-variant title evidence (IMDb titles naming
  "Pee Drink" / "Piss Drinking") is the strongest title evidence
  found — still OWED until a Jay-sent clip exists.

### 15.5 Vomiting / gagging (§5)

- **Gagging (5A):** one clip per sub-variant (5A-1 throat-led,
  5A-2 hand-led, 5A-3 sustained deepthroat gag, 5A-4 gag-spit/expel)
  + one clip per performer slot: Rocky Emerson, Alektra Blue, Mia
  Malkova (vertical, title/cast level). Aurora Monroe, Emily Grey,
  Selma Sins, Tia Cyrus, Alina West, Iris Rose slots are list-only
  with the teen-framing exclusion restated.
- **Vomiting (5B): NO confirmed performer. Slot OWED, performer
  UNCONFIRMED.** One Jay-sent clip per sub-variant (5B-1 single
  expel, 5B-2 repeated/heaving, 5B-3 received, 5B-4 gag-to-vomit
  transition) OR a correction from Jay that the lane has no
  performer / should be dropped. The shock-video names (Latifa,
  Raquel, Leslie, Mary Castro) and the horror art-film names
  (Regan Fox, Filthina Pig / LucyFur Dahmer) found in the
  2026-11-04 search are NOT accepted as vomiting-lane performers
  and are recorded here only so the search is auditable.

### 15.6 Gangbangs (§6)

- One clip per sub-variant: 6-1 small group (3–4), 6-2 large group
  (5–7), 6-3 marathon (8+), 6-4 airtight, 6-5 finale beat
  (gaping/squirting inside the group).
- One clip per performer slot: Claudia Adams, Ambra Dolce, Francys
  Belle, Skyy Black, Candela X (v2) + Adriana Chechik, Angela White,
  Abella Danger, Ava Addams, Mia Malkova, Jenna Haze, Riley Reid,
  Charlotte Sins, Bryce Adams, Kleio Valentien, Molly Markova
  (vertical). Kazumi slot is host-statement level only, OWED and
  weaker than the title records.

### 15.7 Double penetration (§7)

- One clip per sub-variant: 7-1 vaginal+anal, 7-2 double-vaginal,
  7-3 vaginal+oral, 7-4 toy+partner, 7-5 position-change sequence.
- One clip per performer slot: Chanel Grey, Ambra Dolce, Ellen
  Betsy, Becky Berry, Sofie Gostosa, Claudia Adams (v2) + Adriana
  Chechik, Dani Daniels, Vicki Chase, Jasmine Jae, Abella Danger,
  Kendra Lust, Bryce Adams, Mia Monroe, Kayla Bumsy, Brianna Bums,
  Heidi Mayne, Dana DeArmond, Carrie, Nikita Bellucci, Tiffany Doll,
  Eloa Lombard (vertical).

### 15.8 DAP (§8)

- One clip per sub-variant: 8-1 held, 8-2 pulse/alternating, 8-3
  simultaneous, 8-4 DAP+oral, 8-5 first-time/debut structure.
- One clip per performer slot: Ambra Dolce, Ellen Betsy, Becky
  Berry, Claudia Adams (v2) + Adriana Chechik, Dani Daniels, Vicki
  Chase, Jasmine Jae, Nikita Bellucci, Tiffany Doll, Eloa Lombard
  (vertical).

### 15.9 Triple penetration (§9)

- One clip per sub-variant: 9-1 vaginal+anal+oral, 9-2 vaginal+
  double-anal, 9-3 double-vaginal+anal, 9-4 position-change sequence.
- One clip per performer slot: Francys Belle, Claudia Adams (v2) +
  Adriana Chechik (vertical, strongest title evidence), Emily Willis,
  Riley Reid, Jessa Rhodes, Abella Danger (vertical, creator-list
  level). Dani Daniels is NOT claimed for triple pen (DP/DAP only).

### 15.10 Triple anal (§10)

- **Slot OWED, performer UNCONFIRMED.** V2's Candela X entry stays
  WEAK / not trusted (single low-quality list entry).
- New stronger list-level candidate (still OWED): Adriana Chechik —
  first triple anal scene, 2014 film *Gangbang Me*, per Wikitia
  biography. Still OWED until a Jay-sent clip exists.
- One clip per sub-variant: 10-1 held, 10-2 pulse/alternating,
  10-3 simultaneous, 10-4 triple anal + oral — OR a correction from
  Jay that the lane has no performer / should be dropped.

### 15.11 Big toys (§11)

- **NO performer claimed in this lane — toy table only, kept.**
- One clip per shape class: knotted, horse-style, tentacle,
  oversized, inflatable/expandable, double-ended.
- One clip per size band where the toy is named: XS / S / M / L /
  XL / extreme-fantasy (§11C bands). Unbanded if the toy is not
  identified — never guessed from frames.
- Named toy references (no performer): Flint, Ika, Chance, Stan,
  Tempestt, Orochi, Nøkken (Bad Dragon, v2 §3I).

### 15.12 Odd insertions (§12)

- One clip per object shape: 12-1 balloon, 12-2 food/object (one
  shape per clip — cucumber precedent is the parent's job,
  separate; lemon is O1–O3), 12-3 fisting vaginal, 12-4 fisting
  anal, 12-5 double/two-hand fisting, 12-6 object warm-up sequence
  (increasing size bands).
- One clip per performer slot: Becky Berry (balloon), Francys Belle
  (object warm-up), Ellen Betsy + Claudia Adams (fisting) (v2) +
  Ana Foxxx, Sara Jay, London Rivers, Sinn Sage, Lena Paul,
  Adriana Chechik, Veronica Leal, Bailey Paige, Kitana Lure,
  Victoria Voxxx, Chanel Camryn (vertical, fisting cross-ref).

### 15.13 Ahegao (§13)

- One held-beat clip (eye roll + tongue out + jaw open together,
  2+ s held) + decay tail (K2) + dazed tail (K4) in one continuous
  take if possible; one crossed-eyes clip (frontal, head still,
  frame-check required); one double-peace clip (face + both hands).
- One clip per performer slot: Anri Okita, Maria Nagai, Luna Star,
  Abella Danger, Kissa Sins (v2) + Yume Kana, Ema Kisaki, Yuu
  Kawakami, Melody Marx (vertical, face-reference level) + Yuuki
  Moon, Kayla Pufff, Ana Vavx, Yumi Eto, Princess Lily (vertical,
  creator-list level). Belle Delphine is a face-reference name only.
- Tracker-side OWED (not footage): flushed cheeks (dead channel —
  mesh cheek-height measurement or a different official face model);
  cheek suck (mesh hollow measurement); verified relaxed-during-peak
  segment; verified post-peak dazed tail; snap eye-roll timing;
  crossed-eyes verified segment; head tilt-back verified segment.

### 15.14 Tracker / model fixes owed across all lanes (not footage)

- Mesh cheek/nose measurement build (cheek-bulge proxy + nose-
  wrinkle proxy, validated against DISFA AU6/AU9 curves) — unlocks
  flushed cheeks, cheek suck, cheek puff, nose wrinkle, lemon
  cheek parts, straw/suck cheek part, gag nose part. Zero new
  footage; real work (proxy build + validation).
- Gaze-channel measurement pass on existing CSVs (eyeLookLeft/
  Right/Down/In/Out maxima across the 30 backfill full-face videos
  + named face videos) — upgrades G1/G2/G3 toward TRACKED, feeds
  crossed-eyes + teasing look. Zero new footage.
- Breathing proxy (S6): chest-scale from segmentation mask or
  shoulder-raise oscillation — unbuilt, unvalidated; breathing rate
  must NOT be quoted from any existing CSV.
- Tongue model test (candidate official face model for a tongueOut
  column, tested against 168 ~f257+ frames) — if it fails, tongue
  stays AUTHORABLE and that failure is reported as a failed test.
- Model gaps that stay OWED regardless of tracker: tongue on
  Rahkasa (no bones, no morphs), brow on Rahkasa (no brow bones),
  blink/squint on Madelyn (unmapped), pucker on Madelyn (unmapped).

---

## 16. Limits and exclusions (kept from v2, restated for this vertical)

- Adults only; anything teen-coded is excluded even where 18 is
  claimed. Names carried from teen-framed titles in §§2/5 are
  list entries only, never build references, and no clip is sought
  from a teen-framed title.
- No porn video links in this file. Handles only where verified;
  the rest say "handle not verified — do not guess".
- No repost/leak/aggregation page was used as a source, linked, or
  downloaded from. Public list pages that surfaced in search were
  used for NAMES only; their video pages were not used. Cam rooms
  are live-only viewing references, NOT a download route, and no
  cam-room recording is used or recommended. Paid pages are NOT a
  free route — if a clip needs a subscription, it is OWED for Jay
  to send, never bypassed.
- Specialty attributions are list-level, not scene-level: a name in
  a lane means public lists associate the name with the lane, not
  that any specific clip is verified. Jay's clip is what verifies
  a lane. A name appearing in a public list is NOT a claim that a
  clip by that person is collected.
- Triple anal (§10) and vomiting (§5B) are the weakest lanes:
  triple anal now has a stronger list-level candidate (Adriana
  Chechik, biography-level) but is still OWED; vomiting has NO
  confirmed performer and stays OWED. Both are kept as OWED slots
  because Jay named them, with the weakness stated, not hidden.
- Big toys (§11) is a toy table only with NO performer claimed —
  kept that way in this vertical pass.
- This file is staged research. Nothing here is collected, tracked,
  or landed until a Jay-sent clip exists with a REPORT behind it.
- Verification basis for the new names in this file: public web
  searches run 2026-11-04 (performer lists, cast listings, title
  records, biographical pages, creator lists). Search-result
  quality varies by lane — title/biography records are stronger
  than creator lists, which are stronger than cam lists — and each
  new name is flagged with its basis in its lane section. Where a
  search returned only a shock-video wiki, a horror art-film
  record, or a host statement, that source was NOT accepted as a
  performer verification and is recorded as such in §5B/§6.
