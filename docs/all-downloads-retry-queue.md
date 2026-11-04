# All downloads — every batch, one queue, plain words

This file + `docs/all-downloads-retry-queue.json` are the master list.
Nothing in here is a model file. Model files stay on Jay's own machine,
private, never in the repo. Sizes are the sizes the web pages listed,
never a landed size, unless the line says ON DISK with a measured size.

## The one rule that matters

**One file at a time. Never in parallel with another SmutBase download.**
The site's failures ("currently unavailable / too many files at once /
server overwhelmed") are caused by parallel downloads. Running jobs are
NOT duplicated: Batch L, Batch M, Batch I, the Bulma retry, and TeraBox
Wolf keep running as they are. Nothing in this queue starts until the
site limit clears AND no other SmutBase download is running.

## Next single file to retry — just this one, alone

**Batch H — Ultimate Cum Library v2 (VRAnimeTed) — file
`blender_assets.cats.txt` — 404 bytes — FAILED.**
https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/
First the transfer came back unknown, then the site said the file is
currently unavailable, probably because too many files are being
downloaded at once or the server is overwhelmed. Retry this one file
first, alone. Do not start anything else until its outcome is confirmed
(landed size on disk, or failed again).

After that file, the queue head moves to the next smallest failed file:
Batch G rig_tools (58 KB), then Batch C Fishnet (155 KB), then Batch B
lollipop (175 KB), then the rest in the JSON queue, batch by batch,
smallest first inside each batch. Three groups keep Jay's set order
instead of pure size order, and they wait their turn:
- **Amazon → Aylin normal → She-Hulk** (Amazon first, Aylin only after
  Amazon lands, She-Hulk only after Aylin lands).
- **Batch 3: Videl → Da'ree → the other 8** (Videl is Jay's batch-3
  favourite and the first retry in that batch).
- **16-file job: Nico first**, then the rest in list order.

## Batches C, D, F, K — full lists recovered (were not delivered in chat)

These are now in full in `docs/all-downloads-retry-queue.json` under
`batch_C_full_list`, `batch_D_full_list`, `batch_F_full_list`, and
`batch_K_full_list`. In short:

**Batch C — 20 links, 19 unique.** Cheelai (59.27 MB), KM Eve and Evan
Probe (18.9 MB), spikeDk (172.43 MB, NON-RIGGED), Carnage Marvel Tokon
(52.33 MB, MALE — not an adult female), Servant-Chan (84.87 MB, basic
rig), Momo Yaoyorozu IK+Rigify (58.66 MB, CC BY-ND), Kyoka Jiro
(45.28 MB), Teeth and Tongue Mesh Pack (4.71 MB, resource), Thicc Miss
Circle (12.42 MB), Fishnet Material (155.13 KB, clothing/material —
FAILED first file), Rumi Usagiyama / Mirko (49.82 MB), Mina Ashido
(15.11 MB), Roku God of Nothing (139.19 MB, Auto Rig Pro), Tsuyu Asui
(32.65 MB), Charmcaster (15.2 MB, CC BY-SA, Auto Rig Pro — also in
Batch D, do NOT download twice), Tickle Chair (94.02 MB, prop),
Ghostface Female (176.04 MB), PVZ PeaBlaze (83.08 MB, page states fully
rigged with a fully nude alternate — NOT visually verified), Rumi
Usagiyama IK+Rigify (7.21 MB, a different project from the Mirko one).
One link was a duplicate of Cheelai.

**Batch D — 10 links, 8 new.** Android 18 (81.84 MB, CC BY-SA, ReVAmped
V5), She Hulk Futa+Female (236.77 MB main, plus textures/female files),
KM Gengar (blend 44.18 MB, textures 4.39 MB LANDED, SFM 5.65 MB FAILED,
unitypackage 57.51 MB — page Category: Male), Meggy Spletzer (62.74 MB,
bare-skin STATED: "she isn't wearing any clothes"), Summer Festival
Sombra (294.14 MB), Miasma (70.26 MB, Dr. Drigg Base 13.2, futa toggles),
Kirill Volkov (73.11 MB, Category Male), Naoe Fujibayashi (205.95 MB
main, CC BY-SA). Charmcaster and Mei are duplicates of other batches —
do NOT download twice.

