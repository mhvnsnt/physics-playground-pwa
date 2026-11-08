# World content inventory — measured from disk, 2026-11-04 (world content pass)

Jay's order: no capsules, no coloured blocks, no placeholders. Only real
assets on disk go into the world. Anything not on disk is OWED, never faked.

## A. Playable characters (in the staged build, verified)

All in `~/workspace/integrated-rebuild/models/` (copied into the build):

| Character | File | Size | Clips (measured) | World role |
|---|---|---|---|---|
| Adri | `Adri_phone.glb` | 81.4 MB (82 MB on disk) | `AUTHORED_idle_60`, 727 joints, textured | Player or NPC |
| Kiriko Original | `Kiriko_phone.glb` | 43.5 MB (44 MB on disk) | `AUTHORED_idle_60`, 624 joints, textured | Player or NPC |
| Qhala | `Qhala_complete.glb` | 29.5 MB (30 MB on disk) | 3 clips incl. `QHala_AUTHORED_LIFE_v01` | Player or NPC |

Notes: Adri/Kiriko are PROVISIONAL — side-by-side Blender proof still owed
before landing; Kiriko's 624-joint count conflicts with the earlier audit's
123/253 figures and must be re-verified against the original blend.
No character rests in T-pose: only idle/life/breath clips qualify as a
resting state (see `modules/idle-life.js` `pickIdleClip`).

## B. Other favorites — OWED, not in the world, no stand-in

Per the staged roster table (`modules/roster-data.js`, measured 2026-11-04);
no playable GLB for any of these sits in the staged build, and no capsule
or block figure stands in for a named character:

- Daldri — GLBs found on disk carry 0 animation clips; idle clip owed from
  the rig-motion pass.
- Conduit — same: 0 animation clips; idle clip owed.
- Melanie Hazelton — only action found is `LBF RIGAction`, content
  unverified; identification + idle clip owed.
- Jessy — phone GLB rejected on record (T-pose arms); re-pose fix from the
  original blend owed.
- Kasumi — 0 animation clips; idle clip owed.
- Chun-li Summer — 0 animation clips; idle clip owed.

## C. Toybox props/toys — REAL, on disk, verified

14 fixed-staged phone GLBs: the 13 gap-fill stage exports in
`~/workspace/gap-fill-work/stage/blender-exports/` (13,269,396 B total,
per that stage's MANIFEST.md with per-file SHA) PLUS AnalHook, whose
phone GLB already existed and was out of scope for that stage (47,460 B,
SHA-256 `fab6d70fdaed448ee5dd0a2cd2b2a6652f4da833caf102902c6be0ffac86b738`,
identical in `keep-working-100/exports/` and the browser-download copy).
AnalHook was downloaded in the same Toybox session (sess-1547372171,
item 59, between DoggyDong 48 and BenWa 60) — the earlier "13" count was
stale; disk holds 14. All 14 are COPIED into the staged build's
`models/props/` and placed by `modules/world-content.js`.

| Prop | File | Size on disk | Meshes (per stage manifest) | Caveat |
|---|---|---|---|---|
| Baseball bat + ball | `BaseballBat_phone.glb` | 11,300,208 B | 2 (Bat, BaseBall), 3 images | None |
| BenWa balls | `BenWa_phone.glb` | 53,448 B | 2, 0 images (plain colours) | None |
| Coke bottle | `CokeBottle_phone.glb` | 129,816 B | 4, 0 images | Label texture `CokeTexture2K.png` missing from disk |
| Coke can | `CokeCan_phone.glb` | 81,520 B | 1, 1 placeholder image | Label texture missing from disk |
| Corncob | `Corncob_phone.glb` | 171,016 B | 2, 1 image | None |
| DoggyDong | `DoggyDong_phone.glb` | 317,124 B | per stage manifest | None |
| DoubleEnder | `DoubleEnder_phone.glb` | 70 KB | per stage manifest | None |
| FloorDildo | `FloorDildo_phone.glb` | 144 KB | per stage manifest | None |
| HairBrush | `HairBrush_phone.glb` | 49 KB | per stage manifest | None |
| HorseDilder | `HorseDilder_phone.glb` | 96 KB | per stage manifest | Procedural/transmissive as authored |
| LubeTube | `LubeTube_phone.glb` | 170 KB | per stage manifest | None |
| MagicWand | `MagicWand_phone.glb` | 73 KB | per stage manifest | None |
| Sharpie | `Sharpie_phone.glb` | 588 KB | per stage manifest | None |
| AnalHook | `AnalHook_phone.glb` | 47,460 B | 1 mesh (Hook.Geo), 0 images, 1 anim | Not re-exported by the gap-fill stage (phone GLB already existed); copied from `keep-working-100/exports/` |

Work files behind them: `~/workspace/gap-fill-work/work/toybox/*_work.blend`
(13 files). These are the real downloaded Toybox items, not substitutes.
They go into the world as placed props (ground-level prop area along the
paths), at real scale, with their own geometry — never on invented block
furniture.

## D. Environments — the honest gap

- **SmutBase environments x10: OWED, 0 files on disk.** The 2026-11-03
  toys/environments queue records all 10 environment URLs as NOT
  RECOVERED (5 named, 5 unnamed; named ones include Stony Beach and
  Mucki's House per the queue). No environment file exists to place, so
  none is faked. Next step (parent/browser job): recover the 10 URLs from
  Jay's sent links / the SmutBase queue, download one at a time, export +
  proof each.
- **Town square lot: EXISTS but NOT USED as houses.**
  `~/workspace/menus-v4-work/town-square-lot.glb` — 82 KB, 23 meshes
  (cubes/cones/cylinders), 6 plain-colour materials, 0 images, 0 anims.
  Verdict on record: PASS as authored (in `menus-v4-work/`), NOT restored
  from any external original — there is no SmutBase base file for it.
  It is deliberately NOT placed as the world's houses: it is the same
  block style Jay rejected in Live World v6. Using it would reproduce the
  complaint, not fix it.
- **Workspace-wide sweep (2026-11-04):** a `*.glb` sweep across the
  workspace found no environment files anywhere besides the town-square
  lot above (other hits were character/prop GLBs, including the Toybox
  duplicates under `gap-fill-work/blender-exports/stage/`). The 0-of-10
  SmutBase environment figure stands.
- **Result for this pass:** the world is open ground + paths + real
  characters + real Toybox props, with houses/trees as an explicit owed
  gap (see §E), not a block diorama pretending to be a place.

## E. Owed list (world content)

1. SmutBase environments x10 — recover URLs, download one at a time,
   export + proof each (blocks real houses/trees/places).
2. Idle clips for Daldri, Conduit, Kasumi, Chun-li Summer (rig-motion
   pass) — blocks those four joining the world as NPCs.
3. Melanie identification + idle clip — blocks Melanie joining.
4. Jessy re-pose fix from the original blend — blocks Jessy joining.
5. Coke bottle/can label textures (`CokeTexture2K.png`,
   `CokeTextureLabel2K.png`) — props place without labels until recovered;
   Jay still owes the source for these (open decision).
6. Adri/Kiriko side-by-side Blender proof + Kiriko joint-count
   re-verification — blocks landing, not staging.

## F. What the world keeps from the select/world job

Full-scale ground, NPC dwell → walk-path → dwell life loop
(`modules/idle-life.js`), status line counting live characters, no
T-pose resting state, no text-row select. The capsule neighbours from
Live World v6 are gone: NPC slots are filled only by the three playable
models above; unfilled slots stay empty and owed, never capsule-filled.
