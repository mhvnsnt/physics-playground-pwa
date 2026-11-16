'use strict';
/**
 * yarn-runner.js — a small, original Yarn-pattern dialogue runner for the
 * phone lab. It is NOT the official Yarn Spinner (Unity/C#) package.
 * It reads the same shapes Yarn Spinner uses — nodes, Speaker: lines,
 * -> choices, <<set $var to value>>, <<jump Node>>, <<if $var>> gates —
 * so scripts written here can move to real Yarn Spinner in Unreal/Unity
 * later without rewriting the words. Full Yarn (markup, functions, smart
 * variables, localisation line IDs) is NOT implemented here; that is the
 * Unreal/Unity step, not this file. See tools-wiring.md, Yarn Spinner row.
 *
 * Script shape:
 *   title: Greet
 *   ---
 *   Mia: Hello.
 *   -> Nice to meet you.
 *       <<set $met to true>>
 *       Mia: Likewise.
 *       <<jump End>>
 *   -> Bye.
 *       <<jump End>>
 *   ===
 *   title: End
 *   ---
 *   Mia: See you.
 *   ===
 */
function parseValue(raw) {
  const v = raw.trim();
  if (v === 'true') return true;
  if (v === 'false') return false;
  if (/^-?\d+(\.\d+)?$/.test(v)) return Number(v);
  return v.replace(/^"(.*)"$/, '$1');
}

function parseScript(text) {
  const nodes = {};
  for (const chunk of text.split(/^===\s*$/m)) {
    const lines = chunk.split('\n').map((l) => l.replace(/\r$/, ''));
    const titleLine = lines.find((l) => l.startsWith('title:'));
    if (!titleLine) continue;
    const title = titleLine.slice('title:'.length).trim();
    const body = lines.slice(lines.indexOf(titleLine) + 1).filter((l) => l.trim() !== '---' && l.trim() !== '');
    nodes[title] = parseItems(body, 0);
  }
  return nodes;
}

// Parse a list of lines at one indent level into items.
function parseItems(lines, baseIndent) {
  const items = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    const indent = line.match(/^ */)[0].length;
    const text = line.trim();
    if (indent < baseIndent) break;
    if (text.startsWith('-> ')) {
      // A choice group: consecutive -> options at this level.
      const options = [];
      while (i < lines.length) {
        const oLine = lines[i];
        const oIndent = oLine.match(/^ */)[0].length;
        const oText = oLine.trim();
        if (oIndent !== indent || !oText.startsWith('-> ')) break;
        const gateMatch = oText.match(/<<if\s+(\$\w+)\s*>>\s*$/);
        const label = oText.slice(3).replace(/<<if\s+\$\w+\s*>>\s*$/, '').trim();
        const gate = gateMatch ? gateMatch[1] : null;
        i++;
        const body = [];
        while (i < lines.length) {
          const bLine = lines[i];
          const bIndent = bLine.match(/^ */)[0].length;
          if (bIndent <= indent) break;
          body.push(bLine);
          i++;
        }
        options.push({ label, gate, body: parseItems(body, indent + 1) });
      }
      items.push({ kind: 'choices', options });
      continue;
    }
    if (text.startsWith('<<set ')) {
      const m = text.match(/<<set\s+(\$\w+)\s+to\s+(.+?)>>/);
      if (m) items.push({ kind: 'set', var: m[1], value: parseValue(m[2]) });
    } else if (text.startsWith('<<jump ')) {
      const m = text.match(/<<jump\s+(\S+)\s*>>/);
      if (m) items.push({ kind: 'jump', node: m[1] });
    } else if (text.includes(':')) {
      const idx = text.indexOf(':');
      items.push({ kind: 'line', speaker: text.slice(0, idx).trim(), text: text.slice(idx + 1).trim() });
    }
    i++;
  }
  return items;
}

class YarnRunner {
  constructor(nodes, startNode) {
    this.nodes = nodes; this.vars = {};
    this.stack = [{ items: nodes[startNode] || [], index: 0 }];
    this.ended = !nodes[startNode];
  }
  // Advance one step. Returns a line, a choices object, or { type: 'end' }.
  step() {
    while (this.stack.length && !this.ended) {
      const frame = this.stack[this.stack.length - 1];
      if (frame.index >= frame.items.length) { this.stack.pop(); continue; }
      const item = frame.items[frame.index++];
      if (item.kind === 'line') return { type: 'line', speaker: item.speaker, text: item.text };
      if (item.kind === 'set') { this.vars[item.var] = item.value; continue; }
      if (item.kind === 'jump') {
        if (!this.nodes[item.node]) { this.ended = true; return { type: 'end' }; }
        this.stack = [{ items: this.nodes[item.node], index: 0 }];
        continue;
      }
      if (item.kind === 'choices') {
        const visible = item.options.filter((o) => !o.gate || this.vars[o.gate]);
        if (visible.length === 0) continue;
        this._pending = visible;
        return { type: 'choices', options: visible.map((o) => o.label) };
      }
    }
    this.ended = true;
    return { type: 'end' };
  }
  choose(index) {
    const opt = (this._pending || [])[index];
    this._pending = null;
    if (!opt) throw new Error(`No such choice: ${index}`);
    this.stack.push({ items: opt.body, index: 0 });
    return this.step();
  }
}

module.exports = { parseScript, YarnRunner };
