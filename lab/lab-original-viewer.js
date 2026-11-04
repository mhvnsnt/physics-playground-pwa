/* Physique Lab — LAB: Original Viewer (Prisma-like phone viewer).
 * Public UX patterns only. Do NOT reverse-engineer or copy Prisma 3D
 * proprietary code. This lab is tap / drag to rotate-orbit, pinch or
 * scroll to zoom, model-first, lights on, camera fitted, clip
 * auto-plays on load. It runs inside the Lab tab, on the model
 * already loaded there. It does NOT load a model file itself, does
 * NOT re-export anything, and does NOT claim a GLB is the main rig.
 * Main rig lane is the original .blend (see
 * docs/blender-original-first-pipeline.md). A GLB here is a phone
 * copy only. If a model has no clip, this lab says so plainly and
 * does not pretend a rest T-pose is movement. If a model has no
 * textures in its GLB, it is clay/procedural here, never "textured".
 * This lab never claims the pointer, so OrbitControls owns tap /
 * rotate / pinch. Pause and Reset view are buttons only.
 */
(function () {
  'use strict';
  if (typeof window === 'undefined' || !window.PhysicsLab) return;
  var Lab = window.PhysicsLab;
  var T = null, ctxRef = null, modelRef = null, mixer = null, action = null;
  var playing = true, clipName = null, lightsAdded = false;

  function ensureLights() {
    if (!ctxRef || !ctxRef.scene || !T) return;
    var hasLight = false;
    ctxRef.scene.traverse(function (o) { if (o.isLight) hasLight = true; });
    if (hasLight || lightsAdded) return;
    ctxRef.scene.add(new T.HemisphereLight(0xbfd4ff, 0x1a2030, 0.95));
    var key = new T.DirectionalLight(0xffffff, 1.05);
    key.position.set(3, 6, 4);
    ctxRef.scene.add(key);
    var rim = new T.DirectionalLight(0x58a6ff, 0.5);
    rim.position.set(-4, 3, -3);
    ctxRef.scene.add(rim);
    lightsAdded = true;
  }

  function startClip() {
    if (!T || !ctxRef || !ctxRef.model) return;
    var clips = ctxRef.model.animations || [];
    if (!clips.length || !T.AnimationMixer) { clipName = null; return; }
    try {
      if (mixer) { try { mixer.stopAllAction(); } catch (e) {} }
      mixer = new T.AnimationMixer(ctxRef.model);
      var clip = clips[0];
      clips.forEach(function (c) { if (/Scene/i.test(c.name)) clip = c; });
      clipName = clip.name;
      action = mixer.clipAction(clip);
      action.setLoop(T.LoopRepeat, Infinity);
      if (playing) action.play(); else action.stop();
    } catch (e) { mixer = null; action = null; clipName = null; }
  }

  function status() {
    if (!ctxRef || !ctxRef.model) return 'No model loaded';
    if (!clipName) return 'No clip in this model';
    return playing ? 'Playing' : 'Paused';
  }

  Lab.labs = Lab.labs || {};
  Lab.labs.originalviewer = {
    title: 'Original Viewer',
    enter: function (ctx) {
      ctxRef = ctx || null;
      T = (ctx && ctx.THREE) || (typeof window !== 'undefined' ? window.THREE : null);
      ensureLights();
      if (ctxRef && ctxRef.model) {
        modelRef = ctxRef.model;
        if (ctxRef.frameObject) { try { ctxRef.frameObject(ctxRef.model); } catch (e) {} }
        startClip();
      }
      if (ctxRef && ctxRef.setHint) ctxRef.setHint(ctxRef.model
        ? 'Original viewer: ' + status() + '. Drag to spin, pinch to zoom.'
        : 'Pick a model first, then return to this lab.');
    },
    exit: function () {
      if (mixer) { try { mixer.stopAllAction(); } catch (e) {} }
      mixer = null; action = null; ctxRef = null; modelRef = null;
    },
    update: function (dt) {
      if (ctxRef && ctxRef.model && modelRef !== ctxRef.model) {
        modelRef = ctxRef.model;
        if (ctxRef.frameObject) { try { ctxRef.frameObject(ctxRef.model); } catch (e) {} }
        startClip();
      }
      if (mixer && playing) { try { mixer.update(dt || 0.016); } catch (e) {} }
    },
    onPointerDown: function () { return false; },
    buildControls: function (el) {
      var UI = Lab.ui || {};
      if (UI.note) UI.note(el, 'Original viewer: the loaded model as-is. Drag to spin, pinch to zoom. Clip auto-plays on load; Pause only stops it.');
      function btn(label, onclick) {
        if (UI.button) return UI.button(el, label, onclick);
        var b = document.createElement('button'); b.type = 'button';
        b.className = 'btn lab-btn'; b.textContent = label;
        b.addEventListener('click', function () { onclick(b); });
        el.appendChild(b); return b;
      }
      btn(playing ? 'Pause' : 'Play', function (b) {
        playing = !playing;
        if (action) {
          if (playing) { try { action.play(); } catch (e) {} }
          else { try { action.stop(); } catch (e) {} }
        }
        b.textContent = playing ? 'Pause' : 'Play';
        if (ctxRef && ctxRef.setHint) ctxRef.setHint('Original viewer: ' + status() + '. Drag to spin, pinch to zoom.');
      });
      btn('Reset view', function () {
        if (ctxRef && ctxRef.model && ctxRef.frameObject) {
          try { ctxRef.frameObject(ctxRef.model); } catch (e) {}
        }
      });
    },
    _state: function () {
      return { playing: playing, clip: clipName, status: status(),
               model: ctxRef && ctxRef.modelEntry ? ctxRef.modelEntry.name : null };
    }
  };
})();
