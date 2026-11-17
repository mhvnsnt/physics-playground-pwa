// fsmp-xml.mjs — FSMP physics XML reader (JS port).
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code (no code
// copied from FSMP/BodySlide — translated from the S3 study's specification
// of the format, which itself was read from the clones on disk).
// Licence of the PORT: GPL-3.0 (FSMP is GPL-3.0; the ported module stays
// GPL-3.0 with its LICENSE carried).
//
// What it reproduces (S3, study/S3-xml-format.md):
//  - Value converters EXACTLY: float (trim, FIRST comma -> '.', strip one
//    leading '+', full consumption, no inf/nan), int (prefix test on the
//    trimmed +-UNSTRIPPED string: 0x -> hex, leading 0 len>1 -> octal,
//    else decimal; '+0x10' FAILS), bool (exact true/1/false/0 only).
//  - vector3 / quaternion (zero -> identity, else normalised) / axis-angle
//    (zero axis -> (1,0,0), angle 0; radians) / transform readers.
//  - Templates: *-default nodes (named / unnamed family-wide), template= /
//    extends= chains resolved transitively, concrete child wins; collision
//    tags have REPLACE semantics (any written wipes the inherited list);
//    frame tags: only the LAST is effective.
//  - Bone naming: case-folded match; a bone is created at FIRST mention in
//    document order (a <bone>, a constraint bodyA/bodyB, or a shape
//    collision bone ref); later duplicate <bone> is silently inert.
//  - UTF-16 input with BOM detection (BodySlide behaviour); empty elements
//    synthesised as start+end (FSMP behaviour).
//
// What it does NOT do (XSD-ONLY until description.xsd is fetched — see
// W10-CHECKPOINT.md): full per-element child inventory, required-vs-optional,
// enum sets. Unknown fields are kept as raw text and listed in `warnings`
// so nothing is silently dropped or invented.

export const FSMP_XML_VERSION = '1.0';

// ---------------------------------------------------------------------------
// Minimal XML parser (subset: elements, attributes, text, comments, PI,
// declaration, CDATA, self-closing tags, predefined + numeric entities).
// FSMP physics XMLs use only this subset. Throws on malformed input.
// ---------------------------------------------------------------------------

const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };

function decodeEntities(s) {
  return s.replace(/&(#x[0-9a-fA-F]+|#\d+|[a-zA-Z]+);/g, (m, e) => {
    if (e[0] === '#') {
      const cp = e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      if (Number.isNaN(cp) || cp < 0 || cp > 0x10ffff) throw new Error(`invalid character reference: ${m}`);
      return String.fromCodePoint(cp);
    }
    if (e in ENTITIES) return ENTITIES[e];
    throw new Error(`unknown entity: ${m}`);
  });
}

export function parseXml(text) {
  // text: string (already decoded to UTF-8/UTF-16 JS string by the caller).
  let i = 0;
  const n = text.length;
  const stack = [];
  let root = null;

  function err(msg) { throw new Error(`XML parse error at offset ${i}: ${msg}`); }
  function skipWs() { while (i < n && /\s/.test(text[i])) i++; }

  function parseName() {
    const m = /^[A-Za-z_][A-Za-z0-9_.:-]*/.exec(text.slice(i));
    if (!m) err('expected element/attribute name');
    i += m[0].length;
    return m[0];
  }

  function parseAttrs() {
    const attrs = {};
    for (;;) {
      skipWs();
      if (i >= n) err('unterminated start tag');
      if (text[i] === '/' || text[i] === '>') return attrs;
      const name = parseName();
      skipWs();
      if (text[i] !== '=') err(`expected '=' after attribute ${name}`);
      i++;
      skipWs();
      const q = text[i];
      if (q !== '"' && q !== "'") err(`attribute ${name} value must be quoted`);
      i++;
      const end = text.indexOf(q, i);
      if (end === -1) err(`unterminated attribute ${name}`);
      attrs[name] = decodeEntities(text.slice(i, end));
      i = end + 1;
    }
  }

  while (i < n) {
    if (text[i] !== '<') {
      // Text content.
      const end = text.indexOf('<', i);
      const chunk = text.slice(i, end === -1 ? n : end);
      i = end === -1 ? n : end;
      const top = stack[stack.length - 1];
      if (top) top.children.push({ type: 'text', text: decodeEntities(chunk) });
      continue;
    }
    if (text.startsWith('<!--', i)) {
      const end = text.indexOf('-->', i + 4);
      if (end === -1) err('unterminated comment');
      i = end + 3;
      continue;
    }
    if (text.startsWith('<![CDATA[', i)) {
      const end = text.indexOf(']]>', i + 9);
      if (end === -1) err('unterminated CDATA');
      const top = stack[stack.length - 1];
      if (top) top.children.push({ type: 'text', text: text.slice(i + 9, end) });
      i = end + 3;
      continue;
    }
    if (text.startsWith('<?', i) || text.startsWith('<!', i)) {
      const end = text.indexOf('>', i + 2);
      if (end === -1) err('unterminated declaration/PI');
      i = end + 1;
      continue;
    }
    if (text.startsWith('</', i)) {
      i += 2;
      const name = parseName();
      skipWs();
      if (text[i] !== '>') err(`expected '>' in end tag ${name}`);
      i++;
      const top = stack.pop();
      if (!top || top.name !== name) err(`mismatched end tag </${name}>`);
      if (stack.length === 0) root = top;
      continue;
    }
    // Start tag.
    i++;
    const name = parseName();
    const attrs = parseAttrs();
    let selfClosing = false;
    if (text[i] === '/') { selfClosing = true; i++; }
    if (text[i] !== '>') err(`expected '>' in start tag ${name}`);
    i++;
    const el = { type: 'element', name, attrs, children: [] };
    const top = stack[stack.length - 1];
    if (top) top.children.push(el);
    if (!selfClosing) stack.push(el);
    else if (stack.length === 0) root = el;
  }
  if (stack.length) err(`unclosed element <${stack[stack.length - 1].name}>`);
  if (!root) err('no root element');
  return root;
}

