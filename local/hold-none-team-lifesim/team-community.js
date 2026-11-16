'use strict';
/**
 * team-community.js — Chimera team / community / grouping system.
 * Original code, written for this job. No game file, no commercial
 * game code, no leaked material is in here.
 *
 * Plain idea: people team up. A team is not just "red vs blue" for a
 * fight. It is a group that forms, grows, shares goals, has roles,
 * has friendly rivalries, and has its own meeting places (spaces).
 * This is the Lyra team-mode idea rebuilt in Chimera style: Lyra
 * gives you teams for a match; Chimera keeps the team but uses it
 * for everyday life too — a crew, a club, a household, a work team,
 * a neighbourhood group.
 *
 * Adults only, consensual framing, throughout:
 * - Joining a team always needs the person's own yes. An invite is
 *   not membership: invite() + acceptInvite() are two separate steps.
 * - Leaving is always free, any time, no penalty for leaving.
 * - A rivalry is a friendly contest (who finishes a shared goal
 *   first, who helps the town most). It needs BOTH teams to say yes.
 *   One team cannot declare a rivalry on another team alone.
 * - Spaces are meeting places (a hall, a garden, a workshop). Posts
 *   in a space are plain text notes from members only.
 * - Every human member must be an adult. A member record without
 *   adultsOnly: true is rejected, not fixed up (same gate as
 *   chimera-lab.js validateCharacterCard).
 *
 * No network, no chat server, no live multiplayer here. This is the
 * rules layer, tested in Node, so the phone lab and later the Unreal
 * side can use the same rules. Lyra's real team replication is an
 * Editor step, not claimed here.
 */

const clamp = (v, min, max) => Math.min(max, Math.max(min, v));

// Roles, in plain words. Permissions are kept small on purpose.
const ROLES = {
  leader:  { canInvite: true,  canRemove: true,  canSetGoal: true,  canManageSpace: true },
  deputy:  { canInvite: true,  canRemove: false, canSetGoal: true,  canManageSpace: true },
  member:  { canInvite: false, canRemove: false, canSetGoal: false, canManageSpace: false },
  newcomer:{ canInvite: false, canRemove: false, canSetGoal: false, canManageSpace: false },
};
const ROLE_LIST = Object.keys(ROLES);

function validateMember(member) {
  const errors = [];
  if (!member || typeof member.id !== 'string' || !member.id.trim()) errors.push('member needs an id');
  if (!member || typeof member.name !== 'string' || !member.name.trim()) errors.push('member needs a name');
  if (!member || member.adultsOnly !== true) errors.push('member must declare adultsOnly: true');
  return errors;
}

class Team {
  constructor({ id, name, kind = 'crew', maxMembers = 12 } = {}) {
    if (!id || !name) throw new Error('team needs an id and a name');
    this.id = id;
    this.name = name;
    this.kind = kind; // crew, club, community, household, work, neighbourhood
    this.maxMembers = maxMembers;
    this.members = new Map(); // id -> { id, name, role, joinedDay }
    this.invites = new Map(); // id -> member record waiting for their yes
    this.goals = [];          // { id, title, target, progress, done }
    this.spaces = new Map();  // id -> { id, name, topic, posts: [] }
    this.rivalries = new Map(); // otherTeamId -> { otherTeamId, status, ourScore, theirScore }
    this.level = 1;
    this.day = 1;
  }

  // --- Forming and joining: invite, then the person's own yes. ---
  invite(member, invitedById) {
    const errors = validateMember(member);
    if (errors.length) return { ok: false, errors };
    if (this.members.has(member.id)) return { ok: false, errors: ['already a member'] };
    if (this.invites.has(member.id)) return { ok: false, errors: ['already invited'] };
    if (invitedById && this.members.size > 0) {
      const inviter = this.members.get(invitedById);
      if (!inviter || !ROLES[inviter.role].canInvite) return { ok: false, errors: ['only leader or deputy can invite'] };
    }
    this.invites.set(member.id, { ...member });
    return { ok: true, errors: [] };
  }

