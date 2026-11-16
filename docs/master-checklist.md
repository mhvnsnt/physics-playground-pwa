# Master Checklist — Physique Lab to 100%
Date: 2026-11-02. Repo: mhvnsnt/physics-playground-pwa (Physique Lab).
Status key: DONE = landed + run/tested. PARTIAL = code/doc/spec exists,
something still unrun, unmerged, untested, or blocked. BLOCKED = cannot
proceed without Jay, a sign-in, a download, or a machine.
NOTHING here is called 100% unless it was actually run/tested — a plan,
a list, or a Node test on a procedural stand-in is not a real-model test.

## Boundary, stated plainly (Jay's own instruction, kept)
- Disc games and Steam games: PATTERNS ONLY. Owning a game, or having its
  files in a repo, does NOT transfer ownership of its code, binaries,
  meshes, textures, or animations, and personal, non-commercial,
  non-published use does NOT make copying them into another project
  lawful. Rebranding them as "proprietary to our stuff" does not change
  that. NO game file extraction into Physique Lab: no GTA/RDR2/Sims/
  Cyberpunk/Legion/Saints Row/Yakuza/Fallout/Skyrim/inZOI/Def Jam/
  WrestleMania/Tekken-derived files, no leaked-material files.
- Lawful instead: Lyra sample code (Unreal-only licence, Unreal lane
  only), Jay's own code, open-licensed code, public docs/patterns,
  official mod tools INSIDE the original game, own-build equivalents.
- Commercial paid/closed sources (Virt-A-Mate, Koikatsu game files,
  Honey Select 2, LoversLab/Nexus packs): patterns only, never files.
- Suggested physics profiles are NEVER auto-applied; Jay confirms per
  character in a lab preview first.
- Visual proof = real model, real animation, movement — not text charts,
  not stand-ins presented as real models.

## A. Repo landings so far (verified commits)
| Item | Status | Evidence |
|---|---|---|
| Gesture / VR demo + wiring doc | DONE (doc/demo landed; real-model merge owed) | commit bbd4579d279297887bf75f3fbd5ef9ef60a70beb — lab/gesture-vr-demo.html, docs/gesture-vr-wiring.md. Stand-in only, never phone-tested. |
| Full-stack adult 10 wiring doc | DONE (doc landed; stubs NOT RUN) | commit d3da2d068131d7250a014b6b7b8e06a9bd2e52a8 — docs/fullstack-adult-10-wiring.md. Companion stubs in ~/workspace/fullstack-adult-10/ (bone map, jiggle chains, VRM converter, haptics opt-in) NOT landed to served lab. |
| Physics / sandbox / kinetic catalog | DONE (doc landed) | commit 074a91e7f83b343cffc7d0cba6d7c8093da8cde3 — docs/physics-sandbox-kinetic-pullin.md. Finding: rod/funnel already in lab/lab-funnel.js; no repo literally named kinetic sandbox/rod/funnel/sultuff. |
| Stub audit + Unreal/Aura plan | DONE (docs landed) | commit 248720688bdab12a9ff86f1e83dff016cc7a928e — docs/physique-lab-stub-audit.md (28 items), docs/unreal-aura-wiring-plan.md. Audit correction: Western Heart six ARE in examples/; earlier HTML check was a deploy problem. |
| Pull-in 1–6 | PARTIAL (code+Node tests landed; integration owed) | commit 25904d31be4af9c5bf1c7934feaaf5ab971eb753 — local/pullin/ (touch, funnel/rod sim, ragdoll helpers, WH canonical map + tests), docs/pullin-*. Item 5 Blender: values verified, Wiggle 2 simulation NOT verified in 5.2. Item 6 Unreal: reference only. Merge into real lab + phone test + real-model test still owed for every code item. |
| Finish-everything run 1 | PARTIAL (code/docs landed; models NOT landed) | commit 2b191aba87a26eb50c8cc01e2ee8bc20000e7fbc — tools/blender5/inspect_export.py, tools/intake_check.py, lab/video-viewer-lab.html, local/life-sim/clock-needs.js, docs/ik-retarget-map.json, README.md, .gitignore, docs/finish-everything-status.md. Astra measured (see §F); GoldenThumbs unrigged; phone version NOT verified; model GLBs NOT landed. |
| NSFW physics animation library | PARTIAL (doc verified in repo; no clip tested) | File verified in repo docs/nsfw-physics-animation-library.md (SHA adc8fdaa, commit hash not recorded in this task) + staged local/animation/reaction-clips.json + prototype-real-table.md. LIST ONLY — no clip has a test log on a real model. |

