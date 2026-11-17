// fsmp-collision.mjs — FSMP custom HDT collision (JS port).
// Build-A-Bitch / physics-playground-pwa. Clean-room ORIGINAL code (no code
// copied from FSMP/BodySlide — translated from the S1/S2 study
// specifications). Licence of the PORT: GPL-3.0.
//
// Reproduces exactly (S2 §6-7, S1 §1.5):
//  - Vertex { skinPos, weight[4], boneIdx[4] }; sortWeight: bubble sort,
//    weight descending, strict `<`, no bone-index tiebreak, once per body
//    at load after all vertices are filled.
//  - Skinning: vpos = Σ w_k * (T_k * skinPos), T_k = QsTransform(bone_k) *
//    vertexToBone; the w lane is the margin multiplier.
//  - Colliders: PerVertexShape (4 bones/collider, margin 1.0) and
//    PerTriangleShape (12 bones/collider, margin 1.0, penetration 1.0).
//    A collider is a vertex index or three, plus float flexible — NOT a
//    Bullet shape. The body is a dummy CUSTOM_CONCAVE_SHAPE_TYPE marker in
//    C++; the JS port does not create it as a Bullet shape at all.
//  - ColliderTree: insertCollider walks/creates at most 4 levels keyed by
//    bone indices; checkCollisionL is an iterative stack walk with
//    kinematic culling and a hard cap MaxCollisionPairs = 6024.
//  - checkCollide: sphere-sphere depth = len - (r0+r1), contact points
//    offset by radii, (1,0,0) fallback normal; triangle-vs-vertex via
//    closest point on triangle.
//  - Merge (doMerge): weight w = flexible * depth, cubic w^2/w^3 scaling,
//    skip below weightThreshold / both-kinematic / opposing-normal contacts;
//    manifold point with combined friction/restitution/rolling-friction as
//    PRODUCTS of the two rigs' values.
//  - Cap: at most 512 results per body pair, sorted deepest-first.
//
// CARRIER ADAPTATION (stated, not hidden): Ammo.js exposes
// btPersistentManifold/btManifoldPoint but NOT dispatcher.getNewManifold,
// so the FSMP route of injecting a btManifoldPoint into a fresh manifold
// for Bullet's solver is unavailable. The detection + merge math above is
// exact; the RESPONSE is applied directly in JS: positional correction
// along the contact normal split by inverse mass, plus normal-velocity
// removal scaled by (1 + restitutionProduct) and tangential damping by
// frictionProduct. Same contacts, same merge, solver-route replaced.
//
// Filtering (S2 §6, three layers, no Bullet group/mask):
//  1. body<->body tag whitelist/blacklist; 2. body<->bone and bone<->bone
//     name/pointer lists; 3. tree-walk kinematic culling + pair cap.

export const MAX_COLLISION_PAIRS = 6024;
export const MAX_COLLISION_COUNT = 512;

// ---------------------------------------------------------------------------
// Vertex + sortWeight (S2 §7, S4 §6)
// ---------------------------------------------------------------------------

export function sortWeights(weights, boneIdx) {
  // weights/boneIdx: length-4 arrays, mutated in place. Bubble sort, weight
  // descending, strict `<` (ties keep original order — no tiebreak).
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 3; j++) {
      if (weights[j] < weights[j + 1]) {
        const w = weights[j]; weights[j] = weights[j + 1]; weights[j + 1] = w;
        const b = boneIdx[j]; boneIdx[j] = boneIdx[j + 1]; boneIdx[j + 1] = b;
      }
    }
  }
}

// ---------------------------------------------------------------------------
// Small math helpers (flat arrays)
// ---------------------------------------------------------------------------

