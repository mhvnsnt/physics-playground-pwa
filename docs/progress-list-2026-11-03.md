# Physique Lab — Everything, with percentage done — 2026-11-03 ~11:20 CST

How the percentages work: 100% for an item means downloaded (where needed) → loaded as-is → textured → moving → phone copy → in a menu → proven on a real phone, with Jay's preview where a character is involved. Code landed in the repo alone is NOT 100%. These are Muse-side measurements from the full audit (73 items), the portrait/animation landings, and today's downloads, as of 11:20 CST. They will move as the running jobs land. No phone proof exists yet for any item — the Vercel live link is still waiting on a GitHub code approval.

## Menus, world, and camera — the v4 job just started, v3 is NOT the finish
- Windowed menus (all menus as windows over the live game, never full screens) — 5% — v3 slim overlays exist, true windowed system + live world behind every menu is the v4 job now running.
- Live world preview window, always active, game playing before character select — 10% — live minis and viewer components exist, always-on live world does not yet.
- GTA 5 style character bounce (pick a character, camera smoothly moves to them in the same world, no reload) — 10% — switch-character exists in menu code, live bounce camera does not yet.
- Invisible god mode (omniscient, invisible, free god camera, direct the world, not a character) — 0% — briefed to v4, no code yet. This is distinct from first-person, not merged into it.
- First-person mode — 10% — camera patterns exist, a playable first-person mode does not yet.
- Tomodachi / Sims-style life-sim play — 40% — life systems, schedules, needs, relationships code exists; houses and town are not built.
- VR play — 5% — documented as a future lane only, not working on a phone, not faked.
- Menus v3 code (art-led overlays, 24 immersive + 8 scaling menus, cache v41) — 75% as code, 55% as a finished system — tests pass, headed live-browser check and phone test still owed.

## Favorites — downloaded, not wired
- Adri — 65% — file, textured Pass 1, authored Pass 2 done; walk rejected (zombie arms), bare-base variant running, per-character jiggle tuning not done, phone proof not done.
- Original Kiriko — 70% — textured Pass 1, authored Pass 2, phone GLB textured; no served entry yet, no real clip, jiggle chains null, phone proof not done.
- Qhala — 35% — file downloaded, old speckled Pass 1, texture audit done, fix job running (lights, camera, glow, rig, phone copy owed).
- Daldri — 20% — file downloaded and verified (103.7 MiB, v2.02); load, Pass 1, Pass 2, phone, mini all still owed.
- Conduit — 20% — file downloaded and verified (515.92 MiB); rest of the chain still owed.
- Melanie Hazelton — 20% — file downloaded; rest of the chain still owed.
- Jessy 2.0 — 75% — textured Pass 1, authored Pass 2 done, phone GLB done; real/retargeted clip still owed, phone proof not done.
- Kasumi — 20% — file downloaded; rest of the chain still owed.
- Chun-li Summer — 20% — file downloaded (Summer only); extract, load, Pass 1, Pass 2, phone, mini still owed.
- Lae'zel female — 60% — file, real clip 1-501 (excerpt in phone GLB), mode switch wired; phone copy is clay (0 textures), frames 151-501 not in phone GLB, textured showcase still owed.
- Lae'zel FUTA mode — 5% — switch wired in code, gate waits for a real FUTA GLB; FUTA file downloading now, second file only, female file not re-downloaded.

## Other models
- Astra — 40% — file and rig exist, authored idle only; texture pack missing (44/45 pictures), blend renders black until it is re-downloaded.
- GoldenThumbs — 50% — Rigify 706, phone GLB local, authored idle only; no served entry, no real clip.
- Blender Studio female — 45% — Rigify 706, phone GLB local, plain material, no real clip.
- Build-A-Bod Female — 45% — 174 bones, phone GLBs local, authored idle only.
- Wolf werewolf — 50% — phone GLB with authored idle, 1 skin; lighter phone version and jiggle measurement still owed.
- Wolf women's — 25% — file still zipped, inner GLB unmeasured, no skinned phone copy.
- Western Heart 8 (Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur) — 60% served — files and 2,079 moves in repo, profiles are defaults not measured; Scarlett card distorted on import, fix still owed.

