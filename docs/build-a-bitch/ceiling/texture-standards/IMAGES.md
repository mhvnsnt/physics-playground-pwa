# Texture Standards Survey — Reference Images Manifest

**Date:** 2026-11-20 (survey) / 2026-11-21 (round 8 lane A pull attempt)
**Status:** 2 of 16 images downloaded to this pack. The other 14 could NOT be pulled from this VM — see "Round 8 lane A — pull attempt log (2026-11-21)" below for the full route record. Every missing image is listed in the "Browser pull list" at the bottom with its verbatim source URL, licence, and what it proves, so it can be pulled from a browser session. No image was invented, hand-drawn, or substituted.

## Downloaded (in `images/`)

| File | Size | SHA-256 | Source | Licence | What it proves |
|---|---|---|---|---|---|
| `08-visible-human-chest.png` | 3,491,044 B | `0d4f2a378083ab7fcb3325db0b8be84f599b4c0c3f964da6d67fa44746e30e03` | Visible Human Project, via GitHub mirror `kohnech/visible-human-project` (`avf1432a.png`) — transverse chest section, real specimen, Kodak scale bar. Original: U.S. National Library of Medicine. | Public domain (NLM acknowledgement required) | Real human tissue in cross-section: muscle, fat, bone, lungs, heart — layered, veined, uneven colour. The ground truth for "tissue reads as tissue". |
| `15-grays-colon-rectum.jpg` | 49,377 B | `0ab5e420c19ed3484bb996f19e3e822aca73e1930d66838e0ee999d1c2750912` | Gray's Anatomy (1918), plate 537 — arteries of the large intestine, colon and rectum in situ. Pulled copy (400×300 tile) from GitHub `awatson1978/images-grays-anatomy` (`grays.anatomy.tiles/arteriesOfTheColon.jpg`, MIT package of public-domain plates). Canonical URL: `https://gastroscholar.com/images/cited/ima-branches-gray537-1918.png` | Public domain (1918) | The vascular anatomy of the tract direction: inferior mesenteric artery → sigmoid arteries → superior rectal artery → rectum. Directly relevant to the rectum → sigmoid colon extension. |

Verified on main 2026-11-21 by round 8 lane A: both files present in `images/` with matching sizes (`08-visible-human-chest.png` blob `443a61c3…`, `15-grays-colon-rectum.jpg` blob `3fa6accc…`).

## Round 8 lane A — pull attempt log (2026-11-21 ~10:40–11:00 EST)

Goal: pull the remaining 14 images so the owner can SEE every reference. Every code route from this VM was exhausted:

1. **Direct curl, verbatim URLs** — all 14 FAILED, 2 attempts each, 30 s timeout, `http=000` (connection timeout, 0 bytes). Hosts: cloudfront.net, cdn.shopify.com, 3dvf.com, gamespot.com, gamerantimages.com, 3dscanstore.com, ucf.edu, elephorm.com, cdna.artstation.com, gamespecifications.com, blenderartists.org, allthingsgym.com, renderpeople.com, s1.imagehub.cc. A probe of all egress at the same time also returned `000` for archive.org, web.archive.org, raw.githubusercontent.com, upload.wikimedia.org, commons.wikimedia.org, en.wikipedia.org and api.github.com — direct egress from this VM is dead; the ONLY working route is the `gh` binary (GitHub API).
2. **Wayback Machine (CDX API)** — all 14 queries timed out (25 s, 0 bytes): `web.archive.org` is unreachable via curl from this VM, so no archived copy could be fetched. (Known-good proxy map from round 6 listed archive.org-main as working; it does not respond now — the map is stale for this host.)
3. **GitHub code search via `gh api`** — all 14 distinctive filenames/paths searched (`search/code`); every query returned ONLY this manifest itself (`mhvnsnt/physics-playground-pwa :: docs/build-a-bitch/ceiling/texture-standards/IMAGES.md`, total_count 1). The one partial exception: `texturingxyz` matches repos that merely mention TexturingXYZ (e.g. `jorge-miranda-cherem/myCode :: skintexturexyz.nk`) — none hosts the `macro.jpg` image file. Conclusion: **no GitHub-hosted copy of any of the 14 image files exists** (verified, not assumed).
4. **Blocked hosts (not retried, per the round-6 proxy map):** `lhcftp.nlm.nih.gov`, `dn*.archive.org`, `3d.nih.gov`, `digitalrealitylab.com`, `archive-ouverte.unige.ch`.

**Result: 0 of 14 pulled by code. All 14 are BROWSER-NEEDED** — they are public CDN images (no sign-in required); the live browser's egress differs from this VM's curl egress and can download them. See the Browser pull list below.

## Not downloadable from this VM — re-pull from a browser session (verbatim source URLs)

