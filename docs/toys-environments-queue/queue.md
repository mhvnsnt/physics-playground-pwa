# LANE 8 — SmutBase toys + environments to 100%: ordered queue + wiring spec

Date: 2026-11-03. Order: Jay, 2026-11-03 ~11:36, toys and environments to 100%.
Scope: PREPARATION ONLY. This lane downloaded nothing, bought nothing, pushed
nothing to any repo, and guessed no URL. Files below are staged docs only.
For Jay's Physique Lab private project. Model/prop/environment files are
local/device-only and NEVER go into a public repo.

## HEADER — PARENT LIVE-BROWSER RULE (read first, not buried)

This rule governs EVERY item in this queue, toys and environments alike:

1. **Search/download ONE file at a time. SmutBase is NEVER parallel.** One
   live-browser task, one file, finish it (verify size + file type on disk)
   before starting the next. No batch downloads, no parallel browser tasks.
2. **EXACT-NAME match only.** The parent searches by the item's exact name
   as written verbatim in the tables below, and downloads only a project
   whose page name matches that exact name.
3. **If a name search returns MULTIPLE candidates, the parent must REPORT
   the candidates and STOP on that item. Do NOT pick one.** Do not pick the
   most likely, the top result, or a similar-looking project. Guessing a
   similar project is substitution, and substitution is forbidden in this
   lane. The item stays queued until Jay confirms which candidate is the
   right one, or re-sends the exact link.
4. **If a name search returns NO candidate, STOP on that item and report
   it as not found.** Do not fall back to a different item with a similar
   name, and do not invent a SmutBase project URL.
5. **URL NOT RECOVERED means exactly that.** No URL for that item was found
   in the manifests read for this lane. The parent recovers a URL only from
   Jay's original sent links / chat history, or from a verbatim cross-reference
   already recorded in queue v2 (see the Toybox note in §4). A URL is never
   constructed, guessed, or copied from an unrelated search result.
6. **Standing limits, unchanged:** no paywall / sign-in / CAPTCHA bypass, no
   paid purchases, no faked files, no commercial game files/code/art copied,
   decrypted or extracted, no leaked/ROM material. Downloads go only through
   the site's normal adult free route. A download alone is NOT 100% — the
   full wiring chain in §6 must also complete.

## 1. Counts — re-verified this run, not copied blindly

Sources read verbatim for this lane:
- `~/workspace/finish-everything/props/props-30-manifest.json` (toys)
- `~/workspace/finish-everything/props/environments-manifest.json` (environments)
- `~/workspace/get-them-all-100-queue-v2/queue.md` + `queue.json` (authoritative
  queue — cross-referenced, NOT overwritten by this lane)
- `~/workspace/c4d-conversion-2026-11-03/report.md` (Lane 7, C4D conversion route)

### Toys — count verification

The manifest file is named "props-30" but does NOT contain 30 rows. Counted
this run with a script (not by eye):

- **Total manifest rows: 35** = a first block of 5 rows (n 1–5, each name
  carrying an "(item N)" suffix) + a second block of 30 rows (n 1–30).
- **Every one of the 35 rows: status NOT_DOWNLOADED, wired false, 0% in the
  progress list.** No toy file from this manifest is on disk as part of this
  manifest. (Separately downloaded toy-like files that live in queue v2
  Section B are cross-referenced in §4 — they do NOT change this manifest's
  NOT_DOWNLOADED status, because this manifest does not name them as its
  own downloaded rows.)
- **Unique names, verbatim: 35** (the "(item N)" suffix makes the first-block
  names textually distinct from the second-block names).
- **Unique names, normalised (suffix "(item N)" stripped, case-insensitive):
  30.** The prior inventory note is CONFIRMED: exactly 5 names each appear
  twice, once in each block:

| Duplicated name (normalised) | First-block row (verbatim) | Second-block row (verbatim) | Duplicate flag |
|---|---|---|---|
| Simple Dildo / Vibrator | "Simple Dildo / Vibrator (item 22)" (block 1, n 1) | "Simple Dildo / Vibrator" (block 2, n 22) | DUPLICATE — 2nd occurrence |
| Hitachi Magic Wand | "Hitachi Magic Wand (item 20)" (block 1, n 2) | "Hitachi Magic Wand" (block 2, n 20) | DUPLICATE — 2nd occurrence |
| dildo bat | "dildo bat (item 29)" (block 1, n 3) | "dildo bat" (block 2, n 29) | DUPLICATE — 2nd occurrence |
| Just Handcuffs | "Just Handcuffs (item 11)" (block 1, n 4) | "Just Handcuffs" (block 2, n 11) | DUPLICATE — 2nd occurrence |
| Rigged IK/FK Dildo | "Rigged IK/FK Dildo (item 26)" (block 1, n 5) | "Rigged IK/FK Dildo" (block 2, n 26) | DUPLICATE — 2nd occurrence |

