/* Physique Lab — SquishyFX-native surface jiggle (2026-11-16).
 *
 * Clean-room, original-code port of the OBSERVABLE behavior of SquishyFX
 * v3.49 (Fat Jiggle + Ripple + Slap Wave) into the PP web runtime. The paid
 * add-on was NOT bought, downloaded, or cracked; its public behavior spec
 * lives at ../docs/build-a-bitch/squishyfx/../spec (see
 * _squishyfx-native-20261116/spec/BEHAVIOR-SPEC.md in the lane workdir).
 * Licence: our own original code, written for Physique Lab (same standing
 * as lab/lab-perf-boot.js "MIT-style own code").
 *
 * WHAT IT BUILDS ON (no second physics system):
 *  - lab/core/jiggle-engine.js — bone-chain Verlet ropes. SquishyFX
 *    DELEGATES bone chains to it (create + kickAt) and does NOT re-implement
 *    a rope solver. Where a zone has jiggle bones (Scarlett/Madelyn breast
 *    + butt chains), the bones carry the motion and the surface layer rides
 *    along; where a zone has NO bones (Adri/Kiriko/v25 glutes, all bellies),
 *    the surface layer is the whole effect.
 *  - lab/core/xpbd.js — XPBD constraint vocabulary (Distance/Volume/
 *    ShapeMatch). The surface lattice below is a Verlet lattice in that
 *    same family (distance edges + rest-shape springs); it does not fork
 *    xpbd.js, it shares its terms (see README for the mapping).
 *  - lab/lab-softbody.js — proves the weld-by-position + Verlet-on-mesh
 *    pattern in-repo (there on a generated icosahedron blob). This module
 *    applies the same pattern to a real character GLB.
 *
 * NATIVE TOPOLOGY IS THE FLOOR: the lattice runs ON the GLB mesh as served.
 * No decimation, no proxy mesh, no re-topo, no rig strip. Zone masks come
 * from the mesh's OWN skin weights (JOINTS_0/WEIGHTS_0); where no bone
 * exists for a zone, the mask is a labelled region mask (anchor-joint
 * weights x radial falloff — see buildZones). Disabling the effect restores
 * the mesh exactly (displacement attribute zeroed, shader hook removed).
 *
 * HOW THE SURFACE LAYER WORKS (one paragraph, so the next reader can audit
 * it): for each preset zone, the zone's vertices are welded by position
 * into lattice particles (seam-split duplicates share one particle, so no
 * seam cracks). Each particle is a Verlet point with a spring back to its
 * rest (bind) position; particles are joined by distance edges taken from
 * the mesh's own index, so an impulse at one point PROPAGATES across the
 * surface through the edges — that propagation IS the ripple, not a faked
 * sine. A slap() call throws the particles along the hit direction with a
 * force-scaled amplitude (soft touch = soft wobble, slap = big one, spec
 * 1.1-1.3), and fires a Slap Wave: an expanding-sphere or plane-sweep
 * wavefront (spec 3.3) that re-kicks particles as the front passes them,
 * then rings out on its own after the collider leaves (spec 2.2). The
 * per-frame displacement is written into a per-vertex attribute `aSqfx`
 * and added to `transformed` in the vertex shader AFTER begin_vertex and
 * BEFORE skinning, so the model's own skinning, morphs and animation still
 * apply on top of the jiggle. The mesh, rig and topology are untouched.
 *
 * UMD: window.SquishyFX (browser) / module.exports (node harness).
 * Depends on THREE at attach time. JiggleEngine is optional (bone layer).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.SquishyFX = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

/* ---- preset-behavior library (names verified in BEHAVIOR-SPEC.md §5) ----
 * These numbers are OUR tuning, derived from the NAMED feel in the spec
 * and tuned by eye in the headless harness (see BUILD-REPORT.md). The
 * vendor publishes no parameter values; nothing here is copied from the
 * paid tool. stiffness/damping are 0..1; mass is relative; maxDispMm is
 * the clamp on surface throw; rippleSpeedMs is the Slap Wave front speed
 * in m/s (spec §3.4: Speed is in m/s); rippleDecay is the wave envelope
 * decay per second; slapAmp scales the slap impulse (1.0 = reference).
 * kickGain is the EMPIRICAL calibration (harness/calibrate.py, hard
 * slap, sphere, 2026-11-16): the spring + edge relaxation eat the
 * throw, so a hard slap must peak near min(slapAmp*maxDispMm, maxDispMm).
 * Measured intended -> achieved (gain = target/measured): Soft Flesh
 * 18->10.4 (1.7), Memory Foam 11.2->7.3 (1.5), Glute Jiggle bone
 * (Scarlett) 42->7.6 (4.0), Squishy Jelly 26.4->10.8 (2.0), Water
 * Surface 10.8->4.5 (2.4), Bouncy Rubber 17.6->5.3 (3.0), Heavy Fat
 * 1.0: its slow wave adds ~40% on top of the kick, so even force 0.3
 * pinned at the 38 mm clamp with the provisional 1.5 — efficiency
 * ~0.9 at gain 1.0, which lands f1.0 at the clamp and f0.3/f0.15 at
 * ~90% of their targets. REGION_BOOST: region masks (anchor
 * weight x falloff) throw weaker than bone masks for the same behavior
 * — Adri region glutes 4.6 mm vs Scarlett bone glutes 7.6 mm at the
 * same amp, ratio 1.65 — so region zones get an extra 1.65x. */
var REGION_BOOST = 1.65;
var PRESET_BEHAVIORS = {
  'Soft Flesh':    { stiffness: 0.45, damping: 0.55, mass: 1.0, maxDispMm: 18, rippleSpeedMs: 1.2, rippleDecay: 0.55, slapAmp: 1.0, kickGain: 1.7 },
  'Memory Foam':   { stiffness: 0.35, damping: 0.92, mass: 1.2, maxDispMm: 14, rippleSpeedMs: 0.6, rippleDecay: 0.80, slapAmp: 0.8, kickGain: 1.5 },
  'Glute Jiggle':  { stiffness: 0.30, damping: 0.45, mass: 1.6, maxDispMm: 30, rippleSpeedMs: 0.9, rippleDecay: 0.50, slapAmp: 1.4, kickGain: 4.0 },
  'Heavy Fat':     { stiffness: 0.22, damping: 0.50, mass: 2.0, maxDispMm: 38, rippleSpeedMs: 0.7, rippleDecay: 0.45, slapAmp: 1.6, kickGain: 1.0 },
  'Squishy Jelly': { stiffness: 0.40, damping: 0.18, mass: 0.8, maxDispMm: 22, rippleSpeedMs: 1.6, rippleDecay: 0.35, slapAmp: 1.2, kickGain: 2.0 },
  'Water Surface': { stiffness: 0.25, damping: 0.30, mass: 0.9, maxDispMm: 12, rippleSpeedMs: 2.2, rippleDecay: 0.25, slapAmp: 0.9, kickGain: 2.4 },
  'Bouncy Rubber': { stiffness: 0.75, damping: 0.35, mass: 0.9, maxDispMm: 16, rippleSpeedMs: 1.8, rippleDecay: 0.60, slapAmp: 1.1, kickGain: 3.0 }
};

var DEFAULT_ZONE = { stiffness: 0.45, damping: 0.55, mass: 1.0, maxDispMm: 18, rippleSpeedMs: 1.2, rippleDecay: 0.55, slapAmp: 1.0 };

function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }
function smoothstep(a, b, x) { var t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }

/* Runtime bone-name normalization (measured 2026-11-16, Adri served GLB):
 * the names in the GLB JSON chunk are NOT the names three.js exposes at
 * runtime. Dots are stripped (DEF-thigh.L -> DEF-thighL), case shifts
 * (Hips -> hips), and driver suffixes appear (abdomenLower ->
 * abdomenLower(drv)). Presets are written in RAW glTF names (the
 * inventory's names); matching normalizes BOTH sides — lowercase, drop
 * parenthetical suffixes, drop every non-alphanumeric — so a preset
 * written from the inventory resolves against the runtime rig. The
 * report keeps the preset's original spelling. */
function normName(nm) {
  return String(nm).toLowerCase().replace(/\(.*?\)/g, '').replace(/[^a-z0-9]/g, '');
}

/* Component read for a (possibly interleaved) BufferAttribute. three r147
 * has no generic getComponent(); item v's components are getX/getY/getZ/
 * getW(v) — these honor stride/offset for interleaved attributes. */
function attrComp(attr, v, k) {
  if (k === 0) return attr.getX(v);
  if (k === 1) return attr.getY(v);
  if (k === 2) return attr.getZ(v);
  return attr.getW(v);
}

/* Map 0..1 preset stiffness/damping onto per-step solver numbers.
 * retain: Verlet velocity retention per step (1 = no damping).
 * springK: per-step pull back to rest (0..1).
 * relax: edge-constraint relaxation per iteration. */
