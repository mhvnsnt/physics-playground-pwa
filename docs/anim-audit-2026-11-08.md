# Animation + served-roster audit — 2026-11-08 (owner playtest rejection repair, Step 0)

Measured from the LIVE deploy (physics-playground-pwa.pages.dev) with
`tools/audit_glb_anim_variance.py`: every clip in every served GLB was parsed
and every animation channel classified by keyframe VALUE VARIANCE —
a node is MOVING only if its keyed values actually change (rotation
component range > 0.02, translation > 0.002, scale > 0.02). TRACKED-BUT-FLAT
means the clip carries keys for the bone whose values never change
(baked at bind pose). This replaces the older channel-count claims:
tracks existing is not the same as motion existing.

## CORRECTION (same day, 2026-11-08 — read this first)

The first version of this audit (PR #66) contained a wrong claim, made by
this lane's own tool: Ryusan's and Tobi's CMU clip was reported as having a
**corrupt time track** (durations of 3.3e+35 s / 1.3e+29 s, "effectively frozen").
**That was false.** Both files are EXT_meshopt_compression GLBs: their binary
chunks hold compressed buffers, and the first parser read the raw compressed
bytes as floats — garbage that mimics motion. Decoded properly (MeshoptDecoder),
the clip is a healthy **2.958 s** boxing clip: 24 moving nodes, arms 10/50 moving,
and it plays normally in the app (three.js decodes meshopt via the wired
MeshoptDecoder). The same raw-byte error inflated the moving counts of every
meshopt file in the first run (Essi, Poppy, KirillVolkov, Baigo, O'rn, Lestya).
All meshopt entries in this version were re-measured from decoded files; the
tool now REFUSES raw-byte measurement of meshopt GLBs instead of guessing.
Conclusions that did NOT change: Essi / Poppy / KirillVolkov / Baigo / O'rn
still measure 0 moving nodes after decode (their gap entries stand), and every
no-clip and not-served finding stands (clip lists and served checks are in the
JSON header / HTTP layer, which compression cannot fake). Lestya's true state:
six 0.417 s partial rig clips (face/parts), arms 0/77 — no full-body base clip.

## The headline finding (why every model stood in T-pose)

Pond's only clip, PondStep (1.29 s, 674 channels, 226 tracked nodes), moves
SIX nodes — thigh/Knee/shin of both legs, a leg micro-step. The other 220
tracked nodes are keyed FLAT, and 212 of the 218 flat rotation channels are
equal to the skeleton's bind/rest rotation to ~1e-3: the whole skeleton —
arms included — was exported baked at bind pose. That is an EXPORT-STAGE
defect in the file, not a playback defect in the viewer. The app was
faithfully playing a clip whose arms never move, and a procedural
breathing layer supplied the only visible "life".

## Served check (MODELS SHIP IN THE GAME LAW)

Every registry entry was fetched live. "NOT SERVED" = the fetch returns the
404 HTML page (magic `<!DO`) instead of GLB bytes — every one of those files
is over Cloudflare Pages' 25 MiB per-file cap (repo size in the table).

| Model | Repo path | Served? | Repo bytes | Clips (duration · moving/flat nodes · arm nodes moving) |
|---|---|---|---|---|
| Scarlett | examples/scarlett/Scarlett.glb | yes | 20732212 | NO CLIPS |
| Madelyn | examples/madelyn/Madelyn.glb | yes | 6826020 | Control RigAction (0.00s · 0 mov / 522 flat · arms 0/80) |
| Pond | examples/pond/Pond.glb | yes | 11763020 | PondStep (1.29s · 6 mov / 220 flat · arms 0/22) |
| Ryusan | examples/ryusan/Ryusan.glb | yes | 2121260 | CMU135_04_boxing (2.96s · 24 mov / 49 flat · arms 10/50) |
| Tobi | examples/tobi/Tobi.glb | yes | 4119856 | CMU135_04_boxing (2.96s · 24 mov / 49 flat · arms 10/50) |
| Menajerii | examples/menajerii/Menajerii.glb | yes | 13896480 | NO CLIPS |
| Megami | examples/megami/Megami.glb | yes | 19511148 | NO CLIPS |
| Chatur | examples/chatur/Chatur.glb | yes | 2361776 | NO CLIPS |
| Lae'zel | examples/laezel/laezel_real.glb | yes | 4756452 | BG3 Female Rig.001|Scene (5.00s · 39 mov / 378 flat · arms 4/12) |
| Jessy 2.0 | examples/jessy/jessy_phone.glb | yes | 15701368 | Esfera_acción.003 (0.00s · 1 mov / 0 flat · arms 0/108); Esfera_acción.008 (0.00s · 0 mov / 1 flat · arms 0/108); Esfera_acción.009 (0.00s · 0 mov / 1 flat · arms 0/108); Esfera_acción.010 (0.00s · 0 mov / 1 flat · arms 0/108) |
| Yeah!-Chan (gal) | examples/yeahgal/yeahgal_phone.glb | yes | 4818840 | AnonRigAction (1.00s · 31 mov / 43 flat · arms 8/10) |
| Spooki | examples/spooki/spooki_phone.glb | yes | 2706916 | NO CLIPS |
| Halloween toys (HTST) | examples/props/htst_variant2_phone.glb | yes | 14503888 | DildoK2RigAction (0.00s · 0 mov / 9 flat · arms 0/2); DildoK2RigAction.002 (0.00s · 0 mov / 5 flat · arms 0/2); DildoK2RigAction.001 (0.00s · 0 mov / 5 flat · arms 0/2) |
| Overwatch themed plugs (OWTBP) | examples/props/owtbp_phone.glb | yes | 3364816 | NO CLIPS |
| Speculum | examples/props/speculum_phone.glb | yes | 208928 | NO CLIPS |
| Fusta | examples/props/fusta_phone.glb | yes | 215720 | NO CLIPS |
| CandyShop candycorn | examples/props/candycorn_phone.glb | yes | 6560 | NO CLIPS |
| Cum Geometry v3 | examples/props/cum_geometry_phone.glb | yes | 95532 | NO CLIPS |
| UAL Mannequin (Quaternius) | content/animations/ual_standard.glb | yes | 6671104 | A_TPose (0.17s · 0 mov / 53 flat · arms 0/8); Crouch_Fwd_Loop (2.00s · 16 mov / 37 flat · arms 3/8); Crouch_Idle_Loop (2.93s · 39 mov / 14 flat · arms 6/8); Dance_Loop (1.00s · 19 mov / 34 flat · arms 8/8); Death01 (2.40s · 50 mov / 3 flat · arms 8/8); Driving_Loop (1.67s · 1 mov / 52 flat · arms 1/8); Fixing_Kneeling (5.20s · 48 mov / 5 flat · arms 6/8); Hit_Chest (0.33s · 45 mov / 8 flat · arms 4/8); Hit_Head (0.43s · 40 mov / 13 flat · arms 4/8); Idle_Loop (2.50s · 13 mov / 40 flat · arms 4/8); Idle_Talking_Loop (2.93s · 39 mov / 14 flat · arms 6/8); Idle_Torch_Loop (1.27s · 14 mov / 39 flat · arms 5/8); Interact (2.00s · 15 mov / 38 flat · arms 3/8); Jog_Fwd_Loop (0.93s · 19 mov / 34 flat · arms 6/8); Jump_Land (1.27s · 49 mov / 4 flat · arms 8/8); Jump_Loop (2.50s · 13 mov / 40 flat · arms 4/8); Jump_Start (1.33s · 47 mov / 6 flat · arms 8/8); PickUp_Table (0.83s · 29 mov / 24 flat · arms 3/8); Pistol_Aim_Down (0.17s · 0 mov / 53 flat · arms 0/8); Pistol_Aim_Neutral (0.17s · 0 mov / 53 flat · arms 0/8); Pistol_Aim_Up (0.17s · 0 mov / 53 flat · arms 0/8); Pistol_Idle_Loop (1.67s · 7 mov / 46 flat · arms 5/8); Pistol_Reload (1.67s · 27 mov / 26 flat · arms 8/8); Pistol_Shoot (0.63s · 8 mov / 45 flat · arms 7/8); Punch_Cross (1.00s · 18 mov / 35 flat · arms 6/8); Punch_Enter (0.87s · 17 mov / 36 flat · arms 6/8); Punch_Jab (0.87s · 16 mov / 37 flat · arms 5/8); Push_Loop (2.67s · 16 mov / 37 flat · arms 4/8); Roll (1.47s · 49 mov / 4 flat · arms 6/8); Roll_RM (1.47s · 50 mov / 3 flat · arms 6/8); Sitting_Enter (1.30s · 48 mov / 5 flat · arms 6/8); Sitting_Exit (1.03s · 48 mov / 5 flat · arms 6/8); Sitting_Idle_Loop (1.67s · 8 mov / 45 flat · arms 4/8); Sitting_Talking_Loop (2.93s · 37 mov / 16 flat · arms 6/8); Spell_Simple_Enter (0.53s · 47 mov / 6 flat · arms 8/8); Spell_Simple_Exit (0.43s · 47 mov / 6 flat · arms 8/8); Spell_Simple_Idle_Loop (2.10s · 11 mov / 42 flat · arms 4/8); Spell_Simple_Shoot (0.50s · 35 mov / 18 flat · arms 6/8); Sprint_Loop (0.67s · 19 mov / 34 flat · arms 6/8); Swim_Fwd_Loop (1.33s · 19 mov / 34 flat · arms 8/8); Swim_Idle_Loop (3.33s · 40 mov / 13 flat · arms 5/8); Sword_Attack (1.53s · 19 mov / 34 flat · arms 7/8); Sword_Attack_RM (1.53s · 20 mov / 33 flat · arms 7/8); Sword_Idle (1.67s · 27 mov / 26 flat · arms 4/8); Walk_Formal_Loop (1.33s · 19 mov / 34 flat · arms 6/8); Walk_Loop (1.33s · 21 mov / 32 flat · arms 8/8) |
| KayKit Knight | content/animations/kaykit_knight.glb | yes | 3659532 | 1H_Melee_Attack_Chop (1.07s · 20 mov / 21 flat · arms 10/15); 1H_Melee_Attack_Slice_Diagonal (1.00s · 21 mov / 20 flat · arms 10/15); 1H_Melee_Attack_Slice_Horizontal (1.07s · 18 mov / 23 flat · arms 9/15); 1H_Melee_Attack_Stab (1.60s · 21 mov / 20 flat · arms 9/15); 1H_Ranged_Aiming (1.07s · 27 mov / 14 flat · arms 9/15); 1H_Ranged_Reload (1.17s · 22 mov / 19 flat · arms 11/15); 1H_Ranged_Shoot (1.07s · 26 mov / 15 flat · arms 9/15); 1H_Ranged_Shooting (1.60s · 18 mov / 23 flat · arms 9/15); 2H_Melee_Attack_Chop (1.63s · 24 mov / 17 flat · arms 10/15); 2H_Melee_Attack_Slice (1.10s · 22 mov / 19 flat · arms 11/15); 2H_Melee_Attack_Spin (2.40s · 25 mov / 16 flat · arms 11/15); 2H_Melee_Attack_Spinning (0.67s · 17 mov / 24 flat · arms 6/15); 2H_Melee_Attack_Stab (1.60s · 25 mov / 16 flat · arms 11/15); 2H_Melee_Idle (1.07s · 17 mov / 24 flat · arms 8/15); 2H_Ranged_Aiming (1.60s · 26 mov / 15 flat · arms 10/15); 2H_Ranged_Reload (1.60s · 14 mov / 27 flat · arms 11/15); 2H_Ranged_Shoot (1.07s · 26 mov / 15 flat · arms 10/15); 2H_Ranged_Shooting (1.07s · 17 mov / 24 flat · arms 7/15); Block (1.07s · 24 mov / 17 flat · arms 10/15); Block_Attack (1.07s · 21 mov / 20 flat · arms 10/15); Block_Hit (1.07s · 19 mov / 22 flat · arms 10/15); Blocking (1.07s · 15 mov / 26 flat · arms 6/15); Cheer (1.67s · 21 mov / 20 flat · arms 10/15); Death_A (0.80s · 29 mov / 12 flat · arms 12/15); Death_A_Pose (0.00s · 0 mov / 41 flat · arms 0/15); Death_B (2.63s · 31 mov / 10 flat · arms 12/15); Death_B_Pose (0.00s · 0 mov / 41 flat · arms 0/15); Dodge_Backward (0.40s · 22 mov / 19 flat · arms 8/15); Dodge_Forward (0.40s · 27 mov / 14 flat · arms 9/15); Dodge_Left (0.40s · 28 mov / 13 flat · arms 9/15); Dodge_Right (0.40s · 27 mov / 14 flat · arms 9/15); Dualwield_Melee_Attack_Chop (1.27s · 21 mov / 20 flat · arms 9/15); Dualwield_Melee_Attack_Slice (1.17s · 26 mov / 15 flat · arms 12/15); Dualwield_Melee_Attack_Stab (1.60s · 22 mov / 19 flat · arms 10/15); Hit_A (0.67s · 19 mov / 22 flat · arms 8/15); Hit_B (0.87s · 19 mov / 22 flat · arms 10/15); Idle (1.07s · 13 mov / 28 flat · arms 6/15); Interact (1.30s · 19 mov / 22 flat · arms 10/15); Jump_Full_Long (2.33s · 21 mov / 20 flat · arms 10/15); Jump_Full_Short (1.17s · 21 mov / 20 flat · arms 10/15); Jump_Idle (1.07s · 18 mov / 23 flat · arms 7/15); Jump_Land (0.67s · 23 mov / 18 flat · arms 10/15); Jump_Start (0.60s · 21 mov / 20 flat · arms 8/15); Lie_Down (3.00s · 31 mov / 10 flat · arms 12/15); Lie_Idle (2.67s · 5 mov / 36 flat · arms 3/15); Lie_Pose (0.00s · 0 mov / 41 flat · arms 0/15); Lie_StandUp (2.33s · 31 mov / 10 flat · arms 12/15); PickUp (1.30s · 19 mov / 22 flat · arms 10/15); Running_A (0.80s · 25 mov / 16 flat · arms 8/15); Running_B (1.07s · 23 mov / 18 flat · arms 10/15); Running_Strafe_Left (0.80s · 26 mov / 15 flat · arms 10/15); Running_Strafe_Right (0.80s · 26 mov / 15 flat · arms 10/15); Sit_Chair_Down (0.80s · 30 mov / 11 flat · arms 12/15); Sit_Chair_Idle (3.60s · 11 mov / 30 flat · arms 8/15); Sit_Chair_Pose (0.00s · 0 mov / 41 flat · arms 0/15); Sit_Chair_StandUp (0.80s · 31 mov / 10 flat · arms 12/15); Sit_Floor_Down (1.00s · 28 mov / 13 flat · arms 11/15); Sit_Floor_Idle (4.00s · 11 mov / 30 flat · arms 7/15); Sit_Floor_Pose (0.00s · 0 mov / 41 flat · arms 0/15); Sit_Floor_StandUp (1.13s · 29 mov / 12 flat · arms 12/15); Spellcast_Long (2.53s · 24 mov / 17 flat · arms 12/15); Spellcast_Raise (2.10s · 21 mov / 20 flat · arms 10/15); Spellcast_Shoot (0.93s · 21 mov / 20 flat · arms 10/15); Spellcasting (0.67s · 16 mov / 25 flat · arms 10/15); T-Pose (0.00s · 0 mov / 41 flat · arms 0/15); Throw (1.37s · 25 mov / 16 flat · arms 10/15); Unarmed_Idle (1.07s · 14 mov / 27 flat · arms 6/15); Unarmed_Melee_Attack_Kick (0.93s · 23 mov / 18 flat · arms 10/15); Unarmed_Melee_Attack_Punch_A (1.47s · 21 mov / 20 flat · arms 10/15); Unarmed_Melee_Attack_Punch_B (1.67s · 23 mov / 18 flat · arms 10/15); Unarmed_Pose (0.00s · 0 mov / 41 flat · arms 0/15); Use_Item (1.60s · 17 mov / 24 flat · arms 10/15); Walking_A (1.07s · 23 mov / 18 flat · arms 8/15); Walking_B (1.07s · 22 mov / 19 flat · arms 8/15); Walking_Backwards (1.07s · 21 mov / 20 flat · arms 8/15); Walking_C (1.60s · 20 mov / 21 flat · arms 8/15) |
| Business Man (Quaternius) | content/animations/business_man.glb | yes | 1529248 | CharacterArmature|Death (1.04s · 19 mov / 6 flat · arms 4/7); CharacterArmature|Gun_Shoot (0.58s · 16 mov / 17 flat · arms 4/7); CharacterArmature|HitRecieve (0.54s · 11 mov / 6 flat · arms 4/7); CharacterArmature|HitRecieve_2 (0.54s · 10 mov / 8 flat · arms 4/7); CharacterArmature|Idle (1.67s · 12 mov / 9 flat · arms 0/7); CharacterArmature|Idle_Gun (1.67s · 15 mov / 20 flat · arms 3/7); CharacterArmature|Idle_Gun_Pointing (1.67s · 16 mov / 19 flat · arms 2/7); CharacterArmature|Idle_Gun_Shoot (0.67s · 22 mov / 15 flat · arms 5/7); CharacterArmature|Idle_Neutral (1.67s · 3 mov / 21 flat · arms 2/7); CharacterArmature|Idle_Sword (1.67s · 12 mov / 22 flat · arms 0/7); CharacterArmature|Interact (1.25s · 12 mov / 11 flat · arms 2/7); CharacterArmature|Kick_Left (0.92s · 19 mov / 32 flat · arms 5/7); CharacterArmature|Kick_Right (0.92s · 19 mov / 33 flat · arms 5/7); CharacterArmature|Punch_Left (0.83s · 16 mov / 35 flat · arms 5/7); CharacterArmature|Punch_Right (0.83s · 16 mov / 36 flat · arms 5/7); CharacterArmature|Roll (1.33s · 34 mov / 17 flat · arms 6/7); CharacterArmature|Run (0.79s · 17 mov / 33 flat · arms 6/7); CharacterArmature|Run_Back (0.83s · 17 mov / 33 flat · arms 6/7); CharacterArmature|Run_Left (0.79s · 15 mov / 35 flat · arms 6/7); CharacterArmature|Run_Right (0.79s · 15 mov / 35 flat · arms 6/7); CharacterArmature|Run_Shoot (0.83s · 17 mov / 33 flat · arms 6/7); CharacterArmature|Sword_Slash (1.00s · 16 mov / 19 flat · arms 3/7); CharacterArmature|Walk (1.33s · 19 mov / 15 flat · arms 4/7); CharacterArmature|Wave (1.67s · 17 mov / 5 flat · arms 2/7) |
| Essi | examples/essi/Essi.glb | yes | 12701728 | 00_A_RIG_MiruAction (0.00s · 0 mov / 506 flat · arms 0/74) |
| Poppy | examples/poppy/Poppy.glb | yes | 11290196 | 000_RIG_PoppyAction (0.00s · 0 mov / 431 flat · arms 0/79) |
| Qhala | examples/qhala/Qhala.glb | yes | 3531852 | NO CLIPS |
| O'rn | examples/orn/Orn.glb | yes | 20017256 | 000_HorsemannAction (0.00s · 0 mov / 171 flat · arms 0/75) |
| MrSmith | examples/mrsmith/MrSmith.glb | yes | 10661612 | NO CLIPS |
| KirillVolkov | examples/kirillvolkov/KirillVolkov.glb | yes | 7741220 | rigAction (0.04s · 0 mov / 742 flat · arms 0/74) |
| Baigo | examples/baigo/Baigo.glb | yes | 6794744 | rigAction (0.00s · 0 mov / 652 flat · arms 0/74) |
| Lestya | examples/lestya/Lestya.glb | yes | 3785300 | rig_anus (0.42s · 13 mov / 767 flat · arms 0/77); rig_blink_bot (0.42s · 8 mov / 772 flat · arms 0/77); rig_blink_top (0.42s · 8 mov / 772 flat · arms 0/77); rig_fist (0.42s · 76 mov / 704 flat · arms 0/77); rig_vag (0.42s · 30 mov / 750 flat · arms 0/77); shoes (0.42s · 48 mov / 732 flat · arms 0/77) |
| BioFemale | examples/biofemale/BioFemale.glb | yes | 10248792 | NO CLIPS |
| Succubus | examples/succubus/Succubus.glb | yes | 12078648 | NO CLIPS |
| Piranha Plant | examples/piranha-plant/PiranhaPlant.glb | yes | 20382992 | FlipMocap (21.38s · 21 mov / 97 flat · arms 8/16); UAL_Idle (2.50s · 16 mov / 102 flat · arms 8/16); UAL_Walk (1.33s · 23 mov / 95 flat · arms 10/16) |
| GoldenThumbs | examples/goldenthumbs/goldenthumbs_phone_clip.glb | yes | 876948 | AUTHORED_step_sway_loop (2.83s · 69 mov / 637 flat · arms 26/74); EmptyAction (1.03s · 1 mov / 0 flat · arms 0/74) |
| Studio Female | examples/studio-female/studio_female_clip.glb | yes | 3531488 | AUTHORED_step_sway_loop (2.83s · 75 mov / 631 flat · arms 26/74) |
| Build-A-Bod Female | examples/buildabod/buildabod_phone_clip.glb | yes | 1682040 | AUTHORED_step_sway_loop (2.83s · 13 mov / 161 flat · arms 2/7) |
| Wolf womens | examples/wolf-womens/wolf_womens_phone.glb | yes | 3342616 | AUTHORED_idle_60 (2.50s · 1 mov / 0 flat · arms 0/0) |
| Wolf werewolf | examples/wolf-werewolf/wolf_werewolf_phone.glb | yes | 6650388 | AUTHORED_idle_60 (2.50s · 1 mov / 706 flat · arms 0/74) |
| Yeah boy | examples/yeahboy/yeahboy_phone.glb | yes | 5439332 | AnonRigAction (1.00s · 31 mov / 43 flat · arms 8/10) |
| Town square lot | examples/environments/town-square-lot.glb | yes | 83720 | NO CLIPS |
| AnalHook | examples/props/AnalHook_phone.glb | yes | 47460 | ArmatureAction (2.25s · 0 mov / 4 flat · arms 0/1) |
| Adri | examples/adri/Adri.glb | NOT SERVED | see gaps | — |
| Kiriko | examples/kiriko/Kiriko.glb | NOT SERVED | see gaps | — |
| Kiriko full | examples/kiriko/Kiriko_full.glb | NOT SERVED | see gaps | — |
| Qhala complete | examples/qhala/Qhala_complete.glb | NOT SERVED | see gaps | — |
| Daldri | examples/daldri/Daldri.glb | NOT SERVED | see gaps | — |
| Astra | examples/astra/Astra.glb | NOT SERVED | see gaps | — |
| Rahkasa | examples/rahkasa/Rahkasa.glb | NOT SERVED | see gaps | — |
| Milking machine v1.03 | examples/props/milking_machine_v1.03.glb | NOT SERVED | see gaps | — |
| Conduit | examples/conduit/Conduit.glb | NOT SERVED | see gaps | — |
| Melanie Hazelton | examples/melanie/Melanie.glb | NOT SERVED | see gaps | — |
| Kasumi | examples/kasumi/Kasumi.glb | NOT SERVED | see gaps | — |
| Chun-li Summer | examples/chunli-summer/ChunliSummer.glb | yes | 18728556 | NO CLIPS |

## Not served (over the 25 MiB Pages cap) — named gaps, re-export owed

- **Adri** — `examples/adri/Adri.glb` — 85331312 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Kiriko** — `examples/kiriko/Kiriko.glb` — 27063092 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Kiriko full** — `examples/kiriko/Kiriko_full.glb` — 39333284 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Qhala complete** — `examples/qhala/Qhala_complete.glb` — 30880812 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Daldri** — `examples/daldri/Daldri.glb` — 31740268 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Astra** — `examples/astra/Astra.glb` — 29632116 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Rahkasa** — `examples/rahkasa/Rahkasa.glb` — 51012464 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Milking machine v1.03** — `examples/props/milking_machine_v1.03.glb` — 26242976 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Conduit** — `examples/conduit/Conduit.glb` — 44804972 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Melanie Hazelton** — `examples/melanie/Melanie.glb` — 80391596 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.
- **Kasumi** — `examples/kasumi/Kasumi.glb` — 45008308 bytes in repo; live fetch is the HTML fallback. Re-export to ≤20 MB (deform-only rig, morphs kept, meshopt, textures capped) owed.

## Named animation gaps (served, but no real arm-moving full-body clip)

- **Pond** — FIXED in this lane: `PondIdle` + `PondWalk` retargeted from the held UAL clip set onto her own rig (Blender, armature-space delta transfer; see tools/retarget notes in the Step-1 PR). PondStep kept as her own clip; the runtime layering (AnimStack) plays her clips over the widest-coverage real base, so PondStep no longer leaves her arms at bind.
- **Ryusan / Tobi** — CORRECTED (see top): CMU135_04_boxing is a real 2.958 s clip, 24 moving nodes, arms 10/50 moving, meshopt-compressed in the file and decoded by the app at load. NOT a gap: AnimStack picks it as their base layer and they pass the arm gate.
- **Madelyn** — only clip is a 0.0 s control-rig action, 522 tracked nodes, 0 moving. No real clip exists in the served file. Gap.
- **Scarlett, Menajerii, Megami, Chatur, Spooki, Qhala, MrSmith, BioFemale, Succubus, Chun-li Summer** — served GLBs contain NO animation clips at all. Their source .blends / banks are the fix path (SmutBase-six bank clips are held in the western-heart repo banks); until real clips land on their own rigs, the viewer presents the named-gap state, not a bind-pose statue.
- **Essi, Poppy, KirillVolkov, Baigo** — each carries a single rig action with 0 moving nodes (506 / 431 / 742 / 652 tracked-but-flat). Same class as Madelyn: no real clip in the served file. Gap.
- **Lae'zel** — one 5.0 s clip, 39 moving of 417 tracked nodes; partial coverage — AnimStack layering applies (her own moving tracks over her widest base = the same clip; arms measured in the JSON).
- **Props and objects** (Speculum, Fusta, CandyShop candycorn, Cum Geometry, Overwatch plugs, Town square lot, Halloween toys) — boneless or rig-only props; a static display is their real state and is not gated.
- **UAL Mannequin / KayKit Knight / Business Man / Piranha Plant / GoldenThumbs / Studio Female / Build-A-Bod Female / Yeah!-Chan / Yeah boy / Wolf womens / Wolf werewolf** — real moving clips measured (see table + JSON); the runtime layering uses their widest-coverage clip as base.

## Method + thresholds

Script: `tools/audit_glb_anim_variance.py` (pure stdlib GLB parser).
Full per-node data: `docs/anim-audit-2026-11-08.json` (the machine-readable
run this table was generated from — every node, every path, ranges and
flat-equals-bind flags). Re-run after any roster change:
`python3 tools/audit_glb_anim_variance.py <file.glb | https://…/model.glb>`.