| File (intended) | Source URL (verbatim, from image search) | Page / author | Licence | What it proves |
|---|---|---|---|---|
| `01-substance-painter-skin.png` | `https://d3stdg5so273ei.cloudfront.net/thomasantipoff/2023-06-01/326224/3840xAUTO/substance2Capture-thomasantipoff.PNG` | The Rookies entry by Thomas Antipoff | © the artist — reference only | Substance Painter viewport: aged male bust, layer stack visible incl. `veines_mains`, `veines_visage`, `blackhead`, `Freckles`, `sunbrownspots` — how skin layers stack in the industry-standard tool. |
| `02-texturingxyz-macro.jpg` | `https://cdn.shopify.com/s/files/1/0962/2878/files/macro.jpg?10936625175339392629` | texturing.xyz making-of (Milen Piskuliyski elf character) | © TexturingXYZ — reference only | Macro skin: pores, vellus hair, freckle, mole, SSS — what 16K scanned micro-detail looks like. |
| `03-metahuman-creator.png` | `https://3dvf.com/wp-content/uploads/2021/02/MetaHuman_Unreal_Engine_06-1024x576.png` | 3dvf.com, MetaHuman Creator | © Epic Games — reference only | MetaHuman Creator UI + photorealistic female head (pores, freckles) — the real-time skin reference. |
| `04-tlou2-ellie.jpg` | `https://www.gamespot.com/wp-content/uploads/original/1585/15855271/3584903-tlou2-ellie.jpg` | GameSpot, TLOU2 coverage | © Naughty Dog / Sony — reference only | Ellie close-up: freckles, scratch, dirt, cold light — dynamic skin response (bruising/reddening) is the bar. |
| `05-aloy-horizon.jpg` | `https://static0.gamerantimages.com/wordpress/wp-content/uploads/2022/03/aloy-face-close-up-horizon-forbidden-west.jpg` | GameRant, Horizon Forbidden West | © Guerrilla / Sony — reference only | Aloy face close-up: freckles, peach fuzz, windburn, asymmetry embraced — imperfection as realism. |
| `06-scanstore-split.jpg` | `https://www.3dscanstore.com/image/cache/data/Colour%20Male%2001/thumb-4-800x800h.jpg` | 3D Scan Store | © Ten24 / 3D Scan Store — reference only | Raw scan mesh vs textured model, same pose — what a 120-camera scan delivers. |
| `07-anatomage-table.jpg` | `https://healthprofessions.ucf.edu/wp-content/uploads/sites/2/2015/09/AnatomageTable.jpg` | UCF Health Professions (DPT acquires Anatomage Table) | © UCF / Anatomage — reference only | Anatomage Table showing full-body segmented anatomy — real-human data reconstructed, not illustrated. |
| `09-mari-5-hero.jpg` | `https://www.elephorm.com/sites/default/files/articles/Mari-5.0-Hero-Asset-with-Logo-1920x1080_.jpg` | Elephorm, Mari 5.0 article | © Foundry — reference only | Mari 5.0 hero asset (dinosaur head, open mouth, tongue) — film-standard paint, incl. a cavity rendered in the tool. |
| `10-zbrush-polypaint.jpg` | `https://cdna.artstation.com/p/assets/images/images/075/494/454/4k/brx-myers-zbrush-polypaint.jpg?1714690293` | ArtStation, Brad Myers ("Finn" making-of) | © the artist — reference only | Polypaint vs flat material side-by-side — colour that follows the sculpt. |
| `11-cyberpunk-v.png` | `https://www.gamespecifications.com/wp-content/uploads/2020/11/Cyberpunk-V-character-appearance.png` | GameSpecifications, Cyberpunk 2077 | © CD Projekt Red — reference only | V close-up: pores, stubble, cybernetic lines — face detail density per cm². |
| `12-mouth-interior.jpg` | `https://blenderartists.org/uploads/default/original/4X/b/5/2/b52644f955aadec5f2be9523401ca2b70a6fe577.jpeg` | Blender Artists, mouth with teeth/gums/tongue | © the artist — reference only | Fully modelled mouth: teeth, stippled gums, tongue, inner cheeks, wet specular — the modelled-cavity method done right. |
| `13-zygote-body.jpg` | `https://allthingsgym.com/wp-content/uploads/2012/03/Zygote-Body-Google-Body-Browser-Anatomy-3d-atlas.jpg` | All Things Gym (Zygote Body screenshot) | © Zygote Media Group — reference only | Zygote Body browser, male + female muscular system — layered anatomy in a browser, free tier. |
| `14-renderpeople-jade.jpg` | `https://renderpeople.com/wp-content/uploads/rp_images/product/rigged/rp_jade_rigged_007_A.jpg` | Renderpeople ("Jade" rigged) | © Renderpeople — reference only | Rigged scanned person, T-pose — 250-camera photogrammetry, 8K textures. |
| `16-vam-render.jpeg` | `https://s1.imagehub.cc/images/2024/04/10/3b881beaca7d2e42132f7aece3385035.jpeg` | imagehub.cc (VAM-style render, Ganyu) | © the artist — reference only | VAM-style character render, clothed and neutral — the adult sandbox's look, without explicit content. |

