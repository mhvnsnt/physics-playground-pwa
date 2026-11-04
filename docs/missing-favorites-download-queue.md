# Missing favorites — download queue (no-lazy-label rule)

Jay's order, 2026-11-03 ~09:44 CST, plain: the ones that have no model — use
the URLs and GO GET them. Stop just saying "no model". That is lazy.
Rule logged in `~/AGENTS.md` ("Jay's no-lazy-label rule", 2026-11-03).

A "no file" label below is only TEMPORARY, while the download is actually
running / queued for the next live-browser step, with the exact URL, the
status, and the next step named. It is not a finished answer.

## What was checked on disk, 2026-11-03

Searched `browser_downloads` (sessions sess-3768164200, sess-3981013177,
sess-1454347494), `local-models/primaries`, and workspace phone-GLB folders.
None of the six below was found on disk.

Note on Qhala: Qhala has a served models-data entry only. A served entry is
not a file on disk. That is why earlier jobs said both "served" and "no file"
— both were true in different senses, and the file is still missing.

## The six — URLs recovered verbatim, never guessed

Sources, in order: `~/workspace/taste-board.md` (Jay's own ranked board),
repo `docs/all-urls-todo.json` / workspace `hold-none-work/url-audit/
all-urls-todo.md`, and `~/MEMORY.md` page records. Sizes and licences below
are those records, to be re-verified at the page at download time.

Order: smallest-first standing rule, Qhala first as the smallest listed file.
If the Qhala page lists only the 1.32 GB rar, do Kasumi next and return to
Qhala. Daldri goes last because its size is not recovered.

### 1. Qhala — favorite #3, "she looks fun"
- URL: https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/
- Full name: Qhala Blender Upgrade 1.1, creator AnnoAD
- Licence recorded: CC BY-NC-SA 4.0 (an earlier check said CC BY-NC 4.0 —
  re-check at the page)
- Size recorded: 111.65 MB .blend on first check vs 1.32 GB rar + 0.8 MB
  previews on second check — DISCREPANCY, verify which files are listed
  before downloading
- Status: TEMPORARY — download queued, step 1, awaiting live-browser
  download, one file at a time
- Next step: open the URL in the live browser, download the file listed,
  save to `missing-favorites-work/qhala/`, verify bytes, then the wiring
  chain below

### 2. Kasumi — honorary, "going to be fun"
- URL: https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/
- Full name: Kasumi (Dead or Alive), creator Arhoangel / uploader GamePlayerFR
- Licence recorded: CC BY-NC 4.0
- Size recorded: 334.39 MB
- Status: TEMPORARY — download queued, step 2
- Next step: after Qhala, same chain, save to `missing-favorites-work/kasumi/`

### 3. Melanie Hazelton — favorite #6, favorite of the extra 5
- URL: https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/
- Creator: MsLewd
- Licence recorded: CC BY-NC-ND 4.0
- Size recorded: 339.19 MB
- Status: TEMPORARY — download queued, step 3
- Next step: after Kasumi, same chain, save to
  `missing-favorites-work/melanie-hazelton/`

### 4. Chun-li Summer — honorary, preferred Chun-Li
- URL: https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/
- Full name: Chun-li Summer Outfit, creator lacoux3d, Blender 4.4
- Licence recorded: CC BY 4.0
- Size recorded: Chunli_Summer.rar 459.87 MB, default body morph,
  additional bones, shapekeys
- Do NOT substitute the Chun Li Thick version — Jay said this Summer
  version is better
- Status: TEMPORARY — download queued, step 4
- Next step: after Melanie, download the Summer version only, save to
  `missing-favorites-work/chunli-summer/`

### 5. Conduit — favorite #5, "awesome"
- URL: https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/
- Full name: Conduit (Apex Legends), creator lacoux3d, Blender 4.4
- Licence recorded: to be re-checked at the page (all-URLs todo says
  NOT STATED; MEMORY records a female base with morphs)
- Size recorded: 515.92 MB per MEMORY page record; all-URLs todo says
  NOT RECOVERED — verify at the page
- Status: TEMPORARY — download queued, step 5
- Next step: after Chun-li Summer, same chain, save to
  `missing-favorites-work/conduit/`

### 6. Daldri — favorite #4, "really good"
- URL: https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/
- Full name: Daldri 2.0
- Creator / licence: not stated in all-URLs todo — re-check at the page
- Size recorded: NOT RECOVERED in all-URLs todo; earlier audits disagree
  (36.32 MB vs 103.7 MB) — verify the actual size at download, do not
  assume either number
- Status: TEMPORARY — download queued, step 6 (last, size unknown)
- Next step: after Conduit, record the actual file name, size and licence
  from the page, download, save to `missing-favorites-work/daldri/`

## Wiring chain, per character (a download alone is not done)

1. Verify size on disk
2. Load the original as-is in Blender 5.2.0 (no-regeneration rule — no
   conversion before proving the original loads perfect)
3. Textured Pass 1 showcase — hair, texture, eyes, eyebrows, lashes on
4. Motion Pass 2 video — no stuck T-pose after Pass 1
5. Phone copy GLB — local / device-only
6. Live mini in menu / character select — real live 3D, never a
   purple-ghost placeholder, never a static card as select art
7. Land docs in the repo (text / code / docs only)

Local check script, ready for step 2 (not pushed, it is a tool, not a doc):
`missing-favorites-work/check_original.py` — opens the .blend as-is and
writes a `.check.json` with meshes, armatures, bones, images, shapekeys
and actions. Run: `blender -b -noaudio --python check_original.py --
<file.blend>`.

## Dead URLs

NONE reported dead in this session. SmutBase pages were not re-fetched
here: the subagent's text reader returned a policy block for smutba.se,
and that block was NOT retried through another tool. A fetch block is not
a dead page, and no page is called dead on that basis. If a live-browser
step finds a page dead, record its exact URL and character here and tell
Jay plainly; never guess a replacement URL.

## Download route — the exact step this job cannot do alone

Generic subagents cannot operate a live browser or sign in. The live-browser
step, one file at a time, SmutBase never parallel, is:

1. Open the character's URL above in the live browser.
2. Download the file listed on that page (the Summer version only for
   Chun-li; for Qhala, note which file — blend or rar — is actually listed).
3. Save it to `missing-favorites-work/<name>/` on the VM.
4. Confirm the byte size matches the page, then run the wiring chain.

That step is delegated to the parent / root browser, in the order above.
Until it runs, the honest status for all six is "download queued, not yet
on disk" — not "done", not "no model, end of story".

## Private use

Personal private use only. Model files stay local / device-only and never
go into a public repo. The repo itself is private, and snapshot push
rejects binaries anyway — this push is docs only.

## Repo history note

Task brief quoted HEAD `214157fdf3…`. Re-verified before this push:
current HEAD was `97713d021123d67e7b9b234a1fd668d03618dd9e` ("Game Start
2026-11-03", cache v35) — two sibling pushes landed after the brief
(qwenGPU `35a1510e…`, Game Start `97713d02…`). This push adds only this
new docs file, so no sibling file is overwritten. Cache is NOT bumped:
no served file changed.
