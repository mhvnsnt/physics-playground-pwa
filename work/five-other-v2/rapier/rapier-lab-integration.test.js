// Integration test for the lab claim rule + solver, in Node.
// Claims must follow: tap on a dot -> claimed (true); tap elsewhere -> NOT claimed (false).
const { createRapierLab } = require('./rapier-lab-integration.js');
let failures = 0;
function check(name, cond, detail) {
  console.log((cond ? 'PASS' : 'FAIL') + ' ' + name + ' ' + detail);
  if (!cond) failures++;
}
const lab = createRapierLab();
check('tap on breast dot claims', lab.onPointerDown(100, 60) === true && lab.selected === 'breast', 'selected=' + lab.selected);
lab.onPointerUp();
check('tap on butt dot claims + selects butt', lab.onPointerDown(200, 60) === true && lab.selected === 'butt', 'selected=' + lab.selected);
lab.onPointerUp();
check('tap away from dots does NOT claim (OrbitControls keeps it)', lab.onPointerDown(500, 400) === false, '');
check('tap 43px from a dot does NOT claim (radius is 42)', lab.onPointerDown(100 + 43, 60) === false, '');
lab.onPointerDown(100, 60);
const before = lab.chains.breast.points[4].x;
lab.poke({ x: 0.5, y: 0, z: 0 });
check('poke moves selected chain tip', lab.chains.breast.points[4].x !== before, 'before=' + before + ' after=' + lab.chains.breast.points[4].x);
let settled = -1;
for (let s = 0; s < 600; s++) {
  lab.step(1 / 60);
  if (settled < 0 && Math.abs(lab.chains.breast.points[4].x) < 0.05) settled = s;
}
check('integrated chain settles within 10s', settled > 0 && settled < 600, 'settleStep=' + settled);
check('all chain tips finite, no NaN', Object.values(lab.chains).every((c) => c.points.every((p) => Number.isFinite(p.x) && Number.isFinite(p.y) && Number.isFinite(p.z))), '');
console.log(failures === 0 ? 'ALL INTEGRATION TESTS PASSED' : failures + ' INTEGRATION TESTS FAILED');
process.exit(failures === 0 ? 0 : 1);