  acceptInvite(memberId) {
    const invited = this.invites.get(memberId);
    if (!invited) return { ok: false, errors: ['no invite to accept'] };
    if (this.members.size >= this.maxMembers) return { ok: false, errors: ['team is full'] };
    this.invites.delete(memberId);
    const role = this.members.size === 0 ? 'leader' : 'newcomer';
    this.members.set(memberId, { ...invited, role, joinedDay: this.day });
    return { ok: true, errors: [], role };
  }

  declineInvite(memberId) {
    if (!this.invites.has(memberId)) return { ok: false, errors: ['no invite to decline'] };
    this.invites.delete(memberId);
    return { ok: true, errors: [] };
  }

  // Leaving is always free. A leader who leaves hands the role to the
  // longest-serving remaining member, so a team is never leaderless.
  leave(memberId) {
    const member = this.members.get(memberId);
    if (!member) return { ok: false, errors: ['not a member'] };
    const wasLeader = member.role === 'leader';
    this.members.delete(memberId);
    if (wasLeader && this.members.size > 0) {
      let next = null;
      for (const m of this.members.values()) {
        if (!next || m.joinedDay < next.joinedDay) next = m;
      }
      next.role = 'leader';
    }
    return { ok: true, errors: [] };
  }

  setRole(memberId, role, changedById) {
    if (!ROLE_LIST.includes(role)) return { ok: false, errors: [`unknown role: ${role}`] };
    const changer = this.members.get(changedById);
    if (!changer || changer.role !== 'leader') return { ok: false, errors: ['only the leader can change roles'] };
    const member = this.members.get(memberId);
    if (!member) return { ok: false, errors: ['not a member'] };
    if (role === 'leader') {
      // The old leader steps down to deputy, so there is one leader.
      changer.role = 'deputy';
    }
    member.role = role;
    return { ok: true, errors: [] };
  }

  removeMember(memberId, removedById) {
    const remover = this.members.get(removedById);
    if (!remover || !ROLES[remover.role].canRemove) return { ok: false, errors: ['only the leader can remove a member'] };
    if (memberId === removedById) return { ok: false, errors: ['use leave() to leave yourself'] };
    if (!this.members.has(memberId)) return { ok: false, errors: ['not a member'] };
    this.members.delete(memberId);
    return { ok: true, errors: [] };
  }

  // --- Shared goals: the team grows by finishing things together. ---
  addGoal(goal, addedById) {
    const adder = this.members.get(addedById);
    if (adder && !ROLES[adder.role].canSetGoal && this.members.size > 0) {
      return { ok: false, errors: ['only leader or deputy can add a goal'] };
    }
    if (!goal || !goal.id || !goal.title || !(goal.target > 0)) {
      return { ok: false, errors: ['goal needs an id, a title, and a target above 0'] };
    }
    if (this.goals.some((g) => g.id === goal.id)) return { ok: false, errors: ['goal id already used'] };
    this.goals.push({ id: goal.id, title: goal.title, target: goal.target, progress: 0, done: false });
    return { ok: true, errors: [] };
  }

  contribute(goalId, memberId, amount = 1) {
    if (!this.members.has(memberId)) return { ok: false, errors: ['only members can contribute'] };
    const goal = this.goals.find((g) => g.id === goalId);
    if (!goal) return { ok: false, errors: ['unknown goal'] };
    if (goal.done) return { ok: false, errors: ['goal already done'] };
    goal.progress = clamp(goal.progress + amount, 0, goal.target);
    if (goal.progress >= goal.target) {
      goal.done = true;
      this.level += 1; // The team levels up when it finishes a shared goal.
    }
    return { ok: true, errors: [], goal: { ...goal }, level: this.level };
  }

