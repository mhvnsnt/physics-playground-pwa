// Build 7: companion + household. Builds on team-lifesim/sims-tamagotchi.js:
// a companion is a creature to care for (never a stand-in for a human), its
// mood is the average of its needs, care score grows it one stage per day at
// most. New here: household members share chores, so a care action done by
// any member counts once toward the household goal, and a missed day shows
// honestly as a lower mood, never as a punishment beyond that.
'use strict';
const { clamp } = require('./chimera-core');
function careScoreAfter(moodEnd, score) {
  if (moodEnd >= 50) return score + 10;
  if (moodEnd < 30) return Math.max(0, score - 5);
  return score;
}
function stageFor(score) {
  if (score >= 120) return 'adult';
  if (score >= 70) return 'teen';
  if (score >= 30) return 'child';
  return 'baby';
}
function householdChore(household, memberId, chore, amount = 1) {
  if (!household.members.includes(memberId)) return { ok: false, error: 'only household members do chores' };
  household.chores = household.chores || {};
  household.chores[chore] = (household.chores[chore] || 0) + amount;
  return { ok: true, chores: household.chores };
}
function moodOf(needs) {
  const vals = Object.values(needs || {});
  if (!vals.length) return 0;
  return Math.round(vals.reduce((a, b) => a + b, 0) / vals.length);
}
module.exports = { careScoreAfter, stageFor, householdChore, moodOf, clampNeeds: (n) => clamp(n, 0, 100) };
