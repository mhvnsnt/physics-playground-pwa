/* Physics Playground — XPBD core (framework-free, three.js-agnostic).
 * Port of the constraint set from Physics-sandbox-playground
 * (src/physics/deformable: XPBDSolver, Distance/Bend/Volume/ShapeMatching)
 * to plain JS so labs and Western-heart can share it. Works on flat
 * Float32Array positions; UMD export (window.XPBD / module.exports). */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.XPBD = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

function Body(positions, invMass) {
  var n = positions.length / 3;
  this.n = n;
  this.x = new Float32Array(positions);
  this.p = new Float32Array(positions);   // predicted
  this.v = new Float32Array(n * 3);
  this.rest = new Float32Array(positions);
  this.w = invMass ? new Float32Array(invMass) : new Float32Array(n).fill(1);
  this.constraints = [];
}
Body.prototype.pin = function (i) { this.w[i] = 0; return this; };

function d3(a, i, j) {
  var dx = a[i*3]-a[j*3], dy = a[i*3+1]-a[j*3+1], dz = a[i*3+2]-a[j*3+2];
  return Math.sqrt(dx*dx+dy*dy+dz*dz);
}

/* Distance: |pi-pj| = rest. compliance in m/N (0 = rigid). */
function Distance(i, j, rest, compliance) { this.i=i; this.j=j; this.rest=rest; this.c=compliance||0; }
Distance.prototype.solve = function (b, dt) {
  var p=b.p, i=this.i, j=this.j, wi=b.w[i], wj=b.w[j], W=wi+wj;
  if (!W) return;
  var len = d3(p,i,j); if (len < 1e-9) return;
  var C = len - this.rest, alpha = this.c/(dt*dt);
  var s = -C/(W+alpha)/len;
  for (var k=0;k<3;k++){ var g=p[i*3+k]-p[j*3+k]; p[i*3+k]+=wi*s*g; p[j*3+k]-=wj*s*g; }
};

/* Tet volume preservation (6V = rest). */
function Volume(a, b2, c, d, rest6, compliance) { this.ids=[a,b2,c,d]; this.rest=rest6; this.c=compliance||0; }
function sub(p,i,j,o){o[0]=p[i*3]-p[j*3];o[1]=p[i*3+1]-p[j*3+1];o[2]=p[i*3+2]-p[j*3+2];return o;}
function cross(a,b,o){o[0]=a[1]*b[2]-a[2]*b[1];o[1]=a[2]*b[0]-a[0]*b[2];o[2]=a[0]*b[1]-a[1]*b[0];return o;}
var _e1=[0,0,0],_e2=[0,0,0],_e3=[0,0,0],_g=[[0,0,0],[0,0,0],[0,0,0],[0,0,0]];
function vol6(p,ids){ sub(p,ids[1],ids[0],_e1);sub(p,ids[2],ids[0],_e2);sub(p,ids[3],ids[0],_e3);
  cross(_e1,_e2,_g[0]); return _g[0][0]*_e3[0]+_g[0][1]*_e3[1]+_g[0][2]*_e3[2]; }
Volume.prototype.solve = function (b, dt) {
  var p=b.p, id=this.ids, F=[[1,3,2],[0,2,3],[0,3,1],[0,1,2]], sumW=0, k, q;
  for (q=0;q<4;q++){ var f=F[q]; sub(p,id[f[1]],id[f[0]],_e1); sub(p,id[f[2]],id[f[0]],_e2); cross(_e1,_e2,_g[q]);
    sumW += b.w[id[q]]*(_g[q][0]*_g[q][0]+_g[q][1]*_g[q][1]+_g[q][2]*_g[q][2]); }
  if (sumW < 1e-12) return;
  var C = vol6(p,id) - this.rest, s = -C/(sumW + this.c/(dt*dt));
  for (q=0;q<4;q++) for (k=0;k<3;k++) p[id[q]*3+k] += s*b.w[id[q]]*_g[q][k];
};
Volume.rest6 = function (pos, a, b2, c, d) { return vol6(pos,[a,b2,c,d]); };

/* Shape matching (translation-only goal, stiffness 0..1): cheap jiggle restore. */
function ShapeMatch(ids, stiffness) { this.ids=ids; this.k=stiffness==null?0.2:stiffness; }
ShapeMatch.prototype.solve = function (b) {
  var ids=this.ids, p=b.p, r=b.rest, cx=[0,0,0], cr=[0,0,0], n=ids.length, i, k;
  for (i=0;i<n;i++) for (k=0;k<3;k++){ cx[k]+=p[ids[i]*3+k]/n; cr[k]+=r[ids[i]*3+k]/n; }
  for (i=0;i<n;i++){ var id=ids[i]; if(!b.w[id]) continue;
    for (k=0;k<3;k++){ var goal=r[id*3+k]-cr[k]+cx[k]; p[id*3+k]+=(goal-p[id*3+k])*this.k; } }
};

function Solver(opts) {
  opts = opts || {};
  this.bodies = []; this.gravity = opts.gravity || [0,-9.8,0];
  this.substeps = opts.substeps || 8; this.damping = opts.damping == null ? 0.01 : opts.damping;
  this.ground = opts.ground == null ? null : opts.ground;
}
Solver.prototype.add = function (b) { this.bodies.push(b); return b; };
Solver.prototype.step = function (dt) {
  var h = dt/this.substeps, g=this.gravity, s, bi, i, k;
  for (s=0;s<this.substeps;s++) for (bi=0;bi<this.bodies.length;bi++) {
    var b=this.bodies[bi], n=b.n;
    for (i=0;i<n;i++){ if(!b.w[i]){ for(k=0;k<3;k++) b.p[i*3+k]=b.x[i*3+k]; continue; }
      for (k=0;k<3;k++){ b.v[i*3+k]=(b.v[i*3+k]+g[k]*h)*(1-this.damping); b.p[i*3+k]=b.x[i*3+k]+b.v[i*3+k]*h; } }
    for (i=0;i<b.constraints.length;i++) b.constraints[i].solve(b,h);
    if (this.ground !== null) for (i=0;i<n;i++) if (b.p[i*3+1]<this.ground) b.p[i*3+1]=this.ground;
    for (i=0;i<n*3;i++){ b.v[i]=(b.p[i]-b.x[i])/h; b.x[i]=b.p[i]; }
  }
};

/* Helpers: build edges/tets from index lists. */
function addEdges(body, edges, compliance) {
  for (var e=0;e<edges.length;e+=2) body.constraints.push(new Distance(edges[e],edges[e+1],d3(body.rest,edges[e],edges[e+1]),compliance));
}
function addTets(body, tets, compliance) {
  for (var t=0;t<tets.length;t+=4) body.constraints.push(new Volume(tets[t],tets[t+1],tets[t+2],tets[t+3],Volume.rest6(body.rest,tets[t],tets[t+1],tets[t+2],tets[t+3]),compliance));
}
return { Body: Body, Solver: Solver, Distance: Distance, Volume: Volume, ShapeMatch: ShapeMatch, addEdges: addEdges, addTets: addTets };
}));
