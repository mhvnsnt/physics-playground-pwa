// Physique Lab — Extra-3 B: Yarn Spinner dialogue runner STUB (Yarn ONLY, not Ink).
// Plain version: this reads the short script in B-dialogue.yarn, shows one
// line at a time, offers the choices, and runs <<set>> / <<jump>> / <<if>>.
// It is a skeleton, NOT a full Yarn Spinner. Supported subset, exactly:
//   - Node headers: `title: Name`, then `---`, body, then `===`
//   - Speaker lines: `Name: text` (or plain text with no speaker)
//   - Options: `-> Label [[Node]]` (the form used in B-dialogue.yarn)
//     and `-> Label [[Label|Node]]`. A bare `-> [[Node]]` uses the node
//     name as its label. Any other option line is rejected loudly
//     instead of misread — see parse errors below.
//   - Commands: `<<set $var to <number>>>`, `<<jump Node>>`
//   - Conditions: `<<if $var >|<|>=|<=|== <number>>>`, `<<else>>`, `<<endif>>`
// Everything else (functions, visits, tags, markup, localisation, full
// Yarn Spinner compilation) is OUT of scope for this stub and must come
// from real Yarn Spinner later. Do not claim this stub "runs Yarn" in
// general — it runs the subset above, on the script shipped with it.
//
// Needs wiring: the runner never edits needs itself. It reports every
// variable change through onVariable(name, value), and the host maps
// that to clock-needs restore() (see B-life-sim-wiring.md). That keeps
// the 0..100 clamp in exactly one place: clock-needs.js.
// No engine, no DOM, no network. Runnable with plain node.

export function parseYarn(text) {
  const nodes = {};
  const chunks = text.split(/^===\s*$/m).map((c) => c.trim()).filter(Boolean);
  for (const chunk of chunks) {
    const lines = chunk.split('\n').map((l) => l.trim()).filter((l) => l && !l.startsWith('//'));
    const titleLine = lines.find((l) => l.startsWith('title:'));
    if (!titleLine) throw new Error('Yarn stub: node missing "title:" header');
    const title = titleLine.slice('title:'.length).trim();
    const bodyStart = lines.indexOf('---');
    if (bodyStart === -1) throw new Error(`Yarn stub: node "${title}" missing "---" separator`);
    const steps = [];
    for (const raw of lines.slice(bodyStart + 1)) {
      if (raw.startsWith('->')) {
        const m = raw.match(/^->\s*(.*?)\s*\[\[(?:[^|\]]+\|)?([^\]]+)\]\]\s*$/);
        if (!m) throw new Error(`Yarn stub: unsupported option line: ${raw}`);
        const label = m[1].trim() || m[2].trim();
        steps.push({ type: 'options', options: [{ label, target: m[2].trim() }] });
        continue;
      }
      const setMatch = raw.match(/^<<set\s+\$(\w+)\s+to\s+(-?\d+(?:\.\d+)?)\s*>>$/);
      if (setMatch) { steps.push({ type: 'set', name: setMatch[1], value: Number(setMatch[2]) }); continue; }
      const jumpMatch = raw.match(/^<<jump\s+(\w+)\s*>>$/);
      if (jumpMatch) { steps.push({ type: 'jump', target: jumpMatch[1] }); continue; }
      const ifMatch = raw.match(/^<<if\s+\$(\w+)\s*(>=|<=|==|>|<)\s+(-?\d+(?:\.\d+)?)\s*>>$/);
      if (ifMatch) { steps.push({ type: 'if', name: ifMatch[1], op: ifMatch[2], value: Number(ifMatch[3]) }); continue; }
      if (raw === '<<else>>') { steps.push({ type: 'else' }); continue; }
      if (raw === '<<endif>>') { steps.push({ type: 'endif' }); continue; }
      if (raw.startsWith('<<')) throw new Error(`Yarn stub: unsupported command: ${raw}`);
      const speaker = raw.match(/^([^:]{1,40}):\s+(.+)$/);
      steps.push(speaker
        ? { type: 'line', speaker: speaker[1].trim(), text: speaker[2].trim() }
        : { type: 'line', speaker: null, text: raw });
    }
    if (nodes[title]) throw new Error(`Yarn stub: duplicate node title "${title}"`);
    nodes[title] = steps;
  }
  return nodes;
}

// Runs one node, collecting consecutive options into one choice step.
// Returns { lines, options, variables } — the host renders lines, picks
// an option (or auto-picks options[0] when autoChoose is true), then
// calls runNode(target) for the next node. Keeping nodes separate (not
// auto-following jumps forever) is deliberate: the "End -> jump Start"
// loop in B-dialogue.yarn would otherwise run forever in a stub.
export function createRunner(scriptText, { onVariable = () => {} } = {}) {
  const nodes = parseYarn(scriptText);
  const variables = {};
  function evalCondition(step) {
    const v = variables[step.name] ?? 0;
    switch (step.op) {
      case '>': return v > step.value;
      case '<': return v < step.value;
      case '>=': return v >= step.value;
      case '<=': return v <= step.value;
      case '==': return v === step.value;
      default: throw new Error(`Yarn stub: bad operator ${step.op}`);
    }
  }
  function runNode(title) {
    const steps = nodes[title];
    if (!steps) throw new Error(`Yarn stub: unknown node "${title}"`);
    const lines = [];
    let options = [];
    let skipping = false; // inside a false <<if>> branch
    let seenElse = false;
    for (const step of steps) {
      if (step.type === 'if') { skipping = !evalCondition(step); seenElse = false; continue; }
      if (step.type === 'else') { if (seenElse) throw new Error('Yarn stub: double <<else>>'); skipping = !skipping; seenElse = true; continue; }
      if (step.type === 'endif') { skipping = false; seenElse = false; continue; }
      if (skipping) continue;
      if (step.type === 'line') { lines.push({ speaker: step.speaker, text: step.text }); continue; }
      // Consecutive option lines belong to one choice step, so collect
      // them all instead of stopping at the first (Start has three).
      if (step.type === 'options') { options.push(...step.options); continue; }
      if (step.type === 'set') { variables[step.name] = step.value; onVariable(step.name, step.value); continue; }
      if (step.type === 'jump') return { lines, options: [], jumpTo: step.target, variables: { ...variables } };
    }
    return { lines, options, jumpTo: null, variables: { ...variables } };
  }
  return { nodes: Object.keys(nodes), variables: () => ({ ...variables }), runNode };
}