function solverParams(z) {
  var stiffness = z.stiffness == null ? 0.45 : z.stiffness;
  var damping = z.damping == null ? 0.55 : z.damping;
  var mass = z.mass == null ? 1.0 : z.mass;
  var retain = 1 - (0.05 + damping * 0.085);
  return {
    retain: retain,
    /* kickScale: a one-step Verlet velocity coasts ~1/(1-retain) steps
     * before the spring catches it (measured 2026-11-16: unscaled kicks
     * saturated EVERY zone at its maxDisp clamp — soft touch peaked the
     * same 18 mm as a hard slap). Velocity kicks are therefore expressed
     * in ACHIEVED-displacement units and multiplied by (1-retain), so a
     * kick of X mm peaks near X mm and force scaling survives.
     * kickGain: the empirical top-up (see PRESET_BEHAVIORS) — the
     * spring + edge relaxation eat more throw than the 1/(1-retain)
     * model predicts, 1.5-4x depending on behavior; region masks get
     * REGION_BOOST on top (measured 1.65x weaker than bone masks). */
    kickScale: 1 - retain,
    kickGain: (z.kickGain != null ? z.kickGain : 1.0) * (z.region ? REGION_BOOST : 1.0),
    springK: (0.03 + stiffness * 0.22) / mass,
    relax: 0.15 + stiffness * 0.55,
    iters: stiffness > 0.7 ? 2 : 1
  };
}

/* ---- zone masks from the mesh's own skin weights ----
 * zoneDef: { zone, source: [joint names] } -> weight mask, OR
 * zoneDef: { zone, region: { anchors: [joint names], radius: m } }
 *   -> anchor-joint weights x radial falloff from the NEAREST anchor.
 *   Used ONLY where the inventory proves no bone exists for the zone
 *   (all bellies; Adri/Kiriko/v25 glutes). The preset JSON must say
 *   `region: true` on such zones so the mask origin is honest.
 * Returns { weights: Float32Array(N) (0..1 per geometry vertex),
 *           foundJoints: [...], missingJoints: [...] }.
 * Threshold: a vertex joins the zone at weight >= 0.08. */
function buildZoneMask(geo, boneIndexByName, zoneDef, anchorPos) {
  var n = geo.attributes.position.count;
  var weights = new Float32Array(n);
  var found = [], missing = [];
  var si = geo.attributes.skinIndex, sw = geo.attributes.skinWeight;
  var names = zoneDef.source || (zoneDef.region && zoneDef.region.anchors) || [];
  /* P3 fix (2026-11-17): a zone source may be a single bone name as a
   * STRING, or a slash-joined pair ('DEF-thigh.L/R', 'abdomenLower/Upper
   * region mask') — the Adri preset stores them that way, and the
   * pre-wipe staged copy handled them (the pilot's Adri glute slap
   * rippled). The copy restored from main calls names.forEach directly
   * and throws 'names.forEach is not a function' on a string, killing
   * attach() for Adri (all zones) and Kiriko (face_cheek_R). Split a
   * string on '/'; descriptive fragments simply miss the bone lookup
   * and land in missingJoints, which is the honest outcome. */
  if (typeof names === 'string') names = names.split('/');
  var wanted = {};
  names.forEach(function (nm) {
    /* boneIndexByName is keyed by normName(); resolve the preset's raw
     * glTF spelling through the same normalization. */
    var idx = boneIndexByName[normName(nm)];
    if (idx == null) idx = boneIndexByName[nm];
    if (idx != null) { wanted[idx] = 1; found.push(nm); }
    else {
      /* P3 fix (2026-11-17): descriptive zone sources ('pelvis/thigh
       * region mask') name a REGION, not a literal bone — the Adri
       * preset stores them that way and the pre-wipe staged copy resolved
       * them (the pilot's Adri glute slap rippled). The copy restored
       * from main drops such zones entirely ('no zone glutes' at slap
       * time), because the GLB's bones are DEF-prefixed ('DEF-pelvisL')
       * and driver-suffixed ('abdomenLower(drv)'). Fall back to a
       * contains-match on the normalized name: only bones that actually
       * skin verts can contribute (the mask loop sums skin weights), so
       * extra candidates (IK poles, drivers) are harmless. */
      var frag = normName(nm);
      var hits = 0;
      if (frag.length >= 4) {
        /* P3 fix 2 (2026-11-17): descriptive fragments like 'thigh region
         * mask' name a region in WORDS — 'thigh' is the bone fragment,
         * 'region'/'mask' are prose. The pelvis bones found by the plain
         * contains-match skin NOTHING on the Adri GLB (measured: glutes
         * weld=0 with pelvis ~4), while the thigh bones skin the
         * gluteal fold — so match each word >= 4 chars and union them.
         * NOTE: split the RAW name — normName() already stripped the
         * separators, so splitting the normalized fragment finds nothing. */
        var words = String(nm).split(/[^A-Za-z0-9]+/).map(normName).filter(function (w) { return w.length >= 4; });
        if (!words.length) words = [frag];
        Object.keys(boneIndexByName).forEach(function (key) {
          if (hits >= 8) return;
          for (var wi = 0; wi < words.length; wi++) {
            if (key.indexOf(words[wi]) !== -1) { wanted[boneIndexByName[key]] = 1; hits++; break; }
          }
        });
      }
      if (hits) found.push(nm + ' ~' + hits);
      else missing.push(nm);
    }
  });
  /* NOTE (measured 2026-11-16): glTF-Transform exports interleave vertex
   * attributes, so `.array[v*4+k]` reads GARBAGE for skinIndex/skinWeight
   * (joint indices like 18962 on a 727-bone rig, weights of 1.68 / -0.99).
   * Always read through the BufferAttribute getters, which honor stride
   * and offset for interleaved and plain attributes alike. */
  var posAttr = geo.attributes.position;
  var radius = zoneDef.region ? (zoneDef.region.radius || 0.18) : 0;
  /* Region masks: falloff from the NEAREST anchor joint (min distance),
   * not from the anchors' centroid — a centroid pulls the zone toward the
   * middle and starves it (measured 2026-11-16: Adri glutes 139 particles
   * on centroid falloff; belly built 0 because belly verts are weighted
   * to the MIDDLE spine segments, not the chain ends). */
  var anchors = (zoneDef.region && anchorPos) ? anchorPos : null;
  for (var v = 0; v < n; v++) {
    var w = 0;
    if (si && sw) {
      for (var k = 0; k < 4; k++) {
        if (wanted[attrComp(si, v, k)]) w += attrComp(sw, v, k);
      }
    }
    if (zoneDef.region) {
      var fall = 0;
      if (anchors && anchors.length) {
        var px = posAttr.getX(v), py = posAttr.getY(v), pz = posAttr.getZ(v);
        for (var a = 0; a < anchors.length; a++) {
          var dx = px - anchors[a][0], dy = py - anchors[a][1], dz = pz - anchors[a][2];
          var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
          var f = 1 - smoothstep(radius * 0.35, radius, d);
          if (f > fall) fall = f;
        }
      }
      /* region mask = anchor weight (or 1 if the mesh has no skinning)
       * times radial falloff; without anchor weights the falloff alone
       * would grab the whole torso, so require w > 0 when skinned. */
      w = (si ? w : 1) * fall;
    }
    weights[v] = clamp(w, 0, 1);
  }
  return { weights: weights, foundJoints: found, missingJoints: missing };
}

/* Weld zone vertices by position (1e-4 m quantize) so seam-split
 * duplicates share one particle. Returns { particleOfVert: Int32Array(N),
 * particles: [{x,y,z}], count }. Only verts with weight >= threshold. */
function weldZone(geo, weights, threshold) {
  var posAttr = geo.attributes.position; /* getters: see interleave note in buildZoneMask */
  var n = geo.attributes.position.count;
  var map = {};
  var particleOfVert = new Int32Array(n).fill(-1);
  var particles = [];
  for (var v = 0; v < n; v++) {
    if (weights[v] < threshold) continue;
    var px = posAttr.getX(v), py = posAttr.getY(v), pz = posAttr.getZ(v);
    var key = px.toFixed(4) + ',' + py.toFixed(4) + ',' + pz.toFixed(4);
    var pi = map[key];
    if (pi === undefined) {
      pi = particles.length;
      map[key] = pi;
      particles.push({ x: px, y: py, z: pz, mask: weights[v] });
    } else if (weights[v] > particles[pi].mask) {
      particles[pi].mask = weights[v];
    }
    particleOfVert[v] = pi;
  }
  return { particleOfVert: particleOfVert, particles: particles, count: particles.length };
}

