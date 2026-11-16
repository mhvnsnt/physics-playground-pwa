// Test for the on-disk models manifest: no binary claims, no auto profiles, no excluded content.
import { readFileSync } from 'node:fs';
const man = JSON.parse(readFileSync(new URL('../../content/on-disk-models.json', import.meta.url), 'utf8'));
let fails = [];
function check(cond, msg) { if (!cond) fails.push(msg); }
check(man.schema === 'physique-lab.on-disk-models/1', 'schema');
check(man.menu_wired.length === 10, 'menu_wired should be 10, got ' + man.menu_wired.length);
check(man.held_back.length === 17, 'held_back should be 17, got ' + man.held_back.length);
for (const m of man.menu_wired) {
  check(m.phone_glb_size <= 16 * 1024 * 1024, m.name + ' phone GLB over 16 MiB');
  check(m.profile.includes('defaults only') || m.profile.includes('none'), m.name + ' must not claim a measured profile');
  check(!/non-consensual|minors|system instruction/i.test(JSON.stringify(m)), m.name + ' excluded content in entry');
}
for (const h of man.held_back) check(h.route && h.reason, h.name + ' needs reason + route');
check(man.phone_test.startsWith('NOT DONE'), 'phone test must be NOT DONE unless actually run');
console.log(fails.length ? 'FAIL\n' + fails.join('\n') : 'ALL PASS: menu=10 held=17');
process.exit(fails.length ? 1 : 0);