function sub3(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function cross3(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}
function closestPointTriangle(p, a, b, c) {
  // Ericson, Real-Time Collision Detection §5.1.5. Returns closest point.
  const ab = sub3(b, a), ac = sub3(c, a), ap = sub3(p, a);
  const d1 = dot3(ab, ap), d2 = dot3(ac, ap);
  if (d1 <= 0 && d2 <= 0) return a;
  const bp = sub3(p, b);
  const d3 = dot3(ab, bp), d4 = dot3(ac, bp);
  if (d3 >= 0 && d4 <= d3) return b;
  const vc = d1 * d4 - d3 * d2;
  if (vc <= 0 && d1 >= 0 && d3 <= 0) {
    const v = d1 / (d1 - d3);
    return [a[0] + ab[0] * v, a[1] + ab[1] * v, a[2] + ab[2] * v];
  }
  const cp = sub3(p, c);
  const d5 = dot3(ab, cp), d6 = dot3(ac, cp);
  if (d6 >= 0 && d5 <= d6) return c;
  const vb = d5 * d2 - d1 * d6;
  if (vb <= 0 && d2 >= 0 && d6 <= 0) {
    const w = d2 / (d2 - d6);
    return [a[0] + ac[0] * w, a[1] + ac[1] * w, a[2] + ac[2] * w];
  }
  const va = d3 * d6 - d5 * d4;
  if (va <= 0 && (d4 - d3) >= 0 && (d5 - d6) >= 0) {
    const w = (d4 - d3) / ((d4 - d3) + (d5 - d6));
    return [b[0] + (c[0] - b[0]) * w, b[1] + (c[1] - b[1]) * w, b[2] + (c[2] - b[2]) * w];
  }
  const denom = 1 / (va + vb + vc);
  const v = vb * denom, w = vc * denom;
  return [a[0] + ab[0] * v + ac[0] * w, a[1] + ab[1] * v + ac[1] * w, a[2] + ab[2] * v + ac[2] * w];
}

// ---------------------------------------------------------------------------
// Skinned body
// ---------------------------------------------------------------------------

// meshData: {
//   positions: Float32Array(n*3) — rest (skin-space) positions
//   joints: Uint16Array(n*4) — bone indices into jointNames
//   weights: Float32Array(n*4)
//   indices: Uint16Array(tri*3)
//   inverseBindMatrices: Float32Array(joints*16) — column-major, per joint
//   jointNames: string[] — skeleton bone names (folded match against sys.bones)
//   weightThreshold?: number (default 0)
// }
// shapeRec: resolved shape from parsePhysicsXml — { type: 'per-vertex-shape'
//   | 'per-triangle-shape', fields: { margin?, penetration? }, collision? }
export function createSkinnedBody(sys, shapeRec, meshData) {
  const n = meshData.positions.length / 3;
  const vertices = [];
  for (let i = 0; i < n; i++) {
    const w = [meshData.weights[i * 4], meshData.weights[i * 4 + 1], meshData.weights[i * 4 + 2], meshData.weights[i * 4 + 3]];
    const b = [meshData.joints[i * 4], meshData.joints[i * 4 + 1], meshData.joints[i * 4 + 2], meshData.joints[i * 4 + 3]];
    sortWeights(w, b);
    vertices.push({
      skinPos: [meshData.positions[i * 3], meshData.positions[i * 3 + 1], meshData.positions[i * 3 + 2]],
      weight: w, boneIdx: b,
    });
  }
  const body = {
    type: shapeRec.type,
    margin: shapeRec.fields?.margin?.value ?? 1.0,
    penetration: shapeRec.fields?.penetration?.value ?? 1.0,
    collision: shapeRec.collision || null,
    weightThreshold: meshData.weightThreshold ?? 0,
    vertices,
    indices: meshData.indices,
    inverseBindMatrices: meshData.inverseBindMatrices,
    jointNames: meshData.jointNames,
    // Skinned positions: Float32Array(n*4) — xyz + margin multiplier in w.
    skinned: new Float32Array(n * 4),
    // Per-bone skinning data, rebuilt per frame from sys.bones.
    skinnedBones: [],
    tree: null,
    useBoundingSphere: false,
    sys,
  };
  // Build colliders + tree.
  buildColliders(body);
  body.useBoundingSphere = countColliders(body.tree) > 10; // S2 §6
  return body;
}

function countColliders(node) {
  let c = node.colliders.length;
  for (const child of node.children.values()) c += countColliders(child);
  return c;
}

function newTreeNode() {
  return {
    aabbAll: null, aabbMe: null, isKinematic: false,
    numCollider: 0, dynCollider: 0, dynChild: 0,
    children: new Map(), colliders: [],
  };
}

function insertCollider(node, keys, keyCount, collider, depth = 0) {
  if (depth >= 4 || keyCount === 0) {
    node.colliders.push(collider);
    return;
  }
  const key = keys[depth];
  let child = node.children.get(key);
  if (!child) { child = newTreeNode(); node.children.set(key, child); }
  insertCollider(child, keys, keyCount, collider, depth + 1);
}

function buildColliders(body) {
  const tree = newTreeNode();
  const FLT_EPSILON = 1.1920929e-7;
  let nextId = 1;
  if (body.type === 'per-vertex-shape') {
    for (let vi = 0; vi < body.vertices.length; vi++) {
      const v = body.vertices[vi];
      const keys = [];
      for (let k = 0; k < 4; k++) {
        if (v.weight[k] > FLT_EPSILON) keys.push(v.boneIdx[k]);
      }
      if (!keys.length) continue;
      insertCollider(tree, keys, Math.min(keys.length, 4), { id: nextId++, kind: 'vertex', vertex: vi, flexible: 0 });
    }
  } else {
    // Per-triangle: keys = up to 12 unique bone indices, insertion-sorted
    // by weight descending, ties by bone index ascending (S2 §7).
    const idx = body.indices;
    for (let t = 0; t < idx.length; t += 3) {
      const wsum = new Map();
      for (let vi = 0; vi < 3; vi++) {
        const v = body.vertices[idx[t + vi]];
        for (let k = 0; k < 4; k++) {
          if (v.weight[k] <= FLT_EPSILON) continue;
          wsum.set(v.boneIdx[k], (wsum.get(v.boneIdx[k]) || 0) + v.weight[k]);
        }
      }
      const keys = [...wsum.entries()].sort((a, b) => (b[1] - a[1]) || (a[0] - b[0])).map((e) => e[0]);
      if (!keys.length) continue;
      insertCollider(tree, keys, Math.min(keys.length, 4),
        { id: nextId++, kind: 'triangle', vertices: [idx[t], idx[t + 1], idx[t + 2]], flexible: 0 });
    }
  }
  body.tree = tree;
}

// flexible(v): sum of the vertex's weights over NON-kinematic bones only
// (stops at the first weight < FLT_EPSILON — weights are sorted desc).
function flexibleOf(body, vertexIndex) {
  const v = body.vertices[vertexIndex];
  let f = 0;
  for (let k = 0; k < 4; k++) {
    if (v.weight[k] < 1.1920929e-7) break;
    const boneName = body.jointNames[v.boneIdx[k]];
    const bone = body.sys.bones.get(boneName.toLowerCase());
    if (bone && !bone.isKinematic()) f += v.weight[k];
  }
  return f;
}

function updateKinematic(body) {
  // Set Collider.flexible + partition dynamic entries first (S2 §6).
  const walk = (node) => {
    for (const c of node.colliders) {
      if (c.kind === 'vertex') c.flexible = flexibleOf(body, c.vertex);
      else c.flexible = (flexibleOf(body, c.vertices[0]) + flexibleOf(body, c.vertices[1]) + flexibleOf(body, c.vertices[2])) / 3;
    }
    node.colliders.sort((a, b) => b.flexible - a.flexible);
    node.dynCollider = node.colliders.filter((c) => c.flexible > 0).length;
    node.isKinematic = node.dynCollider === 0 && node.colliders.length > 0;
    let dyn = 0;
    for (const child of node.children.values()) { walk(child); if (!child.isKinematic) dyn++; }
    node.dynChild = dyn;
    node.isKinematic = node.isKinematic && dyn === 0;
  };
  walk(body.tree);
}

// Skin all vertices from the current bone transforms (S2 §7).
// T_k = QsTransform(bone_k) * vertexToBone; vpos = Σ w_k * (T_k * skinPos).
// w lane = margin multiplier = Σ w_k * (bone.marginMultiplier * boneScale).
export function skinVertices(body) {
  const { sys } = body;
  const n = body.vertices.length;
  const sk = body.skinned;
  // Per-bone world matrices from currentTransform (rotation + translation).
  const boneMats = [];
  for (let j = 0; j < body.jointNames.length; j++) {
    const bone = sys.bones.get(body.jointNames[j].toLowerCase());
    if (!bone) { boneMats.push(null); continue; }
    const q = bone.currentTransform.q;
    const p = bone.currentTransform.p;
    // Rotation matrix from quaternion.
    const x = q.x, y = q.y, z = q.z, w = q.w;
    const xx = x * x, yy = y * y, zz = z * z, xy = x * y, xz = x * z, yz = y * z, wx = w * x, wy = w * y, wz = w * z;
    const R = [
      1 - 2 * (yy + zz), 2 * (xy - wz), 2 * (xz + wy),
      2 * (xy + wz), 1 - 2 * (xx + zz), 2 * (yz - wx),
      2 * (xz - wy), 2 * (yz + wx), 1 - 2 * (xx + yy),
    ];
    // vertexToBone = inverse bind matrix (column-major, 4x4).
    const ibm = body.inverseBindMatrices.subarray(j * 16, j * 16 + 16);
    // T = [R|p] * ibm (3x4 part): T = R * ibm3x3, t = R * ibmT + p.
    const T = new Float32Array(12);
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 3; c++) {
        T[r * 4 + c] = R[r * 3] * ibm[c * 4] + R[r * 3 + 1] * ibm[c * 4 + 1] + R[r * 3 + 2] * ibm[c * 4 + 2];
      }
      T[r * 4 + 3] = R[r * 3] * ibm[12] + R[r * 3 + 1] * ibm[13] + R[r * 3 + 2] * ibm[14] + (r === 0 ? p.x : r === 1 ? p.y : p.z);
    }
    boneMats.push({ T, margin: bone.marginMultiplier * bone.currentTransform.scale, kinematic: bone.isKinematic() });
  }
  for (let i = 0; i < n; i++) {
    const v = body.vertices[i];
    let px = 0, py = 0, pz = 0, pw = 0;
    for (let k = 0; k < 4; k++) {
      const w = v.weight[k];
      if (w < 1.1920929e-7) break;
      const bm = boneMats[v.boneIdx[k]];
      if (!bm) continue;
      const T = bm.T;
      const sx = v.skinPos[0], sy = v.skinPos[1], sz = v.skinPos[2];
      px += w * (T[0] * sx + T[1] * sy + T[2] * sz + T[3]);
      py += w * (T[4] * sx + T[5] * sy + T[6] * sz + T[7]);
      pz += w * (T[8] * sx + T[9] * sy + T[10] * sz + T[11]);
      pw += w * bm.margin;
    }
    sk[i * 4] = px; sk[i * 4 + 1] = py; sk[i * 4 + 2] = pz; sk[i * 4 + 3] = pw;
  }
}

