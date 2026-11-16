// Yarn-pattern dialogue runner (original, small). Same shape as
// tools/yarn-runner.js: title nodes, `Speaker: line`, `-> choice`,
// `<<set $var to value>>`, `<<jump Node>>`, `<<if $var>>` gates.
// The runner NEVER touches needs directly: it reports variable changes and
// the host (life-sim) maps each one once. Full Yarn Spinner runtime is the
// later Unreal/Unity step, not claimed here.
'use strict';
function parseYarn(text) {
  const nodes = {}; let current = null;
  for (const raw of String(text).split('\n')) {
    const line = raw.trim();
    if (line.startsWith('title:')) { current = line.slice(6).trim(); nodes[current] = []; continue; }
    if (!current || !line || line === '---' || line === '===') continue;
    nodes[current].push(line);
  }
  return nodes;
}
function runYarn(text, start, choices) {
  const nodes = parseYarn(text); const vars = {}; const spoken = []; const queue = [start];
  const picked = Array.isArray(choices) ? [...choices] : [];
  let guard = 0;
  while (queue.length && guard++ < 200) {
    const name = queue.shift(); const lines = nodes[name]; if (!lines) return { ok: false, error: 'node not found: ' + name, spoken, vars };
    let i = 0;
    while (i < lines.length) {
      const line = lines[i++];
      if (line.startsWith('<<set ')) { const m = line.match(/<<set \$(\w+) to (.+)>>/); if (m) vars[m[1]] = m[2].trim() === 'true' ? true : m[2].trim() === 'false' ? false : (Number(m[2]) || m[2].trim()); continue; }
      if (line.startsWith('<<jump ')) { queue.push(line.match(/<<jump (\w+)>>/)[1]); break; }
      if (line.startsWith('<<if ')) { const v = line.match(/<<if \$(\w+)>>/)[1]; if (!vars[v]) { while (i < lines.length && !lines[i].startsWith('<<endif>>')) i++; } continue; }
      if (line.startsWith('-> ')) {
        // Collect the choice block; pick the first queued choice index, else 0.
        const options = [line.slice(3).trim()];
        while (i < lines.length && lines[i].startsWith('-> ')) options.push(lines[i++].slice(3).trim());
        const idx = picked.length ? picked.shift() : 0;
        spoken.push('CHOICE: ' + (options[idx] ?? options[0])); continue;
      }
      if (line.startsWith('<<')) continue;
      spoken.push(line);
    }
  }
  return { ok: true, spoken, vars };
}
module.exports = { parseYarn, runYarn };
