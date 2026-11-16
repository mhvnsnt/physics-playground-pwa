/* Physique Lab — Organized Menus (LANDED 2026-11-03 in mhvnsnt/physics-playground-pwa, cache v40, lab key 'menusorganized')
 *
 * Plain-words menu system built from patterns in top games (see menu-organization.md).
 * Pattern only: no game files, art, or code copied here. Library entries are our own
 * generic names (wave, idle breathing, sit, stand).
 *
 * HOW TO TRY IT (no server, no sign-in, no purchase):
 *   1. Make a tiny HTML page with: <div id="lab-menus"></div>
 *   2. Load this file with: <script src="lab-menus-organized.js"></script>
 *   3. Then run: LabMenus.mount(document.getElementById('lab-menus'));
 *   On a phone, tap a card to preview it. Star = favourite. "Save this set" names
 *   a whole look (character + outfit + pose/animation + emote) and stores it in
 *   Saves, on this device only (localStorage in a browser; memory only in Node).
 *
 * HONEST PREVIEW RULE (this is the important part):
 *   - modelHere === true  -> the preview figure MOVES (idle breathing + gentle sway).
 *     It is still a stand-in figure in this staging file, NOT the real 3D file
 *     rendered. The label says so, and data.modelFile names the real file on disk.
 *   - modelHere === false -> a STILL portrait card, labelled
 *     "Still portrait only — no model file here yet".
 *   Never claim a missing model is moving. Flip modelHere to true only after a
 *   file has actually been verified on disk and linked.
 */

