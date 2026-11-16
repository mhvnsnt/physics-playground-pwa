// Build 6: Chimera groups. Builds on team-lifesim/team-community.js rules:
// invite is NOT membership, joining needs the person's own yes, leaving is
// always free, a rivalry needs BOTH teams' yes, only members post/contribute.
// New here: a group can also hold a faction standing (belonging vs standing
// are different things, chimera-lab.js Factions) and a shared home (Smart slots).
'use strict';
const { requireAdult } = require('./chimera-core');
function createGroup({ id, name, kind, adultsOnly, maxMembers = 20 }) {
  const gate = requireAdult({ adultsOnly });
  if (!id || !name) return { ok: false, error: 'id and name required' };
  if (!gate.ok) return gate;
  const kinds = ['crew', 'club', 'community', 'household', 'work', 'neighbourhood'];
  if (!kinds.includes(kind)) return { ok: false, error: 'unknown kind' };
  return { ok: true, group: { id, name, kind, maxMembers, members: [], invites: [], goals: [], spaces: [], rivalries: [], factionStanding: 'neutral', level: 1 } };
}
function invite(group, personId) {
  if (group.members.includes(personId) || group.invites.includes(personId)) return { ok: false, error: 'already invited or member' };
  group.invites.push(personId); return { ok: true, group };
}
function accept(group, personId, adultsOnly) {
  if (!requireAdult({ adultsOnly }).ok) return { ok: false, error: 'adultsOnly:true required' };
  if (!group.invites.includes(personId)) return { ok: false, error: 'no invite' };
  if (group.members.length >= group.maxMembers) return { ok: false, error: 'group full' };
  group.invites = group.invites.filter((p) => p !== personId);
  group.members.push(personId); return { ok: true, group };
}
function leave(group, personId) {
  group.members = group.members.filter((p) => p !== personId);
  return { ok: true, group }; // leaving is always free
}
function addGoal(group, goal) {
  if (!goal || !goal.id || !Number.isFinite(goal.target) || goal.target <= 0) return { ok: false, error: 'goal needs id and positive target' };
  group.goals.push({ ...goal, progress: 0, done: false }); return { ok: true, group };
}
function contribute(group, goalId, personId, amount = 1) {
  const goal = group.goals.find((g) => g.id === goalId);
  if (!goal) return { ok: false, error: 'goal not found' };
  if (!group.members.includes(personId)) return { ok: false, error: 'only members contribute' };
  goal.progress += amount;
  if (goal.progress >= goal.target && !goal.done) { goal.done = true; group.level += 1; }
  return { ok: true, group, goal };
}
function postNote(group, personId, text) {
  if (!group.members.includes(personId)) return { ok: false, error: 'only members post' };
  if (typeof text !== 'string' || text.length === 0 || text.length > 500) return { ok: false, error: 'note must be 1-500 characters' };
  group.spaces.push({ by: personId, text }); return { ok: true, group };
}
function proposeRivalry(a, b) {
  if (a.id === b.id) return { ok: false, error: 'a group cannot rival itself' };
  a.rivalries.push({ with: b.id, accepted: false }); return { ok: true, pendingOn: b.id };
}
function acceptRivalry(a, b) {
  const pending = a.rivalries.find((r) => r.with === b.id);
  if (!pending) return { ok: false, error: 'no proposal' };
  pending.accepted = true; b.rivalries.push({ with: a.id, accepted: true });
  return { ok: true };
}
module.exports = { createGroup, invite, accept, leave, addGoal, contribute, postNote, proposeRivalry, acceptRivalry };