## B. Aura + Unreal
| Item | Status | Blocker / next step |
|---|---|---|
| Aura AI sign-in | DONE (sign-in only) | Signed in 2026-11-02 as fmmg.mars@gmail.com via Google, Free Plan expiring Nov 16, Aura 1.2.4. NO installer downloaded, NO Unreal project changed, NO Aura work ever shown. |
| Aura actually used / wired | BLOCKED | Aura has NO Linux installer (docs: Unreal-Windows, Unreal-Windows (Fab), macOS only; Windows UE 5.4–5.8, macOS Apple Silicon UE 5.7–5.8 only). Needs: a Windows (or Mac) machine + Aura installer run there. This Linux VM cannot run it. |
| Unreal Engine, most recent | PARTIAL | Most recent is 5.8. Engine fork CONFIRMED: mhvnsnt/UnrealEngine, release branch. No Editor build on this VM (18+ GiB binaries, 7.7 GB RAM tight, not attempted). |
| Unreal game project (.uproject) | BLOCKED | Engine fork ≠ game project. Game name still missing. Lyra-pattern skeleton exists (~/workspace/lyra-pattern/, ~/workspace/lyra-mobile-project-skeleton/ with PhysiqueLabMobile.uproject) — skeleton only, NOT a built project. |
| Linux Unreal | PARTIAL | Official Linux binaries + source build exist (unrealengine.com/en-US/linux, Setup.sh, GenerateProjectFiles). Not attempted here; Legendary CLI route documented in ~/workspace/lyra-linux-fix.md for Lyra Content (own Epic account only). |

## C. Lyra Starter Game (full UI flow, mobile-optimized, our game on top)
| Item | Status | Blocker / next step |
|---|---|---|
| Lyra repo found | DONE (found, not built) | mhvnsnt/Lyra, fork, public, UE 5.3, real Content/ (Audio, Characters, Environments, Weapons, UI, Input, Effects, GameplayEffects, System, Tools, B_LyraGameInstance, B_LyraGameMode). Licence: "UE-Only Content — Licensed for Use Only with Unreal Engine-based Products" — Unreal lane ONLY, never copied into the PWA. |
| Lyra code in engine fork | PARTIAL | mhvnsnt/UnrealEngine Samples/Games/Lyra/ has Lyra.uproject (5,695 bytes), Config, Source — but NO Content/ (by Epic design, must come from Launcher/Fab). |
| Lyra version decision | BLOCKED | Use mhvnsnt/Lyra as-is on UE 5.3, OR upgrade to 5.8? Do NOT mix 5.3 Content with a 5.8 engine. Jay to decide (standing rule says most recent = 5.8, but 5.3 as-is is safer/faster). |
| Full Lyra UI flow, mobile-optimized, our game on top | PARTIAL (spec/skeleton, not built) | Job running: boot, loading, main menu, settings, mode select (Expanse/Convolution pattern), character select (Manny/Quinn pattern → character wheel), HUD, pause, end-of-match — each mapped to Physique Lab (Models/Lab/Library/World, Fight/Lab/Life-sim/World modes), touch-sized, virtual joystick, phone presets. Editor run + Lyra Content claim still owed. |
| Lyra Content claim | BLOCKED | Epic/Fab claim if not already in Jay's library; Epic sign-in is Jay's step, never a password in chat. |

