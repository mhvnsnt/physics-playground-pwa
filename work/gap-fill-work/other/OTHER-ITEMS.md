# Other open items — NOT covered by game-code / Blender-export gap-fill jobs

Source: `~/workspace/land-fold-work/REPORT.md` Part 4 and
`~/workspace/merge-land-work/REPORT.md`, read for this job 2026-11-04.
Excluded as tasked (covered elsewhere, NOT re-done here): in-world
neighbour switch, building push-out, true phone-sized proof, PRs
(#19/#20/#41/#42/#43), Toybox phone GLBs, Lae'zel textured GLB, and
recovery favorites' finished 100% versions (Conduit/Melanie/Kasumi/
Chun-li Summer). Nothing below was pushed, and no fix is claimed that
was not checked.

## 1. Pond boots decision — BLOCKED, owner: Jay

- Evidence: land-fold Part 3(e) + Part 4 BLOCKED. No Pond file is
  staged. No foot-boot shape exists in any Pond file; v1
  `Pond_fixed.glb` was flawed (boots mesh removed);
  `Pond_fixed_v2.glb` (18,208,864 B) also exists and is likewise not
  staged. Served live file remains the pre-fix
  `examples/pond/Pond.glb` (7,053,488 B, disk consistency only).
- Status: plain blocker. No staged fix is offered here because the
  choice is Jay's, not a code fix: point to the Western Heart file that
  really has foot boots, approve building new boots, or accept the
  clean bare-feet interim file. No Pond file lands until he picks.
- Next step: Jay's pick, then a Blender job builds/lands the chosen
  file. Not done by this job.

## 2. Belly poke v3 — IN FLIGHT elsewhere, not duplicated here

- Evidence: land-fold Part 4 OPEN — "belly poke v3: separate job
  running (user feedback: v2 poke read as upper back; 50 px down +
  researched rebuild). Not part of this landing patch."
- Status: owned by that separate job. This job did not touch poke code
  or re-research the 50 px adjustment, to avoid duplicating or
  conflicting with the running job.
- Next step: that job's result, then a headed check that the poke
  reads as belly, not upper back.

## 3. Two new Facebook videos for the Blender study — PARTLY DONE, one gap

- Evidence: land-fold Part 4 DONE says "video 132 tracked"; Part 4
  OPEN says "other in-flight jobs: two new Facebook videos for the
  Blender study (one already known as video 132). Their results land
  in the video-mocap folders, not in this repo patch."
- Status: video 132 is tracked (per the DONE line). The SECOND video
  of the pair is not identified by number or link in either report
  read for this job — that is a plain gap, not a guess: the parent
  should confirm which video it is before anyone claims the pair is
  complete. No download was attempted for it here (out of scope and
  it would be a second video beyond the single video-6 test).
- Next step: parent confirms the second video's identity; its results
  land in video-mocap, not in a repo patch.

## 4. v54 staged patch — STAGED-READY, parent push only

- Evidence: land-fold Part 2 + Part 4 STAGED-READY. The patch is 2
  files, comment + cache only: glass-entry header corrected ("staged
  2026-11-03, NOT pushed" was stale — the file IS live at v53) and sw
  cache v53 → v54. No behaviour code changed. Tests reported there:
  `node --check` 5/5 staged JS PASS; menus-v6 tests 67/0.
- Status: staged, not pushed by this job (or by the land-fold job).
  The parent pushes it via the browser route and verifies phones pick
  v54 up. This is a handoff item, not a new fix to build.
- Next step: parent push + verification; after v54, phone proof is
  still owed (covered by the phone-proof job, excluded above).

## 5. "ChatGPT front end" identification — BLOCKED on a missing source

- Evidence: land-fold Part 1 — full audit of 70 main commits back to
  2026-11-03 12:25 and all 43 PR titles/bodies found ZERO hits for
  ChatGPT / GPT / AI-generated / "new front end"; all 43 PRs are
  authored by mhvnsnt; HEAD at that audit was a7504c1d9b60af33a0968dd4ea58c3f784571ea8
  ("Glass UI restore: menus v6 front end over live world, cache v53").
  The symptom is best explained there by an old branch / stale phone
  cache, not by a ChatGPT push to main.
- Status: plain blocker, no repo action possible on current evidence.
  There is nothing verifiable to fold or revert. If Jay saw the other
  front end somewhere else (a preview deploy, a branch, a phone
  screenshot), that source must be named before anything can be folded
  from it.
- Next step: Jay names the source, if any. Until then, do not invent a
  ChatGPT change to fold.

## 6. Qhala complete headed viewer check — OPEN, needs a headed check

- Evidence: land-fold Part 4 OPEN lists "Qhala complete headed viewer
  check" among missing work, and Part 3(b) stages
  `Qhala_complete.glb` (30,880,812 B) as a SEPARATE file — explicitly
  "do NOT overwrite served `Qhala.glb` blindly."
- Status: open. This job cannot do a headed viewer check (no live
  browser in this subagent) and did not land or overwrite anything.
  The check belongs to a headed-browser job after the staged file is
  landed by the parent: load the complete file in a viewer, confirm it
  renders, then decide on replacing the served file.
- Next step: parent lands the staged file (direct git, per land-fold
  grouping), then a headed viewer check. Do not overwrite the served
  `Qhala.glb` before that check.

## 7. Size warning on landing the staged GLBs — FLAG for the parent

- Evidence: land-fold Part 3(f) — "if PR #41's Cloudflare allowlist
  ever merges, it copies `examples/` — landing ~510 MB of staged GLBs
  would also copy them into that deploy."
- Status: flag, not a fix. The 12 staged GLBs total 510,169,756 B
  (land-fold inventory). This interacts with the PR #41 job (excluded
  above), so it is listed here only as a warning the parent should
  weigh before landing the big files, not as a separate action.
- Next step: parent decision at landing time; no change made here.

## Items deliberately NOT listed again

Neighbour switch, building push-out, phone proof, PR #19/#20/#41/#42/
#43, 13 Toybox phone GLBs, 10 environments (URLs not recovered),
Lae'zel textured GLB, recovery favorites' finished versions, and the
Kasumi OOM retry plan are all in the source reports but are covered by
the game-code / Blender-export gap-fill jobs (or, for environments,
by a URL-recovery job) as tasked, so they are not re-listed as "new"
open items here. The 48 failed Facebook videos themselves are the
main task of the accompanying REPORT.md, not an "other" item.