**Batch F — 12 links, 10 unique.** Anal Candle Holder (274.08 MB, prop),
Allay Minecraft (8.89 MB, Revamped 5 — NOTE: Minecraft-style, which
Jay's filter normally excludes; flagged), K'Ino (310.92 MB, Rigify x
AutoRigPro, alien/monster girl), Core Chan (8.33 MB, Revamped 5 + eye
rig), O'Pai (137.39 MB, Rigify x Rig Creator), Human Cage (14.13 MB,
prop, 1-bone rig), [NULL] 2.0 (958.99 KB, Category Male, genital prop —
FAILED first file, outcome unknown), Ahsoka Tano (1.31 GB), Kabal Penis
(4.9 MB, genital prop), King Spade (21.86 MB, female anthro/monster
girl). K'Ino and the Candle Holder each appear twice in the links —
do NOT download twice.

**Batch K — 10 links, all Furry/Anthro except one, bare-skin NOT STATED
for any.** Cream The Rabbit W/ Rouge Suit (65.71 MB), Lien-Da
(339.72 MB, Rigify, futa options), KaiRouge (122.58 MB, fully rigged),
Amy the Hedgehog v2 (54.37 MB, CC0, Rigify), Rouge the Bat (nottanj,
239.12 MB, will not work in 3.x), Honey The Cat Stylized (17.9 MB,
wings not rigged), rouge the bat (leonite, 11.85 MB, CC0, Rigify), Amy
rose (leonite, 6.72 MB, Rigify), Rouge The Onahole (3.61 MB, PROP,
4-bone rig — FAILED first file), KM Rouge Proportions Mod (70.41 MB).

For C, D, F, and K, the project names, creators, sizes, licences and
rigs above were recovered from the inherited batch reports. Their
download URLs were NOT in the inherited context, so the JSON marks them
"NOT RECOVERED FROM INHERITED CONTEXT" — recover the URL from the
original batch links before retrying. Do NOT guess a URL.

## Every other batch, in one place

- **A (5):** Colette FAILED (unknown, renderer failure), Amy Wong
  (551.61 MB), Thog (309.14 MB), Bulma NEW (480.72 MB — same Bulma as
  the running retry job, do NOT download twice), Chi-Chi and Videl
  REMAKE (487.92 MB, futa tag) — all NOT STARTED except Colette.
- **B (15 links, 14 unique):** candycorn LANDED (130 KB on disk),
  lollipop FAILED, then candycane, popsicle, Laa Laa, Dipsy, Tinky
  Winky, Po, Edith, Crusher, Hara, Droid Lady, Mileena (+ 835 MB
  textures), Marl, PeaBlaze, Leela, Kefla — NOT STARTED.
- **E (17 links, 15 unique):** 7 files LANDED (yeahgal, OWTBP, yeahboy,
  K3RF extras, HTST, HTST2, Rahkasa). Stopped at HTST3 (10.55 MB,
  FAILED). HTST4, Biker Couple, Miss Danger, Hornet, The Boss Remake,
  ROKMC-Chan, Slaanesh prop, Desert Gobbo, Sugar, Toru Hagakure, K3RF
  main, Hellraiser props — NOT STARTED.
- **G (10 links, 9 unique, 8 new):** rig_tools FAILED (absent on disk),
  then Grave bundle, Nyanlathotep, Hobkobbo props, Princess Peach
  Touring (nude body STATED), Dara-San, Mikiko/Kaito Duo, Sugar Dr.
  Drigg — NOT STARTED. Colette and Grussy duplicates — NOT twice.
- **H (10):** 404-byte txt FAILED (queue head, above), then NaughTyRig,
  Toybox props, D.va set, KinoPeach, Fluid Painter, Domina (nude body
  STATED), Widowmaker Spider, Nyotengu, Cum Library main, Pharah —
  NOT STARTED.
- **J (5 links, 4 new):** Metaball Squirt FAILED, then Quick Sticky
  Strings, Tristana, Nidalee, Metaball cum — NOT STARTED.