## Browser pull list — the 14 still missing (for the parent's browser session)

Download each URL below to `images/` under its intended filename. All are public, no sign-in needed. After they land, update this manifest: move the row to "Downloaded" with size + SHA-256.

1. `01-substance-painter-skin.png` — `https://d3stdg5so273ei.cloudfront.net/thomasantipoff/2023-06-01/326224/3840xAUTO/substance2Capture-thomasantipoff.PNG`
2. `02-texturingxyz-macro.jpg` — `https://cdn.shopify.com/s/files/1/0962/2878/files/macro.jpg?10936625175339392629`
3. `03-metahuman-creator.png` — `https://3dvf.com/wp-content/uploads/2021/02/MetaHuman_Unreal_Engine_06-1024x576.png`
4. `04-tlou2-ellie.jpg` — `https://www.gamespot.com/wp-content/uploads/original/1585/15855271/3584903-tlou2-ellie.jpg`
5. `05-aloy-horizon.jpg` — `https://static0.gamerantimages.com/wordpress/wp-content/uploads/2022/03/aloy-face-close-up-horizon-forbidden-west.jpg`
6. `06-scanstore-split.jpg` — `https://www.3dscanstore.com/image/cache/data/Colour%20Male%2001/thumb-4-800x800h.jpg`
7. `07-anatomage-table.jpg` — `https://healthprofessions.ucf.edu/wp-content/uploads/sites/2/2015/09/AnatomageTable.jpg`
8. `09-mari-5-hero.jpg` — `https://www.elephorm.com/sites/default/files/articles/Mari-5.0-Hero-Asset-with-Logo-1920x1080_.jpg`
9. `10-zbrush-polypaint.jpg` — `https://cdna.artstation.com/p/assets/images/images/075/494/454/4k/brx-myers-zbrush-polypaint.jpg?1714690293`
10. `11-cyberpunk-v.png` — `https://www.gamespecifications.com/wp-content/uploads/2020/11/Cyberpunk-V-character-appearance.png`
11. `12-mouth-interior.jpg` — `https://blenderartists.org/uploads/default/original/4X/b/5/2/b52644f955aadec5f2be9523401ca2b70a6fe577.jpeg`
12. `13-zygote-body.jpg` — `https://allthingsgym.com/wp-content/uploads/2012/03/Zygote-Body-Google-Body-Browser-Anatomy-3d-atlas.jpg`
13. `14-renderpeople-jade.jpg` — `https://renderpeople.com/wp-content/uploads/rp_images/product/rigged/rp_jade_rigged_007_A.jpg`
14. `16-vam-render.jpeg` — `https://s1.imagehub.cc/images/2024/04/10/3b881beaca7d2e42132f7aece3385035.jpeg`

**Licence note (unchanged):** the Ten24 SP-6M dataset (82,390 scans) cannot be used for sexually explicit content and Ten24 does not work with adult-content companies — EXCLUDED for our game on its own terms. All images in this pack are reference-only unless their licence row says public domain.

## Download failure record (honest)
- 2026-11-20 ~17:24 UTC: batch download script (16 files, curl, 3 attempts each, 30 s timeout) — all 16 failed; runtime restart interrupted the run with no confirmed result; verified after recovery: only a 0-byte placeholder remained.
- 2026-11-20 ~17:3x UTC: diagnostic curls to github.com raw, gamespot.com, cloudfront.net — all HTTP 000, exit 28 (20 s timeout). Same for upload.wikimedia.org / commons.wikimedia.org (15 s timeout).
- Working route: GitHub API via `gh` (`gh api ... -H "Accept: application/vnd.github.raw"` + shell redirect). Used for the 2 downloaded images. The Contents API does NOT inline base64 for files >1 MB (returns `"encoding": "none"`), so the raw-accept header is required.
- A second GitHub route was found for Gray's plates (`awatson1978/images-grays-anatomy`, MIT package) — tiles version 400×300 used; the 160×120 thumbnail was rejected as too small.
- 2026-11-21 ~10:40–11:00 EST (round 8 lane A): all 14 remaining verbatim URLs failed direct curl (2 attempts each, http 000); Wayback CDX timed out on all 14; GitHub code search over all 14 distinctive filenames returned only this manifest — no GitHub-hosted copy of any image file exists. Full log in "Round 8 lane A — pull attempt log" above.
