#!/usr/bin/env python3
"""Build url-audit.md and all-urls-todo.md from all-urls-todo.json (single source of truth)."""
import json, os
OUT = os.path.expanduser("~/workspace/hold-none-work/url-audit")
todo = json.load(open(os.path.join(OUT, "all-urls-todo.json")))
R = todo["entries"]
C = todo["counts"]

def table(rows):
    out = ["| # | Name | Batch | URL | Creator / licence | Size | Status | On-disk / repo |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        def esc(s):
            return str(s).replace("|", "\\|").replace("\n", " ")
        out.append(f"| {r['id']} | {esc(r['name'])} | {esc(r['batch'])} | {esc(r['url'])} | {esc(r['creator'])} / {esc(r['licence'])} | {esc(r['size'])} | {esc(r['status'])} | {esc(r['on_disk_path'] or '-')} ; {esc(r['repo_path'] or '-')} |")
    return "\n".join(out)

by_status = {}
for r in R:
    by_status.setdefault(r["status"], []).append(r)

header = """# Physique Lab — all URLs to-do list (persistent queue)

Private, consensual adult NSFW M-rated sandbox, adults only.
Nothing in this file is a model file. Model files stay on the user's own
machine, private, never in the repo.

**This is the list to return to.** Every future run updates the status in
this file (and in `all-urls-todo.json` and `url-audit.csv`) in place.
Never recreate it from scratch. When a download lands, record the exact
on-disk bytes and path. When a menu/profile lands, record the repo path
and the HEAD it was verified at. When a URL is recovered, replace
`URL NOT RECOVERED` with the verbatim URL and note which batch it came from.

## Counts (these add up)

- **Total tracked entries: 200**
- Downloaded, on disk in some form: **28** (10 repo-metadata-landed + 11 wired-device-only + 4 downloaded-not-wired + 1 downloaded-not-menu + 2 partial)
- Not yet downloaded: **172** (13 failed + 159 not started)
- URLs recovered verbatim: **49** — URL NOT RECOVERED: **151** (never guessed)
- Repo-metadata-landed (text in `content/models.json` at HEAD): **10**
- GLBs repo-landed: **0** — every phone GLB is device-only (see GLB rule below)
- Whole-batch slots with no name or URL yet (NOT counted in the 200): Batch I 11 + Batch L 60 + Batch M 6 = **77**

## Status words (exact meanings)

- `landed_repo_metadata` — a text entry is in `content/models.json` at repo
  HEAD 32c2f3057b7972e1757c5aba3e39e3b5df9050a3 (device-only or local).
  For device-only entries the phone GLB itself is NOT in the repo.
- `wired_device_only` — a phone GLB exists in the workspace, but no repo
  menu/profile has been pushed for it yet.
- `downloaded_not_wired` — the source file is on disk, no usable phone GLB
  or menu entry yet.
- `downloaded_not_menu` — on disk but deliberately NOT a menu character
  (Yeah!-Chan boy file: male file, keep-existing-males rule).
- `partial` — only textures/extras are on disk; the main file is missing.
- `failed` — a download was tried and failed, or its outcome is unknown
  after a failed/terminal job.
- `not_started` — never attempted, or reported NOT LANDED by its job.

## GLB rule (why 0 GLBs are repo-landed)

Binary GLBs cannot go through the repo's UTF-8 snapshot push at all, even
under 16 MiB. So no phone GLB in this list is repo-landed. Repo-landed
here means metadata/menu/profile (text). Every phone GLB stays device-only
and loads through the app's Load-from-device (IndexedDB) flow until Jay
chooses a Git LFS, release-asset, or direct private upload route AND that
upload is verified back. That route is NOT verified yet, so it is not claimed.

The only repo GLB files are the 8 already-in-repo models in `examples/`
(Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur) — they
are not batch URLs and are listed in the appendix, not in the 200.

## Download rules (never broken)

- One file at a time. Never in parallel with another SmutBase download.
- Smallest first inside each batch, except where a set order is stated.
- Set orders that beat size order: Amazon -> Dame Aylin normal -> She-Hulk
  (Digital Hell); Batch 3 Videl -> Da'ree -> rest; 16-file job Nico first.
- Batch M v1.01: do NOT proceed past its 18+ dialog without Jay confirming
  it in person.
- Kyoko: needs a fresh permitted attempt (live listing, not the old listing).
- Amethyst: blocked until Jay answers retry-or-pause. Do not decide for him.
- Vo / Replacement 4: needs Jay's word for a fresh single-file attempt.
- Sketchfab 5: blocked until Sketchfab sign-in actually works.
- Areola batch: the old job failed in under a minute on the browser side;
  use a fresh single-file browser task, never the same way automatically.
- 16-file list is believed, not verified: confirm it against the original
  job list before retrying.
- Do NOT download twice: Charmcaster (C/D), Colette (A/G), Dara-San
  (G/Replacement 4), Bulma (A/Bulma retry), K3RF main vs extras, Mei (D/16-file),
  Sugar (E/G — confirm first), PeaBlaze (B/C — confirm first), Kiriko
  original vs Kiriko Blacked vs Ultimate Kiriko curvy (three different files).

## Next steps, in order

"""
body = header
for i, s in enumerate(todo["next_step_order"], 0):
    body += f"{s}\n\n"

body += """## Wiring owed (downloaded files, in one place)

For every downloaded file the wiring step is the same, in this order:
verify the file (size + opens in Blender 5.2), measure rig/bones/polys/
animations, build a phone version (body-mesh-only + decimate + Meshopt
where needed, 50k hero tri limit), write the bone map against
`docs/ik-retarget-map.json`, write a defaults-only profile (Jay confirms
per character in a preview first), add a device-only menu entry. Then the
parent pushes the TEXT files with a verified commit and re-reads repo HEAD.
The phone GLB itself never goes through the snapshot push.

Wired-device-only now (11 — menu/profile owed, GLB device-only):
Adri, Build-A-Bod Female, Astra, Rahkasa, HTST2, Lady Annalie, Milking
machine v1.02, Milking machine v1.03, Wolf Women's version, Wolf Werewolf
version, Kiriko Blacked. Plus Scarlett and Madelyn (appendix): phone GLBs
exist and workspace profiles + menu entries are ready for the parent to push.

Downloaded, not wired (4): GoldenThumbs (needs a real Rigify fit; its
phone GLB is test-only), Blender Studio bases (pick one female mesh, then
rig), MPFB assets (no add-on code, no character yet), Wetness Shader
(tool: wire its node values into the wetness module, no character menu).

Partial (2): KM Gengar (textures only; SFM failed, blend + unitypackage
missing), K3RF (textures + Ease Menu only; main file missing).

Repo-metadata-landed (10): Lae'zel, Jessy 2.0, Yeah!-Chan gal, Spooki,
HTST, OWTBP, Speculum, Fusta, CandyShop candycorn, Cum Geometry v3.
For these, the remaining wiring is per-character profiles (defaults only
until Jay confirms in a preview), moving clips where none was measured,
and Props-lab wiring for the props.

## Whole-batch slots with no name or URL yet (77, not in the 200)

- Batch I (15 links, 13 new): 11 slots left. Fusta and Cum Geometry v3 are
  the 2 attributed items. The running job had NO RESULT at last check.
- Batch L (62 links, 60 unique): 60 slots. Title seen: 'A Bag Of Baginas:
  Animatable Vaginas'. The running job had NO RESULT at last check.
- Batch M (10 links, 7 unique): 6 slots left. Speculum is the 1 attributed
  item. The running job had NO RESULT at last check. Batch M v1.01 needs
  Jay confirming the 18+ dialog in person.
- Link batches sent 17:48-18:21: no separate itemised list was recovered
  in the manifests checked, so they are NOT counted again here. If the
  parent holds the original chat links, map them onto the URL NOT
  RECOVERED rows and the slots above, and update this file in place.

## Full list

"""
body += table(R)
body += """

## Appendix: already in the repo (not batch URLs, not in the 200)

- Scarlett — `content/models.json` (local, `examples/scarlett/Scarlett.glb`); phone GLB `hold-none-work/phone-glbs/scarlett_phone.glb` (739,108 bytes, 37,985 tris, 1,111 bones, Action.001 frames 1-72, clay fallback). Workspace profile + menu entry ready for parent to push; phone test + preview confirmation owed.
- Madelyn — `content/models.json` (local, `examples/madelyn/Madelyn.glb`); phone GLB `hold-none-work/phone-glbs/madelyn_phone.glb` (947,824 bytes, 48,352 tris, 522 bones, Action.001 frames 1-72, clay fallback). Workspace profile + menu entry ready for parent to push; phone test + preview confirmation owed.
- Pond, Ryusan, Tobi, Menajerii, Megami, Chatur — `content/models.json` (local, `examples/<name>/<Name>.glb`).

## Sources checked

- Repo mhvnsnt/physics-playground-pwa HEAD 32c2f3057b7972e1757c5aba3e39e3b5df9050a3 via get_file_contents: `docs/all-downloads-retry-queue.json`, `docs/all-downloads-retry-queue.md`, `docs/batch-inventory.json`, `docs/batch-inventory.md`, `docs/all-models-manifest.md`, `content/on-disk-models.json`, `content/models.json`.
- Workspace: `taste-board.md`, `taste-profile.json`, `physique-lab-collection-manifest.md`, `nsfw-physics-animation-library.md` (recovered SmutBase URLs).
- Workspace on-disk check 2026-11-02: `browser_downloads/` (25 files), `local-models/primaries/` (3 files), `hold-none-work/phone-glbs/` (16 phone GLBs), `all-models-work/phone-glbs/` (12 phone GLBs), `real-model-demo-v2/laezel_real.glb`.
- Parent task constraints (SmutBase CDN rule, set orders, Batch M v1.01, Kyoko fresh attempt) carried forward verbatim.

## Known source-count mismatches (flagged, not hidden)

- Batch B: sources say 15 links / 14 unique, but name 17 entries. This list
  counts the 17 named entries; 2-3 may be duplicates or miscounts — confirm
  against the original Batch B links.
- Batch E: sources say 17 links / 15 unique, but name 19 file-level entries
  here (duo files, textures vs main file, and the HTST set counted per file).
  This list counts file-level entries and folds K3RF main into the K3RF
  partial row, so it does not double-count that project.
- Batch C: 20 links / 19 unique (one duplicate of Cheelai) — counted as 19.
- Batch D: 10 links / 8 new (Charmcaster + Mei duplicates) — counted as 8 new.
- Batch G: 10 links / 9 unique / 8 new (Colette + Grussy duplicates) — counted as 8 new.
- Batch J: 5 links / 4 new (one duplicate) — counted as 5 named entries;
  confirm which one is the duplicate against the original links.
- SmutBase 13 size/licence discrepancies (Kiriko, Lily, Qhala) and the
  Kyoko / Robot Policewoman / Yennefer live-vs-earlier listing differences
  are flagged on their rows and must be re-checked on the page at download.
- No URL in this file was guessed. If a URL is missing, the row says so.
"""
open(os.path.join(OUT, "all-urls-todo.md"), "w", encoding="utf-8").write(body)

audit = """# URL audit — every URL Jay sent, no hold-back

Private, consensual adult NSFW M-rated sandbox, adults only.
Nothing in this file is a model file. Model files stay on the user's own
machine, private, never in the repo.

This audit was built from the same single dataset as `all-urls-todo.json`,
`all-urls-todo.md` and `url-audit.csv` in this folder, so all four files
agree. The to-do files are the persistent queue; this file is the audit
record of how the counts were reached and what is still blocked.

## Headline counts (must add up)

| Group | Count |
|---|---|
| Total tracked entries | 200 |
| Repo-metadata-landed (`content/models.json` at HEAD, device-only or local) | 10 |
| Wired-device-only (phone GLB in workspace, repo menu/profile not yet pushed) | 11 |
| Downloaded, not wired | 4 |
| Downloaded, not a menu character (Yeah!-Chan boy file, male rule) | 1 |
| Partial (textures/extras only, main file missing) | 2 |
| **Downloaded on disk in some form** | **28** |
| Failed (tried, or outcome unknown after a failed/terminal job) | 13 |
| Not started / reported NOT LANDED | 159 |
| **Not yet downloaded** | **172** |
| URLs recovered verbatim | 49 |
| URL NOT RECOVERED (never guessed) | 151 |
| Whole-batch slots with no name or URL yet (NOT in the 200) | 77 (Batch I 11 + Batch L 60 + Batch M 6) |
| Already-in-repo models (appendix, NOT in the 200) | 8 |

Check: 10 + 11 + 4 + 1 + 2 = 28 downloaded; 28 + 13 + 159 = 200;
49 + 151 = 200.

## What was checked

- Repo mhvnsnt/physics-playground-pwa HEAD 32c2f3057b7972e1757c5aba3e39e3b5df9050a3,
  verified via `get_file_contents`: `docs/all-downloads-retry-queue.json`
  (queue 39 rows, of which rows 36-39 are pointers to the full C/D/F/K
  lists of 19 + 8 + 10 + 10 entries), `docs/all-downloads-retry-queue.md`,
  `docs/batch-inventory.json` (25 verified-on-disk files, 16-row retry
  queue), `docs/batch-inventory.md`, `docs/all-models-manifest.md`,
  `content/on-disk-models.json` (10 menu-wired, 17 held-back, 8 already
  in repo), `content/models.json` (18 entries: 8 local + 10 device-only).
- Workspace manifests that recovered real URLs: `taste-board.md`,
  `taste-profile.json`, `physique-lab-collection-manifest.md`,
  `nsfw-physics-animation-library.md` (24 URLs: 10 Batch H projects, Amazon,
  9 SmutBase-13 projects, 4 taste-board projects), plus main-chat
  transcript snapshots in `proactivity/hidden_files/` (messages
  2026-11-02 20:59-22:15 UTC, 25 more URLs: all of Batch 3, all of
  Replacement 4, all of Melanie-like 4, Helen Parr, Ultimate Kiriko
  curvy, Hilde, Build-A-Bod, and the 3 primaries source URLs). Total
  recovered: 49.
- Workspace on-disk check 2026-11-02: `browser_downloads/` 25 files
  (sess-3768164200: 5, sess-3981013177: 1, sess-1454347494: 19),
  `local-models/primaries/` 3 files, `hold-none-work/phone-glbs/` 16
  phone GLBs, `all-models-work/phone-glbs/` 12 phone GLBs,
  `real-model-demo-v2/laezel_real.glb` present (4.6 MB).
- No live browser was operated by this audit (generic subagents cannot).
  No download is claimed that was not verified on disk. No file was
  pushed to GitHub by this audit; the four files in this folder are for
  the parent to push with a verified commit and verify back from repo HEAD.

## GLBs: repo-landed vs device-only (exact)

- Repo-landed GLBs from this audit: **0**. Binary GLBs cannot go through
  the repo's UTF-8 snapshot push at all, even under 16 MiB, so no phone
  GLB here is repo-landed, whatever its size.
- Device-only phone GLBs in the workspace now: the 10 repo-menu entries'
  GLBs (in `all-models-work/phone-glbs/` and `real-model-demo-v2/`), plus
  the 11 wired-device-only models' phone GLBs in
  `hold-none-work/phone-glbs/` (adri, ann, astra, buildabod, htst2,
  kiriko, milking_v102, milking_v103, rahkasa, wolf_werewolf — which
  has two files, phone + static — and wolf_womens; plus scarlett/madelyn
  for the appendix models), plus the test-only goldenthumbs phone GLB
  and the unconfirmed studio_female_realistic phone GLB (neither counted
  as wired).
- Route still needed: Git LFS, a release asset, or a direct private
  upload, chosen by Jay and verified back. Until then, every phone GLB
  loads only through the app's Load-from-device (IndexedDB) flow.
- The 8 already-in-repo GLBs in `examples/` are repo files from earlier
  work, not batch URLs, and are not counted as batch landings.

## Wiring owed, by file (downloaded but not yet fully wired)

- Menu/profile owed (phone GLB exists, repo text not yet pushed): Adri,
  Build-A-Bod Female, Astra, Rahkasa, HTST2, Lady Annalie, Milking v1.02,
  Milking v1.03, Wolf Women's, Wolf Werewolf, Kiriko Blacked — plus
  Scarlett/Madelyn (workspace profiles + menu entries already written,
  parent to push).
- Repair-then-verify first: Lady Annalie and Milking v1.02 (Blender 5.2
  shape-key errors reported; repaired blends exist in
  `hold-none-work/held-back/` — verify the repair, do not assume it).
- Rig-then-build: GoldenThumbs (test-only phone GLB is not usable),
  Blender Studio bases (pick one female mesh, then rig; verify the
  studio_female_realistic phone GLB before counting it), MPFB (add-on
  itself not local, no character yet).
- Props-lab wiring owed: HTST, OWTBP, Speculum, Fusta, candycorn,
  Cum Geometry v3 (menu metadata landed, lab wiring not done).
- Profiles for every landed/wired entry are defaults only until Jay
  confirms per character in a preview. Moving clips: only Lae'zel has a
  real embedded clip (frames 1-501, demo excerpt 1-150); Scarlett/Madelyn
  have a real retargeted 72-frame clip in the workspace; everything else
  measured so far is 0-frame actions or a 12-frame action only.
- Phone test on a real phone: NOT done for any new entry. Live-browser
  registration of menu entries: NOT verified by this audit.

## Not-yet order (summary; full order is in all-urls-todo.md)

0. Confirm the running jobs (Bulma retry, Batch I, Batch L, Batch M,
   TeraBox Wolf) before starting anything new; never run a parallel
   SmutBase download.
1. Batch H txt file (404 B, recovered URL), alone, then Batch H in order.
2. Amazon group in order (Amazon recovered URL; Aylin normal, then
   She-Hulk Digital Hell, both URL recovery first).
3. SmutBase 13 with recovered URLs, smallest first (Torin first;
   Qhala/Lily/Kiriko only after their discrepancies are re-checked).
4. Taste board with recovered URLs, rank order.
5. URL recovery from Jay's original sent links, then one-at-a-time
   downloads, smallest first per batch, with Videl -> Da'ree, Nico first,
   and the Batch M v1.01 / Kyoko / Amethyst / Vo / Sketchfab blockers
   honoured exactly as written on their rows.
6. Wiring (Step 7 in the to-do file) for every downloaded file.

## Blockers that stop a download (not sizes)

- URL NOT RECOVERED: 151 rows. The URL must come from Jay's original
  sent links. Guessing a SmutBase project UUID would download the wrong
  project, so it is never done.
- Jay's word needed: Amethyst (retry or pause), Vo (fresh attempt),
  Batch M v1.01 (18+ dialog in person).
- Fresh attempt needed (not the old way): Kyoko, Areola batch.
- Sign-in needed: Sketchfab 5.
- Running jobs: Bulma retry, Batch I, Batch L, Batch M, TeraBox Wolf.
- No URL was held back because it is large or heavy. The largest items
  (Ahsoka Tano 1.31 GB, Lily 1.12-1.58 GB, original Kiriko up to 1.45 GB,
  Qhala rar 1.32 GB, Jessica Rabbit 1.26 GB, Yoruichi 1.18 GB) are all
  listed with their sizes and their exact blockers; size only affects
  their position (last in their batch), never whether they are listed.

## Post-audit transcript check (correction to the first version of this audit)

After the first version was written, a full-workspace URL sweep found
~143 additional SmutBase URL strings, almost all of them only in the
`proactivity/hidden_files/` conversation transcripts. Those transcripts
are assistant search-result lists as well as user messages, so their URLs
were NOT bulk-promoted into this audit. Only URLs that name-match a row
already in this audit were promoted (the 25 above, taking recovered URLs
from 24 to 49 and URL NOT RECOVERED rows from 176 to 151; row count and
download statuses are unchanged). The rest were NOT added as rows,
because no batch membership or Jay approval is recorded for them in the
checked manifests — the parent must confirm before adding any of them.

Two transcript items are named here so they are not lost, without being
added as rows: the 'extra 5' companions of Melanie Hazelton — Tanya
(Mortal Kombat 1, Plague99, CC BY-NC-ND 4.0, 355.22 MB), Quodretika
Deangela McNeely (HentaicoreR18, CC BY-NC-ND 4.0, 198.32 MB), Nahralab
(SegsUltimate, CC BY-SA 4.0, 15.11 MB) and Rio Morales [Spiderverse]
(CottonChad, Beerware, 322.3 MB). They were presented to Jay with the
question whether to add them, and no approval for them is recorded in
the manifests checked. If Jay did approve them, add them as 4 new rows
and update the counts in place; do not silently renumber the existing 200.

## Source-count mismatches (flagged, not hidden)

See the same section in `all-urls-todo.md`: Batch B 15 links vs 17 named
entries, Batch E 17 links vs 19 file-level entries, Batch C/D/G/J
duplicate notes, SmutBase-13 discrepancies, and live-vs-earlier listing
differences for Kyoko, Robot Policewoman and Yennefer. Where sources
disagreed, this audit kept the named entries, flagged the disagreement
on the row, and did not invent a reconciling number.

## Full list

"""
audit += table(R)
audit += """

## Appendix: already in the repo (not batch URLs, not in the 200)

Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur — see
`all-urls-todo.md` appendix for their repo paths and phone GLBs.
"""
open(os.path.join(OUT, "url-audit.md"), "w", encoding="utf-8").write(audit)
print("WROTE md files, rows:", len(R))
