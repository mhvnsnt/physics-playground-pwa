/* generated from content/models.json — do not hand-edit. */
window.MODELS_DATA = [
  {
    "name": "Scarlett",
    "kind": "glb",
    "base": "examples/scarlett/",
    "file": "Scarlett.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (Samzan via SmutBase)",
    "profile": "scarlett",
    "notes": "Rigged character, 251-bone deform-only rig (fixed 2026-11-03 from scarlett_base.blend: the shipped 1111-bone control rig stripped to DEF + weight-bearing bones), 145K tris, 17 morphs, 16 embedded textures. Physics profile: content/profiles/scarlett.json. Practice body for jiggle/binding drills.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 19910992,
      "joints": 251,
      "meshes": 8,
      "images": 16,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Madelyn",
    "kind": "glb",
    "base": "examples/madelyn/",
    "file": "Madelyn.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (Madelyn/Weak2femboys via SmutBase)",
    "notes": "Restored 2026-11-03: re-exported from her recovered original blend with a deform-only skeleton (170 joints, was the 522-bone control rig) and her morphs restored (153: 92 body + 61 face; the shipped GLB had 0). Textures embedded (16 unique), meshopt-compressed to 3.8 MB, Khronos validator 0 errors.",
    "profile": "madelyn",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 3827096,
      "joints": 170,
      "meshes": 5,
      "images": 16,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Pond",
    "kind": "glb",
    "base": "examples/pond/",
    "file": "Pond.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/tsuyu-asui) — see western-heart intake records",
    "profile": "pond",
    "tekkenBase": "Raven",
    "notes": "Western Heart fighter Pond (source model: Tsuyu Asui). 224-bone original rig, boots-corrected 2026-11-04 from the original intake blend (boots on, wedge gone, PondStep action), 10 embedded images, 8 meshes. Note: game-side rig mapping must use the 224-bone original rig, not the old 52-bone mapping. Physics profile: content/profiles/pond.json (re-check against new rig) — refresh pending.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 11763020,
      "joints": 224,
      "meshes": 8,
      "images": 10,
      "clips": [
        {
          "name": "PondStep",
          "duration_s": 1.292,
          "moving_joints": 8,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Ryusan",
    "kind": "glb",
    "base": "examples/ryusan/",
    "file": "Ryusan.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/mina-ashido) — see western-heart intake records",
    "profile": "ryusan",
    "tekkenBase": "Lucky Chloe",
    "notes": "Western Heart fighter Ryusan (source model: Mina Ashido). 73-bone re-rig with breast bones (chest jiggle chain live), ~73K tris, embedded clip CMU135_04_boxing. DEFECT FLAG: 0 embedded textures in current game-loaded file — WH fix lane is baking intake textures; refresh pending. Moves: content/movesets/ryusan.json (real WH data, Lucky Chloe/T7).",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 2121260,
      "joints": 73,
      "meshes": 8,
      "images": 0,
      "clips": [
        {
          "name": "CMU135_04_boxing",
          "duration_s": 0.0,
          "moving_joints": 69,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Tobi",
    "kind": "glb",
    "base": "examples/tobi/",
    "file": "Tobi.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/miruko) — see western-heart intake records",
    "profile": "tobi",
    "tekkenBase": "Hwoarang",
    "notes": "Western Heart fighter Tobi (source model: Miruko). 73-bone re-rig with breast bones (chest jiggle chain live), 6 embedded textures, ~89K tris, embedded clip CMU135_04_boxing. Moves: content/movesets/tobi.json (real WH data, Hwoarang/T3, 698 moves). Pre-fix import: seam-split verts flagged by WH audit — refresh pending.",
    "measured": {
      "verdict": "MOTION_BUT_BROKEN_TIMES",
      "bytes": 4119856,
      "joints": 73,
      "meshes": 11,
      "images": 6,
      "clips": [
        {
          "name": "CMU135_04_boxing",
          "duration_s": 1.2742542819600106e+29,
          "moving_joints": 45,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Menajerii",
    "kind": "glb",
    "base": "examples/menajerii/",
    "file": "Menajerii.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/vixen) — see western-heart intake records",
    "profile": "menajerii",
    "tekkenBase": "Roger Jr.",
    "notes": "Western Heart fighter Menajerii (source model: Vixen). 52-bone rig, 28 meshes, ~403K tris. DEFECT FLAG: 0 embedded textures in current game-loaded file (owner-flagged 2026-10-23: Vixen missing textures fully) — WH fix lane is baking intake textures; refresh pending. Moves: content/movesets/menajerii.json (real WH data, Roger Jr./TTT2).",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 13896480,
      "joints": 52,
      "meshes": 28,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Megami",
    "kind": "glb",
    "base": "examples/megami/",
    "file": "Megami.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/parvati) — see western-heart intake records",
    "profile": "megami",
    "tekkenBase": "Jun Kazama",
    "notes": "Western Heart fighter Megami (source model: Parvati). 52-bone rig, 65 embedded textures, ~311K tris. Meshopt-packed 30.9MB -> 19.5MB (textures/skin preserved, verified parse). Owner flag: clothing textures incomplete in source — WH fix lane; refresh pending. Moves: content/movesets/megami.json (real WH data, Jun Kazama/TTT2).",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 19511148,
      "joints": 52,
      "meshes": 24,
      "images": 65,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Chatur",
    "kind": "glb",
    "base": "examples/chatur/",
    "file": "Chatur.glb",
    "source": "local",
    "license": "SmutBase intake via Western Heart (roster/rahkasa) — see western-heart intake records",
    "profile": "chatur",
    "tekkenBase": "True Ogre",
    "notes": "Western Heart fighter Chatur (source model: Rahkasa, the Oversoul spirit body). 52-bone rig, 5 embedded textures, ~59K tris, heavy-mass physics profile. Moves: content/movesets/chatur.json (real WH data, True Ogre/T3). WH audit verdict on this rig: OK.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 2361776,
      "joints": 52,
      "meshes": 1,
      "images": 5,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Lae'zel",
    "kind": "glb",
    "base": "examples/laezel/",
    "file": "laezel_real.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 (MuscleWomanEnjoyer via SmutBase, page-confirmed 2026-11-02)",
    "profile": "laezel",
    "notes": "On-disk collection, private. Phone GLB laezel_real.glb (4756452 bytes) generated locally in Blender 5.2, served in the repo. Rig: BG3 Female 417 bones. Polys: 25367. Moving: REAL embedded clip, frames 1-501 in blend, demo excerpt 1-150, clay/procedural only (101/119 textures missing, real textures blocked). Served lab: Lab tab > Lae'zel Biomechanics (pulse, breath, fluids, 9 own-build organ proxies cutaway OFF by default, poke draft). Physics: LIVE DEFAULT profile (content/profiles/laezel.json, applied 2026-11-03 per Jay's 'get it all done' order; revert: set profile back to null and restore DRAFT status).",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 4756452,
      "joints": 418,
      "meshes": 2,
      "images": 0,
      "clips": [
        {
          "name": "BG3 Female Rig.001|Scene",
          "duration_s": 5.0,
          "moving_joints": 34,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Jessy 2.0",
    "kind": "glb",
    "base": "examples/jessy/",
    "file": "jessy_phone.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB jessy_phone.glb (15701368 bytes) generated locally in Blender 5.2, served in the repo. Rig: Rigify metarig 104 + rig 525 bones. Polys: 18658. Moving: NOT DONE — 7 actions, all 0 frames. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 15701368,
      "joints": 526,
      "meshes": 8,
      "images": 7,
      "clips": [
        {
          "name": "Esfera_acción.003",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Esfera_acción.008",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Esfera_acción.009",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Esfera_acción.010",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Yeah!-Chan (gal)",
    "kind": "glb",
    "base": "examples/yeahgal/",
    "file": "yeahgal_phone.glb",
    "source": "local",
    "license": "CC0 as reported in Batch E",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB yeahgal_phone.glb (4818840 bytes) generated locally in Blender 5.2, served in the repo. Rig: Yeah-Chan 74 bones. Polys: 13951. Moving: 12-frame action only (AnonRigAction 0-12) — NOT a full clip. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 4818840,
      "joints": 74,
      "meshes": 30,
      "images": 0,
      "clips": [
        {
          "name": "AnonRigAction",
          "duration_s": 1.0,
          "moving_joints": 31,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Spooki",
    "kind": "glb",
    "base": "examples/spooki/",
    "file": "spooki_phone.glb",
    "source": "local",
    "license": "As reported — Bulma retry job, private use only",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB spooki_phone.glb (2706916 bytes) generated locally in Blender 5.2, served in the repo. Rig: Armature 284 bones (measured in /tmp extract, Blender 5.2). Polys: 29081. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 2706916,
      "joints": 284,
      "meshes": 11,
      "images": 1,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Halloween toys (HTST)",
    "kind": "glb",
    "base": "examples/props/",
    "file": "htst_variant2_phone.glb",
    "source": "local",
    "license": "As reported in Batch E",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB htst_variant2_phone.glb (14503888 bytes) generated locally in Blender 5.2, served in the repo. Rig: Armature 9 + ball_gag 53 + condom armatures 2+7. Polys: 38146. Moving: NOT DONE — 0-frame action only. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 14503888,
      "joints": 53,
      "meshes": 14,
      "images": 10,
      "clips": [
        {
          "name": "DildoK2RigAction",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "DildoK2RigAction.002",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "DildoK2RigAction.001",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Overwatch themed plugs (OWTBP)",
    "kind": "glb",
    "base": "examples/props/",
    "file": "owtbp_phone.glb",
    "source": "local",
    "license": "As reported in Batch E",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB owtbp_phone.glb (3364816 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature. Polys: 23087. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 3364816,
      "joints": 0,
      "meshes": 11,
      "images": 14,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Speculum",
    "kind": "glb",
    "base": "examples/props/",
    "file": "speculum_phone.glb",
    "source": "local",
    "license": "CC BY-NC 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB speculum_phone.glb (208928 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature. Polys: 4043. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 208928,
      "joints": 0,
      "meshes": 4,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Fusta",
    "kind": "glb",
    "base": "examples/props/",
    "file": "fusta_phone.glb",
    "source": "local",
    "license": "CC0 1.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB fusta_phone.glb (215720 bytes) generated locally in Blender 5.2, served in the repo. Rig: Armature.006 3 bones. Polys: 3106. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 215720,
      "joints": 3,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "CandyShop candycorn",
    "kind": "glb",
    "base": "examples/props/",
    "file": "candycorn_phone.glb",
    "source": "local",
    "license": "CC BY-NC-SA 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB candycorn_phone.glb (6560 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature. Polys: 86. Moving: NOT DONE — 0 actions. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 6560,
      "joints": 0,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Cum Geometry v3",
    "kind": "glb",
    "base": "examples/props/",
    "file": "cum_geometry_phone.glb",
    "source": "local",
    "license": "CC BY 4.0 as reported",
    "profile": null,
    "notes": "On-disk collection, private. Phone GLB cum_geometry_phone.glb (95532 bytes) generated locally in Blender 5.2, served in the repo. Rig: No armature — Geometry Nodes asset. Polys: 48. Moving: NOT DONE. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 95532,
      "joints": 0,
      "meshes": 2,
      "images": 1,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "UAL Mannequin (Quaternius)",
    "kind": "glb",
    "base": "content/animations/",
    "file": "ual_standard.glb",
    "source": "Quaternius Universal Animation Library (Standard)",
    "license": "CC0 1.0",
    "notes": "Animation clip library character: 46 clips (walk, dance, punch, swim, sit, spells) on a Rigify DEF- rig — see content/animations/ual-clips.json. Retarget source for tools/blender5/autorig; also the auto-rig pipeline's proof asset.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 6671104,
      "joints": 53,
      "meshes": 1,
      "images": 0,
      "clips": [
        {
          "name": "A_TPose",
          "duration_s": 0.167,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Crouch_Fwd_Loop",
          "duration_s": 2.0,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "Crouch_Idle_Loop",
          "duration_s": 2.933,
          "moving_joints": 44,
          "motion": "MOVES"
        },
        {
          "name": "Dance_Loop",
          "duration_s": 1.0,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Death01",
          "duration_s": 2.4,
          "moving_joints": 50,
          "motion": "MOVES"
        },
        {
          "name": "Driving_Loop",
          "duration_s": 1.667,
          "moving_joints": 11,
          "motion": "MOVES"
        },
        {
          "name": "Fixing_Kneeling",
          "duration_s": 5.2,
          "moving_joints": 50,
          "motion": "MOVES"
        },
        {
          "name": "Hit_Chest",
          "duration_s": 0.333,
          "moving_joints": 45,
          "motion": "MOVES"
        },
        {
          "name": "Hit_Head",
          "duration_s": 0.433,
          "moving_joints": 45,
          "motion": "MOVES"
        },
        {
          "name": "Idle_Loop",
          "duration_s": 2.5,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "Idle_Talking_Loop",
          "duration_s": 2.933,
          "moving_joints": 41,
          "motion": "MOVES"
        },
        {
          "name": "Idle_Torch_Loop",
          "duration_s": 1.267,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "Interact",
          "duration_s": 2.0,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Jog_Fwd_Loop",
          "duration_s": 0.933,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Land",
          "duration_s": 1.267,
          "moving_joints": 49,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Loop",
          "duration_s": 2.5,
          "moving_joints": 16,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Start",
          "duration_s": 1.333,
          "moving_joints": 47,
          "motion": "MOVES"
        },
        {
          "name": "PickUp_Table",
          "duration_s": 0.833,
          "moving_joints": 29,
          "motion": "MOVES"
        },
        {
          "name": "Pistol_Aim_Down",
          "duration_s": 0.167,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Pistol_Aim_Neutral",
          "duration_s": 0.167,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Pistol_Aim_Up",
          "duration_s": 0.167,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Pistol_Idle_Loop",
          "duration_s": 1.667,
          "moving_joints": 10,
          "motion": "MOVES"
        },
        {
          "name": "Pistol_Reload",
          "duration_s": 1.667,
          "moving_joints": 34,
          "motion": "MOVES"
        },
        {
          "name": "Pistol_Shoot",
          "duration_s": 0.633,
          "moving_joints": 8,
          "motion": "MOVES"
        },
        {
          "name": "Punch_Cross",
          "duration_s": 1.0,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "Punch_Enter",
          "duration_s": 0.867,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "Punch_Jab",
          "duration_s": 0.867,
          "moving_joints": 16,
          "motion": "MOVES"
        },
        {
          "name": "Push_Loop",
          "duration_s": 2.667,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Roll",
          "duration_s": 1.467,
          "moving_joints": 49,
          "motion": "MOVES"
        },
        {
          "name": "Roll_RM",
          "duration_s": 1.467,
          "moving_joints": 50,
          "motion": "MOVES"
        },
        {
          "name": "Sitting_Enter",
          "duration_s": 1.3,
          "moving_joints": 48,
          "motion": "MOVES"
        },
        {
          "name": "Sitting_Exit",
          "duration_s": 1.033,
          "moving_joints": 48,
          "motion": "MOVES"
        },
        {
          "name": "Sitting_Idle_Loop",
          "duration_s": 1.667,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "Sitting_Talking_Loop",
          "duration_s": 2.933,
          "moving_joints": 39,
          "motion": "MOVES"
        },
        {
          "name": "Spell_Simple_Enter",
          "duration_s": 0.533,
          "moving_joints": 47,
          "motion": "MOVES"
        },
        {
          "name": "Spell_Simple_Exit",
          "duration_s": 0.433,
          "moving_joints": 47,
          "motion": "MOVES"
        },
        {
          "name": "Spell_Simple_Idle_Loop",
          "duration_s": 2.1,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "Spell_Simple_Shoot",
          "duration_s": 0.5,
          "moving_joints": 39,
          "motion": "MOVES"
        },
        {
          "name": "Sprint_Loop",
          "duration_s": 0.667,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Swim_Fwd_Loop",
          "duration_s": 1.333,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Swim_Idle_Loop",
          "duration_s": 3.333,
          "moving_joints": 43,
          "motion": "MOVES"
        },
        {
          "name": "Sword_Attack",
          "duration_s": 1.533,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Sword_Attack_RM",
          "duration_s": 1.533,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "Sword_Idle",
          "duration_s": 1.667,
          "moving_joints": 30,
          "motion": "MOVES"
        },
        {
          "name": "Walk_Formal_Loop",
          "duration_s": 1.333,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Walk_Loop",
          "duration_s": 1.333,
          "moving_joints": 21,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "KayKit Knight",
    "kind": "glb",
    "base": "content/animations/",
    "file": "kaykit_knight.glb",
    "source": "KayKit Character Pack: Adventurers 1.0 (official GitHub mirror KayKit-Game-Assets)",
    "license": "CC0 1.0",
    "notes": "Rigged character with 76 embedded animation clips (melee, ranged, movement, emotes) on the KayKit rig, 41 joints — see content/animations/kaykit-clips.json.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 3659532,
      "joints": 41,
      "meshes": 15,
      "images": 1,
      "clips": [
        {
          "name": "1H_Melee_Attack_Chop",
          "duration_s": 1.067,
          "moving_joints": 20,
          "motion": "MOVES"
        },
        {
          "name": "1H_Melee_Attack_Slice_Diagonal",
          "duration_s": 1.0,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "1H_Melee_Attack_Slice_Horizontal",
          "duration_s": 1.067,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "1H_Melee_Attack_Stab",
          "duration_s": 1.6,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "1H_Ranged_Aiming",
          "duration_s": 1.067,
          "moving_joints": 27,
          "motion": "MOVES"
        },
        {
          "name": "1H_Ranged_Reload",
          "duration_s": 1.167,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "1H_Ranged_Shoot",
          "duration_s": 1.067,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "1H_Ranged_Shooting",
          "duration_s": 1.6,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "2H_Melee_Attack_Chop",
          "duration_s": 1.633,
          "moving_joints": 24,
          "motion": "MOVES"
        },
        {
          "name": "2H_Melee_Attack_Slice",
          "duration_s": 1.1,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "2H_Melee_Attack_Spin",
          "duration_s": 2.4,
          "moving_joints": 25,
          "motion": "MOVES"
        },
        {
          "name": "2H_Melee_Attack_Spinning",
          "duration_s": 0.667,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "2H_Melee_Attack_Stab",
          "duration_s": 1.6,
          "moving_joints": 25,
          "motion": "MOVES"
        },
        {
          "name": "2H_Melee_Idle",
          "duration_s": 1.067,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "2H_Ranged_Aiming",
          "duration_s": 1.6,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "2H_Ranged_Reload",
          "duration_s": 1.6,
          "moving_joints": 14,
          "motion": "MOVES"
        },
        {
          "name": "2H_Ranged_Shoot",
          "duration_s": 1.067,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "2H_Ranged_Shooting",
          "duration_s": 1.067,
          "moving_joints": 20,
          "motion": "MOVES"
        },
        {
          "name": "Block",
          "duration_s": 1.067,
          "moving_joints": 24,
          "motion": "MOVES"
        },
        {
          "name": "Block_Attack",
          "duration_s": 1.067,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Block_Hit",
          "duration_s": 1.067,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Blocking",
          "duration_s": 1.067,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "Cheer",
          "duration_s": 1.667,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Death_A",
          "duration_s": 0.8,
          "moving_joints": 29,
          "motion": "MOVES"
        },
        {
          "name": "Death_A_Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Death_B",
          "duration_s": 2.633,
          "moving_joints": 31,
          "motion": "MOVES"
        },
        {
          "name": "Death_B_Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Dodge_Backward",
          "duration_s": 0.4,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "Dodge_Forward",
          "duration_s": 0.4,
          "moving_joints": 27,
          "motion": "MOVES"
        },
        {
          "name": "Dodge_Left",
          "duration_s": 0.4,
          "moving_joints": 28,
          "motion": "MOVES"
        },
        {
          "name": "Dodge_Right",
          "duration_s": 0.4,
          "moving_joints": 27,
          "motion": "MOVES"
        },
        {
          "name": "Dualwield_Melee_Attack_Chop",
          "duration_s": 1.267,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Dualwield_Melee_Attack_Slice",
          "duration_s": 1.167,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "Dualwield_Melee_Attack_Stab",
          "duration_s": 1.6,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "Hit_A",
          "duration_s": 0.667,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Hit_B",
          "duration_s": 0.867,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Idle",
          "duration_s": 1.067,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "Interact",
          "duration_s": 1.3,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Full_Long",
          "duration_s": 2.333,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Full_Short",
          "duration_s": 1.167,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Idle",
          "duration_s": 1.067,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Land",
          "duration_s": 0.667,
          "moving_joints": 23,
          "motion": "MOVES"
        },
        {
          "name": "Jump_Start",
          "duration_s": 0.6,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Lie_Down",
          "duration_s": 3.0,
          "moving_joints": 31,
          "motion": "MOVES"
        },
        {
          "name": "Lie_Idle",
          "duration_s": 2.667,
          "moving_joints": 15,
          "motion": "MOVES"
        },
        {
          "name": "Lie_Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Lie_StandUp",
          "duration_s": 2.333,
          "moving_joints": 31,
          "motion": "MOVES"
        },
        {
          "name": "PickUp",
          "duration_s": 1.3,
          "moving_joints": 20,
          "motion": "MOVES"
        },
        {
          "name": "Running_A",
          "duration_s": 0.8,
          "moving_joints": 25,
          "motion": "MOVES"
        },
        {
          "name": "Running_B",
          "duration_s": 1.067,
          "moving_joints": 23,
          "motion": "MOVES"
        },
        {
          "name": "Running_Strafe_Left",
          "duration_s": 0.8,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "Running_Strafe_Right",
          "duration_s": 0.8,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "Sit_Chair_Down",
          "duration_s": 0.8,
          "moving_joints": 30,
          "motion": "MOVES"
        },
        {
          "name": "Sit_Chair_Idle",
          "duration_s": 3.6,
          "moving_joints": 11,
          "motion": "MOVES"
        },
        {
          "name": "Sit_Chair_Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Sit_Chair_StandUp",
          "duration_s": 0.8,
          "moving_joints": 31,
          "motion": "MOVES"
        },
        {
          "name": "Sit_Floor_Down",
          "duration_s": 1.0,
          "moving_joints": 28,
          "motion": "MOVES"
        },
        {
          "name": "Sit_Floor_Idle",
          "duration_s": 4.0,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "Sit_Floor_Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Sit_Floor_StandUp",
          "duration_s": 1.133,
          "moving_joints": 29,
          "motion": "MOVES"
        },
        {
          "name": "Spellcast_Long",
          "duration_s": 2.533,
          "moving_joints": 24,
          "motion": "MOVES"
        },
        {
          "name": "Spellcast_Raise",
          "duration_s": 2.1,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Spellcast_Shoot",
          "duration_s": 0.933,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Spellcasting",
          "duration_s": 0.667,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "T-Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Throw",
          "duration_s": 1.367,
          "moving_joints": 25,
          "motion": "MOVES"
        },
        {
          "name": "Unarmed_Idle",
          "duration_s": 1.067,
          "moving_joints": 16,
          "motion": "MOVES"
        },
        {
          "name": "Unarmed_Melee_Attack_Kick",
          "duration_s": 0.933,
          "moving_joints": 23,
          "motion": "MOVES"
        },
        {
          "name": "Unarmed_Melee_Attack_Punch_A",
          "duration_s": 1.467,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Unarmed_Melee_Attack_Punch_B",
          "duration_s": 1.667,
          "moving_joints": 23,
          "motion": "MOVES"
        },
        {
          "name": "Unarmed_Pose",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Use_Item",
          "duration_s": 1.6,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "Walking_A",
          "duration_s": 1.067,
          "moving_joints": 23,
          "motion": "MOVES"
        },
        {
          "name": "Walking_B",
          "duration_s": 1.067,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "Walking_Backwards",
          "duration_s": 1.067,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "Walking_C",
          "duration_s": 1.6,
          "moving_joints": 20,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Business Man (Quaternius)",
    "kind": "glb",
    "base": "content/animations/",
    "file": "business_man.glb",
    "source": "Quaternius Ultimate Modular Men Pack, via Poly Pizza (poly.pizza/m/JFrLIKqvCH)",
    "license": "CC0 1.0",
    "notes": "Modular character: 4 skinned meshes on the shared Quaternius rig, 24 clips (idle/gun/sword/melee/movement) — see content/animations/businessman-clips.json.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 1529248,
      "joints": 62,
      "meshes": 4,
      "images": 0,
      "clips": [
        {
          "name": "CharacterArmature|Death",
          "duration_s": 1.042,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Gun_Shoot",
          "duration_s": 0.583,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|HitRecieve",
          "duration_s": 0.542,
          "moving_joints": 11,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|HitRecieve_2",
          "duration_s": 0.542,
          "moving_joints": 11,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Idle",
          "duration_s": 1.667,
          "moving_joints": 20,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Idle_Gun",
          "duration_s": 1.667,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Idle_Gun_Pointing",
          "duration_s": 1.667,
          "moving_joints": 22,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Idle_Gun_Shoot",
          "duration_s": 0.667,
          "moving_joints": 26,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Idle_Neutral",
          "duration_s": 1.667,
          "moving_joints": 8,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Idle_Sword",
          "duration_s": 1.667,
          "moving_joints": 20,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Interact",
          "duration_s": 1.25,
          "moving_joints": 14,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Kick_Left",
          "duration_s": 0.917,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Kick_Right",
          "duration_s": 0.917,
          "moving_joints": 19,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Punch_Left",
          "duration_s": 0.833,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Punch_Right",
          "duration_s": 0.833,
          "moving_joints": 17,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Roll",
          "duration_s": 1.333,
          "moving_joints": 34,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Run",
          "duration_s": 0.792,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Run_Back",
          "duration_s": 0.833,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Run_Left",
          "duration_s": 0.792,
          "moving_joints": 16,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Run_Right",
          "duration_s": 0.792,
          "moving_joints": 16,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Run_Shoot",
          "duration_s": 0.833,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Sword_Slash",
          "duration_s": 1.0,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Walk",
          "duration_s": 1.333,
          "moving_joints": 21,
          "motion": "MOVES"
        },
        {
          "name": "CharacterArmature|Wave",
          "duration_s": 1.667,
          "moving_joints": 20,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "base": "examples/essi/",
    "file": "Essi.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (BigGreen (World of Vaira) via SmutBase)",
    "name": "Essi",
    "notes": "Bottom-heavy elf (World of Vaira). 542-bone dual rig, 271 shape keys in source, ~157K tris. Intake test brief: hip/thigh spring fit at high soft-tissue mass, jester outfit cloth chains. Physics profile: content/profiles/essi.json.",
    "profile": "essi",
    "source": "local",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 12701728,
      "joints": 501,
      "meshes": 16,
      "images": 11,
      "clips": [
        {
          "name": "00_A_RIG_MiruAction",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/poppy/",
    "file": "Poppy.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (BigGreen via SmutBase)",
    "name": "Poppy",
    "notes": "FAN MODEL — League of Legends yordle character (BigGreen); NOT a World of Vaira original. Light/petite contrast case vs Essi: low-mass spring profile. 465-bone rig, 308 shape keys in source, ~134K tris. Physics profile: content/profiles/poppy.json.",
    "profile": "poppy",
    "source": "local",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 11290196,
      "joints": 425,
      "meshes": 20,
      "images": 17,
      "clips": [
        {
          "name": "000_RIG_PoppyAction",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/qhala/",
    "file": "Qhala.glb",
    "kind": "glb",
    "license": "CC BY-NC-SA 4.0 (OC by ratherdevious; geometry by petruz; Blender upgrade by AnnoAD; original rig by Sir Gynn — via SmutBase)",
    "name": "Qhala",
    "notes": "Serpentine cobra-girl: non-humanoid ragdoll + long-chain spring case. Source rig 2,237 bones (control+deform) — GLB ships the deform rig only. 136 shape keys (thicc, belly size, waist slim), ~58K tris. Physics profile: content/profiles/qhala.json.",
    "profile": "qhala",
    "source": "local",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 3531852,
      "joints": 1463,
      "meshes": 8,
      "images": 10,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/orn/",
    "file": "Orn.glb",
    "kind": "glb",
    "license": "Beerware License (BigGreen (World of Vaira) via SmutBase)",
    "name": "O'rn",
    "notes": "Largest/heaviest build of the intake ten: high-mass ragdoll, collision impulse + joint-limit stress case. 482 bones (460 body + 22 cape), 78 shape keys in source, ~43K tris. Physics profile: content/profiles/orn.json.",
    "profile": "orn",
    "source": "local",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 20017256,
      "joints": 460,
      "meshes": 15,
      "images": 35,
      "clips": [
        {
          "name": "000_HorsemannAction",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/mrsmith/",
    "file": "MrSmith.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (Schlong Whisperer via SmutBase)",
    "name": "MrSmith",
    "notes": "Slim/lean older male. 677 bones (609 deform + 68 metarig), 142 DAZ-style corrective morphs, ~563K tris; source textures fully external, packed at conversion. Physics profile: content/profiles/mrsmith.json.",
    "profile": "mrsmith",
    "source": "local",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 10661612,
      "joints": 609,
      "meshes": 17,
      "images": 25,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/kirillvolkov/",
    "file": "KirillVolkov.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (ArtherArts3D via SmutBase)",
    "name": "KirillVolkov",
    "notes": "Muscular male. 742-bone single rig, 10 shape keys, ~285K tris. Physics profile: content/profiles/kirillvolkov.json.",
    "profile": "kirillvolkov",
    "source": "local",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 7741220,
      "joints": 743,
      "meshes": 18,
      "images": 19,
      "clips": [
        {
          "name": "rigAction",
          "duration_s": 12690.33,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/baigo/",
    "file": "Baigo.glb",
    "kind": "glb",
    "license": "CC BY 4.0 (Baigo via SmutBase)",
    "name": "Baigo",
    "notes": "Large/stocky male. 651-bone rig, 18 shape keys, ~451K tris. Physics profile: content/profiles/baigo.json.",
    "profile": "baigo",
    "source": "local",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 6794744,
      "joints": 651,
      "meshes": 22,
      "images": 9,
      "clips": [
        {
          "name": "rigAction",
          "duration_s": 0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/lestya/",
    "file": "Lestya.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (pchelkashART; character: boogieman931 — via SmutBase)",
    "name": "Lestya",
    "notes": "Tall/athletic female (206 cm). 779-bone rig, 3 shape keys, ~65K tris; only model of the ten with real multi-frame actions in source (kept in the GLB). Physics profile: content/profiles/lestya.json.",
    "profile": "lestya",
    "source": "local",
    "measured": {
      "verdict": "MOTION_BUT_BROKEN_TIMES",
      "bytes": 3785300,
      "joints": 779,
      "meshes": 14,
      "images": 9,
      "clips": [
        {
          "name": "rig_anus",
          "duration_s": 12690.33,
          "moving_joints": 779,
          "motion": "MOVES"
        },
        {
          "name": "rig_blink_bot",
          "duration_s": 3.67573895453828e+27,
          "moving_joints": 779,
          "motion": "MOVES"
        },
        {
          "name": "rig_blink_top",
          "duration_s": 1.7914180374195548e+28,
          "moving_joints": 779,
          "motion": "MOVES"
        },
        {
          "name": "rig_fist",
          "duration_s": 2.31140307236946e+38,
          "moving_joints": 779,
          "motion": "MOVES"
        },
        {
          "name": "rig_vag",
          "duration_s": 2.5687817591963255e+19,
          "moving_joints": 779,
          "motion": "MOVES"
        },
        {
          "name": "shoes",
          "duration_s": 1.8027443755773044e+38,
          "moving_joints": 779,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/biofemale/",
    "file": "BioFemale.glb",
    "kind": "glb",
    "license": "CC BY 4.0 (SultryRenders via SmutBase)",
    "name": "BioFemale",
    "notes": "SultryRenders Halloween Bio Female — heavy/curvy female, undead/monster design. Genesis 8 Female + Rigify (869 bones), 423 DAZ HD morphs, ~41K tris; source textures fully external, packed at conversion. Physics profile: content/profiles/biofemale.json.",
    "profile": "biofemale",
    "source": "local",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 10248792,
      "joints": 246,
      "meshes": 2,
      "images": 21,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/succubus/",
    "file": "Succubus.glb",
    "kind": "glb",
    "license": "CC BY-NC-ND 4.0 (3dnsfwartist via SmutBase)",
    "name": "Succubus",
    "notes": "Monster/demon female, color-changeable. 586 bones (557 body + 17 tail + 12 wings), 331 shape keys, ~206K tris, 94 source images. Physics profile: content/profiles/succubus.json.",
    "profile": "succubus",
    "source": "local",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 12078648,
      "joints": 557,
      "meshes": 26,
      "images": 58,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "base": "examples/piranha-plant/",
    "file": "PiranhaPlant.glb",
    "kind": "glb",
    "license": "CC BY-SA 4.0 — model by dododragon56 (SmutBase project ced0a6f6-033c-4783-8dcb-565cd74c2fcd); owner hand-pick 2026-11-02. Credit: @dododragon56 per the in-file README.",
    "name": "Piranha Plant",
    "notes": "Humanoid Piranha Plant girl (Mario fan character) by dododragon56. Auto-Rig Pro rig pruned to a 117-bone deform skeleton and renamed to the PWA humanoid map (22/22 canonical core bones matched; fingers: thumb + middle only — the source rig has 2-finger cartoon hands). 11 of the 22 packed source textures embedded (the other 11 belong to the alternate outfits/accessories not shipped). 20 of the ~40 source shape keys kept (Body 16 + Head/Panties/Top; the rest lived on dropped accessory meshes). Head petals are real deform bones (spring on the profile's hair chain). Animations baked in: FlipMocap (retarget of the owner's flip-video mocap, ~/workspace/mocap-flip/flip.bvh; world-delta retarget verified <=0.1 deg per-bone against the source) + UAL_Idle / UAL_Walk (Quaternius Universal Animation Library, CC0, retargeted). Executor fixes during treatment (documented in treat.py + treat report): pruned-bone vertex weights consolidated onto kept bones, hierarchy rebuilt semantically, shoe weights moved from toe bones to feet. Source extras NOT in this GLB (kept in the intake .blend): alternate outfits (bunny suit, latex set, slingkini, sporty alt pieces), piercings and adult accessory meshes, the second teeth version, Warp Pipe prop, and the Blender-only control panel / widget shapes.",
    "profile": "piranha-plant",
    "source": "local",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 20382992,
      "joints": 117,
      "meshes": 10,
      "images": 11,
      "clips": [
        {
          "name": "FlipMocap",
          "duration_s": 21.375,
          "moving_joints": 20,
          "motion": "MOVES"
        },
        {
          "name": "UAL_Idle",
          "duration_s": 2.5,
          "moving_joints": 18,
          "motion": "MOVES"
        },
        {
          "name": "UAL_Walk",
          "duration_s": 1.333,
          "moving_joints": 22,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "GoldenThumbs",
    "kind": "glb",
    "base": "examples/goldenthumbs/",
    "file": "goldenthumbs_phone_clip.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone clip landed 2026-11-03 (876,948 B, verified live). 2 meshes (CharacterMesh 1,306 verts), 706-joint rig, AUTHORED_step_sway_loop frames 1-85, 0 images/textures in this clip — base mesh only, textures not in this file.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 876948,
      "joints": 706,
      "meshes": 2,
      "images": 0,
      "clips": [
        {
          "name": "AUTHORED_step_sway_loop",
          "duration_s": 2.833,
          "moving_joints": 85,
          "motion": "MOVES"
        },
        {
          "name": "EmptyAction",
          "duration_s": 1.033,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Studio Female",
    "kind": "glb",
    "base": "examples/studio-female/",
    "file": "studio_female_clip.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone clip landed 2026-11-03 (3,531,488 B, verified live). 3 meshes (GEO-body_female_realistic 42,340 verts + eyes), 706-joint rig, AUTHORED_step_sway_loop frames 1-85, 0 images/textures in this clip.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 3531488,
      "joints": 706,
      "meshes": 3,
      "images": 0,
      "clips": [
        {
          "name": "AUTHORED_step_sway_loop",
          "duration_s": 2.833,
          "moving_joints": 85,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Build-A-Bod Female",
    "kind": "glb",
    "base": "examples/buildabod/",
    "file": "buildabod_phone_clip.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone clip landed 2026-11-03 (1,682,040 B, verified live). 1 mesh (G3F 23,890 verts), 174-joint armature, AUTHORED_step_sway_loop frames 1-85, 0 materials/images in this clip.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 1682040,
      "joints": 174,
      "meshes": 1,
      "images": 0,
      "clips": [
        {
          "name": "AUTHORED_step_sway_loop",
          "duration_s": 2.833,
          "moving_joints": 17,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Wolf womens",
    "kind": "glb",
    "base": "examples/wolf-womens/",
    "file": "wolf_womens_phone.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (3,342,616 B, verified live). 24 meshes, 8 images, AUTHORED_idle_60 header, 0 skins / 33 nodes / 1 channel in this file — NOT counted as a skinned clip; a skinned clip for the women's version is still owed.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 3342616,
      "joints": 0,
      "meshes": 24,
      "images": 8,
      "clips": [
        {
          "name": "AUTHORED_idle_60",
          "duration_s": 2.5,
          "moving_joints": 1,
          "motion": "BARELY"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Wolf werewolf",
    "kind": "glb",
    "base": "examples/wolf-werewolf/",
    "file": "wolf_werewolf_phone.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (6,650,388 B, verified live). 1 mesh, 8 images, 1 skin, AUTHORED_idle_60.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 6650388,
      "joints": 707,
      "meshes": 1,
      "images": 8,
      "clips": [
        {
          "name": "AUTHORED_idle_60",
          "duration_s": 2.5,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Yeah boy",
    "kind": "glb",
    "base": "examples/yeahboy/",
    "file": "yeahboy_phone.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (5,439,332 B, verified live). Existing male — keep only, do not add more males. 31 meshes, 0 images, 1 anim in this file.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 5439332,
      "joints": 74,
      "meshes": 31,
      "images": 0,
      "clips": [
        {
          "name": "AnonRigAction",
          "duration_s": 1.0,
          "moving_joints": 31,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Town square lot",
    "kind": "glb",
    "base": "examples/environments/",
    "file": "town-square-lot.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "notes": "Environment landed 2026-11-03 (83,720 B, verified live). 23 meshes, 0 images, 0 anims. Town square lot from menus v4 work — an environment, not a character.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 83720,
      "joints": 0,
      "meshes": 23,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "AnalHook",
    "kind": "glb",
    "base": "examples/props/",
    "file": "AnalHook_phone.glb",
    "source": "local",
    "license": "CC BY-SA 4.0 as reported (crute via Toybox)",
    "profile": null,
    "notes": "Phone file landed 2026-11-03 (47,460 B, verified live, commit 463e02c7). 1 mesh, 1 material, 0 images, 1 anim, 1 skin. Source AnalHook_V1.0.0.blend, Hook + armature only, widgets removed.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 47460,
      "joints": 3,
      "meshes": 1,
      "images": 0,
      "clips": [
        {
          "name": "ArmatureAction",
          "duration_s": 2.25,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Adri",
    "kind": "glb",
    "base": "examples/adri/",
    "file": "Adri.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (85,331,312 B). 1 mesh, 20 images, 1 anim. Favorite.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 85331312,
      "joints": 727,
      "meshes": 1,
      "images": 20,
      "clips": [
        {
          "name": "AUTHORED_idle_60",
          "duration_s": 2.5,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Kiriko",
    "kind": "glb",
    "base": "examples/kiriko/",
    "file": "Kiriko.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (27,063,092 B, meshopt). 4 meshes, 14 images, 0 anims. Favorite, original (SultryRenders).",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 27063092,
      "joints": 246,
      "meshes": 4,
      "images": 14,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Kiriko full",
    "kind": "glb",
    "base": "examples/kiriko/",
    "file": "Kiriko_full.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (39,333,284 B, full textured alternate). 4 meshes, 14 images, 0 anims. Favorite, original.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 39333284,
      "joints": 246,
      "meshes": 4,
      "images": 14,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Qhala complete",
    "kind": "glb",
    "base": "examples/qhala/",
    "file": "Qhala_complete.glb",
    "source": "local",
    "license": "CC BY-NC-SA 4.0 (OC by ratherdevious; geometry by petruz; Blender upgrade by AnnoAD; original rig by Sir Gynn — via SmutBase)",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (30,880,812 B). 8 meshes, 10 images, 3 anims. Complete version; distinct file from the already-served examples/qhala/Qhala.glb, which it does not overwrite. Favorite.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 30880812,
      "joints": 1463,
      "meshes": 8,
      "images": 10,
      "clips": [
        {
          "name": "QHala_AUTHORED_LIFE_v01",
          "duration_s": 6.0,
          "moving_joints": 226,
          "motion": "MOVES"
        },
        {
          "name": "QHala_AUTHORED_LIFE_lash_shapekeys",
          "duration_s": 6.0,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "QHala_AUTHORED_LIFE_head_shapekeys",
          "duration_s": 6.0,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Daldri",
    "kind": "glb",
    "base": "examples/daldri/",
    "file": "Daldri.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (31,740,268 B, static). 31 meshes, 13 images, 0 anims. Favorite.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 31740268,
      "joints": 1047,
      "meshes": 31,
      "images": 13,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Astra",
    "kind": "glb",
    "base": "examples/astra/",
    "file": "Astra.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (29,632,116 B). 21 meshes, 1 image, 4 anims.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 29632116,
      "joints": 1099,
      "meshes": 21,
      "images": 1,
      "clips": [
        {
          "name": "Armature_Astra",
          "duration_s": 0.367,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "Armature_Astra.001",
          "duration_s": 0.867,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "PoseLib",
          "duration_s": 0.083,
          "moving_joints": 274,
          "motion": "MOVES"
        },
        {
          "name": "TOBI_u_1_2_WHtimed",
          "duration_s": 1.0,
          "moving_joints": 128,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Rahkasa",
    "kind": "glb",
    "base": "examples/rahkasa/",
    "file": "Rahkasa.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (51,012,464 B). 2 meshes, 7 images, 0 anims.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 51012464,
      "joints": 975,
      "meshes": 2,
      "images": 7,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Milking machine v1.03",
    "kind": "glb",
    "base": "examples/props/",
    "file": "milking_machine_v1.03.glb",
    "source": "local",
    "license": "Licence not recorded in repo records — see source record; do not assume a licence",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (26,242,976 B). 26 meshes, 7 images, 0 anims. A prop, not a character.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 26242976,
      "joints": 38,
      "meshes": 26,
      "images": 7,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Conduit",
    "kind": "glb",
    "base": "examples/conduit/",
    "file": "Conduit.glb",
    "source": "local",
    "license": "CC BY 4.0 (lacoux3d)",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (44,804,972 B). 10 meshes, 44 images, 0 anims. WORKING version: recovery-job export, textures reduced to max 1024 px, source shape keys not baked; finished 100% version still owed. Favorite.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 44804972,
      "joints": 663,
      "meshes": 10,
      "images": 44,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Melanie Hazelton",
    "kind": "glb",
    "base": "examples/melanie/",
    "file": "Melanie.glb",
    "source": "local",
    "license": "CC BY-NC-ND 4.0",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (80,391,596 B). 41 meshes, 64 images, 1 anim. WORKING version: recovery-job export, textures scaled to 512 px, source shape keys not baked; finished 100% version still owed. Favorite.",
    "measured": {
      "verdict": "HAS_REAL_MOTION",
      "bytes": 80391596,
      "joints": 436,
      "meshes": 41,
      "images": 64,
      "clips": [
        {
          "name": "LBF RIGAction",
          "duration_s": 4.25,
          "moving_joints": 145,
          "motion": "MOVES"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Kasumi",
    "kind": "glb",
    "base": "examples/kasumi/",
    "file": "Kasumi.glb",
    "source": "local",
    "license": "CC BY-NC 4.0",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (45,008,308 B). 68 meshes, 110 images, 0 anims. WORKING version: recovery-job export, morphs not baked; finished 100% version still owed. Favorite.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 45008308,
      "joints": 875,
      "meshes": 68,
      "images": 110,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "Chun-li Summer",
    "kind": "glb",
    "base": "examples/chunli-summer/",
    "file": "ChunliSummer.glb",
    "source": "local",
    "license": "CC BY 4.0 (lacoux3d)",
    "profile": null,
    "deviceOnly": false,
    "notes": "Phone file landed 2026-11-04 (18,728,556 B). 13 meshes, 26 images, 0 anims. WORKING version: recovery-job export, morphs not baked; finished 100% version still owed. Summer version only, never Thick. Favorite.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 18728556,
      "joints": 670,
      "meshes": 13,
      "images": 26,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "ArmChair_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "ArmChair_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 768184,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "GothicBed_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "GothicBed_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 1154248,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Rockingchair_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "Rockingchair_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 803788,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Sofa_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "Sofa_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 516996,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "antique_ceramic_vase_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "antique_ceramic_vase_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 524936,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "barrel_03",
    "kind": "glb",
    "base": "content/props/",
    "file": "barrel_03.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 573188,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "bedDouble",
    "kind": "glb",
    "base": "content/props/",
    "file": "bedDouble.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 23368,
      "joints": 0,
      "meshes": 4,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "bleach_bottle",
    "kind": "glb",
    "base": "content/props/",
    "file": "bleach_bottle.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 1267596,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "bookcaseOpen",
    "kind": "glb",
    "base": "content/props/",
    "file": "bookcaseOpen.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 18020,
      "joints": 0,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "brass_vase_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "brass_vase_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 841260,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "ceramic_vase_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "ceramic_vase_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 417476,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "chair",
    "kind": "glb",
    "base": "content/props/",
    "file": "chair.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 10756,
      "joints": 0,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "dining_chair_02",
    "kind": "glb",
    "base": "content/props/",
    "file": "dining_chair_02.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 920096,
      "joints": 0,
      "meshes": 1,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "dining_table",
    "kind": "glb",
    "base": "content/props/",
    "file": "dining_table.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 2282336,
      "joints": 0,
      "meshes": 2,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "lampRoundTable",
    "kind": "glb",
    "base": "content/props/",
    "file": "lampRoundTable.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 6604,
      "joints": 0,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "throw_pillows_01",
    "kind": "glb",
    "base": "content/props/",
    "file": "throw_pillows_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 1192668,
      "joints": 0,
      "meshes": 2,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "large_castle_door",
    "kind": "glb",
    "base": "content/scenes/pieces/",
    "file": "large_castle_door.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 3268624,
      "joints": 0,
      "meshes": 3,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "modular_chainlink_fence",
    "kind": "glb",
    "base": "content/scenes/pieces/",
    "file": "modular_chainlink_fence.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 7274868,
      "joints": 0,
      "meshes": 20,
      "images": 6,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "outdoor_table_chair_set_01",
    "kind": "glb",
    "base": "content/scenes/pieces/",
    "file": "outdoor_table_chair_set_01.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 1239832,
      "joints": 0,
      "meshes": 3,
      "images": 6,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "BaseballBat_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "BaseballBat_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 11300208,
      "joints": 0,
      "meshes": 2,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "BenWa_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "BenWa_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 53448,
      "joints": 45,
      "meshes": 2,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "CokeBottle_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "CokeBottle_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 129816,
      "joints": 3,
      "meshes": 4,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "CokeCan_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "CokeCan_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 81520,
      "joints": 3,
      "meshes": 1,
      "images": 1,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Corncob_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "Corncob_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "STATIC_PROP",
      "bytes": 171016,
      "joints": 0,
      "meshes": 2,
      "images": 1,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "DoggyDong_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "DoggyDong_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 317124,
      "joints": 49,
      "meshes": 1,
      "images": 1,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "DoubleEnder_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "DoubleEnder_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 71200,
      "joints": 51,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "FloorDildo_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "FloorDildo_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 146500,
      "joints": 59,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py",
      "fix": "WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard"
    }
  },
  {
    "name": "HairBrush_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "HairBrush_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 50136,
      "joints": 1,
      "meshes": 1,
      "images": 0,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "HorseDilder_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "HorseDilder_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 98200,
      "joints": 14,
      "meshes": 1,
      "images": 0,
      "clips": [
        {
          "name": "ArmatureAction",
          "duration_s": 6.75,
          "moving_joints": 0,
          "motion": "FROZEN"
        },
        {
          "name": "PoseLib",
          "duration_s": 0.083,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "LubeTube_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "LubeTube_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 173580,
      "joints": 4,
      "meshes": 2,
      "images": 1,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "MagicWand_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "MagicWand_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "FROZEN_CLIPS",
      "bytes": 74592,
      "joints": 5,
      "meshes": 2,
      "images": 0,
      "clips": [
        {
          "name": "ArmatureAction",
          "duration_s": 0.042,
          "moving_joints": 0,
          "motion": "FROZEN"
        }
      ],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  },
  {
    "name": "Sharpie_phone",
    "kind": "glb",
    "base": "examples/toys/",
    "file": "Sharpie_phone.glb",
    "source": "local",
    "category": "prop",
    "license": "see folder notes / docs (not restated here)",
    "notes": "Prop added to catalog 2026-11-05 from disk measurement.",
    "measured": {
      "verdict": "NO_CLIPS",
      "bytes": 602056,
      "joints": 3,
      "meshes": 2,
      "images": 3,
      "clips": [],
      "measured": "2026-11-05 tools/roster/measure_glb.py"
    }
  }
];
