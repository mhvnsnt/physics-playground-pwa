var Ae = Object.defineProperty;
var Me = (c, s, e) => s in c ? Ae(c, s, { enumerable: !0, configurable: !0, writable: !0, value: e }) : c[s] = e;
var R = (c, s, e) => Me(c, typeof s != "symbol" ? s + "" : s, e);
import { PoseLandmarker as ke, HandLandmarker as G, FaceLandmarker as q, FilesetResolver as Se, DrawingUtils as Ve } from "@mediapipe/tasks-vision";
import * as p from "three/webgpu";
import { Vector3 as x, Quaternion as xe, Matrix4 as Ne, VideoTexture as Z, SRGBColorSpace as J, MeshPhysicalNodeMaterial as Oe } from "three/webgpu";
import * as D from "three";
import { Bone as Te } from "three";
import { uniform as U, attribute as _e, instancedArray as Ce, varying as De, vec3 as Ue, float as ze, select as Be, positionLocal as Ie, texture as He, vec2 as Ge } from "three/tsl";
import { c as qe, F as ee } from "./face-tracker-utils-BYPHYWo9.js";
import { GLTFExporter as je } from "three/examples/jsm/Addons.js";
const B = new x(), te = new x(), Ke = new x(1, 0, 0), $e = new x(-1, 0, 0), Xe = new x(0, 1, 0), Qe = new x(0, -1, 0), oe = new x(0, 0, 1);
new x(0, 0, -1);
const se = new x(), Ye = new x(), Ze = new x(), ne = new xe(), I = new xe();
function N(c, s, e, t = "+x") {
  c.lookAt(s);
  const o = t == "+x" ? Ke : t == "-x" ? $e : t == "+y" ? Xe : Qe;
  c.getWorldPosition(te), c.getWorldQuaternion(I), B.subVectors(e, te).normalize(), se.copy(o).applyQuaternion(I);
  const n = se, a = Ye.copy(oe).applyQuaternion(I), r = B.clone().addScaledVector(a, -B.dot(a)).normalize(), i = Ze.crossVectors(n, r), l = Math.atan2(i.dot(a), n.dot(r));
  ne.setFromAxisAngle(oe, l), c.quaternion.multiply(ne);
}
const z = new p.Vector3(), _ = new p.Vector3(), H = new p.Vector3();
new p.Vector3();
class j {
  constructor(s, e) {
    R(this, "objectGhost");
    R(this, "root");
    /**
     * per landmark index, it points to it's object3D equivalent.
     */
    R(this, "marks", {});
    this.points = s, this.debugConnections = e, this.root = new p.Object3D(), this.objectGhost = /* @__PURE__ */ new Map();
    for (let t in this.points)
      this.marks[t] = new Je(), this.root.add(this.marks[t]);
  }
  updateLandmarks(s, e, t) {
    for (let o in this.points) {
      const n = this.points[o], a = this.marks[o];
      a && (n instanceof Array ? (z.copy(s[n[0]]), a.position.copy(s[n[1]]).sub(z).divideScalar(2).add(s[n[0]]), n.length == 4 && (z.subVectors(
        s[n[3]],
        s[n[2]]
      ).divideScalar(2).add(s[n[2]]).sub(a.position).divideScalar(2), a.position.add(z))) : a.position.copy(s[n]));
    }
    t && e && t.drawConnectors(
      e,
      this.debugConnections,
      {
        lineWidth: 1
      }
    );
  }
  getGhost(s) {
    var e;
    if (!this.objectGhost.has(s)) {
      const t = new et();
      t.position.copy(s.position), t.quaternion.copy(s.quaternion), (e = s.parent) == null || e.add(t), this.objectGhost.set(s, t);
    }
    return this.objectGhost.get(s);
  }
  predict(s, e) {
    throw new Error("Method 'predict' must be implemented.");
  }
  sync(s, e) {
    throw new Error("Method 'sync' must be implemented.");
  }
  test(s) {
    this.marks[s].position.set(1, 2, 3);
  }
  syncObjects(s, e, t) {
    for (const [o, n, a, r] of s) {
      this.marks[a].getWorldPosition(H), this.marks[n].getWorldPosition(_);
      const i = H.sub(_);
      o.getWorldPosition(_), _.add(i);
      const l = _, m = o.getWorldPosition(H).sub(t), h = this.getGhost(o);
      N(h, l, m, r), h.rotateX(Math.PI / 2), o.position.lerp(h.position, e * 4), o.quaternion.slerp(h.quaternion, e * 4);
    }
  }
  getBone(s, e) {
    return s.getObjectByName(e.replace(/[\.\:]/g, ""));
  }
}
class Je extends p.Mesh {
  constructor() {
    super(new p.SphereGeometry(0.01, 3, 3), new p.MeshStandardMaterial({ color: 16711680, wireframe: !0 }));
    R(this, "_worldPosition", new p.Vector3());
    this.add(new p.AxesHelper(1e-3));
  }
  get worldPosition() {
    return this.getWorldPosition(this._worldPosition), this._worldPosition;
  }
}
class et extends p.Object3D {
  lerp(s, e, t = 8) {
    s.position.lerp(this.position, e * t), s.quaternion.slerp(this.quaternion, e * t);
  }
}
function S(c, s, e) {
  return e.worldToLocal(s.getWorldPosition(c)), c;
}
function tt(c) {
  return c.replace(/[\.\:]/g, "");
}
function F(c, s) {
  let e;
  return s = tt(s), c.traverse((t) => {
    t.name.indexOf(s) === 0 && t instanceof Te && (e = t);
  }), e || console.log("Bone not found: ", s, c.name), e;
}
async function ot(c, s) {
  const e = await ke.createFromOptions(c, {
    baseOptions: {
      modelAssetPath: (s == null ? void 0 : s.modelPath) ?? "pose_landmarker_lite.task",
      //modelAssetPath: `https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task`,
      //modelAssetPath: "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task",
      delegate: "GPU"
    },
    runningMode: "VIDEO",
    numPoses: 1
  });
  return new dt(e, s);
}
const st = {
  hips: [24, 23],
  neck: [12, 11],
  leftLeg: 23,
  leftKnee: 25,
  leftFoot: 27,
  leftToes: 31,
  leftArm: 11,
  leftElbow: 13,
  leftWrist: 15,
  rightLeg: 24,
  rightKnee: 26,
  rightFoot: 28,
  rightToes: 32,
  rightArm: 12,
  rightElbow: 14,
  rightWrist: 16,
  head: [8, 7],
  forehead: [5, 2],
  mouth: [10, 9],
  torso: [24, 23, 12, 11],
  leftEar: 7,
  rightEar: 8,
  nose: 0
}, nt = new p.Vector3(), ie = new p.Vector3(), it = new p.Vector3(), rt = new p.Vector3(), at = new p.Vector3(), re = new p.Vector3(), ae = new p.Vector3();
class dt extends j {
  constructor(e, t) {
    super(st, ke.POSE_CONNECTIONS);
    R(this, "_leftWristNormalizedPosition");
    R(this, "_rightWristNormalizedPosition");
    R(this, "ignoreLegs", !1);
    this.poseLandmarker = e, this.config = t, this.root.scale.y *= -2, this.root.scale.z *= -2, this.root.scale.x *= 2, this.ignoreLegs = (t == null ? void 0 : t.ignoreLegs) ?? !1;
  }
  /**
   * Position of the left wrist in normalized coordinates (0..1)
   */
  get leftWristNormalizedPosition() {
    return this._leftWristNormalizedPosition;
  }
  /**
   * Position of the right wrist in normalized coordinates (0..1)
   */
  get rightWristNormalizedPosition() {
    return this._rightWristNormalizedPosition;
  }
  predict(e, t) {
    this.poseLandmarker.detectForVideo(e, performance.now(), (o) => {
      var n;
      o.landmarks.length != 0 && (this.updateLandmarks(o.worldLandmarks[0], ((n = this.config) == null ? void 0 : n.drawLandmarks) === !1 ? void 0 : o.landmarks[0], t), this._leftWristNormalizedPosition = o.landmarks[0][this.points.leftWrist], this._rightWristNormalizedPosition = o.landmarks[0][this.points.rightWrist]);
    });
  }
  // override sync ( delta:number, objects: BoneBinding[] ) {
  // 	const hipsPos = this.marks.hips.getWorldPosition(C); 
  // 	this.marks.rightArm.getWorldPosition(A).sub(hipsPos);
  // 	this.marks.leftArm.getWorldPosition(B).sub(hipsPos); 
  // 	const torsoNormal = C.crossVectors(A,B);
  // 	this.syncObjects(objects, delta, torsoNormal); 
  // }
  bind(e, t) {
    var i;
    const o = {
      hips: F(e, t.hips),
      neck: F(e, t.neck),
      leftArm: F(e, t.armL),
      leftElbow: F(e, t.forearmL),
      leftWrist: F(e, t.handL),
      rightArm: F(e, t.armR),
      rightElbow: F(e, t.forearmR),
      rightWrist: F(e, t.handR),
      head: F(e, t.head),
      torso: F(e, t.torso),
      leftLeg: F(e, t.thighL),
      leftKnee: F(e, t.shinL),
      leftFoot: F(e, t.footL),
      rightLeg: F(e, t.thighR),
      rightKnee: F(e, t.shinR),
      rightFoot: F(e, t.footR)
    };
    (i = this.config) != null && i.ignoreLegs && (delete o.leftLeg, delete o.leftKnee, delete o.leftFoot, delete o.leftToes, delete o.rightLeg, delete o.rightKnee, delete o.rightFoot, delete o.rightToes);
    const n = new p.Vector3(), a = new p.Vector3(), r = (l, m, h, b, u, E) => {
      if (!m) return;
      const d = this.marks[b].getWorldPosition(n).sub(this.marks[h].getWorldPosition(a)).normalize();
      S(re, m, e).add(d).applyMatrix4(e.matrixWorld), S(ae, m, e).add(u).applyMatrix4(e.matrixWorld);
      const y = this.getGhost(m);
      N(y, re, ae, E), y.rotateX(Math.PI / 2), y.lerp(m, l);
    };
    return {
      update: (l) => {
        const m = this.marks.leftLeg.getWorldPosition(nt).sub(this.marks.rightLeg.getWorldPosition(ie)).normalize(), h = this.marks.leftArm.getWorldPosition(ie).sub(this.marks.rightArm.getWorldPosition(it)).normalize(), b = this.marks.leftEar.getWorldPosition(rt).sub(this.marks.rightEar.getWorldPosition(at)).normalize();
        r(l, o.hips, "hips", "torso", m, "+x"), r(l, o.torso, "torso", "neck", h, "+x"), r(l, o.neck, "neck", "head", b, "+x"), r(l, o.head, "nose", "forehead", b, "+x"), r(l, o.leftArm, "leftArm", "leftElbow", h, "-x"), r(l, o.leftElbow, "leftElbow", "leftWrist", h, "-x"), r(l, o.rightArm, "rightArm", "rightElbow", h, "-x"), r(l, o.rightElbow, "rightElbow", "rightWrist", h, "-x"), !this.ignoreLegs && (r(l, o.leftLeg, "leftLeg", "leftKnee", m, "+x"), r(l, o.leftKnee, "leftKnee", "leftFoot", m, "+x"), r(l, o.leftFoot, "leftFoot", "leftToes", m, "+x"), r(l, o.rightLeg, "rightLeg", "rightKnee", m, "+x"), r(l, o.rightKnee, "rightKnee", "rightFoot", m, "+x"), r(l, o.rightFoot, "rightFoot", "rightToes", m, "+x"));
      }
    };
  }
}
const de = new p.Vector2(), ce = new p.Vector2();
async function ct(c, s) {
  const e = await G.createFromOptions(c, {
    baseOptions: {
      modelAssetPath: s.modelPath ?? "hand_landmarker.task",
      //modelAssetPath: `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task`,
      delegate: "GPU"
    },
    runningMode: "VIDEO",
    numHands: 2
  }), t = (o, n, a) => {
    try {
      de.copy(o()), ce.copy(n());
    } catch (r) {
      return console.warn("No pose data... will just be optimitic and say yes to everything.", r), !0;
    }
    return de.distanceTo(a) < ce.distanceTo(a);
  };
  return {
    left: new ye(e, "Left", t.bind(null, s.leftWrist, s.rightWrist), s.drawLandmarks),
    right: new ye(e, "Right", t.bind(null, s.rightWrist, s.leftWrist), s.drawLandmarks)
  };
}
const lt = {
  wrist: 0,
  palm: [9, 13],
  thumb1: 1,
  thumb2: 2,
  thumb3: 3,
  thumb4: 4,
  index1: 5,
  index2: 6,
  index3: 7,
  index4: 8,
  middle1: 9,
  middle2: 10,
  middle3: 11,
  middle4: 12,
  ring1: 13,
  ring2: 14,
  ring3: 15,
  ring4: 16,
  pinky1: 17,
  pinky2: 18,
  pinky3: 19,
  pinky4: 20
}, C = {
  thumb: ["thumb1", "thumb2", "thumb3", "thumb4"],
  index: ["index1", "index2", "index3", "index4"],
  middle: ["middle1", "middle2", "middle3", "middle4"],
  ring: ["ring1", "ring2", "ring3", "ring4"],
  pinky: ["pinky1", "pinky2", "pinky3", "pinky4"]
}, ht = new p.Vector3(), le = new p.Vector3(), he = new p.Vector3(), me = new p.Vector3(), pe = new p.Vector3(), ue = new p.Vector3();
new p.Vector3();
new p.Vector3();
new p.Vector3();
const fe = new p.Vector3(), we = Math.PI / 2, mt = new p.Vector3(0, -1, 0);
class ye extends j {
  constructor(e, t, o, n = !0) {
    super(lt, G.HAND_CONNECTIONS);
    R(this, "sign");
    R(this, "isLeft");
    /**
     * the axis used to look at the pole
     */
    R(this, "lookAtPoleAxis");
    this.handLandmarker = e, this.side = t, this.isMyWrist = o, this.drawLandmarks = n, this.sign = this.side == "Left" ? -1 : 1, this.isLeft = this.side == "Left", this.lookAtPoleAxis = this.sign < 0 ? "+x" : "-x", this.root.scale.setScalar(7), this.root.scale.y *= -1, this.root.scale.z *= -1;
  }
  predict(e, t) {
    const o = this.handLandmarker.detectForVideo(e, performance.now());
    if (o.landmarks.length)
      for (let n = 0; n < o.landmarks.length; n++) {
        const a = o.landmarks[n], r = a[this.points.wrist];
        if (this.isMyWrist(r)) {
          this.updateLandmarks(o.worldLandmarks[n]), this.drawLandmarks && (t.drawConnectors(a, G.HAND_CONNECTIONS, {
            color: this.side == "Left" ? "#00FF00" : "#0000FF",
            lineWidth: 4
          }), t.drawLandmarks(a, { color: this.side == "Left" ? "#00FF00" : "#0000FF", lineWidth: 3, radius: 1 }));
          break;
        }
      }
  }
  sync(e, t) {
    throw new Error("Not used. Use syncHandBones instead");
  }
  /**
   * 
   * @param delta time since last frame
   * @param landmark2bones Array the same size as the umber of hand landmarks, and on each positionthe bone that belongs to that point.
   * @see https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker
   */
  syncHandBones(e, t, o) {
    const n = ht.crossVectors(
      le.copy(this.marks.index1.worldPosition).sub(this.marks.wrist.worldPosition),
      he.copy(this.marks.pinky1.worldPosition).sub(this.marks.wrist.worldPosition)
    ).normalize(), a = le.copy(this.marks.palm.worldPosition).sub(this.marks.wrist.worldPosition).normalize(), r = he.copy(this.marks.pinky1.worldPosition).sub(this.marks.index1.worldPosition).normalize();
    if (!(a.dot(mt) > 0.8)) {
      if (t.wrist) {
        const i = S(me, t.wrist, o).add(a).applyMatrix4(o.matrixWorld), l = S(pe, t.wrist, o).sub(r).applyMatrix4(o.matrixWorld), m = this.getGhost(t.wrist);
        N(m, i, l, "-y"), m.rotateX(we), m.lerp(t.wrist, e);
      }
      this.syncFinger(e, o, n, a, r, t, C.index, "middle1"), this.syncFinger(e, o, n, a, r, t, C.middle, "ring1"), this.syncFinger(e, o, n, a, r, t, C.ring, "pinky1"), this.syncFinger(e, o, n, a, r, t, C.pinky, "ring1", !0), this.syncFinger(e, o, n, a, r, t, C.thumb, "index1");
    }
  }
  syncFinger(e, t, o, n, a, r, i, l, m = !1) {
    for (let h = 0; h < i.length - 1; h++) {
      const b = r[i[h]];
      if (!b) continue;
      const u = this.getGhost(b), E = me.copy(this.marks[i[h + 1]].worldPosition).sub(this.marks[i[h]].worldPosition).normalize(), d = S(pe, b, t);
      if (h == 0) {
        const y = ue.copy(this.marks[l].worldPosition).sub(this.marks[i[0]].worldPosition).normalize();
        m && y.negate(), fe.copy(y), N(
          u,
          E.add(d).applyMatrix4(t.matrixWorld),
          y.add(d).applyMatrix4(t.matrixWorld),
          this.lookAtPoleAxis
        );
      } else
        N(
          u,
          E.add(d).applyMatrix4(t.matrixWorld),
          ue.copy(fe).add(d).applyMatrix4(t.matrixWorld),
          this.lookAtPoleAxis
        );
      u.rotateX(we), u.lerp(b, e);
    }
  }
  bind(e, t) {
    const o = {}, n = (a, r) => {
      const i = F(e, a);
      if (i)
        return o[r] = i, r;
    };
    return n(this.isLeft ? t.handL : t.handR, "wrist"), n(this.isLeft ? t.index1L : t.index1R, "index1"), n(this.isLeft ? t.index2L : t.index2R, "index2"), n(this.isLeft ? t.index3L : t.index3R, "index3"), n(this.isLeft ? t.middle1L : t.middle1R, "middle1"), n(this.isLeft ? t.middle2L : t.middle2R, "middle2"), n(this.isLeft ? t.middle3L : t.middle3R, "middle3"), n(this.isLeft ? t.ring1L : t.ring1R, "ring1"), n(this.isLeft ? t.ring2L : t.ring2R, "ring2"), n(this.isLeft ? t.ring3L : t.ring3R, "ring3"), n(this.isLeft ? t.pinky1L : t.pinky1R, "pinky1"), n(this.isLeft ? t.pinky2L : t.pinky2R, "pinky2"), n(this.isLeft ? t.pinky3L : t.pinky3R, "pinky3"), n(this.isLeft ? t.thumb1L : t.thumb1R, "thumb1"), n(this.isLeft ? t.thumb2L : t.thumb2R, "thumb2"), n(this.isLeft ? t.thumb3L : t.thumb3R, "thumb3"), {
      update: (a) => {
        this.syncHandBones(a, o, e);
      }
    };
  }
}
async function pt(c, s) {
  const e = await q.createFromOptions(c, {
    baseOptions: {
      modelAssetPath: (s == null ? void 0 : s.modelPath) ?? "face_landmarker.task",
      delegate: "GPU"
    },
    outputFaceBlendshapes: !0,
    outputFacialTransformationMatrixes: !0,
    runningMode: "VIDEO",
    numFaces: 1
  });
  return new kt(e, { ...s });
}
const ut = {
  eyeL: 473,
  eyeR: 468,
  eyeStartL: 463,
  eyeStartR: 243,
  eyeEndL: 263,
  eyeEndR: 33,
  earL: 454,
  earR: 234,
  noseTip: 4,
  noseBone: 6,
  chin: 152,
  forehead: 10
}, ft = new x(), wt = new x(), be = new x(), yt = new x(), Lt = new x();
new x();
class kt extends j {
  constructor(e, t) {
    super(ut, q.FACE_LANDMARKS_TESSELATION);
    R(this, "blendshapeCategories");
    R(this, "blendshapeMap", /* @__PURE__ */ new Map());
    R(this, "smoothed", {});
    R(this, "smoothing", 3e-4);
    // lower = smoother but more lag, higher = more responsive
    R(this, "_faceLandmarks", []);
    R(this, "_facialTransformationMatrix");
    this.faceLandmarker = e, this.cfg = t, this.root.scale.y *= -1, this.root.scale.z *= -1, this.root.scale.multiplyScalar(3);
  }
  predict(e, t) {
    var n, a, r;
    const o = this.faceLandmarker.detectForVideo(e, performance.now());
    if (o.faceLandmarks[0]) {
      this.cfg.drawLandmarks && (t.drawConnectors(o.faceLandmarks[0], q.FACE_LANDMARKS_TESSELATION, { color: "#00fff2ff", lineWidth: 0.1 }), t.drawLandmarks(o.faceLandmarks[0], { color: "#00ff00", lineWidth: 0.1, radius: 0.4 })), this.updateLandmarks(o.faceLandmarks[0], o.faceLandmarks[0]), this._faceLandmarks = o.faceLandmarks[0], this._facialTransformationMatrix || (this._facialTransformationMatrix = new Ne());
      const i = o.facialTransformationMatrixes[0];
      this._facialTransformationMatrix.set(
        i.data[0],
        i.data[1],
        i.data[2],
        i.data[3],
        i.data[4],
        i.data[5],
        i.data[6],
        i.data[7],
        i.data[8],
        i.data[9],
        i.data[10],
        i.data[11],
        i.data[12],
        i.data[13],
        i.data[14],
        i.data[15]
      );
    }
    this.blendshapeCategories = (a = (n = o.faceBlendshapes) == null ? void 0 : n[0]) == null ? void 0 : a.categories, (r = this.blendshapeCategories) == null || r.forEach((i) => {
      this.blendshapeMap.set(i.categoryName, i.score);
    });
  }
  get lastKnownLandmarks() {
    return this._faceLandmarks;
  }
  /**
   * this matrix is useful to know how the canonical mesh is rotated.
   * This allows to move other objects to simulate the same transformation that the skull/face is having.
   * Used for things like hats, glasses, etc... things you want to make look like they are attatched to the face mesh.
   */
  get lastKnownFacialTransformationMatrix() {
    return this._facialTransformationMatrix;
  }
  bindShapeKeys(e) {
    const t = e.morphTargetDictionary;
    return {
      update: (o) => {
        var n;
        (n = this.blendshapeCategories) == null || n.forEach((a) => {
          const { categoryName: r, score: i } = a;
          if (!(t != null && t.hasOwnProperty(r))) return;
          this.smoothed[r] === void 0 && (this.smoothed[r] = i);
          const l = 1 - Math.pow(this.smoothing, o);
          this.smoothed[r] += (i - this.smoothed[r]) * l, e.morphTargetInfluences[t[r]] = this.smoothed[r];
        });
      }
    };
  }
  bind(e) {
    const t = new Le(e, "L"), o = new Le(e, "R"), n = F(e, "head");
    return {
      update: (a) => {
        if (t.update(a, this.blendshapeMap), o.update(a, this.blendshapeMap), !n) return;
        const r = ft.copy(this.marks.earL.worldPosition), i = wt.copy(this.marks.earR.worldPosition), l = be.subVectors(r, i).multiplyScalar(0.5).add(i), m = yt.subVectors(this.marks.noseTip.worldPosition, l), h = r.sub(i), b = S(Lt, n, e), u = h.add(b).applyMatrix4(e.matrixWorld), E = m.add(b).applyMatrix4(e.matrixWorld);
        N(n, E, u, "+x");
      }
    };
  }
  /**
   * The mesh is assumed to be a canonical_face_model because we will be manipulating it's vertices.
   * 
   * @see https://github.com/google-ai-edge/mediapipe/tree/master/mediapipe/modules/face_geometry
   * @param mesh basically either the original or a clone of the canonical_face_model
   * @returns an object with a disposeMaterial method that should be called when the mesh is disposed of.
   */
  bindGeometry(e, t) {
    new x(), new x();
    const o = new x();
    new x();
    const a = e.geometry.attributes.position, r = 209, i = 429, l = U(new x().addVectors(
      new x(a.getX(r), a.getY(r), a.getZ(r)),
      new x(a.getX(i), a.getY(i), a.getZ(i))
    ).multiplyScalar(0.5));
    qe(e);
    const m = _e("landmarkIndex", "float").toUint(), h = Ce(ee, "vec3"), b = De(h.element(m)).xy;
    let u;
    const E = 116, d = 346, y = o.subVectors(
      new x(a.getX(E), a.getY(E), a.getZ(E)),
      new x(a.getX(d), a.getY(d), a.getZ(d))
    ).lengthSq(), P = U(y), k = U(1);
    let L;
    return {
      /**
       * Disposes of the material and removes events listeners on the video element.
       */
      disposeMaterial: () => {
        L == null || L();
      },
      /**
       * asas
       * @param delta asas
       * @returns 
       */
      update: (v) => {
        var f, A;
        if (!u) {
          const W = (A = (f = this.cfg) == null ? void 0 : f.videoElementRef) == null ? void 0 : A.call(f);
          if (!W || !W.videoWidth || !W.videoHeight) return;
          u = W;
          const V = new Z(u);
          V.colorSpace = J;
          const M = U(u.videoWidth / u.videoHeight), Pe = h.element(d).sub(h.element(E)).lengthSq(), ve = P.div(Pe).sqrt(), ge = h.element(234).xy, K = h.element(93).xy, Ee = h.element(454).xy, $ = h.element(323).xy, X = ge.sub(K).div(2).add(K), We = Ee.sub($).div(2).add($).sub(X).div(2).add(X), Fe = h.element(m).sub(We).xzy.mul(Ue(1, -1, ze(1).div(M))).mul(ve).add(l), Q = Be(m.toUint().lessThanEqual(ee), Fe, Ie), O = He(V, Ge(b.x, b.y.oneMinus())), Y = () => {
            const T = new Z(u);
            T.colorSpace = J, O.value = T, O.needsUpdate = !0, M.value = u.videoWidth / u.videoHeight;
          };
          u.addEventListener("loadeddata", Y), t ? t(Q, O) : e.material = new Oe({
            positionNode: Q,
            colorNode: O,
            roughness: 0.93
          }), L = () => {
            var T;
            O.value.dispose(), u == null || u.removeEventListener("loadeddata", Y), (T = e.material) == null || T.dispose();
          };
        }
        const w = this.lastKnownLandmarks;
        if (!(w != null && w.length)) return;
        k.value = o.subVectors(w[d], w[E]).lengthSq(), k.needsUpdate = !0;
        const g = h.value.array;
        for (let W = 0; W < w.length; W++)
          g[W * 3] = w[W].x, g[W * 3 + 1] = w[W].y, g[W * 3 + 2] = w[W].z;
        h.value.needsUpdate = !0;
      }
    };
  }
}
class Le {
  constructor(s, e) {
    R(this, "eyeBone");
    R(this, "eyeLookOut");
    R(this, "eyeLookIn");
    R(this, "eyeLookUp");
    R(this, "eyeLookDown");
    R(this, "sign", 1);
    this.rig = s, this.side = e, this.eyeBone = s.getObjectByName(`eye${e}`);
    const t = e == "L" ? "Left" : "Right";
    this.eyeLookOut = `eyeLookOut${t}`, this.eyeLookIn = `eyeLookIn${t}`, this.eyeLookUp = `eyeLookUp${t}`, this.eyeLookDown = `eyeLookDown${t}`, this.sign = e == "L" ? -1 : 1;
  }
  update(s, e) {
    if (!this.eyeBone) return;
    S(be, this.eyeBone, this.rig);
    const t = e.get(this.eyeLookOut) ?? 0, o = e.get(this.eyeLookIn) ?? 0, n = e.get(this.eyeLookUp) ?? 0, a = e.get(this.eyeLookDown) ?? 0, r = o - t, i = a - n;
    this.eyeBone.rotation.y = r * this.sign / 2, this.eyeBone.rotation.x = i / 2;
  }
}
const Re = {
  faceMesh: "face",
  head: "head",
  hips: "hips",
  neck: "neck",
  torso: "torso",
  armL: "upper_armL",
  forearmL: "forearmL",
  armR: "upper_armR",
  forearmR: "forearmR",
  thighL: "thighL",
  shinL: "shinL",
  footL: "footL",
  toesL: "toesL",
  thighR: "thighR",
  shinR: "shinR",
  footR: "footR",
  toesR: "toesR",
  handL: "handL",
  index1L: "index1L",
  index2L: "index2L",
  index3L: "index3L",
  middle1L: "middle1L",
  middle2L: "middle2L",
  middle3L: "middle3L",
  ring1L: "ring1L",
  ring2L: "ring2L",
  ring3L: "ring3L",
  pinky1L: "pinky1L",
  pinky2L: "pinky2L",
  pinky3L: "pinky3L",
  thumb1L: "thumb1L",
  thumb2L: "thumb2L",
  thumb3L: "thumb3L",
  handR: "handR",
  index1R: "index1R",
  index2R: "index2R",
  index3R: "index3R",
  middle1R: "middle1R",
  middle2R: "middle2R",
  middle3R: "middle3R",
  ring1R: "ring1R",
  ring2R: "ring2R",
  ring3R: "ring3R",
  pinky1R: "pinky1R",
  pinky2R: "pinky2R",
  pinky3R: "pinky3R",
  thumb1R: "thumb1R",
  thumb2R: "thumb2R",
  thumb3R: "thumb3R"
}, xt = [
  "eyeBlinkLeft",
  "eyeBlinkRight",
  "eyeLookDownLeft",
  "eyeLookDownRight",
  "eyeLookInLeft",
  "eyeLookInRight",
  "eyeLookOutLeft",
  "eyeLookOutRight",
  "eyeLookUpLeft",
  "eyeLookUpRight",
  "eyeSquintLeft",
  "eyeSquintRight",
  "eyeWideLeft",
  "eyeWideRight",
  "browDownLeft",
  "browDownRight",
  "browInnerUp",
  "browOuterUpLeft",
  "browOuterUpRight",
  "noseSneerLeft",
  "noseSneerRight",
  "cheekPuff",
  "cheekSquintLeft",
  "cheekSquintRight",
  "jawForward",
  "jawLeft",
  "jawOpen",
  "jawRight",
  "mouthClose",
  "mouthDimpleLeft",
  "mouthDimpleRight",
  "mouthFrownLeft",
  "mouthFrownRight",
  "mouthFunnel",
  "mouthLeft",
  "mouthLowerDownLeft",
  "mouthLowerDownRight",
  "mouthPressLeft",
  "mouthPressRight",
  "mouthPucker",
  "mouthRight",
  "mouthRollLower",
  "mouthRollUpper",
  "mouthShrugLower",
  "mouthShrugUpper",
  "mouthSmileLeft",
  "mouthSmileRight",
  "mouthStretchLeft",
  "mouthStretchRight",
  "mouthUpperUpLeft",
  "mouthUpperUpRight",
  "tongueOut"
];
function bt(c, s, e = 30) {
  const t = [], o = c.getObjectByName(
    s.faceMesh
  ), n = /* @__PURE__ */ new Set();
  if (o != null && o.morphTargetDictionary)
    for (const k in o.morphTargetDictionary)
      xt.includes(k) && n.add(k);
  const a = Object.keys(s);
  c.traverse((k) => {
    if (k instanceof D.Bone) {
      const L = a.find((v) => k.name.indexOf(s[v]) === 0);
      L && t.push({
        ref: k,
        name: k.name,
        normalizedName: L
      });
    }
  });
  const r = [], i = /* @__PURE__ */ new Map(), l = /* @__PURE__ */ new Map();
  let m = !1, h = 0, b = 0, u = 0, E = 0;
  function d(k) {
    i.clear(), l.clear(), r.length = 0, b = k ?? 0, E = b > 0 ? 1 / b : 0, h = performance.now() / 1e3, m = !0, u = 0;
  }
  function y() {
    if (!m) return;
    const k = performance.now() / 1e3 - h;
    if (!(b > 0 && k - u < E)) {
      u = k, r.push(k);
      for (const L of t) {
        i.has(L.name) || i.set(L.name, []);
        const v = i.get(L.name), w = L.ref.quaternion;
        v.push(w.x, w.y, w.z, w.w);
      }
      for (const L of n) {
        l.has(L) || l.set(L, []);
        const v = l.get(L), w = o.morphTargetDictionary[L], g = o.morphTargetInfluences[w];
        v.push(g);
      }
    }
  }
  function P(k = "RecordedClip") {
    m = !1;
    const L = [];
    for (const [w, g] of i)
      L.push(
        new D.QuaternionKeyframeTrack(
          `${w}.quaternion`,
          r,
          g
        )
      );
    for (const [w, g] of l)
      L.push(
        new D.NumberKeyframeTrack(
          `${Re.faceMesh}.morphTargetInfluences[${w}]`,
          r,
          g
        )
      );
    const v = new D.AnimationClip(k, -1, L);
    return {
      clip: v,
      saveToFile: () => new Promise((w, g) => {
        new je().parse(
          c,
          (A) => {
            const W = new Blob([A], {
              type: "model/gltf-binary"
            }), V = URL.createObjectURL(W), M = document.createElement("a");
            M.href = V, M.download = k + ".glb", M.click(), w(!0);
          },
          (A) => {
            console.error(A), g(A);
          },
          {
            binary: !0,
            animations: [v]
          }
        );
      })
    };
  }
  return { start: d, captureFrame: y, stop: P, isRecording: () => m };
}
const Rt = () => {
  var c;
  return !!((c = navigator.mediaDevices) != null && c.getUserMedia);
};
async function St(c) {
  const s = {
    debugFrame: void 0,
    displayScale: 1,
    ignoreLegs: !1,
    debugVideo: void 0,
    ignoreFace: !1,
    onlyFace: !1,
    drawLandmarksOverlay: !0,
    modelPaths: {
      vision: "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.3/wasm",
      pose: "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task",
      hand: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
      face: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
    },
    ...c
  };
  let e;
  const t = await Se.forVisionTasks(s.modelPaths.vision ?? "/wasm"), o = s.onlyFace ? void 0 : await ot(t, {
    ignoreLegs: s.ignoreLegs,
    modelPath: s.modelPaths.pose,
    drawLandmarks: s.drawLandmarksOverlay
  }), n = s.onlyFace ? void 0 : await ct(t, {
    leftWrist: () => o.leftWristNormalizedPosition,
    rightWrist: () => o.rightWristNormalizedPosition,
    modelPath: s.modelPaths.hand,
    drawLandmarks: s.drawLandmarksOverlay,
    ...c == null ? void 0 : c.handsTrackerOptions
  }), a = s.ignoreFace ? void 0 : await pt(t, { modelPath: s.modelPaths.face, videoElementRef: () => e, drawLandmarks: s.drawLandmarksOverlay }), r = document.createElement("div");
  r.style.position = "absolute", r.style.top = "0px", r.style.left = "0px", r.style.zIndex = "21", r.style.maxWidth = "600px", r.style.width = "100%", r.classList.add("three-mediapipe-rig"), document.body.appendChild(r);
  const i = document.createElement("canvas"), l = i.getContext("2d"), m = new Ve(l);
  i.style.zIndex = "22", i.style.position = "absolute", i.style.top = "0px", i.style.left = "0px", i.style.pointerEvents = "none", i.style.maxWidth = "100%", r.appendChild(i);
  function h(d) {
    l.save(), l.clearRect(0, 0, i.width, i.height), o == null || o.predict(d, m), n == null || n.left.predict(d, m), n == null || n.right.predict(d, m), a == null || a.predict(d, m), l.restore();
  }
  function b() {
    e = document.createElement("video"), r.appendChild(e);
    let d = -1;
    e.style.zIndex = "21", e.style.position = "absolute", e.style.top = "0px", e.style.left = "0px", e.style.height = "auto", e.style.maxWidth = "100%", e.style.display = "block", e.muted = !1, s.debugVideo && (e.src = s.debugVideo, e.controls = !0, e.loop = !0, e.muted = !0, e.controls = !0, e.play());
    function y() {
      d !== e.currentTime && e.readyState >= 2 && (h(e), d = e.currentTime), window.requestAnimationFrame(y);
    }
    e.addEventListener("loadeddata", () => {
      const P = e.videoWidth, k = e.videoHeight, w = Math.min(600 / P, 600 / k, 1);
      e.width = P * w * (s.displayScale ?? 1), e.height = k * w * (s.displayScale ?? 1), i.width = e.width, i.height = e.height, i.style.height = "auto", i.style.width = e.width + "px", i.style.maxWidth = "100%", window.requestAnimationFrame(y);
    });
  }
  if (s.debugFrame) {
    const d = document.createElement("img");
    d.src = s.debugFrame, d.style.zIndex = "21", d.style.position = "absolute", d.style.top = "0px", d.style.left = "0px", r.appendChild(d), d.addEventListener("load", () => {
      d.width = d.naturalWidth * s.displayScale, d.height = d.naturalHeight * s.displayScale, i.width = d.naturalWidth, i.height = d.naturalWidth, i.style.width = d.width + "px", i.style.height = d.height + "px";
      function y() {
        h(d);
      }
      window.requestAnimationFrame(y);
    });
  } else s.debugVideo && b();
  let u;
  function E(d) {
    e && (e.srcObject ? e.srcObject.getTracks().forEach((P) => P.enabled = d) : d ? e.play() : e.pause());
  }
  return {
    poseTracker: o,
    handsTracker: n,
    faceTracker: a,
    video: e,
    canvas: i,
    domElement: r,
    start: async (d = !1) => {
      let y = !1;
      if (!Rt())
        throw new Error("Webcam not supported");
      e || b();
      let P;
      function k(f) {
        y || (console.warn("Camera track ended, attempting recovery..."), L(f), v(f));
      }
      function L(f) {
        P == null || P.getVideoTracks().forEach((A) => A.stop()), P = void 0, f.srcObject = null;
      }
      async function v(f, A = 0) {
        const V = Math.min(1e3 * 2 ** A, 16e3);
        if (A >= 3)
          throw new Error("Camera recovery failed after max attempts");
        if (await new Promise((M) => setTimeout(M, V)), !y)
          try {
            await w(f);
          } catch (M) {
            await g(M, f, A + 1);
          }
      }
      async function w(f) {
        P = await navigator.mediaDevices.getUserMedia({ video: !0, audio: d }), f.srcObject = P, await f.play(), P.getVideoTracks().forEach((A) => {
          A.addEventListener("ended", () => k(f));
        });
      }
      async function g(f, A, W = 0) {
        if (f instanceof DOMException)
          switch (f.name) {
            case "NotAllowedError":
              throw new Error("Permission denied — prompt user to allow camera");
            case "NotFoundError":
              console.error("No camera found — retry when device is connected"), await v(A, W + 1);
              break;
            case "NotReadableError":
              throw new Error("Camera in use by another app");
            default:
              throw new Error("Camera error: " + f.message);
          }
        else
          throw new Error("Unknown camera error: " + f);
      }
      return await v(e), u = () => {
        y = !0, L(e), u = void 0;
      }, {
        getStream: () => P,
        stop: u
      };
    },
    pause: () => {
      E(!1);
    },
    resume: () => {
      E(!0);
    },
    bind: (d, y) => {
      if (y = y || Re, !o) throw new Error("Pose tracker not initialized");
      if (!n) throw new Error("Hands tracker not initialized");
      const P = o.bind(d, y), k = n.left.bind(d, y), L = n.right.bind(d, y);
      let v;
      const w = a == null ? void 0 : a.bind(d);
      d.traverse((f) => {
        f instanceof p.Mesh && f.name.indexOf(y.faceMesh) === 0 && (f.frustumCulled = !1, v = a == null ? void 0 : a.bindShapeKeys(f));
      });
      const g = bt(d, y);
      return {
        /**
         * Will save the tracked movement of the rig to an animation clip.
         * Only the bones moved by the bone mapping will be recorded.
         */
        startRecording: g.start,
        stopRecording: g.stop,
        isRecording: () => g.isRecording(),
        update: (f) => {
          P.update(f), k.update(f), L.update(f), v == null || v.update(f), w == null || w.update(f), g.isRecording() && g.captureFrame();
        }
      };
    },
    setVideoFromSource: (d) => {
      u == null || u(), e || b(), e.src = d instanceof File ? URL.createObjectURL(d) : d, e.controls = !0, e.loop = !0, e.muted = !0, e.controls = !0, e.play();
    },
    async setVideoFromWebcam(d = !1) {
      if (e || b(), u)
        throw new Error("Webcam already started");
      return await this.start(d);
    }
  };
}
export {
  ee as FACE_LANDMARKS_COUNT,
  qe as createFaceLandmarksIndexAttribute,
  St as setupTracker
};
