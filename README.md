# Model measurements and bios — staging for parent push

Stage docs only. Do NOT push from this folder directly without the parent re-verifying HEAD first. Text/docs only, no model binaries.

## What is here

- `content/profiles/<character>.json` — one profile per character, measurements only. For characters that already have a repo profile (for example Scarlett and Madelyn), merge this file as a new `measurements` field into the existing profile. Do not replace the existing profile's rig, skin, jiggle, or animation fields.
- `docs/bios/<character>.md` — plain-language bio with measurements, method, uncertainty, and what could not be measured and why.

## Method, in short

Blender 5.2.0 LTS, original mesh vertices (not the subdivided evaluated mesh, which strips vertex groups in this build). Body mesh only, clothing and hair/eyes/accessories filtered by name where the file allows it. Bust, waist, and hip are cross-section loops from mesh edge intersections at a slice height, arms and legs filtered out by vertex group where the rig names allow it. Bust is the loop at the chest bone height. Waist is the smallest clean loop between chest and hips. Hip is the largest clean loop across the hip band. Height is body mesh feet to top of head in a standing rest pose. Weight is mesh slice volume times a standard human body density range of 950 to 1050 kg per cubic metre (central 985), plus about plus or minus 20 percent for the mesh method itself. Weight is an estimate, not a scale reading. Fictional characters only — not real-person medical data.

## Sanity rules applied before publishing a number

A number is published only if it passes: height 1.2 to 2.2 metres; bust 0.65 to 1.45 metres and width at most 0.55 metres; waist 0.55 to 1.30 metres, width at most 0.50 metres, and smaller than both bust and hip; hip 0.75 to 1.70 metres and width at most 0.70 metres; neck 0.25 to 0.50 metres and width at most 0.25 metres; thigh 0.35 to 0.95 metres; shoulder width 0.20 to 0.70 metres (bone-head distance — Rigify shoulder bone heads sit near the spine, so this usually fails honestly); hip-to-ankle 0.30 to 1.15 metres and shorter than height; volume 0.02 to 0.25 cubic metres. Anything that fails is listed as not measurable from this mesh, with the reason, never guessed.

## Known limits to fix in follow-up runs

- File scale is taken as stored (1 unit = 1 metre, or centimetres where the file says so). Some files store a character at a short or tall scale — the bio says so where height is under 4 ft 9 in or over 6 ft 7 in. Ratios are scale-free and are the most trustworthy numbers across files.
- Stylised thick models really do measure wide. A bust, waist, or hip that looks large next to a real person is what the mesh says, not a typo — the bio says the model is stylised where that applies.
- Arm-span slices and A-pose arms touching the torso can merge into a torso loop. Where that happened, the bust (Kiriko original) is listed as not measurable instead of publishing the arm-span number.
- Large blends (Qhala, Daldri, Conduit, Melanie, Kasumi, Chun-li Summer) timed out at 240 seconds under sibling Blender load in the first batch run. They are re-run with the fast script (measure10, volume skipped) and a 600-second limit, then a volume-only run for weight. Their bios in this staging folder will show weight as owed until that volume run lands.
- Lae'zel FUTA: zip on disk, blend not extracted yet. Bio is a placeholder with the exact next step. Do not copy female Lae'zel numbers into it.
- GoldenThumbs: base mesh has no head in the file, so height will be under-measured and must be flagged in its bio when that run lands.

## Status at 2026-11-03 ~12:42 CST (interim, batch still running)

Measured and staged (sample for parent verification before landing):
- Adri — 5 ft 11.4 in, bust 30.6 in, waist 30.4 in, hip 54.5 in, thigh 33.8 in, hip-to-ankle 38.8 in, ratios bust-waist 1.01, waist-hip 0.56, weight about 131 lb (127-140 lb density range). Neck and shoulder width not measurable from this mesh. Note: accessory meshes (Necklace, Pantie, Pastie) were in the body mesh list for this run, so bust/hip are upper estimates.
- Jessy 2.0 — 4 ft 4.1 in (file stores her at a short scale), bust 51.3 in, waist 46.7 in, hip 64.4 in, neck 10.4 in, hip-to-ankle 20.8 in, ratios 1.10 and 0.73, weight about 260 lb (251-277 lb). Thigh and shoulder width not measurable. Weight is high because the mesh itself is very voluminous for its height — stylised proportions, not a real person.
- Kiriko original — 5 ft 11.4 in, waist 38.1 in, hip 66.1 in, neck 17.9 in, thigh 33.7 in, hip-to-ankle 41.0 in, waist-hip 0.58, weight about 234 lb (226-249 lb). Bust not measurable (arm-span slice merged with torso in this A-pose file, so it was not published). Shoulder width not measurable.