// Decode a byte buffer to string, honouring a UTF-16 BOM (BodySlide
// behaviour: FF FE little-endian / FE FF big-endian; no BOM -> UTF-8).
export function decodeXmlBytes(bytes) {
  const u8 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  if (u8.length >= 2 && u8[0] === 0xff && u8[1] === 0xfe) {
    return new TextDecoder('utf-16le').decode(u8.subarray(2));
  }
  if (u8.length >= 2 && u8[0] === 0xfe && u8[1] === 0xff) {
    return new TextDecoder('utf-16be').decode(u8.subarray(2));
  }
  return new TextDecoder('utf-8').decode(u8);
}

// ---------------------------------------------------------------------------
// Value converters — reproduce S3 §3 exactly. All throw on bad input.
// ---------------------------------------------------------------------------

function trimAscii(s) { return s.replace(/^[\t\n\v\f\r ]+|[\t\n\v\f\r ]+$/g, ''); }

export function convertFloat(raw) {
  let s = trimAscii(String(raw));
  const comma = s.indexOf(',');
  if (comma !== -1) s = s.slice(0, comma) + '.' + s.slice(comma + 1);
  if (s.startsWith('+')) s = s.slice(1);
  // Full-consumption decimal/scientific float; no hex, no inf/nan.
  if (!/^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(s)) {
    throw new Error(`not a float value: ${JSON.stringify(raw)}`);
  }
  const v = Number(s);
  if (!Number.isFinite(v)) throw new Error(`not a float value: ${JSON.stringify(raw)}`);
  return v;
}

export function convertInt(raw) {
  const s0 = trimAscii(String(raw));
  let s = s0;
  if (s.startsWith('+')) s = s.slice(1);
  // Radix detection on the TRIMMED, +-UNSTRIPPED string (S3 §3.2 quirk:
  // '+0x10' therefore FAILS — the prefix test sees '+' first).
  let radix = 10;
  let digits = s;
  if (s0.startsWith('0x')) { radix = 16; digits = s.slice(2); }
  else if (s0.length > 1 && s0[0] === '0') { radix = 8; digits = s.slice(1); }
  if (radix === 16 && !/^[0-9a-fA-F]+$/.test(digits)) throw new Error(`not a int value: ${JSON.stringify(raw)}`);
  if (radix === 8 && !/^[0-7]+$/.test(digits)) throw new Error(`not a int value: ${JSON.stringify(raw)}`);
  if (radix === 10 && !/^[+-]?\d+$/.test(s)) throw new Error(`not a int value: ${JSON.stringify(raw)}`);
  const neg = s.startsWith('-');
  const mag = parseInt(digits.replace(/^[+-]/, ''), radix);
  if (!Number.isSafeInteger(mag)) throw new Error(`not a int value: ${JSON.stringify(raw)}`);
  const v = neg ? -mag : mag;
  if (v < -2147483648 || v > 2147483647) throw new Error(`not a int value: ${JSON.stringify(raw)}`);
  return v;
}

