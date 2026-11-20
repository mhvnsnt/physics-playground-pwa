import { MeshPhysicalNodeMaterial as jt, DataTexture as wt, RGBAFormat as Ut, FloatType as yt, NearestFilter as ot, Vector3 as q, Matrix4 as Dt } from "three/webgpu";
import { deflate as Nt, inflate as Wt } from "fflate";
import { c as Xt, F as Z } from "./face-tracker-utils-BYPHYWo9.js";
import { instancedArray as vt, texture as J, uniform as tt, vec2 as lt, attribute as _t, varying as xt, vec3 as At, float as Ht, select as Yt, positionLocal as qt, nodeObject as Zt } from "three/tsl";
import { TextureLoader as Mt, Texture as Kt } from "three";
const It = 1296253264, Gt = 3;
async function $t(o) {
  if (o instanceof ArrayBuffer)
    return o;
  if (o instanceof File || o instanceof Blob)
    return o.arrayBuffer();
  if (typeof o == "string")
    return (await fetch(o)).arrayBuffer();
  throw new Error(`Unsupported audio source type: ${typeof o}`);
}
async function Qt(o, s) {
  const a = new AudioContext(), i = await $t(o), n = await a.decodeAudioData(i);
  for (const t of s) {
    if (!t.audioSprite)
      continue;
    const w = Math.floor(t.audioSprite.start * n.sampleRate), m = Math.floor(t.duration * n.sampleRate), f = a.createBuffer(
      n.numberOfChannels,
      m,
      n.sampleRate
    );
    for (let r = 0; r < n.numberOfChannels; r++) {
      const e = n.getChannelData(r).subarray(w, w + m);
      f.getChannelData(r).set(e);
    }
    const M = Jt(f), C = new Blob([M], { type: "audio/wav" }), y = URL.createObjectURL(C), u = new Audio(y);
    t.audioSprite.domElement = u, console.log("Assigned audio to clip: ", t.name, " at ", t.audioSprite.start, " for ", t.duration, " seconds");
  }
  return a.close(), {
    blob: new Blob([i], { type: "audio/wav" }),
    sprites: s.map((t) => t.audioSprite ? [t.audioSprite.start, t.duration] : void 0)
  };
}
function Jt(o) {
  const s = o.numberOfChannels, a = o.sampleRate, i = o.length * s * 2, n = new ArrayBuffer(44 + i), t = new DataView(n), w = (f, M) => [...M].forEach((C, y) => t.setUint8(f + y, C.charCodeAt(0)));
  w(0, "RIFF"), t.setUint32(4, 36 + i, !0), w(8, "WAVE"), w(12, "fmt "), t.setUint32(16, 16, !0), t.setUint16(20, 1, !0), t.setUint16(22, s, !0), t.setUint32(24, a, !0), t.setUint32(28, a * s * 2, !0), t.setUint16(32, s * 2, !0), t.setUint16(34, 16, !0), w(36, "data"), t.setUint32(40, i, !0);
  let m = 44;
  for (let f = 0; f < o.length; f++)
    for (let M = 0; M < s; M++) {
      const C = Math.max(-1, Math.min(1, o.getChannelData(M)[f]));
      t.setInt16(m, C * 32767, !0), m += 2;
    }
  return n;
}
const bt = /* @__PURE__ */ new WeakMap();
function te(o, s) {
  const a = bt.get(o) || new AudioContext();
  bt.set(o, a);
  const i = a.createGain();
  i.connect(a.destination), i.gain.value = 1;
  let n;
  return {
    stopCurrent() {
      n && (n.stop(), n = void 0);
    },
    setVolume(t) {
      i.gain.value = t;
    },
    /** 
     * @param clipIndex Index of the clip to play
     * @returns The audio buffer source node that is playing the audio.
     */
    playSprite(t) {
      this.stopCurrent();
      const w = s[t];
      if (!w.audioSprite) return;
      const m = a.createBufferSource();
      return m.buffer = o, m.connect(i), m.start(0, w.audioSprite.start, w.duration), n = m, m;
    }
  };
}
function ee(o, s, a, i, n) {
  const t = !i;
  i ?? (i = new jt()), t && (a.material = i), a.geometry.hasAttribute("landmarkIndex") || Xt(a);
  const w = [], m = [], f = [];
  let M = 0, C = 0, y = 0;
  for (let g = 0; g < s.length; g++) {
    const p = s[g];
    w.push(M, C, p.frames.length, p.fps), M += p.frames.length, C += p.frames.length * Z, y += p.frames.length, m.push(p.aspectRatio), f.push(g == 0 ? 0 : f[g - 1] + s[g - 1].frames.length);
  }
  const u = vt(new Float32Array(m), "float");
  new Float32Array(s.flatMap((g) => g.frames).reduce((g, p) => (g.push(p.frameUV.u, p.frameUV.v, p.frameUV.w, p.frameUV.h), g), [])), new Float32Array(s.flatMap((g) => g.frames.flatMap((p) => [p.cropUV.u, p.cropUV.v, p.cropUV.w, p.cropUV.h])));
  const r = s.flatMap((g) => g.frames), e = new Float32Array(
    r.reduce((g, p) => (g.push(p.frameUV.u, p.frameUV.v, p.frameUV.w, p.frameUV.h), g), []).concat(
      r.reduce((g, p) => (g.push(p.cropUV.u, p.cropUV.v, p.cropUV.w, p.cropUV.h), g), [])
    )
  ), l = 0.25, d = 0.75, c = new wt(
    e,
    y,
    2,
    Ut,
    yt
  );
  c.flipY = !1, c.magFilter = ot, c.minFilter = ot, c.needsUpdate = !0;
  const v = new Float32Array(s.flatMap((g) => g.landmarks.flatMap((p) => p.flatMap((L) => [L.x, L.y, L.z, 0])))), h = Z, U = y, x = new wt(
    v,
    h,
    U,
    Ut,
    yt
  );
  x.flipY = !1, x.magFilter = ot, x.minFilter = ot, x.needsUpdate = !0;
  const I = J(o), b = tt(0), A = tt(0), B = tt(!0), j = u.element(b), K = vt(new Float32Array(f), "float"), G = A, D = K.element(b).add(G), W = J(c, lt(D.add(0.5).div(y), l)), X = _t("landmarkIndex", "float").toInt(), $ = xt(X), R = (g) => {
    const p = Zt(g).toFloat(), L = D.toFloat().add(0.5), ct = p.div(h).add(0.5 / h), z = L.div(U).add(0.5 / U), T = J(x, lt(ct, z));
    return At(
      T.x,
      T.y,
      T.z
    );
  }, F = R($), k = J(c, lt(D.add(0.5).div(y), d)), P = F.xy.sub(k.xy).div(k.zw), E = xt(W.xy.add(P.mul(W.zw))), O = J(I, E);
  i.colorNode = O;
  const kt = R(234).xy, ut = R(93).xy, Lt = R(454).xy, mt = R(323).xy, ht = kt.sub(ut).div(2).add(ut), Bt = Lt.sub(mt).div(2).add(mt).sub(ht).div(2).add(ht), V = a.geometry.attributes.position, et = 116, nt = 346, Ft = new q().subVectors(
    new q(V.getX(et), V.getY(et), V.getZ(et)),
    new q(V.getX(nt), V.getY(nt), V.getZ(nt))
  ).lengthSq(), at = 209, rt = 429, Tt = tt(new q().addVectors(
    new q(V.getX(at), V.getY(at), V.getZ(at)),
    new q(V.getX(rt), V.getY(rt), V.getZ(rt))
  ).multiplyScalar(0.5)), St = tt(Ft), zt = R(nt).sub(R(et)).lengthSq(), Pt = St.div(zt).sqrt(), Et = F.sub(Bt).xzy.mul(At(1, -1, Ht(1).div(j))).mul(Pt).add(Tt);
  i.positionNode = Yt(X.toUint().lessThanEqual(Z), Et, qt);
  let Q = 0, N = 0, _, H, st = s[0].frames, it = !1, Y = n ? te(n, s) : void 0, pt;
  const S = {
    muted: !1,
    clips: s,
    atlasTexture: o,
    material: i,
    getLastKnownFaceTransform: () => pt,
    goto(g, p = !0, L, ct = !0) {
      var gt;
      let z = -1;
      if (typeof g == "number")
        z = g;
      else if (z = s.findIndex((Ot) => Ot.name === g), z === -1)
        throw new Error(`Clip ${g.toString()} not found`);
      B.value = p, A.value = 0, b.value = z;
      const T = s[z];
      _ = T, st = T.frames, Q = T.duration, N = 0, H = L, it = !0, Y && (Y.stopCurrent(), ct && !S.muted && T.audioSprite && (Y.playSprite(z), (gt = S.playClipAudioHook) == null || gt.call(S, z, T.audioSprite.start, T.duration)));
    },
    update(g) {
      var p;
      if (it) {
        if (N += g, A.value = ne(st, N, A.value), pt = st[A.value].transformMatrix, B.value)
          N >= Q && (N -= Q, A.value = 0, S.muted || (Y == null || Y.playSprite(b.value), _ != null && _.audioSprite && ((p = S.playClipAudioHook) == null || p.call(S, b.value, _.audioSprite.start, _.duration))), H == null || H(N));
        else if (N >= Q) {
          const L = H;
          H = void 0, L == null || L(Q);
        }
      }
    },
    dispose() {
      o.dispose(), i.dispose();
    },
    gotoAndLoop(g, p) {
      this.goto(g, !0, p);
    },
    gotoAndPlay(g, p) {
      this.goto(g, !1, p);
    },
    gotoAndStop(g, p = 0) {
      this.goto(g, !1, void 0, !1), A.value = p, it = !1;
    }
  };
  return S;
}
function ne(o, s, a) {
  for (; a < o.length - 1 && o[a + 1].startTime <= s; )
    a++;
  return a;
}
async function oe(o, s = !0) {
  const a = await Rt(o, s);
  return new Promise((i, n) => {
    Nt(new Uint8Array(a), { level: 9 }, (t, w) => {
      if (t) return n(t);
      const m = new Blob([w], { type: "application/octet-stream" });
      i(m);
    });
  });
}
async function Rt(o, s = !0) {
  const a = new TextEncoder(), i = o.clips.length, n = o.clips.map((l) => a.encode(l.name)), t = 9, w = n.reduce((l, d, c) => {
    const v = o.clips[c].frames.length, h = 1 + d.byteLength, U = 2, x = 1, I = 1, b = 1, A = 16;
    let B = Z * 6;
    return l + h + U + x + I + b + (A + B) * v;
  }, 0), m = o.clips.reduce((l, d) => l + 2 + 2, 0), f = o.clips.reduce((l, d) => l + d.frames.length * 2, 0), M = o.clips.reduce((l, d) => l + d.frames.length * 64, 0), y = t + w + m + f + 3 & -4, u = new ArrayBuffer(y + M), r = new DataView(u);
  let e = 0;
  r.setUint32(e, It), e += 4, r.setUint8(e, Gt), e += 1, r.setUint8(e, o.clips.length), e += 1, r.setUint16(e, o.atlasSize), e += 2, r.setUint8(e, o.padding), e += 1;
  for (let l = 0; l < i; l++) {
    r.setUint8(e, n[l].byteLength), e += 1, new Uint8Array(u, e, n[l].byteLength).set(n[l]), e += n[l].byteLength, r.setUint16(e, o.clips[l].frames.length), e += 2, r.setUint8(e, o.clips[l].fps), e += 1, r.setUint8(e, Math.round(o.clips[l].scale * 100)), e += 1, r.setUint8(e, Math.round(o.clips[l].aspectRatio * 100)), e += 1;
    const d = o.clips[l];
    for (let c = 0; c < d.frames.length; c++) {
      const v = d.frames[c].cropUV, h = d.frames[c].frameUV, U = 1e4;
      r.setUint16(e, Math.round(h.u * U)), e += 2, r.setUint16(e, Math.round(h.v * U)), e += 2, r.setUint16(e, Math.round(h.w * U)), e += 2, r.setUint16(e, Math.round(h.h * U)), e += 2, r.setUint16(e, Math.round(v.u * U)), e += 2, r.setUint16(e, Math.round(v.v * U)), e += 2, r.setUint16(e, Math.round(v.w * U)), e += 2, r.setUint16(e, Math.round(v.h * U)), e += 2;
      const x = d.landmarks[c], I = c > 0 ? d.landmarks[c - 1] : null;
      x.reduce((b, A) => Math.max(b, Math.abs(A.z)), 0);
      for (let b = 0; b < Z; b++) {
        const A = Math.round(x[b].x * 1e3), B = Math.round(x[b].y * 1e3), j = Math.round(x[b].z * 1e3);
        if (s)
          if (I === null)
            r.setUint16(e, A), e += 2, r.setUint16(e, B), e += 2, r.setInt16(e, j), e += 2;
          else {
            const K = Math.round(I[b].x * 1e3), G = Math.round(I[b].y * 1e3), D = Math.round(I[b].z * 1e3), W = A - K, X = B - G, $ = j - D;
            r.setInt16(e, W), e += 2, r.setInt16(e, X), e += 2, r.setInt16(e, $), e += 2;
          }
        else
          r.setUint16(e, A), e += 2, r.setUint16(e, B), e += 2, r.setInt16(e, j), e += 2;
      }
    }
  }
  for (let l = 0; l < i; l++) {
    const d = o.clips[l];
    r.setUint16(e, Math.round(d.duration * 1e3)), e += 2, d.audioSprite ? r.setUint16(e, Math.round(d.audioSprite.start * 1e3)) : r.setUint16(e, 1), e += 2;
  }
  for (let l = 0; l < i; l++) {
    const d = o.clips[l];
    let c = 0;
    for (const v of d.frames) {
      const h = Math.floor((v.startTime - c) * 1e3);
      r.setUint16(e, h), e += 2, c = v.startTime;
    }
  }
  e = e + 3 & -4;
  for (let l = 0; l < i; l++) {
    const d = o.clips[l];
    for (const c of d.frames)
      c.transformMatrix ? c.transformMatrix.toArray(new Float32Array(u, e, 16)) : new Float32Array(u, e, 16).fill(0), e += 64;
  }
  return u;
}
async function pe(o) {
  if (typeof o == "string") {
    const a = await (await fetch(o)).arrayBuffer();
    return ft(a);
  } else
    return new Promise((s, a) => {
      const i = new FileReader();
      i.onload = (n) => {
        const t = n.target.result;
        s(ft(t));
      }, i.onerror = (n) => {
        a(n);
      }, i.readAsArrayBuffer(o);
    });
}
async function ft(o, s = !0) {
  let a = !1;
  const i = s ? await new Promise((u, r) => {
    Wt(new Uint8Array(o), (e, l) => {
      e ? r(e) : u(l);
    });
  }) : new Uint8Array(o), n = new DataView(i.buffer);
  let t = 0;
  const w = n.getUint32(t);
  if (t += 4, w !== It) throw new Error("Invalid file: not a MCAP file");
  const m = n.getUint8(t);
  t += 1;
  const f = n.getUint8(t);
  t += 1;
  const M = n.getUint16(t);
  t += 2;
  const C = n.getUint8(t);
  t += 1;
  const y = [];
  for (let u = 0; u < f; u++) {
    const r = n.getUint8(t);
    t += 1;
    const e = new Uint8Array(i.buffer, t, r), l = new TextDecoder().decode(e);
    t += r;
    const d = m >= 3 ? n.getUint16(t) : n.getUint8(t);
    t += m >= 3 ? 2 : 1;
    const c = n.getUint8(t);
    t += 1;
    const v = n.getUint8(t) / 100;
    t += 1;
    const h = n.getUint8(t) / 100;
    t += 1;
    const U = [], x = [], I = [];
    for (let b = 0; b < d; b++) {
      const A = m < 3 ? 1e3 : 1e4, B = n.getUint16(t) / A;
      t += 2;
      const j = n.getUint16(t) / A;
      t += 2;
      const K = n.getUint16(t) / A;
      t += 2;
      const G = n.getUint16(t) / A;
      t += 2, U.push({ u: B, v: j, w: K, h: G });
      const D = n.getUint16(t) / A;
      t += 2;
      const W = n.getUint16(t) / A;
      t += 2;
      const X = n.getUint16(t) / A;
      t += 2;
      const $ = n.getUint16(t) / A;
      t += 2, I.push({ u: D, v: W, w: X, h: $ });
      const R = [], F = b > 0 ? x[b - 1] : null;
      for (let k = 0; k < Z; k++)
        if (F === null) {
          const P = n.getUint16(t) / 1e3;
          t += 2;
          const E = n.getUint16(t) / 1e3;
          t += 2;
          const O = n.getInt16(t) / 1e3;
          t += 2, R.push({ x: P, y: E, z: O });
        } else {
          let P, E, O;
          m < 3 ? (P = n.getInt8(t) / 1e3, t += 1, E = n.getInt8(t) / 1e3, t += 1, O = n.getInt8(t) / 1e3, t += 1, R.push({
            x: F[k].x + P,
            y: F[k].y + E,
            z: F[k].z + O
          })) : (P = n.getInt16(t) / 1e3, t += 2, E = n.getInt16(t) / 1e3, t += 2, O = n.getInt16(t) / 1e3, t += 2, R.push({
            x: F[k].x + P,
            y: F[k].y + E,
            z: F[k].z + O
          }));
        }
      x.push(R);
    }
    y.push({
      name: l,
      fps: c,
      scale: v,
      aspectRatio: h,
      frames: I.map((b, A) => ({
        cropUV: b,
        frameUV: U[A],
        startTime: A / c
        //<-- default for versions sub 2...
      })),
      landmarks: x,
      duration: d / c
      // default for versions sub 2...
    });
  }
  if (m >= 2) {
    for (let u = 0; u < y.length; u++) {
      let r = n.getUint16(t);
      t += 2, y[u].duration = r / 1e3;
      let e = n.getUint16(t);
      t += 2, e === 1 ? console.log("Clip " + u + " has no audio") : (e /= 1e3, y[u].audioSprite = { start: e }, a = !0, console.log("MCAP AUDIO CLIP;", e, "Duration: ", r / 1e3));
    }
    for (let u = 0; u < y.length; u++) {
      const r = y[u];
      let e = 0;
      for (let l = 0; l < r.frames.length; l++) {
        const d = m < 3 ? n.getUint8(t) : n.getUint16(t);
        t += m < 3 ? 1 : 2;
        const c = e + d / 1e3;
        r.frames[l].startTime = c, e = c;
      }
    }
    if (m >= 3) {
      t = t + 3 & -4;
      for (let u = 0; u < y.length; u++) {
        const r = y[u];
        for (let e = 0; e < r.frames.length; e++) {
          const l = new Float32Array(n.buffer, t, 16);
          t += 64, r.frames[e].transformMatrix = new Dt().fromArray(l);
        }
      }
    }
  }
  return {
    clips: y,
    version: m,
    atlasSize: M,
    atlasPadding: C,
    async unpackClips(u, r) {
      let e, l = !0, d, c;
      if (u instanceof HTMLCanvasElement)
        l = !1, e = u, c = e.getContext("2d");
      else {
        let h = new Image();
        if (typeof u == "string")
          h.src = u;
        else if (u instanceof File || u instanceof Blob) {
          const U = URL.createObjectURL(u);
          h.src = U, await new Promise((x, I) => {
            h.onload = () => {
              URL.revokeObjectURL(U), x();
            }, h.onerror = I;
          });
        } else u instanceof HTMLImageElement && (h = u);
        (!h.complete || !h.naturalWidth) && await new Promise((U, x) => {
          h.onload = () => U(), h.onerror = x;
        }), e = document.createElement("canvas"), e.width = h.width, e.height = h.height, c = e.getContext("2d"), c.drawImage(h, 0, 0);
      }
      const v = y.map((h) => ({
        ...h,
        frames: h.frames.map((U) => {
          const x = document.createElement("canvas");
          return x.width = U.frameUV.w * e.width, x.height = U.frameUV.h * e.height, x.getContext("2d").drawImage(
            e,
            U.frameUV.u * e.width,
            U.frameUV.v * e.height,
            U.frameUV.w * e.width,
            U.frameUV.h * e.height,
            0,
            0,
            x.width,
            x.height
          ), {
            canvas: x,
            cropUV: U.cropUV,
            startTime: U.startTime,
            transformMatrix: U.transformMatrix
          };
        })
      }));
      return l && e.remove(), a && (r ? d = await Qt(r, v) : console.warn("This mcap file uses an audio atlas, but no audio atlas file was provided.")), {
        clips: v,
        audioAtlas: d
      };
    },
    createMaterialHandlerOnMesh(u, r, e, l) {
      return ee(r, y, u, e, l);
    }
  };
}
async function ge(o) {
  const s = await Rt(o);
  return ft(s, !1);
}
function ae(o) {
  const s = re(o), a = [], i = [];
  let n = 0;
  const t = [...o].sort((f, M) => M.height - f.height);
  for (const f of t) {
    let M = !1;
    for (const C of a)
      if (f.width <= s - C.currentX && f.height <= C.height) {
        i.push({
          ...f,
          x: C.currentX,
          y: C.y
        }), C.currentX += f.width, M = !0;
        break;
      }
    if (!M) {
      const C = {
        y: n,
        height: f.height,
        currentX: f.width
      };
      a.push(C), i.push({
        ...f,
        x: 0,
        y: n
      }), n += f.height;
    }
  }
  const w = a.length > 0 ? Math.max(...a.map((f) => f.currentX)) : 0, m = n;
  return {
    packed: i,
    width: Math.max(w, s),
    height: m
  };
}
function re(o) {
  if (o.length === 0) return 1;
  const s = o.reduce((n, t) => n + t.width * t.height, 0);
  let a = Math.ceil(Math.sqrt(s));
  const i = Math.max(...o.map((n) => n.width));
  return a = Math.max(a, i), a = Vt(a), a;
}
function Vt(o) {
  return Math.pow(2, Math.ceil(Math.log2(o)));
}
const se = 20;
function we(o, s, a = 0) {
  const i = o.flatMap((d) => d.frames.map((c) => c.canvas)), n = Array.from(i.entries()).map(([d, c]) => ({
    id: d,
    // index of the frame after all the frames from all the clips have been flattened
    width: c.width + a * 2,
    height: c.height + a * 2
  })), t = ae(n), w = t.height, m = t.width, f = Math.min(1, s / m, s / w), M = Math.floor(m * f), C = Vt(Math.floor(w * f) + se), y = document.createElement("canvas");
  y.width = M, y.height = C;
  const u = y.getContext("2d");
  u.fillStyle = "#000000", u.fillRect(0, 0, y.width, y.height);
  const r = [];
  for (const d of t.packed) {
    const c = i[d.id], v = d.x + a, h = d.y + a, U = c.width, x = c.height;
    u.drawImage(c, v * f, h * f, U * f, x * f), r[d.id] = {
      u: v * f / M,
      v: h * f / C,
      w: U * f / M,
      h: x * f / C
    };
  }
  const e = [];
  let l = 0;
  for (const d of o) {
    const c = {
      ...d,
      frames: []
    };
    for (const v of d.frames)
      c.frames.push({
        frameUV: r[l++],
        cropUV: v.cropUV,
        startTime: v.startTime,
        transformMatrix: v.transformMatrix
      });
    e.push(c);
  }
  return u.font = `${Math.max(6, Math.floor(12))}px monospace`, u.fillStyle = "#ff0000", u.fillText("Created with MeshCap : https://bandinopla.github.io/three-mediapipe-rig/?editor=meshcap", 0, C - 4), {
    canvas: y,
    clips: e,
    padding: a,
    atlasSize: s,
    async save(d) {
      const c = await oe(this);
      if (d) {
        const v = URL.createObjectURL(c), h = document.createElement("a");
        h.href = v, h.download = "atlas.mcap", h.click(), URL.revokeObjectURL(v), h.remove();
      }
      return c;
    },
    async saveImageAtlas(d, c) {
      const v = document.createElement("a");
      v.download = c ? "atlas.jpg" : "atlas.png";
      let h = this.canvas;
      if (d)
        return await ie(h, d, c);
      v.href = h.toDataURL(c ? "image/jpeg" : "image/png", c ? 0.8 : 1), v.click();
    }
  };
}
function dt(o, s) {
  const a = new Uint8Array(o);
  let i = 0;
  for (let n = 0; n < s.length; n++)
    i = i + s.charCodeAt(n) & 255;
  for (let n = 0; n < a.length; n++)
    a[n] ^= i;
  return a;
}
async function ie(o, s, a) {
  const n = await (await new Promise((M) => o.toBlob(M, a ? "image/jpeg" : "image/png", a ? 0.8 : 1))).arrayBuffer(), t = dt(n, s), w = new Blob([t], { type: "application/octet-stream" }), m = URL.createObjectURL(w), f = document.createElement("a");
  f.href = m, f.download = "atlas.mcatlas", f.click(), URL.revokeObjectURL(m);
}
async function Ue(o, s) {
  if (typeof o == "string")
    if (o.endsWith(".mcatlas")) {
      const i = await (await fetch(o)).arrayBuffer();
      return await Ct(i, s);
    } else
      return new Mt().loadAsync(o);
  else {
    if (o.name.endsWith(".mcatlas"))
      return new Promise((i, n) => {
        const t = new FileReader();
        t.onload = (w) => {
          const m = w.target.result;
          i(Ct(m, s));
        }, t.onerror = (w) => {
          n(w);
        }, t.readAsArrayBuffer(o);
      });
    const a = URL.createObjectURL(o);
    return await new Promise((i, n) => {
      new Mt().load(a, i, void 0, n);
    });
  }
}
async function Ct(o, s) {
  if (!s)
    throw new Error("No passphrase provided");
  const a = dt(o, s), i = new Blob([a], { type: "image/png" }), n = URL.createObjectURL(i), t = document.createElement("img");
  await new Promise((m, f) => {
    t.onload = () => m(), t.onerror = f, t.src = n;
  });
  const w = new Kt(t);
  return w.needsUpdate = !0, w;
}
async function ye(o, s) {
  const a = document.createElement("canvas");
  a.width = o.width, a.height = o.height, a.getContext("2d").drawImage(o, 0, 0);
  const n = await new Promise((w, m) => {
    a.toBlob((f) => {
      if (!f) {
        m(new Error("Failed to create blob"));
        return;
      }
      w(f.arrayBuffer());
    }, "image/jpeg", 0.75);
  }), t = dt(n, s);
  return new Blob([t], { type: "application/octet-stream" });
}
export {
  Jt as audioBufferToWav,
  we as buildMeshCapAtlas,
  te as createAudioAtlasPlayer,
  ee as createMeshCapMaterial,
  Qt as extractAudioSprites,
  pe as loadMeshCapFile,
  Ue as loadMeshcapAtlas,
  ye as obfuscateImage,
  ge as readAsMCapFile
};