- **Batch 3:** Videl (102.15 MB, CC0 — FAILED, retry first), Da'ree
  (278.27 MB — retry second, Jay's next favourite), then Farnese thicc
  small file only (68.06 MB), Valkyrie, Bulma (lacoux3d), Minthara,
  Junker Queen latest only, Nxyara, Blue Diamond, Roxanne Wolf — sizes
  for the last 8 NOT RECOVERED, URLs NOT supplied to the earlier retry
  — recover them from the original Batch 3 links first.
- **SmutBase 13:** job itself FAILED, 0 files confirmed in that job.
  On disk via other jobs: Adri v5.2, Jessy 2.0, Build-A-Bod female.
  NOT LANDED: Kiriko (SultryRenders — Kiriko Blacked on disk is a
  DIFFERENT file), Lily, Halloween, Nasira, Torin, Qhala, Kasumi,
  Helen Parr, Ultimate Kiriko curvy file only, Hilde. Watch the
  size/licence discrepancies flagged in the JSON (Kiriko, Lily, Qhala)
  and re-check at download time.
- **Replacement 4:** Lae'zel LANDED. Nico Robin NOT LANDED (server
  limit). Dara-San NOT LANDED (never started). Vo UNCONFIRMED / treated
  as NOT LANDED (no file found on disk). Terminal job — needs Jay's
  word for a fresh single-file retry.
- **Melanie-like 4:** Astra on disk via another job. Lifeline, Sheva
  Alomar (main file only), Bangalore — NOT LANDED.
- **Amethyst alone:** NOT LANDED (139.93 MB, NA unavailable, Europe
  mirror returned no file). Jay has NOT answered: retry Amethyst alone,
  or leave Batch 1 paused. Do NOT decide for him.
- **16-file job:** Nico FAILED (three timeouts) — retry first. Then
  the anime/Overwatch/pop/Nicole 16 list in order (Yor, Tsunade, Makima,
  Yoruichi, Ashe, Mercy, Widowmaker, Mei, Symmetra, Marge, Shego,
  Harley, Elsa, Jessica Rabbit — rig NOT included, fails rig check as
  listed — Nicole). CONFIRM this is the job's set against the original
  job list before retrying; it is believed, not verified, from the
  inherited context.
- **Areola / body-type 10 (approved):** NOTHING attempted — the download
  job failed in under a minute on the browser side. Dr. Drigg (9.55 MB),
  Nicole (20.71 MB), Danica (57.28/56.03 MB), Sigrid (219.72 MB),
  Sable Ward (220.82 MB), K/DA Ahri (281.93 MB), Cydney (282.31 MB),
  Follie (367.94 MB), Mesa Heirloom (381.09 MB), Hong Meiling
  (445.52 MB). Do NOT retry the same way automatically.
- **Bulma + proportions 10:** RUNNING — do NOT duplicate. Spooki on
  disk, job completion NOT reported. Full list and live-listing
  differences are in the JSON.
- **Amazon / Aylin / She-Hulk:** Amazon FAILED TWICE (fresh retry
  19:09–19:11, unknown, no file anywhere on disk). Aylin normal and
  She-Hulk NOT STARTED, waiting behind Amazon.
- **Batches I, L, M:** RUNNING — do NOT duplicate, do NOT invent their
  lists. On-disk files with no batch report yet (Speculum, Milking
  machine, Cum Geometry, Wetness Shader, Fusta, Ann) are NOT assigned
  to any batch until a job reports them.
- **TeraBox Wolf:** RUNNING in its own window — do NOT duplicate.
- **Sketchfab approved set:** sign-in blocked at last check; a separate
  credential task was reported blocked (credential value not visible
  to that agent). Do NOT retry here until sign-in actually works.

## What this queue does NOT do

- It does NOT start any download. That is on purpose: the site is
  rate-limiting, and several browser jobs are already running.
- It does NOT put any model file in the repo. Only this manifest and
  code go to the repo.
- It does NOT claim any NOT STARTED or FAILED item is landed, and it
  does NOT guess a URL that was not recovered.
