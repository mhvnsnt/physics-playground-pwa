# BROWSER-QUEUE — SOURCE-BACKFILL AUDIT (lane S2)

Items this audit could NOT verify without the live browser (login / JS / download-button /
TeraBox access). For the parent to run through a browser lane. Do NOT claim any of these
as down/failed from a fetch error alone.

## 1. SmutBase re-pulls (Anubis bot-wall blocks plain HTTP since 2026-11-02)
For each: open the SmutBase project page signed in, confirm the file + licence + size/sha,
download via the mirror-download pattern. Verification anchors are the recorded sizes/shas
where given; otherwise match the served GLB's rig/morph counts.

- [ ] **Adri** — target `Adrii_v5.2.blend`, 355,696,902 B, 557 shape keys, 727-bone rig.
  Project URL NOT recorded — identify the page first. Licence: unrecorded, record from page.
  ONLY if the Tier-1 tar listing (WH models-ship / top50-work) comes back empty.
- [ ] **Kiriko** — target `Kiriko Blacked.blend`, 28,463,254 B + `textures/` (79 files, 169 MB).
  Author: SultryRenders (original). Project URL NOT recorded — identify first. Licence: unrecorded.
  ONLY if Tier-1 tar listing comes back empty.
- [ ] **Menajerii (Vixen)** — target Vixen Commission .blend (staged size 985 MB).
  Original rar anchor: `Vixen_Commission.rar`, 412 MB,
  sha256 `e6d2754b09f6de050e8a586d6fca3c4ed49f57fcdc4c1f36abfdc41c2be5e5a7`.
  Project URL NOT recorded — identify first.
- [ ] **Megami (Parvati)** — S1 IN-FLIGHT, do not duplicate. For S1's reference only:
  original rar anchor `ParvatiCommission.rar`, 326 MB,
  sha256 `2601d9356f5e530cd0abb0956db99fc47e2b70bba4bec58908ce64fc8dc68ff7`.
- [ ] **Lae'zel** — identify project page (author MuscleWomanEnjoyer). Check whether the
  437.31 MB `Laezel_FUTA.zip` ("HELD, not wired" per 2026-11-03 audit) is the source package.
- [ ] **Jessy 2.0 / Spooki / Yeah!-Chan (gal)** — identify project pages; no URLs recorded.
- [ ] **Phone-file models** (Daldri, Astra, Rahkasa, Conduit, Melanie, Kasumi, Chun-li Summer,
  GoldenThumbs, Studio Female, Build-A-Bod, Wolf womens, Wolf werewolf, Yeah boy) — LAST
  priority; identify pages only after Adri/Kiriko/Vixen are closed.

## 2. TeraBox checks (API down; browser only)
- [ ] **Scarlett full DAZ master** `Scarlett_tqZQxX.blend`, 515 MB — confirm it is still on
  TeraBox and downloadable (download was blocked 2026-10-21). Completeness item, not a blocker:
  stored conversions already cover all 8 parts.
- [ ] **Sweep for staged workdirs** — check whether any of the cleared local dirs
  (real-model-demo-v2, bare-base-work, fix2/smutbase-source, _top50-work, madelyn-work)
  were mirrored to TeraBox (no record found either way).

## 3. Batch-3 SmutBase project pages (URLs already recorded — no lookup needed)
If a release asset ever dies, re-pull from these (in
`~/workspace/model-intake/batch3-models-manifest.json`):
- Reptilian/Alien woman: https://smutba.se/project/26990944-efe3-4cc9-b14f-cbbb6ddec0cb/
- Juniper Actias: https://smutba.se/project/ec1e6a29-29ad-4320-8a71-59d4ead6bff0/
- Matara Kan: https://smutba.se/project/00b07d43-ab78-4b64-bfa2-c95bf854be02/
- Grussy: https://smutba.se/project/30afe1f3-dacb-4923-9ded-5cd352c32641/
- Desert Gobbo: https://smutba.se/project/1303358b-3070-4643-a1f5-e79436b83566/
- Lizzy: https://smutba.se/project/a1c796e5-19e3-41dc-b6bd-280e968a0050/
- Hara: https://smutba.se/project/bc72dec4-49c2-4c1a-b448-8c639955dd18/
- Vielra: https://smutba.se/project/b7130ed0-7d87-495e-ae92-908991e38857/
- Mae Okyra: https://smutba.se/project/ca37a00b-44d6-44be-88ab-8af17bcc0ae4/
- Da'ree: https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/