Parent rule for duplicates: do NOT download a duplicated name twice on
assumption. On the first occurrence, record the project page (creator +
exact page name + file list). On the second occurrence, check whether it is
the SAME project. If it is the same project, download once and mark BOTH
manifest rows satisfied by that one file. If the two occurrences turn out
to be DIFFERENT projects sharing a name, download both and disambiguate
them by creator/project in the record — never by silently renaming one.

### Environments — count verification

- **Total environment slots: 10** (the "10 SmutBase environments" approved
  earlier, per the environments manifest note).
- **Named: 5.** Infected_Heart — Boxing Ring, Concert Stage, Sandy Beach,
  Stony Beach (4 maps) + Mucki's House (1). No environment file is on disk.
- **Unnamed: 5** (E6–E10 below). Names NOT recovered, URLs NOT recovered.
  Flagged for Jay to re-send names/links. No name is invented for them.
- **Progress-list figure: 5%.** That 5% is the prior progress-list figure
  for environments; it is NOT a file count. File count on disk is 0 of 10,
  and every environment row below is NOT DOWNLOADED. Do not present 5% as
  "half a file downloaded" or as any file existing.

### Combined Lane 8 surface

| Group | Rows | Unique names | DOWNLOADED | NOT DOWNLOADED | URL recovered in manifest |
|---|---|---|---|---|---|
| Toys | 35 | 30 normalised (35 verbatim) | 0 | 35 | 0 (see Toybox cross-ref note, §4) |
| Environments | 10 (5 named + 5 unnamed) | 5 named | 0 | 10 | 0 |
| **Lane 8 total** | **45 rows** | **35 named items + 5 unnamed slots** | **0** | **45** | **0 in-manifest** |

## 2. Ordering — which order, and why

**Ordering used in this queue: MANIFEST ORDER, not smallest-first.**

Reason, stated plainly: the toys manifest records NO size for any toy row,
and the environments manifest records NO size for any environment. A
smallest-first sort is therefore not possible from the manifests. One
cross-reference size exists anywhere for a Lane 8 toy (Toybox, in queue v2
— see §4), but a single size cannot support a 35-item sort, so it is noted
on that row only and does NOT reorder the queue. If the parent records a
size for an item at download time, later lanes may re-sort the remaining
items smallest-first from recorded sizes — this lane does not pretend a
sort it cannot compute.

- Toys: Lane 8 order T1–T35 follows manifest order exactly: first block
  n 1–5, then second block n 1–30. Manifest block + n are kept on every row
  so any row can be traced back to the manifest verbatim.
- Environments: Lane 8 order E1–E10 follows the environments manifest /
  queue v2 Section A order: the 4 Infected_Heart maps in manifest order
  (Boxing Ring, Concert Stage, Sandy Beach, Stony Beach), then Mucki's
  House, then the 5 unnamed slots.

## 3. Toys — ordered queue (T1–T35, manifest order)

All rows: status NOT DOWNLOADED, wired false, size unknown (not recorded in
the manifest), licence unknown (not recorded in the manifest — read it off
the project page at download time; SmutBase creators choose a licence per
project), URL NOT RECOVERED in the manifest. Names are verbatim, including
capitalisation and punctuation. "Duplicate" means the normalised name also
appears as another row in this same manifest (see §1).