export function convertBool(raw) {
  const s = trimAscii(String(raw));
  if (s === 'true' || s === '1') return true;
  if (s === 'false' || s === '0') return false;
  throw new Error(`not a boolean: ${JSON.stringify(raw)}`);
}

// ---------------------------------------------------------------------------
// Composite readers (S3 §3.4).
// ---------------------------------------------------------------------------

function getAttr(el, name, def) {
  if (Object.prototype.hasOwnProperty.call(el.attrs, name)) return el.attrs[name];
  if (def !== undefined) return def;
  throw new Error(`missing attribute : ${name}`);
}

export function readVector3(el) {
  return {
    x: convertFloat(getAttr(el, 'x')),
    y: convertFloat(getAttr(el, 'y')),
    z: convertFloat(getAttr(el, 'z')),
  };
}

export function readQuaternion(el) {
  const x = convertFloat(getAttr(el, 'x'));
  const y = convertFloat(getAttr(el, 'y'));
  const z = convertFloat(getAttr(el, 'z'));
  const w = convertFloat(getAttr(el, 'w'));
  const len = Math.hypot(x, y, z, w);
  if (len === 0) return { x: 0, y: 0, z: 0, w: 1 };
  return { x: x / len, y: y / len, z: z / len, w: w / len };
}

export function readAxisAngle(el) {
  const x = convertFloat(getAttr(el, 'x'));
  const y = convertFloat(getAttr(el, 'y'));
  const z = convertFloat(getAttr(el, 'z'));
  const angle = convertFloat(getAttr(el, 'angle'));
  const len = Math.hypot(x, y, z);
  if (len === 0) return { axis: { x: 1, y: 0, z: 0 }, angle: 0 };
  return { axis: { x: x / len, y: y / len, z: z / len }, angle };
}

function elementChildren(el, name) {
  return el.children.filter((c) => c.type === 'element' && c.name === name);
}
function elementText(el) {
  return el.children.filter((c) => c.type === 'text').map((c) => c.text).join('');
}

export function readTransform(el) {
  const out = { basis: { x: 0, y: 0, z: 0, w: 1 }, origin: { x: 0, y: 0, z: 0 } };
  for (const c of el.children) {
    if (c.type !== 'element') continue;
    if (c.name === 'basis') out.basis = readQuaternion(c);
    else if (c.name === 'basis-axis-angle') {
      const aa = readAxisAngle(c);
      // Axis-angle -> quaternion.
      const s = Math.sin(aa.angle / 2);
      out.basis = {
        x: aa.axis.x * s, y: aa.axis.y * s, z: aa.axis.z * s,
        w: Math.cos(aa.angle / 2),
      };
    } else if (c.name === 'origin') out.origin = readVector3(c);
    // Unknown children are silently skipped (S3 §3.4).
  }
  return out;
}

// ---------------------------------------------------------------------------
// Field typing — fields proven by S3 + the real tassel example. Unknown
// fields are kept as raw text and reported in `warnings` (never invented).
// ---------------------------------------------------------------------------

const FIELD_TYPES = {
  // bone
  mass: 'float',
  inertia: 'vector3',
  centerOfMassTransform: 'transform',
  linearDamping: 'scalar-or-vector3', // scalar for bones, vector3 for constraints
  angularDamping: 'scalar-or-vector3',
  friction: 'float',
  restitution: 'float',
  'gravity-factor': 'float',
  'wind-factor': 'float',
  'margin-multiplier': 'float',
  // generic-constraint
  useLinearReferenceFrameA: 'bool',
  linearLowerLimit: 'vector3',
  linearUpperLimit: 'vector3',
  angularLowerLimit: 'vector3',
  angularUpperLimit: 'vector3',
  linearStiffness: 'vector3',
  angularStiffness: 'vector3',
  linearEquilibrium: 'vector3',
  angularEquilibrium: 'vector3',
  // conetwist limits (aliases canonicalised)
  limitZ: 'float', coneLimit: 'float', swingSpan1: 'float',
  limitY: 'float', planeLimit: 'float', swingSpan2: 'float',
  limitX: 'float', twistLimit: 'float', twistSpan: 'float',
  // stiffspring (XML tag names from the shipped tassel file, S3 §4:
  // minDistanceFactor/maxDistanceFactor/equilibrium are the XML fields;
  // minDistance/maxDistance/equilibriumPoint are the resolved values the
  // loader computes from them — both spellings are typed)
  minDistance: 'float',
  maxDistance: 'float',
  equilibriumPoint: 'float',
  minDistanceFactor: 'float',
  maxDistanceFactor: 'float',
  equilibrium: 'float',
  stiffness: 'float',
  damping: 'float',
  // shapes
  margin: 'float',
  penetration: 'float',
};