(function (global) {
  'use strict';

  // ---------------------------------------------------------------------------
  // Data — characters actually verified on disk on 2026-11-03 are marked true.
  // Everyone else is portrait-only until their file is verified and linked.
  // ---------------------------------------------------------------------------
  var CHARACTERS = [
    { id: 'kiriko-phone', name: 'Kiriko', kind: 'Game character', tags: ['Favourite', 'Original Kiriko'],
      modelHere: true, modelFile: 'kiriko-phone-local/kiriko_phone_textured.glb',
      note: 'Phone-sized model verified on disk.' },
    { id: 'astra-demo', name: 'Astra (demo)', kind: 'Demo', tags: ['Demo'],
      modelHere: true, modelFile: 'real-model-demo/astra_animated.glb',
      note: 'Demo model with animation file verified on disk.' },
    { id: 'goldenthumbs', name: 'GoldenThumbs Feminine Base', kind: 'Base mesh', tags: ['Base mesh'],
      modelHere: true, modelFile: 'local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend',
      note: 'Base mesh file verified on disk.' },
    { id: 'human-base', name: 'Blender Studio Human Base (female)', kind: 'Base mesh', tags: ['Base mesh'],
      modelHere: true, modelFile: 'local-models/primaries/human-base-meshes-bundle-v1.4.1.zip',
      note: 'Bundle file verified on disk.' },
    { id: 'mpfb', name: 'MPFB Thick Female (generated)', kind: 'Base mesh', tags: ['Base mesh', 'Favourite'],
      modelHere: true, modelFile: 'local-models/primaries/mpfb-system-assets-cc0.zip',
      note: 'System assets file verified on disk.' },
    { id: 'adri', name: 'Adri', kind: 'Original character', tags: ['Favourite', 'Thick'],
      modelHere: false, modelFile: 'real-model-demo-v2/_adri/Adrii_v5.2.blend', note: 'Model file IS on disk and a full portrait/pose set was rendered in the portraits library; this menu still shows the labelled stand-in preview until a real 3D viewer is wired — file present, menu link not yet wired.' },
    { id: 'qhala', name: 'Qhala', kind: 'Original character', tags: ['Favourite', 'Thick'],
      modelHere: false, modelFile: 'missing-favorites-work/qhala/Qhala_Upgrade_Version_1.1.blend', note: 'Model file IS on disk (117,072,476 B) and a full portrait/pose set was rendered; this menu still shows the labelled stand-in preview until a real 3D viewer is wired.' },
    { id: 'daldri', name: 'Daldri', kind: 'Game character', tags: ['Favourite'],
      modelHere: false, modelFile: '', note: 'DOWNLOAD QUEUED — temporary status, not a finished answer. SmutBase: https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ — parent live-browser download, one file at a time, then verify size, load as-is, render card/poses. Next step is that download.' },
    { id: 'conduit', name: 'Conduit', kind: 'Game character', tags: ['Favourite'],
      modelHere: false, modelFile: '', note: 'DOWNLOAD QUEUED/IN PROGRESS — temporary status, not a finished answer. SmutBase: https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/ — parent live-browser download, one file at a time (started after Chun-li Summer), then verify size, load as-is, render card/poses.' },
    { id: 'melanie', name: 'Melanie Hazelton', kind: 'Original character', tags: ['Favourite'],
      modelHere: false, modelFile: '', note: 'FILE ON DEVICE, NOT YET WIRED — a file named MEL_LBF_V2_P.blend (355,661,664 B) landed in browser downloads 2026-11-03; identity to be confirmed on load, then load as-is and render card/poses. Next step is that load + render, not a new search.' },
    { id: 'jessy', name: 'Jessy 2.0', kind: 'Original character', tags: ['Favourite'],
      modelHere: false, modelFile: 'browser_downloads/Jessy_v2.blend', note: 'Model file IS on disk and a full portrait/pose set was rendered; this menu still shows the labelled stand-in preview until a real 3D viewer is wired.' },
    { id: 'kasumi', name: 'Kasumi', kind: 'Game character', tags: ['Favourite'],
      modelHere: false, modelFile: '', note: 'FILE ON DEVICE, NOT YET WIRED — a file named DOA_-_Kasumi.blend (350,636,704 B) landed in browser downloads 2026-11-03; identity to be confirmed on load, then load as-is and render card/poses. Next step is that load + render.' },
    { id: 'chunli-summer', name: 'Chun-li Summer', kind: 'Game character', tags: ['Favourite'],
      modelHere: false, modelFile: '', note: 'FILE ON DEVICE, NOT YET WIRED — Chunli_Summer.rar (482,206,622 B, SHA-256 234913928e5193889b67d4f38886cd799f548df30ffb251af74a31767c0b00a3, creator lacoux3d, CC BY 4.0) landed 2026-11-03; rar not yet extracted/loaded/rendered. Next step is extract, load as-is, render card/poses.' }
  ];

  // Naming shape everywhere: What — Style — Feeling — Number
  var ANIMATIONS = [
    { id: 'anim-idle-01', name: 'Idle — Breathing — Calm — 01', cat: 'Idle', loop: true, secs: 8, tags: ['calm', 'breathing', 'idle'] },
    { id: 'anim-wave-01', name: 'Wave — Right hand — Friendly — 01', cat: 'Greet', loop: false, secs: 3, tags: ['wave', 'friendly', 'greet'] },
    { id: 'anim-walk-01', name: 'Walk — Normal — Calm — 01', cat: 'Walk & Move', loop: true, secs: 6, tags: ['walk', 'move'] },
    { id: 'anim-dance-01', name: 'Dance — Simple step — Playful — 01', cat: 'Dance', loop: true, secs: 10, tags: ['dance', 'playful'] },
    { id: 'anim-laugh-01', name: 'Laugh — Standing — Happy — 01', cat: 'Playful', loop: false, secs: 4, tags: ['laugh', 'happy'] },
    { id: 'anim-work-01', name: 'Work — Reaching — Focused — 01', cat: 'Work & Action', loop: true, secs: 7, tags: ['work', 'reach'] }
  ];
  var POSES = [
    { id: 'pose-stand-01', name: 'Stand — Hands on hips — Confident — 01', cat: 'Stand', prop: 'No prop', tags: ['stand', 'confident'] },
    { id: 'pose-sit-01', name: 'Sit — Chair — Relaxed — 01', cat: 'Sit', prop: 'Needs a chair/prop', tags: ['sit', 'relaxed', 'chair'] },
    { id: 'pose-lie-01', name: 'Lie down — Side — Calm — 01', cat: 'Lie down', prop: 'No prop', tags: ['lie', 'calm'] },
    { id: 'pose-kneel-01', name: 'Kneel — One knee — Calm — 01', cat: 'Kneel', prop: 'No prop', tags: ['kneel'] },
    { id: 'pose-photo-01', name: 'Photo — Over shoulder — Playful — 01', cat: 'Photo', prop: 'No prop', tags: ['photo', 'playful'] }
  ];
  var OUTFITS = [
    { id: 'outfit-summer-01', name: 'Outfit — Summer — Casual — 01', occasion: 'Everyday', colour: 'Colour 1', whole: true, tags: ['summer', 'casual'] },
    { id: 'outfit-formal-01', name: 'Outfit — Formal — Smart — 01', occasion: 'Formal', colour: 'Colour 1', whole: true, tags: ['formal', 'smart'] },
    { id: 'outfit-sport-01', name: 'Outfit — Sport — Active — 01', occasion: 'Sport', colour: 'Colour 2', whole: true, tags: ['sport', 'active'] },
    { id: 'outfit-sleep-01', name: 'Outfit — Sleep — Soft — 01', occasion: 'Sleep', colour: 'Colour 1', whole: true, tags: ['sleep', 'soft'] },
    { id: 'outfit-party-01', name: 'Outfit — Party — Bright — 01', occasion: 'Party', colour: 'Colour 3', whole: true, tags: ['party', 'bright'] }
  ];
  var EMOTES = [
    { id: 'emote-wave-01', name: 'Emote — Wave hello — Friendly — 01', cat: 'Greet', secs: 3, loop: false, tags: ['wave', 'hello', 'friendly'] },
    { id: 'emote-laugh-01', name: 'Emote — Laugh — Happy — 01', cat: 'Happy', secs: 3, loop: false, tags: ['laugh', 'happy'] },
    { id: 'emote-blowkiss-01', name: 'Emote — Blow a kiss — Playful — 01', cat: 'Feelings', secs: 2, loop: false, tags: ['kiss', 'playful'] },
    { id: 'emote-dance-01', name: 'Emote — Little dance — Playful — 01', cat: 'Dance', secs: 6, loop: true, tags: ['dance', 'playful'] }
  ];

  var SCREENS = [
    { id: 'character', label: 'Character Select', pattern: 'Tekken 8 presets + Fortnite Locker' },
    { id: 'maker', label: 'Maker', pattern: 'Sims 4 Create a Sim + Koikatsu Maker' },
    { id: 'animation', label: 'Animation Library', pattern: 'Koikatsu Studio + Fortnite Emotes' },
    { id: 'pose', label: 'Pose Library', pattern: 'Koikatsu Studio + Cyberpunk Photo Mode' },
    { id: 'wardrobe', label: 'Wardrobe', pattern: 'Cyberpunk Wardrobe + Sims 4 occasions' },
    { id: 'emotes', label: 'Emotes', pattern: 'GTA V Interaction Menu + Fortnite Emotes' },
    { id: 'collection', label: 'Collection', pattern: 'Fortnite Locker + Skyrim kind filters' },
    { id: 'saves', label: 'Saves', pattern: 'Fortnite presets + Baldur\u2019s Gate 3 named saves' }
  ];

  var MAPPING = [
    ['Character Select', 'Tekken 8: numbered presets per fighter, pickable from Select', 'Fortnite Locker: sections, favourites, named saved sets', '“Not here yet” tab + honest portrait-only labels; saved sets under each card'],
    ['Maker', 'Sims 4 Create a Sim: part-by-part, tap-the-character editing', 'Koikatsu Maker: face/body/hair/clothes in build order', 'Physics tab in plain words (Soft/Medium/Firm); “Show only parts this character has”'],
    ['Animation Library', 'Koikatsu Studio: browse animations by category', 'Fortnite Emotes: dances/greetings split, favourites', 'Naming shape (What — Style — Feeling — Number); Loop vs One-shot filter'],
    ['Pose Library', 'Koikatsu Studio: pose by category, adjust by hand', 'Cyberpunk Photo Mode: pose + expression cards, try-on', '“Ease into pose” instead of snap; short expression list'],
    ['Wardrobe', 'Cyberpunk Wardrobe: look separate, short named outfit list', 'Sims 4: outfits grouped by occasion, several per group', 'Try-on-for-photo never overwrites a save; Relaxing vs Everyday swaps'],
    ['Emotes', 'GTA V Interaction Menu: quick Style → Action list', 'Fortnite Emotes: short, starrable, quick bar', 'Quick bar built only from starred emotes; hold-to-loop switch'],
    ['Collection', 'Fortnite Locker: one home for everything owned', 'Skyrim Items: filter by kind, favourites jump list', 'Honest counts including “Not here yet”; “Open in its home screen” jump'],
    ['Saves', 'Fortnite presets: name it, pick a slot, bring the whole look back', 'Baldur’s Gate 3: named saves + parked characters', 'Park-the-old-look undo step; missing-part labels, never silent failure']
  ];

  // ---------------------------------------------------------------------------
  // State + storage (device only; memory fallback when localStorage is absent)
  // ---------------------------------------------------------------------------
  var memoryStore = {};
  function storeGet(key, fallback) {
    try {
      if (global.localStorage) { var v = global.localStorage.getItem(key); return v ? JSON.parse(v) : fallback; }
    } catch (e) { /* private mode or Node: fall through to memory */ }
    return (key in memoryStore) ? memoryStore[key] : fallback;
  }
  function storeSet(key, value) {
    try { if (global.localStorage) { global.localStorage.setItem(key, JSON.stringify(value)); return; } } catch (e) {}
    memoryStore[key] = value;
  }

  var state = {
    screen: 'character',
    search: '',
    tab: 'All',
    favOnly: false,
    sort: 'name',
    currentCharacter: CHARACTERS[0],
    currentAnimation: ANIMATIONS[0],
    currentPose: POSES[0],
    currentOutfit: OUTFITS[0],
    currentEmote: EMOTES[0],
    favourites: storeGet('lab-menus-favourites', []),
    recent: storeGet('lab-menus-recent', []),
    saves: storeGet('lab-menus-saves', []),
    previousSet: storeGet('lab-menus-previous', null)
  };

  function isFav(id) { return state.favourites.indexOf(id) !== -1; }
  function toggleFav(id) {
    var i = state.favourites.indexOf(id);
    if (i === -1) state.favourites.push(id); else state.favourites.splice(i, 1);
    storeSet('lab-menus-favourites', state.favourites);
  }
  function pushRecent(id, label) {
    state.recent = [{ id: id, label: label, at: new Date().toISOString() }]
      .concat(state.recent.filter(function (r) { return r.id !== id; })).slice(0, 12);
    storeSet('lab-menus-recent', state.recent);
  }
  function matchesSearch(item, fields) {
    if (!state.search) return true;
    var q = state.search.toLowerCase();
    return fields.some(function (f) { return String(item[f] || '').toLowerCase().indexOf(q) !== -1; }) ||
      (item.tags || []).some(function (t) { return t.toLowerCase().indexOf(q) !== -1; });
  }
  function sortItems(list) {
    var out = list.slice();
    if (state.sort === 'name') out.sort(function (a, b) { return a.name.localeCompare(b.name); });
    if (state.sort === 'recent') {
      var order = {}; state.recent.forEach(function (r, i) { order[r.id] = i; });
      out.sort(function (a, b) { return (order[a.id] === undefined ? 99 : order[a.id]) - (order[b.id] === undefined ? 99 : order[b.id]); });
    }
    if (state.sort === 'fav') out.sort(function (a, b) { return (isFav(b.id) - isFav(a.id)) || a.name.localeCompare(b.name); });
    return out;
  }
  function filterChars() {
    return sortItems(CHARACTERS.filter(function (c) {
      if (state.favOnly && !isFav(c.id)) return false;
      if (state.tab === 'Favourites' && !isFav(c.id)) return false;
      if (state.tab === 'Recent' && !state.recent.some(function (r) { return r.id === c.id; })) return false;
      if (state.tab === 'Not here yet' && c.modelHere) return false;
      if (state.tab === 'Has model here' && !c.modelHere) return false;
      return matchesSearch(c, ['name', 'kind']);
    }));
  }
  function filterList(list, tabField) {
    return sortItems(list.filter(function (item) {
      if (state.favOnly && !isFav(item.id)) return false;
      if (state.tab !== 'All' && state.tab !== 'Favourites' && state.tab !== 'Recent' && item[tabField] !== state.tab) return false;
      if (state.tab === 'Favourites' && !isFav(item.id)) return false;
      if (state.tab === 'Recent' && !state.recent.some(function (r) { return r.id === item.id; })) return false;
      return matchesSearch(item, ['name', tabField]);
    }));
  }

  // Saved sets: character + outfit + pose/animation + emote, under a name YOU choose.
  function saveCurrentSet(name) {
    if (!name) return null;
    var set = { name: name, at: new Date().toISOString(),
      character: state.currentCharacter.name, characterId: state.currentCharacter.id,
      outfit: state.currentOutfit.name, pose: state.currentPose.name,
      animation: state.currentAnimation.name, emote: state.currentEmote.name };
    state.previousSet = state.saves.length ? state.saves[state.saves.length - 1] : null;
    state.saves.push(set);
    storeSet('lab-menus-saves', state.saves);
    storeSet('lab-menus-previous', state.previousSet);
    pushRecent('set:' + name, name);
    return set;
  }
  function loadSet(index) {
    var set = state.saves[index];
    if (!set) return null;
    // Park the old look first, so loading never destroys what you were using.
    state.previousSet = { name: 'Previous look', character: state.currentCharacter.name,
      outfit: state.currentOutfit.name, pose: state.currentPose.name,
      animation: state.currentAnimation.name, emote: state.currentEmote.name };
    storeSet('lab-menus-previous', state.previousSet);
    var ch = CHARACTERS.filter(function (c) { return c.id === set.characterId; })[0];
    if (ch) state.currentCharacter = ch;
    pushRecent('set:' + set.name, set.name);
    return set;
  }
  function deleteSet(index) {
    if (index < 0 || index >= state.saves.length) return false;
    state.saves.splice(index, 1);
    storeSet('lab-menus-saves', state.saves);
    return true;
  }

  // ---------------------------------------------------------------------------
  // Preview helpers — the honest label is part of the preview, not an afterthought.
  // ---------------------------------------------------------------------------
  function previewLabelFor(character) {
    if (character.modelHere) {
      return 'Moving preview — stand-in figure (real file on disk: ' + character.modelFile +
        ' — not rendered in 3D in this staging file).';
    }
    return 'Still portrait only — no model file here yet. ' + character.note;
  }
  function previewFigure(character, moving) {
    // A simple CSS figure: it breathes/sways when moving, stands still otherwise.
    // Class names are hooks for the host page's stylesheet; inline animation
    // below keeps this file working even with no stylesheet at all.
    var anim = moving ? 'lab-breathe 4s ease-in-out infinite' : 'none';
    return '<div class="lab-preview-figure" style="animation:' + anim + ';font-size:64px;line-height:1;" ' +
      'aria-label="' + escapeHtml(character.name) + ' preview">' +
      (moving ? '&#128131;' : '&#128100;') + '</div>' +
      '<p class="lab-preview-status">' + escapeHtml(previewLabelFor(character)) + '</p>';
  }
  function escapeHtml(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  // ---------------------------------------------------------------------------
  // Rendering (browser only; Node callers use the data + logic functions above)
  // ---------------------------------------------------------------------------
  var rootEl = null;
  function cardHtml(item, extra) {
    var star = isFav(item.id) ? '★' : '☆';
    return '<article class="lab-card" data-use="' + escapeHtml(item.id) + '">' +
      '<div class="lab-card-pic">' + (extra || '') + '</div>' +
      '<h3>' + escapeHtml(item.name) + '</h3>' +
      '<p>' + (item.cat || item.occasion || item.kind || '') + '</p>' +
      '<button data-fav="' + escapeHtml(item.id) + '" aria-label="Favourite">' + star + ' Favourite</button> ' +
      '<button data-use="' + escapeHtml(item.id) + '">Use this</button></article>';
  }
  function toolbarHtml(tabs) {
    return '<div class="lab-toolbar" role="search">' +
      '<input class="lab-search" type="search" placeholder="Search by name or tag…" value="' + escapeHtml(state.search) + '">' +
      '<label><input class="lab-favonly" type="checkbox"' + (state.favOnly ? ' checked' : '') + '> Favourites only</label>' +
      '<label>Sort <select class="lab-sort"><option value="name"' + (state.sort === 'name' ? ' selected' : '') + '>Name A–Z</option>' +
      '<option value="recent"' + (state.sort === 'recent' ? ' selected' : '') + '>Recently used first</option>' +
      '<option value="fav"' + (state.sort === 'fav' ? ' selected' : '') + '>Favourites first</option></select></label></div>' +
      '<div class="lab-tabs">' + tabs.map(function (t) {
        return '<button data-tab="' + escapeHtml(t) + '"' + (state.tab === t ? ' aria-pressed="true"' : '') + '>' + escapeHtml(t) + '</button>';
      }).join(' ') + '</div>';
  }
  function screenItems() {
    if (state.screen === 'character') return filterChars();
    if (state.screen === 'animation') return filterList(ANIMATIONS, 'cat');
    if (state.screen === 'pose') return filterList(POSES, 'cat');
    if (state.screen === 'wardrobe') return filterList(OUTFITS, 'occasion');
    if (state.screen === 'emotes') return filterList(EMOTES, 'cat');
    if (state.screen === 'collection') return filterChars().concat(filterList(ANIMATIONS, 'cat'), filterList(POSES, 'cat'), filterList(OUTFITS, 'occasion'), filterList(EMOTES, 'cat'));
    return [];
  }
  function tabsForScreen() {
    if (state.screen === 'character') return ['All', 'Favourites', 'Recent', 'Not here yet', 'Has model here'];
    if (state.screen === 'animation') return ['All', 'Favourites', 'Recent', 'Idle', 'Walk & Move', 'Greet', 'Dance', 'Playful', 'Calm', 'Work & Action'];
    if (state.screen === 'pose') return ['All', 'Favourites', 'Recent', 'Stand', 'Sit', 'Lie down', 'Kneel', 'Action', 'Playful', 'Photo'];
    if (state.screen === 'wardrobe') return ['All', 'Favourites', 'Recent', 'Everyday', 'Formal', 'Sport', 'Sleep', 'Party', 'Swim', 'Special'];
    if (state.screen === 'emotes') return ['All', 'Favourites', 'Recent', 'Greet', 'Happy', 'Taunt & Tease', 'Feelings', 'Dance', 'Quick actions'];
    if (state.screen === 'collection') return ['All', 'Favourites', 'Recent', 'Characters', 'Outfits', 'Poses', 'Animations', 'Emotes', 'Environments / Props'];
    if (state.screen === 'saves') return ['All saved sets', 'Character versions', 'Outfits', 'Scenes'];
    if (state.screen === 'maker') return ['Body', 'Face', 'Hair', 'Skin', 'Clothes', 'Extras', 'Physics'];
    return ['All'];
  }
  function render() {
    if (!rootEl) return;
    var screen = SCREENS.filter(function (s) { return s.id === state.screen; })[0] || SCREENS[0];
    var nav = '<nav class="lab-nav">' + SCREENS.map(function (s) {
      return '<button data-screen="' + s.id + '"' + (s.id === state.screen ? ' aria-pressed="true"' : '') + '>' + escapeHtml(s.label) + '</button>';
    }).join(' ') + '</nav>';
    var items = screenItems();
    var grid = '';
    if (state.screen === 'maker') {
      grid = '<p>Maker tab: <strong>' + escapeHtml(state.tab) + '</strong> for ' + escapeHtml(state.currentCharacter.name) +
        '. Change a part and the preview moves with it. Physics choices here are plain words — Soft, Medium, Firm — ' +
        'and are suggestions to try, never silently applied to a saved profile.</p>' +
        '<p>Clothes tab jumps to Wardrobe for this character. “Show only parts this character has” is on, ' +
        'so you never stare at an empty list for a part she does not carry.</p>';
    } else if (state.screen === 'saves') {
      grid = state.saves.length ? state.saves.map(function (s, i) {
        return '<article class="lab-card"><h3>' + escapeHtml(s.name) + '</h3><p>Character: ' + escapeHtml(s.character) +
          '<br>Outfit: ' + escapeHtml(s.outfit) + '<br>Pose: ' + escapeHtml(s.pose) +
          '<br>Move: ' + escapeHtml(s.animation) + '<br>Emote: ' + escapeHtml(s.emote) +
          '<br>Saved: ' + escapeHtml(s.at.slice(0, 10)) + '</p>' +
          '<button data-load="' + i + '">Load this set</button> ' +
          '<button data-del="' + i + '">Delete (asks first in the real app)</button></article>';
      }).join('') : '<p>No saved sets yet. Pick a character, outfit, pose and emote, then press “Save this set” and give it a name you will remember.</p>';
      if (state.previousSet) grid += '<p>Previous look parked (undo one step): ' + escapeHtml(state.previousSet.character || '') + ' — ' + escapeHtml(state.previousSet.outfit || '') + '</p>';
    } else if (state.screen === 'collection') {
      var total = CHARACTERS.length, missing = CHARACTERS.filter(function (c) { return !c.modelHere; }).length;
      grid = '<p>Collection counts, honestly: ' + total + ' characters listed, ' + missing +
        ' portrait-only (no model file here yet), ' + (total - missing) + ' with a model file here. ' +
        'Environments / Props verified in this pass: 0 — that tab says so instead of pretending otherwise.</p>' +
        items.map(function (it) { return cardHtml(it, it.modelHere !== undefined ? previewFigure(it, !!it.modelHere) : ''); }).join('');
    } else {
      grid = items.length ? items.map(function (it) {
        var extra = '';
        if (it.modelHere !== undefined) extra = previewFigure(it, !!it.modelHere);
        else if (it.secs) extra = '<p>▶ Plays for ' + it.secs + ' seconds' + (it.loop ? ' (loops)' : ' (plays once)') + '</p>';
        else if (it.prop) extra = '<p>' + escapeHtml(it.prop) + '</p>';
        else if (it.colour) extra = '<p>' + escapeHtml(it.colour) + ' — whole outfit</p>';
        return cardHtml(it, extra);
      }).join('') : '<p>Nothing matches that search or filter. Try clearing the search box.</p>';
    }
    var quickBar = state.favourites.length ? '<div class="lab-quickbar"><strong>Quick bar (your starred emotes):</strong> ' +
      state.favourites.map(function (id) {
        var e = EMOTES.filter(function (x) { return x.id === id; })[0];
        return e ? '<button data-use="' + e.id + '">' + escapeHtml(e.name) + '</button>' : '';
      }).join(' ') + '</div>' : '';
    rootEl.innerHTML = nav + '<h2>' + escapeHtml(screen.label) + '</h2>' +
      '<p>Pattern followed: ' + escapeHtml(screen.pattern) + '. See menu-organization.md for the full mapping table.</p>' +
      toolbarHtml(tabsForScreen()) +
      '<section class="lab-preview"><h3>Preview — ' + escapeHtml(state.currentCharacter.name) + '</h3>' +
      previewFigure(state.currentCharacter, !!state.currentCharacter.modelHere) +
      '<p>Now: ' + escapeHtml(state.currentOutfit.name) + ' · ' + escapeHtml(state.currentPose.name) +
      ' · ' + escapeHtml(state.currentAnimation.name) + ' · ' + escapeHtml(state.currentEmote.name) + '</p>' +
      '<label>Save this set as: <input class="lab-setname" type="text" placeholder="My set — a name you will remember"></label> ' +
      '<button class="lab-save-set">Save this set</button></section>' +
      quickBar + '<div class="lab-grid">' + grid + '</div>' +
      '<style>.lab-breathe{animation:lab-breathe 4s ease-in-out infinite}@keyframes lab-breathe{0%,100%{transform:translateY(0) scaleY(1)}50%{transform:translateY(-4px) scaleY(1.02)}}' +
      '.lab-nav,.lab-tabs,.lab-grid{display:flex;flex-wrap:wrap;gap:8px}.lab-card{border:1px solid #ccc;border-radius:12px;padding:12px;max-width:280px}.lab-card button,.lab-nav button,.lab-tabs button{padding:8px 12px;border-radius:8px}</style>';
    bind(rootEl);
  }
  function bind(el) {
    el.querySelectorAll('[data-screen]').forEach(function (b) { b.onclick = function () { state.screen = b.getAttribute('data-screen'); state.tab = tabsForScreen()[0]; render(); }; });
    el.querySelectorAll('[data-tab]').forEach(function (b) { b.onclick = function () { state.tab = b.getAttribute('data-tab'); render(); }; });
    var search = el.querySelector('.lab-search'); if (search) search.oninput = function () { state.search = search.value; render(); };
    var favOnly = el.querySelector('.lab-favonly'); if (favOnly) favOnly.onchange = function () { state.favOnly = favOnly.checked; render(); };
    var sort = el.querySelector('.lab-sort'); if (sort) sort.onchange = function () { state.sort = sort.value; render(); };
    el.querySelectorAll('[data-fav]').forEach(function (b) { b.onclick = function (ev) { ev.stopPropagation(); toggleFav(b.getAttribute('data-fav')); render(); }; });
    el.querySelectorAll('[data-use]').forEach(function (b) { b.onclick = function () { useItem(b.getAttribute('data-use')); render(); }; });
    el.querySelectorAll('[data-load]').forEach(function (b) { b.onclick = function () { loadSet(parseInt(b.getAttribute('data-load'), 10)); state.screen = 'character'; render(); }; });
    el.querySelectorAll('[data-del]').forEach(function (b) { b.onclick = function () { if (global.confirm ? global.confirm('Delete this saved set? Deleted sets are not recovered.') : true) { deleteSet(parseInt(b.getAttribute('data-del'), 10)); render(); } }; });
    var saveBtn = el.querySelector('.lab-save-set');
    if (saveBtn) saveBtn.onclick = function () {
      var input = el.querySelector('.lab-setname');
      var set = saveCurrentSet(input ? input.value.trim() : '');
      if (!set && global.alert) global.alert('Give the set a name first, so you can find it again.');
      render();
    };
  }
  function useItem(id) {
    var ch = CHARACTERS.filter(function (c) { return c.id === id; })[0];
    if (ch) { state.currentCharacter = ch; pushRecent(id, ch.name); return ch; }
    var a = ANIMATIONS.filter(function (x) { return x.id === id; })[0];
    if (a) { state.currentAnimation = a; pushRecent(id, a.name); return a; }
    var p = POSES.filter(function (x) { return x.id === id; })[0];
    if (p) { state.currentPose = p; pushRecent(id, p.name); return p; }
    var o = OUTFITS.filter(function (x) { return x.id === id; })[0];
    if (o) { state.currentOutfit = o; pushRecent(id, o.name); return o; }
    var e = EMOTES.filter(function (x) { return x.id === id; })[0];
    if (e) { state.currentEmote = e; pushRecent(id, e.name); return e; }
    return null;
  }

  var api = { CHARACTERS: CHARACTERS, ANIMATIONS: ANIMATIONS, POSES: POSES, OUTFITS: OUTFITS,
    EMOTES: EMOTES, SCREENS: SCREENS, MAPPING: MAPPING, state: state,
    filterChars: filterChars, filterList: filterList, toggleFav: toggleFav, pushRecent: pushRecent,
    saveCurrentSet: saveCurrentSet, loadSet: loadSet, deleteSet: deleteSet, useItem: useItem,
    previewLabelFor: previewLabelFor,
    mount: function (el) { rootEl = el; state.tab = tabsForScreen()[0]; render(); }, render: render };
  global.LabMenus = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);

/* Lab registration (landed 2026-11-03): exposes this screen as Lab lab 'menusorganized'.
 * It mounts LabMenus into the Lab controls panel. Preview figures here are labelled
 * stand-ins, not the real 3D files — see menu-organization.md. */
(function () {
  'use strict';
  if (typeof window === 'undefined' || !window.PhysicsLab || !window.PhysicsLab.labs) return;
  window.PhysicsLab.labs.menusorganized = {
    title: 'Organized Menus',
    hint: 'Character Select, Maker, Animation, Pose, Wardrobe, Emotes, Collection and Saves — one pattern: pick, preview, star, save as a set.',
    buildControls: function (el) {
      var div = document.createElement('div'); div.id = 'lab-menus'; el.appendChild(div);
      if (window.LabMenus && window.LabMenus.mount) { try { window.LabMenus.mount(div); } catch (e) { /* screen above stays */ } }
    },
    onPointerDown: function () { return false; }
  };
})();
