/* Physics Playground — face-tools / WebGL adapter for three-mediapipe-rig.
 *
 * WHAT THIS IS
 *   The vendored `three-mediapipe-rig` (vendor/three-mediapipe-rig, 0.1.41)
 *   imports `three/webgpu` + `three/tsl` at module level in every tracker
 *   file (FaceTracker.ts:8, Tracker.ts:1, TrackerManager.ts:7, ...), and its
 *   `dist/rigger.js` does the same. The PWA runs classic UMD three.js
 *   (`vendor/three/three.min.js`, WebGL) — there is no `three/webgpu`
 *   build in the repo, so the vendored module cannot be imported as-is.
 *
 *   This file re-implements, on classic three.js, exactly the PORTABLE
 *   half of the upstream FaceTracker API — the half that never touches
 *   WebGPU/TSL. Every function below cites the upstream source it mirrors;
 *   nothing here is invented behaviour. The WebGPU-only half
 *   (`bindGeometry`, TSL positionNode/colorNode video-texture face mesh)
 *   is EXCLUDED, with the reason recorded in
 *   vendor/three-mediapipe-rig/VENDOR.md. Do not "fix" this by vendoring
 *   a three/webgpu build — that would fork the PWA's renderer.
 *
 * UPSTREAM SEMANTICS PRESERVED (src/tracking/FaceTracker.ts, verbatim logic)
 *   - bindShapeKeys: smoothing constant 0.0003; per-frame factor
 *     `1 - pow(0.0003, delta)`; first-seen key initialises smoothed to the
 *     live score; writes go to mesh.morphTargetInfluences[dict[name]] and
 *     ONLY for names present in the mesh's morphTargetDictionary.
 *     (FaceTracker.ts bindShapeKeys, ~lines 137-161.)
 *   - EyeRig: bones named `eyeL` / `eyeR`; blendshapes
 *     eyeLookOut/eyeLookIn/eyeLookUp/eyeLookDown + Left/Right; sign -1 for
 *     L, +1 for R; rotation.y = (sideMovement * sign) / 2 with
 *     sideMovement = lookIn - lookOut; rotation.x = verticalMovement / 2
 *     with verticalMovement = lookDown - lookUp.
 *     (FaceTracker.ts EyeRig class, end of file.)
 *   - Head lookAt: upstream builds the head target from landmark world
 *     positions (earL/earR midpoint = head centre, noseTip = forward) and
 *     calls its lookAt() with pole axis "+x" (FaceTracker.ts bind()).
 *     lookAt() itself is pure Object3D math — lookAt(target) then a spin
 *     around local Z so the pole axis points at the pole target — and is
 *     ported here verbatim (src/tracking/util/lookAt.ts). The adapter
 *     accepts EITHER landmarks (faithful path) OR a 4x4 facial
 *     transformation matrix (MediaPipe facialTransformationMatrixes, the
 *     other documented predict() output) for the head orientation.
 *   - getBoneByName: traverse the rig, first Bone whose name STARTS WITH
 *     the cleaned name (src/tracking/util/getBoneByName.ts +
 *     cleanBoneName.ts — cleaning strips non-alphanumerics / separators).
 *
 * USAGE (classic three.js, UMD global THREE or an imported THREE):
 *   const adapter = FaceWebGLAdapter(THREE);
 *   const shapes = adapter.bindShapeKeys(mesh);          // { update(delta, blendshapeMap) }
 *   const rig = adapter.bind(rigRoot);                   // { update(delta, blendshapeMap, landmarks?, matrix?) }
 *   // per frame, with a Map<string,number> of ARKit blendshape scores
 *   // (e.g. from FaceLandmarkerPipe.poll() or from 3DDFA params):
 *   shapes.update(deltaSeconds, blendshapeMap);
 *   rig.update(deltaSeconds, blendshapeMap, landmarks, matrix4);
 *
 *   `blendshapeMap` may be a Map or a plain object {name: score}.
 *   `landmarks` is the MediaPipe 478-landmark array (objects with x/y/z)
 *   when the head-lookAt path is wanted; landmark indices used:
 *   earL 454, earR 234, noseTip 4 (FaceTracker.ts faceMarks).
 *   `matrix4` is a THREE.Matrix4 facial transformation matrix.
 *   If neither landmarks nor matrix is supplied, the head bone is left
 *   untouched and only the eye rigs update.
 *
 * NOT A REPLACEMENT FOR THE VENDORED MODULE: when the PWA ever moves to
 *   three/webgpu, delete this adapter and import the vendored dist/ build.
 */
