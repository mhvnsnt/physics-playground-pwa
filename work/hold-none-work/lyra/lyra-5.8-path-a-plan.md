# Lyra 5.3 -> 5.8, Path A — upgrade and migration plan (plain language)

**Status: PLAN + SKELETON ONLY. NOT CONVERTED. NO EDITOR RUN HERE.**
There is no Unreal Editor on this Linux VM (Ubuntu, no GPU). Nothing below
was opened, compiled, converted, or packaged here. The real conversion must
happen on a Windows or macOS machine, or a cloud Windows PC, with UE 5.8.

**Licence boundary, again, because it decides where files may live:**
Lyra content is UE-Only Content — licensed for use only with Unreal
Engine-based products. Lyra stays in the Unreal project. Nothing from
Lyra's Content, UI, textures or code goes into the PWA. The PWA files are
original pattern work (see `pwa-equivalent-ui/` and its mapping doc).

**Earlier work this plan builds on (do not redo it, do not contradict it):**
`~/workspace/lyra-5.8-upgrade.md` + `~/workspace/lyra-5.8-skeleton/` — the
5.3 -> 5.8 runbook, the full 5.3 plugin list, the Online Services 5.6
replacement note, and the `BuildSettingsVersion.V7` /
`IncludeOrderVersion.Unreal5_8` target-file notes. This file is the
*Path A execution order* for that runbook, not a replacement for it.

## Path A in one sentence

**Keep the 5.3 Lyra copy untouched, get a fresh 5.8 Lyra from Fab / the
Launcher in a new folder, and build Physique Lab on top of that fresh
5.8 copy, one Game Feature at a time — migrating our own content only,
never editing Lyra's base game.**

Why not "just open the 5.3 project in 5.8 and press Convert"? Epic's own
guidance, recorded in the runbook, is: use **Open a Copy**, not Convert
In Place. Convert In Place rewrites your only copy, can corrupt it, and
once saved in a newer version a project cannot be opened in the older
version again. Path A avoids that trap entirely: the 5.3 copy stays as
rollback, and the 5.8 copy starts clean.

## Step-by-step, in order — do not skip ahead

### Step 0 — Freeze and label the 5.3 base (5 minutes, no Editor needed)
1. Copy `mhvnsnt/Lyra` (5.3) to a folder named `Lyra-5.3-keep` (or tag /
   branch it `lyra-5.3-keep` — the task name for this tag).
2. Confirm it still says `EngineAssociation 5.3` and still opens in 5.3
   on a machine that has 5.3, if one is available. If not, at least
   confirm the copy is byte-complete and read-only from here on.
3. **Stop rule:** from this point on, nobody edits `Lyra-5.3-keep`.
   Every change goes into the 5.8 folder or into a Physique Lab Game
   Feature. If a fix is needed in 5.3, it is made as a note, not an edit.

### Step 1 — Fab claim check (owed by Jay, NOT done here)
- Jay claims / downloads the **Lyra Starter Game for UE 5.8** from Fab
  (or the Epic Games Launcher library, same sample) into a **new**
  folder, e.g. `PhysiqueLab-UE58/`.
- Record, in the project README, the exact sample version / date claimed
  and the UE patch (e.g. 5.8.x — pick ONE patch and standardise on it;
  do not mix patches between machines).
- **Do not claim this step is done until Jay (or the Editor machine)
  reports the claim back with the version.** This subagent did not claim
  it, did not sign in to Epic / Fab, and did not download Lyra 5.8.

### Step 2 — Install UE 5.8 and open the fresh sample (Editor machine only)
1. Install UE 5.8.x from the Epic Games Launcher (binary build, preferred
   over source build for this project — source is 18+ GiB and was not
   attempted on the 7.7 GB RAM VM).
2. Open the fresh 5.8 Lyra project. Let the Editor do its first-time
   shader / derived-data work. Do not interrupt it.
3. Compile check: build the game targets. Fix only what the compiler
   log actually reports. Do not "fix" warnings by guessing.
4. Smoke test: run the front end, open Settings, start Expanse and
   Convolution, walk with Manny / Quinn, pause, quit to front end.
   Write down what passed and what failed — with the log lines, not
   from memory.

### Step 3 — Confirm the inventory in the real 5.8 project
Open the Content Browser (show plugin folders on) and check, against
`lyra-ui-inventory.md`, the exact names of:
- front-end widgets, settings widgets, HUD layout and its extension points
- Enhanced Input actions and mapping contexts (keyboard / gamepad / touch)
- Experiences for Expanse, Convolution, ShooterGym, TopDownArena, Explorer
- Manny / Quinn pawns and their animation blueprints
Correct the inventory where 5.8 renamed something. A renamed asset is a
correction, not a failure — record it.

### Step 4 — Skeleton files in this delivery (what they are, what they are not)
`unreal-skeleton/` in this folder contains:
- `PhysiqueLab.uproject` — EngineAssociation **5.8**, the full Lyra 5.3
  plugin list carried over (Windows-only plugins kept Windows-only,
  disabled plugins kept disabled), plus our `PL_*` Game Features listed
  as a separate, clearly-marked section. This is a **shape / checklist**,
  not a project that will open as a game: it has no Content, no binaries,
  no Lyra source, by design.
- `Config/DefaultEngine.ini`, `DefaultGame.ini`, `DefaultInput.ini` —
  the frame settings to apply in the Editor (Lyra engine / viewport /
  asset-manager / local-player / settings classes, front-end map,
  Enhanced Input classes), with the mobile touch note: 5.3 had
  `DefaultTouchInterface = None`; the phone build must set a touch
  interface deliberately and test it on device.
