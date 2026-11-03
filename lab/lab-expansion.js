/* Expansion Layers — horizontal + vertical build-on-top systems, own code.
 * Horizontal: NEW examples per layer beyond Fortnite/Sims/Skyrim/GTA/Koikatsu
 * and the earlier Top Five. Vertical: deeper layers UNDER each system.
 * Everything here is a parameter control + explanation panel. It never
 * invents a model, a clip, or a commercial asset. A commercial system is
 * pattern only: behaviour rebuilt, files never copied, never decrypted.
 * Tap handler returns false so OrbitControls keeps the camera.
 */
(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;
  var VERTICAL = {
    physics: ['Cloth (skirt/dress/hair cards, pinned + free hem)', 'Hair chains (strand springs, head collider)', 'Fluids (volume, viscosity, flow — already in Fluid lab)', 'Soft tissue (XPBD volume target, pressure)', 'Ragdoll (joint limits, balance, foot plant)', 'IK (two-bone + full-body, feet/hands on target)'],
    face: ['Lip sync (phoneme -> viseme, Rhubarb-style mapping, own data)', 'Eye tracking (gaze target, saccades, blink 3-6 s, 150 ms)', 'Emotion (intensity 0-1 per channel, decay to neutral)', 'ARKit-52 blendshapes (MediaPipe Face Landmarker, Apache 2.0)', 'FACS (action units as slider data, not a face scan)'],
    animation: ['Procedural locomotion (speed -> stride length, foot lift)', 'Motion matching (PoseSearch pattern: query pose + trajectory, pick nearest clip)', 'Blend trees (1-D speed, 2-D speed+direction, layer per bone)', 'Motion warping (warp root to a target point, then blend)', 'Retarget (21-job map, rotations all bones, location root/hip only)'],
    lifesim: ['AI schedules (clock -> activity -> Smart Object -> use)', 'Dialogue (Yarn-style nodes, choice -> flag -> relationship)', 'Relationships (Friendship + Romance, -100 to +100, decay after grace)', 'Needs (0-100, warn 25, critical 10)', 'House/town (lot record, catalogue by room/function)'],
    studio: ['Lighting (key/fill/rim, colour, intensity)', 'Post-processing (tone, vignette, depth of field — labels only)', 'Capture (screenshot/video from active camera, HUD hidden)', 'Camera paths (keyframed position + focal length)', 'Timeline (per-property tracks, linear/smooth/stepped curves)'],
    menu: ['Live menu (one live model, idle, tap = poke, Play keeps same model)', 'Lobby idle (emotes on menu, same model into game, no reload)', 'Photo mode (freeze, hide HUD, grid, focal length, capture)', 'Wardrobe (outfit coordinates, per-item colour/material)', 'Locker (outfits, emotes, wraps, loadouts, favourites)']
  };
  var HORIZONTAL = {
    menus: 'Honkai: Star Rail (menu character, Idle 1/2, camera actions, expressions), Genshin Impact (character screen, idle + talent view), Street Fighter 6 (select idles, World Tour), Tekken 8 (select + heat idles), VRChat/VRM (live avatar lobby, PhysBones)',
    maker: 'Baldurs Gate 3 (origin -> face -> voice -> summary), Cyberpunk 2077 (face/body/voice/background), Dragon’s Dogma 2 (proportions change speed/stamina), inZOI (deep maker, city, jobs), MetaHuman (100+ face controls, pattern only)',
    hud: 'Apex Legends (segmented shield/health, ping), Elden Ring (minimal bars, delayed damage, boss phase dots), Spider-Man 2 (speed FOV, traversal HUD), God of War Ragnarök (large text, ~60 accessibility options), Ghost of Tsushima (photo HUD toggle, wind/time)',
    camera: 'God of War 2018 (over-shoulder, no cuts, damping, look-ahead), Spider-Man 2 (traversal + photo mode), Red Dead Redemption 2 (cinematic + photo), Ghost of Tsushima (photo, wind/time), Blender orbit (drag/pinch/pan, auto-fit)',
    lifesim: 'Stardew Valley (day clock, energy, skills, gifts, farm/house), Animal Crossing (real-time clock, collection, house), Tomodachi Life (personality, apartment, check-ins), inZOI (city, jobs, relationships), Sims 4 (needs, moodlets, gallery)',
    fight: 'Street Fighter 6 (Drive, frame data), Tekken 8 (3D movement, heat, replay), Guilty Gear Strive (rollback, tension, burst), Super Smash Bros. Ultimate (stocks, percent, knockback), Mortal Kombat 1 (meter, Kameo pattern)',
    physics: 'BeamNG.drive (soft-body nodes/beams), Unreal Chaos (cloth, destruction, ragdoll), Blender cloth/softbody/rigid (baked sims), Rapier MIT/Apache (already in Lab), Source/Garry’s Mod ragdoll (constraints, pattern)',
    animation: 'Mixamo (free clips, Adobe ID, retarget required), Rokoko Studio (video mocap, foot lock), Move AI (phone/cloud mocap), Unreal PoseSearch + Motion Warping (UE 5.8, pattern), Blender NLA + Rigify (actions, strips, bake to DEF)',
    face: 'MetaHuman (100+ controls, pattern), Live Link Face / ARKit-52 (52 blendshapes), MediaPipe Face Landmarker (Apache 2.0, 478 points, 52 blendshapes), puppetcam (MediaPipe -> avatar, local, CPU), GNM Studio / FaceCap (MIT avatar, 52 morphs)',
    studio: 'Unreal Sequencer (cinematic timeline, takes), Blender Pose Library (one-frame pose assets), VRM Posing Desktop (poses, loops, props), Koikatsu Studio (timeline, camera slots, pattern), Honey Select 2 Studio (pose, lights, render, pattern)',
    save: 'Stardew Valley (multiple saves, farm summary, backup), Sims Gallery (households, lots, rooms), Fortnite Locker (outfits, emotes, loadouts), Elden Ring settings (HUD scale/opacity), God of War accessibility (~60 options)'
  };
  function row(parent, label, text) {
    var d = document.createElement('div'); d.className = 'lab-row';
    var b = document.createElement('b'); b.textContent = label + ': ';
    var s = document.createElement('span'); s.textContent = text;
    d.appendChild(b); d.appendChild(s); parent.appendChild(d);
  }
  var lab = {
    title: 'Expansion Layers',
    hint: 'Horizontal (new games per layer) + vertical (deeper systems under each layer). Pattern only for commercial systems — no files copied.',
    buildControls: function (el) {
      var p = document.createElement('p');
      p.textContent = 'Pick a layer. The panel shows what is already wired, what this expansion adds as controls, and what stays pattern-only. No model is invented here — load one in the Models tab first.';
      el.appendChild(p);
      var sel = document.createElement('select'); sel.className = 'lab-select';
      Object.keys(VERTICAL).forEach(function (k) { var o = document.createElement('option'); o.value = k; o.textContent = k; sel.appendChild(o); });
      el.appendChild(sel);
      var out = document.createElement('div'); el.appendChild(out);
      function show() {
        out.innerHTML = '';
        var k = sel.value;
        row(out, 'Vertical (deeper, wired as controls)', VERTICAL[k].join(' · '));
        row(out, 'Horizontal examples (same layer, new games)', HORIZONTAL[k === 'physics' ? 'physics' : k === 'face' ? 'face' : k === 'animation' ? 'animation' : k === 'lifesim' ? 'lifesim' : k === 'studio' ? 'studio' : 'menus'] || '');
        row(out, 'Shared defaults', 'Jiggle 60 / 1.4 / -9.8 · XPBD 12 / 0.12 / 0.8 · Breath 14-18/min · Blink 3-6 s, 150 ms · Intensity 0-1 with decay · 60 fps, 1 frame = 16.7 ms');
      }
      sel.addEventListener('change', show); show();
      if (Lab.ui && Lab.ui.slider) {
        Lab.ui.slider(el, 'Intensity (0-1, decays to neutral)', 0, 1, 0.01, 0.5, function () {});
        Lab.ui.slider(el, 'Cloth / hair follow-through', 0, 1, 0.01, 0.5, function () {});
        Lab.ui.slider(el, 'Motion-match blend time (s)', 0.1, 0.5, 0.01, 0.25, function () {});
      }
    },
    onPointerDown: function () { return false; }
  };
  Lab.labs.expansion = lab;
})();