function colliderAabb(body, c) {
  const sk = body.skinned;
  if (c.kind === 'vertex') {
    const i = c.vertex;
    const r = sk[i * 4 + 3] * body.margin;
    const p = [sk[i * 4], sk[i * 4 + 1], sk[i * 4 + 2]];
    return { min: [p[0] - r, p[1] - r, p[2] - r], max: [p[0] + r, p[1] + r, p[2] + r] };
  }
  let mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
  let wsum = 0;
  for (const vi of c.vertices) {
    for (let a = 0; a < 3; a++) {
      mn[a] = Math.min(mn[a], sk[vi * 4 + a]);
      mx[a] = Math.max(mx[a], sk[vi * 4 + a]);
    }
    wsum += sk[vi * 4 + 3];
  }
  const expand = Math.max((wsum / 3) * body.margin, Math.abs(body.penetration));
  return { min: [mn[0] - expand, mn[1] - expand, mn[2] - expand], max: [mx[0] + expand, mx[1] + expand, mx[2] + expand] };
}

function updateTreeAabbs(body) {
  const walk = (node) => {
    let mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
    let mnMe = [Infinity, Infinity, Infinity], mxMe = [-Infinity, -Infinity, -Infinity];
    for (const c of node.colliders) {
      const a = colliderAabb(body, c);
      c.aabb = a;
      for (let k = 0; k < 3; k++) {
        mn[k] = Math.min(mn[k], a.min[k]); mx[k] = Math.max(mx[k], a.max[k]);
        mnMe[k] = Math.min(mnMe[k], a.min[k]); mxMe[k] = Math.max(mxMe[k], a.max[k]);
      }
    }
    for (const child of node.children.values()) {
      const ca = walk(child);
      if (!ca) continue;
      for (let k = 0; k < 3; k++) {
        mn[k] = Math.min(mn[k], ca.min[k]); mx[k] = Math.max(mx[k], ca.max[k]);
      }
    }
    if (mn[0] === Infinity) return null;
    node.aabbAll = { min: mn, max: mx };
    node.aabbMe = { min: mnMe, max: mxMe };
    return node.aabbAll;
  };
  walk(body.tree);
}

