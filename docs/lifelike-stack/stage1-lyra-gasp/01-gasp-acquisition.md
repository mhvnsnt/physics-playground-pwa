# 1. GASP acquisition route — free, from Epic (STAGED)

**Status: STAGED.** Nothing was downloaded here. No Epic sign-in was done
here, no files were fetched. These are exact steps for the Windows/UE
machine. Do not claim GASP is "in the project" until step 5 is done and the
Content folder is on disk.

## What GASP is, in plain words

GASP = Game Animation Sample Project. Epic's free sample project that shows
how a game character should walk, run, jump, turn and climb, using motion
matching. It comes with 500+ ready-made animations for the UE mannequin
skeleton, plus the working setup (Pose Search database, Chooser, AnimBP).
First released for UE 5.4. Updated for 5.7 (+400 animations for the new
Mover character) and again for **5.8** (multi-character motion matching,
Pose Search Interaction Assets, ragdoll pawn, additive Look-At Control Rig).

**Use the 5.8 build.** Our engine fork is release/5.8 and the skeleton is
`EngineAssociation: "5.8"`. A 5.4/5.5/5.6/5.7 GASP would need converting;
do not download an older one and call it the 5.8 setup.

## Licence + cost (verified from Epic's own pages)

- **Cost: $0, free.** Fab listing price 0.0 USD.
- **Licence: UE-Only Content** — "only licensed for use with Unreal
  Engine" (Epic/CG Channel). It CAN be used in commercial Unreal Engine
  projects. It can NOT be used outside Unreal Engine.
- **Consequence for us:** GASP animations and Lyra Content stay inside
  Unreal. They are NEVER copied into the Physique Lab PWA/web lab, never
  served on the live site, never put in the public repo. The PWA uses our
  own GLBs only. GASP is a *reference + locomotion library inside UE* —
  our heroine's own tracked mocap retargets are what make her move like
  her, GASP clips fill the gaps (walks, turns, starts/stops) until our own
  dataset covers them.
- **What to download:** the whole GASP sample project from Fab
  ("Game Animation Sample", Fab listing
  https://www.fab.com/listings/880e319a-a59e-4ed2-b268-b32dac7fa016).
  Compatibility listed on Fab: Unreal Engine 5.4–5.8, Windows/macOS,
  complete project. Target platforms include Linux — but the download
  itself goes through the Epic Games Launcher (Windows/macOS).

## Exact steps (Windows machine, Jay's Epic account)

1. **Sign in to Epic.** On the Windows machine, open the Epic Games
   Launcher and sign in with Jay's own Epic account. (No password in
   chat, no other account. If Epic asks for a verification code, stop
   and report exactly what it asked.)
2. **Claim GASP on Fab.** In the Launcher go to the Fab tab (or open
   Fab in a browser while signed in), search "Game Animation Sample",
   open the listing above, click **Add to My Library**. Free — no
   payment step. Confirm it appears under Library → Fab Library.
3. **Create the 5.8 project.** In the Launcher, Library → Vault/Fab
   Library → Game Animation Sample → **Create Project**. Pick engine
   version **5.8** and a project folder on disk. Let it finish — this
   is a large download (engine + 500+ animations; allow plenty of
   disk, do not interrupt it).
4. **Open it once, alone.** Open the fresh GASP project in the UE 5.8
   Editor. Let shaders compile. Play the sample level. Confirm the
   sample character walks/runs with motion matching. If it does not
   run clean here, STOP — do not migrate a broken sample into our
   project. Record the exact error.
5. **Bring it into our project — Migrate, do not copy by hand.**
   With BOTH projects open (or from the GASP project alone):
   - In the GASP Content Browser, select the folders to bring over
     (start with `Content/Characters/UEFN_Mannequin/Animations` — the
     animation library — plus the character AnimBP and Pose Search
     assets it points at; see `04-` and `06-` for the exact list).
   - Right-click → **Migrate**, pick our project's `Content/` folder
     as the destination. Migrate rewrites the asset references; a
     plain file copy does not and will leave broken links.
   - Do NOT migrate GASP's maps, weapons, UI, or shooter gameplay.
     We take the animation system, not their game.
   - **Before migrating:** enable the plugins in `02-` in OUR project
     and restart the Editor. Migrating GASP content into a project
     without its plugins is the known failure (Epic forums: "so many
     errors in like 5 blueprints" — caused by missing plugins).
6. **Verify on disk.** After migration, check the migrated folders
   exist under our project's `Content/`, the plugins are enabled, and
   the project still opens. Record folder sizes + the GASP version
   (5.8) in `STAGE1-STATUS.md`.

## Routes that are NOT the GASP route (do not use)

- **Legendary CLI (Linux).** The legitimate Linux route for Lyra in
  `~/workspace/lyra-linux-fix.md` (Legendary downloads owned UE
  content) is NOT verified for Fab sample projects. Fab has no public
  CLI/API for library downloads — a human must click "Add to My
  Library" and the Launcher downloads it. Do not claim Legendary
  fetches GASP. Launcher on Windows/macOS is the route.
- **Third-party mirrors / re-uploads / torrents.** Excluded. Licence
  and origin unclear, and they do not solve anything the Fab route
  does not solve cleanly.
- **An older GASP (5.4–5.7) mixed into a 5.8 project.** Version rule
  above. If only an older GASP is in the library, claim it for 5.8
  on Fab first, or open the older project in 5.8 and let the Editor
  convert a COPY — never convert the only copy, and never call a
  converted-but-untested project working.

## What is owed after this step

- Fab library screenshot/confirmation that "Game Animation Sample"
  5.8 is claimed (Jay's step, on the Windows machine).
- The GASP project folder path on the build machine + its size.
- The migration list actually moved (folders + asset counts), written
  into `06-editor-checklist.md` as done, with any errors recorded
  verbatim — not smoothed over.