(function (root) {
'use strict';

function createAdapter(THREE) {
  if (!THREE || !THREE.Vector3 || !THREE.Quaternion) {
    throw new Error('FaceWebGLAdapter: a classic three.js THREE namespace is required');
  }

  var SMOOTHING = 0.0003; // upstream FaceTracker.smoothing — lower = smoother, more lag

  // --- small utils, ported from src/tracking/util/ -----------------------
  function cleanBoneName(name) {
    return String(name).replace(/[^a-zA-Z0-9]/g, '').toLowerCase();
  }
  function getBoneByName(rig, name) {
    var want = cleanBoneName(name);
    var found = null;
    rig.traverse(function (o) {
      if (found) return;
      if (o && o.isBone && cleanBoneName(o.name).indexOf(want) === 0) found = o;
    });
    if (!found && typeof console !== 'undefined') console.log('Bone not found: ', name, rig.name);
    return found;
  }
  function rootPosition(out, object, root) {
    root.worldToLocal(object.getWorldPosition(out));
    return out;
  }

  // lookAt ported verbatim from src/tracking/util/lookAt.ts:
  // point the object's Z axis at target, pole axis (+x by default) toward poleTarget.
  var _poleDir = new THREE.Vector3();
  var _objPos = new THREE.Vector3();
  var _pole = new THREE.Vector3();
  var _lookDir = new THREE.Vector3();
  var _v = new THREE.Vector3();
  var _correction = new THREE.Quaternion();
  var _worldQuat = new THREE.Quaternion();
  var _XAxis = new THREE.Vector3(1, 0, 0);
  var _XAxisNeg = new THREE.Vector3(-1, 0, 0);
  var _YAxis = new THREE.Vector3(0, 1, 0);
  var _YAxisNeg = new THREE.Vector3(0, -1, 0);
  var _ZAxis = new THREE.Vector3(0, 0, 1);
  function lookAt(object, target, poleTarget, poleAxis) {
    object.lookAt(target);
    var axis = poleAxis === '+x' ? _XAxis
      : poleAxis === '-x' ? _XAxisNeg
      : poleAxis === '+y' ? _YAxis : _YAxisNeg;
    object.getWorldPosition(_objPos);
    object.getWorldQuaternion(_worldQuat);
    _poleDir.subVectors(poleTarget, _objPos).normalize();
    _pole.copy(axis).applyQuaternion(_worldQuat);
    var currentPole = _pole;
    var lookAxisDir = _lookDir.copy(_ZAxis).applyQuaternion(_worldQuat);
    var desiredPoleDir = _poleDir.clone()
      .addScaledVector(lookAxisDir, -_poleDir.dot(lookAxisDir)).normalize();
    var cross = _v.crossVectors(currentPole, desiredPoleDir);
    var angle = Math.atan2(cross.dot(lookAxisDir), currentPole.dot(desiredPoleDir));
    _correction.setFromAxisAngle(_ZAxis, angle);
    object.quaternion.multiply(_correction);
  }

  // --- bindShapeKeys: FaceTracker.bindShapeKeys, classic-three edition ---
  function bindShapeKeys(mesh) {
    var meshKeys = mesh.morphTargetDictionary;
    var smoothed = {};
    return {
      update: function (delta, blendshapes) {
        if (!meshKeys || !mesh.morphTargetInfluences) return;
        var factor = 1 - Math.pow(SMOOTHING, delta);
        var forEach = function (name, score) {
          if (!Object.prototype.hasOwnProperty.call(meshKeys, name)) return;
          if (smoothed[name] === undefined) smoothed[name] = score;
          smoothed[name] += (score - smoothed[name]) * factor;
          mesh.morphTargetInfluences[meshKeys[name]] = smoothed[name];
        };
        if (blendshapes instanceof Map) {
          blendshapes.forEach(function (score, name) { forEach(name, score); });
        } else if (blendshapes) {
          for (var name in blendshapes) {
            if (Object.prototype.hasOwnProperty.call(blendshapes, name)) forEach(name, blendshapes[name]);
          }
        }
      },
      smoothed: smoothed
    };
  }

  // --- EyeRig: FaceTracker.ts EyeRig, classic-three edition ---------------
  function EyeRig(rig, side) {
    this.eyeBone = rig.getObjectByName('eye' + side) || null;
    var sideName = side === 'L' ? 'Left' : 'Right';
    this.eyeLookOut = 'eyeLookOut' + sideName;
    this.eyeLookIn = 'eyeLookIn' + sideName;
    this.eyeLookUp = 'eyeLookUp' + sideName;
    this.eyeLookDown = 'eyeLookDown' + sideName;
    this.sign = side === 'L' ? -1 : 1;
  }
  EyeRig.prototype.get = function (map, name) {
    if (map instanceof Map) return map.get(name) || 0;
    return (map && typeof map[name] === 'number') ? map[name] : 0;
  };
  EyeRig.prototype.update = function (delta, blendshapes) {
    if (!this.eyeBone) return;
    var lookLeft = this.get(blendshapes, this.eyeLookOut);
    var lookRight = this.get(blendshapes, this.eyeLookIn);
    var lookUp = this.get(blendshapes, this.eyeLookUp);
    var lookDown = this.get(blendshapes, this.eyeLookDown);
    var sideMovement = lookRight - lookLeft;
    var verticalMovement = lookDown - lookUp;
    this.eyeBone.rotation.y = (sideMovement * this.sign) / 2;
    this.eyeBone.rotation.x = verticalMovement / 2;
  };

  // --- bind: FaceTracker.bind, classic-three edition ----------------------
  // Landmark indices from FaceTracker.ts faceMarks.
  var IDX = { earL: 454, earR: 234, noseTip: 4 };
  function bind(rig) {
    var eyeL = new EyeRig(rig, 'L');
    var eyeR = new EyeRig(rig, 'R');
    var headBone = getBoneByName(rig, 'head');
    var _earL = new THREE.Vector3(), _earR = new THREE.Vector3();
    var _headCenter = new THREE.Vector3(), _headForward = new THREE.Vector3();
    var _headSide = new THREE.Vector3(), _headPos = new THREE.Vector3();
    var _poleLookAt = new THREE.Vector3(), _faceLookAt = new THREE.Vector3();
    var _q = new THREE.Quaternion(), _s = new THREE.Vector3();
    return {
      update: function (delta, blendshapes, landmarks, matrix4) {
        eyeL.update(delta, blendshapes);
        eyeR.update(delta, blendshapes);
        if (!headBone) return;
        if (landmarks && landmarks[IDX.earL] && landmarks[IDX.earR] && landmarks[IDX.noseTip]) {
          // Faithful upstream path: head centre = midpoint of the ears,
          // forward = noseTip - centre, pole = ear-to-ear direction.
          _earL.set(landmarks[IDX.earL].x, landmarks[IDX.earL].y, landmarks[IDX.earL].z);
          _earR.set(landmarks[IDX.earR].x, landmarks[IDX.earR].y, landmarks[IDX.earR].z);
          _headCenter.subVectors(_earL, _earR).multiplyScalar(0.5).add(_earR);
          _headForward.subVectors(
            new THREE.Vector3(landmarks[IDX.noseTip].x, landmarks[IDX.noseTip].y, landmarks[IDX.noseTip].z),
            _headCenter);
          _headSide.copy(_earL).sub(_earR);
          rootPosition(_headPos, headBone, rig);
          _poleLookAt.copy(_headSide).add(_headPos).applyMatrix4(rig.matrixWorld);
          _faceLookAt.copy(_headForward).add(_headPos).applyMatrix4(rig.matrixWorld);
          lookAt(headBone, _faceLookAt, _poleLookAt, '+x');
        } else if (matrix4) {
          // Documented alternative: MediaPipe facialTransformationMatrixes.
          // The matrix is the face's world transform; apply its rotation to
          // the head bone (position/scale intentionally ignored — the bone
          // keeps its own place in the rig).
          matrix4.decompose(new THREE.Vector3(), _q, _s);
          headBone.quaternion.copy(_q);
        }
        // neither landmarks nor matrix: head bone untouched, eyes still driven.
      }
    };
  }

  return {
    SMOOTHING: SMOOTHING,
    bindShapeKeys: bindShapeKeys,
    bind: bind,
    lookAt: lookAt,
    getBoneByName: getBoneByName,
    rootPosition: rootPosition
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = createAdapter;
} else {
  root.FaceWebGLAdapter = createAdapter;
}
})(typeof self !== 'undefined' ? self : this);