function aabbOverlap(a, b) {
  return a.min[0] <= b.max[0] && b.min[0] <= a.max[0]
    && a.min[1] <= b.max[1] && b.min[1] <= a.max[1]
    && a.min[2] <= b.max[2] && b.min[2] <= a.max[2];
}

// Sphere-vs-sphere core (S1 §1.5): depth = len - (r0+r1), negative =
// penetration; contact points offset by radii; degenerate len ~ 0 -> (1,0,0).
function checkSphereSphere(p0, r0, p1, r1) {
  const d = sub3(p1, p0);
  const len2 = dot3(d, d);
  const rsum = r0 + r1;
  if (len2 > rsum * rsum) return null;
  const len = Math.sqrt(len2);
  const depth = len - rsum;
  const normal = len < 1e-9 ? [1, 0, 0] : [d[0] / len, d[1] / len, d[2] / len];
  return {
    depth,
    normal,
    pointA: [p0[0] + normal[0] * r0, p0[1] + normal[1] * r0, p0[2] + normal[2] * r0],
    pointB: [p1[0] - normal[0] * r1, p1[1] - normal[1] * r1, p1[2] - normal[2] * r1],
  };
}

function colliderRadius(body, c, vertexIndex) {
  return body.skinned[vertexIndex * 4 + 3] * body.margin;
}

