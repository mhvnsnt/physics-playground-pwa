# Profiles — Live Defaults

This file was missing at HEAD even though `content/profiles/laezel.json`,
`content/profiles/goldenthumbs.json`, and `content/profiles/kiriko.json` cite
it. It records which profiles are actually live in the served code, so a
profile file existing in the repo is never mistaken for a profile being
applied on a hosted visit.

## Lae'zel — LIVE in served code

- Served entry: `content/models-data.js`, Lae'zel entry, `profile: "laezel"`.
- Applied via `loadProfileFor` from `content/profiles/laezel.json`.
- Jiggle: stiffness 60, damping 1.4, gravity -9.8.
- Softbody (XPBD): stiffness 12, damping 0.12, pressure 0.8.
- This is the live default applied 2026-11-03 under Jay's "get it all done"
  order. It is a default, not a per-character preview confirmation — Jay can
  still overturn it (see Revert below).

## Kiriko — file at HEAD, NOT live on a hosted visit

- Profile file `content/profiles/kiriko.json` is at HEAD and is cached in
  `sw.js`.
- But Kiriko has NO entry in `content/models-data.js`, so `loadProfileFor`
  never runs for Kiriko on a hosted visit. A hosted link alone will not load
  or apply this profile.
- Kiriko jiggle chains: NULL — not measured, not invented. The profile file
  itself says its chains are deliberately not listed, because no Kiriko
  jiggle-chain list was measured; chains are confirmed from the full
  original .blend's Genesis rig at preview time, before any chain is wired.
- Kiriko jiggle/softbody numbers in the file reuse the served-lab defaults
  (60 / 1.4 / -9.8, XPBD 12 / 0.12 / 0.8) — they are defaults, not
  per-character tuning.

## GoldenThumbs — file at HEAD, NOT live on a hosted visit

- Profile file `content/profiles/goldenthumbs.json` is at HEAD and is cached
  in `sw.js`.
- But GoldenThumbs has NO entry in `content/models-data.js`, so
  `loadProfileFor` never runs for GoldenThumbs on a hosted visit. A hosted
  link alone will not load or apply this profile.
- GoldenThumbs jiggle/softbody numbers in the file reuse the served-lab
  defaults (60 / 1.4 / -9.8, XPBD 12 / 0.12 / 0.8) — defaults, not
  per-character tuning. Its measured chains (canonical 93/160 rig) are in
  the profile file itself.

## Revert steps (Lae'zel live default)

1. In `content/models-data.js`, set the Lae'zel entry's `profile` field back
   to `null`.
2. Delete the two new profile files: `content/profiles/kiriko.json` and
   `content/profiles/goldenthumbs.json`.

After those two steps, no live-default profile is applied from this set, and
the Kiriko/GoldenThumbs profiles no longer exist in the repo to be mistaken
for live ones.

## Note on the profile files' own wording

The profile JSON files at HEAD still carry older draft/status wording in
their own `status` / `served_entry` notes. The live fact above is determined
by the served code — the `profile` field in `content/models-data.js` — not
by those notes. Do not edit a profile file's numbers independently of the
served entry; re-sync the file if the served entry changes.
