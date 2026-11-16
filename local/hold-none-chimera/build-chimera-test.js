'use strict';
/**
 * build-chimera-test.js — build the single-file Chimera test build.
 * Run: node build-chimera-test.js
 * Reads chimera-lab.js (the tested source) and inlines it into
 * chimera-test-build.html, so the test build can never drift from the
 * tested code. The HTML has no external files, no CDN, no model file,
 * no game file, and no explicit content — it is a systems demo:
 * world mixing, a moveset, rival memory, factions, calendar, needs,
 * creature sliders, and three jiggle dots you can tap.
 * After building, this script checks the output: the lab code is present,
 * every UI id the page script needs is present, and the inlined JS
 * passes node --check.
 */
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const dir = __dirname;
const labJs = fs.readFileSync(path.join(dir, 'chimera-lab.js'), 'utf8');
const html = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chimera Test Build — Physique Lab systems demo (private test)</title>
<style>
body{font-family:system-ui,sans-serif;max-width:720px;margin:0 auto;padding:16px;line-height:1.5}
button{margin:2px;padding:8px 12px} canvas{border:1px solid #888;background:#111;display:block;margin:8px 0}
.card{border:1px solid #ccc;padding:12px;margin:12px 0} .bar{height:12px;background:#ddd} .bar>i{display:block;height:12px;background:#4a8}
small{color:#555}
</style></head><body>
<h1>Chimera Test Build</h1>
<p>Private test build for Jay's Lyra hobby project. This page mixes <b>bits and pieces</b> —
town, arena, studio, lab, wilds — it is <b>not</b> any one game, and it holds no game file,
no model file, and no explicit content. Tap the dots to poke them.</p>
<div class="card"><h2>1. Mix worlds</h2>
<div id="worldBtns"></div><p id="mixOut"></p></div>
<div class="card"><h2>2. Lab — tap a dot</h2>
<canvas id="labCanvas" width="660" height="220"></canvas><p><small>Tap near a dot to poke it. Everything else is just the canvas.</small></p></div>
<div class="card"><h2>3. Arena — moveset + rival</h2>
<p id="moveOut"></p><button id="winBtn">I won a bout</button> <button id="loseBtn">I lost a bout</button>
<p id="rivalOut"></p></div>
<div class="card"><h2>4. Town — day, bonds, needs, factions</h2>
<button id="dayBtn">Next day</button> <button id="bondBtn">Spend time with Mia (+10)</button>
<button id="honorBtn">Help the town (+10 honour)</button>
<p id="townOut"></p></div>
<div class="card"><h2>5. Wilds — creature sliders</h2>
<label>Body <input id="slBody" type="range" min="0" max="100" value="60"></label>
<label>Bulk <input id="slBulk" type="range" min="0" max="100" value="70"></label>
<p id="creatureOut"></p></div>
<p><small>Adults-only project. Character cards in the full project must declare adultsOnly: true.
This demo holds no character card and no model. Source: chimera-lab.js (tested, see chimera-test-log.md).
Not pushed anywhere by the test build itself — the parent pushes the files to the private repo.</small></p>
<script>
${labJs}
</script>
<script>
(function(){
  var C = window.ChimeraLab;
  var worlds = ['town','arena','studio','lab','wilds'];
  var picked = ['town','arena','lab'];
  var btnBox = document.getElementById('worldBtns');
  worlds.forEach(function(id){
    var b = document.createElement('button'); b.textContent = C.WORLDS[id].name;
    b.onclick = function(){
      picked = picked.includes(id) ? picked.filter(function(x){return x!==id;}) : picked.concat([id]);
      renderMix();
    };
    btnBox.appendChild(b);
  });
  function renderMix(){
    var m = C.createMix(picked);
    document.getElementById('mixOut').textContent = m.ok
      ? 'Mix: ' + m.worlds.join(' + ') + ' | Systems: ' + m.systems.join(', ') + ' | Spots: ' + m.slots.join(', ')
      : 'Mix error: ' + m.errors.join('; ');
  }
  renderMix();
  // Lab dots
  var cv = document.getElementById('labCanvas'), ctx = cv.getContext('2d');
  var dots = [120, 330, 540].map(function(x, i){
    return { x: x, y: 110, s: new C.SpringPoint({ stiffness: 120, damping: 12 }) };
  });
  cv.addEventListener('pointerdown', function(e){
    var r = cv.getBoundingClientRect();
    var x = e.clientX - r.left, y = e.clientY - r.top;
    dots.forEach(function(d){ if (Math.hypot(d.x - x, d.y - y) <= 42) d.s.poke(6); });
  });
  (function loop(){
    ctx.clearRect(0, 0, cv.width, cv.height);
    dots.forEach(function(d){
      var off = d.s.step(1/60) * 8;
      ctx.beginPath(); ctx.arc(d.x, d.y + off, 26, 0, Math.PI * 2);
      ctx.fillStyle = '#e8a'; ctx.fill();
    });
    requestAnimationFrame(loop);
  })();
  // Arena
  var moves = { moves: [
    { id: 'jab', name: 'Jab', frames: { startup: 5, active: 3, recovery: 8 }, damage: 4 },
    { id: 'kick', name: 'Kick', frames: { startup: 9, active: 4, recovery: 14 }, damage: 9 }
  ]};
  document.getElementById('moveOut').textContent =
    'Moveset valid: ' + C.validateMoveset(moves).ok + ' — ' + moves.map(function(m){return m.name;}).join(', ');
  var mem = new C.RivalMemory();
  function rivalText(){
    var r = mem.get('rival-1');
    document.getElementById('rivalOut').textContent = r
      ? 'Rival record — wins ' + r.wins + ', losses ' + r.losses + ', streak ' + r.streak + ', tag: ' + r.tag
      : 'No bouts yet against rival-1.';
  }
  document.getElementById('winBtn').onclick = function(){ mem.recordResult('rival-1', true); rivalText(); };
  document.getElementById('loseBtn').onclick = function(){ mem.recordResult('rival-1', false); rivalText(); };
  rivalText();
  // Town
  var cal = new C.Calendar(), fac = new C.Factions(), needs = { energy: 80, hunger: 80, mood: 80 };
  function townText(){
    document.getElementById('townOut').textContent =
      'Day ' + cal.day + ' (' + cal.weekday() + ') | Mia bond: ' + JSON.stringify(cal.bonds) +
      ' | Honour ' + fac.honor + ' (' + fac.standing() + ')' +
      ' | Energy ' + Math.round(needs.energy) + ', Hunger ' + Math.round(needs.hunger) + ', Mood ' + Math.round(needs.mood);
  }
  document.getElementById('dayBtn').onclick = function(){ cal.advanceDay(); needs = C.tickNeeds(needs, 8); townText(); };
  document.getElementById('bondBtn').onclick = function(){ cal.addBond('Mia', 10); townText(); };
  document.getElementById('honorBtn').onclick = function(){ fac.addHonor(10); townText(); };
  townText();
  // Creature
  function creatureText(){
    var c = C.createCreature({ body: +document.getElementById('slBody').value, bulk: +document.getElementById('slBulk').value });
    document.getElementById('creatureOut').textContent = 'Creature: body ' + c.body + ', bulk ' + c.bulk + ', limbs ' + c.limbs + ', tail ' + c.tail + ', ears ' + c.ears;
  }
  document.getElementById('slBody').oninput = creatureText;
  document.getElementById('slBulk').oninput = creatureText;
  creatureText();
})();
</script></body></html>
`;
const outPath = path.join(dir, 'chimera-test-build.html');
fs.writeFileSync(outPath, html);
// Checks: lab code present, every UI id present, inlined JS syntax-checks.
const needIds = ['worldBtns', 'mixOut', 'labCanvas', 'moveOut', 'winBtn', 'loseBtn', 'rivalOut', 'dayBtn', 'bondBtn', 'honorBtn', 'townOut', 'slBody', 'slBulk', 'creatureOut'];
for (const id of needIds) {
  if (!html.includes(`id="${id}"`)) throw new Error(`Missing UI id in build: ${id}`);
}
if (!html.includes('ChimeraLab') || !html.includes('createMix')) throw new Error('Lab code not inlined');
const tmp = path.join(dir, '.build-check.js');
fs.writeFileSync(tmp, labJs);
const chk = spawnSync('node', ['--check', tmp], { encoding: 'utf8' });
fs.unlinkSync(tmp);
if (chk.status !== 0) throw new Error(`Inlined lab JS failed node --check: ${chk.stderr}`);
console.log(`Built ${outPath} (${Buffer.byteLength(html)} bytes, ${needIds.length} UI ids present, lab JS syntax OK)`);
