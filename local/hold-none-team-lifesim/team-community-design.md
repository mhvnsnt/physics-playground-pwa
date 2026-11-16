# Team / community design — Chimera, plain simple language

Private, adults only, consensual. Social grouping only — this file is
about people teaming up, not about anything non-consensual. Nothing
here was pushed to GitHub by this job; the parent pushes.

## The idea in one sentence

A team is a group of people who choose to belong together, share
goals, and meet in shared places — not just two colours fighting
each other.

## Why this is not just deathmatch teams

Lyra gives you teams for a match: red vs blue, win or lose. Chimera
keeps that shape (a team has members, a name, a score) but uses it
for everyday life too:

- A **crew** that builds something together.
- A **club** that meets about a shared interest.
- A **community** for a neighbourhood or town area.
- A **household** that shares a home and chores.
- A **work team** that shares a job goal.

A fight can still be a team event, but it is one kind of team event,
not the whole point of teams.

## How it works, step by step

1. **Form.** Someone makes a team: a name, a kind (crew, club,
   community, household, work, neighbourhood), and a size limit.
   The first person to accept becomes the leader.
2. **Invite, then yes.** The leader or deputy invites someone. An
   invite is NOT membership. The person joins only when they accept.
   They can decline, with no penalty and no fuss.
3. **Roles.** Leader, deputy, member, newcomer. Only the leader or
   deputy can invite, add goals, or add spaces. Only the leader can
   change roles or remove a member. A member can always leave on
   their own — leaving is free, any time.
4. **Leader leaves?** The longest-serving member left becomes the
   new leader, so a team is never stuck without one.
5. **Shared goals.** The team sets a goal with a target number
   ("plant 30 garden beds"). Members contribute. When the target
   is hit, the goal is done and the team levels up by 1. That level
   is just a record of things finished together.
6. **Community spaces.** A team has meeting places: a hall, a
   garden, a workshop. Members can leave short notes (up to 500
   characters) in a space. Only members can post.
7. **Rivalries.** A rivalry is a friendly contest between two teams:
   who finishes a shared goal first, who helps the town most. It
   needs BOTH teams to say yes — one team proposes, the other
   accepts on its own record. Either side can end it any time, with
   no penalty. Scores are contest points only, never harm.
8. **Save.** A team saves as plain data (`toJSON` / `fromJSON`) and
   loads back with members, goals, spaces, and rivalries intact.

## Rules that never bend

- Every human member must declare `adultsOnly: true`. No flag, no
  membership. The flag is checked, never guessed.
- Joining needs the person's own yes. Leaving is always free.
- A rivalry needs both teams' yes. Ending one needs only one side.
- Only members contribute to goals and post in spaces. Outsiders
  get a clear "only members" answer, not a silent fail.
- No live multiplayer, chat server, or Lyra replication is claimed
  here. This is the rules layer, tested in Node. The Unreal side
  (Lyra team replication, team chat) is a later Editor step.

## What it plugs into

- **Life-sim:** a team's shared goal can be a life-sim goal (cook
  a meal together, tidy the hall). Team members are sims from
  `sims-tamagotchi.js`, and team spaces are places with Smart
  Object slots (chairs in the hall, counters in the workshop).
- **Chimera mixing:** a team is one more thing a world-mix can
  hold, next to factions (`chimera-lab.js` Factions) and rival
  memory (RivalMemory). Factions are about standing with a group;
  teams are about belonging to one. Both can exist at once.
- **Phone first:** every action here is one tap-sized step
  (invite, accept, contribute, post), so it fits the phone lab's
  tap/orbit style from the Physique Lab PWA.

## What is NOT here yet

- Real-time chat, voice, or friend lists from a platform.
- Lyra Editor team setup, replication, or match team assignment.
- A phone screen for teams (the rules come first; the screen reads
  these same functions).
- Any commercial game's team mode copied in. This is original code
  shaped by the patterns in `repo-directions.md`.