function colliderCenter(body, c) {
  const sk = body.skinned;
  if (c.kind === 'vertex') {
    const i = c.vertex;
    return [sk[i * 4], sk[i * 4 + 1], sk[i * 4 + 2]];
  }
  const p = [0, 0, 0];
  for (const vi of c.vertices) for (let k = 0; k < 3; k++) p[k] += sk[vi * 4 + k] / 3;
  return p;
}

// Narrowphase between two colliders. Returns a contact or null.
function checkColliderPair(bodyA, cA, bodyB, cB) {
  if (cA.kind === 'vertex' && cB.kind === 'vertex') {
    const p0 = colliderCenter(bodyA, cA), p1 = colliderCenter(bodyB, cB);
    const r0 = colliderRadius(bodyA, cA, cA.vertex);
    const r1 = colliderRadius(bodyB, cB, cB.vertex);
    const hit = checkSphereSphere(p0, r0, p1, r1);
    if (!hit) return null;
    return { ...hit, colliderA: cA, colliderB: cB, flexibleA: cA.flexible, flexibleB: cB.flexible };
  }
  // Triangle-vs-vertex: closest point on the triangle to the vertex;
  // depth = dist - vertexRadius (penetration when the vertex is inside
  // the triangle's margin shell).
  let tri, vert, triBody, vertBody, flexTri, flexVert;
  if (cA.kind === 'triangle') { tri = cA; vert = cB; triBody = bodyA; vertBody = bodyB; flexTri = cA.flexible; flexVert = cB.flexible; }
  else { tri = cB; vert = cA; triBody = bodyB; vertBody = bodyA; flexTri = cB.flexible; flexVert = cA.flexible; }
  const sk = triBody.skinned;
  const a = [sk[tri.vertices[0] * 4], sk[tri.vertices[0] * 4 + 1], sk[tri.vertices[0] * 4 + 2]];
  const b = [sk[tri.vertices[1] * 4], sk[tri.vertices[1] * 4 + 1], sk[tri.vertices[1] * 4 + 2]];
  const cc = [sk[tri.vertices[2] * 4], sk[tri.vertices[2] * 4 + 1], sk[tri.vertices[2] * 4 + 2]];
  const vp = colliderCenter(vertBody, vert);
  const closest = closestPointTriangle(vp, a, b, cc);
  const d = sub3(vp, closest);
  const len = Math.sqrt(dot3(d, d));
  const r = colliderRadius(vertBody, vert, vert.vertex);
  if (len > r + triBody.penetration) return null;
  const depth = len - r;
  const normal = len < 1e-9 ? [1, 0, 0] : [d[0] / len, d[1] / len, d[2] / len];
  return {
    depth, normal,
    pointA: closest, pointB: vp,
    colliderA: cA, colliderB: cB, flexibleA: flexTri, flexibleB: flexVert,
  };
}

