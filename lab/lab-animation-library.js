// Physique Lab — Animation Library browser (lab-animation-library.js)
// Works with ~/workspace/animation-library-work/library.json (schema
// physique-lab.animation-library/1, version 1). The clip data below is a
// copy of that file's counted clips, so this lab file works on its own
// without a fetch. If library.json is ever regenerated, re-copy the
// CLIPS / ZERO_CLIP_CHARACTERS arrays from it — never hand-add a clip.
//
// Honest playback: this file drives a frame-accurate timeline preview
// (frame = elapsed time x measured fps, with real loop rules). It does
// NOT pretend to play the GLB: the model files are local-only and are
// not served from this page. When a GLB is loaded in the Lab viewer,
// call AnimationLibrary.attachViewer(viewer) with an object that has
// play(clip), pause() and seek(frame) — the timeline then drives it.
// Until then the timeline + frame readout IS the preview, and it says so.
(function (global) {
  'use strict';

  var CLIPS = [
    { id: 'laezel_bg3_scene_excerpt', name: 'BG3 Female Rig.001|Scene', character: "Lae'zel", move: 'Embedded scene clip (content not named in the source profile)', source: 'real', frames: 150, fps: 30, duration_s: 5.0, bones: 418, channels: 1251, moving_channels: 58, loopable: true, file: 'real-model-demo-v2/laezel_real.glb', file_bytes: 4756452, loop_note: 'First and last keyframes agree within 0.0025; end velocity ~0. Tiny seam at most on scale channels.' },
    { id: 'kiriko_retarget_v01_spine_stretch', name: 'RETARGETED_v01_kiriko', character: 'Kiriko (original, SultryRenders)', move: 'Spine stretch — forward bend + backward arch (video 1)', source: 'RETARGETED', frames: 432, fps: 15, duration_s: 28.8, bones: 246, channels: 738, moving_channels: 11, loopable: false, file: 'video-mocap/retarget/v01-kiriko-retarget.glb', file_bytes: 42572028, loop_note: 'NOT loop-clean: hips and shins end in a different pose than they start, and end velocity does not match start velocity. Plays once through, then stops.' },
    { id: 'kiriko_authored_idle_60', name: 'AUTHORED_idle_60', character: 'Kiriko (original, SultryRenders)', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 624, channels: 1874, moving_channels: 3, loopable: true, file: 'hold-none-work/phone-glbs/kiriko_phone.glb', file_bytes: 45569364, loop_note: 'First keyframe equals last exactly. Clean loop. Only the root moves (translation 0.06, rotation 0.02) — subtle, not a performance.' },
    { id: 'adri_authored_idle_60', name: 'AUTHORED_idle_60', character: 'Adri', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 727, channels: 2183, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/adri_phone.glb', file_bytes: 85331312, loop_note: 'First keyframe equals last exactly. Clean loop. Root only.' },
    { id: 'astra_authored_idle_60', name: 'AUTHORED_idle_60', character: 'Astra', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 1099, channels: 3299, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/astra_phone.glb', file_bytes: 2566172, loop_note: 'First keyframe equals last exactly. Clean loop. Root only.' },
    { id: 'buildabod_authored_idle_60', name: 'AUTHORED_idle_60', character: 'BuildABod Female', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 174, channels: 524, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/buildabod_phone.glb', file_bytes: 1659664, loop_note: 'First keyframe equals last exactly. Clean loop. Root only.' },
    { id: 'goldenthumbs_authored_idle_60', name: 'AUTHORED_idle_60', character: 'GoldenThumbs Feminine Humanoid Base', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 15, duration_s: 4.0, bones: 706, channels: 2120, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/goldenthumbs_phone.glb', file_bytes: 711760, loop_note: 'First keyframe equals last exactly. Clean loop. Root only. Note: 15 fps, not 24 like the other idles.' },
    { id: 'ann_authored_idle_60', name: 'AUTHORED_idle_60', character: 'Ann', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 485, channels: 1457, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/ann_phone.glb', file_bytes: 35585184, loop_note: 'First keyframe equals last exactly. Clean loop. Root only.' },
    { id: 'rahkasa_authored_idle_60', name: 'AUTHORED_idle_60', character: 'Rahkasa', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 975, channels: 2927, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/rahkasa_phone.glb', file_bytes: 3293976, loop_note: 'First keyframe equals last exactly. Clean loop. Root only.' },
    { id: 'wolf_werewolf_authored_idle_60', name: 'AUTHORED_idle_60', character: 'Wolf (werewolf)', move: 'Idle breathing bob (root only)', source: 'AUTHORED', frames: 60, fps: 24, duration_s: 2.5, bones: 707, channels: 2120, moving_channels: 2, loopable: true, file: 'hold-none-work/phone-glbs/wolf_werewolf_phone.glb', file_bytes: 6650388, loop_note: 'First keyframe equals last exactly. Clean loop. Root only. This idle is NOT jiggle.' }
  ];

  // Characters with zero counted clips. Shown as "no clip yet" — never
  // filled in with an invented clip.
  var ZERO_CLIP_CHARACTERS = [
    { character: 'Jessy 2.0', why: 'Source .blend has 0 actions (verified in Blender 5.2 this job); phone GLB holds only single-key sphere actions.' },
    { character: 'Qhala', why: 'No model file on disk yet.' },
    { character: 'Daldri', why: 'No model file on disk yet.' },
    { character: 'Conduit', why: 'No model file on disk yet.' },
    { character: 'Melanie Hazelton', why: 'No model file on disk yet.' },
    { character: 'Kasumi', why: 'No model file on disk yet.' },
    { character: 'Chun-li Summer', why: 'No model file on disk yet.' },
    { character: 'Studio Female (Blender Studio, realistic)', why: 'Rigified GLB has 0 animations; the phone bob file has no skinned rig.' },
    { character: "Wolf (women's)", why: 'The phone bob file has no skinned rig. Only the werewolf variant has a counted clip.' }
  ];

  var SOURCE_LABEL = {
    real: 'REAL — embedded in the character file',
    RETARGETED: 'RETARGETED — baked from tracked video',
    AUTHORED: 'AUTHORED — small in-house idle'
  };

  function characters() {
    var seen = {}, out = [];
    CLIPS.forEach(function (c) { if (!seen[c.character]) { seen[c.character] = true; out.push(c.character); } });
    ZERO_CLIP_CHARACTERS.forEach(function (z) { if (!seen[z.character]) { seen[z.character] = true; out.push(z.character); } });
    return out.sort();
  }

  function getClip(id) {
    for (var i = 0; i < CLIPS.length; i++) if (CLIPS[i].id === id) return CLIPS[i];
    return null;
  }

  // Search + filter. `opts`: { search, character, source, loopableOnly }.
  // search matches clip name, character, or move (case-insensitive).
  function filterClips(opts) {
    opts = opts || {};
    var q = (opts.search || '').toLowerCase();
    return CLIPS.filter(function (c) {
      if (opts.character && opts.character !== 'all' && c.character !== opts.character) return false;
      if (opts.source && opts.source !== 'all' && c.source !== opts.source) return false;
      if (opts.loopableOnly && !c.loopable) return false;
      if (q && (c.name + ' ' + c.character + ' ' + c.move).toLowerCase().indexOf(q) === -1) return false;
      return true;
    });
  }

  function filterZeroClipCharacters(opts) {
    opts = opts || {};
    var q = (opts.search || '').toLowerCase();
    return ZERO_CLIP_CHARACTERS.filter(function (z) {
      if (opts.character && opts.character !== 'all' && z.character !== opts.character) return false;
      if (opts.source && opts.source !== 'all') return false; // no-clip rows have no source
      if (q && z.character.toLowerCase().indexOf(q) === -1) return false;
      return true;
    });
  }

  // ---- Timeline playback (frame-accurate, real loop rules) ----
  var state = {
    clip: null, playing: false, loop: true, startedAt: 0, pausedAt: 0,
    raf: 0, onTick: null, viewer: null
  };

  function frameAt(clip, elapsed_s) {
    // Frame number within the clip for a given elapsed time.
    // Loopable clips wrap; non-loopable clips clamp at the last frame.
    var total = clip.duration_s;
    var t = elapsed_s;
    if (state.loop && clip.loopable) t = t % total;
    else if (t >= total) t = total;
    return { time_s: t, frame: Math.min(clip.frames, Math.floor(t * clip.fps) + 1) };
  }

  function tick(now) {
    if (!state.playing || !state.clip) return;
    var elapsed = state.pausedAt + (now - state.startedAt) / 1000;
    var pos = frameAt(state.clip, elapsed);
    if (state.viewer && state.viewer.seek) { try { state.viewer.seek(pos.frame); } catch (e) { /* viewer optional */ } }
    if (state.onTick) state.onTick(state.clip, pos, state.playing);
    // Non-loopable clip, or looping switched off: stop at the end.
    if ((!state.loop || !state.clip.loopable) && elapsed >= state.clip.duration_s) {
      pauseClip();
      if (state.onTick) state.onTick(state.clip, frameAt(state.clip, state.clip.duration_s), false);
      return;
    }
    state.raf = requestAnimationFrame(tick);
  }

  function playClip(id) {
    var clip = typeof id === 'string' ? getClip(id) : id;
    if (!clip) return false;
    if (state.clip && state.clip.id === clip.id && state.playing) return true;
    state.clip = clip;
    state.playing = true;
    state.startedAt = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    state.pausedAt = 0;
    if (state.viewer && state.viewer.play) { try { state.viewer.play(clip); } catch (e) { /* viewer optional */ } }
    if (typeof requestAnimationFrame !== 'undefined') {
      cancelAnimationFrame(state.raf);
      state.raf = requestAnimationFrame(tick);
    }
    return true;
  }

  function pauseClip() {
    if (!state.playing || !state.clip) return false;
    var now = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    state.pausedAt += (now - state.startedAt) / 1000;
    state.playing = false;
    if (typeof cancelAnimationFrame !== 'undefined') cancelAnimationFrame(state.raf);
    if (state.viewer && state.viewer.pause) { try { state.viewer.pause(); } catch (e) { /* viewer optional */ } }
    return true;
  }

  function togglePlay(id) {
    if (state.clip && state.clip.id === id && state.playing) return pauseClip();
    return playClip(id);
  }

  function setLoop(on) { state.loop = !!on; return state.loop; }
  function attachViewer(viewer) { state.viewer = viewer || null; }

  function fmtBytes(n) {
    if (n >= 1048576) return (n / 1048576).toFixed(1) + ' MB';
    return Math.round(n / 1024) + ' KB';
  }

  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // ---- Browser screen rendering ----
  // mount(container, opts): builds search + character filter + source
  // filter + loop toggle + clip cards + "no clip yet" cards. Re-rendering
  // on every keystroke keeps search/filter live. No clip is ever invented:
  // the zero-clip section is rendered from ZERO_CLIP_CHARACTERS.
  function mount(container, opts) {
    if (!container) return false;
    var filters = { search: '', character: 'all', source: 'all', loopableOnly: false };
    var charOptions = '<option value="all">All characters</option>' +
      characters().map(function (c) { return '<option value="' + esc(c) + '">' + esc(c) + '</option>'; }).join('');

    function cardHTML(c) {
      var isCurrent = state.clip && state.clip.id === c.id;
      var btn = isCurrent && state.playing ? 'Pause' : 'Play';
      var loopTag = c.loopable ? 'loops cleanly' : 'does NOT loop — plays once';
      return '<article data-clip="' + esc(c.id) + '" style="border:1px solid #444;padding:12px;margin:8px 0;border-radius:8px">' +
        '<h3 style="margin:0 0 4px">' + esc(c.character) + ' — ' + esc(c.move) + '</h3>' +
        '<p style="margin:0 0 4px"><span style="border:1px solid #888;border-radius:12px;padding:2px 8px">' + esc(SOURCE_LABEL[c.source] || c.source) + '</span> ' +
        '<span>' + esc(loopTag) + '</span></p>' +
        '<p style="margin:0 0 4px">Clip: ' + esc(c.name) + ' · ' + c.frames + ' frames · ' + c.fps + ' fps · ' + c.duration_s.toFixed(2) + ' s · ' + c.bones + ' bones · ' + c.channels + ' channels · ' + c.moving_channels + ' moving · ' + fmtBytes(c.file_bytes) + '</p>' +
        '<p style="margin:0 0 8px;font-size:0.9em;color:#bbb">' + esc(c.loop_note) + '<br>File (local only, not served): ' + esc(c.file) + '</p>' +
        '<button data-play="' + esc(c.id) + '">' + btn + '</button> ' +
        '<span data-status="' + esc(c.id) + '">' + (isCurrent ? 'Ready — timeline preview running. GLB playback needs the Lab viewer.' : '') + '</span>' +
        '<div style="height:8px;background:#222;border-radius:4px;margin-top:8px"><div data-bar="' + esc(c.id) + '" style="height:8px;width:0%;background:#7fb069;border-radius:4px"></div></div>' +
        '<div data-readout="' + esc(c.id) + '" style="font-size:0.9em"></div>' +
        '</article>';
    }

    function render() {
      var clips = filterClips(filters);
      var zeros = filterZeroClipCharacters(filters);
      var zeroHTML = zeros.map(function (z) {
        return '<article style="border:1px dashed #666;padding:12px;margin:8px 0;border-radius:8px">' +
          '<h3 style="margin:0 0 4px">' + esc(z.character) + '</h3>' +
          '<p style="margin:0">no clip yet — ' + esc(z.why) + '</p></article>';
      }).join('');
      container.innerHTML =
        '<div style="max-width:760px;margin:0 auto;font-family:system-ui,sans-serif">' +
        '<h2>Animation Library</h2>' +
        '<p style="color:#bbb">10 real clips on disk. Search and filters below work on real data only — characters with nothing get a plain “no clip yet” card, never an invented clip.</p>' +
        '<p style="color:#bbb">Timeline preview: Play drives the frame counter from the clip’s measured fps. The GLB itself plays in the Lab viewer once its local file is loaded (model files are local-only).</p>' +
        '<label>Search <input data-role="search" type="search" placeholder="Search clips, characters, moves…" style="width:100%;padding:8px"></label>' +
        '<div style="display:flex;gap:8px;flex-wrap:wrap;margin:8px 0">' +
        '<label>Character <select data-role="character">' + charOptions + '</select></label>' +
        '<label>Source <select data-role="source"><option value="all">All sources</option><option value="real">REAL</option><option value="RETARGETED">RETARGETED</option><option value="AUTHORED">AUTHORED</option></select></label>' +
        '<label><input data-role="loopableOnly" type="checkbox"> Loopable only</label>' +
        '<label><input data-role="loop" type="checkbox" checked> Loop playback</label>' +
        '</div>' +
        '<p data-role="count"></p>' +
        '<section data-role="clips">' + (clips.length ? clips.map(cardHTML).join('') : '<p>No clips match those filters.</p>') + '</section>' +
        '<h3>Characters with no clip yet</h3>' +
        '<section data-role="zeros">' + (zeroHTML || '<p>Every character in this filter has a clip.</p>') + '</section>' +
        '</div>';
      var countEl = container.querySelector('[data-role="count"]');
      if (countEl) countEl.textContent = clips.length + ' clip(s) shown · ' + zeros.length + ' character(s) with no clip yet in this filter · ' + CLIPS.length + ' counted clips total.';
      var searchEl = container.querySelector('[data-role="search"]');
      searchEl.value = filters.search;
      searchEl.addEventListener('input', function () { filters.search = searchEl.value; render(); });
      var charEl = container.querySelector('[data-role="character"]');
      charEl.value = filters.character;
      charEl.addEventListener('change', function () { filters.character = charEl.value; render(); });
      var srcEl = container.querySelector('[data-role="source"]');
      srcEl.value = filters.source;
      srcEl.addEventListener('change', function () { filters.source = srcEl.value; render(); });
      var loopOnlyEl = container.querySelector('[data-role="loopableOnly"]');
      loopOnlyEl.checked = filters.loopableOnly;
      loopOnlyEl.addEventListener('change', function () { filters.loopableOnly = loopOnlyEl.checked; render(); });
      var loopEl = container.querySelector('[data-role="loop"]');
      loopEl.checked = state.loop;
      loopEl.addEventListener('change', function () { setLoop(loopEl.checked); });
      container.querySelectorAll('[data-play]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var id = btn.getAttribute('data-play');
          togglePlay(id);
          render();
        });
      });
      // Live readout for the playing clip.
      state.onTick = function (clip, pos, playing) {
        var bar = container.querySelector('[data-bar="' + clip.id + '"]');
        var read = container.querySelector('[data-readout="' + clip.id + '"]');
        var status = container.querySelector('[data-status="' + clip.id + '"]');
        if (bar) bar.style.width = ((pos.time_s / clip.duration_s) * 100).toFixed(1) + '%';
        if (read) read.textContent = 'Frame ' + pos.frame + ' / ' + clip.frames + ' · ' + pos.time_s.toFixed(2) + ' s / ' + clip.duration_s.toFixed(2) + ' s · ' + (playing ? 'playing' : (pos.time_s >= clip.duration_s ? 'ended — not loopable, or looping off' : 'paused')) + (clip.loopable ? '' : ' · this clip does not loop');
        if (status) status.textContent = playing ? 'Timeline preview running.' : '';
      };
    }
    render();
    return true;
  }

  global.AnimationLibrary = {
    clips: CLIPS, zeroClipCharacters: ZERO_CLIP_CHARACTERS, sourceLabels: SOURCE_LABEL,
    characters: characters, getClip: getClip, filterClips: filterClips,
    filterZeroClipCharacters: filterZeroClipCharacters,
    playClip: playClip, pauseClip: pauseClip, togglePlay: togglePlay,
    setLoop: setLoop, attachViewer: attachViewer, frameAt: frameAt, mount: mount,
    state: state
  };

  // Auto-mount if a container with this id exists on the page.
  if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', function () {
      var el = document.getElementById('animation-library');
      if (el) mount(el);
    });
  }
})(typeof window !== 'undefined' ? window : globalThis);
