# Profiles — now the live defaults (staging payload)

Plain version: the three characters now have one set of physics numbers
that the served build will use by default. Nothing was re-tuned and
nothing new was guessed. These files are the payload for the parent's
single push. They are NOT in the repo yet, because this task does not
push. Until the parent push lands, repo HEAD still shows the old state
(see "What HEAD still shows" below).

## The defaults (identical for all three)

- Jiggle: stiffness 60, damping 1.4, gravity -9.8
- Softbody (XPBD): stiffness 12, damping 0.12, pressure 0.8
- Source: the draft profiles verified 2026-11-03. Values are unchanged
  from the drafts; only the status changed from DRAFT ONLY to LIVE DEFAULT.

## Per character

- Lae'zel — `profiles/laezel.json` in this staging folder, to land as
  `content/profiles/laezel.json`. Chains are the measured GLB chains:
  breast Pectoral.L/R, butt Butt.L/R, belly abdomenLower/Upper, thigh
  ThighBend.L/R, tail Tail0–Tail15. Served-entry patch (parent push
  only): in `content/models-data.js`, Lae'zel's `profile` goes from
  `null` to `"laezel"`. That follows the existing convention already in
  the file (Pond -> "pond", Ryusan -> "ryusan", Tobi -> "tobi", and so on).
- GoldenThumbs — `profiles/goldenthumbs.json`, to land as a NEW file
  `content/profiles/goldenthumbs.json`. Chains are the measured DEF
  chains only (breast, butt, spine, thigh; canonical 93/160 rig).
  No model entry is created: GoldenThumbs has no served model entry
  at HEAD and its phone GLB (409,612 bytes) is local-only. The profile
  file alone does not make the model load from the served build.
- Kiriko — `profiles/kiriko.json`, to land as a NEW file
  `content/profiles/kiriko.json`. Original / normal Kiriko
  (SultryRenders), NOT the curvy version. Jiggle chains are NULL, on
  purpose: no Kiriko jiggle-chain list was measured, and no Genesis
  bone names have been invented here. The numbers above are still the
  live defaults; chains are confirmed from the full original .blend's
  Genesis rig at preview time, before any chain is wired. No model
  entry is created: Kiriko has no served model entry at HEAD and its
  phone GLB is body-only / local-only.

## What HEAD still shows (checked 2026-11-03, before this staging)

- `content/profiles/laezel.json` (SHA b9a52518c3b352ac9a410a9458412bc0ced8ddc2):
  status DRAFT ONLY, same numbers as above.
- `content/models-data.js`: Lae'zel entry `profile: null`.
- `content/profiles/goldenthumbs.json`: does NOT exist at HEAD.
- `content/profiles/kiriko.json`: does NOT exist at HEAD.

## Revert instructions (no homework: copy this back, exactly)

Revert means: undo the parent push's profile change and restore the
previous state above. No other files need to change for a profile revert.

1. Lae'zel: in `content/models-data.js`, set Lae'zel's `profile` back
   to `null`. In `content/profiles/laezel.json`, set `status` back to
   "DRAFT ONLY — defaults + biomechanics systems, NOT confirmed by Jay,
   NOT auto-applied as final" and remove the `live_default` and
   `served_entry_patch` fields added by this staging payload.
2. GoldenThumbs: delete `content/profiles/goldenthumbs.json` (it did not
   exist at HEAD). There is no models-data.js entry to restore.
3. Kiriko: delete `content/profiles/kiriko.json` (it did not exist at
   HEAD). There is no models-data.js entry to restore.
4. If the parent push bundled anything else, reverting profiles does
   not revert that other work — revert only the three files above.

## What is still NOT claimed

- No per-character tuning: 60 / 1.4 / -9.8 and 12 / 0.12 / 0.8 are the
  shared served-lab defaults, not a tuned feel per character. Tuning
  still needs Jay's preview per character.
- No Kiriko jiggle chains (NULL, see above).
- No served model entries for GoldenThumbs or Kiriko, and no phone GLB
  files in the repo (model files stay local-only / private).