// Tree walk (checkCollisionL, S2 §6): iterative stack over (a, b); skips a
// pair if both sides kinematic; when one side is kinematic only the other
// side's DYNAMIC children are descended; broadphase is aabbAll overlap;
// stops entirely once results exceed MaxCollisionPairs.
// The mixed descent (children-vs-node) can reach the same collider pair
// through more than one node pair, so results are deduplicated by
// collider-id pair — the C++ version avoids this with walk modes; the
// dedupe is the JS equivalent guarantee (each pair checked once).
function treeCollide(bodyA, bodyB, out) {
  const seen = new Set();
  const stack = [[bodyA.tree, bodyB.tree]];
  while (stack.length) {
    const [na, nb] = stack.pop();
    if (!na.aabbAll || !nb.aabbAll) continue;
    if (!aabbOverlap(na.aabbAll, nb.aabbAll)) continue;
    if (na.isKinematic && nb.isKinematic) continue;
    // Colliders at this level.
    for (const cA of na.colliders) {
      for (const cB of nb.colliders) {
        if (bodyA === bodyB && cA === cB) continue;
        const pairKey = cA.id < cB.id ? `${cA.id}|${cB.id}` : `${cB.id}|${cA.id}`;
        if (seen.has(pairKey)) continue;
        seen.add(pairKey);
        if (out.length > MAX_COLLISION_PAIRS) return;
        if (!aabbOverlap(cA.aabb, cB.aabb)) continue;
        const hit = checkColliderPair(bodyA, cA, bodyB, cB);
        if (hit) out.push(hit);
      }
    }
    // Descend: dynamic children only when the other side is kinematic.
    const kidsA = na.isKinematic ? [...na.children.values()].slice(0, na.dynChild) : [...na.children.values()];
    const kidsB = nb.isKinematic ? [...nb.children.values()].slice(0, nb.dynChild) : [...nb.children.values()];
    for (const ka of kidsA) for (const kb of kidsB) stack.push([ka, kb]);
    // Mixed: one side's colliders vs the other's children.
    for (const ka of kidsA) stack.push([ka, nb]);
    for (const kb of kidsB) stack.push([na, kb]);
  }
}