## Animation, walk, and bare-base
- Animation library — 45% — 10 counted clips, 9 characters, landed as a lab; Adri/Jessy authored clips still to be added to the count, most clips are root-bob idles, full-body retargets still owed.
- Walk animation — 15% — authored walk rejected by Jay (legs OK, arms zombie-like); real mocap + open pack retarget job now running, Adri first.
- Bare-base variants (Jessy, Kiriko, Adri, Qhala) — 10% — job running, working copies only, clothes off only in the variant, originals untouched; proof renders owed per character.
- Portraits and poses — 70% — full card + 5 poses for Jessy, Kiriko, Adri, Qhala; cards only for 8 others; all 32 PNGs are device-only, not served by the repo yet.

## Videos
- Video tracking 1-58 — 47% — 27 tracked, 31 failed; pose CSVs are tracking data, not playable clips.
- Video retargets to models — 15% — 1 retarget baked (Kiriko spine stretch, spine/hips/legs only, arms not done); failed videos need a Jay-uploaded file or live-browser download, not a yt-dlp retry.
- New video batches 09:12 / 09:14 / 09:18 — unverified — no result file yet, umbrella job still running, final tally will move the counts above.

## Props, environments, and assets
- Props on disk (milking machine, HTST, speculum, cum geometry, Fusta, Spooki, candycorn) — 35% — files and some phone copies exist, attach points measured for none, wiring as collection items still owed.
- SmutBase toys (30 listed) — 0% — list only, none downloaded, none wired.
- Environments — 5% — none on disk; only named maps to get are Boxing Ring, Concert Stage, Sandy Beach, Stony Beach, plus the C4D items below.
- Cinema 4D conversion (Mucki's House and any other C4D parts) — 0% — now IN scope, research and conversion route starting; nothing dropped for being C4D.
- Kenney UI pictures — 0% — page confirms CC0, direct zip blocked with 403, not downloaded, not faked; SVG system used instead until another legitimate route works.
- MPFB thick female — 10% — system assets zip verified on disk, no generation run yet.
- AnatomyTOOL June 2025 zips — 0% — not downloaded; layers lab exists, female proxies not wired to a model.

## Systems, collection, and deploy
- Adult / mature scaling layers — 70% as code, 40% as a finished system — 31 of 32 directions wired (vehicles HELD), consent bar and Stop control in code; per-character tuning and phone proof still owed.
- Physics: jiggle / softbody defaults — 45% — Verlet/XPBD defaults live in code; per-character jiggle tuning is null for every favorite, never auto-applied.
- Face and voice — 35% — labs, spectrum plan, and sliders exist; no real-model clipping tests, live phone-camera face tracking is on/off + sliders only.
- Life-sim wiring — 40% — systems and wiring order exist; houses, town, and full dialogue/relationships play are not built.
- Save and collection — 60% as code — save/load and collection labs exist, device-local only, no phone proof.
- Lyra / Unreal 5.8 — 20% — skeletons only, Editor not run on this VM (7.7 GB RAM vs 16 GB minimum, no GPU), Lyra Content not in the PWA lane.
- All-URLs collection queue — 17% — about 34 of 200 downloaded in some form after today's six; about 166 of 200 still not downloaded, plus 77 uncounted batch slots.
- URL recovery — 25% — 49 of 200 recovered verbatim at last audit; the other 151 are now being re-recovered from everything Jay sent, verbatim only, never guessed, with context for any that truly cannot be found.
- Deploy / live phone test — 0% live — repo code is ready (cache v41, now v4 work on top), Vercel is connected, but the live link is blocked on a GitHub code approval Jay has not yet tapped; no URL is claimed until a deployment is verified and the page is checked loading.
- Odd-named files — rule, not a percentage — explicit or off-kilter names are gotten anyway; a neutral local alias is used only if a filename itself blocks handling, with the original name preserved in the record, and no age gate, paywall, or sign-in is bypassed to get them.

## Overall
- Physique Lab to 100% (everything above, phone-proven, Jay-previewed per character) — about 40% — the code, labs, menus, and lists are the furthest along; the distance left is downloads, real-model movement, jiggle tuning, and real phone proof, not more lists.