const CONETWIST_ALIAS = {
  coneLimit: 'limitZ', swingSpan1: 'limitZ',
  planeLimit: 'limitY', swingSpan2: 'limitY',
  twistLimit: 'limitX', twistSpan: 'limitX',
};

const COLLISION_TAGS = new Set([
  'can-collide-with-tag', 'no-collide-with-tag',
  'can-collide-with-bone', 'no-collide-with-bone',
]);
const FRAME_TAGS = new Set(['frameInA', 'frameInB', 'frameInLerp']);

// ---------------------------------------------------------------------------
// Template resolution + system assembly.
// ---------------------------------------------------------------------------

const FAMILIES = {
  bone: 'bone',
  'per-triangle-shape': 'per-triangle-shape',
  'per-vertex-shape': 'per-vertex-shape',
  'generic-constraint': 'generic-constraint',
  'stiffspring-constraint': 'stiffspring-constraint',
  'conetwist-constraint': 'conetwist-constraint',
};
const DEFAULT_SUFFIX = '-default';

function familyOf(tag) {
  if (tag.endsWith(DEFAULT_SUFFIX)) {
    const base = tag.slice(0, -DEFAULT_SUFFIX.length);
    return FAMILIES[base] ? base : null;
  }
  return FAMILIES[tag] || null;
}

function convertFieldValue(family, name, el, warnings) {
  const canon = CONETWIST_ALIAS[name] || name;
  const type = FIELD_TYPES[canon];
  if (!type) {
    warnings.push(`untyped field <${name}> in ${family} — kept as raw text (XSD-ONLY)`);
    return { name: canon, value: elementText(el), untyped: true };
  }
  if (canon === 'centerOfMassTransform' || FRAME_TAGS.has(name)) {
    return { name: canon, value: readTransform(el) };
  }
  if (type === 'float') return { name: canon, value: convertFloat(elementText(el)) };
  if (type === 'bool') return { name: canon, value: convertBool(elementText(el)) };
  if (type === 'vector3') return { name: canon, value: readVector3(el) };
  if (type === 'scalar-or-vector3') {
    // Scalar text for bones, vector3 attrs for constraints.
    const text = elementText(el).trim();
    if (text !== '') return { name: canon, value: convertFloat(text) };
    return { name: canon, value: readVector3(el) };
  }
  return { name: canon, value: elementText(el), untyped: true };
}

// Merge a template's resolved fields into a concrete node: concrete children
// win; collision tags REPLACE (any written wipes the inherited list);
// frame tags: only the LAST written is effective.
function resolveNode(el, family, templates, warnings) {
  const fields = {};
  const collision = { 'can-collide-with-tag': [], 'no-collide-with-tag': [], 'can-collide-with-bone': [], 'no-collide-with-bone': [] };
  let collisionWritten = false;
  let frame = null;

  function applyChild(child) {
    const name = child.name;
    if (COLLISION_TAGS.has(name)) {
      collisionWritten = true;
      collision[name].push(elementText(child).trim());
      return;
    }
    if (FRAME_TAGS.has(name)) {
      if (name === 'frameInLerp') {
        const tl = elementChildren(child, 'translationLerp')[0];
        const rl = elementChildren(child, 'rotationLerp')[0];
        frame = {
          kind: 'frameInLerp',
          translationLerp: tl ? convertFloat(elementText(tl)) : 0,
          rotationLerp: rl ? convertFloat(elementText(rl)) : 0,
        };
      } else {
        frame = { kind: name, transform: readTransform(child) };
      }
      return;
    }
    const { name: canon, value, untyped } = convertFieldValue(family, name, child, warnings);
    fields[canon] = { value, untyped: !!untyped };
  }

  // Template chain: unnamed family default -> extends chain -> named template.
  const chain = [];
  const seen = new Set();
  let tmplName = el.attrs.template;
  while (tmplName) {
    if (seen.has(tmplName)) throw new Error(`template cycle at ${tmplName}`);
    seen.add(tmplName);
    const tmpl = (templates[family] || {}).named[tmplName];
    if (!tmpl) throw new Error(`unknown template "${tmplName}" for family ${family}`);
    chain.push(tmpl);
    tmplName = tmpl.attrs.extends;
  }
  const unnamed = (templates[family] || {}).unnamed || [];
  // Apply least-specific first so concrete values win. Unnamed defaults
  // merge in document order (see the collection note above).
  for (const u of unnamed) for (const c of u.children) if (c.type === 'element') applyChild(c);
  for (let k = chain.length - 1; k >= 0; k--) {
    for (const c of chain[k].children) if (c.type === 'element') applyChild(c);
  }
  // Concrete children last (win). Collision replace: concrete collision tags
  // wipe anything inherited — handled by resetting before concrete apply.
  const concreteCollision = {};
  for (const c of el.children) {
    if (c.type !== 'element') continue;
    if (COLLISION_TAGS.has(c.name)) {
      if (!concreteCollision[c.name]) concreteCollision[c.name] = [];
      concreteCollision[c.name].push(elementText(c).trim());
    }
  }
  if (Object.keys(concreteCollision).length) {
    for (const k of Object.keys(collision)) collision[k] = concreteCollision[k] || [];
    collisionWritten = true;
  }
  for (const c of el.children) {
    if (c.type !== 'element') continue;
    if (COLLISION_TAGS.has(c.name)) continue; // already merged above
    applyChild(c);
  }

  const out = { fields };
  if (collisionWritten) out.collision = collision;
  if (frame) out.frame = frame;
  return out;
}

