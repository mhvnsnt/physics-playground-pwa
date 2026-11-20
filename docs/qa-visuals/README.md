# QA visuals — PR #279 verification (2026-11-19/20)

Screenshots and a walkthrough video from the verification run for PR #279
(fix 46 failing unit tests + e2e Soft Body click + wire the remaining lab
groups). Run result: 41 PASS, 1 FAIL (a console 404 on the Video Study lab).
See `results.txt` for the full run log.

- `01-models-scarlett.png` — Models tab, Scarlett loaded (15 meshes, 2 clips)
- `02-lab-picker-top.png` — lab picker, top of the list
- `04-softbody-poke.png` — Soft Body & Motion lab, poke test (XPBD engine)
- `05-fight-action.png` — Fight & AI simulation running
- `06-capture-bar.png` — capture bar
- `07-desktop-picker.png` — lab picker on a desktop viewport
- `lab-anatomy.png` — Anatomy Reference lab
- `lab-collection.png` — Props & Scenes (collection) lab
- `lab-menusv3scaling.png` — Scaling Menus lab
- `lab-menusv4.png` — Live World Windows lab
- `lab-scalinglife.png` — Daily Life lab
- `lab-scalingworld.png` — Town & Quests lab
- `walkthrough-49s.webm` — 49-second walkthrough video
- `results.txt` — full run log
- `visuals.mjs` — the capture script used to produce these

Note: `03-lab-picker-more.png` is not included — it is byte-identical to
`02-lab-picker-top.png`.