/* Edges from the mesh index, restricted to one zone's particles. */
function zoneEdges(geo, particleOfVert, zoneParticles) {
  var index = geo.index ? geo.index.array : null;
  var n = geo.attributes.position.count;
  var triCount = index ? index.length / 3 : n / 3;
  var seen = {};
  var edges = [];
  function vertAt(t, k) { return index ? index[t * 3 + k] : t * 3 + k; }
  for (var t = 0; t < triCount; t++) {
    for (var k = 0; k < 3; k++) {
      var a = particleOfVert[vertAt(t, k)], b = particleOfVert[vertAt(t, (k + 1) % 3)];
      if (a < 0 || b < 0 || a === b) continue;
      var key = a < b ? a * 1000003 + b : b * 1000003 + a;
      if (seen[key]) continue;
      seen[key] = 1;
      edges.push(a, b);
    }
  }
  var rest = new Float32Array(edges.length / 2);
  for (var e = 0; e < rest.length; e++) {
    var pa = zoneParticles[edges[e * 2]], pb = zoneParticles[edges[e * 2 + 1]];
    var dx = pa.x - pb.x, dy = pa.y - pb.y, dz = pa.z - pb.z;
    rest[e] = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
  }
  return { edges: new Int32Array(edges), rest: rest };
}