## D. Top 3 (Unreal+Lyra, Blender, Physique Lab PWA)
| Item | Status | Blocker / next step |
|---|---|---|
| Unreal+Lyra pattern | PARTIAL | See §B/§C. Prep only. |
| Blender ecosystem | PARTIAL | Blender 5.2.0 LTS verified live. Rigify 159-bone metarig → 706-bone rig works but UNFITTED (1.98 m rig vs 1.317 m mesh, weights wrong: 160 groups, 16 non-empty). Wiggle 2 values 800→60 / 3.0→0.4 verified, but tip motion 0.0 m in 5.2 headless (KeyError + NaN) — simulation NOT verified; Blender 4.x fallback documented, untested. MPFB NOT installed (268 MB zip = system assets only, no add-on code) — no MPFB character generated. Exports experimental only (FBX bloated, GLB clean but unfitted). |
| Physique Lab PWA merged lab | PARTIAL | Merged lab built + Node-tested (pendulum f=2.013 Hz, settle 1.77 s, under-damped hard-fails >5 s; 2 bugs fixed), Western Heart GLB by repo path (Chatur verified: examples/chatur/Chatur.glb, 2,361,776 bytes). NOT rendered, NO GLB bone jiggle (headless chains only), NO pose tracking. Land only after phone serving-path test. |

## E. Extra 3 (other themes/directions)
| Item | Status | Blocker / next step |
|---|---|---|
| A. Mixamo animations | PARTIAL (list/map) | 27 clip types (10 life-sim, 7 social/dance, 10 work/play) mapped to 21 canonical jobs. NO clip downloaded/tested. Jay's step: Adobe ID sign-in, download P0 clips one at a time, retarget per clip on a real model. |
| B. Yarn Spinner + Smart Objects life-sim | PARTIAL (skeleton) | Dialogue file, subset runner (not full Yarn), chair Smart Object (find→claim→sit→release), tests pass. Yarn ONLY, no Ink. Sit values are skeleton values, not measured. Real Yarn runtime, Unreal Smart Object subsystem, save/load, bed/desk/TV objects NOT done. |
| C. MediaPipe Pose/Face + VRM capture | PARTIAL (mapping/skeleton) | 33 pose landmarks → 21 jobs, 52 blendshapes → ARKit-52 1:1, VRM spring bones → jiggle starting values only. On-device WASM only, no cloud, no face upload, no camera opened, no .task downloaded. Live capture blocked on camera permission + user-fetched .task files. |

## F. 5 other open things
| Item | Status | Blocker / next step |
|---|---|---|
| 1. Godot 4 + Vital.sandbox | PARTIAL (job running) | Godot MIT, Vital.sandbox open (not adult out of the box, patterns only). Phone prototype lane — verify in ~/workspace/five-other/godot/. |
| 2. Khronos glTF (Validator + Meshopt + Draco) | PARTIAL (job running) | MeshoptDecoder already vendored, validator staged. End-to-end before/after size + load test on a real GLB still owed. See ~/workspace/five-other/gltf/. |
| 3. Rapier + XPBD standalone module | PARTIAL (job running) | Solver contract + Node test on procedural blob owed. See ~/workspace/five-other/rapier/. |
| 4. ffmpeg + yt-dlp + MediaPipe video pipeline | PARTIAL (job running) | No gated download claimed. Test on local synthetic video only; real user video still needed (phone file or public non-gated clip). See ~/workspace/five-other/video/. |
| 5. Save/load + test harness | PARTIAL (job running) | Roster/save schema + 5 visual tests runner owed. See ~/workspace/five-other/save-test/. |