| Lane 8 | Manifest | Name (verbatim) | Duplicate? | URL | Size | Licence | Status |
|---|---|---|---|---|---|---|---|
| T1 | block 1, n 1 | Simple Dildo / Vibrator (item 22) | No — 1st occurrence | URL NOT RECOVERED (no URL in the manifest) | unknown | unknown | NOT DOWNLOADED |
| T2 | block 1, n 2 | Hitachi Magic Wand (item 20) | No — 1st occurrence | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T3 | block 1, n 3 | dildo bat (item 29) | No — 1st occurrence | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T4 | block 1, n 4 | Just Handcuffs (item 11) | No — 1st occurrence | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T5 | block 1, n 5 | Rigged IK/FK Dildo (item 26) | No — 1st occurrence | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T6 | block 2, n 1 | Toybox: Rigged Insertables | No | URL NOT RECOVERED in the manifest — see cross-ref note in §4 (queue v2 Section B records a URL for this exact name, and a 2026-11-03 ~11:39 SmutBase search found exactly 1 project of this exact name at that URL; download still BLOCKED on Jay's 14-file choice, see §4a) | unknown in manifest; queue v2 records "14 files, 193.14 KB smallest / 10.99 MB largest" | unknown in manifest; queue v2 records NOT STATED; 2026-11-03 ~11:39 search note records CC BY-SA 4.0 — parent must confirm licence off the page at download | NOT DOWNLOADED |
| T7 | block 2, n 2 | The Collective Fleshlight | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T8 | block 2, n 3 | BDSM Vinny Collection | No — but see possible-overlap note in §4 (Vinny) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T9 | block 2, n 4 | Good Dragon Dongers | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T10 | block 2, n 5 | Rectal Trifecta: Rigged Anal Insertables | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T11 | block 2, n 6 | Demon Dildo and Onahole | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T12 | block 2, n 7 | Interrupting Octopus' Milking Machine | No — but see possible-overlap note in §4 (milking machines) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T13 | block 2, n 8 | Real Fake Vagina V1.1.3 - Rigged | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T14 | block 2, n 9 | Sex Toys | No — AMBIGUOUS (generic name, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T15 | block 2, n 10 | Overwatch Buttplug for Blender | No — but see possible-overlap note in §4 (OWTBP) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T16 | block 2, n 11 | Just Handcuffs | YES — DUPLICATE, 2nd occurrence of T4 (normalised) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T17 | block 2, n 12 | Cyberpunk 2077 Fleshlight | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T18 | block 2, n 13 | Lewd Toys Pack | No — AMBIGUOUS (generic pack name, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T19 | block 2, n 14 | Rigged Spreader bar (Updated by Crute) | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T20 | block 2, n 15 | alice chastity devices - captus. | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T21 | block 2, n 16 | Lara's butt plug | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T22 | block 2, n 17 | IK/FK Hybrid Dildo Rig | No — similar to, but NOT declared the same as, T5/T31 (Rigged IK/FK Dildo); parent must check, not assume | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T23 | block 2, n 18 | All Cyberpunk Adult Toys | No — AMBIGUOUS (generic pack name, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T24 | block 2, n 19 | Glass sex toys | No — AMBIGUOUS (generic name, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T25 | block 2, n 20 | Hitachi Magic Wand | YES — DUPLICATE, 2nd occurrence of T2 (normalised) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T26 | block 2, n 21 | Magicum Vibrator (HXMc400) + Audio Pack | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T27 | block 2, n 22 | Simple Dildo / Vibrator | YES — DUPLICATE, 2nd occurrence of T1 (normalised) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T28 | block 2, n 23 | Halloween Themed Sex Toys | No — AMBIGUOUS + possible overlap (numberless name vs queue v2 HTST / HTST2 / HTST3 / HTST4, see §4 and §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T29 | block 2, n 24 | Sex Machine | No — AMBIGUOUS vs T32 "Sex Machines" (singular vs plural; NOT declared the same item, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T30 | block 2, n 25 | Silicone sex toys | No — AMBIGUOUS (generic name, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T31 | block 2, n 26 | Rigged IK/FK Dildo | YES — DUPLICATE, 2nd occurrence of T5 (normalised) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T32 | block 2, n 27 | Sex Machines | No — AMBIGUOUS vs T29 "Sex Machine" (plural vs singular; NOT declared the same item, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T33 | block 2, n 28 | Mercy Dildo Broom | No | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T34 | block 2, n 29 | dildo bat | YES — DUPLICATE, 2nd occurrence of T3 (normalised) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |
| T35 | block 2, n 30 | Monster Dildos Pack | No — AMBIGUOUS (generic pack name, see §5) | URL NOT RECOVERED | unknown | unknown | NOT DOWNLOADED |

No toy row in this table has a URL, size, or licence from the manifest itself.
Any of those fields filled in later must come from the project page at
download time, recorded verbatim, and must never be back-filled by guessing.

## 4. Cross-reference to queue v2 — this lane does NOT overwrite queue v2

Queue v2 (`get-them-all-100-queue-v2/queue.md` + `queue.json`) is the
authoritative queue. Its Section D states the toys list is "list-only, NOT
merged into this queue". This Lane 8 queue is the dedicated expansion of
that list-only section: it does not delete, renumber, or re-status any
queue v2 row, and queue v2's Section B / Section A rows stand unchanged.

### 4a. The one toy with a queue v2 URL — Toybox (T6)

Queue v2 Section B, queue order 7, todo id 89, records for the exact name
"Toybox: Rigged Insertables" (creator crute, batch H):

- URL (verbatim from queue v2): https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/
- Recorded size (queue v2): 14 files, 193.14 KB smallest / 10.99 MB largest
- Licence (queue v2): NOT STATED
- Status (queue v2): NOT DOWNLOADED

This URL is NOT in the toys manifest — that is why T6's URL column above
still says URL NOT RECOVERED in the manifest. The parent may use the
queue v2 URL ONLY after opening that project page and confirming its page
name is exactly "Toybox: Rigged Insertables". If the page name does not
match exactly, the parent must STOP on T6 and report the mismatch; the
queue v2 URL must not be transferred to a different project. This is a
verbatim cross-reference, not a newly guessed URL, and it is the ONLY
Lane 8 toy for which any prior record supplies a URL.

**Update received during this lane (MEMORY.md, 2026-11-03 ~11:39 — Toybox
question):** a SmutBase search found exactly 1 project "Toybox: Rigged
Insertables" at that same URL, creator crute, CC BY-SA 4.0 — but it has NO
single main file, it has 14 separate .blend files. The browser task is
WAITING on Jay's choice: first file now then rest one at a time, OR all 14
as one set one at a time. **No file has been downloaded yet for Toybox.**
So T6 is NOT a simple one-file download: the parent must get Jay's
14-file choice first, then download one file at a time in that order,
SmutBase never parallel. Note the licence discrepancy to confirm off the
page at download time: queue v2 records NOT STATED, the 11:39 search note
records CC BY-SA 4.0. The page itself settles it; neither record is
treated as final until the page is read at download.

### 4b. Possible overlaps with already-downloaded queue v2 files — check, never assume

The following Lane 8 names are SIMILAR to queue v2 Section B entries. Similar
is not same. The parent must check each one on its project page before any
download, and must NOT mark a Lane 8 row as downloaded just because a
similar file is already on disk:

| Lane 8 row | Similar queue v2 entry | Queue v2 status (for the check, not a conclusion) |
|---|---|---|
| T28 Halloween Themed Sex Toys (numberless) | HTST (todo 54), HTST2 (todo 55) — .blend files on disk; HTST3 (todo 57), HTST4 (todo 58) — NOT DOWNLOADED | Parent must determine whether T28 is HTST (already on disk), HTST3/HTST4 (still missing), or a separate pack. Do NOT re-download HTST/HTST2 on assumption, and do NOT mark T28 done from HTST/HTST2 without confirming it is that same pack. |
| T15 Overwatch Buttplug for Blender | Overwatch Themed Butt Plugs (OWTBP) (todo 52) — .blend on disk | Names differ ("Buttplug" singular vs "Butt Plugs" plural, plus "for Blender"). NOT declared the same item. Check the project page; do not assume. |
| T12 Interrupting Octopus' Milking Machine | Milking machine v1.03 (todo 184) and v1.02 (todo 185) — .blend files on disk | Creator/name differ. NOT declared the same item. Check the project page; do not assume. |
| T8 BDSM Vinny Collection | Fusta (todo 199) — creator recorded in queue v2 as "Vinny_arts (BDSM Vinny Collection)", .blend on disk | Fusta may be ONE item from a Vinny collection, not the whole collection. NOT declared the same item. Check the project page; do not assume. |
| T22 IK/FK Hybrid Dildo Rig | T5/T31 Rigged IK/FK Dildo (this manifest, not queue v2) | Similar rig descriptions, different names. NOT declared the same item. Check; do not merge on assumption. |
| T29 Sex Machine / T32 Sex Machines | Milking machine v1.02/v1.03 (queue v2, on disk) | "Sex Machine" is a generic device class, not a milking-machine name. NOT declared the same item. Check; do not merge on assumption. |

No other Lane 8 toy name matches a queue v2 Section B name. Toy-like queue v2
entries already on disk (Speculum, Cum Geometry v3, CandyShop candycorn,
Overwatch Themed Butt Plugs) are NOT Lane 8 rows and are not counted in
Lane 8's 35 — they belong to queue v2, and this lane does not re-queue them.

### 4c. Environments cross-reference

Queue v2 Section A already lists the same 5 named environments (E1–E5
below) as NOT DOWNLOADED with URL NOT RECOVERED, plus the same 5 unnamed
slots. This lane carries them forward identically — same names, same
status, same URL NOT RECOVERED — and adds the Lane 7 conversion route for
Mucki's House (§6c). Nothing in queue v2 Section A is contradicted here.
If the parent recovers an environment link, it must update BOTH queues'
records for that environment (same name, same URL, same verified size),
not one alone, so the two queues cannot drift apart.

## 5. Ambiguous toy names — flagged, not resolved by guessing

The following names cannot be matched to a single project by name alone, or
collide with another row. Each is listed with its manifest context. The
parent rule from the header applies in full: report candidates and STOP;
do not pick one.

| Row | Name | Why ambiguous (manifest context only) |
|---|---|---|
| T14 | Sex Toys | Generic class name, not a distinctive project title. A search will return many candidates. STOP and report candidates. |
| T18 | Lewd Toys Pack | Generic pack name; multiple packs could match. STOP and report candidates. |
| T23 | All Cyberpunk Adult Toys | Generic pack name; overlaps in wording with T17 "Cyberpunk 2077 Fleshlight" but is NOT declared the same item. STOP and report candidates. |
| T24 | Glass sex toys | Generic material + class name. STOP and report candidates. |
| T28 | Halloween Themed Sex Toys | Numberless; queue v2 has numbered HTST / HTST2 / HTST3 / HTST4 (see §4b). STOP until Jay or the project page confirms which numbered pack, if any, this row is. |
| T29 / T32 | Sex Machine / Sex Machines | Singular vs plural forms of the same generic device name, listed as two separate rows. NOT declared the same item and NOT declared different items — the manifest alone cannot settle it. Parent must check both rows' project pages; if they resolve to one project, record that fact and mark both rows from the one file; if two, keep them separate. |
| T30 | Silicone sex toys | Generic material + class name. STOP and report candidates. |
| T35 | Monster Dildos Pack | Generic pack name; multiple packs could match. STOP and report candidates. |
| T13 | Real Fake Vagina V1.1.3 - Rigged | Versioned name ("V1.1.3") — the parent must match that exact version, not an earlier/later version of a similarly named project. If the exact version is not found, STOP and report. |
| T26 | Magicum Vibrator (HXMc400) + Audio Pack | Bundle name — the parent must confirm the project page lists both the vibrator and the audio pack; a vibrator-only project is NOT an exact match. If the bundle is not found, STOP and report. |
| T19 | Rigged Spreader bar (Updated by Crute) | "Updated by Crute" is part of the name; the parent must match the Crute-updated version, not an original by another creator. If multiple versions exist, STOP and report candidates. |
| T20 | alice chastity devices - captus. | Lowercase name with a trailing " - captus." suffix, carried verbatim. The parent must match it as written, not a normalised "Alice Chastity Devices". If the exact form is not found, STOP and report. |

All other toy names are distinctive enough to search exactly, but the
header rule still applies to them too: multiple candidates = report and
STOP; no candidate = report as not found.

## 6. Wiring chains — a download alone is NOT 100%

No partial stubs, no placeholders presented as done. Each item is 100% only
when every step in its chain below is done and recorded. Original files are
never modified — all work happens in a working copy, and the original
download is kept untouched.

### 6a. Tools rule (Jay, 2026-11-03 ~11:36)

- **Blender 5.2.0 LTS.** Verified on this VM in this lane:
  `~/workspace/blender/blender-5.2.0-linux-x64/blender --version` reports
  "Blender 5.2.0 LTS". That is the ordered version, and it is what this VM
  carries — no version is faked here. This lane did not re-verify Blender's
  release page for a newer release, so no claim is made here that 5.2.0 LTS
  is the newest release worldwide beyond the ordered version matching what
  is installed.
- **Rigify where applicable.** Rigged toys (IK/FK rigs, spreader bar,
  insertables with rigs) are wired through Blender's bundled Rigify / the
  rig the file itself ships with — checked and kept, not rebuilt by a
  hand-tooled hack. Where a toy ships its own rig, that rig is preserved
  as-is and measured; it is not replaced with an improvised armature.
- **No hand-tooled hacks, no partial stubs.** If a step cannot be done with
  the standard tool (Blender 5.2.0 LTS, its bundled importers, Rigify where
  applicable), the step is reported as blocked with the exact blocker, not
  faked with a placeholder mesh, a text-only record, or a substitute file.
- **Phone copy where applicable** means a GLB export sized for the phone
  pipeline (the same phone-GLB pattern other lanes use), verified by
  re-importing the exported GLB and checking it opens — not just by the
  export command exiting.

### 6b. Toys / props wiring chain (T1–T35, every item)

1. **Download verified.** Parent live-browser step, one at a time, SmutBase
   never parallel, exact-name match only (header rule). Record: project
   page URL (verbatim, once confirmed), creator, licence (read off the
   page), downloaded filename, byte size on disk, file type
   (.blend / .zip / .rar / .7z / .glb / other — whatever the page actually
   serves). If the download is an archive, extract to a working directory
   and record the inner file list + sizes; the archive itself is kept.
2. **Load as-is.** Open the original file in Blender 5.2.0 LTS without
   converting, re-rigging, or re-texturing it first. Record: meshes, rigs/
   armatures, materials, textures, and any load warnings — exactly as
   loaded. If it fails to load, STOP and report the error verbatim; do not
   present a failed load as wired.
3. **Phone copy where applicable.** Export a phone GLB from a working copy
   (original untouched), re-import it to verify it opens, and record its
   byte size. For pure static toys with no rig, the phone copy is the
   usable GLB; for rigged toys, the phone copy must keep the rig (or the
   reason it cannot must be recorded as a blocker, not hidden).
4. **Attach point measured — never guessed from the name.** For each piece,
   measure and record its actual attach behaviour from the file itself:
   hand-held (grip bone / handle geometry), pelvis/body-worn, mouth-held,
   or freestanding/machine placement — whichever the rig/geometry actually
   supports. A name like "handcuffs" or "broom" does NOT decide the attach
   point; the file's bones, empties, and geometry do. Record the bone/
   empty name and the offset measured in Blender. If the file carries no
   attach information, record "no attach point in file" as a blocker for
   that step — do not invent one.
5. **In a menu / collection.** The item appears in the Physique Lab
   collection/menu data (props/toys collection) under its verbatim original
   name, pointing at the verified phone copy / working file — not at a
   placeholder entry. A menu row with no working file behind it is a stub
   and does not count.
6. **Docs.** Update this queue (queue.md + queue.json) in place for that
   row: status, verified path + bytes, file type, licence, attach point
   measured, phone GLB path + bytes, menu/collection entry. Then the row
   is 100%. Until step 6 is written, the row is NOT 100%, even if the file
   is on disk.

### 6c. Environments wiring chain (E1–E10, every item)

1. **Download verified.** Same parent live-browser rule as toys (one at a
   time, exact-name match, report-and-STOP on multiple candidates). Record:
   project page URL (verbatim, once confirmed), creator, licence, filename,
   byte size on disk, file type. For Infected_Heart: download ONLY the
   files for the named map (Boxing Ring / Concert Stage / Sandy Beach /
   Stony Beach) — do not pull the whole pack's other maps as substitutes
   for the named one, and record exactly which files were taken.
2. **Load as-is.** Open the original in Blender 5.2.0 LTS (or, for Mucki's
   House, after the §6d conversion step — the converted file is loaded
   as-is in Blender, and the original .c4d is kept untouched). Record:
   meshes/collections, materials, textures, lights, and load warnings.
3. **Placement + collision + lighting measured.** From the loaded file,
   measure and record: the environment's scale against a character
   (doorway / floor height check), walkable placement (where a character
   stands), collision geometry (what blocks movement — record whether the
   file ships collision or whether collision boxes must be added as
   separate Blender objects, and add them in the working copy if so), and
   lighting (lights shipped in the file vs lights the lab must add).
   Nothing here is guessed from the map's name — a "Beach" does not
   automatically get water collision, and a "Ring" does not automatically
   get ring-rope collision, until the file is measured.
4. **In a menu / collection.** The environment appears in the Physique Lab
   environment menu/collection under its verbatim original name, pointing
   at the verified working file / phone GLB — not at a placeholder entry.
5. **Docs.** Update this queue in place for that row: status, verified
   path + bytes, file type, licence, placement/collision/lighting
   measurements, menu/collection entry. Then the row is 100%.

### 6d. Mucki's House — added C4D conversion step (Lane 7 route, summarised)

Mucki's House is IN scope for conversion (Lane 7 report,
`~/workspace/c4d-conversion-2026-11-03/report.md`). It is NOT excluded for
being Cinema 4D. Its chain is the environments chain in §6c PLUS this
conversion step inserted between download verification (step 1) and the
Blender load-as-is step (step 2):

1. **Download verified** (as §6c step 1). Keep the original .c4d untouched.
2. **Convert (Windows/Mac only — hard platform blocker on this Linux VM).**
   Cinema 4D's GUI application is Windows and macOS only; there is no
   native Linux GUI build, and the Linux command-line renderer cannot open
   a scene and export it. Stock Assimp does NOT read .c4d in a normal
   build (it needs the proprietary, non-free Melange SDK, not shipped by
   default), and Blender 5.2 ships NO .c4d importer — both verified in
   Lane 7. So the conversion step needs a Windows or Mac machine with
   Cinema 4D (14-day Maxon trial via the Maxon App, or a licensed copy).
   No paid add-on is bought under this lane's no-purchase rule, and no
   file is uploaded to a third-party cloud converter (privacy rule for
   private adult content).
   - **Route 1 (best): C4D → glTF/GLB export** (native in current Cinema
     4D, no plugin needed) → Blender 5.2 on this VM → phone GLB. Before
     export in C4D: bake/convert procedural materials to image textures,
     "Current State to Object" any parametric objects (generators, MoGraph
     cloners — a house may use cloners for fences/windows), and embed or
     collect all texture files with the export.
   - **Route 2 (fallback): C4D → FBX export → Blender.** FBX keeps hierarchy
     and simple keyframes better, but its materials need more manual
     rebuild in Blender.
   - **Route 3 (last resort, static only): C4D → OBJ (+ MTL + textures) →
     Blender.** Most compatible, most lossy (hierarchy flattened, lights
     and cameras lost, animation lost).
   - **Route 4 (if no C4D access at all): rebuild, do NOT substitute.** The
     fallback is an original own-build house in Blender in the same role
     (rooms a character can stand in), labelled as an own-build, while
     Mucki's House stays queued for a future C4D export. A substitute house
     presented as Mucki's House would be a fake file and is forbidden.
   - Losses to record per route (Lane 7 loss table): procedural C4D
     materials/shaders are LOST unless baked first; MoGraph/parametric
     generators are LOST unless baked to polygons first; scale must be
     checked (C4D centimetres vs Blender metres — verify with a doorway /
     character-proportion test); lights mostly kept in glTF (punctual
     lights extension) and FBX, lost in OBJ; cameras kept in glTF/FBX,
     lost in OBJ. For a house, rigs/morphs are not applicable — that is
     why a house is the best case for conversion.
3. **Then continue the environments chain** (§6c steps 2–5) on the converted
   file: load as-is in Blender, measure placement + collision + lighting,
   menu/collection entry, docs (including meshes/materials/textures kept
   vs lost per the loss table).

No `.c4d` file is on disk anywhere in `~/workspace` (Lane 7 filesystem
search: zero files), so no conversion has been run and none is claimed
here. When the real file arrives, the test is: import the GLB/FBX into
Blender headless, count meshes/materials/images, render one still, export
the phone GLB, and record sizes.

## 7. File-name rule (Jay, 2026-11-03 ~11:20) — carried verbatim

An odd, off-kilter, or explicit adult name is NEVER a reason to drop an
item. Every toy name in §3 is carried verbatim, including duplicates and
including explicit names. If a downloaded file's own filename itself causes
a handling block, store it locally under a neutral alias filename and
record BOTH names verbatim — the original name in this queue + queue.json
(`original_filename` / `local_alias` fields) — so the item stays findable
under both names. A neutral alias is a local handling workaround ONLY. It
must NEVER be used to bypass an age gate, paywall, sign-in, or a site
adult-content block, and downloads still go only through the site's normal
adult free route. No local filename in this lane needed a neutral alias
yet: nothing was downloaded here, so no handling block was encountered.

## 8. Environments — ordered queue (E1–E10)

All rows: status NOT DOWNLOADED, wired false, size unknown, licence unknown
(read off the project page at download time), URL NOT RECOVERED. No
environment file is on disk.

| Lane 8 | Name (verbatim / status) | Format / note | URL | Size | Licence | Status |
|---|---|---|---|---|---|---|
| E1 | Infected_Heart — Boxing Ring | Map file — use ONLY this file from the pack; do not substitute another map | URL NOT RECOVERED — named in `finish-everything/props/environments-manifest.json` ("use only Boxing Ring / Concert Stage / Sandy Beach / Stony Beach files") and in queue v2 Section A; no project/file URL appears in any searched record. Needs Jay to re-send that one link. | unknown | unknown | NOT DOWNLOADED |
| E2 | Infected_Heart — Concert Stage | Map file — use ONLY this file from the pack | URL NOT RECOVERED — same context as E1. | unknown | unknown | NOT DOWNLOADED |
| E3 | Infected_Heart — Sandy Beach | Map file — use ONLY this file from the pack | URL NOT RECOVERED — same context as E1. | unknown | unknown | NOT DOWNLOADED |
| E4 | Infected_Heart — Stony Beach | Map file — use ONLY this file from the pack | URL NOT RECOVERED — same context as E1. | unknown | unknown | NOT DOWNLOADED |
| E5 | Mucki's House | **.c4d-needs-conversion** — Cinema 4D, not Blender. IN scope for conversion per Lane 7; do NOT exclude it. Conversion route: §6d (Windows/Mac C4D → glTF/GLB → Blender 5.2 → phone GLB). | URL NOT RECOVERED — named only as "Mucki's House (Cinema4D, not Blender)" in `finish-everything/props/environments-manifest.json`; no project/file URL appears in any searched record. Needs Jay to re-send that one link. | unknown | unknown | NOT DOWNLOADED |
| E6 | (name NOT recovered) | Part of the "10 SmutBase environments" approved earlier; only the 5 names above are verified fragments. The environments manifest itself says the full list "is in parent chat/MEMORY, NOT re-verified here. Do not invent names." | URL NOT RECOVERED — neither name nor URL appears in any searched record. Needs Jay to re-send the name/link. | unknown | unknown | NOT DOWNLOADED |
| E7 | (name NOT recovered) | Same as E6. | URL NOT RECOVERED — same context as E6. | unknown | unknown | NOT DOWNLOADED |
| E8 | (name NOT recovered) | Same as E6. | URL NOT RECOVERED — same context as E6. | unknown | unknown | NOT DOWNLOADED |
| E9 | (name NOT recovered) | Same as E6. | URL NOT RECOVERED — same context as E6. | unknown | unknown | NOT DOWNLOADED |
| E10 | (name NOT recovered) | Same as E6. | URL NOT RECOVERED — same context as E6. | unknown | unknown | NOT DOWNLOADED |

Note on the Infected_Heart format: no searched doc says the Infected_Heart
maps are `.c4d`. Their file format is unknown until downloaded. They are
NOT part of the C4D lane and do not get the §6d conversion step unless the
downloaded file itself turns out to be `.c4d` — in which case it joins the
conversion route at that point, and is never excluded for it.

## 9. Parent-side steps still owed — per item type (checklist)

Nothing below was done by this lane. Each bullet is owed by the parent
(and, for the C4D export step, by a Windows/Mac machine with Cinema 4D).

### For EVERY toy (T1–T35)
- [ ] Parent live-browser search by exact name, one file at a time, SmutBase
  never parallel. Multiple candidates → report candidates and STOP; no
  candidate → report as not found; exact match only.
- [ ] For T6 Toybox only: exact-name match already reported by the
  2026-11-03 ~11:39 search (exactly 1 project at the queue v2 URL), BUT
  download is blocked on Jay's choice first — first file now then rest
  one at a time, OR all 14 as one set one at a time. No Toybox file is
  downloaded until Jay chooses. Confirm licence off the page (queue v2
  NOT STATED vs 11:39 note CC BY-SA 4.0).
- [ ] For duplicates (T16, T25, T27, T31, T34): check same-project vs
  different-project before any second download (see §1).
- [ ] For ambiguous rows (§5): STOP on multiple candidates; get Jay's
  confirmation before downloading.
- [ ] For every toy: URL NOT RECOVERED rows need Jay to re-send the link
  unless the exact-name search resolves them — never guess the URL.
- [ ] After each download: verify filename + byte size + file type on disk;
  record licence off the project page.
- [ ] Wiring chain §6b steps 2–6: load as-is in Blender 5.2.0 LTS → phone
  GLB where applicable (re-import verified) → attach point MEASURED from
  the file (hand/pelvis/mouth/freestanding per the file, never guessed
  from the name) → menu/collection entry under the verbatim name → docs
  updated in place in this queue.

### For EVERY environment (E1–E10)
- [ ] Jay to re-send: Infected_Heart links (E1–E4), Mucki's House link (E5),
  and the 5 unnamed environments' names + links (E6–E10). No environment
  download starts on a guessed URL.
- [ ] Parent live-browser download, one at a time, exact-name match,
  report-and-STOP on multiple candidates.
- [ ] After each download: verify filename + byte size + file type on disk;
  record licence off the project page. For Infected_Heart, take ONLY the
  named map's files.
- [ ] Wiring chain §6c steps 2–5: load as-is in Blender 5.2.0 LTS →
  placement + collision + lighting MEASURED from the file → menu/
  collection entry under the verbatim name → docs updated in place.

### For Mucki's House (E5) additionally
- [ ] C4D export step on a Windows or Mac machine with Cinema 4D (trial or
  licensed) — this Linux VM cannot run it (see §6d). Route 1 glTF/GLB
  first, then FBX, then OBJ, then own-build-not-substitute if no C4D
  access at all.
- [ ] After conversion: Blender 5.2 load, scale/doorway check, texture
  re-linking, collision boxes + placement markers, phone GLB export,
  kept-vs-lost record per the Lane 7 loss table.

### Cross-queue hygiene (parent)
- [ ] When an environment link is recovered, update BOTH this queue and
  queue v2 Section A with the same name/URL/size — do not let the queues
  drift.
- [ ] When a toy download resolves a duplicate or an ambiguous row, record
  the resolution (same-project vs different-project; which candidate Jay
  confirmed) in BOTH this queue's row notes and queue.json, so the next
  run does not re-ask the same question.
- [ ] Do NOT push any model/prop/environment file to a public repo. Docs
  only may be staged for the private repo; files stay local/device-only.

## 10. What this lane did NOT do (plainly stated)

- Did NOT download any toy or environment file (no live browser in this
  lane — preparation only, per the brief).
- Did NOT recover any new URL. The only URL carried forward for a Lane 8
  toy is the verbatim queue v2 cross-reference for Toybox (T6), plus the
  2026-11-03 ~11:39 search note that the exact-name search found exactly
  1 project at that URL — with T6's download still blocked on Jay's
  14-file choice (see §4a).
- Did NOT invent names for E6–E10, did NOT guess any SmutBase project page,
  did NOT substitute a similar project for any row, and did NOT resolve
  any ambiguous name by guessing.
- Did NOT convert any .c4d file (none is on disk) and did NOT claim any
  conversion test passed.
- Did NOT push anything to any repo. These docs are staged only, at
  `~/workspace/toys-environments-queue-2026-11-03/queue.md` + `queue.json`.
- Did NOT change queue v2 (`get-them-all-100-queue-v2/queue.md` /
  `queue.json`). That queue is cross-referenced here, not overwritten.