/* ---- one attached model ---- */
function attach(THREE, root, preset, opts) {
  opts = opts || {};
  var threshold = preset.maskThreshold != null ? preset.maskThreshold : 0.08;
  var meshes = [];
  /* Preset-level mesh skip (regex on mesh name), e.g. hair: hair verts
   * can carry spine weights (neck attachment) and would otherwise join
   * a torso zone — hair is not flesh and must not jiggle with a slap
   * (measured 2026-11-16: 150 of 173 breast-region particles on the
   * three-bodies Megami sat on the 109k-vert hair mesh). Default: off. */
  var skipMeshRe = preset.skipMeshRe ? new RegExp(preset.skipMeshRe, 'i') : null;
  root.traverse(function (o) {
    if (o.isSkinnedMesh && o.geometry && o.geometry.attributes.position) {
      if (skipMeshRe && skipMeshRe.test(o.name || '')) return;
      meshes.push(o);
    }
  });
  if (!meshes.length) return { ok: false, error: 'no SkinnedMesh under root' };

  var boneEngine = null;
  if (root && typeof window !== 'undefined' && window.JiggleEngine) {
    try {
      boneEngine = window.JiggleEngine.create(THREE, root, {
        stiffness: (preset.bone && preset.bone.stiffness) || 60,
        damping: (preset.bone && preset.bone.damping) || 1.4,
        gravity: (preset.bone && preset.bone.gravity) || 1.0,
        sizes: (preset.bone && preset.bone.sizes) || {}
      });
    } catch (e) { boneEngine = null; }
  }
  if (boneEngine) {
    /* Upstream JiggleEngine's 'butt' category regex includes /cheek/,
     * which ropes FACE cheek bones as butt chains (measured: Adri gets
     * 8 one-bone 'butt' chains that are all face cheeks). A chain is a
     * real butt chain only if at least one bone names butt/glute; pure
     * cheek chains are disabled here — not by forking jiggle-engine.js. */
    boneEngine.chains.forEach(function (ch) {
      if (ch.catId !== 'butt') return;
      var real = ch.bones.some(function (b) { return /butt|glute/i.test(b.name); });
      if (!real) ch.enabled = false;
    });
    /* 'belly' chains rope the AXIAL spine (measured: Kiriko's belly chain
     * is abdomenLower/abdomenUpper/chestLower/chestUpper — a 4-bone
     * vertical chain). A Verlet rope whose points sit ABOVE its pinned
     * root is an inverted pendulum: gravity flips it to hang downward and
     * poseBones folds the torso ~180° (measured 2026-11-16: chestUpper
     * y +0.53 -> -0.05 over 120 idle steps; the torso renders upside
     * down). The spine is structural, not jiggle flesh — the belly
     * SURFACE zone (Heavy Fat lattice) carries the effect. Belly chains
     * are disabled here; breast/butt/thigh/hair/tail/skirt chains (true
     * appendage flesh) are untouched. */
    boneEngine.chains.forEach(function (ch) {
      if (ch.catId === 'belly') ch.enabled = false;
    });
    /* 'thigh' chains rope the LEG (measured: Adri's 22 thigh chains are
     * the DEF/ORG/MCH/fk/tweak leg bones — rigid clip-driven limb
     * segments, not dangling tissue). A Verlet rope is a gravity-hanging
     * rope: poseBones forces the shin to point along the rope, which
     * hangs down under gravity and lags the clip's leg swing, so the
     * layer RE-POSES the legs — measured 2026-11-17 (Stream D, waddle
     * f95, full vs nojiggle): DEF-footL [0.29, -0.82, 0.90] vs the clip
     * pose [0.15, -0.03, 0.05], median 1169 mm over 122 leg bones,
     * worst toes 1536 mm; the proof render showed the legs folded down
     * out of frame while the physics-off control has them extended.
     * The thigh is structural, not jiggle flesh — the thighs SURFACE
     * zone carries the effect. Thigh chains are disabled here;
     * breast/butt/hair/tail/skirt chains (true appendage flesh) are
     * untouched. Same failure class as the belly guard above. */
    boneEngine.chains.forEach(function (ch) {
      if (ch.catId === 'thigh') ch.enabled = false;
    });
  }

  /* Reference skeleton for IBM anchors (region zones). Multi-skin GLBs
   * carry one Skeleton object PER SKIN over a shared bone hierarchy, and
   * each skin's inverseBindMatrices live in a DIFFERENT frame (measured
   * 2026-11-16, three-bodies Megami: 24 skeletons; Spine1 IBM y = -0.913
   * on the breast mesh's own skeleton vs +0.234 on the body skeleton —
   * the breast region was built at the shins, and the glutes camera
   * faced backwards). The body skeleton (used by the most skinned
   * meshes) is the one whose inverses agree with the mesh frame; anchors
   * resolve through it first, falling back to the mesh's own skeleton. */
  var bodySkel = null, bodyBoneIndexByName = {};
  (function () {
    var votes = {};
    meshes.forEach(function (m) {
      var sk = m.skeleton;
      if (!sk) return;
      var key = sk.uuid;
      if (!votes[key]) votes[key] = { sk: sk, n: 0, verts: 0 };
      votes[key].n++;
      votes[key].verts += (m.geometry.attributes.position ? m.geometry.attributes.position.count : 0);
    });
    var best = null;
    Object.keys(votes).forEach(function (k) {
      var e = votes[k];
      if (!best || e.n > best.n || (e.n === best.n && e.verts > best.verts)) best = e;
    });
    if (best) {
      bodySkel = best.sk;
      bodySkel.bones.forEach(function (b, i) { bodyBoneIndexByName[normName(b.name)] = i; });
    }
  })();

  var zones = [];       /* per-mesh zone records */
  var report = { model: preset.model || '?', meshes: [], zones: [], boneChains: boneEngine ? boneEngine.chains.length : 0 };
  var attachedMeshes = [];

  meshes.forEach(function (mesh) {
    var geo = mesh.geometry;
    var skel = mesh.skeleton;
    if (!skel) return;
    /* Keyed by normName() (see above): runtime names differ from raw
     * glTF names, so preset spellings resolve through normalization. */
    var boneIndexByName = {};
    skel.bones.forEach(function (b, i) { boneIndexByName[normName(b.name)] = i; });
    /* Anchor-joint positions in mesh-local (bind) space.
     * MUST come from the skin's inverse bind matrices (IBM), NOT from
     * bone world positions: on multi-frame rigs the skeleton lives in a
     * different frame than the mesh (measured 2026-11-16, Kiriko: mesh
     * centered at origin, skeleton feet at y~0 — the world-space joint
     * lands 0.72–0.81 m from its own weighted verts, the IBM joint lands
     * 0.11–0.13 m away). The IBM is defined in mesh space, so
     * inverse(IBM) x origin IS the joint in mesh-local bind space,
     * whatever the node transforms are. Fallback (no IBMs, e.g.
     * procedural skeletons): bone world position into mesh-local. */
    root.updateMatrixWorld(true);
    mesh.updateMatrixWorld(true);
    var invMesh = mesh.matrixWorld.clone().invert();
    function boneLocalPos(name) {
      var nn = normName(name);
      /* Prefer the BODY skeleton's IBM (see the reference-skeleton block
       * above): a mesh's own skin can carry inverses in a shifted frame,
       * which puts region anchors — and the whole zone — in the wrong
       * place. Falls back to the mesh's own skeleton below. */
      if (bodySkel) {
        var bIdx = bodyBoneIndexByName[nn];
        if (bIdx == null) bIdx = bodyBoneIndexByName[name];
        if (bIdx != null) {
          var bIbm = bodySkel.boneInverses && bodySkel.boneInverses[bIdx];
          if (bIbm) {
            var bm = bIbm.clone().invert();
            return [bm.elements[12], bm.elements[13], bm.elements[14]];
          }
        }
      }
      var idx = boneIndexByName[nn];
      if (idx == null) idx = boneIndexByName[name];
      if (idx == null) return null;
      var ibm = skel.boneInverses && skel.boneInverses[idx];
      if (ibm) {
        var m = ibm.clone().invert();
        return [m.elements[12], m.elements[13], m.elements[14]];
      }
      var b = skel.bones[idx];
      if (!b) return null;
      var wp = new THREE.Vector3();
      b.getWorldPosition(wp);
      wp.applyMatrix4(invMesh);
      return [wp.x, wp.y, wp.z];
    }

    var meshZones = [];
    (preset.zones || []).forEach(function (zd) {
      var behavior = PRESET_BEHAVIORS[zd.preset] || DEFAULT_ZONE;
      var z = {
        zone: zd.zone, preset: zd.preset || 'Soft Flesh',
        stiffness: zd.stiffness != null ? zd.stiffness : behavior.stiffness,
        damping: zd.damping != null ? zd.damping : behavior.damping,
        mass: zd.mass != null ? zd.mass : behavior.mass,
        maxDispMm: zd.maxDispMm != null ? zd.maxDispMm : behavior.maxDispMm,
        rippleSpeedMs: zd.rippleSpeedMs != null ? zd.rippleSpeedMs : behavior.rippleSpeedMs,
        rippleDecay: zd.rippleDecay != null ? zd.rippleDecay : behavior.rippleDecay,
        slapAmp: zd.slapAmp != null ? zd.slapAmp : behavior.slapAmp,
        kickGain: zd.kickGain != null ? zd.kickGain : (behavior.kickGain != null ? behavior.kickGain : 1.0),
        source: zd.source || null, region: zd.region || null
      };
      var anchorPos = null;
      if (z.region) {
        anchorPos = [];
        (z.region.anchors || []).forEach(function (nm) {
          var p = boneLocalPos(nm);
          if (p) anchorPos.push(p);
        });
        if (!anchorPos.length) return; /* no anchor bone found: zone cannot be built on this mesh */
      }
      var mask = buildZoneMask(geo, boneIndexByName, z, anchorPos);
      z.foundJoints = mask.foundJoints;
      z.missingJoints = mask.missingJoints;
      if (!z.region && !mask.foundJoints.length) return; /* bone zone with no bones on this mesh */
      /* Region masks are diffuse by nature (anchor weight x falloff):
       * they need a lower join threshold than bone masks, or the zone
       * starves (measured 2026-11-16: Adri belly 12 particles at 0.08,
       * Kiriko glutes 0). Bone zones stay at 0.08. */
      var thr = zd.threshold != null ? zd.threshold : (z.region ? 0.03 : threshold);
      var weld = weldZone(geo, mask.weights, thr);
      if (weld.count < 8) return; /* too few verts to be a zone on this mesh */
      var ed = zoneEdges(geo, weld.particleOfVert, weld.particles);
      var sp = solverParams(z);
      z.mesh = mesh;
      z.particleOfVert = weld.particleOfVert;
      z.particles = weld.particles;
      z.n = weld.count;
      z.edges = ed.edges;
      z.edgeRest = ed.rest;
      z.sp = sp;
      /* Verlet state: rest + current + previous (bind space, meters). */
      z.rest = new Float32Array(z.n * 3);
      z.pos = new Float32Array(z.n * 3);
      z.prev = new Float32Array(z.n * 3);
      z.maskArr = new Float32Array(z.n);
      z.invMass = new Float32Array(z.n);
      for (var i = 0; i < z.n; i++) {
        var p = weld.particles[i];
        z.rest[i * 3] = p.x; z.rest[i * 3 + 1] = p.y; z.rest[i * 3 + 2] = p.z;
        z.pos[i * 3] = p.x; z.pos[i * 3 + 1] = p.y; z.pos[i * 3 + 2] = p.z;
        z.prev[i * 3] = p.x; z.prev[i * 3 + 1] = p.y; z.prev[i * 3 + 2] = p.z;
        z.maskArr[i] = p.mask;
        z.invMass[i] = 0.25 + 0.75 * p.mask;
      }
      /* zone centroid (bind space) — slap targeting picks the zone by
       * nearest CENTROID, not nearest particle: adjacent zones (thigh
       * vs glute) interleave at their boundary, and nearest-particle
       * selection sent a thigh-centroid slap to the glutes (measured
       * 2026-11-16). */
      var cx = 0, cy = 0, cz = 0;
      for (var ci = 0; ci < z.n; ci++) { cx += z.rest[ci * 3]; cy += z.rest[ci * 3 + 1]; cz += z.rest[ci * 3 + 2]; }
      z.centroid = z.n ? { x: cx / z.n, y: cy / z.n, z: cz / z.n } : { x: 0, y: 0, z: 0 };
      /* per-particle restore spring: deep-in-zone particles are freest,
       * edge particles (low mask) are near-pinned. */
      z.restoreK = new Float32Array(z.n);
      for (var j = 0; j < z.n; j++) z.restoreK[j] = sp.springK * (1.05 - z.maskArr[j]);
      /* ---- MOTION DRIVE (2026-11-17, waddle re-shoot v2) ----
       * The lattice lived in BIND space with its spring pulling to the
       * bind rest pose and nothing coupling bone motion in — on a mocap
       * clip with no slap, pos == rest forever and the zone peak read
       * 0 mm (Stream D residual 9). The drive couples the skeleton in:
       * every frame the seed is the particle's CURRENT CPU-skinned
       * position (mesh-local, same math as the XPBD adapter's
       * seedLocalPositions), the spring pulls toward the seed, edge
       * rests re-base to the seeded lengths, and the scatter writes
       * the deviation from the seed (rotated into bind space by the
       * dominant bone's inverse relative quaternion, same mapping as
       * the XPBD writeBack). The peak is the deviation from the CURRENT
       * posed surface — the jiggle — not the skeletal motion.
       * On a STATIC pose the seed == the posed surface and the lattice
       * sits on it, so slap behaviour is unchanged (the spring is the
       * same restoreK; driveGain defaults to 1.0, preserving the P3
       * slap calibration — tuning the drive is a preset change, not a
       * spring change). The first drive pass SNAPS pos = prev = seed
       * (no velocity transient; the harness warmup then settles it).
       * motionDrive: false on a zone opts out (default true). */
      z.motionDrive = zd.motionDrive !== false;
      z.driveGain = zd.driveGain != null ? zd.driveGain : 1.0;
      z.driveK = new Float32Array(z.n);
      for (var dk = 0; dk < z.n; dk++) z.driveK[dk] = z.restoreK[dk] * z.driveGain;
      z.seed = new Float32Array(z.n * 3);
      z.devRot = new Float32Array(z.n * 3);
      z.edgeSeedRest = new Float32Array(ed.rest.length);
      z.domQuatInv = new Float32Array(z.n * 4);
      z.driveInit = false;
      z.vertOfParticle = new Int32Array(z.n).fill(-1);
      z.domBone = new Int32Array(z.n).fill(-1);
      for (var vv = 0; vv < weld.particleOfVert.length; vv++) {
        var pi2 = weld.particleOfVert[vv];
        if (pi2 < 0) continue;
        if (z.vertOfParticle[pi2] < 0) z.vertOfParticle[pi2] = vv;
      }
      var _si = geo.attributes.skinIndex, _sw = geo.attributes.skinWeight;
      for (var pi3 = 0; pi3 < z.n; pi3++) {
        z.seed[pi3 * 3] = z.rest[pi3 * 3];
        z.seed[pi3 * 3 + 1] = z.rest[pi3 * 3 + 1];
        z.seed[pi3 * 3 + 2] = z.rest[pi3 * 3 + 2];
        z.domQuatInv[pi3 * 4] = 0; z.domQuatInv[pi3 * 4 + 1] = 0;
        z.domQuatInv[pi3 * 4 + 2] = 0; z.domQuatInv[pi3 * 4 + 3] = 1;
        var fv = z.vertOfParticle[pi3];
        if (fv >= 0 && _si && _sw) {
          var bestW = 0, bestB = -1;
          for (var kk2 = 0; kk2 < 4; kk2++) {
            var w2 = attrComp(_sw, fv, kk2);
            if (w2 > bestW) { bestW = w2; bestB = attrComp(_si, fv, kk2); }
          }
          z.domBone[pi3] = bestB;
        }
      }
      for (var er = 0; er < ed.rest.length; er++) z.edgeSeedRest[er] = ed.rest[er];
      z.peakDispMm = 0;
      z.settledAt = -1;
      z.waves = [];
      meshZones.push(z);
      zones.push(z);
      report.zones.push({
        mesh: mesh.name || '(unnamed)', zone: z.zone, preset: z.preset,
        region: !!z.region, particles: z.n, edges: ed.edges.length / 2,
        foundJoints: z.foundJoints, missingJoints: z.missingJoints
      });
    });
    if (!meshZones.length) return;

    /* displacement attribute + shader hook (non-destructive). */
    var nVerts = geo.attributes.position.count;
    var disp = new Float32Array(nVerts * 3);
    var dispAttr = new THREE.BufferAttribute(disp, 3);
    dispAttr.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('aSqfx', dispAttr);
    /* Per-frame normal recompute (measured 2026-11-16: vertex displacement
     * with stale normals reads as flat faceting at close range — the
     * control render without SquishyFX is smooth). While the lattice is
     * moving, normals are recomputed from (rest + displacement) on a
     * scratch geometry and written back through setXYZ (works on
     * interleaved attributes in r147); when the lattice settles, the
     * authored normals are restored. Morph deltas are not included in
     * the recompute (limitation — see README). */
    var nrmRec = null;
    var nrmAttr = geo.attributes.normal;
    if (nrmAttr) {
      var basePos = new Float32Array(nVerts * 3);
      var baseNrm = new Float32Array(nVerts * 3);
      var pa = geo.attributes.position;
      for (var vi = 0; vi < nVerts; vi++) {
        basePos[vi * 3] = pa.getX(vi); basePos[vi * 3 + 1] = pa.getY(vi); basePos[vi * 3 + 2] = pa.getZ(vi);
        baseNrm[vi * 3] = nrmAttr.getX(vi); baseNrm[vi * 3 + 1] = nrmAttr.getY(vi); baseNrm[vi * 3 + 2] = nrmAttr.getZ(vi);
      }
      var scratchPos = new Float32Array(basePos);
      var scratchGeo = new THREE.BufferGeometry();
      scratchGeo.setAttribute('position', new THREE.BufferAttribute(scratchPos, 3));
      if (geo.index) scratchGeo.setIndex(geo.index);
      scratchGeo.computeVertexNormals();
      nrmRec = { basePos: basePos, baseNrm: baseNrm, scratchPos: scratchPos, scratchGeo: scratchGeo, dirty: false };
    }
    var materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    materials.forEach(function (mat) {
      if (!mat || !mat.onBeforeCompile) return;
      mat.userData.__sqfxPrevOnBeforeCompile = mat.onBeforeCompile;
      mat.onBeforeCompile = function (shader) {
        shader.vertexShader = 'attribute vec3 aSqfx;\n' + shader.vertexShader.replace(
          '#include <begin_vertex>',
          '#include <begin_vertex>\ntransformed += aSqfx;');
      };
      /* NOTE: do NOT override customProgramCacheKey with a constant —
       * that collapses distinct materials onto one program and fails
       * validation (measured 2026-11-16: Shader Error 1282 x4). The new
       * onBeforeCompile.toString() already changes the default cache key,
       * so programs recompile correctly per material. */
      mat.needsUpdate = true;
    });
    mesh.userData.__sqfx = { disp: disp, dispAttr: dispAttr, materials: materials, meshZones: meshZones, nrmRec: nrmRec };
    attachedMeshes.push(mesh);
    report.meshes.push({ name: mesh.name || '(unnamed)', verts: nVerts, zones: meshZones.map(function (z) { return z.zone; }) });
  });

  if (!zones.length) {
    return { ok: false, error: 'no zones built on any mesh', report: report };
  }

  /* Bind-space unit scale (measured 2026-11-16: Madelyn loads 0.032 m
   * tall in world units — her GLB units are not meters). All distance
   * constants (contact radius, max throw, wave speed/width) assume
   * meter-scale bind space, so derive a scale factor from the BIND-space
   * height of the BODY (union of the zone meshes' geometry bounding
   * boxes, in mesh-local coordinates — immune to root-node scales).
   * NOTE: the zone lattice itself must NOT be the measure — it spans
   * chest-to-thigh only (~1.06 m on Kiriko) and would inflate throws
   * 1.6x. scaleF = 1 when the body is already 1.2–2.2 m tall, else
   * 1.7/bindHeight. The physics stays proportional on any-unit model. */
  var minY = Infinity, maxY = -Infinity;
  /* ALL skinned meshes, not just zone meshes: zone meshes span
   * chest-to-thigh only, which would understate the body height. */
  meshes.forEach(function (mesh) {
    var g = mesh.geometry;
    if (!g.boundingBox) g.computeBoundingBox();
    if (g.boundingBox.min.y < minY) minY = g.boundingBox.min.y;
    if (g.boundingBox.max.y > maxY) maxY = g.boundingBox.max.y;
  });
  var bindHeight = (maxY > minY) ? (maxY - minY) : 0;
  var scaleF = (bindHeight >= 1.2 && bindHeight <= 2.2) ? 1 : (bindHeight > 0.01 ? 1.7 / bindHeight : 1);
  zones.forEach(function (z) {
    z.maxDisp = (z.maxDispMm / 1000) * scaleF;       /* bind units */
    z.rippleSpeed = z.rippleSpeedMs * scaleF;         /* bind units / s */
  });
  report.bindHeightM = Math.round(bindHeight * 1000) / 1000;
  report.scaleF = Math.round(scaleF * 10000) / 10000;
  report.enabledBoneChains = boneEngine ? boneEngine.chains.filter(function (c) { return c.enabled !== false; }).length : 0;

  /* ---- motion drive scratch (see the drive note at the restoreK block) ---- */
  var _dm = new THREE.Matrix4(), _dmInv = new THREE.Matrix4(), _dv = new THREE.Vector3();
  var _dq = new THREE.Quaternion(), _dq2 = new THREE.Quaternion();
  /* Drive one zone from the CURRENT skeleton pose: seed = CPU-skinned
   * particle positions (mesh-local), edge rests re-based to the seeded
   * lengths, dominant-bone inverse relative quats cached for scatter.
   * Same skinning math as the XPBD adapter's seedLocalPositions
   * (bone.matrixWorld x boneInverse, pulled back through the inverse
   * mesh matrix). Called once per step(), before the substeps; the
   * seed is fixed within the frame. First call snaps pos = prev =
   * seed (no velocity transient at attach/teleport).
   * NOTE: invMesh uses its OWN matrix (_dmInv) — the bone-blend
   * scratch (_dm) must not alias it, or the seed is garbage. */
  function driveZone(z) {
    if (!z.motionDrive) return;
    var mesh = z.mesh, geo = mesh.geometry;
    var skel = mesh.skeleton;
    if (!skel || !skel.bones) return;
    var bones = skel.bones, boneInverses = skel.boneInverses;
    var posAttr = geo.attributes.position;
    var si = geo.attributes.skinIndex, sw = geo.attributes.skinWeight;
    var invMesh = _dmInv.copy(mesh.matrixWorld).invert();
    var n = z.n, seed = z.seed;
    for (var i = 0; i < n; i++) {
      var vi = z.vertOfParticle[i];
      if (vi < 0) continue;
      var x = posAttr.getX(vi), y = posAttr.getY(vi), zz = posAttr.getZ(vi);
      var sx = 0, sy = 0, sz = 0;
      if (si && sw && boneInverses) {
        for (var k = 0; k < 4; k++) {
          var w = attrComp(sw, vi, k);
          if (!w) continue;
          var bi = attrComp(si, vi, k);
          var bone = bones[bi];
          if (!bone) continue;
          _dm.multiplyMatrices(bone.matrixWorld, boneInverses[bi]);
          sx += w * (_dm.elements[0] * x + _dm.elements[4] * y + _dm.elements[8] * zz + _dm.elements[12]);
          sy += w * (_dm.elements[1] * x + _dm.elements[5] * y + _dm.elements[9] * zz + _dm.elements[13]);
          sz += w * (_dm.elements[2] * x + _dm.elements[6] * y + _dm.elements[10] * zz + _dm.elements[14]);
        }
      } else { sx = x; sy = y; sz = zz; }
      _dv.set(sx, sy, sz).applyMatrix4(invMesh);
      seed[i * 3] = _dv.x; seed[i * 3 + 1] = _dv.y; seed[i * 3 + 2] = _dv.z;
    }
    /* Re-base edge rest lengths to the seeded (posed) lengths — same
     * FIX X2 reasoning as the XPBD adapter: bind-length edges would
     * drag the posed lattice back toward the T-pose. */
    var edges = z.edges, eRest = z.edgeSeedRest;
    for (var e = 0; e < eRest.length; e++) {
      var a = edges[e * 2], b = edges[e * 2 + 1];
      var ex = seed[b * 3] - seed[a * 3];
      var ey = seed[b * 3 + 1] - seed[a * 3 + 1];
      var ez = seed[b * 3 + 2] - seed[a * 3 + 2];
      eRest[e] = Math.sqrt(ex * ex + ey * ey + ez * ez) || 1e-6;
    }
    /* Dominant-bone inverse relative quats for scatter (same mapping
     * as the XPBD writeBack: qRel^-1, qRel = qMesh^-1 * qBone). */
    mesh.getWorldQuaternion(_dq2).invert();
    for (var p = 0; p < n; p++) {
      var db = z.domBone[p];
      if (db >= 0 && bones[db]) {
        bones[db].getWorldQuaternion(_dq);
        _dq.premultiply(_dq2);
        _dq.invert();
        z.domQuatInv[p * 4] = _dq.x; z.domQuatInv[p * 4 + 1] = _dq.y;
        z.domQuatInv[p * 4 + 2] = _dq.z; z.domQuatInv[p * 4 + 3] = _dq.w;
      } else {
        z.domQuatInv[p * 4] = 0; z.domQuatInv[p * 4 + 1] = 0;
        z.domQuatInv[p * 4 + 2] = 0; z.domQuatInv[p * 4 + 3] = 1;
      }
    }
    if (!z.driveInit) {
      z.pos.set(seed);
      z.prev.set(seed);
      z.driveInit = true;
    }
    /* Seed movement diagnostic (motion drive): max per-frame seed
     * displacement for this zone, in bind units. Exposed via
     * api.seedMoveMm(). A healthy drive on a mocap clip moves the seed
     * a few mm/frame; a jump of tens of mm means the seed teleported
     * (stale bone matrices at the snap, or a bad skinning). */
    if (!z.prevSeed) {
      z.prevSeed = new Float32Array(z.n * 3);
      z.prevSeed.set(seed);
      z.seedMove = 0;
    } else {
      var sm = 0;
      for (var mi = 0; mi < n; mi++) {
        var mdx = seed[mi * 3] - z.prevSeed[mi * 3];
        var mdy = seed[mi * 3 + 1] - z.prevSeed[mi * 3 + 1];
        var mdz = seed[mi * 3 + 2] - z.prevSeed[mi * 3 + 2];
        var md = Math.sqrt(mdx * mdx + mdy * mdy + mdz * mdz);
        if (md > sm) sm = md;
      }
      z.seedMove = sm;
      z.prevSeed.set(seed);
    }
  }

  var api = {
    ok: true,
    preset: preset,
    zones: zones,
    boneEngine: boneEngine,
    report: report,
    scaleF: scaleF,
    bindHeightM: bindHeight,
    time: 0,
    lastSlap: null,
    stepMs: 0,

    /* Slap / touch at a WORLD point, along a WORLD direction.
     * force01: 0..1 — 0.15 soft touch, 1.0 full slap (spec 1.1).
     * trigger: 'sphere' | 'plane' | null (null = plain impulse, no wave).
     * Returns { zone, distM, force, peakMm } or { ok:false }. */
    slap: function (pointWorld, dirWorld, force01, opts2) {
      opts2 = opts2 || {};
      force01 = clamp(force01 == null ? 0.6 : force01, 0, 1);
      var trigger = opts2.trigger !== undefined ? opts2.trigger : ((preset.trigger && preset.trigger.default) || 'sphere');
      /* Zone first: the zone whose NEAREST PARTICLE is closest to the hit
       * point. (Nearest-CENTROID misfires for edge/apex hits — the
       * centroid is the mean of a spread-out sub-zone, so a buttock-apex
       * hit sat nearer a thigh sub-zone's centroid (0.207 m) than any
       * glute centroid (0.264 m), and the slap failed at 0.49 m even
       * though a glute particle sat exactly ON the hit point, measured
       * 2026-11-16 on megami-served. The slap point is always a surface
       * point — a tap raycast or the camera-facing apex — so the nearest
       * particle IS the flesh that was hit. The slap point is converted
       * into EACH zone mesh's local (bind) space, because meshes in one
       * GLB need not share a node transform. Then the nearest particle
       * within that zone. ZONE HINT (opts2.zone): zones overlap on shared
       * boundary verts (Adri's glute region and thigh bone zone share the
       * upper-buttock verts, so the glute apex is distance 0 from BOTH —
       * the first zone in array order won and the glute slap landed on
       * the thighs, measured 2026-11-16). When the caller names the zone
       * it aimed at, that zone wins if it has a particle within the
       * acceptance radius; otherwise the global nearest particle wins. */
      var bestZone = null, bestD2 = Infinity, bestLp = null, bestLd = null;
      var hintZone = null, hintD2 = Infinity, hintLp = null, hintLd = null;
      var wantZone = opts2.zone || null;
      zones.forEach(function (z) {
        var inv = z.mesh.matrixWorld.clone().invert();
        var lp = pointWorld.clone().applyMatrix4(inv);
        var ld = dirWorld.clone().transformDirection(inv);
        var d2min = Infinity;
        for (var i = 0; i < z.n; i++) {
          var dx2 = z.rest[i * 3] - lp.x, dy2 = z.rest[i * 3 + 1] - lp.y, dz2 = z.rest[i * 3 + 2] - lp.z;
          var d22 = dx2 * dx2 + dy2 * dy2 + dz2 * dz2;
          if (d22 < d2min) d2min = d22;
        }
        if (d2min < bestD2) { bestD2 = d2min; bestZone = z; bestLp = lp; bestLd = ld; }
        if (wantZone && z.zone === wantZone && d2min < hintD2) { hintD2 = d2min; hintZone = z; hintLp = lp; hintLd = ld; }
      });
      if (hintZone && hintD2 <= 0.35 * 0.35) { bestZone = hintZone; bestD2 = hintD2; bestLp = hintLp; bestLd = hintLd; }
      var lp = bestLp, ld = bestLd;
      if (!bestZone || bestD2 > 0.35 * 0.35) {
        return { ok: false, reason: 'no zone vertex within 0.35 m of slap point', distM: Math.sqrt(bestD2) };
      }
      var z0 = bestZone;
      /* force-reactive impulse (spec 1.1-1.3): amplitude scales with
       * force; contact area moves most, falloff across the zone.
       * amp is the INTENDED achieved throw (bind units); the velocity
       * kick is amp x kickScale (see solverParams — unscaled velocity
       * coasts ~1/(1-retain) and saturates the clamp at any force). */
      var R = 0.22 * (api.scaleF || 1); /* contact radius, bind units */
      var amp = (z0.slapAmp * (z0.maxDisp != null ? z0.maxDisp : z0.maxDispMm / 1000)) * (0.25 + 0.75 * force01);
      for (var i = 0; i < z0.n; i++) {
        var dx = z0.rest[i * 3] - lp.x, dy = z0.rest[i * 3 + 1] - lp.y, dz = z0.rest[i * 3 + 2] - lp.z;
        var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (d > R) continue;
        var fall = (1 - d / R);
        fall = fall * fall;
        var push = amp * z0.sp.kickScale * z0.sp.kickGain * fall * z0.maskArr[i];
        /* Verlet velocity kick: prev -= dir * push (push = bind units/step). */
        z0.prev[i * 3] -= ld.x * push;
        z0.prev[i * 3 + 1] -= ld.y * push;
        z0.prev[i * 3 + 2] -= ld.z * push;
      }
      z0.peakDispMm = Math.max(z0.peakDispMm, amp * 1000 / (api.scaleF || 1));
      /* Slap Wave (spec §3): auto-fired on every slap; the front runs at
       * rippleSpeedMs and re-kicks particles as it passes. */
      if (trigger) {
        z0.waves.push({
          mode: trigger, t0: api.time,
          ox: lp.x, oy: lp.y, oz: lp.z,
          dx: ld.x, dy: ld.y, dz: ld.z,
          speed: z0.rippleSpeed != null ? z0.rippleSpeed : z0.rippleSpeedMs, decay: z0.rippleDecay,
          /* The wave is a SLAP wave: it scales with force AGAIN on top of
           * amp's own force factor (measured 2026-11-16: with a
           * force-linear wave, the soft-touch peak was 6.4 mm vs the hard
           * slap's 10.4 — a 1.6x ratio instead of the designed 2.76x,
           * because the late-arriving wave doubled the small soft peak
           * while adding little to the hard one). At force 1.0 this is
           * unchanged, so the hard-slap calibration in §5 still holds. */
          amp: amp * 0.4 * force01, width: 0.06 * (api.scaleF || 1),
          duration: preset.trigger && preset.trigger.duration != null ? preset.trigger.duration : 1.2
        });
      }
      /* Bone layer: same slap, force-scaled power (existing kickAt). */
      if (boneEngine) {
        try { boneEngine.kickAt(pointWorld, dirWorld, 0.02 + 0.09 * force01, 0.45); } catch (e) {}
      }
      api.lastSlap = { zone: z0.zone, at: api.time, force: force01, trigger: trigger, distM: Math.sqrt(bestD2) };
      return { ok: true, zone: z0.zone, distM: Math.sqrt(bestD2), force: force01, peakMm: Math.round(amp * 1000 / (api.scaleF || 1) * 10) / 10 };
    },

    step: function (dt) {
      var t0 = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      api.time += dt;
      /* Motion drive (2026-11-17): seed every zone from the current
       * skeleton pose BEFORE the substeps, once per frame. Refresh the
       * whole model matrixWorld first — FSMP.step (which runs before
       * this in body-physics.js) moved bones after the harness's own
       * updateMatrixWorld, and the drive's skinning needs current
       * bone.matrixWorld values. The seed is fixed within the frame;
       * stepZone then integrates the lattice toward the moving seed
       * (the lag/overshoot IS the jiggle). */
      root.updateMatrixWorld(true);
      zones.forEach(function (z) { driveZone(z); });
      var sub = dt > 0.025 ? 2 : 1;
      var sdt = dt / sub;
      for (var s = 0; s < sub; s++) {
        zones.forEach(function (z) { stepZone(z, sdt, api.time); });
      }
      if (boneEngine) { try { boneEngine.step(dt); } catch (e) {} }
      /* scatter particle displacement -> per-vertex attribute.
       * With the drive, the displacement is the deviation from the
       * CURRENT seeded surface, rotated into bind space by the
       * dominant bone's inverse relative quaternion (same mapping as
       * the XPBD writeBack); without it, the legacy pos - rest. */
      var _sq = new THREE.Quaternion(), _sv = new THREE.Vector3();
      attachedMeshes.forEach(function (mesh) {
        var rec = mesh.userData.__sqfx;
        if (!rec) return;
        rec.disp.fill(0);
        var maxD2 = 0;
        rec.meshZones.forEach(function (z) {
          var driving = z.motionDrive && z.driveInit;
          var devRot = z.devRot;
          if (driving) {
            for (var di = 0; di < z.n; di++) {
              var ddx = z.pos[di * 3] - z.seed[di * 3];
              var ddy = z.pos[di * 3 + 1] - z.seed[di * 3 + 1];
              var ddz = z.pos[di * 3 + 2] - z.seed[di * 3 + 2];
              _sq.set(z.domQuatInv[di * 4], z.domQuatInv[di * 4 + 1], z.domQuatInv[di * 4 + 2], z.domQuatInv[di * 4 + 3]);
              _sv.set(ddx, ddy, ddz).applyQuaternion(_sq);
              devRot[di * 3] = _sv.x; devRot[di * 3 + 1] = _sv.y; devRot[di * 3 + 2] = _sv.z;
            }
          }
          var pov = z.particleOfVert;
          for (var v = 0; v < pov.length; v++) {
            var pi = pov[v];
            if (pi < 0) continue;
            var dx, dy, dz;
            if (driving) {
              dx = devRot[pi * 3]; dy = devRot[pi * 3 + 1]; dz = devRot[pi * 3 + 2];
            } else {
              dx = z.pos[pi * 3] - z.rest[pi * 3];
              dy = z.pos[pi * 3 + 1] - z.rest[pi * 3 + 1];
              dz = z.pos[pi * 3 + 2] - z.rest[pi * 3 + 2];
            }
            rec.disp[v * 3] = dx; rec.disp[v * 3 + 1] = dy; rec.disp[v * 3 + 2] = dz;
            var d2 = dx * dx + dy * dy + dz * dz;
            if (d2 > maxD2) maxD2 = d2;
          }
        });
        rec.dispAttr.needsUpdate = true;
        /* normals from displaced positions while moving; restore the
         * authored normals once the lattice is at rest (< 0.5 mm). */
        var nr = rec.nrmRec;
        if (nr) {
          var moving = Math.sqrt(maxD2) > 0.0005;
          var geo = mesh.geometry, nrmAttr = geo.attributes.normal;
          if (moving) {
            var n = nr.basePos.length;
            for (var vi = 0; vi < n; vi++) nr.scratchPos[vi] = nr.basePos[vi] + rec.disp[vi];
            nr.scratchGeo.attributes.position.needsUpdate = true;
            nr.scratchGeo.computeVertexNormals();
            var sn = nr.scratchGeo.attributes.normal;
            var nv = sn.count;
            for (var ni = 0; ni < nv; ni++) nrmAttr.setXYZ(ni, sn.getX(ni), sn.getY(ni), sn.getZ(ni));
            nrmAttr.needsUpdate = true;
            nr.dirty = true;
          } else if (nr.dirty) {
            var bn = nr.baseNrm, nn = bn.length / 3;
            for (var bi = 0; bi < nn; bi++) nrmAttr.setXYZ(bi, bn[bi * 3], bn[bi * 3 + 1], bn[bi * 3 + 2]);
            nrmAttr.needsUpdate = true;
            nr.dirty = false;
          }
        }
      });
      var t1 = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      api.stepMs = t1 - t0;
    },

    /* Peak displacement right now (mm, real-world scale) per zone +
     * overall; used by the harness gate (force scaling, settle,
     * residual jitter). Bind units are divided back out by scaleF.
     * With the motion drive, the peak is the deviation from the
     * CURRENT seeded surface (the jiggle) — measuring from the bind
     * rest would report the skeletal motion as jiggle. */
    peakNowMm: function () {
      var out = {}, overall = 0;
      var sf = api.scaleF || 1;
      zones.forEach(function (z) {
        var ref = (z.motionDrive && z.driveInit) ? z.seed : z.rest;
        var peak = 0;
        for (var i = 0; i < z.n; i++) {
          var dx = z.pos[i * 3] - ref[i * 3], dy = z.pos[i * 3 + 1] - ref[i * 3 + 1], dz = z.pos[i * 3 + 2] - ref[i * 3 + 2];
          var d = Math.sqrt(dx * dx + dy * dy + dz * dz) * 1000 / sf;
          if (d > peak) peak = d;
        }
        /* Same-named sub-zones (Adri belly/glutes) max-aggregate: an
         * overwrite here reported the untouched sub-zone's 0 (measured
         * 2026-11-16 — belly/glutes sampled 0.0 while the kicked
         * sub-zone peaked). */
        out[z.zone] = Math.round(Math.max(out[z.zone] || 0, peak) * 10) / 10;
        if (peak > overall) overall = peak;
      });
      out._overall = Math.round(overall * 10) / 10;
      return out;
    },

    /* Max per-frame seed displacement (mm, real-world scale) per zone —
     * the motion-drive diagnostic: how far the skeleton moved the
     * seeded surface since the last drive pass. */
    seedMoveMm: function () {
      var out = {};
      var sf = api.scaleF || 1;
      zones.forEach(function (z) {
        var sm = (z.seedMove || 0) * 1000 / sf;
        out[z.zone] = Math.round(Math.max(out[z.zone] || 0, sm) * 10) / 10;
      });
      return out;
    },

    /* Per-side lateral deviation (mm) of one zone, split by the sign of
     * the particle's BIND x (mesh-local left/right). Returns the signed
     * mean lateral (x) deviation of (pos - seed) per side + the peak
     * |x| deviation per side. The waddle gate reads the glutes zone:
     * the two cheeks must move differentially (per-side >= +/-1.4 cm
     * on the source). Keyed negX/posX — the caller labels L/R from
     * the thigh-bone bind positions. Null when the zone has no drive. */
    lateralBySide: function (zoneName) {
      var out = null;
      var sf = api.scaleF || 1;
      zones.forEach(function (z) {
        if (z.zone !== zoneName || out) return;
        if (!z.motionDrive || !z.driveInit) return;
        var neg = { sum: 0, n: 0, peak: 0 }, pos = { sum: 0, n: 0, peak: 0 };
        for (var i = 0; i < z.n; i++) {
          var dx = (z.pos[i * 3] - z.seed[i * 3]) * 1000 / sf;
          var side = z.rest[i * 3] < 0 ? neg : pos;
          side.sum += dx; side.n++;
          var ax = Math.abs(dx);
          if (ax > side.peak) side.peak = ax;
        }
        out = {
          negX: { meanMm: neg.n ? Math.round(neg.sum / neg.n * 10) / 10 : 0, peakMm: Math.round(neg.peak * 10) / 10, n: neg.n },
          posX: { meanMm: pos.n ? Math.round(pos.sum / pos.n * 10) / 10 : 0, peakMm: Math.round(pos.peak * 10) / 10, n: pos.n },
          diffMm: Math.round(Math.abs((neg.n ? neg.sum / neg.n : 0) - (pos.n ? pos.sum / pos.n : 0)) * 10) / 10
        };
      });
      return out;
    },

    /* Per-side SEED position (mm) of one zone, split by the sign of the
     * particle's BIND x. The seed is the CPU-skinned (posed) vertex
     * position — i.e. the actual glute landmark position from the
     * MOCAP (bones), not the lattice lag. Returns the per-side mean
     * seed (x, y, z) + the per-axis difference between the sides.
     * The waddle source number "per-side glute differential >= +/-1.4
     * cm" is a MOCAP number (pelvis sway 6.6-6.8 cm + roll 10-10.7 deg
     * moving the two glute landmarks differently) — it lives in the
     * SEED differential, not in the lattice-lag differential that
     * lateralBySide measures. The pelvis translation cancels in the
     * L-R difference, isolating the differential (roll + asymmetric
     * thigh motion). Null when the zone has no drive. */
    seedLateralBySide: function (zoneName) {
      var out = null;
      var sf = api.scaleF || 1;
      zones.forEach(function (z) {
        if (z.zone !== zoneName || out) return;
        if (!z.motionDrive || !z.driveInit) return;
        var neg = { sx: 0, sy: 0, sz: 0, n: 0 }, pos = { sx: 0, sy: 0, sz: 0, n: 0 };
        for (var i = 0; i < z.n; i++) {
          var side = z.rest[i * 3] < 0 ? neg : pos;
          side.sx += z.seed[i * 3]; side.sy += z.seed[i * 3 + 1]; side.sz += z.seed[i * 3 + 2]; side.n++;
        }
        var k = 1000 / sf;
        var nm = neg.n ? { x: neg.sx / neg.n * k, y: neg.sy / neg.n * k, z: neg.sz / neg.n * k } : { x: 0, y: 0, z: 0 };
        var pm = pos.n ? { x: pos.sx / pos.n * k, y: pos.sy / pos.n * k, z: pos.sz / pos.n * k } : { x: 0, y: 0, z: 0 };
        var r1 = function (v) { return Math.round(v * 10) / 10; };
        out = {
          negX: { x: r1(nm.x), y: r1(nm.y), z: r1(nm.z), n: neg.n },
          posX: { x: r1(pm.x), y: r1(pm.y), z: r1(pm.z), n: pos.n },
          diffXmm: r1(Math.abs(nm.x - pm.x)),
          diffYmm: r1(Math.abs(nm.y - pm.y)),
          diffZmm: r1(Math.abs(nm.z - pm.z))
        };
      });
      return out;
    },

    detach: function () {
      attachedMeshes.forEach(function (mesh) {
        var rec = mesh.userData.__sqfx;
        if (!rec) return;
        rec.materials.forEach(function (mat) {
          if (!mat) return;
          if (mat.userData.__sqfxPrevOnBeforeCompile !== undefined) mat.onBeforeCompile = mat.userData.__sqfxPrevOnBeforeCompile;
          mat.needsUpdate = true;
        });
        mesh.geometry.deleteAttribute('aSqfx');
        var nr = rec.nrmRec;
        if (nr && nr.dirty) {
          var nrmAttr = mesh.geometry.attributes.normal, bn = nr.baseNrm, nn = bn.length / 3;
          for (var bi = 0; bi < nn; bi++) nrmAttr.setXYZ(bi, bn[bi * 3], bn[bi * 3 + 1], bn[bi * 3 + 2]);
          nrmAttr.needsUpdate = true;
        }
        delete mesh.userData.__sqfx;
      });
      zones.length = 0;
    }
  };
  return api;
}