Placeholder (no numbers guessed):
- Lae'zel FUTA mode — zip on disk, blend not extracted yet. Exact next step in its bio.

Still running in the batch (large blends timed out at 240 s or were killed under sibling load, to be re-run fast): Qhala, Daldri, Conduit, Melanie Hazelton, Kasumi, Chun-li Summer. Then the GLB characters (Lae'zel female, Astra, GoldenThumbs, Blender Studio female, Build-A-Bod Female, Wolf werewolf + women's, Western Heart 8, Ann, Rahkasa, Yeahgal, Yeahboy) in source order.

## Status at 2026-11-03 ~14:25 CST (after re-runs, volume batch running)

29 bios staged (28 sources + Lae'zel FUTA). Counts: measured with at least height + one circumference: Adri, Jessy 2.0, Kiriko original, Lae'zel female, Lae'zel FUTA, Astra, GoldenThumbs, Blender Studio female, Build-A-Bod Female, Wolf werewolf, Scarlett (waist/hip only), Madelyn (height/bust/hip), Ann, Menajerii, Pond, Ryusan, Tobi (bust only), Megami, Chatur, Chun-li Summer, Conduit, Melanie Hazelton, Qhala (height/bust only). Weight already measured (full run): Adri, Jessy, Kiriko, Lae'zel female, Astra, GoldenThumbs, Studio female, Build-A-Bod, Ann, Scarlett withheld (scale), Madelyn, Lae'zel FUTA owed, and all fast-mode characters (Qhala, Conduit, Melanie, Chun-li, Wolf werewolf, Menajerii, Pond, Ryusan, Tobi, Megami, Chatur) — volume batch running to fill those weights.

Not measurable in full (no numbers guessed, reasons in each bio):
- Daldri — body stored lying flat (head-to-toe along local Y, 2.93 m in that axis, not Z-up). Next step: rotate a working copy to Z-up and re-measure.
- Kasumi — file stores the mesh at 0.314 m as imported, scale factor missing. Next step: find the file's scale factor and re-measure.
- Yeahgal and Yeahboy — phone GLBs store the mesh at 0.049 m as imported, scale factor missing. Next step: re-measure from the original files at correct scale.
- Wolf women's — phone GLB has no body mesh at all. Next step: proper fresh Rigify fit owed (werewolf-rig reuse was rejected, phone copy is skinless/partial).
- Rahkasa — phone GLB has no body mesh to measure. Next step: clean body mesh owed.
- Scarlett — height 2.40 m and bust 1.51 m in the file, outside the sanity ranges (file scale/pose not standing). Waist 36.9 in and hip 47.2 in are published; height, bust, and weight are withheld until scale/pose is fixed.
- Conduit and Melanie Hazelton — first runs OOM-killed under sibling load, then succeeded in a quieter window (Conduit 276 s, Melanie 347 s). Their weights are in the volume batch.
- GoldenThumbs — base mesh has no head, so height is feet to neck and volume/weight are underestimates. A headed version is owed for a true height.
- Kiriko original bust — arm-span slice merged with torso in this A-pose file, so bust is withheld, not published as an arm-span number.
- Qhala waist/hip — waist slice 1.02 m and hip slice 3.76 m failed the sanity ranges (tail/claw geometry in the hip band), so they are withheld. Bust 28.3 in and height 5 ft 10.8 in are published.

## Status at 2026-11-03 ~15:15 CST (volume batch complete except Conduit)

Volume batch finished (VOL_DONE). Weights now measured for: Qhala about 270 lb (0.124 m3), Melanie Hazelton about 379 lb (0.174 m3, clothing-inclusive upper estimate), Chun-li Summer about 82 lb (0.038 m3), Wolf werewolf about 198 lb (0.091 m3), Menajerii about 151 lb (0.069 m3, harness/suit-inclusive), Pond about 261 lb (0.120 m3), Ryusan about 203 lb (0.094 m3), Tobi about 373 lb (0.172 m3 — very high, wide hip geometry inflates the volume; flagged as an upper estimate in its bio), Megami about 175 lb (0.081 m3), Chatur about 175 lb (0.081 m3), Lae'zel FUTA about 438 lb (0.202 m3 — tall 6 ft 7 in thick mesh, height includes high footwear, so an upper estimate). All weights use the same method: mesh slice volume times 985 kg/m3 central density, 950-1050 range, plus about plus/minus 20 percent for the mesh method itself. None is a scale reading.

Still owed after this batch:
- Conduit weight — volume run failed silently (no VOLUME_DONE line, likely OOM on the 606 MB blend). Retry in a quiet memory window, one Blender process at a time.
- Daldri — rotate a working copy to Z-up and re-measure (lying-flat storage, see above).
- Kasumi, Yeahgal, Yeahboy — scale factors missing, re-measure at correct scale.
- Wolf women's, Rahkasa — clean body meshes owed.
- Scarlett — scale/pose fix owed before height, bust, and weight can publish.
- Qhala waist/hip, Kiriko original bust — manual landmark / arm-separation re-measure owed.
- GoldenThumbs — headed version owed for a true height.
- Lae'zel FUTA bust/waist/neck/thigh — re-measure with world-space bone landmarks (armature rotated, local bone Z values land near the feet).

29 bios staged (27 measured results + 2 placeholders: Wolf women's, Rahkasa). Staged only, NOT pushed. Parent pushes from a re-verified HEAD, text/docs only, no model binaries. For Scarlett/Madelyn, merge the staged file as a new `measurements` field into the existing profile, do not overwrite rig/skin/jiggle/animation fields.

## Status at 2026-11-03 ~15:40 CST (Conduit weight + Daldri rotation done)

- Conduit weight now measured: about 231 lb (104.9 kg, 0.106 m3), suit/harness-inclusive upper estimate. The first volume runs failed silently because the original volume script stored every triangle with full point tuples and group strings and ran out of memory on the 606 MB blend; a memory-light version (vertex list + arm/leg flags only, `measure_vol2.py`) finished in about 105 seconds. A body-only run on 'Conduit Mesh' alone gave 0.0034 m3 (about 7 lb), which is plainly wrong for a full body — that mesh is only part of the figure, so it was NOT published; the full-mesh 0.106 m3 number is the one in the bio.
- Daldri rotation done: working copy at `model-measurements-work/daldri-zup-work/Daldri_Zup.blend` (original untouched), parents cleared, rotated 90 degrees about X, head verified at top (Z 2.80 m). Re-measured with world-space bone landmarks: height still 2.93 m as stored, bust 2.14 m, waist 2.31 m (waist larger than bust, arms merged in the A-pose slices), hip not found, neck 0.63 m, thigh 1.00 m — all outside the sanity ranges, so nothing is published for Daldri. Next step is a verified scale factor from the creator's page or file notes, NOT an invented one.
- Volume batch complete for every other fast-mode character (see ~15:15 status). Remaining owed items are unchanged except Conduit (now done) and Daldri (rotation done, scale still owed): Kasumi, Yeahgal, Yeahboy scale factors; Wolf women's, Rahkasa clean meshes; Scarlett scale/pose; Qhala waist/hip; Kiriko original bust; GoldenThumbs headed version; Lae'zel FUTA bust/waist/neck/thigh with world-space landmarks (the FUTA re-measure is the same fix as Daldri's, still to run).

## Status at 2026-11-03 ~15:50 CST (FUTA world-space landmarks done)

- Lae'zel FUTA bust/waist fixed with world-space bone landmarks (`measure10w.py`, armature matrix times bone translation — the old local-bone Z values landed near the feet because the armature is rotated). New numbers: bust 37.8 in, waist 27.7 in, hip 50.6 in, bust-waist 1.36, waist-hip 0.55, shoulder width 21.3 in, hip-to-ankle 39.6 in, weight 438 lb (volume restored after the re-run overwrote it with the fast-mode zero: 0.2016 m3, 198.5 kg). Neck (0.58 m slice, merged with jaw/hair) and thigh still not measurable, with reasons in the bio. Height still includes the high footwear mesh, so barefoot height would be a little less.
- Remaining owed, unchanged: Kasumi, Yeahgal, Yeahboy scale factors; Wolf women's, Rahkasa clean meshes; Scarlett scale/pose; Qhala waist/hip; Kiriko original bust (arm separation); GoldenThumbs headed version; Daldri verified scale factor.
