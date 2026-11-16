# Missing favorites — download queue, 2026-11-03 (NOT downloaded yet)

Status: 0 of 6 on disk. This is NOT a "no model" dead end — it is a live
delegation queue. All 6 project URLs were recovered verbatim from workspace
docs (no URL guessed). No direct CDN/file link exists in any doc, so a
curl/wget download was not possible from docs alone. A text fetch of
smutba.se was policy-blocked in this subagent session, and that route was
not retried through another tool.

Rule for the parent/root browser delegation: ONE file at a time, in this
priority order, SmutBase never parallel, personal private use only, model
files stay local (~/workspace/local-models/ or browser_downloads), NEVER
pushed to a public repo. After each download: verify size in bytes +
file type, list archive contents, then Pass 1 (load original as-is,
textured) and Pass 2 (motion) are separate jobs — not done here.

## 1. Qhala Upgrade (SmutBase, AnnoAD) — todo id 129
- Project page: https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/
- Sources: docs/all-urls-todo.json id 129; ~/workspace/nsfw-physics-animation-library.md;
  ~/workspace/taste-profile.json (rank 3, Qhala)
- Licence: CC BY-NC-SA 4.0 (earlier check said CC BY-NC 4.0 — re-check on page)
- Size discrepancy to verify ON THE PAGE before downloading: 111.65 MB .blend
  vs 1.32 GB rar + 0.8 MB previews. Download the .blend first unless the page
  shows the rar is the only full file; record which one was taken.
- On disk: NONE. Browser step needed: open project page, click the file
  download, save locally, report exact filename + bytes.

## 2. Daldri 2.0 — todo id 178
- Project page: https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/
- Sources: docs/all-urls-todo.json id 178; ~/workspace/taste-board.md rank 4
  (thicc alien, Blender 4.5, soft-area control bones)
- Creator/licence in todo: NOT STATED — read from page at download time.
- Size discrepancy to verify ON THE PAGE: 36.32 MB vs 103.7 MB (parent task
  figures; todo itself says size NOT RECOVERED). Do NOT pick one in advance —
  the downloaded file's actual bytes settle it.
- On disk: NONE. Browser step needed: as for #1.

## 3. Conduit Apex Legends (lacoux3d, Blender 4.4) — todo id 179
- Project page: https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/
- Sources: docs/all-urls-todo.json id 179; ~/workspace/taste-board.md rank 5
  (curvy, main-body morphs); parent task + MEMORY: lacoux3d, Blender 4.4,
  515.92 MB, female base with morphs
- Todo size field: NOT RECOVERED — verify 515.92 MB against the page listing
  at download time; if the page lists a different size, the page wins and
  the discrepancy is reported.
- On disk: NONE. Browser step needed: as for #1.

## 4. Melanie Hazelton (MsLewd) — todo id 180
- Project page: https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/
- Sources: docs/all-urls-todo.json id 180; ~/workspace/taste-board.md rank 6
  (fit/muscular, Blender 4.1, modified ARP rig, tagged black / poc)
- Licence: CC BY-NC-ND 4.0. Size on record: 339.19 MB (verify on page).
- On disk: NONE. Browser step needed: as for #1.

## 5. Kasumi (Dead or Alive, GamePlayerFR) — todo id 130
- Project page: https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/
- Sources: docs/all-urls-todo.json id 130; ~/workspace/nsfw-physics-animation-library.md;
  ~/workspace/taste-board.md (honorary mention, fun)
- Creator: Arhoangel / uploader GamePlayerFR. Licence: CC BY-NC 4.0.
  Size on record: 334.39 MB (Blender 2.9 original; 4.4 update re-rigs to
  Auto-Rig Pro, MustardUI, facial-expression Actions folder — check in-file
  after download).
- On disk: NONE. Browser step needed: as for #1.

## 6. Chun-li Summer (lacoux3d, Blender 4.4) — SUMMER ONLY — todo id 181
- Project page: https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/
- Sources: docs/all-urls-todo.json id 181; ~/workspace/taste-board.md
  (preferred Chun-Li); parent task + MEMORY (user-sent link)
- File on record: Chunli_Summer.rar, 459.87 MB, CC BY 4.0, properties panel,
  default body morph, additional bones, shapekeys. Todo size field itself
  says NOT RECOVERED — verify 459.87 MB against the page at download time.
- DO NOT SUBSTITUTE Chun Li Thick. If the Summer file is not listed, stop
  on this character and report it — do not swap in the thick version.
- On disk: NONE. Browser step needed: as for #1.

## Next step (exact, for parent/root)
Delegate ONE live-browser task per character, in order 1→6, each saving to
local disk only and returning filename + size in bytes + file type. Do not
start #2 until #1's file is verified on disk. Pass 1 / Pass 2 / live-mini /
repo docs land only after a file is verified — none of those steps are
done for any of the 6 yet, and no download is claimed here.