function stepZone(z, dt, time) {
  var n = z.n, pos = z.pos, prev = z.prev, rest = z.rest;
  /* Motion drive (2026-11-17): when the drive is live, the spring
   * target is the CURRENT seeded surface (not the bind rest), the edge
   * rests are the seeded lengths, and the spring is driveK — so the
   * lattice trails the moving skeleton and the lag/overshoot is the
   * jiggle. When the drive is off (or before its first snap), this is
   * exactly the original bind-space behaviour. */
  var driving = z.motionDrive && z.driveInit;
  var tgt = driving ? z.seed : z.rest;
  var kkArr = driving ? z.driveK : z.restoreK;
  var retain = z.sp.retain;
  var maxDisp = z.maxDisp != null ? z.maxDisp : z.maxDispMm / 1000;
  var i, i3;
  /* Verlet integrate + spring back to rest (no gravity in the surface
   * layer: sag is carried by the bone ropes; bind-space gravity would be
   * wrong under a rotated model root). */
  for (i = 0; i < n; i++) {
    i3 = i * 3;
    var vx = (pos[i3] - prev[i3]) * retain;
    var vy = (pos[i3 + 1] - prev[i3 + 1]) * retain;
    var vz = (pos[i3 + 2] - prev[i3 + 2]) * retain;
    prev[i3] = pos[i3]; prev[i3 + 1] = pos[i3 + 1]; prev[i3 + 2] = pos[i3 + 2];
    var k = kkArr[i];
    pos[i3] += vx + (tgt[i3] - pos[i3]) * k;
    pos[i3 + 1] += vy + (tgt[i3 + 1] - pos[i3 + 1]) * k;
    pos[i3 + 2] += vz + (tgt[i3 + 2] - pos[i3 + 2]) * k;
  }
  /* Edge distance constraints: this coupling is what propagates the
   * ripple across the surface (spec §2.1/2.5). */
  var edges = z.edges, edgeRest = driving ? z.edgeSeedRest : z.edgeRest, relax = z.sp.relax;
  for (var it = 0; it < z.sp.iters; it++) {
    for (var e = 0; e < edgeRest.length; e++) {
      var a = edges[e * 2], b = edges[e * 2 + 1];
      var a3 = a * 3, b3 = b * 3;
      var dx = pos[b3] - pos[a3], dy = pos[b3 + 1] - pos[a3 + 1], dz = pos[b3 + 2] - pos[a3 + 2];
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-9;
      var diff = (d - edgeRest[e]) / d * relax;
      var wa = z.invMass[a], wb = z.invMass[b], ws = wa + wb;
      if (!ws) continue;
      var fa = wa / ws, fb = wb / ws;
      pos[a3] += dx * diff * fa; pos[a3 + 1] += dy * diff * fa; pos[a3 + 2] += dz * diff * fa;
      pos[b3] -= dx * diff * fb; pos[b3 + 1] -= dy * diff * fb; pos[b3 + 2] -= dz * diff * fb;
    }
  }
  /* Slap Wave fronts (spec §3): expanding sphere or plane sweep. */
  for (var w = z.waves.length - 1; w >= 0; w--) {
    var wv = z.waves[w];
    var age = time - wv.t0;
    if (age > wv.duration) { z.waves.splice(w, 1); continue; }
    var front = wv.speed * age;
    var env = Math.exp(-wv.decay * age) * (1 - age / wv.duration);
    if (env <= 0.01) { z.waves.splice(w, 1); continue; }
    var halfW = wv.width / 2;
    for (i = 0; i < n; i++) {
      i3 = i * 3;
      var rx = pos[i3] - wv.ox, ry = pos[i3 + 1] - wv.oy, rz = pos[i3 + 2] - wv.oz;
      var dist = wv.mode === 'plane'
        ? (rx * wv.dx + ry * wv.dy + rz * wv.dz)
        : Math.sqrt(rx * rx + ry * ry + rz * rz);
      var off = Math.abs(dist - front);
      if (off > halfW) continue;
      var band = Math.cos((Math.PI * (dist - front)) / wv.width) * 0.5 + 0.5;
      /* wave amp is in achieved-displacement units: scale by kickScale
       * like the slap kick, or the front re-kicks the zone to the clamp
       * on every pass (same saturation bug as the slap). */
      var push = wv.amp * z.sp.kickScale * z.sp.kickGain * band * env * z.maskArr[i] * (dt * 60);
      prev[i3] -= wv.dx * push;
      prev[i3 + 1] -= wv.dy * push;
      prev[i3 + 2] -= wv.dz * push;
    }
  }
  /* Clamp throw to the preset max (spec: throw depth is a preset property).
   * Measured from the drive target when driving (the deviation from the
   * current posed surface), from bind rest otherwise. */
  for (i = 0; i < n; i++) {
    i3 = i * 3;
    var ex = pos[i3] - tgt[i3], ey = pos[i3 + 1] - tgt[i3 + 1], ez = pos[i3 + 2] - tgt[i3 + 2];
    var len = Math.sqrt(ex * ex + ey * ey + ez * ez);
    if (len > maxDisp) {
      var f = maxDisp / len;
      pos[i3] = tgt[i3] + ex * f;
      pos[i3 + 1] = tgt[i3 + 1] + ey * f;
      pos[i3 + 2] = tgt[i3 + 2] + ez * f;
    }
  }
}

return {
  PRESET_BEHAVIORS: PRESET_BEHAVIORS,
  attach: attach,
  solverParams: solverParams,
  buildZoneMask: buildZoneMask,
  VERSION: 'squishyfx-native/1 (2026-11-16; motion drive 2026-11-17)'
};
}));
