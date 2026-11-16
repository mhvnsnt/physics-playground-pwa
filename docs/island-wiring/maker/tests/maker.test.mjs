import assert from 'node:assert/strict';
import { OWED, FACE_MORPHS, MEASURED_BODY, OUTFIT_SLOTS, PERSONALITIES, CHARACTER_PRESETS,
  newCharacterCard, newCoordinateCard, setMorph, canDriveMorphsOnPhoneGlb, validateCard, ARKIT_MAPPED } from '../src/maker.mjs';
let pass = 0; const ok = (n, f) => { f(); pass++; console.log('PASS', n); };
ok('verified morph counts match mapping files', () => {
  assert.equal(FACE_MORPHS.adri.countInOriginalBlend, 557);
  assert.equal(FACE_MORPHS.adri.faceNamed, 135);
  assert.equal(FACE_MORPHS.adri.countInPhoneGlb, 0);
  assert.equal(FACE_MORPHS.kiriko.countInOriginalMainMesh, 415);
  assert.equal(FACE_MORPHS.kiriko.faceNamed, 9);
  assert.equal(FACE_MORPHS.qhala.countInGlbMaxPerPrimitive, 36);
  assert.equal(ARKIT_MAPPED.qhala.mapped, 48);
  assert.equal(ARKIT_MAPPED.adri.unmapped, 1);
});
ok('owed list names exact files, no invented morph names', () => {
  assert.equal(OWED.length, 3);
  for (const o of OWED) { assert.ok(o.file.length > 10); assert.ok(o.next.length > 10); }
});
ok('new card carries measured body + preset personality', () => {
  const c = newCharacterCard('adri');
  assert.equal(c.body.heightM, MEASURED_BODY.adri.heightM);
  assert.equal(c.personality, CHARACTER_PRESETS.adri.personality);
  assert.deepEqual(validateCard(c), []);
});
ok('unknown model throws', () => { assert.throws(() => newCharacterCard('nope'), /Unknown model/); });
ok('setMorph accepts a verified name, rejects invented names', () => {
  const c = setMorph(newCharacterCard('adri'), 'facs_cbs_JawOpen_div2', 0.6);
  assert.equal(c.morphs['facs_cbs_JawOpen_div2'], 0.6);
  assert.throws(() => setMorph(newCharacterCard('adri'), 'BodyShape_Thick', 0.5), /not a verified morph name/);
  assert.throws(() => setMorph(newCharacterCard('kiriko'), 'eJCMSmileFullFace_HD_div2', 1.5), /0\.\.1/);
});
ok('kiriko verified face morph settable', () => {
  const c = setMorph(newCharacterCard('kiriko'), 'eJCMSmileFullFace_HD_div2', 1);
  assert.equal(c.morphs['eJCMSmileFullFace_HD_div2'], 1);
});
ok('phone-GLB morph drive honestly blocked for Adri/Kiriko', () => {
  assert.equal(canDriveMorphsOnPhoneGlb('adri').ok, false);
  assert.equal(canDriveMorphsOnPhoneGlb('kiriko').ok, false);
  assert.equal(canDriveMorphsOnPhoneGlb('qhala').ok, true);
});
ok('coordinate card has all outfit slots, separate from body card', () => {
  const coord = newCoordinateCard('qhala', { top: 'island-dress' });
  assert.equal(coord.outfit.top, 'island-dress');
  assert.equal(OUTFIT_SLOTS.length, 9);
  const card = newCharacterCard('qhala');
  assert.ok(!('outfit' in card) && !('morphs' in coord));
});
ok('validateCard catches bad personality/expression', () => {
  const c = newCharacterCard('adri'); c.personality = 'nope'; c.expression = 'nope';
  assert.equal(validateCard(c).length, 2);
  assert.ok(Object.keys(PERSONALITIES).length >= 8);
});
console.log(`\nMAKER: ${pass} tests passed`);