- `GameFeatures.json` — the layering order (Step 5) in machine-readable form.
- `README.md` — the "do not copy this over Lyra and call it upgraded"
  warning, repeated, because that mistake is the one that loses work.

**Do not** copy the skeleton `.uproject` over the fresh 5.8 Lyra project
and expect it to work. Use it as a checklist while configuring the real
project in the Editor: enable the same plugins, set the same frame
classes, then add our Game Features one at a time.

### Step 5 — Game Feature layering order (migrate ONE at a time, test each)

This is the core of Path A. Each layer is added, compiled, smoke-tested
in the Editor, and only then is the next layer started. If a layer fails,
stop — do not stack another layer on a broken one.

| Layer | Game Feature / work | Test before moving on |
|---|---|---|
| 0 | Fresh 5.8 Lyra, no our content yet | Front end, settings, Expanse, Convolution all run (Step 2) |
| 1 | `PL_Core` — our settings additions, our gameplay tags, our saved-settings defaults, our loading-screen wording (original text only) | Settings open, save, reload, and keep Lyra's settings working |
| 2 | `PL_CharacterWheel` — roster data, wheel UI, preview (Pocket Worlds pattern), pawn handoff to the Experience | Wheel opens from main menu, spins, picks, greyed-out missing model cannot be picked, chosen pawn spawns in a test Experience |
| 3 | `PL_Lab` — lab map / room, model viewer pawn, pose + animation playback, physics test controls | Lab loads, model shows, pose plays, physics pause / reset works, return to front end works |
| 4 | `PL_World` — explore map, walk / look, interact prompts (interaction pattern) | Walk, look, interact, pause, quit — no shooter weapons required |
| 5 | `PL_LifeSim` — town map, clock + needs pattern, dialogue pattern, Smart Objects pattern | Clock ticks, needs change, dialogue opens and closes, a Smart Object interaction completes |
| 6 | `PL_Fight` — fight map, attack / block / dodge pattern, results screen pattern | A full round plays, results show, rematch and quit both work |
| 7 | `PL_Physics` — soft-body / jiggle tuning wired to the lab and fight pawns, with per-character profiles | Each roster character's profile loads; a bad profile falls back to a safe default instead of crashing |
| 8 | Phone packaging — touch interface, virtual joysticks, mobile HUD scaling, performance pass | Real phone test (not emulator-only): wheel, lab, town and fight all usable by tap + drag |

Why this order: the wheel (Layer 2) is needed by every other mode
(every mode needs a character), the lab (Layer 3) is where models and
physics are proven before they are trusted in town or fight, and phone
packaging (Layer 8) comes last because it tests the finished layers, not
a half-built game.

### Step 6 — Migrating our own content (not Lyra's)
For each piece of OUR content (a model, a room, a widget, a setting):
1. Say where it came from (our repo, Blender export, PWA lab — never
   "from Lyra" unless it really is Lyra's, in which case it stays in
   Unreal and is not migrated to the PWA).
2. Import / recreate it in the 5.8 project through the Editor (import,
   retarget, re-save). Assets saved in a newer version cannot go back —
   that is why Step 0's untouched 5.3 copy matters.
3. Re-save assets the Editor flags after the engine update (a known UE
   requirement; expect a long first re-save pass, do not skip it).
4. Record the import settings (skeleton, scale, physics asset, material)
   in the Game Feature's own notes, so a re-import gives the same result.

### Step 7 — What to do when 5.8 changed something (expected, not a surprise)
- A plugin renamed, merged into the engine, or dropped: check the
  Editor's Plugins window and the 5.8 release notes for that plugin,
  then update the skeleton list and this plan. Do not carry a 5.3-only
  binary plugin into 5.8 and hope.
- A C++ API changed: fix from the compiler error, one error at a time,
  in our code first; Lyra's own code comes from the fresh 5.8 sample,
  so it should already match 5.8.
- Online Services: the runbook notes the 5.5 deprecation / 5.6
  replacement. Verify the exact setting against the 5.8 Editor log
  warning text before applying any change — do not apply the runbook's
  commented example blindly.
- Input: if 5.8 renamed an Enhanced Input action, update our new actions
  to match; do not rename Lyra's base actions to match our guess.

### Step 8 — Rollback and "stop" rules
- If the 5.8 Editor will not open the fresh sample: stop, report the
  log, do not start converting the 5.3 copy as a workaround.
- If a Game Feature layer fails its smoke test: stop, fix that layer,
  do not add the next layer.
- If a Lyra asset is needed in the PWA: stop. The answer is not to copy
  it — it is to build an original equivalent (see the PWA mapping doc).
- Rollback is always: delete / set aside the 5.8 folder, return to
  `Lyra-5.3-keep`, and start Path A again from Step 1. No work is lost
  that way, because our Game Features live in their own folders and
  their own notes.

## Checklist for the Editor machine (copy this into the first Editor session)
- [ ] `Lyra-5.3-keep` folder / tag exists and is untouched
- [ ] Fresh 5.8 Lyra claimed from Fab / Launcher, version + patch recorded
- [ ] UE 5.8.x installed, fresh Lyra opens and compiles
- [ ] Front end, Settings, Expanse, Convolution smoke-tested, results logged
- [ ] Inventory names confirmed / corrected against 5.8
- [ ] Layer 1 (`PL_Core`) added and tested, then Layers 2-8 in order
- [ ] Touch interface set deliberately (not left at None) and tested on a real phone
- [ ] No Lyra Content copied to the PWA; PWA equivalence checked against the mapping doc