  // --- Community spaces: a place to meet and leave notes. ---
  addSpace(space, addedById) {
    const adder = this.members.get(addedById);
    if (adder && !ROLES[adder.role].canManageSpace && this.members.size > 0) {
      return { ok: false, errors: ['only leader or deputy can add a space'] };
    }
    if (!space || !space.id || !space.name) return { ok: false, errors: ['space needs an id and a name'] };
    if (this.spaces.has(space.id)) return { ok: false, errors: ['space id already used'] };
    this.spaces.set(space.id, { id: space.id, name: space.name, topic: space.topic || '', posts: [] });
    return { ok: true, errors: [] };
  }

  postToSpace(spaceId, memberId, text) {
    if (!this.members.has(memberId)) return { ok: false, errors: ['only members can post'] };
    const space = this.spaces.get(spaceId);
    if (!space) return { ok: false, errors: ['unknown space'] };
    if (typeof text !== 'string' || !text.trim() || text.length > 500) {
      return { ok: false, errors: ['post must be 1 to 500 characters'] };
    }
    space.posts.push({ by: memberId, text: text.trim(), day: this.day });
    return { ok: true, errors: [] };
  }

  // --- Rivalries: friendly contests, agreed by both teams. ---
  // Step 1: this team proposes. Step 2: the other team accepts by
  // calling acceptRivalry on its own Team object with this team's id.
  // Scores are only friendly-contest points (goals finished, help
  // given), never harm to the other team.
  proposeRivalry(otherTeamId) {
    if (otherTeamId === this.id) return { ok: false, errors: ['a team cannot rival itself'] };
    if (this.rivalries.has(otherTeamId)) return { ok: false, errors: ['rivalry already exists'] };
    this.rivalries.set(otherTeamId, { otherTeamId, status: 'proposed', ourScore: 0, theirScore: 0 });
    return { ok: true, errors: [] };
  }

  acceptRivalry(otherTeamId) {
    const existing = this.rivalries.get(otherTeamId);
    if (existing && existing.status === 'active') return { ok: false, errors: ['rivalry already active'] };
    this.rivalries.set(otherTeamId, { otherTeamId, status: 'active', ourScore: 0, theirScore: 0 });
    return { ok: true, errors: [] };
  }

  endRivalry(otherTeamId) {
    // Either side can end a rivalry, any time, no penalty.
    if (!this.rivalries.has(otherTeamId)) return { ok: false, errors: ['no such rivalry'] };
    this.rivalries.delete(otherTeamId);
    return { ok: true, errors: [] };
  }

  scoreRivalry(otherTeamId, points) {
    const r = this.rivalries.get(otherTeamId);
    if (!r || r.status !== 'active') return { ok: false, errors: ['no active rivalry'] };
    r.ourScore = Math.max(0, r.ourScore + points);
    return { ok: true, errors: [], score: r.ourScore };
  }

  // --- Save: plain data, so a team can be stored and loaded back. ---
  toJSON() {
    return {
      version: 1, id: this.id, name: this.name, kind: this.kind,
      maxMembers: this.maxMembers, level: this.level, day: this.day,
      members: [...this.members.values()],
      invites: [...this.invites.values()],
      goals: this.goals,
      spaces: [...this.spaces.values()],
      rivalries: [...this.rivalries.values()],
    };
  }

  static fromJSON(data) {
    const team = new Team({ id: data.id, name: data.name, kind: data.kind, maxMembers: data.maxMembers });
    team.level = data.level || 1;
    team.day = data.day || 1;
    for (const m of data.members || []) team.members.set(m.id, m);
    for (const m of data.invites || []) team.invites.set(m.id, m);
    team.goals = data.goals || [];
    for (const s of data.spaces || []) team.spaces.set(s.id, s);
    for (const r of data.rivalries || []) team.rivalries.set(r.otherTeamId, r);
    return team;
  }
}

module.exports = { Team, ROLES, ROLE_LIST, validateMember };