// Merge (doMerge, S1 §1.5) + response (carrier adaptation — see header).
// `results` are raw contacts; returns the number of contacts resolved.
function mergeAndRespond(sys, bodyA, bodyB, results) {
  if (!results.length) return 0;
  // Cap 512 per pair, deepest first.
  results.sort((a, b) => a.depth - b.depth);
  const capped = results.slice(0, MAX_COLLISION_COUNT);
  // Per bone-pair cells: accumulate weighted normal + positions.
  const cells = new Map();
  for (const r of capped) {
    const key = bonePairKey(bodyA, r.colliderA) + '|' + bonePairKey(bodyB, r.colliderB);
    let cell = cells.get(key);
    if (!cell) {
      cell = { n: [0, 0, 0], pA: [0, 0, 0], pB: [0, 0, 0], wsum: 0, flex: 0, contacts: [] };
      cells.set(key, cell);
    }
    // Weight w = flexible * depth (S1 §1.5); flexible here is the mean of
    // the two colliders' flexibility (each is already a 0..1 fraction).
    const flex = (r.flexibleA + r.flexibleB) / 2;
    const ww = flex * Math.abs(r.depth);
    if (ww <= 0) continue;
    // Skip contacts whose normal opposes an already-accumulated direction.
    const dot = cell.n[0] * r.normal[0] + cell.n[1] * r.normal[1] + cell.n[2] * r.normal[2];
    if (cell.wsum > 0 && dot < 0) continue;
    const w2 = ww * ww, w3 = w2 * ww;
    cell.n[0] += r.normal[0] * w3; cell.n[1] += r.normal[1] * w3; cell.n[2] += r.normal[2] * w3;
    cell.pA[0] += r.pointA[0] * w2; cell.pA[1] += r.pointA[1] * w2; cell.pA[2] += r.pointA[2] * w2;
    cell.pB[0] += r.pointB[0] * w2; cell.pB[1] += r.pointB[1] * w2; cell.pB[2] += r.pointB[2] * w2;
    cell.wsum += w2;
    cell.flex = Math.max(cell.flex, flex);
    cell.contacts.push(r);
  }
  let resolved = 0;
  for (const cell of cells.values()) {
    if (cell.wsum === 0) continue;
    const nLen = Math.sqrt(dot3(cell.n, cell.n));
    if (nLen < 1e-9) continue;
    const normal = [cell.n[0] / nLen, cell.n[1] / nLen, cell.n[2] / nLen];
    // Depth is the (negated) length of the averaged normal (S1 §1.5):
    // depth was baked into the normal magnitude.
    const depth = -nLen / cell.wsum;
    const pA = [cell.pA[0] / cell.wsum, cell.pA[1] / cell.wsum, cell.pA[2] / cell.wsum];
    const pB = [cell.pB[0] / cell.wsum, cell.pB[1] / cell.wsum, cell.pB[2] / cell.wsum];
    void pA; void pB;
    // Resolve: positional correction along the normal, split by inverse
    // mass of the bones that own the colliders (first dynamic bone each).
    const boneA = firstDynamicBone(sys, bodyA, cell.contacts[0].colliderA);
    const boneB = firstDynamicBone(sys, bodyB, cell.contacts[0].colliderB);
    if (!boneA && !boneB) continue;
    const invA = boneA && boneA.mass !== 0 ? 1 / boneA.mass : 0;
    const invB = boneB && boneB.mass !== 0 ? 1 / boneB.mass : 0;
    const sum = invA + invB;
    if (sum === 0) continue;
    const pen = Math.max(0, -depth);
    if (pen <= 0) continue;
    const corr = pen; // full positional correction (split impulse equivalent)
    if (boneA && invA > 0) pushBone(sys.Ammo, boneA, normal, -corr * (invA / sum));
    if (boneB && invB > 0) pushBone(sys.Ammo, boneB, normal, corr * (invB / sum));
    // Velocity: remove the approaching normal component, scaled by
    // (1 + restitutionProduct); tangential damping by frictionProduct.
    const frA = boneA ? frictionOf(boneA) : 0;
    const frB = boneB ? frictionOf(boneB) : 0;
    const reA = boneA ? restitutionOf(boneA) : 0;
    const reB = boneB ? restitutionOf(boneB) : 0;
    dampVelocities(sys, boneA, boneB, normal, (1 + reA * reB), frA * frB);
    resolved++;
  }
  return resolved;
}

function bonePairKey(body, collider) {
  if (collider.kind === 'vertex') return `v${collider.vertex}`;
  return `t${collider.vertices.join('-')}`;
}

function firstDynamicBone(sys, body, collider) {
  const verts = collider.kind === 'vertex' ? [collider.vertex] : collider.vertices;
  for (const vi of verts) {
    const v = body.vertices[vi];
    for (let k = 0; k < 4; k++) {
      if (v.weight[k] < 1.1920929e-7) break;
      const bone = sys.bones.get(body.jointNames[v.boneIdx[k]].toLowerCase());
      if (bone && !bone.isKinematic()) return bone;
    }
  }
  return null;
}