## G. Character wheel living world
| Item | Status | Blocker / next step |
|---|---|---|
| Design (wheel, living NPCs, roster/save, world base) | PARTIAL (design done, code owed) | ~/workspace/character-wheel-living-world.md. Wheel: hold 250 ms, drag/tilt, release to switch, ~0.8 s camera fly, list fallback. Living NPCs: clock-needs (5 needs, schedule blocks, critical <25 overrides), off-screen tick 2×/s near, 1×/5 s far, NO despawn. Roster schema physique-lab.roster-save/1, jiggle_confirmed=false until Jay confirms. World v1: house/rooms + outdoor, Smart Objects (bed, shower, kitchen, chair/sofa, stage, desk, mirror, doors) with queuing. |
| 1. Lyra movement retarget | PARTIAL | Bone maps exist, not applied to a real model in Unreal or phone lab, not measured. |
| 2. Wheel UI + switch camera | PARTIAL | Spec + touch module exist (see §L), not merged into real lab or phone-tested with 2+ real characters. |
| 3. Persistent living-NPC system | PARTIAL | clock-needs tested as module, not integrated with real characters / Smart Object use / 3+ switches. |
| 4. Roster / save code | BLOCKED | Schema done, code + restore rules + roster screen still to build. Save/load confirmed missing in stub audit. |
| 5. World base geometry | PARTIAL | Level spec done, geometry / placement / walk-to paths not built; Lyra Content not assumed present. |

## H. NSFW physics animations (real reactions, not generic loops)
| Item | Status | Blocker / next step |
|---|---|---|
| Sourced list | PARTIAL (list only) | SmutBase 12 animation-capable rows (embedded clip lists NOT verified; pages could not be re-read, not bypassed), Sketchfab 8 rows (download BLOCKED on sign-in), Mixamo 14 reaction bases (search terms, not guaranteed filenames, generic non-adult — primary motion only, physics overlay required). |
| Prototype → real table | PARTIAL (table done) | 9 rows: Western Heart 2,079 fight moves, ragdoll-wrestler drills, M-Hero helpers, funnel/rod, jiggle/softbody, Wiggle 2, gesture demo, face, life-sim prototype — each with its real-version step. |
| Own-build reactions R01–R15 | PARTIAL (spec done, NO test log) | Physics-only definitions (trigger → primary 21 jobs → secondary chains + XPBD squash → test freq ±20% / amp ±25% / settle ±30%). Build order R01–R10 first. First real test owed: R01 tap poke on a real model, measured, Jay-confirmed. |
| Astra animated GLB (local) | PARTIAL (file exists, unverified) | real-model-demo/astra_animated.glb (29 MB) exists on disk; clip name, source, and retarget method NOT verified — do not cite it as a wired animation. |

