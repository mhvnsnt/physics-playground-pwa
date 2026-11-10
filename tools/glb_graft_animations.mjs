// Graft baked animations from a Blender retarget export onto the ORIGINAL source GLB, so the
// shipped mesh / skin / morph / material bytes come from the source file, not a Blender round trip.
// Channels are re-targeted by node name. Refuses to run unless every animated node's rest TRS in the
// retarget export matches the source (|dT|,|dS| < 1e-4, quaternion |d| < 1e-4 up to sign): rotation
// channels are absolute local values, so a rest-frame mismatch would make the graft wrong.
// Constant channels equal to the source rest pose are dropped (they carry no motion).
// Optional: --morph-default Name=value (repeatable) sets a mesh's DEFAULT morph weight by target name
// (geometry untouched; the target stays in the file and can be dialled at runtime).
// Optional: --drop-node Name (repeatable) removes a mesh node (and its now-unused mesh) from the
// shipped look, e.g. outfit pieces hidden for a bare-body default. Source file is never modified.
// Usage (deps as in tools/glb_meshopt_decode.mjs): node tools/glb_graft_animations.mjs src.glb anim.glb out.glb [--morph-default AngelFace=0] [--drop-node Top ...]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
const [SRC, ANIM, OUT, ...rest] = process.argv.slice(2);
const morphDefaults = {}, dropNodes = [];
for (let i = 0; i < rest.length; i++) if (rest[i] === '--morph-default') { const [k, v] = rest[++i].split('='); morphDefaults[k] = Number(v); }
  else if (rest[i] === '--drop-node') dropNodes.push(rest[++i]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const src = await io.read(SRC), anim = await io.read(ANIM);
const R = src.getRoot(), byName = new Map(R.listNodes().map(n => [n.getName(), n]));
const qd = (a, b) => Math.min(Math.max(...a.map((x, i) => Math.abs(x - b[i]))), Math.max(...a.map((x, i) => Math.abs(x + b[i]))));
const md = (a, b) => Math.max(...a.map((x, i) => Math.abs(x - b[i])));
const buf = R.listBuffers()[0];
let kept = 0, dropped = 0, worst = 0;
for (const a of anim.getRoot().listAnimations()) {
  const na = src.createAnimation(a.getName());
  for (const ch of a.listChannels()) {
    const an = ch.getTargetNode(), path = ch.getTargetPath(), sn = byName.get(an.getName());
    if (!sn) throw new Error('node missing in source: ' + an.getName());
    const e = Math.max(md(an.getTranslation(), sn.getTranslation()), qd(an.getRotation(), sn.getRotation()), md(an.getScale(), sn.getScale()));
    worst = Math.max(worst, e);
    if (e > 1e-4) throw new Error(`rest TRS mismatch on ${an.getName()}: ${e}`);
    if (path === 'weights') continue;
    const s = ch.getSampler(), out = s.getOutput().getArray(), n = s.getOutput().getElementSize();
    const rest = path === 'translation' ? sn.getTranslation() : path === 'rotation' ? sn.getRotation() : sn.getScale();
    let constant = true;
    for (let k = 0; k < out.length; k += n) { const v = Array.from(out.slice(k, k + n)); if ((path === 'rotation' ? qd(v, rest) : md(v, rest)) > 1e-5) { constant = false; break; } }
    if (constant) { dropped++; continue; }
    const inp = src.createAccessor().setType('SCALAR').setArray(new Float32Array(s.getInput().getArray())).setBuffer(buf);
    const outp = src.createAccessor().setType(s.getOutput().getType()).setArray(new Float32Array(out)).setBuffer(buf);
    const ns = src.createAnimationSampler().setInput(inp).setOutput(outp).setInterpolation(s.getInterpolation());
    na.addSampler(ns).addChannel(src.createAnimationChannel().setTargetNode(sn).setTargetPath(path).setSampler(ns));
    kept++;
  }
}
const morphSet = [];
for (const m of R.listMeshes()) {
  const names = m.getExtras()?.targetNames || [];
  const w = m.getWeights().slice();
  for (const [k, v] of Object.entries(morphDefaults)) { const i = names.indexOf(k); if (i >= 0) { w[i] = v; morphSet.push(`${m.getName()}:${k}=${v}`); } }
  m.setWeights(w);
}
const dropped_nodes = [];
for (const nm of dropNodes) {
  const n = byName.get(nm);
  if (!n || !n.getMesh() || n.listChildren().length) throw new Error('drop-node must be a leaf mesh node: ' + nm);
  const m = n.getMesh(); n.dispose(); if (!m.listParents().some(p => p.propertyType === 'Node')) m.dispose();
  dropped_nodes.push(nm);
}
await io.write(OUT, src);
console.log(JSON.stringify({ animations: R.listAnimations().map(a => [a.getName(), a.listChannels().length]), kept, dropped, worst_rest_trs_diff: worst, morphSet, dropped_nodes }));
