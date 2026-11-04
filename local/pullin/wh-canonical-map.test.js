// Node test for wh-canonical-map.json. Run: node ~/workspace/pullin-1to6/wh-canonical-map.test.js
'use strict';
var map = require('./wh-canonical-map.json');
var assert = require('assert');
function resolve(sourceMap, name) {
  var clean = name.replace(/^mixamorig:/, '');
  return sourceMap.map[clean] || null;
}
// Mixamo49: every required_for_rig_check bone resolves, and Spine2 -> Chest.
var required = map.canonical.required_for_rig_check;
var unresolved = required.filter(function (b) {
  return !Object.values(map.maps.mixamo49.map).includes(b);
});
assert.deepStrictEqual(unresolved, [], 'Mixamo49 must resolve all rig-check bones');
assert.strictEqual(resolve(map.maps.mixamo49, 'mixamorig:Spine2'), 'Chest');
assert.strictEqual(resolve(map.maps.mixamo49, 'LeftToeBase'), 'LeftToeBase');
console.log('PASS Mixamo49 resolves all ' + required.length + ' rig-check bones; mixamorig:Spine2 -> Chest');
// Rigify13: resolves 13, and the 4 missing bones are FLAGGED, not silently dropped.
assert.strictEqual(Object.keys(map.maps.rigify13.map).length, 13);
assert.deepStrictEqual(map.maps.rigify13.missing, ['LeftForeArm', 'LeftHand', 'RightForeArm', 'RightHand']);
assert.strictEqual(resolve(map.maps.rigify13, 'shoulder.L'), 'LeftArm');
console.log('PASS Rigify13 resolves 13 bones, missing forearms/hands explicitly flagged');
// Physique Lab universal jobs: all 21 standard jobs map to canonical bones.
var jobs = Object.keys(map.physique_lab_universal_jobs_to_canonical);
assert.strictEqual(jobs.length, 21);
jobs.forEach(function (j) {
  assert.ok(map.canonical.bones.includes(map.physique_lab_universal_jobs_to_canonical[j]), j);
});
console.log('PASS Physique Lab 21 standard jobs all map to WH-Canonical-22 bones');
console.log('ALL retarget-map tests passed (data only, no Godot code)');