## I. Models, props, environments (intake, favorites first)
| Item | Status | Blocker / next step |
|---|---|---|
| Astra (foxxo7D, SmutBase) | PARTIAL (measured, not wired) | Via Blender 5.2: main armature 1,099 bones / 1,413 total, body 16,188 verts / 32,314 tris, full 54,379 / 86,900, GLB 17 MB, 23 meshes, 3 skins, 0 ANIMATIONS. Phone version NOT verified (decimate 0.5 ran >5 min, stopped); honest phone path = body-mesh-only 32,314 tris. Moving test needs a retargeted clip. Model GLB NOT landed (no animation/profile/confirm). |
| GoldenThumbs Feminine Humanoid base | PARTIAL (measured, NOT rigged) | 623 verts / 1,218 tris, 0 bones, GLB 915 KB. Base mesh only. |
| Primaries 1–3 local | PARTIAL | MPFB system-assets zip 268 MB (verified zip, addon NOT installed), Blender Studio bundle zip 49 MB, GoldenThumbs .blend 596 KB — all local, not a public repo. MPFB generation NOT done. |
| SmutBase 13 pre-approved | BLOCKED (downloads running/failed) | Download-all-13 job running; local verified files so far: Jessy ~27 MB, Build-A-Bod ~4.2 MB, Adri ~325 MB, Kiriko Blacked ~199 MB, Astra ~14 MB. Qhala + Kiriko/Lily size/licence discrepancies flagged, verify before download. |
| Batch 3 (Videl first, Da'ree second) | BLOCKED (CDN failed) | Retry FAILED 2026-11-02 17:00 (45 min): Videl 102.15 MB NA timeout + Europe unavailable/overwhelmed; Da'ree 278.27 MB CDN timeouts; remaining 8 not attempted. Next: single-file retry, Videl first, after CDN clears, NOT in parallel. |
| Melanie-like 4 (Astra, Lifeline, Sheva, Bangalore) | BLOCKED (browser failed) | Browser task ended on renderer failure; NO files verified as downloaded/wired from that run. Retry single-file after other downloads clear. |
| Batch 1 (7 new, Amethyst) | BLOCKED (user decision owed) | Amethyst (OctoStash, 139.93 MB) NOT downloaded, NOT verified; NA server unavailable, Europe mirror gave no file receipt. Jay asked twice: retry Amethyst alone, or leave batch 1 paused? No answer yet. |
| Replacement 4, Bulma+proportions 10, anime/Overwatch/pop/Nicole, Angel-like, areola/body-type research, shape study | BLOCKED (jobs running/queued) | Lists delivered for replacement 4 + Bulma+proportions 10; downloads running/queued. Anime/Overwatch/pop/Nicole search+download running, no list yet. Areola/body-type + shape study + Angel Fernandez search queued, no results yet. Angel-like tall Amazonian search queued. |
| Props (65 listed) + environments (10 SmutBase) | BLOCKED | Lists done, wiring 0%. Starter OBJs are geometry only (192/320, 224/384, 224/384 verts/faces) — NOT finished props, NOT rigged, NOT physics-tested. SmutBase download clicks never verified — test a small file first. |
| Sketchfab set (4 bases + Wolf + Nicki + Megan) | BLOCKED (sign-in/captcha) | All downloads blocked at sign-in. Wolf rig correction: Jay has used it in Prisma 3D and it works; Sketchfab "Rigged: No" viewer field does NOT describe the Blender armature — do not flag Wolf as unrigged again. |
| TeraBox share 1 + share 2 | BLOCKED (login) | Share 1: 4 files (Ch44_nonPBR.fbx, femrefstylized2.glb, marie-bikini-cryptia.zip, yukigatr-full-hd.zip), sizes/contents/licences NOT shown, total 301.4 MB reported by browser, blocked on TeraBox login. Share 2: exactly ONE file, the-wolf-rig-blender-womens-version-porn.zip, size NOT shown, blocked on TeraBox Google sign-in (job running, secure card in chat). |
| Daz 3D lane | BLOCKED (login) | Daz login REJECTED for fmmg.mars@gmail.com (Google login is NOT a Daz login). Account NOT created, no installer downloaded, nothing bought. Jay: enter correct Daz login in Secure Vault or confirm registering a new account. Genesis 8/9 Starter Essentials verified free without sign-in; Daz to Unreal price conflict ($0 vs $39.99 Fab listing — verify at checkout, do not pay on stale listing). |
| BlendSwap anthro (primary 10) | BLOCKED (sign-in) | Download requires BlendSwap sign-in, not bypassed. |

## J. Steam library + disc games
| Item | Status | Blocker / next step |
|---|---|---|
| Steam library check | PARTIAL (browser job running) | Browser task started 2026-11-02 ~17:15: library NAMES only, no downloads/extractions. Sign-in via browser saved login or secure card; if it stops at sign-in, Jay completes it in the browser. Result NOT yet delivered. |
| Disc games (10 named) | PARTIAL (user-stated, patterns only) | Jay says he owns ALL 10 (GTA V, RDR2, Sims 4, Cyberpunk 2077, Watch Dogs Legion, Saints Row, Yakuza Like a Dragon, Fallout 4, Skyrim SE, inZOI) — user-stated, NOT independently verified. He clarified: NOT all 10 on Steam; some disc-owned, some in Steam library. Patterns from these games only (see Boundary) — NO file extraction, NO binaries/code in Physique Lab. |
| Western Heart + GRE repos | PARTIAL (audit done, GRE = 0) | ~/workspace/gre-westernheart-audit.md: NO repo named GRE, no reverse/teardown/extract repo by name (48 public repos checked). Wireable: Western-Heart skeleton/retarget data, move-table data as re-implemented, face spec, blend-physics-playground Wiggle 2 + recipe, Lyra Unreal-lane pattern. NOT wireable: Def Jam ISO, WrestleMania XIX mod, cn-gigaleak (leaked-material claim, unverified), torbox-range-runner as content, any Tekken-derived file in Western-Heart, any commercial game file wherever found. Steam: 0 audited in that task (browser required). |

## K. Aura + Unreal + Lyra + Steam + disc games — combined scope (Jay's latest instruction)
| Item | Status | Blocker / next step |
|---|---|---|
| "Do everything I've been saying" — all teardowns, file inclusions, Steam, disc games | PARTIAL (all lawful parts running; game-file extraction REFUSED) | Teardowns done as docs/patterns: stub audit, physics catalog, full-stack 10, gap audit (71 rows: 60 have / 67 need-to-wire / 58 missing-gap entries), teardown-top3 (16 COVERED / 27 PARTIAL / 28 NOT COVERED), gap-to-100 audit, character wheel, animation library, Lyra fix, GRE audit. "File inclusions" are LIMITED to: Jay's own code, open-licensed code, Lyra Unreal-lane pattern, SmutBase models under their per-creator licences, and docs/data. NO commercial game files are included, for the Boundary reasons above. |
| Video viewer / watcher | PARTIAL | Viewer built (local video only, requestVideoFrameCallback, physics-notes/1, syntax PASS, pose tracking NOT done). Watcher/downloader code 0% in repo. Facebook reel test FAILED (yt-dlp "Cannot parse data", no file, no motion data — do not fake it). First real test still needed: phone file, public non-gated clip, or synthetic clip. |
| Life-sim wiring | PARTIAL | Plan + wiring order delivered, clock-needs module tested PASS (web-lab only, not Unreal town). Dialogue: Yarn Spinner chosen, NOT Ink. Steps 1, 3–8 plan-only. Houses/town NOT built. |
| Face / photo-to-model | PARTIAL | Face spectrum plan saved (FACS + ARKit-52, per-key clipping, stepped decay, never snap to neutral). Repo landing of local/face/ NOT explicitly confirmed by Jay. Photo-to-model research delivered (no one-click photo→hero; Meshy preview / Rodin quality / MPFB-or-Genesis rebuild). No test face photo received from Jay yet. |
| Real-model demo (real model + real animation + video) | PARTIAL (job running) | Fastest path first: real Western Heart GLB (Scarlett/Madelyn) or smallest local real model (Astra, then Jessy), Blender conversion if needed, ONE real animation (named Western Heart move or retargeted Mixamo clip). Demo page + mp4 owed; stand-in scene and rubber-ball video are NOT that proof and must never be presented as it. |
| Phone / headset test | BLOCKED | No phone test ever done (gestures, pinch, swipe, gyro, WebXR, cardboard), no headset test. Requires Jay's Android phone. This VM has no touchscreen, gyro, or headset. |

## L. Western Heart touchpad controls + hide/show UI (this task)
| Item | Status | Evidence |
|---|---|---|
| Western Heart touch source found | DONE (read, not copied) | mhvnsnt/western-heart game/js/input.js (Input Manager, SHA 99d3d35f): #joystick zone, nipplejs DYNAMIC mode (size 120, threshold 0.1, fadeTime 150, restOpacity 0.85, dynamicPage true — fixing static-centre "any touch = down"), vector x right+ / y up+, _stick8 deadzones (x 0.25, magnitude 0.2, |y|<0.25 snap, horizontal-dominant |x|>|y|*1.2), legacy fallback maxR 46, .act-btn buttons (block held, punch/kick strike, 1/2/3/4 limbs, transform, others push). FLAG: same repo's game README says Demonio is a Tekken 7 Steve Fox FBX base and the game was forked from a tk-fighting-game template — Tekken-derived bodies/code are NOT wireable; only the touchpad PATTERN is used here, re-implemented, not pasted. |
| Touchpad module built | DONE (code + tests, NOT phone-tested) | ~/workspace/touchpad-controls/touchpad.js — DOM-free core + attachTouchpad() DOM binding (Pointer Events, no nipplejs dependency, no WH code pasted, no Prisma 3D code, no paid-game code). Left dynamic joystick (radius 60), right camera/orbit drag (0.005 rad/px), buttons jump / interact / switch character / menu. |
| Hide/show + both-inputs-at-once | DONE (code + tests, NOT phone-tested) | Modes: (a) both = buttons visible + touchpad active, (b) touchpad-only = buttons hidden + touchpad active, (c) buttons-only = touchpad hidden + buttons active. Toggle button is never hidden (no lockout). Joystick, camera, and buttons each track their own pointerId — joystick + button + camera work in the same frame. Hiding the touchpad releases a held stick. |
| Node tests | DONE (29/29 PASS) | ~/workspace/touchpad-controls/touchpad.test.js — joystick vector, up, deadzones, vertical snap / no accidental crouch, dynamic centre, camera delta + drain, button press/release + queue drain, all 4 actions, all 3 modes + cycling, hide-releases-stick, both-at-once, buttons-while-touchpad-hidden, touchpad-while-buttons-hidden. Run: node touchpad.test.js → 29 PASS, 0 FAIL. NOT a phone test: no real touchscreen, no rendered page test on this VM. |
| Demo page | PARTIAL (built, NOT rendered) | ~/workspace/touchpad-controls/touchpad-demo.html — standalone page, left/right zones, 4 buttons, toggle, live state readout. Syntax/module only; rendered phone test still owed. |
| Merge into real Three.js lab | BLOCKED | Touchpad module exists, but NOT merged into lab/lab.js (claim rule: a lab claims a gesture by returning true from onPointerDown; OrbitControls owns the camera — merge must follow that rule), NOT phone-tested, NOT tested with a real model. |

## Top 5 blockers still needing Jay
1. **Windows machine for Unreal + Aura** — Aura 1.2.4 has no Linux installer; Unreal Editor + Lyra Content + Aura install all need Windows (or Mac). Without it, Unreal/Aura stay prep-only.
2. **Lyra version decision** — mhvnsnt/Lyra as-is on UE 5.3, or upgrade to 5.8? Plus Lyra Content claim in Epic/Fab if not already in the library.
3. **Sign-ins** — TeraBox Google sign-in (secure card already in chat, job waiting), Sketchfab sign-in (+ email confirmation for restricted filter), Daz login-or-register, BlendSwap sign-in, Mixamo Adobe ID for real clips. Never passwords in chat; never bypassed.
4. **Phone test on Jay's Android** — gestures, touchpad (joystick + buttons + hide/show), video viewer, merged PWA lab with a real model, WebXR/cardboard status. This VM cannot do any of it.
5. **Model downloads + preview confirmations** — SmutBase CDN single-file retries (Videl first), Amethyst retry-or-pause decision, and per-character physics confirmation in a lab preview (never auto-applied) before any profile or model is called wired.

## Landing list for the parent (this task, NOT pushed)
- ~/workspace/touchpad-controls/touchpad.js → local/touchpad/touchpad.js
- ~/workspace/touchpad-controls/touchpad.test.js → local/touchpad/touchpad.test.js
- ~/workspace/touchpad-controls/touchpad-demo.html → lab/touchpad-demo.html (demo only, NOT served lab overwrite; phone serving-path test first)
- ~/workspace/master-checklist.md → docs/master-checklist.md
