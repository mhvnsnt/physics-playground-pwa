#!/usr/bin/env python3
"""Build content/movesets/megami-clips.json: Megami moveset -> available clip coverage.
Honest accounting: the 4 LAFAN1 clips are LOCOMOTION, not attack moves. 0/250 attack
moves have a dedicated clip. The gap + unblock path are named, not hidden."""
import json
d = json.load(open('dl/megami.json'))
moves = d['moves']
import collections
# placeholder detection (W11/W17 framing: 0.2 startup / 0.05 active / 0.4 recovery are the file's defaults)
ph_startup = sum(1 for m in moves.values() if m.get('startup') == 0.2)
ph_active = sum(1 for m in moves.values() if m.get('active') == 0.05)
ph_recovery = sum(1 for m in moves.values() if m.get('recovery') == 0.4)
out = {
  "fighter": "megami",
  "tekkenBase": "Jun Kazama (Tekken Tag Tournament 2)",
  "movesetFile": "content/movesets/megami.json",
  "movesInFile": len(moves),
  "movesInWH": 304,
  "movesMissingFromFile": 304 - len(moves),
  "movesMissingNote": "54 WH moves lack startup data and are not in megami.json (source meta).",
  "frameDataHonesty": {
    "startup_placeholder_0.2_s": ph_startup,
    "active_placeholder_0.05_s": ph_active,
    "recovery_placeholder_0.4_s": ph_recovery,
    "note": "The file's _meta says 149 moves have REAL active/recovery; the rest carry the file's default values (0.2 / 0.05 / 0.4 s). Do not present placeholder frame data as measured."
  },
  "clipsInPWA": [
    {"build": "served", "clip": "walk1", "file": "examples/megami/LAFAN1_walk1_Megami.glb", "animation": "LAFAN1_walk1", "source": "PR #225", "drive_speed_m_s": None},
    {"build": "served", "clip": "run1", "file": "examples/megami/LAFAN1_run1_Megami.glb", "animation": "LAFAN1_run1", "source": "PR #225", "drive_speed_m_s": None},
    {"build": "served", "clip": "sprint1", "file": "examples/megami/LAFAN1_sprint1_Megami.glb", "animation": "LAFAN1_sprint1", "source": "PR #225", "drive_speed_m_s": None},
    {"build": "served", "clip": "dance1", "file": "examples/megami/LAFAN1_dance1_Megami.glb", "animation": "LAFAN1_dance1", "source": "PR #225", "drive_speed_m_s": None},
    {"build": "v25", "clip": "walk1", "file": "examples/megami-v25/LAFAN1_walk1_MegamiV25.glb", "animation": "STUDY_v5_bvh__retarget_noamp", "source": "L8 (this PR)", "drive_speed_m_s": [1.19, 1.02]},
    {"build": "v25", "clip": "run1", "file": "examples/megami-v25/LAFAN1_run1_MegamiV25.glb", "animation": "STUDY_v5_bvh__retarget_noamp", "source": "L8 (this PR)", "drive_speed_m_s": [2.54, 2.25]},
    {"build": "v25", "clip": "sprint1", "file": "examples/megami-v25/LAFAN1_sprint1_MegamiV25.glb", "animation": "STUDY_v5_bvh__retarget_noamp", "source": "L8 (this PR)", "drive_speed_m_s": [4.90, 4.57]},
    {"build": "v25", "clip": "dance1", "file": "examples/megami-v25/LAFAN1_dance1_MegamiV25.glb", "animation": "STUDY_v5_bvh__retarget_noamp", "source": "L8 (this PR)", "drive_speed_m_s": [0.91, 0.70]}
  ],
  "coverage": {
    "attackMovesWithDedicatedClip": 0,
    "attackMovesTotal": len(moves),
    "locomotionCovered": ["walk1", "run1", "sprint1", "dance1"],
    "locomotionNote": "The 8 LAFAN1 clips cover the LOCOMOTION layer (walk/run/sprint/dance + foot-derived drive speeds), which the move system uses for movement — not any of the 250 attack moves. No attack move is presented as animated.",
    "movementishMoves": {
      "spearStep": ["Spear Step Strike", "Spear Step", "Spear Step > Izumo Strike", "Spear Step > Spin Kick"],
      "note": "The 4 Spear Step moves are the only ones whose names describe footwork; they have no dedicated clip either — they are attacks with a step entry, not locomotion."
    }
  },
  "motbinGap": {
    "status": "NOT PULLED — gap recorded, unblock path named",
    "whyNoJunClips": [
      "Jun Kazama is not a Tekken 7 fighter: the held T7 motbin set (game-reverse-engineering teardown/tekken7-steam/tkdata/mothead/json/, 56 motbin JSONs) has no Jun code. T7 banks cannot supply her clips.",
      "WH clip-maps (8 fighters) contain no Megami/Jun. F2 bank-0 + format-100 work covers T7 fighters only.",
      "Archive.org was checked FIRST, live, 2026-11-17 (see L8-REPORT.md §4): full-text q=motbin = 0 results; takken-7 item = torrent+meta only (32 KB, no game files); tekken-3-pc-game_202406 = 30 MB fan PC port, not PSX data; tekken-tag-tournament-2_202606 = Tekken 6 PPSSPP mod, mislabeled."
    ],
    "identifiedNextSource": {
      "archiveOrgIdentifier": "tekken-tag-tournament-2_202609",
      "title": "Tekken Tag Tournament 2 (Xbox 360 GoD files + DLCs)",
      "file": "Tekken Tag Tournament 2.7z",
      "sizeBytes": 13363624393,
      "sha1": "982599233e75d2a53bec1d2359acc1310cdec80d",
      "files": 72,
      "note": "A real TTT2 console dump on archive.org. Pulling it is a full teardown lane, not done here: 13.4 GB download, GoD unpack, TTT2 motion-format work (NOT the T7 anim64 format), Jun clip extraction + conversion to GLB, then retarget to Megami v25."
    },
    "unblockPath": "Teardown lane: pull archive.org item tekken-tag-tournament-2_202609 -> unpack GoD -> locate Jun (Jn) motion bank -> convert clips (TTT2 format) -> GLB -> retarget_noamp --frame world + twins-megami-v25 onto Megami v25 -> gate (FFT + world-delta + knee probe) -> land per move. Until then the moveset stays data-only and the LAFAN1 locomotion clips are the only motion on Megami."
  },
  "licence": "Moveset data is in-repo Western Heart data (no external licence). LAFAN1 clips are CC BY-NC-ND 4.0 — internal proof only, never shipped commercial content."
}
json.dump(out, open('megami-clips.json', 'w'), indent=1)
print('moves:', out['movesInFile'], '| placeholders startup/active/recovery:', ph_startup, ph_active, ph_recovery)
print('wrote megami-clips.json')