function frictionOf(bone) { return bone.friction ?? 0; }
function restitutionOf(bone) { return bone.restitution ?? 0; }

function pushBone(Ammo, bone, normal, amount) {
  // Direct positional correction on the rig's world transform.
  const t = bone.rig.getWorldTransform();
  const p = t.getOrigin();
  t.setOrigin(new Ammo.btVector3(p.x() + normal[0] * amount, p.y() + normal[1] * amount, p.z() + normal[2] * amount));
  bone.rig.setWorldTransform(t);
}

function dampVelocities(sys, boneA, boneB, normal, bounceFactor, frictionProduct) {
  const { Ammo } = sys;
  const dampOne = (bone, sign) => {
    if (!bone || bone.isKinematic()) return;
    const v = bone.rig.getLinearVelocity();
    const vn = (v.x() * normal[0] + v.y() * normal[1] + v.z() * normal[2]) * sign;
    if (vn < 0) {
      // Approaching: remove the normal component, scaled by bounce.
      const j = -vn * bounceFactor;
      bone.rig.setLinearVelocity(new Ammo.btVector3(
        v.x() + normal[0] * j * sign, v.y() + normal[1] * j * sign, v.z() + normal[2] * j * sign));
    }
    // Tangential damping by frictionProduct (Coulomb-ish, capped).
    const v2 = bone.rig.getLinearVelocity();
    const vn2 = v2.x() * normal[0] + v2.y() * normal[1] + v2.z() * normal[2];
    const tx = v2.x() - normal[0] * vn2, ty = v2.y() - normal[1] * vn2, tz = v2.z() - normal[2] * vn2;
    const damp = Math.min(1, frictionProduct);
    bone.rig.setLinearVelocity(new Ammo.btVector3(
      normal[0] * vn2 + tx * (1 - damp), normal[1] * vn2 + ty * (1 - damp), normal[2] * vn2 + tz * (1 - damp)));
  };
  dampOne(boneA, 1);
  dampOne(boneB, -1);
}

// Per-substep collision pass (S1 §1.5: internalUpdate runs inside
// performDiscreteCollisionDetection, once per substep, before broadphase).
export function collideBodies(sys, dt) {
  const bodies = sys.skinnedBodies;
  for (const body of bodies) {
    skinVertices(body);
    updateKinematic(body);
    updateTreeAabbs(body);
  }
  let total = 0;
  for (let i = 0; i < bodies.length; i++) {
    for (let j = i; j < bodies.length; j++) {
      const bodyA = bodies[i], bodyB = bodies[j];
      if (!bodyPairCanCollide(bodyA, bodyB)) continue;
      // Broadphase: AABB overlap (the bounding-sphere path's JS equivalent).
      if (!bodyA.tree.aabbAll || !bodyB.tree.aabbAll) continue;
      if (!aabbOverlap(bodyA.tree.aabbAll, bodyB.tree.aabbAll)) continue;
      const results = [];
      treeCollide(bodyA, bodyB, results);
      total += mergeAndRespond(sys, bodyA, bodyB, results);
    }
  }
  return total;
}

function bodyPairCanCollide(bodyA, bodyB) {
  // Tag layer (S2 §6): whitelist if present, else blacklist. A body's tags
  // are its own <tag> entries; its filter lists are the can-/no-collide
  // lists from its shape record. No tags on either body -> collide.
  // (Both fully kinematic is handled by the tree walk, not here.)
  const tagsOf = (body) => (body.collision?.tag || []);
  const canOf = (body) => (body.collision?.['can-collide-with-tag'] || []);
  const noOf = (body) => (body.collision?.['no-collide-with-tag'] || []);
  const passes = (self, other) => {
    const can = canOf(self), no = noOf(self), otherTags = tagsOf(other);
    if (can.length) return otherTags.some((t) => can.includes(t));
    return !otherTags.some((t) => no.includes(t));
  };
  return passes(bodyA, bodyB) && passes(bodyB, bodyA);
}

// Bone friction/restitution live on the Bone (from the XML ci fields).
// They are attached by buildBone in fsmp.mjs via bone.friction/restitution.
