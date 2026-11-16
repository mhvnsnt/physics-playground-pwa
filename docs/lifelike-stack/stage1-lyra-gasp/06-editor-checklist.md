# 6. Editor checklist — Windows / UE 5.8 machine runbook (STAGED)

**Status: STAGED.** Not one step below has been run. This is the list the
Editor pass works through, in order, writing down what actually happened
at each step. If a step fails, record the exact error and stop — do not
skip ahead and do not smooth it over.

**Before you start:** UE 5.8 installed; Jay's Epic account signed in;
GASP 5.8 claimed on Fab (see `01-`); the Lyra version decision made
(use `mhvnsnt/Lyra` 5.3 as-is, or upgrade to 5.8 — Jay's call, per
`~/workspace/lyra-linux-fix.md`); our project is the 5.8 skeleton with
this stage's plugin entries.

## A. Project opens

- [ ] Copy (do not move) the 5.8 skeleton to the build machine. Confirm
      `Lyra.uproject` still says `EngineAssociation: "5.8"`.
- [ ] Confirm each plugin in `02-` / `plugin-enablement.json` exists on
      disk under the 5.8 engine before launching (a named-but-missing
      plugin aborts the Editor at startup). Record any name that is
      not on disk — especially `BlendStack` (verify-name item).
- [ ] Open the project in the UE 5.8 Editor. Record: did it open clean,
      or with warnings? Copy warning text verbatim into the run log.
- [ ] Create the GASP 5.8 project from Fab (see `01-` step 3). Open it
      alone, play the sample level, confirm the sample character walks
      with motion matching. Record the result + video.

## B. Migrate GASP locomotion (not GASP's game)

- [ ] In OUR project, enable the plugins (`02-`) and restart the Editor.
- [ ] Migrate from GASP (right-click → Migrate, never a plain file
      copy): `Content/Characters/UEFN_Mannequin/Animations` + the
      character AnimBP + Pose Search Schema/Database + Chooser assets
      it references. Record the exact folders + asset counts moved.
- [ ] Do NOT migrate GASP maps, weapons, UI, or shooter gameplay.
- [ ] Reopen our project. Record every error verbatim. Zero errors is
      the gate — "mostly opens" is not a pass.

## C. Heroine skeleton + retarget

- [ ] Decide + record: ONE canonical heroine skeleton (recommended,
      see `03-`) vs one skeleton per heroine. Record bone count, hip
      width, leg length measured from the mesh.
- [ ] Import the heroine skeletal mesh from her Blender FBX export.
      (Blender export is queued behind BLENDER-LOCK — if the FBX does
      not exist yet, this step waits; do not import a shipped phone GLB
      as the source. The source is the original `.blend`.)
- [ ] Create IK Rig (mannequin) + IK Rig (heroine) + IK Retargeter.
      Map chains per `retarget-map-heroine.json`; hand-map extra chains
      per character, never force them onto Manny bones.
- [ ] Batch-retarget the GASP walk/run/idle/turn/start/stop set onto
      the heroine skeleton. Watch on HER body: hip height, foot
      contact, arm swing. Fix the IK Rig, not the clips.
- [ ] Record: retargeter asset name, chain map, unmapped chains + why.

## D. Pose Search Schema + Database + Chooser

- [ ] Create the Pose Search Schema for the heroine skeleton, starting
      from GASP's shipped schema. Record the shipped values, then every
      weight changed from them + why (see `03-`).
- [ ] Build `PSDB_Heroine_Locomotion` from the retargeted GASP clips.
      Run the Motion Extractor over every clip (foot speed/height
      curves) — Foot Placement depends on it.
- [ ] Create Chooser `CH_Heroine_Locomotion` with the Pose Match Column
      (5.8 pattern) + the quality-switch columns (see `05-`).
- [ ] Build the AnimBP in the node order in `05-` (pick → Distance
      Matching → Orientation → Stride → Foot Placement → Leg IK →
      Output). Wire the High (motion matching) and Low (state machine
      + BlendSpace) paths through the Chooser.

## E. First proof (video, not stills)

- [ ] She walks / stops / turns 180° in place / walks a slope, on the
      High path. Record video. Check against the acceptance test in
      `05-`. Any foot slide, float, sink or pop = back to the warping
      chain or the database, not a pass.
- [ ] Same on the Low path. Quality switch High → Low mid-game, no pop.
- [ ] Unreal Insights on PC: record selection ms/char for both paths.
      (Phone measurement is a separate owed step — do not present the
      PC number as a phone number.)

## F. Hand back

- [ ] Write the run log into `STAGE1-STATUS.md`: what opened, what
      migrated (folders + counts), what was created (asset names),
      what failed (verbatim errors), what is still owed.
- [ ] Nothing is "landed" until it is on main in the private repo and
      verified by read-back. An open PR / a staged folder is not landed.