export function parsePhysicsXml(input) {
  const text = typeof input === 'string' ? input : decodeXmlBytes(input);
  const root = parseXml(text);
  if (root.name !== 'system') throw new Error(`root element must be <system>, got <${root.name}>`);
  const warnings = [];

  // Collect templates first (document order does not matter for named
  // defaults, but UNNAMED defaults MERGE in document order: the C++
  // loader stores them under key "" and each subsequent unnamed default
  // starts from the previous one (getBoneTemplate("") returns the stored
  // entry), so later fields extend earlier ones. S4 §1.7 / loader code
  // hdtSkyrimSystem.cpp:296-301,1375-1381 — verified by finisher.)
  const templates = {};
  for (const family of Object.keys(FAMILIES)) templates[family] = { named: {}, unnamed: [] };
  for (const c of root.children) {
    if (c.type !== 'element') continue;
    const fam = familyOf(c.name);
    if (fam && c.name.endsWith(DEFAULT_SUFFIX)) {
      if (c.attrs.name) templates[fam].named[c.attrs.name] = c;
      else templates[fam].unnamed.push(c);
    }
  }

  const bones = [];
  const boneIndex = new Map(); // folded name -> bone record
  const constraints = [];
  const shapes = [];
  const groups = [];

  function ensureBone(name) {
    const folded = String(name).toLowerCase();
    if (boneIndex.has(folded)) return boneIndex.get(folded);
    const bone = { name: String(name), fields: {}, createdBy: 'first-mention' };
    boneIndex.set(folded, bone);
    bones.push(bone);
    return bone;
  }

  function walk(nodes, inGroup) {
    for (const c of nodes) {
      if (c.type !== 'element') continue;
      const fam = familyOf(c.name);
      if (c.name === 'constraint-group') {
        const g = { constraints: [] };
        groups.push(g);
        walk(c.children, g);
        continue;
      }
      if (!fam) {
        warnings.push(`unknown top-level element <${c.name}> — ignored`);
        continue;
      }
      if (c.name.endsWith(DEFAULT_SUFFIX)) continue; // template, not simulated
      if (fam === 'bone') {
        const folded = String(c.attrs.name || '').toLowerCase();
        if (boneIndex.has(folded)) continue; // duplicate <bone> is inert
        const bone = ensureBone(c.attrs.name || '');
        const resolved = resolveNode(c, fam, templates, warnings);
        bone.fields = resolved.fields;
        if (resolved.collision) bone.collision = resolved.collision;
        if (resolved.frame) bone.frame = resolved.frame;
        bone.createdBy = 'bone-element';
        continue;
      }
      if (fam === 'per-triangle-shape' || fam === 'per-vertex-shape') {
        const resolved = resolveNode(c, fam, templates, warnings);
        // Shape collision bone refs create bones at first mention.
        for (const tag of ['can-collide-with-bone', 'no-collide-with-bone']) {
          for (const ref of (resolved.collision || {})[tag] || []) ensureBone(ref);
        }
        shapes.push({ type: fam, ...resolved });
        continue;
      }
      // Constraints.
      const bodyA = c.attrs.bodyA;
      const bodyB = c.attrs.bodyB;
      if (bodyA) ensureBone(bodyA);
      if (bodyB) ensureBone(bodyB);
      const resolved = resolveNode(c, fam, templates, warnings);
      const con = { type: fam, bodyA: bodyA || null, bodyB: bodyB || null, ...resolved };
      constraints.push(con);
      if (inGroup) inGroup.constraints.push(con);
    }
  }
  walk(root.children, null);

  return { bones, constraints, shapes, groups, warnings };
}
