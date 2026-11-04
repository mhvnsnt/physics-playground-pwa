/* Physics Playground — shared model presentation fixes (window.ModelPrep).
 * - env(renderer): procedural studio environment (PMREM) so PBR / clearcoat /
 *   specular / sheen materials light correctly instead of rendering black.
 * - fixMaterials(obj): glTF materials exported without a pbrMetallicRoughness
 *   block default to metalness 1 (chrome -> black without reflections); treat
 *   untextured full-metal as dielectric, keep colour textures in sRGB, make
 *   skin-type BLEND materials depth-write so bodies don't sort inside-out.
 * - realClips(obj): drop zero-length "pose" actions (e.g. a 1-frame Control Rig
 *   bake) that would pin the model in its bind/T-pose.
 * - IdlePose: procedural relaxed idle (arms down + breathing sway) for rigs
 *   with no idle clip. Works on hierarchical AND flattened (Auto-Rig Pro) rigs:
 *   every bone outboard of the shoulder is rotated about the shoulder pivot. */
(function (root) {
'use strict';
var THREE = root.THREE;
var envTex = null;
function env(renderer) {
  if (envTex || !THREE.PMREMGenerator) return envTex;
  var s = new THREE.Scene();
  var room = new THREE.Mesh(new THREE.BoxGeometry(12, 8, 12), new THREE.MeshBasicMaterial({ color: 0x2a2f3a, side: THREE.BackSide }));
  room.position.y = 3; s.add(room);
  function panel(c, x, y, z, w, h, ry) {
    var m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.rotation.y = ry || 0; m.lookAt(0, 1.5, 0); s.add(m);
  }
  panel(0xffffff, 3, 5, 4, 5, 3);      // key softbox
  panel(0xbcd2ff, -5, 3, -1, 3, 4);    // cool fill
  panel(0xffe2c4, 1, 2, -5.5, 6, 2);   // warm back
  panel(0xffffff, 0, 7.5, 0, 6, 6);    // top
  var pm = new THREE.PMREMGenerator(renderer);
  envTex = pm.fromScene(s, 0.04).texture;
  pm.dispose();
  return envTex;
}
/* Real HDRI environment (Top-50 wiring): PMREM from a Poly Haven .hdr via
 * the vendored r147 RGBELoader. Resolves to the HDRI texture, or null when
 * the loader/file is unavailable — callers keep env()'s procedural room as
 * the fallback. Cached after the first successful load. */
var hdriTex = null, hdriPending = null;
function envHDRI(renderer, url) {
  if (hdriTex) return Promise.resolve(hdriTex);
  if (hdriPending) return hdriPending;
  if (!THREE.RGBELoader || !THREE.PMREMGenerator) return Promise.resolve(null);
  hdriPending = new Promise(function (resolve) {
    new THREE.RGBELoader().load(url, function (tex) {
      try {
        var pm = new THREE.PMREMGenerator(renderer);
        hdriTex = pm.fromEquirectangular(tex).texture;
        tex.dispose(); pm.dispose();
        resolve(hdriTex);
      } catch (e) { resolve(null); }
    }, undefined, function () { resolve(null); });
  });
  return hdriPending;
}
function fixMaterials(obj) {
  obj.traverse(function (o) {
    if (!o.isMesh) return;
    (Array.isArray(o.material) ? o.material : [o.material]).forEach(function (m) {
      if (!m) return;
      if (m.metalness !== undefined && m.metalness >= 0.99 && !m.metalnessMap) { m.metalness = 0; if (m.roughness < 0.3 && !m.roughnessMap) m.roughness = 0.5; }
      if (m.map && THREE.sRGBEncoding !== undefined) m.map.encoding = THREE.sRGBEncoding;
      if (m.emissiveMap && THREE.sRGBEncoding !== undefined) m.emissiveMap.encoding = THREE.sRGBEncoding;
      if (m.transparent && /skin|torso|body|face|leg|arm|neck/i.test(m.name || '')) { m.depthWrite = true; m.alphaTest = Math.max(m.alphaTest || 0, 0.35); m.transparent = false; }
      m.envMapIntensity = 0.9;
      m.needsUpdate = true;
    });
  });
}
function realClips(obj) {
  return (obj.animations || []).filter(function (c) { return c.duration > 0.05; });
}
var _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _pq = new THREE.Quaternion(), _I = new THREE.Quaternion();
function IdlePose(obj) {
  this.obj = obj; this.arms = []; this.ok = false;
  var RC = root.RigCore; if (!RC) return;
  var byName = {}, bones = [];
  obj.traverse(function (o) { if (o.isBone) { bones.push(o); if (!byName[o.name]) byName[o.name] = o; } });
  if (!bones.length) return;
  var map = RC.analyze(Object.keys(byName));
  obj.updateMatrixWorld(true);
  var hips = map.hips && byName[map.hips], head = map.head && byName[map.head];
  if (!hips || !head) return;
  var hy = hips.getWorldPosition(new THREE.Vector3()).y, top = head.getWorldPosition(new THREE.Vector3()).y, H = Math.abs(top - hy) * 2.2 || 1;
  var self = this;
  [['left', 'leftUpperArm', 'leftHand', 'leftLowerArm'], ['right', 'rightUpperArm', 'rightHand', 'rightLowerArm']].forEach(function (s) {
    var up = map[s[1]] && byName[map[s[1]]], hand = (map[s[2]] && byName[map[s[2]]]) || (map[s[3]] && byName[map[s[3]]]);
    if (!up || !hand) return;
    var P = up.getWorldPosition(new THREE.Vector3()), Hn = hand.getWorldPosition(new THREE.Vector3());
    var out = new THREE.Vector3().subVectors(Hn, P); out.y = 0; if (out.lengthSq() < 1e-8) return; out.normalize();
    var set = bones.filter(function (b) {
      var p = b.getWorldPosition(new THREE.Vector3()), d = p.clone().sub(P);
      return (b === up || (d.dot(out) > 0.01 * H && Math.abs(d.y) < 0.2 * H));
    });
    var inSet = new Set(set);
    var tops = set.filter(function (b) { var a = b.parent; while (a) { if (inSet.has(a)) return false; a = a.parent; } return true; });
    tops.forEach(function (b) { b.userData.idleRestPos = b.position.clone(); b.userData.idleRestQuat = b.quaternion.clone(); });
    self.arms.push({ up: up, hand: hand, out: out, tops: tops });
  });
  this.ok = this.arms.length > 0;
}
IdlePose.prototype.apply = function (t, amount) {
  if (!this.ok) return;
  var obj = this.obj, k = amount === undefined ? 1 : amount;
  this.arms.forEach(function (a) { a.tops.forEach(function (b) { b.position.copy(b.userData.idleRestPos); b.quaternion.copy(b.userData.idleRestQuat); }); });
  obj.updateMatrixWorld(true);
  var breathe = Math.sin(t * 1.6);
  this.arms.forEach(function (a, i) {
    var P = a.up.getWorldPosition(new THREE.Vector3()), Hn = a.hand.getWorldPosition(new THREE.Vector3());
    var cur = Hn.sub(P).normalize();
    var outW = a.out.clone(); /* out was captured in world space at rest */
    var target = new THREE.Vector3(0, -1, 0).addScaledVector(outW, 0.2 + 0.015 * breathe).normalize();
    var R = new THREE.Quaternion().setFromUnitVectors(cur, target);
    R.slerp(_I, 1 - k);
    a.tops.forEach(function (b) {
      b.getWorldPosition(_v); b.getWorldQuaternion(_q);
      _w.copy(_v).sub(P).applyQuaternion(R).add(P);
      _q.premultiply(R);
      if (b.parent) { b.parent.updateMatrixWorld(true); b.parent.worldToLocal(_w); b.parent.getWorldQuaternion(_pq); _q.premultiply(_pq.invert()); }
      b.position.copy(_w); b.quaternion.copy(_q);
    });
  });
  obj.updateMatrixWorld(true);
};
IdlePose.prototype.reset = function () {
  this.arms.forEach(function (a) { a.tops.forEach(function (b) { b.position.copy(b.userData.idleRestPos); b.quaternion.copy(b.userData.idleRestQuat); }); });
};
root.ModelPrep = { env: env, envHDRI: envHDRI, fixMaterials: fixMaterials, realClips: realClips, IdlePose: IdlePose };
})(typeof self !== 'undefined' ? self : this);
