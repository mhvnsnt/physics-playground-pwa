/* Menus v6 — Live World v6: a world that plays, menus that work.
 * Plain-language header. This builds on Menus v5 (glass windows, one
 * active window, live town, 27 windows), and fixes what Jay found on
 * the live test 2026-11-03 ~14:14: nothing rendering, slow loads,
 * black screens, and menus that were mostly text cards saying
 * "Wired to:" with no real control in them.
 *
 * What v6 changes, in plain words:
 * - Every window now has a REAL control in it: buttons that do
 *   something, toggles that stay toggled, sliders with numbers,
 *   lists you can search and sort, character cards that say plainly
 *   "No model yet" when no model file is loaded (never a fake
 *   placeholder figure), and a Play button that keeps the same
 *   world and the same model.
 * - Buttons now have ICONS + TEXT, not text alone and not emoji.
 *   The icons are simple geometric drawings on a 24x24 grid in the
 *   style of Lucide (ISC, already vendored in the app as
 *   icons/menus-v3/lu-*.svg by v3). No Lucide file was copied
 *   here: these paths are our own simple shapes, so the file
 *   stands on its own if the vendored icons are missing.
 * - The world now PLAYS: NPCs walk between lots, then STOP and
 *   spend time at a lot (a schedule), then walk on. You get a
 *   player figure you can move with on-screen arrows, arrow keys,
 *   or by holding a D-pad button (hold repeats the move), and the
 *   HUD player position updates on every move so movement is
 *   visible at once (2026-11-03 headed fix: the old readout was
 *   built once when the window opened and never refreshed, so
 *   moves looked like nothing happened).
 *   buildings block you (you are pushed out, not walked through),
 *   lots have interiors you can see (house room: bed, table,
 *   chairs; cafe: counter, tables), roads have lamp posts, and
 *   the minimap in the corner is a real set of lot buttons.
 * - Never a black blank screen: the world has a loading state
 *   ("Loading world... step 1/3") on a bright card, and if the
 *   3D renderer cannot start at all, the window says so in plain
 *   words and shows a flat town map made of buttons instead of a
 *   black canvas. A black canvas with no words is a bug, not a
 *   loading screen.
 * - Kept from v5: one active glass window at a time (Lyra Common
 *   UI stack rule, rebuilt in our own code), glass recipe
 *   blur 16px saturate 160%, 48px touch targets, 8px gaps,
 *   left glass rail (~260–320px / ~22–28% width), GTA camera bounce 900ms easeInOutCubic in
 *   the SAME world (no reload, no black flash), Invisible God
 *   distinct from first-person, VR future lane only and never
 *   faked, bright lighting, debug in ONE collapsed section
 *   closed by default, consent bar + Stop always on top on
 *   adult screens, adult systems as numbers only.
 * - Patterns measured from public research and modding docs,
 *   rebuilt in our own code (see docs/menus-v6-2026-11-03.md):
 *   Fortnite/Lyra (locker grid, HUD toggles, one active widget),
 *   Sims 4 (needs bars 0..100, money counter, clock, maker
 *   sliders, schedules), GTA 5 (interaction menu live in the
 *   world, camera switch, bounce), Skyrim/SkyUI (one large
 *   panel, icon column, sortable searchable lists),
 *   Cyberpunk 2077 (minimap bottom-left, health + stamina
 *   stacked, quest text readable), Koikatsu/SF6/Tekken 8/BG3
 *   (maker sliders, move grid, numbered presets, named sets).
 *   NO commercial game code, art, model, audio, logo,
 *   trademarked character, or literal dialogue was copied;
 *   no leaked material; open code only, licences recorded
 *   in the doc. Private use only. Model files never go in
 *   the repo; this file is text/code only.
 */
(function () {
  'use strict';
  var root = (typeof window !== 'undefined') ? window : globalThis;
  var doc = (typeof document !== 'undefined') ? document : null;

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
  function hasStorage() {
    try { return typeof localStorage !== 'undefined' && localStorage !== null; } catch (e) { return false; }
  }

  /* Icons: our own simple geometric paths, 24x24 grid, stroke
   * style like Lucide. Each icon is drawn with circles, lines and
   * simple shapes only. No emoji anywhere in this file. */
  var ICON_PATHS = {
    play: '<polygon points="6 4 20 12 6 20" fill="currentColor" stroke="none"/>',
    pause: '<rect x="6" y="4" width="4" height="16" fill="currentColor" stroke="none"/><rect x="14" y="4" width="4" height="16" fill="currentColor" stroke="none"/>',
    stop: '<rect x="6" y="6" width="12" height="12" fill="currentColor" stroke="none"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 3.5-6 8-6s8 2 8 6"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 19c0-3.5 3-5.5 6.5-5.5"/><circle cx="17" cy="9" r="3"/><path d="M15.5 13.5c2.8 0.3 5 2 5 5.5"/>',
    home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M9 20v-6h6v6"/>',
    map: '<path d="M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z"/><path d="M9 3v16M15 5v16"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/>',
    camera: '<path d="M3 8h3l2-3h8l2 3h3v11H3z"/><circle cx="12" cy="13" r="3.5"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5"/>',
    save: '<path d="M5 3h11l3 3v15H5z"/><path d="M8 3v6h8V3M8 21v-7h8v7"/>',
    heart: '<path d="M12 20s-7-4.5-9-9c-1.5-3.5 1-7 4.5-7 2 0 3.5 1 4.5 2.5C13 5 14.5 4 16.5 4 20 4 22.5 7.5 21 11c-2 4.5-9 9-9 9z"/>',
    grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    coin: '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M15 9c0-1.5-1.3-2-3-2s-3 0.5-3 2c0 3 6 1.5 6 4.5 0 1.5-1.3 2-3 2s-3-0.5-3-2"/>',
    chat: '<path d="M3 5h18v12H8l-5 4z"/>',
    photo: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    move: '<path d="M12 2v20M2 12h20"/><path d="M12 2l-3 3M12 2l3 3M12 22l-3-3M12 22l3-3M2 12l3-3M2 12l3 3M22 12l-3-3M22 12l-3 3"/>',
    eye: '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="3"/>',
    hand: '<path d="M7 11V5a1.5 1.5 0 0 1 3 0v4M10 10V4a1.5 1.5 0 0 1 3 0v6M13 10V6a1.5 1.5 0 0 1 3 0v7M16 11a1.5 1.5 0 0 1 3 0v3a6 6 0 0 1-6 6h-1a6 6 0 0 1-5-3l-2-4a1.5 1.5 0 0 1 2.5-1.5L7 11z"/>',
    close: '<path d="M5 5l14 14M19 5L5 19"/>',
    check: '<path d="M4 12l5 5L20 6"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    arrow: '<path d="M4 12h15M13 6l6 6-6 6"/>',
    music: '<path d="M9 18V6l12-2v11"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="18.5" cy="15" r="2.5"/>',
    shield: '<path d="M12 2l8 3v6c0 5-3.5 8-8 10-4.5-2-8-5-8-10V5z"/><path d="M9 12l2 2 4-4"/>'
  };
  function icon(name) {
    var p = ICON_PATHS[name] || ICON_PATHS.grid;
    return '<svg class="v6-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + p + '</svg>';
  }

  /* Full-town spacing (Minecraft/Sims/GTA pattern): districts tens-to-
   * hundreds of units apart so people travel, meet at a lot, and can
   * get distance. Pads only — hasFile stays false until a real mesh. */
  var WORLD_LOTS = [
    { id: 'town-square', name: 'Town Square', x: 0, z: 0, kind: 'plaza', district: 'downtown', hasFile: false },
    { id: 'cafe', name: 'Cafe', x: 48, z: -36, kind: 'cafe', district: 'downtown', hasFile: false, interior: 'Counter, 3 tables, chairs' },
    { id: 'stage', name: 'Concert Stage', x: 0, z: 72, kind: 'stage', district: 'downtown', hasFile: false },
    { id: 'house-1', name: 'House 1', x: -160, z: -40, kind: 'house', district: 'residential', hasFile: false, interior: 'Bed, table, 2 chairs, lamp' },
    { id: 'house-2', name: 'House 2', x: -200, z: -8, kind: 'house', district: 'residential', hasFile: false, interior: 'Bed, couch, desk' },
    { id: 'house-3', name: 'House 3', x: -176, z: 48, kind: 'house', district: 'residential', hasFile: false, interior: 'Bed, kitchenette' },
    { id: 'house-4', name: 'House 4', x: -224, z: -64, kind: 'house', district: 'residential', hasFile: false, interior: 'Bed, bookshelf' },
    { id: 'house-5', name: 'House 5', x: -140, z: 24, kind: 'house', district: 'residential', hasFile: false, interior: 'Bed, plant' },
    { id: 'house-6', name: 'House 6', x: -192, z: 80, kind: 'house', district: 'residential', hasFile: false, interior: 'Bed, mirror' },
    { id: 'park', name: 'Park', x: 140, z: 96, kind: 'park', district: 'recreation', hasFile: false },
    { id: 'beach', name: 'Sandy Beach', x: 220, z: 40, kind: 'beach', district: 'recreation', hasFile: false },
    { id: 'ring', name: 'Boxing Ring', x: 96, z: -140, kind: 'ring', district: 'recreation', hasFile: false }
  ];
  var TOWN = {
    interactRadius: 8,
    sandboxRadius: 6,
    walkSpeed: 5.5,
    groundSize: 560,
    cameraGodY: 220,
    cameraGodZ: 280,
    cameraLifeY: 260,
    bounds: { minX: -280, maxX: 260, minZ: -180, maxZ: 140 }
  };
  var PERSONALITY_TRAITS = {
    social: { seekFriend: 0.85, preferEmpty: 0.1, relateDelta: 3, label: 'social' },
    friendly: { seekFriend: 0.6, preferEmpty: 0.2, relateDelta: 2, label: 'friendly' },
    reserved: { seekFriend: 0.25, preferEmpty: 0.55, relateDelta: 1, label: 'reserved' },
    antisocial: { seekFriend: 0.05, preferEmpty: 0.9, relateDelta: -1, label: 'antisocial' },
    independent: { seekFriend: 0.35, preferEmpty: 0.45, relateDelta: 1, label: 'independent' }
  };
  var PERSON_TRAITS = {
    'Qhala': 'friendly', 'Adri': 'social', 'Kiriko': 'reserved', 'Pond': 'friendly',
    'Daldri': 'social', 'Conduit': 'independent', 'Kasumi': 'friendly', 'Chun-li Summer': 'social',
    'Jessy 2.0': 'friendly', 'Scarlett': 'reserved', 'Megami': 'social', 'Menajerii': 'friendly',
    'Chatur': 'independent', 'Essi': 'reserved', 'Poppy': 'social', 'Orn': 'antisocial',
    'BioFemale': 'friendly', 'Succubus': 'social', 'Rahkasa': 'independent', 'MrSmith': 'reserved',
    'KirillVolkov': 'antisocial', 'Wolf werewolf': 'independent', 'Melanie Hazelton': 'friendly',
    'Astra': 'social', "Lae'zel": 'reserved', 'Build-A-Bod Female': 'friendly', 'Madelyn': 'social'
  };
  var PERSON_HOMES = {
    'Qhala': 'house-1', 'Adri': 'house-2', 'Kiriko': 'house-3', 'Pond': 'house-4',
    'Daldri': 'house-5', 'Conduit': 'house-6', 'Kasumi': 'house-1', 'Chun-li Summer': 'house-2',
    'Jessy 2.0': 'house-3', 'Scarlett': 'house-4', 'Megami': 'house-5', 'Menajerii': 'house-6',
    'Chatur': 'house-1', 'Essi': 'house-2', 'Poppy': 'house-3', 'Orn': 'house-4',
    'BioFemale': 'house-5', 'Succubus': 'house-6', 'Rahkasa': 'house-1', 'MrSmith': 'house-2',
    'KirillVolkov': 'house-3', 'Wolf werewolf': 'house-4', 'Melanie Hazelton': 'house-5',
    'Astra': 'house-6', "Lae'zel": 'house-1', 'Build-A-Bod Female': 'house-2', 'Madelyn': 'house-3'
  };
  var MENU_PORTRAITS = {
    'Qhala': 'content/menu-portraits/qhala.png',
    'Adri': 'content/menu-portraits/adri.png',
    'Kiriko': 'content/menu-portraits/kiriko.png',
    'Pond': 'content/menu-portraits/pond.png',
    'Daldri': 'content/menu-portraits/daldri.png',
    'Conduit': 'content/menu-portraits/conduit.png',
    'Kasumi': 'content/menu-portraits/kasumi.png',
    'Chun-li Summer': 'content/menu-portraits/chun-li-summer.png',
    'Jessy 2.0': 'content/menu-portraits/jessy-2-0.png',
    'Scarlett': 'content/menu-portraits/scarlett.png',
    'Megami': 'content/menu-portraits/megami.png',
    'Menajerii': 'content/menu-portraits/menajerii.png',
    'Chatur': 'content/menu-portraits/chatur.png',
    'Essi': 'content/menu-portraits/essi.png',
    'Poppy': 'content/menu-portraits/poppy.png',
    'Orn': 'content/menu-portraits/orn.png',
    'BioFemale': 'content/menu-portraits/biofemale.png',
    'Succubus': 'content/menu-portraits/succubus.png',
    'Rahkasa': 'content/menu-portraits/rahkasa.png',
    'MrSmith': 'content/menu-portraits/mrsmith.png',
    'KirillVolkov': 'content/menu-portraits/kirillvolkov.png',
    'Wolf werewolf': 'content/menu-portraits/wolf-werewolf.png',
    'Melanie Hazelton': 'content/menu-portraits/melanie-hazelton.png',
    'Astra': 'content/menu-portraits/astra.png',
    "Lae'zel": 'content/menu-portraits/laezel.png',
    'Build-A-Bod Female': 'content/menu-portraits/build-a-bod-female.png',
    'Madelyn': 'content/menu-portraits/madelyn.png'
  };
  function portraitFor(name) {
    return MENU_PORTRAITS[name] || null;
  }
  function personalityFor(name) {
    var key = PERSON_TRAITS[name] || 'friendly';
    return PERSONALITY_TRAITS[key] || PERSONALITY_TRAITS.friendly;
  }
  function homeLotFor(name) {
    return PERSON_HOMES[name] || 'house-1';
  }
  function placeDisplayName(placeId) {
    var lot = lotById(placeId);
    return lot ? lot.name : String(placeId || '');
  }
  function activityNamesPlace(activity, placeName) {
    if (!activity || !placeName) return false;
    var a = String(activity).toLowerCase();
    var p = String(placeName).toLowerCase().replace(/^the\s+/, '');
    if (a.indexOf(p) !== -1) return true;
    var stem = p.replace(/\s+\d+$/, '');
    if (stem && a.indexOf(stem) !== -1) return true;
    if (/\bat home\b|\bhome\b/.test(a) && /house|home/.test(p)) return true;
    return false;
  }
  function statusLine(activity, placeId) {
    var placeName = placeDisplayName(placeId);
    var act = String(activity || 'hanging out').trim();
    if (activityNamesPlace(act, placeName)) return act;
    return act + ' · ' + placeName;
  }
  function digestSentence(name, activity, placeId) {
    var placeName = placeDisplayName(placeId);
    var act = String(activity || 'hanging out').trim();
    if (activityNamesPlace(act, placeName)) return name + ' was ' + act + '.';
    return name + ' was ' + act + ' at ' + placeName + '.';
  }
  function stageFor(score) {
    /* Bethesda-style disposition ranks + adult obsession as a high
     * consented-bond state. Numbers only — map onto relate() 0–100. */
    if (score <= 5) return 'rival';
    if (score >= 92) return 'obsessed';
    if (score >= 80) return 'partner';
    if (score >= 55) return 'close';
    if (score >= 25) return 'friend';
    return 'stranger';
  }
  function bondKey(a, b) {
    return a < b ? (a + '|' + b) : (b + '|' + a);
  }
  function relatePair(a, b, delta) {
    if (!a || !b || a === b) return null;
    if (!world.bonds) world.bonds = {};
    var key = bondKey(a, b);
    var rel = world.bonds[key] || { score: 0, stage: 'stranger', a: a, b: b };
    rel.score = clamp(rel.score + delta, 0, 100);
    rel.stage = stageFor(rel.score);
    world.bonds[key] = rel;
    return rel;
  }
  function bondsFor(name) {
    var out = [];
    if (!world.bonds) return out;
    Object.keys(world.bonds).forEach(function (k) {
      var rel = world.bonds[k];
      if (rel.a === name || rel.b === name) {
        out.push({ other: rel.a === name ? rel.b : rel.a, score: rel.score, stage: rel.stage });
      }
    });
    out.sort(function (x, y) { return y.score - x.score; });
    return out;
  }
  function bestFriendName(name) {
    var list = bondsFor(name);
    for (var i = 0; i < list.length; i++) {
      if (list[i].stage === 'friend' || list[i].stage === 'close' || list[i].stage === 'partner') return list[i].other;
    }
    return null;
  }
  function peopleAtLot(lotId, withinRadius) {
    var lot = lotById(lotId);
    var r = withinRadius == null ? TOWN.interactRadius : withinRadius;
    var out = [];
    for (var i = 0; i < world.npcs.length; i++) {
      var n = world.npcs[i];
      var dx = n.x - lot.x, dz = n.z - lot.z;
      if (Math.sqrt(dx * dx + dz * dz) <= r) out.push(n);
    }
    return out;
  }
  function canInteract(aName, bName) {
    var a = findNpcByName(aName), b = findNpcByName(bName);
    if (!a || !b) return false;
    var dx = a.x - b.x, dz = a.z - b.z;
    return Math.sqrt(dx * dx + dz * dz) <= TOWN.interactRadius;
  }
  function distLots(aId, bId) {
    var a = lotById(aId), b = lotById(bId);
    var dx = a.x - b.x, dz = a.z - b.z;
    return Math.sqrt(dx * dx + dz * dz);
  }
  function chooseSocialDestination(name, fallbackPlace) {
    var trait = personalityFor(name);
    var friend = bestFriendName(name);
    if (friend && Math.random() < trait.seekFriend) {
      var fl = ensureLife(friend);
      if (fl && fl.place) return fl.place;
      var fn = findNpcByName(friend);
      if (fn && fn.lot) return fn.lot;
    }
    if (Math.random() < trait.preferEmpty) {
      var home = homeLotFor(name);
      var emptiest = home, best = 1e9;
      for (var i = 0; i < WORLD_LOTS.length; i++) {
        var lot = WORLD_LOTS[i];
        var count = peopleAtLot(lot.id, TOWN.interactRadius).length;
        if (count < best) { best = count; emptiest = lot.id; }
      }
      return emptiest;
    }
    return fallbackPlace;
  }
  function lotById(id) {
    for (var i = 0; i < WORLD_LOTS.length; i++) if (WORLD_LOTS[i].id === id) return WORLD_LOTS[i];
    return WORLD_LOTS[0];
  }
  var FAVORITES = [
    'Qhala', 'Adri', 'Kiriko', 'Pond', 'Daldri', 'Conduit',
    'Kasumi', 'Chun-li Summer', 'Jessy 2.0', 'Scarlett', 'Madelyn',
    'Melanie Hazelton', 'Astra', "Lae'zel", 'Megami', 'Menajerii',
    'Chatur', 'Essi', 'Poppy', 'Orn', 'BioFemale', 'Succubus',
    'Rahkasa', 'MrSmith', 'KirillVolkov', 'Wolf werewolf', 'Build-A-Bod Female'
  ];
  /* Featured living lobby: cycle real on-disk GLBs with a real moving
   * clip. Preferred order from Jay 2026-11-05. Load/unload one at a
   * time (Adri alone is ~81 MB). Distant NPCs stay capsule figures. */
  /* LIVE-FIX 2026-11-05 (P0-2): the old roster pointed at the 28 HELD
   * GLBs from PR #50 (Qhala_ual_phone.glb, Adri_study_phone.glb, …) —
   * files Jay has NOT decided on, NOT in the repo. Every featured
   * load 404'd, the cycle spun on a 2 s error retry, and no swap ever
   * showed. This roster points ONLY at files verified on main
   * (2026-11-05, git tree read-back). Order: Adri first, then
   * Kimiko (Kiriko file), then the served models with REAL motion
   * clips, then served favourites shown honestly with noClip until
   * their real clips land. Qhala is OUT of the rotation (PARKED per
   * Jay 2026-11-05; her only served clip is the measured T-pose
   * QHala_AUTHORED_LIFE_v01 — never played). Melanie is OUT for now:
   * her only served file is 80 MB and the real-clip file
   * (melanie_phone.glb) is not in the repo. noClip entries show the
   * real model with NO clip claim — the life label says so. */
  var LIFE_ROSTER = [
    { name: 'Adri', file: 'examples/adri/Adri.glb', noClip: true },
    { name: 'Kiriko', file: 'examples/kiriko/Kiriko.glb', noClip: true },
    { name: "Lae'zel", file: 'examples/laezel/laezel_real.glb', clip: 'BG3 Female Rig.001|Scene' },
    { name: 'Build-A-Bod Female', file: 'examples/buildabod/buildabod_phone_clip.glb', clip: 'AUTHORED_step_sway_loop' },
    { name: 'GoldenThumbs', file: 'examples/goldenthumbs/goldenthumbs_phone_clip.glb', clip: 'AUTHORED_step_sway_loop' },
    { name: 'Pond', file: 'examples/pond/Pond.glb', clip: 'PondStep' },
    { name: 'Daldri', file: 'examples/daldri/Daldri.glb', noClip: true },
    { name: 'Conduit', file: 'examples/conduit/Conduit.glb', noClip: true },
    { name: 'Kasumi', file: 'examples/kasumi/Kasumi.glb', noClip: true },
    { name: 'Jessy 2.0', file: 'examples/jessy/jessy_phone.glb', noClip: true },
    { name: 'Scarlett', file: 'examples/scarlett/Scarlett.glb', noClip: true }
  ];

  var LIFE_MIN_MS = 15000, LIFE_MAX_MS = 30000;
  /* Living systems 2026-11-05 (patterns only — Stardew schedules,
   * Tomodachi pick-up + digest, Black & White / Townsmen god hand,
   * Generative Agents thin memory). No commercial assets copied.
   * Character choose is a relaxed glass WINDOW (one tap open/close),
   * NOT a GTA hold-button radial wheel. */
  var DEFAULT_LIVING_SCHEDULES = {"version":1,"pattern":"Stardew Valley schedule tables \u2014 pattern only, no commercial data","clockScale":48,"memoryCap":24,"people":{"Qhala":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Dance_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Dance_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Dance_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Dance_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Dance_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Dance_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Dance_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Dance_Loop__retarget_ual"}]},"Adri":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"STUDY_v5_bvh"},{"startMin":390,"place":"house-1","activity":"resting","clip":"STUDY_v5_bvh"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"STUDY_v5_bvh"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"STUDY_v5_bvh"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"STUDY_v5_bvh"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"STUDY_v5_bvh"},{"startMin":1110,"place":"beach","activity":"wading","clip":"STUDY_v5_bvh"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"STUDY_v5_bvh"}]},"Kiriko":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"STUDY_v5_bvh"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"STUDY_v5_bvh"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"STUDY_v5_bvh"},{"startMin":660,"place":"park","activity":"stretching","clip":"STUDY_v5_bvh"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"STUDY_v5_bvh"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"STUDY_v5_bvh"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"STUDY_v5_bvh"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"STUDY_v5_bvh"}]},"Pond":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"STUDY_v5_bvh"},{"startMin":450,"place":"park","activity":"stretching","clip":"STUDY_v5_bvh"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"STUDY_v5_bvh"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"STUDY_v5_bvh"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"STUDY_v5_bvh"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"STUDY_v5_bvh"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"STUDY_v5_bvh"}]},"Daldri":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":330,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":945,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1125,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Conduit":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":525,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Kasumi":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Chun-li Summer":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Jessy 2.0":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Scarlett":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":450,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"Idle_Loop__retarget_ual"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"Idle_Loop__retarget_ual"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"Idle_Loop__retarget_ual"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"}]},"Megami":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":330,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":945,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1125,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Menajerii":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":525,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Chatur":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Essi":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Poppy":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Orn":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":450,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"Idle_Loop__retarget_ual"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"Idle_Loop__retarget_ual"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"Idle_Loop__retarget_ual"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"}]},"BioFemale":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":330,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":945,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1125,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Succubus":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":525,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Rahkasa":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"MrSmith":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"KirillVolkov":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Wolf werewolf":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":450,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"Idle_Loop__retarget_ual"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"Idle_Loop__retarget_ual"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"Idle_Loop__retarget_ual"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"}]},"Melanie Hazelton":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"LBF RIGAction"},{"startMin":330,"place":"house-1","activity":"at home","clip":"LBF RIGAction"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"LBF RIGAction"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"LBF RIGAction"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"LBF RIGAction"},{"startMin":945,"place":"beach","activity":"wading","clip":"LBF RIGAction"},{"startMin":1125,"place":"park","activity":"stretching","clip":"LBF RIGAction"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"LBF RIGAction"}]},"Astra":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"TOBI_u_1_2_WHtimed"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"TOBI_u_1_2_WHtimed"},{"startMin":525,"place":"park","activity":"stretching","clip":"TOBI_u_1_2_WHtimed"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"TOBI_u_1_2_WHtimed"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"TOBI_u_1_2_WHtimed"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"TOBI_u_1_2_WHtimed"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"TOBI_u_1_2_WHtimed"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"TOBI_u_1_2_WHtimed"}]},"Lae'zel":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"BG3 Female Rig.001|Scene"},{"startMin":360,"place":"house-1","activity":"at home","clip":"BG3 Female Rig.001|Scene"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"BG3 Female Rig.001|Scene"},{"startMin":600,"place":"park","activity":"stretching","clip":"BG3 Female Rig.001|Scene"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"BG3 Female Rig.001|Scene"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"BG3 Female Rig.001|Scene"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"BG3 Female Rig.001|Scene"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"BG3 Female Rig.001|Scene"}]},"Build-A-Bod Female":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"AUTHORED_step_sway_loop"},{"startMin":390,"place":"house-1","activity":"resting","clip":"AUTHORED_step_sway_loop"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"AUTHORED_step_sway_loop"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"AUTHORED_step_sway_loop"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"AUTHORED_step_sway_loop"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"AUTHORED_step_sway_loop"},{"startMin":1110,"place":"beach","activity":"wading","clip":"AUTHORED_step_sway_loop"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"AUTHORED_step_sway_loop"}]}}};
  var livingSchedules = DEFAULT_LIVING_SCHEDULES;
  var CLOCK_SCALE = (livingSchedules && livingSchedules.clockScale) || 48;
  var MEMORY_CAP = (livingSchedules && livingSchedules.memoryCap) || 24;
  var EYE_HEIGHT = 1.6;
  var GOD_HAND = {
    heldName: null, holdY: 0, grabAt: null, lastPointer: null,
    mode: 'idle', /* idle | grab | throw | freeze */
    freezeName: null, throwVel: { x: 0, z: 0 },
    dragStart: null, pointerDownAt: 0, pointerDownName: null
  };
  var peopleWindowOpen = false;
  function scheduleFor(name) {
    var people = livingSchedules && livingSchedules.people;
    if (!people) return null;
    return people[name] || null;
  }
  function slotAtMinutes(slots, minutes) {
    if (!slots || !slots.length) return null;
    var m = ((Math.floor(minutes) % (24 * 60)) + (24 * 60)) % (24 * 60);
    var best = slots[0], bestStart = -1;
    for (var i = 0; i < slots.length; i++) {
      var s = slots[i].startMin | 0;
      if (s <= m && s >= bestStart) { best = slots[i]; bestStart = s; }
    }
    /* If nothing started yet today, wrap to last overnight slot. */
    if (bestStart < 0) {
      best = slots[0];
      for (var j = 0; j < slots.length; j++) {
        if ((slots[j].startMin | 0) >= (best.startMin | 0)) best = slots[j];
      }
    }
    return best;
  }
  function ensureLife(name) {
    if (!world.lives) world.lives = {};
    if (!world.lives[name]) {
      var home = homeLotFor(name);
      world.lives[name] = {
        name: name, place: home, activity: 'idle', clip: null,
        homeLot: home, personality: (PERSON_TRAITS[name] || 'friendly'),
        slotStart: -1, memory: [], y: 0, stumbleLeft: 0, held: false, frozen: false,
        seekingHome: false, lastReaction: null, reactionAnim: null, reactionUntil: 0,
        packageInterrupted: false, resumeLot: null,
        needs: defaultNeeds(), moodChip: null, dead: false, unplayable: false, body: null
      };
    } else {
      if (!world.lives[name].homeLot) world.lives[name].homeLot = homeLotFor(name);
      if (!world.lives[name].personality) world.lives[name].personality = PERSON_TRAITS[name] || 'friendly';
      if (!world.lives[name].needs) world.lives[name].needs = defaultNeeds();
      world.lives[name].dead = false;
      world.lives[name].unplayable = false;
    }
    try { ensureMind(name); } catch (eMind) {}
    try {
      var BL0 = root.PhysicsLabBodyLoop;
      if (BL0) BL0.ensureBody(world.lives[name]);
    } catch (eBody) {}
    try {
      var DL0 = root.PhysicsLabDriveLoop;
      if (DL0) DL0.ensureDrives(world.lives[name]);
    } catch (eDrv) {}
    try {
      var TL0e = root.PhysicsLabTissueLattice;
      if (TL0e) TL0e.ensureTissue(world.lives[name]);
    } catch (eTis) {}
    return world.lives[name];
  }
  function remember(name, place, activity) {
    var life = ensureLife(name);
    life.memory.push({ t: Math.floor(world.clockMinutes), place: place, activity: activity });
    while (life.memory.length > MEMORY_CAP) life.memory.shift();
    try {
      ensureMind(name).observe(name + ' was ' + activity + (place ? (' at ' + place) : '') + '.', 3);
    } catch (eR) {}
  }
  function applyScheduleSlot(name, slot, opts) {
    if (!slot) return null;
    var life = ensureLife(name);
    var placeId = slot.place;
    if (placeId === 'house-1' || placeId === 'home') placeId = life.homeLot || homeLotFor(name);
    if (!(opts && opts.skipSocial)) {
      var traitS = personalityFor(name);
      /* Ambient Rockstar/Sims choice: sometimes seek a friend or empty lot. */
      if (Math.random() < Math.max(traitS.seekFriend, traitS.preferEmpty) * 0.55) {
        var socialPick = chooseSocialDestination(name, placeId);
        if (socialPick) placeId = socialPick;
      }
    }
    var changed = (life.slotStart !== (slot.startMin | 0)) || life.place !== placeId || life.activity !== slot.activity;
    if (changed) {
      if (life.slotStart >= 0 || life.activity !== 'idle') remember(name, placeId, slot.activity);
      life.place = placeId;
      life.activity = slot.activity;
      life.clip = slot.clip || null;
      life.slotStart = slot.startMin | 0;
      life.seekingHome = false;
      if (!(opts && opts.skipMove)) {
        var lot = lotById(placeId);
        var sand = TOWN.sandboxRadius * 0.4;
        var tx = lot.x + (Math.random() * 2 - 1) * sand;
        var tz = lot.z + (Math.random() * 2 - 1) * sand;
        for (var i = 0; i < world.npcs.length; i++) {
          if (world.npcs[i].name === name && !world.npcs[i].held) {
            world.npcs[i].targetLot = lot.id;
            world.npcs[i].targetX = tx;
            world.npcs[i].targetZ = tz;
            world.npcs[i].activity = slot.activity;
            world.npcs[i].place = placeId;
            if (world.npcs[i].state === 'dwell' || world.npcs[i].state === 'sandbox') {
              world.npcs[i].state = 'walk';
            }
          }
        }
      }
    }
    return life;
  }
  function advanceAllSchedules() {
    var people = livingSchedules && livingSchedules.people;
    if (!people) return;
    var names = Object.keys(people);
    for (var i = 0; i < names.length; i++) {
      var name = names[i];
      var sched = people[name];
      if (!sched || !sched.slots) continue;
      var life = ensureLife(name);
      if (life.held || life.frozen) continue;
      var slot = slotAtMinutes(sched.slots, world.clockMinutes);
      applyScheduleSlot(name, slot, null);
    }
  }
  function nextScheduleAction(name) {
    var sched = scheduleFor(name);
    if (!sched || !sched.slots || !sched.slots.length) return null;
    var life = ensureLife(name);
    var idx = 0;
    for (var i = 0; i < sched.slots.length; i++) {
      if ((sched.slots[i].startMin | 0) === life.slotStart) { idx = i; break; }
    }
    var next = sched.slots[(idx + 1) % sched.slots.length];
    return { name: name, place: next.place, activity: next.activity, clip: next.clip || null, startMin: next.startMin | 0 };
  }
  function listLivingPeople() {
    var out = [];
    var seen = {};
    function add(name, source) {
      if (!name || seen[name]) return;
      seen[name] = true;
      var life = ensureLife(name);
      var sched = scheduleFor(name);
      if (sched && sched.slots && life.slotStart < 0) {
        applyScheduleSlot(name, slotAtMinutes(sched.slots, world.clockMinutes), { skipMove: true });
      }
      var npc = null;
      for (var i = 0; i < world.npcs.length; i++) if (world.npcs[i].name === name) npc = world.npcs[i];
      var friend = bestFriendName(name);
      var bonds = bondsFor(name);
      out.push({
        name: name,
        place: life.place,
        activity: life.activity,
        status: statusLine(life.activity, life.place),
        clip: life.clip,
        source: source,
        portrait: portraitFor(name),
        homeLot: life.homeLot || homeLotFor(name),
        personality: life.personality || (PERSON_TRAITS[name] || 'friendly'),
        friendWith: friend,
        topBond: bonds[0] || null,
        moodChip: life.moodChip || life.spiralState || (typeof moodFromNeeds === 'function' ? moodFromNeeds(life.needs) : null),
        spiral: life.spiral || 0,
        spiralState: life.spiralState || null,
        needs: life.needs ? {
          energy: life.needs.energy, hunger: life.needs.hunger, hygiene: life.needs.hygiene,
          fun: life.needs.fun, social: life.needs.social, comfort: life.needs.comfort
        } : null,
        dead: false, unplayable: false,
        x: npc ? npc.x : (lotById(life.place).x),
        z: npc ? npc.z : (lotById(life.place).z),
        y: life.y || 0,
        held: !!life.held,
        frozen: !!life.frozen,
        inWorld: !!npc || source === 'life-roster'
      });
    }
    for (var r = 0; r < LIFE_ROSTER.length; r++) add(LIFE_ROSTER[r].name, 'life-roster');
    for (var n = 0; n < world.npcs.length; n++) add(world.npcs[n].name, 'npc');
    if (world.lifeCycle && world.lifeCycle.currentName) add(world.lifeCycle.currentName, 'featured');
    return out;
  }
  function loadSchedules(data) {
    if (!data || !data.people) return { ok: false, reason: 'bad-schedules' };
    livingSchedules = data;
    CLOCK_SCALE = data.clockScale || CLOCK_SCALE;
    MEMORY_CAP = data.memoryCap || MEMORY_CAP;
    advanceAllSchedules();
    return { ok: true, people: Object.keys(data.people).length, clockScale: CLOCK_SCALE };
  }
  function getAwayDigest(limit) {
    var lim = limit || 8;
    var lines = [];
    var entries = [];
    var people = listLivingPeople();
    for (var i = 0; i < people.length; i++) {
      var life = ensureLife(people[i].name);
      if (!life.memory.length) continue;
      var last = life.memory[life.memory.length - 1];
      var line = digestSentence(people[i].name, last.activity, last.place);
      /* Guard: never emit place-duplicating slop like "at the cafe at Cafe". */
      if (/\bat\s+.+\bat\s+/i.test(line)) {
        line = digestSentence(people[i].name, last.activity, null);
      }
      lines.push(line);
      entries.push({ name: people[i].name, line: line, portrait: portraitFor(people[i].name), place: last.place, activity: last.activity });
      if (lines.length >= lim) break;
    }
    if (!lines.length) {
      lines.push('Nothing much happened yet — people are just starting their day.');
      entries.push({ name: null, line: lines[0], portrait: null });
    }
    world.lastDigest = { atMinutes: Math.floor(world.clockMinutes), lines: lines.slice(), entries: entries.slice() };
    return { ok: true, lines: lines, entries: entries, atMinutes: world.lastDigest.atMinutes };
  }
  function findNpcByName(name) {
    for (var i = 0; i < world.npcs.length; i++) if (world.npcs[i].name === name) return world.npcs[i];
    return null;
  }
  function pickUpPerson(name) {
    if (world.cameraMode !== 'invisibleGod' && world.cameraMode !== 'lifeSim') {
      return { ok: false, reason: 'god-mode-only', name: name };
    }
    var npc = findNpcByName(name);
    var life = ensureLife(name);
    if (!npc && FAVORITES.indexOf(name) === -1 && !scheduleFor(name)) {
      return { ok: false, reason: 'unknown-person', name: name };
    }
    if (GOD_HAND.heldName && GOD_HAND.heldName !== name) dropPerson();
    life.held = true; life.y = 2.4; life.stumbleLeft = 0;
    if (npc) { npc.held = true; npc.state = 'held'; }
    GOD_HAND.heldName = name; GOD_HAND.mode = 'grab'; GOD_HAND.holdY = 2.4;
    world.selectedCharacter = name; world.tappedNeighbour = name;
    return { ok: true, name: name, y: life.y, mode: 'grab' };
  }
  function dropPerson() {
    var name = GOD_HAND.heldName;
    if (!name) return { ok: false, reason: 'nothing-held' };
    var life = ensureLife(name);
    life.held = false; life.y = 0; life.stumbleLeft = 1.2;
    var npc = findNpcByName(name);
    if (npc) { npc.held = false; npc.state = 'dwell'; npc.dwellLeft = 1.2; }
    GOD_HAND.heldName = null; GOD_HAND.mode = 'idle'; GOD_HAND.holdY = 0;
    /* If thrown/dropped far from home, path home or toward a friend. */
    var home = lotById(life.homeLot || homeLotFor(name));
    var dxh = (npc ? npc.x : home.x) - home.x, dzh = (npc ? npc.z : home.z) - home.z;
    var away = Math.sqrt(dxh * dxh + dzh * dzh);
    if (away > TOWN.interactRadius * 2) {
      var friend = bestFriendName(name);
      var dest = home;
      if (friend && Math.random() < 0.45) {
        var fl = ensureLife(friend);
        dest = lotById(fl.place || fl.homeLot || homeLotFor(friend));
      }
      life.seekingHome = true;
      life.place = dest.id;
      if (npc) {
        npc.targetLot = dest.id; npc.targetX = dest.x; npc.targetZ = dest.z; npc.state = 'walk';
      }
    } else {
      var sched = scheduleFor(name);
      if (sched && sched.slots) applyScheduleSlot(name, slotAtMinutes(sched.slots, world.clockMinutes), { skipSocial: true });
    }
    return { ok: true, name: name, resumed: true };
  }
  function throwHeldPerson(dx, dz) {
    var name = GOD_HAND.heldName;
    if (!name) return { ok: false, reason: 'nothing-held' };
    var life = ensureLife(name);
    var npc = findNpcByName(name);
    var vx = (dx || 0) * 4, vz = (dz || 0) * 4;
    if (npc) {
      npc.x = clamp(npc.x + vx, -21, 21);
      npc.z = clamp(npc.z + vz, -21, 21);
      npc.held = false; npc.state = 'dwell'; npc.dwellLeft = 1.5;
    }
    life.held = false; life.y = 0; life.stumbleLeft = 1.5;
    GOD_HAND.heldName = null; GOD_HAND.mode = 'throw'; GOD_HAND.throwVel = { x: vx, z: vz };
    setTimeout(function () { if (GOD_HAND.mode === 'throw') GOD_HAND.mode = 'idle'; }, 400);
    return { ok: true, name: name, thrown: true, x: npc ? npc.x : null, z: npc ? npc.z : null };
  }
  function ticklePerson(name) {
    var r = pokeFigure(name);
    var react = interactWith(name, 'tickle');
    if (r.ok) {
      var life = ensureLife(name);
      life.y = Math.max(life.y, 0.15);
      life.stumbleLeft = Math.max(life.stumbleLeft, 0.4);
    }
    return r.ok ? { ok: true, name: name, action: 'tickle', reaction: react.reaction, pokeCount: r.pokeCount, affection: r.affection, trust: r.trust } : r;
  }
  function freezePose(name) {
    var life = ensureLife(name);
    life.frozen = true;
    GOD_HAND.freezeName = name; GOD_HAND.mode = 'freeze';
    var npc = findNpcByName(name);
    if (npc) { npc.state = 'dwell'; npc.dwellLeft = 9999; npc.frozen = true; }
    return { ok: true, name: name, frozen: true };
  }
  function unfreezePose(name) {
    var life = ensureLife(name || GOD_HAND.freezeName);
    if (!life) return { ok: false, reason: 'nobody-frozen' };
    life.frozen = false;
    var n = name || life.name;
    var npc = findNpcByName(n);
    if (npc) { npc.frozen = false; npc.dwellLeft = 2; }
    if (GOD_HAND.freezeName === n) { GOD_HAND.freezeName = null; GOD_HAND.mode = 'idle'; }
    return { ok: true, name: n, frozen: false };
  }
  function focusPersonCamera(name) {
    var people = listLivingPeople();
    var row = null;
    for (var i = 0; i < people.length; i++) if (people[i].name === name) row = people[i];
    if (!row && FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-person', name: name };
    world.selectedCharacter = name;
    world.tappedNeighbour = name;
    var from = { x: world.camera.x, y: world.camera.y, z: world.camera.z };
    if (labCtx && labCtx.camera) {
      from = { x: labCtx.camera.position.x, y: labCtx.camera.position.y, z: labCtx.camera.position.z };
    }
    var to = { x: (row ? row.x : 0) + 2, y: 3.2, z: (row ? row.z : 0) + 5, target: name };
    var plan = { ok: true, character: name, worldId: world.worldId, keepsWorld: true,
      keepsModel: true, blackScreen: false, reload: false, browseOnly: true,
      camera: { from: from, to: to, durationMs: SETTINGS.cameraBounce ? 900 : 0, easing: 'easeInOutCubic' } };
    world.camera.flying = true; world.camera.flyProgress = 0;
    world.flyPlan = plan; world.flyElapsedMs = 0;
    world.camera.x = from.x; world.camera.y = from.y; world.camera.z = from.z;
    return plan;
  }
  function shrinkToEyeLevel(name) {
    var target = name || world.selectedCharacter || (world.lifeCycle && world.lifeCycle.currentName);
    if (!target) return { ok: false, reason: 'no-target' };
    var npc = findNpcByName(target);
    var life = ensureLife(target);
    var x = npc ? npc.x : lotById(life.place).x;
    var z = npc ? npc.z : lotById(life.place).z;
    var from = { x: world.camera.x, y: world.camera.y, z: world.camera.z };
    if (labCtx && labCtx.camera) from = { x: labCtx.camera.position.x, y: labCtx.camera.position.y, z: labCtx.camera.position.z };
    var to = { x: x, y: EYE_HEIGHT, z: z, target: target };
    world.selectedCharacter = target;
    /* Bridge Invisible God → first-person at that body, same world, no reload. */
    world.cameraMode = 'firstPerson';
    appliedMode = null;
    var plan = { ok: true, character: target, worldId: world.worldId, keepsWorld: true,
      keepsModel: true, blackScreen: false, reload: false, eyeLevel: true,
      camera: { from: from, to: to, durationMs: 900, easing: 'easeInOutCubic' } };
    world.camera.flying = true; world.flyPlan = plan; world.flyElapsedMs = 0;
    world.player.x = x; world.player.z = z;
    return plan;
  }
  function openPeopleWindow() {
    peopleWindowOpen = true;
    world.peopleWindowOpen = true;
    return { ok: true, open: true, people: listLivingPeople() };
  }
  function closePeopleWindow() {
    peopleWindowOpen = false;
    world.peopleWindowOpen = false;
    return { ok: true, open: false };
  }
  function togglePeopleWindow() {
    return peopleWindowOpen ? closePeopleWindow() : openPeopleWindow();
  }

  /* Parallel-lives needs — Tomodachi / Animal Crossing / Bethesda
   * packages / GTA+RDR2 ambient. Numbers exist; THEY act on them.
   * Player can optionally add/take. Low needs change mood + reaction
   * weights. Never die / pass-out-fail / caretaking HUD. No Sims
   * babysitting loop. */
  var NEED_KEYS = ['energy', 'hunger', 'hygiene', 'fun', 'social', 'comfort'];
  var NEED_LOTS = {
    hunger: ['cafe', 'house-1', 'house-2', 'house-3', 'house-4', 'house-5', 'house-6'],
    energy: ['house-1', 'house-2', 'house-3', 'house-4', 'house-5', 'house-6'],
    hygiene: ['house-1', 'house-2', 'house-3', 'house-4', 'house-5', 'house-6', 'beach'],
    fun: ['park', 'beach', 'stage', 'ring', 'town-square'],
    social: ['cafe', 'town-square', 'park', 'stage'],
    comfort: ['house-1', 'house-2', 'house-3', 'house-4', 'house-5', 'house-6', 'park']
  };
  var NEED_ACTIONS = {
    hunger: { activity: 'eating', delta: { hunger: 28, energy: 4 } },
    energy: { activity: 'resting', delta: { energy: 35, comfort: 10 } },
    hygiene: { activity: 'showering', delta: { hygiene: 32, comfort: 8 } },
    fun: { activity: 'playing', delta: { fun: 24, social: 6 } },
    social: { activity: 'chatting', delta: { social: 22, fun: 6 } },
    comfort: { activity: 'resting', delta: { comfort: 20, energy: 8 } }
  };
  function defaultNeeds() {
    return { energy: 72, hunger: 68, hygiene: 70, fun: 65, social: 60, comfort: 74 };
  }
  function moodFromNeeds(needs) {
    if (!needs) return null;
    var lowest = null, val = 101;
    for (var i = 0; i < NEED_KEYS.length; i++) {
      var k = NEED_KEYS[i];
      if (needs[k] < val) { val = needs[k]; lowest = k; }
    }
    if (val >= 45) return null;
    if (lowest === 'hunger') return val < 20 ? 'hungry' : 'peckish';
    if (lowest === 'energy') return val < 20 ? 'tired' : 'in a mood';
    if (lowest === 'hygiene') return val < 20 ? 'wants a wash' : 'in a mood';
    if (lowest === 'fun') return val < 20 ? 'bored' : 'in a mood';
    if (lowest === 'social') return val < 20 ? 'distant' : 'in a mood';
    if (lowest === 'comfort') return val < 20 ? 'cranky' : 'in a mood';
    return 'in a mood';
  }
  function applyNeedDelta(life, delta) {
    if (!life.needs) life.needs = defaultNeeds();
    Object.keys(delta || {}).forEach(function (k) {
      if (NEED_KEYS.indexOf(k) === -1) return;
      life.needs[k] = clamp(life.needs[k] + delta[k], 0, 100);
    });
    life.moodChip = moodFromNeeds(life.needs);
    life.dead = false;
    life.unplayable = false;
    return life.needs;
  }
  function decayNeeds(life, minutes) {
    if (!life.needs) life.needs = defaultNeeds();
    var hours = Math.max(0, minutes) / 60;
    if (hours <= 0) return life.needs;
    life.needs.energy = clamp(life.needs.energy - 4 * hours, 0, 100);
    life.needs.hunger = clamp(life.needs.hunger - 6 * hours, 0, 100);
    life.needs.hygiene = clamp(life.needs.hygiene - 3 * hours, 0, 100);
    life.needs.fun = clamp(life.needs.fun - 3 * hours, 0, 100);
    life.needs.social = clamp(life.needs.social - 2 * hours, 0, 100);
    life.needs.comfort = clamp(life.needs.comfort - 2 * hours, 0, 100);
    life.moodChip = moodFromNeeds(life.needs);
    life.dead = false;
    life.unplayable = false;
    return life.needs;
  }
  function pickAutonomousNeed(life) {
    var needs = life.needs || defaultNeeds();
    var trait = personalityFor(life.name);
    var candidates = [];
    for (var i = 0; i < NEED_KEYS.length; i++) {
      var k = NEED_KEYS[i];
      if (needs[k] <= 35) candidates.push({ key: k, urgency: 40 - needs[k] });
    }
    if (!candidates.length) return null;
    candidates.sort(function (a, b) { return b.urgency - a.urgency; });
    var top = candidates[0];
    var skipChance = 0.12;
    if ((top.key === 'social' || top.key === 'fun') && (trait.label === 'antisocial' || trait.label === 'independent')) skipChance = 0.55;
    if (trait.label === 'reserved' && top.key === 'social') skipChance = 0.35;
    if (Math.random() < skipChance) return { key: top.key, skipped: true };
    return { key: top.key, skipped: false };
  }
  function fulfillNeedAutonomy(name, needKey) {
    var life = ensureLife(name);
    if (life.held || life.frozen) return { ok: false, reason: 'busy' };
    var plan = NEED_ACTIONS[needKey];
    if (!plan) return { ok: false, reason: 'unknown-need' };
    var lots = NEED_LOTS[needKey] || [];
    var home = life.homeLot || homeLotFor(name);
    var destId = home;
    for (var i = 0; i < lots.length; i++) {
      if (lots[i] === home || lotById(lots[i])) { destId = lots[i]; break; }
    }
    if (needKey === 'hunger' && lots.indexOf('cafe') !== -1) destId = 'cafe';
    if (needKey === 'hygiene' && Math.random() < 0.35 && lots.indexOf('beach') !== -1) destId = 'beach';
    if (needKey === 'energy' || needKey === 'comfort') destId = home;
    var dest = lotById(destId);
    life.place = dest.id;
    life.activity = plan.activity;
    life.moodChip = 'headed to the ' + String(dest.name || dest.id).toLowerCase().replace(/^the\s+/, '');
    applyNeedDelta(life, plan.delta);
    remember(name, dest.id, plan.activity);
    var npc = findNpcByName(name);
    if (npc && !npc.held) {
      npc.targetLot = dest.id; npc.targetX = dest.x; npc.targetZ = dest.z;
      npc.state = 'walk'; npc.activity = plan.activity; npc.place = dest.id;
    }
    return { ok: true, name: name, need: needKey, place: dest.id, activity: plan.activity, needs: life.needs, moodChip: life.moodChip };
  }
  function tickNeedsAutonomy(dtMinutes) {
    var names = Object.keys(world.lives || {});
    for (var i = 0; i < names.length; i++) {
      var name = names[i];
      var life = ensureLife(name);
      if (life.held || life.frozen) continue;
      decayNeeds(life, dtMinutes);
      var pick = pickAutonomousNeed(life);
      if (pick && pick.skipped) {
        try {
          var md = ensureMind(name);
          md.deepenSpiral(8, 'skipped ' + pick.key);
          life.spiral = md.spiral; life.spiralState = md.spiralState;
          life.moodChip = md.spiralState || life.moodChip;
        } catch (eSkip) {}
        continue;
      }
      if (!pick) continue;
      if (life.needs[pick.key] > 28 && Math.random() > 0.08) continue;
      fulfillNeedAutonomy(name, pick.key);
      try { ensureMind(name).easeSpiral(5, 'self-care ' + pick.key); } catch (eCare) {}
    }
  }
  function playerNeedAction(name, action, opts) {
    opts = opts || {};
    var life = ensureLife(name);
    var adult = ensureAdult(name);
    var tone = opts.tone || 'ordinary';
    if (tone === 'nsfw' && (!adult.consentOn || adult.stopped)) {
      return { ok: false, reason: 'consent-required', tone: tone, reaction: 'stop', dead: false, unplayable: false };
    }
    if (adult.stopped && (tone === 'romantic' || tone === 'nsfw')) {
      return { ok: false, reason: 'stopped', tone: tone, reaction: 'stop', dead: false, unplayable: false };
    }
    var delta = {};
    var activity = action;
    var place = life.place;
    if (action === 'bringFood' || action === 'takeOutToEat') {
      delta = { hunger: 30, fun: 6, social: 8, comfort: 4 };
      activity = action === 'takeOutToEat' ? 'eating out' : 'eating';
      place = action === 'takeOutToEat' ? 'cafe' : (life.place || homeLotFor(name));
    } else if (action === 'suggestShower') {
      delta = { hygiene: 34, comfort: 10 };
      activity = 'showering';
      place = life.homeLot || homeLotFor(name);
    } else if (action === 'takeSwimming') {
      delta = { fun: 22, hygiene: 12, energy: -6, social: 8 };
      activity = 'swimming';
      place = 'beach';
    } else {
      return { ok: false, reason: 'unknown-action', dead: false, unplayable: false };
    }
    if (tone === 'romantic') { delta.social = (delta.social || 0) + 10; delta.fun = (delta.fun || 0) + 6; }
    if (tone === 'nsfw' && adult.consentOn) {
      delta.social = (delta.social || 0) + 8;
      adult.intensity = clamp(adult.intensity + 10, 0, 100);
    }
    applyNeedDelta(life, delta);
    life.place = place;
    life.activity = activity;
    life.moodChip = moodFromNeeds(life.needs) || activity;
    try {
      var mindRescue = ensureMind(name);
      mindRescue.easeSpiral(14, action);
      life.spiral = mindRescue.spiral;
      life.spiralState = mindRescue.spiralState;
    } catch (eRescue) {}
    remember(name, place, activity);
    var npc = findNpcByName(name);
    if (npc && !npc.held) {
      var dest = lotById(place);
      npc.targetLot = dest.id; npc.targetX = dest.x; npc.targetZ = dest.z;
      npc.state = 'walk'; npc.activity = activity; npc.place = place;
    }
    var reactKind = tone === 'nsfw' ? 'kink' : 'talk';
    var react = interactWith(name, reactKind, { withName: opts.withName });
    return {
      ok: true, name: name, action: action, tone: tone,
      needs: life.needs, moodChip: life.moodChip, place: place, activity: activity,
      reaction: react.reaction, intensity: adult.intensity, consentOn: adult.consentOn,
      dead: false, unplayable: false
    };
  }
  function forceNeeds(name, values) {
    var life = ensureLife(name);
    life.needs = defaultNeeds();
    Object.keys(values || {}).forEach(function (k) {
      if (NEED_KEYS.indexOf(k) !== -1) life.needs[k] = clamp(values[k], 0, 100);
    });
    life.moodChip = moodFromNeeds(life.needs);
    life.dead = false;
    life.unplayable = false;
    return life.needs;
  }


  /* Neural minds — Generative Agents memory/retrieve/reflect/plan +
   * PIANO parallel modules (Sid/Altera). Uses lab-living-mind.js when
   * loaded; deterministic local scorer (no paid LLM). */
  var MindAPI = (typeof PhysicsLabLivingMind !== 'undefined') ? PhysicsLabLivingMind : null;
  var minds = {};
  function ensureMind(name) {
    if (minds[name]) return minds[name];
    if (!MindAPI || !MindAPI.createMind) {
      minds[name] = {
        name: name, stream: [], spiral: 0, spiralState: null, mood: 'steady', dayPlan: null, lastThinkMin: -1,
        observe: function (t, i) { this.stream.push({ text: t, importance: i || 3, kind: 'observation', tokens: String(t).toLowerCase().split(/\s+/), clockMin: world.clockMinutes || 0 }); return this.stream[this.stream.length - 1]; },
        retrieve: function () { return this.stream.slice(-5).map(function (m) { return { mem: m, score: 1 }; }); },
        reflect: function () { return null; },
        plan: function () { return { day: null, hour: null, next: null }; },
        think: function () { return { proposals: [], chosen: { action: 'idle' }, spiral: this.spiral, spiralState: this.spiralState }; },
        deepenSpiral: function (a) { this.spiral = Math.min(100, (this.spiral || 0) + (a || 8)); if (this.spiral >= 25) this.spiralState = 'withdrawn'; if (this.spiral >= 40) this.spiralState = 'messy'; if (this.spiral >= 55) this.spiralState = 'obsessive'; if (this.spiral >= 70) this.spiralState = 'hostile'; if (this.spiral >= 85) this.spiralState = 'broken-down'; return this; },
        easeSpiral: function (a) { this.spiral = Math.max(0, (this.spiral || 0) - (a || 12)); if (this.spiral < 25) this.spiralState = null; return this; },
        perceive: function (t, i) { return this.observe(t, i); },
        act: function () { return null; },
        complete: function () { return null; },
        personality: PERSON_TRAITS[name] || 'friendly'
      };
      return minds[name];
    }
    var mind = MindAPI.createMind(name, {
      personality: PERSON_TRAITS[name] || 'friendly',
      clockMinutes: function () { return world.clockMinutes || 0; }
    });
    minds[name] = mind;
    mind.observe(name + ' wakes into the living town.', 4);
    return mind;
  }
  function broadcastTownEvent(text, importance) {
    var names = Object.keys(world.lives || {});
    for (var i = 0; i < names.length; i++) {
      ensureMind(names[i]).perceive(names[i] + ' notices: ' + text, importance == null ? 5 : importance);
    }
    return { ok: true, heardBy: names.length };
  }
  function tickMinds(dtMinutes) {
    var names = Object.keys(world.lives || {});
    for (var i = 0; i < names.length; i++) {
      var name = names[i];
      var life = ensureLife(name);
      var mind = ensureMind(name);
      mind.personality = life.personality || PERSON_TRAITS[name] || 'friendly';
      if (!mind.dayPlan || (Math.floor(world.clockMinutes / 60) !== Math.floor((mind.lastThinkMin || 0) / 60))) {
        mind.plan(world.clockMinutes);
        mind.lastThinkMin = world.clockMinutes;
      }
      var needs = life.needs || defaultNeeds();
      var lowest = 'hunger', lowVal = needs.hunger;
      NEED_KEYS.forEach(function (k) { if (needs[k] < lowVal) { lowest = k; lowVal = needs[k]; } });
      var nearby = null;
      var here = peopleAtLot(life.place, TOWN.interactRadius);
      for (var h = 0; h < here.length; h++) if (here[h] !== name) { nearby = here[h]; break; }
      var thought = mind.think({
        lowestNeed: lowest,
        lowestNeedValue: lowVal,
        nearbyName: nearby,
        roll: Math.random()
      });
      if (thought.chosen && thought.chosen.action === 'self-care' && thought.chosen.need) {
        fulfillNeedAutonomy(name, thought.chosen.need);
      } else if (thought.chosen && thought.chosen.action === 'skip-care') {
        life.moodChip = mind.spiralState || 'in a mood';
      } else if (thought.chosen && thought.chosen.action === 'withdraw') {
        life.moodChip = 'withdrawn';
      }
      if (mind.spiralState) life.moodChip = mind.spiralState;
      life.spiral = mind.spiral;
      life.spiralState = mind.spiralState;
      life.dead = false;
      life.unplayable = false;
    }
  }


  /* Living reactions — Bethesda package interrupt + resume, Rockstar
   * ambient encounters, adult/NSFW preference+reaction tables as OUR
   * data (HS2/Koikatsu/HuniePop/House Party patterns only). Never
   * copies commercial assets. Consent + Stop from v4-life stay on top. */
  var REACTION_IDS = ['satisfied', 'joyful', 'curious', 'shy', 'into-it', 'over-attracted', 'obsessed', 'not-into-it', 'stop'];
  var PERSON_PREFS = {
    /* hidden preference tags + one unexpectedLike (surprise path). */
    'Qhala': { seeks: ['talk', 'tickle'], refuses: [], unexpectedLike: 'kink' },
    'Adri': { seeks: ['talk', 'poke'], refuses: [], unexpectedLike: null },
    'Kiriko': { seeks: ['talk'], refuses: ['grab'], unexpectedLike: 'kink' },
    'Pond': { seeks: ['talk', 'tickle'], refuses: [], unexpectedLike: null },
    'Daldri': { seeks: ['talk', 'poke'], refuses: [], unexpectedLike: null },
    'Conduit': { seeks: ['talk'], refuses: ['kink'], unexpectedLike: null },
    'Orn': { seeks: [], refuses: ['talk', 'tickle'], unexpectedLike: 'talk' },
    'KirillVolkov': { seeks: [], refuses: ['tickle', 'poke'], unexpectedLike: null },
    'Scarlett': { seeks: ['talk'], refuses: [], unexpectedLike: 'kink' },
    'Essi': { seeks: ['talk'], refuses: ['grab'], unexpectedLike: null },
    'MrSmith': { seeks: ['talk'], refuses: ['kink'], unexpectedLike: null },
    "Lae'zel": { seeks: ['talk'], refuses: ['tickle'], unexpectedLike: 'kink' }
  };
  function prefsFor(name) {
    return PERSON_PREFS[name] || { seeks: ['talk'], refuses: [], unexpectedLike: null };
  }
  function ensureAdult(name) {
    var life = ensureLife(name);
    if (!life.adult) life.adult = { consentOn: false, intensity: 0, stopped: false, kinkBeat: false };
    return life.adult;
  }
  function adultSetConsent(name, on) {
    var a = ensureAdult(name);
    a.consentOn = !!on;
    if (!on) { a.intensity = 0; a.kinkBeat = false; }
    a.stopped = false;
    return a;
  }
  function adultStop(name) {
    var a = ensureAdult(name);
    a.stopped = true; a.intensity = 0; a.consentOn = false; a.kinkBeat = false;
    try { var lifeStop = ensureLife(name); lifeStop.activeItem = null; lifeStop.itemUseUntilMs = 0; } catch (eAI) {}
    var life = ensureLife(name);
    life.lastReaction = 'stop';
    life.reactionAnim = 'stop';
    try {
      var BL = root.PhysicsLabBodyLoop;
      if (BL) life.bodySnap = BL.zeroAdultBody(life);
    } catch (eStopBody) {}
    try {
      var DL = root.PhysicsLabDriveLoop;
      if (DL) life.driveSnap = DL.clearHeadspace(life);
    } catch (eStopDrv) {}
    return a;
  }
  function pickReaction(name, kind, opts) {
    opts = opts || {};
    var life = ensureLife(name);
    var trait = personalityFor(name);
    var prefs = prefsFor(name);
    var adult = ensureAdult(name);
    var bonds = bondsFor(name);
    var top = bonds[0] ? bonds[0].score : 0;
    if (kind === 'kink' || kind === 'posed') {
      if (!adult.consentOn || adult.stopped) return { id: 'stop', weight: 1, blocked: true };
    }
    if (prefs.refuses.indexOf(kind) !== -1 && prefs.unexpectedLike !== kind) {
      return { id: 'not-into-it', weight: 1 };
    }
    var weights = {
      satisfied: 10, joyful: 8, curious: 12, shy: 10,
      'into-it': 10, 'over-attracted': 2, obsessed: 1,
      'not-into-it': 6, stop: 0
    };
    if (prefs.seeks.indexOf(kind) !== -1) {
      weights.satisfied += 12; weights.joyful += 8; weights['into-it'] += 10; weights['not-into-it'] = Math.max(0, weights['not-into-it'] - 4);
    }
    if (prefs.unexpectedLike === kind && adult.consentOn) {
      /* Reserved/unlikely surprise path — can still land satisfied/joyful/obsessed. */
      weights.satisfied += 18; weights.joyful += 14; weights['into-it'] += 12;
      weights['over-attracted'] += 8; weights.obsessed += 6; weights.shy += 4;
      weights['not-into-it'] = Math.max(0, weights['not-into-it'] - 6);
    }
    if (trait.label === 'reserved' || trait.label === 'antisocial') {
      weights.shy += 10; weights.curious += 4; weights.joyful = Math.max(2, weights.joyful - 4);
    }
    var needsN = life.needs || defaultNeeds();
    if (needsN.hunger < 25 || needsN.energy < 25) {
      weights['not-into-it'] += 6; weights.shy += 4; weights.joyful = Math.max(1, weights.joyful - 4);
    }
    if (needsN.social < 25) { weights.curious += 6; weights['into-it'] += 4; }
    if (needsN.fun < 25) { weights.joyful += 4; weights.curious += 4; }
    var sp = life.spiral || 0;
    if (sp >= 55) { weights['not-into-it'] += 8; weights.joyful = Math.max(0, weights.joyful - 6); }
    if (sp >= 70) { weights.obsessed += 6; weights['over-attracted'] += 4; }
    if (life.spiralState === 'hostile') { weights['not-into-it'] += 10; weights.shy += 4; }
    if (life.spiralState === 'withdrawn') { weights.shy += 12; weights.curious = Math.max(1, weights.curious - 4); }
    if (trait.label === 'social' || trait.label === 'friendly') {
      weights.joyful += 6; weights.satisfied += 4; weights.curious += 4;
    }
    if (top >= 55) { weights['into-it'] += 6; weights.satisfied += 4; }
    if (top >= 80 && adult.consentOn) { weights['over-attracted'] += 6; weights.obsessed += 4; }
    if (kind === 'grab') { weights.shy += 6; weights.curious += 4; }
    if (kind === 'tickle' || kind === 'poke') { weights.joyful += 8; weights.satisfied += 4; }
    if (adult.stopped) { weights.stop = 100; }
    try {
      var DLw = root.PhysicsLabDriveLoop;
      if (DLw) {
        var mods = DLw.reactionWeightMods(life);
        var mk = Object.keys(mods);
        for (var mi = 0; mi < mk.length; mi++) {
          if (weights[mk[mi]] != null) weights[mk[mi]] = Math.max(0, weights[mk[mi]] + mods[mk[mi]]);
        }
      }
    } catch (eW) {}
    var total = 0, ids = Object.keys(weights);
    for (var i = 0; i < ids.length; i++) total += Math.max(0, weights[ids[i]]);
    if (opts.forceId && weights[opts.forceId] != null) return { id: opts.forceId, weight: weights[opts.forceId] };
    var roll = (opts.roll != null ? opts.roll : Math.random()) * total;
    var acc = 0;
    for (var j = 0; j < ids.length; j++) {
      acc += Math.max(0, weights[ids[j]]);
      if (roll <= acc) return { id: ids[j], weight: weights[ids[j]], total: total };
    }
    return { id: 'curious', weight: 1, total: total };
  }
  function applyReactionAnim(name, reactionId) {
    var life = ensureLife(name);
    life.lastReaction = reactionId;
    life.reactionAnim = reactionId;
    life.reactionUntil = (world.clockMinutes || 0) + 2;
    var npc = findNpcByName(name);
    if (npc) {
      npc.pokePulse = Math.max(npc.pokePulse || 0, reactionId === 'not-into-it' || reactionId === 'stop' ? 0.4 : 1.0);
      npc.headYaw = reactionId === 'shy' ? -0.5 : (reactionId === 'joyful' || reactionId === 'satisfied' ? 0.45 : npc.headYaw);
      if (reactionId === 'stop' || reactionId === 'not-into-it') {
        npc.state = 'dwell'; npc.dwellLeft = Math.max(npc.dwellLeft || 0, 2);
      }
    }
    /* Clip gap bookkeeping: prefer a real reaction clip on the GLB when present. */
    if (!world.owedClips) world.owedClips = {};
    if (!world.owedClips[name]) world.owedClips[name] = [];
    var want = 'react_' + reactionId;
    if (world.owedClips[name].indexOf(want) === -1) world.owedClips[name].push(want);
    return { reaction: reactionId, anim: reactionId, owedClip: want };
  }
  function interactWith(name, kind, opts) {
    opts = opts || {};
    kind = kind || 'talk';
    var life = ensureLife(name);
    var adult = ensureAdult(name);
    /* Interrupt current AI package (Bethesda), then they resume. */
    var npc = findNpcByName(name);
    if (npc && npc.state === 'walk') {
      life.packageInterrupted = true;
      life.resumeLot = life.place || life.homeLot || homeLotFor(name);
    }
    if (kind === 'kink' || kind === 'posed') {
      if (!adult.consentOn || adult.stopped) {
        var blocked = applyReactionAnim(name, 'stop');
        return { ok: false, reason: 'consent-required', reaction: 'stop', name: name, intensity: adult.intensity };
      }
      adult.kinkBeat = true;
      adult.intensity = clamp(adult.intensity + (opts.intensityDelta == null ? 12 : opts.intensityDelta), 0, 100);
    }
    var picked = pickReaction(name, kind, opts);
    if (picked.blocked) {
      applyReactionAnim(name, 'stop');
      return { ok: false, reason: 'consent-required', reaction: 'stop', name: name, intensity: adult.intensity };
    }
    var anim = applyReactionAnim(name, picked.id);
    /* Relationship meters (HuniePop / Mass Effect rhyme with relate()). */
    var delta = 0;
    if (picked.id === 'satisfied' || picked.id === 'joyful' || picked.id === 'into-it') delta = 4;
    else if (picked.id === 'curious' || picked.id === 'shy') delta = 2;
    else if (picked.id === 'over-attracted') delta = 6;
    else if (picked.id === 'obsessed') delta = 8;
    else if (picked.id === 'not-into-it') delta = -3;
    else if (picked.id === 'stop') delta = -8;
    if (opts.withName) relatePair(name, opts.withName, delta);
    else bumpRelationship(name, delta, delta > 0 ? 1 : -1);
    if (picked.id === 'obsessed' || picked.id === 'over-attracted') {
      /* Still must respect Stop — intensity only while consentOn. */
      if (adult.consentOn) adult.intensity = clamp(adult.intensity + 5, 0, 100);
    }
    /* Resume package after a short reaction beat. */
    if (life.packageInterrupted) {
      life.seekingHome = false;
      var dest = lotById(life.resumeLot || life.place || homeLotFor(name));
      life.place = dest.id;
      if (npc) {
        npc.targetLot = dest.id; npc.targetX = dest.x; npc.targetZ = dest.z;
        npc.state = 'walk';
      }
      life.packageInterrupted = false;
    }
    var bodySnap = null;
    try {
      var BL = root.PhysicsLabBodyLoop;
      if (BL) {
        bodySnap = BL.applyInteractToBody(life, kind, {
          reactionId: picked.id,
          itemId: opts.itemId || null,
          dt: opts.dt == null ? 1 : opts.dt
        });
        life.bodySnap = bodySnap;
        /* Neuro bonding/stress feeds spiral + relate lightly. */
        if (bodySnap && bodySnap.neuro) {
          if (bodySnap.neuro.stress > 70) {
            try { ensureMind(name).deepenSpiral(4); } catch (eSp) {}
          } else if (bodySnap.neuro.bonding > 60 && bodySnap.neuro.comfort > 40) {
            try { ensureMind(name).easeSpiral(3); } catch (eEs) {}
          }
          life.spiral = (minds[name] && minds[name].spiral) || life.spiral || 0;
          life.spiralState = (minds[name] && minds[name].spiralState) || life.spiralState || null;
        }
      }
    } catch (eBodyLoop) {}
    var driveSnap = null;
    try {
      var DL = root.PhysicsLabDriveLoop;
      if (DL) {
        driveSnap = DL.noteEncounter(life, {
          reactionId: picked.id,
          dt: opts.dt == null ? 1 : opts.dt,
          seductionDelta: (kind === 'kink' || kind === 'posed' || kind === 'item') ? 6 : 2
        });
        life.driveSnap = driveSnap;
        try {
          ensureMind(name).observe(
            name + ' felt ' + picked.id + ' (stage ' + (driveSnap.stage || 'idle') + ').',
            driveSnap.headspace > 40 ? 6 : 3
          );
        } catch (eMem) {}
      }
    } catch (eDrv) {}
    var chipsOut = [];
    try {
      if (root.PhysicsLabBodyLoop) chipsOut = root.PhysicsLabBodyLoop.bodyChips(life);
    } catch (eCh) {}
    return {
      ok: true, name: name, kind: kind, reaction: picked.id,
      anim: anim.anim, intensity: adult.intensity, consentOn: adult.consentOn,
      owedClip: anim.owedClip, personality: life.personality,
      body: bodySnap, drives: driveSnap,
      chips: chipsOut
    };
  }

  /** Item use: only if the toy file is catalogued. Drives arousal/jiggle via body loop. */
  function interactWithItem(name, itemId, opts) {
    opts = opts || {};
    var BL = root.PhysicsLabBodyLoop;
    if (!BL || !BL.TOY_CATALOG[itemId]) {
      return { ok: false, reason: 'unknown-or-missing-item', itemId: itemId };
    }
    var adult = ensureAdult(name);
    if (!adult.consentOn || adult.stopped) {
      adultStop(name);
      return { ok: false, reason: 'consent-required', itemId: itemId, reaction: 'stop', intensity: 0 };
    }
    opts.itemId = itemId;
    opts.intensityDelta = opts.intensityDelta == null ? 10 : opts.intensityDelta;
    var r = interactWith(name, 'item', opts);
    if (r && r.ok) {
      var life = ensureLife(name);
      life.activeItem = itemId;
      life.itemReaction = r.reaction || 'into-it';
      life.itemUseUntilMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + (opts.durationMs == null ? 8000 : opts.durationMs);
      /* Kick featured / model Verlet chains */
      try {
        if (featuredRoot && featuredRoot.userData.v6Jiggle) featuredRoot.userData.v6Jiggle.impulse();
        if (labCtx && labCtx.model && labCtx.model.userData.v6Jiggle) labCtx.model.userData.v6Jiggle.impulse();
      } catch (eKick) {}
      r.activeItem = itemId;
      r.itemUseMs = opts.durationMs == null ? 8000 : opts.durationMs;
    }
    return r;
  }


  /* Buildings block the player: centre + radius, in world units.
   * Pushing out (not walking through) is the honest version of
   * collision for a town this size; a full NavMesh is a later
   * step, not faked here. */
  var OBSTACLES = [
    { x: -160, z: -40, r: 3.2, name: 'House 1' },
    { x: -200, z: -8, r: 3.2, name: 'House 2' },
    { x: -176, z: 48, r: 3.2, name: 'House 3' },
    { x: 48, z: -36, r: 3.2, name: 'Cafe' },
    { x: 0, z: 72, r: 3.6, name: 'Concert Stage' },
    { x: 96, z: -140, r: 3.2, name: 'Boxing Ring' }
  ];
  /* GAP-FILL 2026-11-04 (own code, no commercial code copied):
   * Named-building AABB push-out. The circles above are kept as a
   * broad-phase (porch / stage apron included), but a push-out that
   * cannot name its building is not a demonstration. Each AABB below
   * matches the building's own main box in buildTown, so the name in
   * the result is the building the player was actually inside:
   * House 1 and Cafe are 3 x 3 boxes (half-extent 1.5); Concert
   * Stage is a 5 x 3 platform (half 2.5 / 1.5); Boxing Ring is a
   * 4 x 4 platform (half 2 / 2). The player is treated as a circle
   * of radius 0.35 (the capsule figure's body is ~0.34 wide).
   * Resolution is the minimum-translation-vector (MTV) pattern used
   * by Godot's CharacterBody / Jolt depenetration and by classic
   * AABB tutorials: closest point on the box, push along that
   * vector; if the centre is exactly inside the box, push along
   * the axis of least penetration. Tangential movement is kept,
   * so walking along a wall slides instead of sticking. */
  var PLAYER_RADIUS = 0.35;
  var BUILDINGS = WORLD_LOTS.filter(function (lot) {
    return lot.kind === 'house' || lot.kind === 'cafe' || lot.kind === 'stage' || lot.kind === 'ring';
  }).map(function (lot) {
    var hx = lot.kind === 'stage' ? 2.5 : (lot.kind === 'ring' ? 2 : 1.5);
    var hz = lot.kind === 'stage' ? 1.5 : (lot.kind === 'ring' ? 2 : 1.5);
    return { id: lot.id, name: lot.name, minX: lot.x - hx, maxX: lot.x + hx, minZ: lot.z - hz, maxZ: lot.z + hz };
  });
  function resolveBuildingCollision(x, z) {
    var px = x, pz = z, building = null, mtv = { x: 0, z: 0 }, pushed = false;
    for (var pass = 0; pass < 3; pass++) {
      var moved = false;
      for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i];
        var cx = clamp(px, b.minX, b.maxX), cz = clamp(pz, b.minZ, b.maxZ);
        var dx = px - cx, dz = pz - cz, d = Math.sqrt(dx * dx + dz * dz);
        if (d < PLAYER_RADIUS) {
          if (d > 0) { px = cx + dx / d * PLAYER_RADIUS; pz = cz + dz / d * PLAYER_RADIUS; mtv = { x: px - x, z: pz - z }; }
          else {
            var penX = Math.min(px - b.minX, b.maxX - px), penZ = Math.min(pz - b.minZ, b.maxZ - pz);
            if (penX <= penZ) { px = (px - b.minX <= b.maxX - px) ? b.minX - PLAYER_RADIUS : b.maxX + PLAYER_RADIUS; }
            else { pz = (pz - b.minZ <= b.maxZ - pz) ? b.minZ - PLAYER_RADIUS : b.maxZ + PLAYER_RADIUS; }
            mtv = { x: px - x, z: pz - z };
          }
          if (!building) building = b;
          pushed = true; moved = true;
        }
      }
      for (var j = 0; j < OBSTACLES.length; j++) {
        var o = OBSTACLES[j];
        var ox = px - o.x, oz = pz - o.z, od = Math.sqrt(ox * ox + oz * oz);
        if (od < o.r && od > 0) { px = o.x + ox / od * o.r; pz = o.z + oz / od * o.r; if (!building) building = { id: null, name: o.name }; pushed = true; moved = true; }
        else if (od === 0) { px = o.x + o.r; pz = o.z; if (!building) building = { id: null, name: o.name }; pushed = true; moved = true; }
      }
      if (!moved) break;
    }
    return { ok: true, x: px, z: pz, pushed: pushed, building: building ? building.name : null, buildingId: building ? building.id : null, mtv: mtv };
  }

  var SETTINGS = {
    hudClock: true, hudMinimap: true, hudHealth: true,
    brightLighting: true, reducedTransparency: false,
    cameraBounce: true, showPlayer: true
  };
  function loadSettings() {
    if (!hasStorage()) return;
    try {
      var raw = localStorage.getItem('physiqueLabV6Settings');
      if (raw) { var s = JSON.parse(raw); for (var k in s) if (k in SETTINGS) SETTINGS[k] = !!s[k]; }
    } catch (e) { /* keep defaults, never crash on bad saved data */ }
  }
  function saveSettings() {
    if (!hasStorage()) return;
    try { localStorage.setItem('physiqueLabV6Settings', JSON.stringify(SETTINGS)); } catch (e) {}
  }
  loadSettings();

  var PHYSICS = { stiffness: 60, damping: 1.4, gravity: -9.8 };
  var MAKER = { height: 50, build: 50, hair: 50 };

  var world = {
    running: true, alwaysOn: true, worldId: 'physique-lab-world-1',
    clockMinutes: 9 * 60, selectedCharacter: null, cameraMode: 'invisibleGod',
    frameCount: 0, lastFrameAt: 0, stopped: false,
    lives: {}, peopleWindowOpen: false, digestOpen: false, lastDigest: null, godHand: GOD_HAND, bonds: {},
    lifeCycle: { index: -1, currentName: null, currentFile: null, currentClip: null, nextAtMs: 0, loading: false, swaps: 0 },
    money: 120,
    needs: { energy: 80, hunger: 70, mood: 70, fun: 60, social: 50, comfort: 75 },
    relationships: {},
    camera: { x: 0, y: TOWN.cameraGodY, z: TOWN.cameraGodZ, target: 'town-square', flying: false, flyProgress: 0 },
    player: { x: 0, z: 8, moving: false, pokePulse: 0, pokeCount: 0 },
    quests: [
      { id: 'visit-all', name: 'Walk the town', detail: 'Visit Town Square, Park and Beach', steps: ['town-square', 'park', 'beach'], done: {}, complete: false },
      { id: 'meet-3', name: 'Meet three neighbours', detail: 'Poke or talk to 3 different NPCs', steps: [], met: [], complete: false },
      { id: 'cafe-rest', name: 'Rest at the Cafe', detail: 'Go to the Cafe and rest', steps: ['cafe'], done: {}, complete: false }
    ],
    renderState: { state: 'loading', step: 1, steps: 3, error: null },
    /* Distant neighbours stay capsule stand-ins (prototype look).
     * Featured living character is a real GLB from LIFE_ROSTER. */
    npcs: FAVORITES.slice(0, 16).map(function (name, i) {
      var lotId = homeLotFor(name);
      var lot = lotById(lotId);
      return { name: name, lot: lotId, x: lot.x + (i % 3) - 1, z: lot.z + ((i * 0.7) % 3) - 1,
        targetLot: lotId, targetX: lot.x, targetZ: lot.z,
        state: 'sandbox', dwellLeft: 4 + (i % 5), walking: false,
        breathPhase: 0, armSwing: 0, headYaw: 0, pokePulse: 0, pokeCount: 0 };
    }),
    tick: function (dtSeconds) {
      if (!this.running) return this;
      this.frameCount += 1; this.lastFrameAt = Date.now();
      /* Accelerated in-game clock so a player on the menu can SEE
       * schedule activity change (Stardew tables). CLOCK_SCALE game
       * minutes per real second; default 48 → a day in ~30s. */
      this.clockMinutes = (this.clockMinutes + dtSeconds * CLOCK_SCALE) % (24 * 60);
      if (this.player.pokePulse > 0) this.player.pokePulse = Math.max(0, this.player.pokePulse - dtSeconds * 2);
      try { advanceAllSchedules(); } catch (eSched) {}
      try { tickNeedsAutonomy((dtSeconds || 0) * (CLOCK_SCALE || 48) / 60); } catch (eNeed) {}
      try { tickMinds((dtSeconds || 0) * (CLOCK_SCALE || 48) / 60); } catch (eMindTick) {}
      for (var i = 0; i < this.npcs.length; i++) {
        var npc = this.npcs[i];
        var life = ensureLife(npc.name);
        npc.breathPhase = (npc.breathPhase + dtSeconds / 4) % 1;
        npc.armSwing = (npc.armSwing + dtSeconds * 2.2) % (Math.PI * 2);
        npc.headYaw = Math.sin(this.frameCount / 60 + i) * 0.3;
        if (npc.pokePulse > 0) npc.pokePulse = Math.max(0, npc.pokePulse - dtSeconds * 2);
        if (life.stumbleLeft > 0) life.stumbleLeft = Math.max(0, life.stumbleLeft - dtSeconds);
        if (life.held) {
          npc.state = 'held';
          life.y = GOD_HAND.holdY || 2.4;
          continue;
        }
        if (life.frozen || npc.frozen) {
          npc.state = 'dwell';
          continue;
        }
        if (life.stumbleLeft > 0) {
          npc.state = 'dwell';
          continue;
        }
        /* Off-screen life still ticks (GTA/Minecraft sim-distance). */
        var lifeNow = ensureLife(npc.name);
        if (lifeNow.seekingHome) {
          var homeLot = lotById(lifeNow.homeLot || homeLotFor(npc.name));
          npc.targetLot = homeLot.id; npc.targetX = homeLot.x; npc.targetZ = homeLot.z;
          npc.state = 'walk';
        } else if (lifeNow.place && lifeNow.place !== npc.targetLot && npc.state !== 'sandbox') {
          var lotSched = lotById(lifeNow.place);
          npc.targetLot = lotSched.id;
          npc.targetX = lotSched.x + (Math.random() * 2 - 1) * TOWN.sandboxRadius * 0.3;
          npc.targetZ = lotSched.z + (Math.random() * 2 - 1) * TOWN.sandboxRadius * 0.3;
          npc.state = 'walk';
        }
        if (npc.state === 'dwell' || npc.state === 'sandbox') {
          npc.dwellLeft -= dtSeconds;
          /* Sandbox wander inside lot radius (Skyrim AI package). */
          if (npc.state === 'sandbox' && (this.frameCount + i) % 40 === 0) {
            var lotW = lotById(npc.lot || npc.targetLot);
            npc.targetX = lotW.x + (Math.random() * 2 - 1) * TOWN.sandboxRadius;
            npc.targetZ = lotW.z + (Math.random() * 2 - 1) * TOWN.sandboxRadius;
            npc.state = 'walk';
            npc.dwellLeft = 3 + (i % 4);
          }
          if (npc.dwellLeft <= 0) {
            /* Meet neighbours at this lot; personality drives relate(). */
            var here = peopleAtLot(npc.lot || npc.targetLot, TOWN.interactRadius);
            var trait = personalityFor(npc.name);
            for (var hi = 0; hi < here.length; hi++) {
              if (here[hi].name === npc.name) continue;
              relatePair(npc.name, here[hi].name, trait.relateDelta);
            }
            if (lifeNow.place && lifeNow.place !== (npc.lot || npc.targetLot)) {
              var lotGo = lotById(lifeNow.place);
              npc.targetLot = lotGo.id; npc.targetX = lotGo.x; npc.targetZ = lotGo.z;
              npc.state = 'walk';
            } else {
              npc.state = 'sandbox';
              npc.dwellLeft = 5 + (i % 4) * 2;
            }
          }
        } else if (npc.state === 'held') {
          npc.state = 'walk';
        } else {
          var dx = npc.targetX - npc.x, dz = npc.targetZ - npc.z;
          var dist = Math.sqrt(dx * dx + dz * dz);
          var step = TOWN.walkSpeed * dtSeconds;
          if (dist <= Math.max(step, 0.35)) {
            npc.x = npc.targetX; npc.z = npc.targetZ; npc.lot = npc.targetLot;
            if (lifeNow.seekingHome && (npc.lot === (lifeNow.homeLot || homeLotFor(npc.name)))) {
              lifeNow.seekingHome = false;
            }
            npc.state = 'sandbox'; npc.dwellLeft = 6 + (i % 3) * 3;
          } else if (dist > 0) {
            npc.x += dx / dist * step; npc.z += dz / dist * step;
            npc.x = clamp(npc.x, TOWN.bounds.minX, TOWN.bounds.maxX);
            npc.z = clamp(npc.z, TOWN.bounds.minZ, TOWN.bounds.maxZ);
          }
        }
      }
      return this;
    }
  };
  /* Relationships are real state, not fixed 50/50 labels (2026-11-03
   * headed fix: poking never changed Affection/Trust on screen
   * because the cards always printed 50). Poke and Talk change
   * these numbers, and the cards print the live numbers. */
  FAVORITES.forEach(function (name) {
    world.relationships[name] = { affection: 50, trust: 50, pokeCount: 0 };
  });
  /* Seed schedule lives for every LIFE_ROSTER + capsule NPC person. */
  try {
    LIFE_ROSTER.forEach(function (e) { ensureLife(e.name); });
    world.npcs.forEach(function (n) { ensureLife(n.name); });
    advanceAllSchedules();
  } catch (eSeed) {}
  function bumpRelationship(name, affectionDelta, trustDelta) {
    var r = world.relationships[name];
    if (!r) { r = { affection: 50, trust: 50, pokeCount: 0 }; world.relationships[name] = r; }
    r.affection = clamp(r.affection + affectionDelta, 0, 100);
    r.trust = clamp(r.trust + trustDelta, 0, 100);
    return r;
  }
  function markVisit(lotId) {
    world.quests.forEach(function (q) {
      if (q.steps.indexOf(lotId) !== -1) q.done[lotId] = true;
      if (q.steps.length && q.steps.every(function (s) { return q.done[s]; })) q.complete = true;
    });
  }
  /* Player position persistence (2026-11-03 re-entry fix): the
   * position is stored in the session on every move and on exit,
   * and restored on re-enter for the same world id, so re-entry
   * never silently resets the player to spawn. A brand-new world
   * id (none exists yet — the world id is constant) would start
   * at spawn. This is session storage, never uploaded. */
  var PLAYER_POS_KEY = 'physiqueLabWorldPlayer';
  function savePlayerPosition() {
    if (!hasStorage()) return;
    try { localStorage.setItem(PLAYER_POS_KEY, JSON.stringify({ worldId: world.worldId, x: world.player.x, z: world.player.z })); } catch (e) {}
  }
  function restorePlayerPosition() {
    if (!hasStorage()) return false;
    var raw = null;
    try { raw = localStorage.getItem(PLAYER_POS_KEY); } catch (e) { return false; }
    if (!raw) return false;
    var parsed = null;
    try { parsed = JSON.parse(raw); } catch (e) { return false; }
    if (!parsed || parsed.worldId !== world.worldId) return false;
    if (typeof parsed.x !== 'number' || typeof parsed.z !== 'number' ||
        !isFinite(parsed.x) || !isFinite(parsed.z)) return false;
    world.player.x = clamp(parsed.x, -21, 21);
    world.player.z = clamp(parsed.z, -21, 21);
    return true;
  }
  function movePlayer(dx, dz) {
    var nx = clamp(world.player.x + dx, -21, 21);
    var nz = clamp(world.player.z + dz, -21, 21);
    /* GAP-FILL 2026-11-04: the old loop only pushed a player off a
     * circle and said nothing about which building did it — and
     * did nothing at all when the player stood exactly on a
     * building centre (d === 0). resolveBuildingCollision names
     * the building, handles the centre case with an MTV push, and
     * returns it, so a headed check can print the building name. */
    var resolved = resolveBuildingCollision(nx, nz);
    nx = resolved.x; nz = resolved.z;
    world.player.x = nx; world.player.z = nz; world.player.moving = (dx !== 0 || dz !== 0);
    world.lastPushOut = resolved.pushed ? { building: resolved.building, buildingId: resolved.buildingId, x: nx, z: nz, mtv: resolved.mtv } : null;
    savePlayerPosition();
    var lot = nearestLot(nx, nz);
    if (lot) markVisit(lot.id);
    return { ok: true, x: nx, z: nz, lot: lot ? lot.id : null,
             pushed: resolved.pushed, building: resolved.building, buildingId: resolved.buildingId, mtv: resolved.mtv };
  }
  /* GAP-FILL 2026-11-04: nearest neighbour for the in-world switch
   * bar. Same distance idea as the "Near" hint (nearest NPC, here
   * with no hard 3-unit cut-off so the bar always names someone),
   * plus the tapped neighbour, which a 3D tap records below. */
  function nearestNeighbour() {
    var best = null, bd = 1e9;
    for (var i = 0; i < world.npcs.length; i++) {
      var npc = world.npcs[i];
      var dx = npc.x - world.player.x, dz = npc.z - world.player.z;
      var d = Math.sqrt(dx * dx + dz * dz);
      if (d < bd) { bd = d; best = npc; }
    }
    if (!best) return null;
    return { name: best.name, distance: bd, x: best.x, z: best.z, lot: best.lot };
  }
  function switchTargetName() {
    if (world.tappedNeighbour && world.tappedNeighbour !== currentPlayerName()) return world.tappedNeighbour;
    var near = nearestNeighbour();
    return near ? near.name : null;
  }
  function currentPlayerName() {
    var entry = labModelEntry();
    if (entry && entry.name) return entry.name;
    if (world.selectedCharacter) return world.selectedCharacter;
    return 'player';
  }
  function nearestLot(x, z) {
    var best = null, bd = 1e9;
    WORLD_LOTS.forEach(function (lot) {
      var d = Math.sqrt((lot.x - x) * (lot.x - x) + (lot.z - z) * (lot.z - z));
      if (d < bd) { bd = d; best = lot; }
    });
    return bd <= 4 ? best : null;
  }
  function pokeFigure(name) {
    if (name === 'player') {
      world.player.pokePulse = 1; world.player.pokeCount += 1;
      return { ok: true, name: 'player', pokeCount: world.player.pokeCount };
    }
    for (var i = 0; i < world.npcs.length; i++) {
      if (world.npcs[i].name === name) {
        world.npcs[i].pokePulse = 1; world.npcs[i].pokeCount += 1;
        var rel = bumpRelationship(name, 5, 2);
        rel.pokeCount = world.npcs[i].pokeCount;
        var react = interactWith(name, 'poke');
        var q = world.quests[1];
        if (q.met.indexOf(name) === -1) q.met.push(name);
        if (q.met.length >= 3) q.complete = true;
        return { ok: true, name: name, pokeCount: world.npcs[i].pokeCount,
                 affection: rel.affection, trust: rel.trust, reaction: react.reaction };
      }
    }
    return { ok: false, reason: 'unknown-figure', name: name };
  }
  /* LIVE-FIX 2026-11-05 (P1-2/P1-3/P1-4): Talk/Act/Gift data.
   * Talk lines are fresh lines written for this game (same lines as
   * the staged island-interaction module — own words, no copied
   * dialogue). Each line is short (HS2-measured: max ~23 words).
   * Acts are the staged catalog (stage-gated, max 5 shown, locked
   * ones greyed with no explanation). Gifts are the 14 real Toybox
   * props; liked-gift preferences are OWED, so every gift is +1. */
  var TALK_LINES = {
    adri: ['Hello! Good to see you out here.', 'How is your day going?', 'What is your favourite place here?', 'You look happy today.', 'You look lost in thought.'],
    kiriko: ['Hello.', 'How is your day going?', 'What is your favourite place here?', 'You almost smiled just now.', 'You look lost in thought.'],
    qhala: ['Hello!', 'How is your day going?', 'What is your favourite place here?', 'You ask a lot of questions.', 'You look lost in thought.'],
    _generic: ['Hey. Good to see you out here.', 'The town is busy today. Walk with me?', 'I was just thinking about you. Funny timing.']
  };
  var talkCounts = {};
  function talkLineFor(name) {
    var lines = TALK_LINES[name] || TALK_LINES._generic;
    var n = talkCounts[name] || 0;
    talkCounts[name] = n + 1;
    return lines[n % lines.length];
  }
  function stageForAffection(a) {
    if (a >= 85) return 'Insatiable';
    if (a >= 60) return 'Frenzy';
    if (a >= 40) return 'Awakened';
    if (a >= 20) return 'Curious';
    return 'Unaware';
  }
  function stageIndex(s) { return { Unaware: 0, Curious: 1, Awakened: 2, Frenzy: 3, Insatiable: 4 }[s] || 0; }
  var WORLD_ACTS = [
    { id: 'walk-together', name: 'Walk together', minStage: 'Unaware', relationship: 10, base: 3, what: 'A walk along the paths, side by side.' },
    { id: 'dance-hip-sway', name: 'Dance (hip sway)', minStage: 'Curious', relationship: 25, base: 4, what: 'A slow dance, hips swaying to the same rhythm.' },
    { id: 'hand-to-hair', name: 'Brush her hair back', minStage: 'Curious', relationship: 25, base: 2, what: 'A gentle touch, hand to her hair.' },
    { id: 'teasing-look', name: 'Teasing look', minStage: 'Curious', relationship: 25, base: 3, what: 'A long look, a smile that means more than it says.' },
    { id: 'lip-part-hold', name: 'Lips part, held', minStage: 'Awakened', relationship: 25, base: 4, what: 'Her lips part and stay parted while she looks at you.' },
    { id: 'pleasure-build', name: 'Slow build', minStage: 'Awakened', relationship: 40, base: 5, what: 'A slow build, never a jump.' },
    { id: 'eye-roll-slow', name: 'Slow eye roll', minStage: 'Awakened', relationship: 40, base: 4, what: 'Her eyes roll up slowly, lids heavy.' },
    { id: 'lip-suck-hold', name: 'Lip suck, held', minStage: 'Awakened', relationship: 40, base: 5, what: 'Her lips draw in and hold, slow and steady.' },
    { id: 'head-tilt-back', name: 'Head tilt back', minStage: 'Awakened', relationship: 40, base: 5, what: 'Her head tips back with the peak.' },
    { id: 'peak-decay', name: 'Peak, then slow fade', minStage: 'Frenzy', relationship: 40, base: 6, what: 'Peak, then a slow fade back to calm.' },
    { id: 'dazed-after', name: 'Dazed afterglow', minStage: 'Frenzy', relationship: 40, base: 6, what: 'Half-lidded, slow blinks, drifting gaze after the peak.' },
    { id: 'tongue-out', name: 'Tongue out', minStage: 'Frenzy', relationship: 40, base: 5, what: 'Tongue out, tip only, with parted lips.' },
    { id: 'oral-fill-hold', name: 'Fill and hold', minStage: 'Frenzy', relationship: 60, base: 6, what: 'Mouth fills, holds, then releases.' }
  ];
  var WORLD_GIFTS = [
    { id: 'baseball-bat', name: 'Baseball bat + ball' }, { id: 'benwa', name: 'BenWa balls' },
    { id: 'coke-bottle', name: 'Coke bottle' }, { id: 'coke-can', name: 'Coke can' },
    { id: 'corncob', name: 'Corncob' }, { id: 'doggy-dong', name: 'DoggyDong' },
    { id: 'double-ender', name: 'DoubleEnder' }, { id: 'floor-dildo', name: 'FloorDildo' },
    { id: 'hair-brush', name: 'Hair brush' }, { id: 'horse-dilder', name: 'HorseDilder' },
    { id: 'lube-tube', name: 'Lube tube' }, { id: 'magic-wand', name: 'Magic wand' },
    { id: 'anal-hook', name: 'Anal hook' }, { id: 'sharpie', name: 'Sharpie' }
  ];
  function talkTo(name) {
    if (FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-character', name: name };
    var rel = bumpRelationship(name, 3, 1);
    var acted = doAction('chat');
    var react = interactWith(name, 'talk');
    return { ok: true, name: name, affection: rel.affection, trust: rel.trust, social: acted.needs ? acted.needs.social : null, reaction: react.reaction };
  }
  function doAction(action) {
    var n = world.needs;
    if (action === 'eat') { n.hunger = clamp(n.hunger + 25, 0, 100); n.energy = clamp(n.energy - 5, 0, 100); n.mood = clamp(n.mood + 5, 0, 100); }
    else if (action === 'rest') { n.energy = clamp(n.energy + 30, 0, 100); n.fun = clamp(n.fun - 5, 0, 100); n.mood = clamp(n.mood + 10, 0, 100); markVisit('cafe'); }
    else if (action === 'chat') { n.social = clamp(n.social + 20, 0, 100); n.mood = clamp(n.mood + 5, 0, 100); }
    else if (action === 'play') { n.fun = clamp(n.fun + 25, 0, 100); n.energy = clamp(n.energy - 10, 0, 100); n.mood = clamp(n.mood + 15, 0, 100); }
    else return { ok: false, reason: 'unknown-action', action: action };
    return { ok: true, action: action, needs: { energy: n.energy, hunger: n.hunger, mood: n.mood, fun: n.fun, social: n.social, comfort: n.comfort } };
  }
  function pickCharacter(name, fromCamera) {
    if (FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-character', name: name };
    var from = fromCamera || world.camera;
    var npc = null;
    for (var i = 0; i < world.npcs.length; i++) if (world.npcs[i].name === name) npc = world.npcs[i];
    var lot = npc ? lotById(npc.lot) : WORLD_LOTS[0];
    var to = { x: lot.x + 2, y: 2, z: lot.z + 5, target: name };
    world.selectedCharacter = name;
    world.camera.flying = true; world.camera.flyProgress = 0;
    var plan = { ok: true, character: name, worldId: world.worldId, keepsWorld: true,
      keepsModel: true, blackScreen: false, reload: false,
      camera: { from: from, to: to, durationMs: SETTINGS.cameraBounce ? 900 : 0, easing: 'easeInOutCubic' } };
    world.flyPlan = plan; world.flyElapsedMs = 0;
    return plan;
  }
  function flyStep(plan, t) {
    var k = easeInOutCubic(clamp(t, 0, 1));
    var f = plan.camera.from, to = plan.camera.to;
    return { x: f.x + (to.x - f.x) * k, y: f.y + (to.y - f.y) * k, z: f.z + (to.z - f.z) * k,
      target: to.target, done: t >= 1 };
  }
  /* REAL-SYSTEMS 2026-11-03: in-world character switch. The old
   * pickCharacter only moves the CAMERA to a neighbour; it never
   * changed the controlled body. switchToCharacter loads that
   * neighbour's served file into the Lab scene on demand (the
   * same lab.js switchCharacter the world entry uses), swaps the
   * controlled body, keeps the player position, and updates the
   * saved character name. A neighbour with no served file is
   * reported plainly and the body is NOT swapped to a capsule
   * pretending to be them. */
  function servedFileForEntry(entry) {
    if (!entry) return null;
    if (root.PhysiqueLabWorldSave) return root.PhysiqueLabWorldSave.servedFileFor(entry);
    if (entry.deviceOnly || entry.local === true || entry.imported) return null;
    if (entry.url) return entry.url;
    return entry.file ? (entry.base || '') + entry.file : null;
  }
  function labModelEntry() {
    if (labCtx && labCtx.modelEntry) return labCtx.modelEntry;
    return null;
  }
  function snapshotForSave() {
    var entry = labModelEntry();
    var name = entry ? entry.name : (world.selectedCharacter || null);
    var file = entry ? servedFileForEntry(entry) : null;
    if (!file && name && root.PhysicsLab && typeof root.PhysicsLab.servedFileFor === 'function') {
      file = root.PhysicsLab.servedFileFor(name);
    }
    return {
      character: { name: name, file: file },
      player: { x: world.player.x, z: world.player.z },
      clockMinutes: world.clockMinutes,
      needs: { energy: world.needs.energy, hunger: world.needs.hunger, mood: world.needs.mood,
               fun: world.needs.fun, social: world.needs.social, comfort: world.needs.comfort }
    };
  }
  function worldSaveApi() { return root.PhysiqueLabWorldSave || null; }
  function saveGame(slotIndex) {
    var WS = worldSaveApi();
    if (!WS) return { ok: false, reason: 'save-module-missing' };
    if (!hasStorage()) return { ok: false, reason: 'no-storage' };
    var snap = snapshotForSave();
    if (slotIndex === undefined || slotIndex === null) return WS.saveToFirstEmpty(localStorage, snap);
    return WS.saveSlot(localStorage, slotIndex, snap);
  }
  function applySave(save) {
    if (!save) return { ok: false, reason: 'no-save' };
    var WS = worldSaveApi();
    if (WS && WS.validateSave(save)) return { ok: false, reason: WS.validateSave(save) };
    world.player.x = clamp(save.player.x, -21, 21);
    world.player.z = clamp(save.player.z, -21, 21);
    movePlayer(0, 0);
    world.clockMinutes = ((Math.floor(save.clockMinutes) % (24 * 60)) + (24 * 60)) % (24 * 60);
    var n = save.needs || {};
    ['energy', 'hunger', 'mood', 'fun', 'social', 'comfort'].forEach(function (k) {
      if (typeof n[k] === 'number') world.needs[k] = clamp(n[k], 0, 100);
    });
    if (save.character && save.character.name) world.selectedCharacter = save.character.name;
    return { ok: true, player: { x: world.player.x, z: world.player.z },
             clockMinutes: world.clockMinutes, needs: world.needs };
  }
  function loadSave(slotIndex, cb) {
    var WS = worldSaveApi();
    if (!WS) { if (cb) cb({ ok: false, reason: 'save-module-missing' }); return; }
    if (!hasStorage()) { if (cb) cb({ ok: false, reason: 'no-storage' }); return; }
    var resolveFile = null;
    if (root.PhysicsLab && typeof root.PhysicsLab.servedFileFor === 'function') {
      resolveFile = function (file) {
        /* Resolve by file path: a served file is one some model
         * entry in the Lab list actually serves. */
        var PL = root.PhysicsLab;
        if (PL.models) {
          for (var i = 0; i < PL.models.length; i++) {
            if (servedFileForEntry(PL.models[i]) === file) return PL.models[i];
          }
        }
        return null;
      };
    }
    var loaded = WS.loadSlot(localStorage, slotIndex, resolveFile);
    if (!loaded.ok) { if (cb) cb(loaded); return; }
    var save = loaded.save;
    var current = labModelEntry();
    if (current && current.name === save.character.name) {
      var applied = applySave(save);
      if (cb) cb(applied.ok ? { ok: true, save: save } : applied);
      return;
    }
    var PL2 = root.PhysicsLab;
    if (!PL2 || typeof PL2.switchCharacter !== 'function') {
      if (cb) cb({ ok: false, reason: 'switch-unavailable', save: save });
      return;
    }
    PL2.switchCharacter(save.character.name, function (res) {
      if (!res.ok) { if (cb) cb(res); return; }
      var applied2 = applySave(save);
      if (cb) cb(applied2.ok ? { ok: true, save: save } : applied2);
    });
  }
  function switchToCharacter(name, cb) {
    if (FAVORITES.indexOf(name) === -1) {
      var unk = { ok: false, reason: 'unknown-character', name: name };
      world.lastSwitch = { from: currentPlayerName(), to: name, ok: false, reason: 'unknown-character', player: { x: world.player.x, z: world.player.z } };
      if (cb) cb(unk); return unk;
    }
    var PL = root.PhysicsLab;
    if (!PL || typeof PL.switchCharacter !== 'function') {
      var unavail = { ok: false, reason: 'switch-unavailable', name: name };
      world.lastSwitch = { from: currentPlayerName(), to: name, ok: false, reason: 'switch-unavailable', player: { x: world.player.x, z: world.player.z } };
      if (cb) cb(unavail); return unavail;
    }
    /* GAP-FILL 2026-11-04: the old switch swapped the body but
     * never moved the camera, so a headed check saw no switch at
     * all unless it read the HUD. On success this now also runs
     * the same 900ms easeInOutCubic fly plan pickCharacter uses
     * (GTA 5 switch pattern, rebuilt in our own code: camera
     * blends in the SAME world, no reload, no black flash), keeps
     * the player position and relationships untouched, and records
     * lastSwitch so a test can prove from/to/position without a
     * screenshot. A no-served-file result still leaves the body
     * and the selected character untouched, and says so plainly. */
    var fromName = currentPlayerName();
    PL.switchCharacter(name, function (res) {
      if (res.ok) {
        world.selectedCharacter = name;
        world.tappedNeighbour = null;
        /* Keep the player position: switchCharacter never moves
         * it, and the v6 update loop snaps the new body to it. */
        savePlayerPosition();
        try { pickCharacter(name); } catch (e) {}
        world.lastSwitch = { from: fromName, to: name, ok: true, reason: null, cameraBlendMs: 900, player: { x: world.player.x, z: world.player.z } };
      } else {
        world.lastSwitch = { from: fromName, to: name, ok: false, reason: res.reason || 'switch-failed', player: { x: world.player.x, z: world.player.z } };
      }
      if (cb) cb(res);
    });
    return { ok: true, pending: true, name: name };
  }
  function goToLot(lotId) {
    var lot = lotById(lotId);
    var from = world.camera;
    var plan = { ok: true, lot: lot.id, worldId: world.worldId, keepsWorld: true, blackScreen: false, reload: false,
      camera: { from: from, to: { x: lot.x, y: 8, z: lot.z + 8, target: lot.id }, durationMs: 900, easing: 'easeInOutCubic' } };
    world.flyPlan = plan; world.flyElapsedMs = 0; world.camera.flying = true;
    markVisit(lot.id);
    return plan;
  }
  var CAMERA_MODES = {
    invisibleGod: { id: 'invisibleGod', label: 'Invisible God', isCharacter: false, visibleAvatar: false, freeCamera: true, description: 'You are invisible. Free god camera, move anywhere, zoom, direct characters. You are not a character and you are not seen.' },
    firstPerson: { id: 'firstPerson', label: 'First Person', isCharacter: true, visibleAvatar: false, freeCamera: false, description: 'You are in the world as the player, seeing through the player eyes at 1.6m height.' },
    lifeSim: { id: 'lifeSim', label: 'Tomodachi / Sims Life', isCharacter: false, visibleAvatar: false, freeCamera: true, description: 'Characters live their lives. You guide them through needs, schedules, relationships, houses, and town windows.' },
    viewInspect: { id: 'viewInspect', label: 'VIEW / Studio', isCharacter: true, visibleAvatar: true, freeCamera: false, viewerCamera: true, description: 'Prisma 3D / WWE-style inspect: orbit, Y crane, X truck, dolly, Full/Bust/Face/Lower presets. Character stays the subject. Glass 48px buttons.' },
    vrFuture: { id: 'vrFuture', label: 'VR (future lane)', isCharacter: true, visibleAvatar: false, freeCamera: false, working: false, description: 'VR camera shape, future lane only. VR is NOT working on a phone here and is never faked.' }
  };
  function setCameraMode(modeId) {
    var mode = CAMERA_MODES[modeId];
    if (!mode) return { ok: false, reason: 'unknown-camera-mode', mode: modeId };
    if (modeId === 'vrFuture') {
      return { ok: false, reason: 'vr-not-working-yet', mode: modeId, working: false, currentMode: world.cameraMode };
    }
    world.cameraMode = modeId;
    world.camera.flying = false; world.flyPlan = null;
    return { ok: true, mode: mode, worldId: world.worldId };
  }
  function setRenderState(state, error) {
    world.renderState.state = state;
    world.renderState.error = error || null;
    if (state === 'ready') world.renderState.step = 3;
    return world.renderState;
  }
  /* Character card model state: default is NO model loaded, said
   * plainly in text. Nothing here invents a loaded model. The app
   * sets a name true only when a real GLB is loaded from device. */
  var modelLoaded = {};
  function setModelLoaded(name, loaded) { modelLoaded[name] = !!loaded; return modelLoaded[name]; }
  function modelState(name) { return modelLoaded[name] ? 'live-3d' : 'no-model-yet'; }

  /* Windows: same 27 as v5, now with an icon and a real job.
   * "kind" tells the window builder what real control to build:
   * a list, toggles, sliders, cards, a D-pad, or buttons that
   * actually change state. No window is allowed to be only a
   * "Wired to:" card any more. */
  var WINDOWS = [
    { id: 'boot', title: 'Boot', layer: 'Menu', icon: 'play', kind: 'buttons', pattern: 'Fortnite', measured: 'HUD scale 100%, top bar 56px, fade 300ms' },
    { id: 'main', title: 'Main Menu', layer: 'Menu', icon: 'home', kind: 'buttons', pattern: 'Fortnite', measured: 'Locker-style grid, 12px gap, 48px targets' },
    { id: 'character', title: 'Character Select', layer: 'GameMenu', icon: 'user', kind: 'character-cards', pattern: 'Fortnite', measured: 'Grid cards, 2 cols phone, 12px gap, live model behind panel' },
    { id: 'maker', title: 'Maker', layer: 'GameMenu', icon: 'settings', kind: 'maker-sliders', pattern: 'Sims 4', measured: 'Create-a-Sim: sliders left, preview right, 2-col at 520px+, 16px padding' },
    { id: 'studio', title: 'Pose & Photo Studio', layer: 'GameMenu', icon: 'photo', kind: 'list', pattern: 'Cyberpunk 2077', measured: 'Photo-mode pose cards, grid, 12px gap, 48px targets', items: ['Stand pose', 'Sit pose', 'Lean pose', 'Dance pose', 'Lie pose', 'Photo: town square', 'Photo: beach'] },
    { id: 'items', title: 'Items & Toys', layer: 'GameMenu', icon: 'grid', kind: 'items', pattern: 'Honey Select Studio', measured: 'USE catalog of on-disk phone toys/props, consent-gated, 48px targets' },
    { id: 'animation', title: 'Animation Library', layer: 'GameMenu', icon: 'play', kind: 'list', pattern: 'SkyUI', measured: 'Single large panel, icon column, sortable list, search, 15px body', items: ['Walk (CMU retarget)', 'Idle', 'Wave', 'Stretch', 'Zombie walk (Halloween only)', 'Inhuman walk (Kiriko, reference only)'] },
    { id: 'poses', title: 'Pose Library', layer: 'GameMenu', icon: 'grid', kind: 'list', pattern: 'SkyUI', measured: 'Single large panel, icon column, 12px gap', items: ['Stand', 'Sit', 'Lean', 'Dance', 'Lie'] },
    { id: 'wardrobe', title: 'Wardrobe', layer: 'GameMenu', icon: 'user', kind: 'list', pattern: 'SkyUI', measured: 'Single panel, icon column, extra columns (weight/value), search', items: ['Saved look 1', 'Saved look 2', 'Saved look 3'] },
    { id: 'emotes', title: 'Emotes', layer: 'GameMenu', icon: 'heart', kind: 'buttons', pattern: 'GTA 5', measured: 'Interaction menu live in world, 48px targets', items: ['Wave', 'Smile', 'Blink', 'Poke'] },
    { id: 'collection', title: 'Collection', layer: 'GameMenu', icon: 'grid', kind: 'list', pattern: 'BG3', measured: 'Camp wardrobe: named saved sets, grid, 12px gap', items: ['Adri', 'Kiriko', 'Qhala', 'Daldri', 'Jessy 2.0'] },
    { id: 'saves', title: 'Saves', layer: 'Menu', icon: 'save', kind: 'saves', pattern: 'Skyrim', measured: 'Favorites-style fast list, single panel, 15px body' },
    { id: 'settings', title: 'Settings', layer: 'Menu', icon: 'settings', kind: 'toggles', pattern: 'Fortnite', measured: 'HUD Layout Tool: toggles per element, 48px rows, 8px gaps' },
    { id: 'pause', title: 'Pause', layer: 'Modal', icon: 'pause', kind: 'buttons', pattern: 'GTA 5', measured: 'Pause = Esc, menu over live world, world keeps running behind glass' },
    { id: 'hud', title: 'HUD', layer: 'Game', icon: 'eye', kind: 'toggles', pattern: 'Cyberpunk 2077', measured: 'Health bar + stamina directly under, minimap bottom-left, weapon top-right, toggles per element' },
    { id: 'fight', title: 'Fight & Moves', layer: 'GameMenu', icon: 'move', kind: 'list', pattern: 'SF6', measured: 'Move list grid, 12px gap, 48px rows', items: ['Jab', 'Kick', 'Block', 'Dodge', 'Special 1'] },
    { id: 'story', title: 'Story & Daily Life', layer: 'GameMenu', icon: 'clock', kind: 'needs', pattern: 'Sims 4', measured: 'Bottom clock centre, needs bars 0..100, bottom-right panel' },
    { id: 'town', title: 'Town & Quests', layer: 'GameMenu', icon: 'map', kind: 'town', pattern: 'GTA 5', measured: 'Live map inside menu, zoom/pan, icons for shops/jobs, world keeps playing' },
    { id: 'relationships', title: 'Relationships & Scenes', layer: 'GameMenu', icon: 'users', kind: 'relationships', pattern: 'Mass Effect', measured: 'Loyalty/affection scores 0..100, dialogue options as list, consent bar on top' },
    { id: 'facevoice', title: 'Face & Voice', layer: 'GameMenu', icon: 'user', kind: 'maker-sliders', pattern: 'Koikatsu', measured: 'Maker sliders, face/voice as separate grid cards, 16px padding' },
    { id: 'physics', title: 'Soft Body & Motion', layer: 'GameMenu', icon: 'move', kind: 'physics-sliders', pattern: 'Jolt/Godot', measured: 'Physics params as sliders, 48px rows, values shown as numbers' },
    { id: 'addons', title: 'Add-ons & Worlds', layer: 'Menu', icon: 'grid', kind: 'list', pattern: 'Lyra', measured: 'Common UI stack: one active widget, layers Game/GameMenu/Menu/Modal', items: ['Live World v6', 'Live World Glass (v5)', 'Live World Windows (v4)'] },
    { id: 'videosaver', title: 'Video Saver', layer: 'Menu', icon: 'play', kind: 'buttons', pattern: 'Sims 4', measured: 'Bottom bar controls, single panel, 15px body' },
    { id: 'topfive', title: 'Top Five Systems', layer: 'Menu', icon: 'grid', kind: 'list', pattern: 'Tekken 8', measured: 'Numbered presets 1..5, grid, 12px gap', items: ['Preset 1', 'Preset 2', 'Preset 3', 'Preset 4', 'Preset 5'] },
    { id: 'demos', title: 'Demos & Drills', layer: 'Menu', icon: 'play', kind: 'buttons', pattern: 'Lyra', measured: 'Stack: one active widget, back pops to previous' },
    { id: 'archive', title: 'Archive & About', layer: 'Menu', icon: 'search', kind: 'about', pattern: 'Skyrim', measured: 'MCM-style panel, up to 128 options per page rebuilt as scrollable list' },
    { id: 'camera', title: 'Camera Modes', layer: 'Menu', icon: 'camera', kind: 'camera', pattern: 'GTA 5', measured: 'V key camera switch rebuilt as mode buttons, 48px targets, live world behind' },
    { id: 'worldpreview', title: 'Live World Preview', layer: 'Game', icon: 'map', kind: 'dpad', pattern: 'GTA 5', measured: 'World preview before pick, camera bounce 900ms easeInOutCubic, same world' }
  ];
  function getWindow(id) {
    for (var i = 0; i < WINDOWS.length; i++) if (WINDOWS[i].id === id) return WINDOWS[i];
    return null;
  }
  var GLASS = {
    panelBg: 'rgba(10,16,28,0.55)', panelBgFallback: 'rgba(10,16,28,0.88)',
    textBoxBg: 'rgba(255,255,255,0.10)', border: '1px solid rgba(255,255,255,0.28)',
    radiusPx: 20, blurPx: 16, saturatePct: 160,
    shadow: '0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.25)',
    hudHeightPx: 56, dockHeightPx: 64, paddingPx: 16, gapPx: 12,
    minTouchPx: 48, minGapPx: 8, titlePx: 20, bodyPx: 15, lineHeight: 1.5,
    windowTransitionMs: 300, cameraFlyMs: 900, maxWidthPct: 26, maxHeightPct: 92,
    railWidthPx: 292, railMinPx: 260, railMaxPx: 320
  };
  var WINDOW_RULE = {
    neverFullscreen: true, singleActiveWindow: true, leftRail: true,
    maxWidthPct: GLASS.maxWidthPct, maxHeightPct: GLASS.maxHeightPct,
    minTouchPx: GLASS.minTouchPx, minGapPx: GLASS.minGapPx,
    paddingPx: GLASS.paddingPx, gapPx: GLASS.gapPx,
    titlePx: GLASS.titlePx, bodyPx: GLASS.bodyPx,
    hudTotalPxPortrait: GLASS.hudHeightPx + GLASS.dockHeightPx,
    windowTransitionMs: GLASS.windowTransitionMs, cameraFlyMs: GLASS.cameraFlyMs,
    cameraFlyEasing: 'easeInOutCubic', iconsRequired: true, emojiAllowed: false
  };
  function windowMaxPx(viewW, viewH) {
    return { width: Math.floor(viewW * WINDOW_RULE.maxWidthPct / 100), height: Math.floor(viewH * WINDOW_RULE.maxHeightPct / 100) };
  }
  var GLASS_CSS = [
    /* OVERLAP FIX 2026-11-08: the root used to be position:relative
     * with width/height 100% of #labControls — a zero-height flex
     * column inside the 240 px sidebar — so its absolute children
     * (260–320 px glass panels) painted OVER the sidebar's model
     * list and picker, and their buttons were unclickable. The root
     * is now an absolute overlay over the whole Lab tab (its
     * positioning context is #tab-lab, position:relative in
     * styles.css), so the panels sit over the world canvas as
     * designed and the sidebar stays clear. The root stays a child
     * of #labControls, so exitLab() still removes it by clearing
     * that container — no lifecycle change. */
    '.v6-root{position:absolute;inset:0;box-sizing:border-box;pointer-events:none}',
    '.v6-root > *{pointer-events:auto}',
    '.v6-hud{position:absolute;top:8px;left:calc(min(28vw,320px) + 20px);right:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;min-height:48px;padding:8px 12px;box-sizing:border-box;z-index:3}',
    '.v6-dock{position:absolute;left:12px;bottom:8px;width:min(28vw,320px);max-width:320px;min-width:260px;display:flex;flex-wrap:nowrap;gap:8px;overflow-x:auto;overflow-y:hidden;padding:8px;min-height:48px;max-height:64px;box-sizing:border-box;z-index:4}',
    /* OVERLAP FIX 2026-11-08: the dock holds one button per window
     * (~30) and is designed as a single 64 px row (GLASS
     * dockHeightPx) that scrolls sideways — but flex-wrap:wrap plus
     * the full-width .v6-btn made it a 1578 px tower that ran off
     * the top of the screen and covered the window. One row, auto
     * width buttons, sideways scroll. The same full-width-button
     * fault stacked the switch bar (278 px), HUD and minimap into
     * full-width rows that covered each other, so the bar buttons
     * below get auto-width too. */
    '.v6-dock .v6-btn,.v6-switchbar .v6-btn,.v6-hud .v6-btn,.v6-minimap .v6-btn,.v6-godhand .v6-btn{width:auto;flex:0 0 auto}',
    '.v6-glass{background:rgba(10,16,28,0.55);backdrop-filter:blur(16px) saturate(160%);-webkit-backdrop-filter:blur(16px) saturate(160%);border:1px solid rgba(255,255,255,0.28);border-radius:20px;box-shadow:0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.25);color:#ffffff}',
    '@supports not (backdrop-filter:blur(1px)){.v6-glass{background:rgba(10,16,28,0.88)}}',
    '@media (prefers-reduced-transparency:reduce){.v6-glass{background:#141a26;backdrop-filter:none;-webkit-backdrop-filter:none}}',
    '.v6-window{position:absolute;top:8px;left:12px;bottom:72px;width:min(28vw,320px);max-width:320px;min-width:260px;max-height:none;margin:0;overflow-y:auto;overflow-x:hidden;padding:12px;box-sizing:border-box;z-index:5}',
    '.v6-window-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}',
    '.v6-window-title{font-size:18px;font-weight:700;line-height:1.3;overflow-wrap:break-word}',
    '.v6-window-body{display:grid;grid-template-columns:1fr;gap:8px}',
    '.v6-card{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);border-radius:12px;padding:10px;overflow-wrap:break-word;font-size:14px;line-height:1.45}',
    '.v6-btn{min-width:48px;min-height:48px;width:100%;padding:10px 12px;border-radius:12px;font-size:14px;line-height:1.3;display:inline-flex;align-items:center;gap:8px;justify-content:flex-start;box-sizing:border-box}',
    '.v6-icon{width:24px;height:24px;flex:none}',
    '.v6-textbox{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);border-radius:8px;padding:8px 10px;color:#ffffff;font-size:13px;line-height:1.4;overflow-wrap:break-word;white-space:normal}',
    '.v6-build{opacity:.65;font-size:11px}',
    '.v6-debug{margin-top:8px}.v6-debug summary{min-height:48px;display:flex;align-items:center}',
    /* OVERLAP FIX 2026-11-08: the minimap sat at bottom:12 in the
     * same band as the switch bar, so its lot buttons covered the
     * bar's Switch / People buttons. It now sits above the bar
     * (bottom:88, the same offset as the digest card). */
    '.v6-minimap{position:absolute;right:12px;bottom:88px;left:auto;max-width:42%;display:flex;flex-wrap:wrap;gap:8px;padding:8px;box-sizing:border-box;z-index:3}',
    '.v6-switchbar{position:absolute;left:calc(min(28vw,320px) + 20px);right:12px;bottom:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:8px 12px;box-sizing:border-box;z-index:3}',
    '.v6-bar{height:12px;background:rgba(255,255,255,0.18);border-radius:6px;overflow:hidden}.v6-bar-fill{height:100%;background:#58d68d}',
    '.v6-loading{position:absolute;left:calc(min(28vw,320px) + 20px);top:72px;max-width:360px;background:#eef3f8;color:#101828;border-radius:12px;padding:12px;font-size:14px;line-height:1.45;z-index:2}',
    '.v6-loading.is-ready{opacity:0;pointer-events:none;transition:opacity 300ms ease}',
    '.v6-consent{background:rgba(255,220,120,0.18);border:1px solid rgba(255,220,120,0.5);border-radius:12px;padding:12px;font-size:14px}',
    '.v6-dpad{display:grid;grid-template-columns:48px 48px 48px;gap:8px;justify-content:center}',
    '.v6-viewcam{display:grid;grid-template-columns:repeat(3,minmax(48px,1fr));gap:8px}',
    '.v6-viewcam .v6-btn{min-width:48px;min-height:48px;width:100%;justify-content:center;padding:8px;font-size:12px}',
    '.v6-viewcam-parts{display:grid;grid-template-columns:repeat(4,minmax(48px,1fr));gap:8px;margin-top:8px}',
    '.v6-life-label{font-size:13px;opacity:0.9}',
    /* People list LIVES IN the left rail (same box as .v6-window) — never a second fat column. */
    '.v6-root,.v6-window,.v6-people,.v6-digest,.v6-card{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}',
    '.v6-people{position:absolute;top:8px;left:12px;bottom:72px;width:min(28vw,320px);max-width:320px;min-width:260px;overflow-y:auto;overflow-x:hidden;padding:12px;box-sizing:border-box;z-index:6;display:none}',
    '.v6-people.is-open{display:block}',
    '.v6-people-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}',
    '.v6-people-list{display:grid;grid-template-columns:1fr;gap:8px}',
    '.v6-person-card{display:grid;grid-template-columns:56px 1fr;gap:10px;align-items:center;padding:8px;min-height:56px;cursor:pointer}',
    '.v6-person-portrait{width:56px;height:56px;border-radius:50%;object-fit:cover;border:1px solid rgba(255,255,255,0.28);background:#1a1520;display:block}',
    '.v6-person-name{font-size:14px;font-weight:700;line-height:1.2}',
    '.v6-person-status{font-size:12px;opacity:0.9;line-height:1.3}',
    '.v6-person-chip{display:inline-block;margin-top:4px;padding:2px 8px;border-radius:999px;background:rgba(255,255,255,0.14);font-size:11px;line-height:1.4}',
    '.v6-person-actions{display:flex;flex-wrap:wrap;gap:6px;grid-column:1/-1}',
    '.v6-person-actions .v6-btn{min-height:40px;width:auto;flex:1 1 40%;font-size:12px;padding:6px 8px}',
    '.v6-people-meta{font-size:13px;opacity:0.92;line-height:1.4}',
    /* Digest = small newspaper card, not a second fat column. */
    '.v6-digest{position:absolute;right:12px;bottom:88px;width:min(28vw,280px);max-width:280px;max-height:28vh;overflow-y:auto;padding:10px;box-sizing:border-box;z-index:5;display:none}',
    '.v6-digest.is-open{display:block}',
    '.v6-digest-row{display:grid;grid-template-columns:36px 1fr;gap:8px;align-items:center;margin-bottom:8px}',
    '.v6-digest-row img{width:36px;height:36px;border-radius:50%;object-fit:cover;border:1px solid rgba(255,255,255,0.22)}',
    '.v6-digest-row span{font-size:12px;line-height:1.35}',
    '.v6-godhand{position:absolute;left:calc(min(28vw,320px) + 20px);bottom:72px;display:flex;flex-wrap:wrap;gap:8px;padding:8px;box-sizing:border-box;z-index:4;max-width:min(52vw,420px)}',
    /* OVERLAP FIX 2026-11-08 (landscape): the right-anchored panels
     * (HUD, switch bar, minimap, digest) end 12 px from the tab's
     * right edge — which is the 240 px sidebar in landscape, not the
     * world. Keep them over the canvas: right edge 252 px out
     * (240 px sidebar + 12 px gap). In portrait there is no side
     * sidebar, so the base right:12px stands. */
    '@media (orientation: landscape){.v6-hud,.v6-switchbar{right:252px}.v6-minimap,.v6-digest{right:252px}}',
    /* SCREEN-1 FIX 2026-12-31 (audit Change 3): portrait re-dock
     * only — no window, bar or button is deleted and no JS
     * behaviour changes. The 260px left rail assumed landscape;
     * on a phone it covered 67% of the width. Portrait grammar:
     * HUD = one small full-width top row (scrolls sideways),
     * the open window / people / digest = ONE bottom sheet over
     * the edge bars (close it and the bars are back), and the
     * room list, god-hand, switch bar and dock are full-width
     * single-row edge strips stacked at the bottom, each
     * scrolling sideways so every control stays one tap away. */
    '@media (orientation: portrait){'
    + '.v6-hud{left:8px;right:8px;top:8px;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;min-height:0;padding:6px 8px;gap:6px}'
    + '.v6-hud .v6-textbox{flex:0 0 auto;padding:4px 8px;font-size:11px;white-space:nowrap}'
    + '.v6-hud .v6-btn{min-height:36px;padding:4px 10px;font-size:12px}'
    + '.v6-window,.v6-people{left:8px;right:8px;top:auto;bottom:8px;width:auto;min-width:0;max-width:none;max-height:46vh;padding:12px}'
    + '.v6-digest{left:8px;right:8px;top:auto;bottom:8px;width:auto;min-width:0;max-width:none;max-height:46vh}'
    + '.v6-minimap{left:8px;right:8px;bottom:200px;max-width:none;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;padding:6px;gap:6px}'
    + '.v6-godhand{left:8px;right:8px;bottom:136px;max-width:none;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;padding:6px;gap:6px}'
    + '.v6-switchbar{left:8px;right:8px;bottom:72px;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;padding:6px 8px;gap:6px}'
    + '.v6-dock{left:8px;right:8px;bottom:8px;width:auto;min-width:0;max-width:none;padding:6px;min-height:0;max-height:56px}'
    + '.v6-minimap .v6-btn,.v6-godhand .v6-btn,.v6-switchbar .v6-btn,.v6-dock .v6-btn{min-height:44px;padding:6px 10px;font-size:13px;white-space:nowrap}'
    + '.v6-switchbar .v6-textbox{flex:0 0 auto;padding:6px 8px;font-size:12px;white-space:nowrap}'
    + '.v6-loading{left:8px;right:8px;top:116px;max-width:none}'
    + '}'
  ].join('\n');

  /* Window content, as plain data the DOM builder and the tests
   * both read. Every window returns at least one real control:
   * buttons, toggles, sliders, cards, or a D-pad — never only a
   * "Wired to:" card. */
  function windowContent(id) {
    var w = getWindow(id);
    if (!w) return { ok: false, reason: 'unknown-window', id: id, controls: [] };
    var controls = [];
    if (w.kind === 'character-cards') {
      controls = FAVORITES.map(function (name) {
        return { type: 'character-card', name: name, icon: 'user',
          modelState: modelState(name),
          statusText: modelState(name) === 'live-3d' ? 'Live 3D ready' : 'No model yet',
          actions: ['Pick'] };
      });
    } else if (w.kind === 'toggles') {
      var keys = (id === 'hud') ? ['hudClock', 'hudMinimap', 'hudHealth'] : ['hudClock', 'hudMinimap', 'hudHealth', 'brightLighting', 'reducedTransparency', 'cameraBounce', 'showPlayer'];
      controls = keys.map(function (k) { return { type: 'toggle', key: k, value: SETTINGS[k], label: k }; });
    } else if (w.kind === 'saves') {
      var WS2 = worldSaveApi();
      if (!WS2 || !hasStorage()) {
        controls = [0, 1, 2].map(function (i) { return { type: 'save-empty', slot: i }; });
      } else {
        var read2 = WS2.readSlots(localStorage);
        if (!read2.ok) {
          controls = [{ type: 'save-error', text: 'Saved data is damaged (' + read2.reason + '). Old saves are left alone — delete is not offered for a damaged store; clear site data to start fresh.' }];
        } else {
          controls = read2.slots.map(function (sv, i) {
            if (!sv) return { type: 'save-empty', slot: i };
            return { type: 'save-row', slot: i, character: sv.character.name, file: sv.character.file,
                     player: sv.player, clockMinutes: sv.clockMinutes, needs: sv.needs, savedAt: sv.savedAt };
          });
        }
      }
    } else if (w.kind === 'needs') {
      controls = [
        { type: 'needs-bar', key: 'energy', value: world.needs.energy },
        { type: 'needs-bar', key: 'hunger', value: world.needs.hunger },
        { type: 'needs-bar', key: 'mood', value: world.needs.mood },
        { type: 'needs-bar', key: 'fun', value: world.needs.fun },
        { type: 'needs-bar', key: 'social', value: world.needs.social },
        { type: 'needs-bar', key: 'comfort', value: world.needs.comfort },
        { type: 'button', action: 'eat', label: 'Eat' },
        { type: 'button', action: 'rest', label: 'Rest' },
        { type: 'button', action: 'chat', label: 'Chat' },
        { type: 'button', action: 'play', label: 'Play' }
      ];
    } else if (w.kind === 'town') {
      controls = WORLD_LOTS.map(function (lot) {
        return { type: 'lot-card', id: lot.id, name: lot.name, kind: lot.kind, interior: lot.interior || '', actions: ['Go'] };
      }).concat(world.quests.map(function (q) {
        return { type: 'quest-card', id: q.id, name: q.name, detail: q.detail, complete: q.complete };
      }));
    } else if (w.kind === 'camera') {
      controls = Object.keys(CAMERA_MODES).map(function (m) {
        return { type: 'camera-card', id: m, label: CAMERA_MODES[m].label, description: CAMERA_MODES[m].description,
          working: CAMERA_MODES[m].working !== false, current: world.cameraMode === m };
      });
      if (world.cameraMode === 'viewInspect') {
        controls.push({ type: 'viewcam' });
      }
    } else if (w.kind === 'items') {
      var toys = [];
      try {
        var BL = root.PhysicsLabBodyLoop;
        toys = BL && BL.listToys ? BL.listToys() : Object.keys((BL && BL.TOY_CATALOG) || {}).map(function (id) {
          return { id: id, file: BL.TOY_CATALOG[id].file };
        });
      } catch (eToys) { toys = []; }
      controls = [{ type: 'consent-bar', text: 'Consent on before USE. Stop ends the scene at once.', actions: ['Stop'] }];
      toys.forEach(function (toy) {
        controls.push({ type: 'item-card', id: toy.id, file: toy.file, drive: toy.drive });
      });
      if (!toys.length) controls.push({ type: 'about', text: 'No toys catalogued yet.' });
    } else if (w.kind === 'dpad') {
      controls = [
        { type: 'dpad', actions: ['up', 'down', 'left', 'right'] },
        { type: 'button', action: 'poke-player', label: 'Poke player' },
        { type: 'button', action: 'frame-player', label: 'Frame player' },
        { type: 'readout', text: 'Player at ' + world.player.x.toFixed(1) + ', ' + world.player.z.toFixed(1) }
      ];
    } else if (w.kind === 'maker-sliders' || w.kind === 'physics-sliders') {
      var src = (w.kind === 'physics-sliders') ? PHYSICS : MAKER;
      controls = Object.keys(src).map(function (k) { return { type: 'slider', key: k, value: src[k], min: (k === 'gravity' ? -20 : 0), max: (k === 'gravity' ? 0 : 100) }; });
    } else if (w.kind === 'relationships') {
      controls = world.npcs.slice(0, 5).map(function (npc) {
        var rel = world.relationships[npc.name] || { affection: 50, trust: 50, pokeCount: 0 };
        return { type: 'relationship-card', name: npc.name, affection: rel.affection, trust: rel.trust, pokeCount: rel.pokeCount, actions: ['Talk', 'Poke', 'Switch'] };
      });
      controls.unshift({ type: 'consent-bar', text: 'Consent on. Stop ends the scene at once.', actions: ['Stop'] });
    } else if (w.kind === 'about') {
      controls = [{ type: 'about', text: 'Physique Lab. Live World v6. Bright world, glass menus, one window at a time. Models load from your device only.' }];
    } else if (w.kind === 'buttons') {
      var btns;
      if (id === 'boot' || id === 'main') {
        var featured = (world.lifeCycle && world.lifeCycle.currentName) || (LIFE_ROSTER[0] && LIFE_ROSTER[0].name) || 'none';
        controls = [
          { type: 'life-status', text: 'Living in town: ' + featured + ' (real clip, swaps every 15 to 30 seconds). Camera: Invisible God. Schedules run on an accelerated clock.' },
          { type: 'button', label: 'Continue as Invisible God', action: 'stay-god' },
          { type: 'button', label: 'People in this world', action: 'open-people' },
          { type: 'button', label: 'Choose a character', action: 'choose-character' },
          { type: 'button', label: 'Start as this character', action: 'start-as-featured' },
          { type: 'button', label: 'While you were away', action: 'open-digest' },
          { type: 'button', label: 'Shrink to eye level', action: 'shrink-eye' },
          { type: 'button', label: 'Create your own', action: 'create-own' },
          { type: 'button', label: 'Studio', action: 'open-studio' },
          { type: 'button', label: 'Items & Toys', action: 'open-items' },
          { type: 'button', label: 'VIEW camera', action: 'open-view' },
          { type: 'button', label: 'Settings / Save', action: 'open-settings' }
        ];
      } else {
        btns = (id === 'pause') ? ['Resume', 'Save game', 'Settings', 'Main Menu']
          : (id === 'emotes') ? ['Wave', 'Smile', 'Blink', 'Poke']
          : (id === 'videosaver') ? ['Save video', 'Open folder']
          : (id === 'demos') ? ['Run demo', 'Stop demo'] : ['Open'];
        controls = btns.map(function (b) { return { type: 'button', label: b }; });
      }
    } else {
      var items = w.items || [];
      controls = [{ type: 'search', placeholder: 'Search this list' }].concat(items.map(function (it) {
        return { type: 'list-row', name: it, icon: w.icon };
      }));
      if (!items.length) controls.push({ type: 'button', label: 'Open' });
    }
    return { ok: true, id: id, title: w.title, icon: w.icon, kind: w.kind, pattern: w.pattern, measured: w.measured, controls: controls };
  }
  function toggleSetting(key) {
    if (!(key in SETTINGS)) return { ok: false, reason: 'unknown-setting', key: key };
    SETTINGS[key] = !SETTINGS[key]; saveSettings();
    return { ok: true, key: key, value: SETTINGS[key] };
  }
  function setSlider(group, key, value) {
    var src = (group === 'physics') ? PHYSICS : MAKER;
    if (!(key in src)) return { ok: false, reason: 'unknown-slider', key: key };
    src[key] = clamp(Number(value), (key === 'gravity' ? -20 : 0), (key === 'gravity' ? 0 : 100));
    return { ok: true, key: key, value: src[key] };
  }

  var api = {
    FAVORITES: FAVORITES, LIFE_ROSTER: LIFE_ROSTER, LIFE_MIN_MS: LIFE_MIN_MS, LIFE_MAX_MS: LIFE_MAX_MS,
    WORLD_LOTS: WORLD_LOTS, lotById: lotById,
    WINDOWS: WINDOWS, CAMERA_MODES: CAMERA_MODES, GLASS: GLASS,
    WINDOW_RULE: WINDOW_RULE, GLASS_CSS: GLASS_CSS, world: world,
    SETTINGS: SETTINGS, PHYSICS: PHYSICS, MAKER: MAKER,
    ICONS: ICON_PATHS, icon: icon, OBSTACLES: OBSTACLES,
    BUILDINGS: BUILDINGS, PLAYER_RADIUS: PLAYER_RADIUS,
    resolveBuildingCollision: resolveBuildingCollision,
    nearestNeighbour: nearestNeighbour, switchTargetName: switchTargetName,
    currentPlayerName: currentPlayerName,
    windowMaxPx: windowMaxPx, pickCharacter: pickCharacter, flyStep: flyStep,
    setCameraMode: setCameraMode, getWindow: getWindow, goToLot: goToLot,
    movePlayer: movePlayer, pokeFigure: pokeFigure, doAction: doAction, talkTo: talkTo,
    snapshotForSave: snapshotForSave, saveGame: saveGame, loadSave: loadSave, applySave: applySave,
    switchToCharacter: switchToCharacter, savePlayerPosition: savePlayerPosition, restorePlayerPosition: restorePlayerPosition,
    windowContent: windowContent, toggleSetting: toggleSetting, setSlider: setSlider,
    setModelLoaded: setModelLoaded, modelState: modelState, setRenderState: setRenderState,
    easeInOutCubic: easeInOutCubic,
    /* Living systems 2026-11-05 */
    DEFAULT_LIVING_SCHEDULES: DEFAULT_LIVING_SCHEDULES, loadSchedules: loadSchedules,
    scheduleFor: scheduleFor, slotAtMinutes: slotAtMinutes, listLivingPeople: listLivingPeople,
    nextScheduleAction: nextScheduleAction, getAwayDigest: getAwayDigest,
    pickUpPerson: pickUpPerson, dropPerson: dropPerson, throwHeldPerson: throwHeldPerson,
    ticklePerson: ticklePerson, freezePose: freezePose, unfreezePose: unfreezePose,
    focusPersonCamera: focusPersonCamera, shrinkToEyeLevel: shrinkToEyeLevel,
    openPeopleWindow: openPeopleWindow, closePeopleWindow: closePeopleWindow, togglePeopleWindow: togglePeopleWindow,
    TOWN: TOWN, MENU_PORTRAITS: MENU_PORTRAITS, portraitFor: portraitFor,
    statusLine: statusLine, digestSentence: digestSentence, activityNamesPlace: activityNamesPlace,
    PERSONALITY_TRAITS: PERSONALITY_TRAITS, PERSON_TRAITS: PERSON_TRAITS, personalityFor: personalityFor,
    homeLotFor: homeLotFor, PERSON_HOMES: PERSON_HOMES,
    stageFor: stageFor, relatePair: relatePair, bondsFor: bondsFor, bestFriendName: bestFriendName,
    peopleAtLot: peopleAtLot, canInteract: canInteract, distLots: distLots,
    interactWith: interactWith, interactWithItem: interactWithItem, pickReaction: pickReaction, prefsFor: prefsFor,
    adultSetConsent: adultSetConsent, adultStop: adultStop, ensureAdult: ensureAdult,
    bodyFor: function (name) {
      var life = ensureLife(name);
      var BL = root.PhysicsLabBodyLoop;
      return BL ? BL.snapshot(life) : null;
    },
    bodyChipsFor: function (name) {
      var life = ensureLife(name);
      var BL = root.PhysicsLabBodyLoop;
      return BL ? BL.bodyChips(life) : [];
    },
    listToys: function () {
      var BL = root.PhysicsLabBodyLoop;
      return BL ? BL.listToys() : [];
    },
    getLotDressing: function () { return LOT_DRESSING.slice(); },
    getTownHdri: function () { return TOWN_HDRI; },
    tissueFor: function (name) {
      var life = ensureLife(name);
      var TL = root.PhysicsLabTissueLattice;
      return TL ? TL.snapshotTissue(life) : null;
    },
    drivesFor: function (name) {
      var life = ensureLife(name);
      var DL = root.PhysicsLabDriveLoop;
      return DL ? DL.snapshot(life) : null;
    },
    driveChipsFor: function (name) {
      var life = ensureLife(name);
      var DL = root.PhysicsLabDriveLoop;
      return DL ? DL.driveChips(life) : [];
    },
    REACTION_IDS: REACTION_IDS, PERSON_PREFS: PERSON_PREFS,
    NEED_KEYS: NEED_KEYS, NEED_LOTS: NEED_LOTS, NEED_ACTIONS: NEED_ACTIONS,
    defaultNeeds: defaultNeeds, moodFromNeeds: moodFromNeeds, applyNeedDelta: applyNeedDelta,
    decayNeeds: decayNeeds, pickAutonomousNeed: pickAutonomousNeed,
    fulfillNeedAutonomy: fulfillNeedAutonomy, tickNeedsAutonomy: tickNeedsAutonomy,
    playerNeedAction: playerNeedAction, forceNeeds: forceNeeds, ensureLife: ensureLife,
    ensureMind: ensureMind, broadcastTownEvent: broadcastTownEvent, tickMinds: tickMinds,
    minds: minds, MindAPI: MindAPI,
    CLOCK_SCALE: CLOCK_SCALE, EYE_HEIGHT: EYE_HEIGHT, GOD_HAND: GOD_HAND,
    consent: { barAlwaysOnTop: true, stopEndsSceneAtOnce: true, adultScreensGated: true }
  };

  function el(tag, cls, html) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }
  function btn(label, iconName, onClick) {
    var b = el('button', 'v6-btn');
    b.type = 'button';
    b.innerHTML = icon(iconName) + '<span>' + label + '</span>';
    if (onClick) b.addEventListener('click', onClick);
    return b;
  }
  api.mount = function (hostEl) {
    if (!doc || !hostEl) return { ok: false, reason: 'no-dom' };
    var rootEl = el('div', 'v6-root'); rootEl.id = 'menusV6Root';
    var style = doc.createElement('style'); style.textContent = GLASS_CSS;
    rootEl.appendChild(style);
    /* Loading / error state first: bright card, never black blank. */
    var loading = el('div', 'v6-loading'); loading.id = 'v6Loading';
    loading.textContent = 'Loading world... step ' + world.renderState.step + ' of ' + world.renderState.steps + '. Town, roads, lots and neighbours are being built.';
    rootEl.appendChild(loading);
    var hud = el('div', 'v6-hud v6-glass');
    hud.innerHTML = '<span class="v6-textbox" id="v6HudClock"></span>' +
      '<span class="v6-textbox" id="v6HudMoney"></span>' +
      '<span class="v6-textbox" id="v6HudCamera"></span>' +
      '<span class="v6-textbox" id="v6HudPicked"></span>' +
      '<span class="v6-textbox" id="v6HudPlayer"></span>' +
      '<span class="v6-textbox v6-build" id="v6HudBuild"></span>';
    hud.appendChild(btn('Stop', 'stop', function () { world.stopped = true; renderHud(); }));
    rootEl.appendChild(hud);
    /* GAP-FILL 2026-11-04: the labelled IN-WORLD switch control the
     * headed check could not find. It sits over the world (not
     * inside a menu window), always names the player ("Playing as")
     * and the switch target ("Switch to <name>"), and the target
     * follows a 3D tap: tap a neighbour in the world, the bar
     * names them, tap Switch, the body swaps in the same world.
     * If the target has no served file, the hint says so plainly
     * and the body does not change. */
    var switchBar = el('div', 'v6-switchbar v6-glass'); switchBar.id = 'v6SwitchBar';
    var switchLabel = el('span', 'v6-textbox'); switchLabel.id = 'v6SwitchLabel';
    var switchBtn = btn('Switch character', 'play', function () {
      var target = switchTargetName();
      if (!target) { if (labCtx && labCtx.setHint) labCtx.setHint('No neighbour to switch to yet.'); return; }
      switchToCharacter(target, function (res) {
        if (labCtx && labCtx.setHint) labCtx.setHint(res.ok ? ('Now playing as ' + target + '.') : ('Could not switch to ' + target + ' (' + res.reason + ').'));
        renderHud();
      });
    });
    switchBtn.id = 'v6SwitchButton';
    switchBar.appendChild(switchLabel);
    switchBar.appendChild(switchBtn);
    switchBar.appendChild(btn('Character Select', 'user', function () { api.openWindow('character'); }));
    /* Relaxed people choose-window (NOT a hold-button wheel): one tap
     * opens a glass panel of living people + current activity; browse
     * focuses the camera; a separate Switch confirms embody. */
    switchBar.appendChild(btn('People in this world', 'users', function () {
      togglePeopleWindow();
      renderPeopleWindow();
      renderHud();
    }));
    switchBar.appendChild(btn('While you were away', 'clock', function () {
      var dig = getAwayDigest(8);
      world.digestOpen = true;
      var panel = doc.getElementById('v6Digest');
      if (panel) {
        panel.classList.add('is-open');
        if (window.PanelManager) window.PanelManager.open(panel);
        var body = doc.getElementById('v6DigestBody');
        if (body) {
          var rows = (dig.entries && dig.entries.length) ? dig.entries : dig.lines.map(function (ln) { return { line: ln, portrait: null, name: null }; });
          body.innerHTML = rows.map(function (en) {
            var img = en.portrait ? ('<img src="' + en.portrait + '" alt="">') : '<span></span>';
            return '<div class="v6-digest-row">' + img + '<span>' + (en.line || '') + '</span></div>';
          }).join('');
        }
      }
      if (labCtx && labCtx.setHint) labCtx.setHint('While you were away — ' + dig.lines.length + ' note' + (dig.lines.length === 1 ? '' : 's') + '.');
      renderHud();
    }));
    rootEl.appendChild(switchBar);
    var peopleWin = el('section', 'v6-people v6-glass'); peopleWin.id = 'v6PeopleWindow';
    peopleWin.innerHTML = '<div class="v6-people-head"><span class="v6-window-title">People</span></div>' +
      '<div class="v6-people-meta" id="v6PeopleHint">Tap a card to focus the live model. Switch embodies.</div>' +
      '<div class="v6-people-list" id="v6PeopleList"></div>';
    var peopleClose = btn('Close', 'close', function () { closePeopleWindow(); renderPeopleWindow(); });
    peopleWin.appendChild(peopleClose);
    rootEl.appendChild(peopleWin);
    var digestWin = el('section', 'v6-digest v6-glass'); digestWin.id = 'v6Digest';
    digestWin.innerHTML = '<div class="v6-people-head"><span class="v6-window-title">While you were away</span></div>' +
      '<div id="v6DigestBody"></div>';
    digestWin.appendChild(btn('Close', 'close', function () {
      world.digestOpen = false;
      var p = doc.getElementById('v6Digest'); if (p) { p.classList.remove('is-open'); if (window.PanelManager) window.PanelManager.close(p); }
    }));
    rootEl.appendChild(digestWin);
    var godBar = el('div', 'v6-godhand v6-glass'); godBar.id = 'v6GodHand';
    godBar.appendChild(btn('Pick up', 'hand', function () {
      var name = world.selectedCharacter || world.tappedNeighbour || switchTargetName();
      if (!name) { if (labCtx && labCtx.setHint) labCtx.setHint('Tap someone first, then Pick up.'); return; }
      var r = pickUpPerson(name);
      if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Picked up ' + name + '. Drop or throw when ready.') : ('Could not pick up: ' + r.reason));
      renderHud();
    }));
    godBar.appendChild(btn('Drop', 'arrow', function () {
      var r = dropPerson();
      if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Dropped ' + r.name + ' — they resume their day.') : 'Nothing held.');
      renderHud();
    }));
    godBar.appendChild(btn('Tickle', 'heart', function () {
      var name = GOD_HAND.heldName || world.selectedCharacter || switchTargetName();
      if (!name) return;
      var r = ticklePerson(name);
      if (labCtx && labCtx.setHint && r.ok) labCtx.setHint('Tickled ' + name + '.');
      renderHud();
    }));
    godBar.appendChild(btn('Throw', 'move', function () {
      var r = throwHeldPerson(1.2, 0.4);
      if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Threw ' + r.name + '.') : 'Nothing held to throw.');
      renderHud();
    }));
    godBar.appendChild(btn('Freeze pose', 'pause', function () {
      var name = world.selectedCharacter || switchTargetName();
      if (!name) return;
      var r = freezePose(name);
      if (labCtx && labCtx.setHint) labCtx.setHint('Froze ' + name + ' in place (physics-gun hold).');
      renderHud();
    }));
    godBar.appendChild(btn('Shrink to their eyes', 'eye', function () {
      var name = world.selectedCharacter || world.tappedNeighbour || (world.lifeCycle && world.lifeCycle.currentName);
      var r = shrinkToEyeLevel(name);
      if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Shrinking to ' + r.character + "'s eye level — same world, no reload.") : ('Cannot shrink: ' + r.reason));
      closePeopleWindow(); renderPeopleWindow(); renderHud();
    }));
    rootEl.appendChild(godBar);
    function renderPeopleWindow() {
      var panel = doc.getElementById('v6PeopleWindow');
      var mainWin = doc.getElementById('menusV6Window');
      if (!panel) return;
      if (peopleWindowOpen) {
        panel.classList.add('is-open');
        if (mainWin) mainWin.style.visibility = 'hidden';
        if (window.PanelManager) window.PanelManager.open(panel);
      } else {
        panel.classList.remove('is-open');
        if (mainWin) mainWin.style.visibility = '';
      }
      var list = doc.getElementById('v6PeopleList');
      if (!list) return;
      list.innerHTML = '';
      if (!peopleWindowOpen) return;
      var rows = listLivingPeople();
      rows.forEach(function (row) {
        var card = el('div', 'v6-card v6-person-card');
        var status = row.status || statusLine(row.activity, row.place);
        var chip = '';
        if (row.topBond && (row.topBond.stage === 'friend' || row.topBond.stage === 'close' || row.topBond.stage === 'partner' || row.topBond.stage === 'obsessed' || row.topBond.stage === 'rival')) {
          chip = '<span class="v6-person-chip">' + row.topBond.stage + ' with ' + row.topBond.other + '</span>';
        } else if (row.friendWith) {
          chip = '<span class="v6-person-chip">friends with ' + row.friendWith + '</span>';
        }
        var life = ensureLife(row.name);
        if (row.moodChip) {
          chip += '<span class="v6-person-chip">' + row.moodChip + '</span>';
        }
        if (life && life.lastReaction) {
          chip += '<span class="v6-person-chip">' + life.lastReaction + '</span>';
        }
        var img = row.portrait
          ? ('<img class="v6-person-portrait" src="' + row.portrait + '" alt="">')
          : '<div class="v6-person-portrait" role="img" aria-label=""></div>';
        card.innerHTML = img + '<div><div class="v6-person-name">' + row.name + '</div>' +
          '<div class="v6-person-status">' + status +
          (row.held ? ' · held' : '') + (row.frozen ? ' · frozen' : '') + '</div>' + chip + '</div>';
        var actions = el('div', 'v6-person-actions');
        actions.appendChild(btn('Focus', 'eye', function () {
          var plan = focusPersonCamera(row.name);
          if (labCtx && labCtx.setHint) labCtx.setHint(plan.ok ? ('Flying to ' + row.name + '.') : ('Could not focus ' + row.name));
          renderHud();
        }));
        actions.appendChild(btn('Switch', 'play', function () {
          switchToCharacter(row.name, function (res) {
            if (labCtx && labCtx.setHint) labCtx.setHint(res.ok || res.pending ? ('Now playing as ' + row.name + '.') : ('Could not switch (' + res.reason + ').'));
            closePeopleWindow(); renderPeopleWindow(); renderHud();
          });
        }));
        actions.appendChild(btn('Pick up', 'hand', function () {
          setCameraMode('invisibleGod');
          var r = pickUpPerson(row.name);
          if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Picked up ' + row.name + '.') : ('Could not pick up: ' + r.reason));
          renderPeopleWindow(); renderHud();
        }));
        actions.appendChild(btn('Talk', 'users', function () {
          var r = talkTo(row.name);
          showDialogue(row.name, talkLineFor(row.name));
          if (labCtx && labCtx.setHint) labCtx.setHint('Talked to ' + row.name + ' — Affection ' + r.affection + ' · Trust ' + r.trust + '.');
          renderPeopleWindow(); renderHud();
        }));
        actions.appendChild(btn('Act', 'heart', function () { openActGiftPanel(row.name, 'act'); }));
        actions.appendChild(btn('Gift', 'gift', function () { openActGiftPanel(row.name, 'gift'); }));
        card.appendChild(actions);
        card.addEventListener('click', function (ev) {
          if (ev.target && ev.target.closest && ev.target.closest('button')) return;
          focusPersonCamera(row.name); renderHud();
        });
        list.appendChild(card);
      });
    }
    api._renderPeopleWindow = renderPeopleWindow;
    /* Minimap, Cyberpunk pattern rebuilt as DOM: bottom-left lot
     * buttons + NPC names, not copied art. */
    var minimap = el('div', 'v6-minimap v6-glass'); minimap.id = 'v6Minimap';
    WORLD_LOTS.forEach(function (lot) {
      minimap.appendChild(btn(lot.name, 'map', function () { goToLot(lot.id); renderHud(); }));
    });
    rootEl.appendChild(minimap);
    var win = el('section', 'v6-window v6-glass'); win.id = 'menusV6Window';
    win.innerHTML = '<div class="v6-window-head"><span class="v6-window-title" id="v6WindowTitle">Live World</span></div>' +
      '<div class="v6-window-body" id="v6WindowBody"></div>' +
      '<details class="v6-debug"><summary>Debug (collapsed)</summary><div class="v6-card" id="v6DebugBody">Debug detail lives here, closed by default, never as the main view.</div></details>';
    var closeBtn = btn('Close', 'close', function () { api.closeWindow(); });
    win.appendChild(closeBtn);
    rootEl.appendChild(win);
    var dock = el('div', 'v6-dock v6-glass');
    WINDOWS.forEach(function (w) {
      dock.appendChild(btn(w.title, w.icon, function () { api.openWindow(w.id); }));
    });
    rootEl.appendChild(dock);
    /* LIVE-FIX 2026-11-05 (P1-2): the dialogue strip. HS2-measured
     * style: one small bottom-centre strip, her line only (max ~23
     * words), tap to dismiss, gone after 6 s. Talk used to change
     * numbers only, with no words on screen at all. */
    var dialogueEl = doc.createElement('div');
    dialogueEl.id = 'v6Dialogue';
    dialogueEl.setAttribute('style', 'display:none; position:fixed; left:50%; bottom:96px; transform:translateX(-50%); max-width:60%; z-index:60; padding:10px 16px; border-radius:20px; background:rgba(10,16,28,0.55); -webkit-backdrop-filter:blur(16px) saturate(160%); backdrop-filter:blur(16px) saturate(160%); color:#fff; font-size:15px; line-height:1.35; text-align:center; cursor:pointer;');
    doc.body.appendChild(dialogueEl);
    var dialogueTimer = null;
    function showDialogue(name, line) {
      if (!dialogueEl || !line) return;
      dialogueEl.textContent = name + ': ' + line;
      dialogueEl.style.display = 'block';
      if (dialogueTimer) clearTimeout(dialogueTimer);
      dialogueTimer = setTimeout(function () { dialogueEl.style.display = 'none'; }, 6000);
    }
    dialogueEl.addEventListener('click', function () { dialogueEl.style.display = 'none'; if (dialogueTimer) clearTimeout(dialogueTimer); });
    /* LIVE-FIX 2026-11-05 (P1-3/P1-4): the Act + Gift panel. Small
     * bottom-right glass panel (staged island-interaction-ui v2
     * pattern): max 5 acts, stage-gated, locked ones greyed with no
     * explanation; gifts paginated 6/page, every gift +1 (liked-gift
     * preferences are OWED, never guessed). Stop is always on top. */
    var actGiftState = { name: null, kind: null, giftPage: 0, showAllActs: false };
    var actGiftEl = doc.createElement('div');
    actGiftEl.id = 'v6ActGift';
    actGiftEl.setAttribute('style', 'display:none; position:fixed; right:12px; bottom:96px; width:min(420px,86vw); max-height:46vh; overflow-y:auto; z-index:55; padding:12px; border-radius:20px; background:rgba(10,16,28,0.55); -webkit-backdrop-filter:blur(16px) saturate(160%); backdrop-filter:blur(16px) saturate(160%); color:#fff; font-size:15px;');
    doc.body.appendChild(actGiftEl);
    function openActGiftPanel(name, kind) {
      actGiftState.name = name; actGiftState.kind = kind; actGiftState.giftPage = 0; actGiftState.showAllActs = false;
      renderActGiftPanel();
      actGiftEl.style.display = 'block';
      /* PanelManager (owner front-end law 2026-11-08; live-proof fix
       * 2026-11-09): the Act/Gift panel is an in-world panel like the
       * others, so it joins the one-panel rule — opening it closes
       * the People window / world window it was launched from, and it
       * gains the same dismissals (its Close button, tapping the
       * world, device Back). Before this it stacked on top of the
       * People window (two panels at once, 46vh tall, hanging below
       * the sheet line). The People open-flag is cleared through its
       * own close path first so the HUD refresh cannot resurrect the
       * People panel over this one. */
      if (peopleWindowOpen) { closePeopleWindow(); if (api._renderPeopleWindow) api._renderPeopleWindow(); }
      if (window.PanelManager) window.PanelManager.open(actGiftEl);
    }
    function closeActGiftPanel() {
      actGiftEl.style.display = 'none'; actGiftState.name = null;
      if (window.PanelManager) window.PanelManager.close(actGiftEl);
    }
    function renderActGiftPanel() {
      var st = actGiftState;
      if (!st.name) return;
      var rel = world.relationships[st.name] || { affection: 50, trust: 50 };
      var stage = stageForAffection(rel.affection);
      actGiftEl.innerHTML = '';
      var head = el('div', 'v6-card');
      head.innerHTML = '<b>' + st.name + '</b> · ' + stage;
      head.appendChild(btn('Stop', 'stop', function () { closeActGiftPanel(); renderHud(); }));
      head.appendChild(btn('Close', 'close', function () { closeActGiftPanel(); }));
      actGiftEl.appendChild(head);
      if (st.kind === 'act') {
        var list = WORLD_ACTS.map(function (a) {
          return { a: a, locked: stageIndex(stage) < stageIndex(a.minStage) || rel.affection < a.relationship };
        });
        var shown = st.showAllActs ? list : list.slice(0, 5);
        shown.forEach(function (row) {
          var card = el('div', 'v6-card');
          card.innerHTML = '<b>' + row.a.name + '</b><br>' + row.a.what;
          var b = btn(row.a.name, 'heart', function () {
            var gain = Math.min(row.a.base, 6);
            var r = bumpRelationship(st.name, gain, 1);
            showDialogue(st.name, row.a.what);
            if (labCtx && labCtx.setHint) labCtx.setHint(row.a.name + ' with ' + st.name + ' — Affection ' + r.affection + '.');
            renderActGiftPanel(); renderHud();
          });
          if (row.locked) { b.disabled = true; b.style.opacity = '0.45'; }
          card.appendChild(b);
          actGiftEl.appendChild(card);
        });
        if (!st.showAllActs && list.length > 5) {
          actGiftEl.appendChild(btn('More', 'grid', function () { actGiftState.showAllActs = true; renderActGiftPanel(); }));
        }
      } else {
        var per = 6, pages = Math.ceil(WORLD_GIFTS.length / per);
        var page = Math.max(0, Math.min(st.giftPage, pages - 1));
        WORLD_GIFTS.slice(page * per, page * per + per).forEach(function (g) {
          var card = el('div', 'v6-card');
          card.innerHTML = '<b>' + g.name + '</b>';
          var locked = rel.affection < 10;
          var b = btn('Give', 'gift', function () {
            var r = bumpRelationship(st.name, 1, 1);
            showDialogue(st.name, 'She takes the ' + g.name + '.');
            if (labCtx && labCtx.setHint) labCtx.setHint('Gave ' + g.name + ' to ' + st.name + ' — Affection ' + r.affection + '.');
            renderActGiftPanel(); renderHud();
          });
          if (locked) { b.disabled = true; b.style.opacity = '0.45'; }
          card.appendChild(b);
          actGiftEl.appendChild(card);
        });
        var nav = el('div', 'v6-card');
        nav.appendChild(btn('‹ Prev', 'arrow', function () { actGiftState.giftPage = Math.max(0, page - 1); renderActGiftPanel(); }));
        nav.appendChild(doc.createTextNode(' Page ' + (page + 1) + ' of ' + pages + ' '));
        nav.appendChild(btn('Next ›', 'arrow', function () { actGiftState.giftPage = Math.min(pages - 1, page + 1); renderActGiftPanel(); }));
        actGiftEl.appendChild(nav);
      }
    }
    hostEl.appendChild(rootEl);
    function renderHud() {
      var hh = Math.floor(world.clockMinutes / 60), mm = Math.floor(world.clockMinutes % 60);
      var c = doc.getElementById('v6HudClock'); if (c) c.textContent = 'World time ' + hh + ':' + (mm < 10 ? '0' + mm : mm);
      var m = doc.getElementById('v6HudMoney'); if (m) m.textContent = 'Money ' + world.money;
      var cam = doc.getElementById('v6HudCamera'); if (cam) cam.textContent = 'Camera: ' + CAMERA_MODES[world.cameraMode].label;
      var pk = doc.getElementById('v6HudPicked'); if (pk) pk.textContent = 'Picked: ' + (world.selectedCharacter || 'none yet — world still playing');
      /* HEADED FIX 2026-11-03: the player position lives in the
       * HUD too, refreshed on every renderHud, so a D-pad move is
       * visible even when the worldpreview window is not open. */
      var pp = doc.getElementById('v6HudPlayer'); if (pp) pp.textContent = 'Player at ' + world.player.x.toFixed(1) + ', ' + world.player.z.toFixed(1);
      /* BUILD MARKER 2026-11-08: the build tag rides in the in-world
       * HUD too, so a re-test can prove which build a tab runs at
       * the exact moment Play lands ("Playing as …" and the tag on
       * the same screen). Read from window.PhysiqueLabBuild, stamped
       * by the menu script — blank when the menu script did not
       * load, never a guessed tag. */
      var bd = doc.getElementById('v6HudBuild'); if (bd) bd.textContent = (typeof window !== 'undefined' && window.PhysiqueLabBuild) ? ('Build ' + window.PhysiqueLabBuild) : '';
      /* GAP-FILL 2026-11-04: keep the in-world switch bar honest on
       * every HUD refresh, so a headed check reads the real player
       * and the real target instead of a stale label. */
      var sl = doc.getElementById('v6SwitchLabel');
      if (sl) { var tgt = switchTargetName(); sl.textContent = 'Playing as ' + currentPlayerName() + (tgt ? (' · Switch to ' + tgt) : ' · No neighbour yet'); }
      var sb = doc.getElementById('v6SwitchButton');
      if (sb) { var tgt2 = switchTargetName(); var span = sb.querySelector('span'); if (span) span.textContent = tgt2 ? ('Switch to ' + tgt2) : 'Switch character'; else sb.textContent = tgt2 ? ('Switch to ' + tgt2) : 'Switch character'; }
      var ro = doc.getElementById('v6PlayerReadout'); if (ro) ro.textContent = 'Player at ' + world.player.x.toFixed(1) + ', ' + world.player.z.toFixed(1);
      var dbg = doc.getElementById('v6DebugBody'); if (dbg) dbg.textContent = 'Frames: ' + world.frameCount + ' · world: ' + world.worldId + ' · camera: ' + world.cameraMode + ' · render: ' + world.renderState.state;
      var ld = doc.getElementById('v6Loading');
      if (ld) {
        if (world.renderState.state === 'ready') {
          var life = world.lifeCycle.currentName ? (' Living: ' + world.lifeCycle.currentName + '.') : '';
          ld.textContent = 'World ready.' + life;
          if (ld.classList && ld.classList.add) ld.classList.add('is-ready');
        } else if (world.renderState.state === 'webgl-unavailable') {
          if (ld.classList && ld.classList.remove) ld.classList.remove('is-ready');
          ld.textContent = '3D could not start on this device: ' + (world.renderState.error || 'unknown renderer error') + '. The flat town map below still works — pick a lot to open it.';
        } else {
          if (ld.classList && ld.classList.remove) ld.classList.remove('is-ready');
          ld.textContent = 'Loading world... step ' + world.renderState.step + ' of ' + world.renderState.steps + '. Town, roads, lots and neighbours are being built.';
        }
      }
      var lifeEl = doc.getElementById('v6LifeLabel');
      if (lifeEl) {
        var act = '';
        if (world.lifeCycle.currentName) {
          var lifeNow = ensureLife(world.lifeCycle.currentName);
          act = lifeNow.activity ? (' · ' + lifeNow.activity) : '';
        }
        /* LIVE-FIX 2026-11-05 (P0-2): a no-clip featured model says
         * so in the label instead of implying a clip is playing; a
         * failed load says so instead of "loading…" forever. */
        lifeEl.textContent = world.lifeCycle.currentName
          ? ('Living now: ' + world.lifeCycle.currentName + act + (world.lifeCycle.currentClip ? (' · ' + world.lifeCycle.currentClip) : ' (no motion clip yet)'))
          : (world.lifeCycle.loadError || 'Living now: loading first character…');
      }
      if (peopleWindowOpen && api._renderPeopleWindow) {
        /* Keep activity labels fresh while the choose-window is open. */
        try { api._renderPeopleWindow(); } catch (ePeep) {}
      }
    }
    function renderBody(content) {
      var body = doc.getElementById('v6WindowBody');
      if (!body) return;
      body.innerHTML = '';
      content.controls.forEach(function (ctl) {
        var card = el('div', 'v6-card');
        if (ctl.type === 'character-card') {
          card.innerHTML = icon('user') + '<b>' + ctl.name + '</b><br>' + ctl.statusText;
          /* REAL SWITCH (not the old camera-only Pick): load the
           * neighbour's served file and swap the controlled body.
           * No served file -> plain message, no capsule swap.
           * GAP-FILL 2026-11-04: labelled "Switch to <name>" (not
           * bare "Pick") so a headed check can find the switch
           * control by its own words, in this window and in the
           * in-world switch bar below. */
          card.appendChild(btn('Focus ' + ctl.name, 'eye', function () {
            world.selectedCharacter = ctl.name;
            world.tappedNeighbour = ctl.name;
            try { pickCharacter(ctl.name); } catch (e) {}
            if (labCtx && labCtx.setHint) labCtx.setHint('Focused ' + ctl.name + ' — tap Start as them to play as that body.');
            renderHud();
          }));
          card.appendChild(btn('Start as them', 'play', function () {
            setCameraMode('firstPerson');
            switchToCharacter(ctl.name, function (res) {
              if (labCtx && labCtx.setHint) labCtx.setHint(res.ok || res.pending ? ('Now playing as ' + ctl.name + '.') : ('Could not start as ' + ctl.name + ' (' + res.reason + ').'));
              renderHud();
            });
          }));
          card.appendChild(btn('Switch to ' + ctl.name, 'play', function () {
            switchToCharacter(ctl.name, function (res) {
              if (res.ok || res.pending) { renderHud(); }
              else if (labCtx && labCtx.setHint) {
                if (res.reason === 'no-served-file') labCtx.setHint('No served file for ' + ctl.name + ' — load from device');
                else labCtx.setHint('Could not switch to ' + ctl.name + ' (' + res.reason + '). Tap Pick again to retry.');
              }
              if (res.ok) renderHud();
            });
          }));
        } else if (ctl.type === 'toggle') {
          card.innerHTML = '<b>' + ctl.label + '</b>: ' + (ctl.value ? 'On' : 'Off');
          card.appendChild(btn(ctl.value ? 'Turn off' : 'Turn on', 'settings', function () { toggleSetting(ctl.key); api.openWindow(world.activeWindow || 'settings'); }));
        } else if (ctl.type === 'needs-bar') {
          card.innerHTML = '<b>' + ctl.key + '</b> ' + ctl.value + '<div class="v6-bar"><div class="v6-bar-fill" style="width:' + ctl.value + '%"></div></div>';
        } else if (ctl.type === 'lot-card') {
          card.innerHTML = icon('map') + '<b>' + ctl.name + '</b>' + (ctl.interior ? '<br>Inside: ' + ctl.interior : '');
          card.appendChild(btn('Go', 'arrow', function () { goToLot(ctl.id); renderHud(); }));
        } else if (ctl.type === 'quest-card') {
          card.innerHTML = '<b>' + ctl.name + '</b><br>' + ctl.detail + '<br>' + (ctl.complete ? 'Done' : 'In progress');
        } else if (ctl.type === 'camera-card') {
          card.innerHTML = '<b>' + ctl.label + '</b><br>' + ctl.description + (ctl.working ? '' : '<br>Not working yet');
          card.appendChild(btn(ctl.current ? 'Current' : 'Use this camera', 'camera', function () { setCameraMode(ctl.id); renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow); }));
        } else if (ctl.type === 'viewcam') {
          card.innerHTML = '<b>VIEW camera</b> <span style="opacity:.7">Prisma / WWE</span><br>Orbit · Crane ↑↓ · Truck ←→ · Dolly · Full/Bust/Face/Lower · keys WASD QE R 1–4 · pinch / Shift+wheel';
          var grid = el('div', 'v6-viewcam');
          var vc = ensureViewerCam();
          var glass = (vc && vc.glassButtons) ? vc.glassButtons() : [];
          glass.forEach(function (g) {
            grid.appendChild(btn(g.label, 'camera', function () {
              var v = ensureViewerCam();
              if (v) v.nudge(g.action);
              if (labCtx && labCtx.setHint) labCtx.setHint('VIEW: ' + g.label);
            }));
          });
          card.appendChild(grid);
          var parts = el('div', 'v6-viewcam-parts');
          var pb = (vc && vc.partButtons) ? vc.partButtons() : [
            { id: 'full', label: 'Full' }, { id: 'bust', label: 'Bust' },
            { id: 'face', label: 'Face' }, { id: 'lower', label: 'Lower' }
          ];
          pb.forEach(function (g) {
            parts.appendChild(btn(g.label, 'eye', function () {
              var v = ensureViewerCam();
              if (v) v.applyPreset(g.id || g.preset);
              if (labCtx && labCtx.setHint) labCtx.setHint('Framing: ' + g.label);
            }));
          });
          card.appendChild(parts);
        } else if (ctl.type === 'item-card') {
          card.innerHTML = '<b>' + ctl.id + '</b><br><span class="v6-life-label">' + (ctl.file || '') + '</span>';
          card.appendChild(btn('USE ' + ctl.id, 'hand', function () {
            var who = world.selectedCharacter || (world.lifeCycle && world.lifeCycle.currentName) || (LIFE_ROSTER[0] && LIFE_ROSTER[0].name);
            if (!who) { if (labCtx && labCtx.setHint) labCtx.setHint('Pick a character first.'); return; }
            var r = interactWithItem(who, ctl.id, { roll: 0.02 });
            if (labCtx && labCtx.setHint) {
              labCtx.setHint(r.ok
                ? ('Used ' + ctl.id + ' with ' + who + ' — ' + (r.reaction || 'ok') + '.')
                : ('Cannot USE ' + ctl.id + ': ' + (r.reason || 'blocked') + '.'));
            }
            renderHud();
          }));
        } else if (ctl.type === 'slider') {
          card.innerHTML = '<b>' + ctl.key + '</b>: ' + ctl.value;
        } else if (ctl.type === 'list-row') {
          card.innerHTML = icon(ctl.icon) + ctl.name;
        } else if (ctl.type === 'search') {
          var inp = doc.createElement('input'); inp.type = 'text'; inp.placeholder = ctl.placeholder; inp.className = 'v6-textbox';
          card.appendChild(inp);
        } else if (ctl.type === 'dpad') {
          card.innerHTML = '<b>Move the player</b><br>Tap, hold a button, or use arrow keys. Player position updates in the HUD above on every move.';
          var pad = el('div', 'v6-dpad');
          /* HEADED FIX: a held button must keep moving (the old
           * button only fired one click, so a 2s or 25s hold looked
           * like nothing). pointerdown moves once and repeats
           * every 150 ms until release; click is the keyboard /
           * fallback path and is ignored just after a pointer
           * move so one press never counts twice. */
          function holdBtn(label, glyph, dx, dz, col, row) {
            var b = el('button', 'v6-btn'); b.type = 'button';
            /* OWNER FIX 2026-11-08: every direction used to render the
             * same right-arrow icon with its label spilling out of the
             * 48px cell (owner screenshot: four right arrows, labels
             * clipped). Each direction now carries its OWN arrow glyph
             * with the label stacked inside the button, laid out as a
             * real D-pad cross. */
            b.innerHTML = '<span class="v6-arrow" aria-hidden="true">' + glyph + '</span><span class="v6-dpad-label">' + label + '</span>';
            b.setAttribute('aria-label', 'Move ' + label);
            b.style.gridColumn = String(col); b.style.gridRow = String(row);
            var timer = null, lastPointer = 0;
            function step() { movePlayer(dx, dz); renderHud(); }
            function clear() { if (timer) { clearInterval(timer); timer = null; } }
            b.addEventListener('pointerdown', function () { lastPointer = Date.now(); step(); clear(); timer = setInterval(step, 150); });
            ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (ev) { b.addEventListener(ev, clear); });
            b.addEventListener('click', function () { if (Date.now() - lastPointer > 300) step(); });
            return b;
          }
          pad.appendChild(holdBtn('Up', '\u25B2', 0, -1, 2, 1));
          pad.appendChild(holdBtn('Left', '\u25C0', -1, 0, 1, 2));
          pad.appendChild(holdBtn('Right', '\u25B6', 1, 0, 3, 2));
          pad.appendChild(holdBtn('Down', '\u25BC', 0, 1, 2, 3));
          card.appendChild(pad);
        } else if (ctl.type === 'consent-bar') {
          card.className = 'v6-consent'; card.innerHTML = '<b>' + ctl.text + '</b>';
          card.appendChild(btn('Stop', 'stop', function () { world.stopped = true; renderHud(); }));
        } else if (ctl.type === 'relationship-card') {
          card.innerHTML = '<b>' + ctl.name + '</b><br>Affection ' + ctl.affection + ' · Trust ' + ctl.trust + '<br>Pokes ' + (ctl.pokeCount || 0);
          card.appendChild(btn('Talk', 'chat', function () {
            var r = talkTo(ctl.name);
            showDialogue(ctl.name, talkLineFor(ctl.name));
            if (labCtx && labCtx.setHint) labCtx.setHint('Talked to ' + ctl.name + ' — Affection ' + r.affection + ' · Trust ' + r.trust + '.');
            renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow);
          }));
          card.appendChild(btn('Poke', 'hand', function () {
            var r = pokeFigure(ctl.name);
            if (labCtx && labCtx.setHint) labCtx.setHint('Poked ' + ctl.name + ' — ' + r.pokeCount + ' poke' + (r.pokeCount === 1 ? '' : 's') + ' · Affection ' + r.affection + ' · Trust ' + r.trust + '.');
            renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow);
          }));
          /* LIVE-FIX 2026-11-05 (P1-3/P1-4): the Act and Gift
           * buttons the playthrough could not find anywhere. They
           * open the small Act/Gift panel for this character. */
          card.appendChild(btn('Act', 'heart', function () { openActGiftPanel(ctl.name, 'act'); }));
          card.appendChild(btn('Gift', 'gift', function () { openActGiftPanel(ctl.name, 'gift'); }));
          /* GAP-FILL 2026-11-04: the switch, in the Relationships
           * window too — Talk/Poke alone are not a switch, which is
           * why the headed check reported "Relationships works but
           * is not the switch". Same switchToCharacter as the
           * in-world bar, same no-served-file plain message. */
          card.appendChild(btn('Switch to ' + ctl.name, 'play', function () {
            switchToCharacter(ctl.name, function (res) {
              if (labCtx && labCtx.setHint) labCtx.setHint(res.ok ? ('Now playing as ' + ctl.name + '.') : ('Could not switch to ' + ctl.name + ' (' + res.reason + ').'));
              renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow);
            });
          }));
        } else if (ctl.type === 'life-status') {
          card.innerHTML = '<span class="v6-life-label" id="v6LifeLabel">' + ctl.text + '</span>';
        } else if (ctl.type === 'button') {
          if (ctl.label === 'Save game') {
            card.appendChild(btn(ctl.label, 'save', function () {
              var r = saveGame();
              if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Saved to slot ' + (r.slot + 1) + '.') : (r.reason === 'slots-full' ? 'All 3 save slots are full — delete one in Saves first.' : 'Could not save: ' + r.reason + '.'));
              renderHud();
            }));
          } else if (ctl.action === 'stay-god') {
            card.appendChild(btn(ctl.label, 'eye', function () {
              setCameraMode('invisibleGod');
              if (labCtx && labCtx.setHint) labCtx.setHint('Invisible God — free camera over the live town. Characters keep living.');
              renderHud();
            }));
          } else if (ctl.action === 'open-people') {
            card.appendChild(btn(ctl.label, 'users', function () {
              openPeopleWindow();
              if (api._renderPeopleWindow) api._renderPeopleWindow();
              if (labCtx && labCtx.setHint) labCtx.setHint('People in this world — browse, focus, then Switch to them if you want to embody.');
              renderHud();
            }));
          } else if (ctl.action === 'open-digest') {
            card.appendChild(btn(ctl.label, 'clock', function () {
              var dig = getAwayDigest(8);
              var panel = doc.getElementById('v6Digest');
              if (panel) {
                panel.classList.add('is-open');
                var body = doc.getElementById('v6DigestBody');
                if (body) {
                  var rows2 = (dig.entries && dig.entries.length) ? dig.entries : dig.lines.map(function (ln) { return { line: ln, portrait: null }; });
                  body.innerHTML = rows2.map(function (en) {
                    var img = en.portrait ? ('<img src="' + en.portrait + '" alt="">') : '<span></span>';
                    return '<div class="v6-digest-row">' + img + '<span>' + (en.line || '') + '</span></div>';
                  }).join('');
                }
              }
              renderHud();
            }));
          } else if (ctl.action === 'shrink-eye') {
            card.appendChild(btn(ctl.label, 'eye', function () {
              var name = world.selectedCharacter || world.lifeCycle.currentName || (LIFE_ROSTER[0] && LIFE_ROSTER[0].name);
              var r = shrinkToEyeLevel(name);
              if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('At ' + r.character + "'s eyes — same world.") : ('Cannot shrink: ' + r.reason));
              renderHud();
            }));
          } else if (ctl.action === 'choose-character') {
            card.appendChild(btn(ctl.label, 'users', function () { api.openWindow('character'); }));
          } else if (ctl.action === 'start-as-featured') {
            card.appendChild(btn(ctl.label, 'play', function () {
              var name = world.lifeCycle.currentName || world.selectedCharacter || (LIFE_ROSTER[0] && LIFE_ROSTER[0].name);
              if (!name) { if (labCtx && labCtx.setHint) labCtx.setHint('No featured character yet.'); return; }
              setCameraMode('firstPerson');
              switchToCharacter(name, function (res) {
                if (labCtx && labCtx.setHint) labCtx.setHint(res.ok || res.pending ? ('Now playing as ' + name + ' in this same world.') : ('Could not start as ' + name + ' (' + res.reason + ').'));
                renderHud();
              });
            }));
          } else if (ctl.action === 'create-own') {
            card.appendChild(btn(ctl.label, 'plus', function () {
              api.openWindow('maker');
              if (labCtx && labCtx.setHint) labCtx.setHint('Create your own — Maker sliders (GNM face + MPFB body patterns). Build-A-Bod Female is also in the character list.');
            }));
          } else if (ctl.action === 'open-studio') {
            card.appendChild(btn(ctl.label, 'photo', function () {
              try {
                if (root.PhysicsLab && typeof root.PhysicsLab.enter === 'function') root.PhysicsLab.enter('adultstudio');
                else api.openWindow('studio');
              } catch (e) { api.openWindow('studio'); }
            }));
          } else if (ctl.action === 'open-items') {
            card.appendChild(btn(ctl.label, 'grid', function () {
              api.openWindow('items');
              if (labCtx && labCtx.setHint) labCtx.setHint('Items & Toys — USE an on-disk phone toy with consent.');
            }));
          } else if (ctl.action === 'open-view') {
            card.appendChild(btn(ctl.label, 'camera', function () {
              setCameraMode('viewInspect');
              api.openWindow('camera');
              if (labCtx && labCtx.setHint) labCtx.setHint('VIEW / Studio camera — orbit, crane, truck, dolly, Full/Bust/Face/Lower.');
              renderHud();
            }));
          } else if (ctl.action === 'open-settings') {
            card.appendChild(btn(ctl.label, 'settings', function () { api.openWindow('settings'); }));
          } else if (ctl.action === 'eat' || ctl.action === 'rest' || ctl.action === 'chat' || ctl.action === 'play') {
            card.appendChild(btn(ctl.label, 'heart', function () { doAction(ctl.action); api.openWindow('story'); }));
          } else if (ctl.action === 'poke-player') {
            card.appendChild(btn(ctl.label, 'hand', function () { pokeFigure('player'); renderHud(); }));
          } else if (ctl.action === 'frame-player') {
            card.appendChild(btn(ctl.label, 'camera', function () { goToLot('town-square'); renderHud(); }));
          } else if (ctl.label === 'Resume') {
            card.appendChild(btn(ctl.label, 'play', function () { api.closeWindow(); }));
          } else if (ctl.label === 'Settings') {
            card.appendChild(btn(ctl.label, 'settings', function () { api.openWindow('settings'); }));
          } else if (ctl.label === 'Main Menu' || ctl.label === 'Character Select' || ctl.label === 'Town') {
            card.appendChild(btn(ctl.label, 'home', function () { api.openWindow(ctl.label === 'Main Menu' ? 'main' : ctl.label === 'Town' ? 'town' : 'character'); }));
          } else if (ctl.label === 'Play' || ctl.label === 'Continue') {
            card.appendChild(btn(ctl.label, 'play', function () { api.openWindow('boot'); }));
          } else {
            card.appendChild(btn(ctl.label, 'play', function () {}));
          }
        } else if (ctl.type === 'save-empty') {
          card.innerHTML = '<b>Save slot ' + (ctl.slot + 1) + '</b><br>No save yet';
          card.appendChild(btn('Save here', 'save', function () {
            var r = saveGame(ctl.slot);
            if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Saved to slot ' + (ctl.slot + 1) + '.') : ('Could not save: ' + r.reason + '.'));
            if (world.activeWindow) api.openWindow(world.activeWindow);
          }));
        } else if (ctl.type === 'save-row') {
          var hh2 = Math.floor(ctl.clockMinutes / 60), mm2 = Math.floor(ctl.clockMinutes % 60);
          card.innerHTML = '<b>Save slot ' + (ctl.slot + 1) + '</b><br>' + ctl.character +
            (ctl.file ? '' : ' (no served file)') + '<br>Player at ' + ctl.player.x.toFixed(1) + ', ' + ctl.player.z.toFixed(1) +
            '<br>World time ' + hh2 + ':' + (mm2 < 10 ? '0' + mm2 : mm2) +
            '<br>Hunger ' + ctl.needs.hunger + ' · Energy ' + ctl.needs.energy + ' · Mood ' + ctl.needs.mood +
            '<br>Saved ' + ctl.savedAt;
          card.appendChild(btn('Load', 'play', function () {
            loadSave(ctl.slot, function (r) {
              if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Loaded save slot ' + (ctl.slot + 1) + '.') : ('Could not load save slot ' + (ctl.slot + 1) + ': ' + (r.reason || 'unknown') + '.'));
              renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow);
            });
          }));
          card.appendChild(btn('Delete', 'close', function () {
            var WSd = worldSaveApi();
            if (WSd && hasStorage()) WSd.deleteSlot(localStorage, ctl.slot);
            if (world.activeWindow) api.openWindow(world.activeWindow);
          }));
        } else if (ctl.type === 'save-error') {
          card.textContent = ctl.text;
        } else if (ctl.type === 'readout' || ctl.type === 'about') {
          card.textContent = ctl.text;
          if (ctl.type === 'readout') card.id = 'v6PlayerReadout';
        }
        body.appendChild(card);
      });
    }
    api.openWindow = function (id) {
      var content = windowContent(id);
      if (!content.ok) return content;
      var title = doc.getElementById('v6WindowTitle'); if (title) title.textContent = content.title;
      renderBody(content);
      world.activeWindow = id; renderHud();
      /* PanelManager (owner front-end law 2026-11-08): the world
       * window is ONE docked panel — opening it closes the People /
       * Digest panels, and it is dismissible (its Close button,
       * tapping the world, device Back). */
      var winEl = doc.getElementById('menusV6Window');
      if (winEl) { winEl.style.display = ''; if (window.PanelManager) window.PanelManager.open(winEl); }
      return { ok: true, id: id, singleActiveWindow: true, openWindowCount: 1, controlCount: content.controls.length };
    };
    api.closeWindow = function () {
      world.activeWindow = null; renderHud();
      var winEl2 = doc.getElementById('menusV6Window');
      if (winEl2) { winEl2.style.display = 'none'; if (window.PanelManager) window.PanelManager.close(winEl2); }
      return { ok: true, worldStillPlaying: world.running, openWindowCount: 0 };
    };
    renderHud();
    api._refreshHud = renderHud;
    api.openWindow('worldpreview');
    return { ok: true, mounted: true, singleActiveWindow: true };
  };

  /* Real-time 3D world. Bright sky (not black), bright lights,
   * real lot geometry, interiors, lamp posts, walking figures
   * with legs and arms, a movable player figure, NPC schedules
   * (walk, then dwell at a lot, then walk on). */
  /* Featured living character on the lobby: one real GLB + one real
   * moving clip at a time, swapped every 15–30 seconds. Distant NPCs
   * stay capsule stand-ins until their own GLB is loaded. */
  var featuredRoot = null, featuredMixer = null, featuredLoadToken = 0, featuredFailStreak = 0;
  function lifeRandomDelayMs() {
    return LIFE_MIN_MS + Math.floor(Math.random() * (LIFE_MAX_MS - LIFE_MIN_MS + 1));
  }
  function disposeFeatured() {
    if (featuredMixer) { try { featuredMixer.stopAllAction(); } catch (e) {} featuredMixer = null; }
    if (featuredRoot) {
      try {
        if (worldGroup) worldGroup.remove(featuredRoot);
        else if (labCtx && labCtx.scene) labCtx.scene.remove(featuredRoot);
      } catch (e) {}
      try {
        featuredRoot.traverse(function (o) {
          if (o.geometry && o.geometry.dispose) o.geometry.dispose();
          if (o.material) {
            var mats = Array.isArray(o.material) ? o.material : [o.material];
            mats.forEach(function (m) { if (m && m.dispose) m.dispose(); });
          }
        });
      } catch (e) {}
      featuredRoot = null;
    }
  }
  function pickFeaturedClip(clips, preferred) {
    if (!clips || !clips.length) return null;
    /* LIVE-FIX 2026-11-05: never play the measured T-pose clip.
     * QHala_AUTHORED_LIFE_v01 holds the arms 88.8–105.4° out for the
     * full 6 s (arm-angle probe) — it is a T-pose with a moving label.
     * Zero-duration clips are degenerate, not motion. Either one is
     * skipped, never presented as alive. */
    function usable(c) {
      if (!c) return false;
      var n = c.name || '';
      if (/QHala_AUTHORED_LIFE_v01/i.test(n)) return false;
      if (!(c.duration > 0)) return false;
      return true;
    }
    if (preferred) {
      for (var i = 0; i < clips.length; i++) if (clips[i].name === preferred && usable(clips[i])) return clips[i];
      for (var j = 0; j < clips.length; j++) if (clips[j].name && clips[j].name.indexOf(preferred) >= 0 && usable(clips[j])) return clips[j];
    }
    for (var k = 0; k < clips.length; k++) {
      var n = clips[k].name || '';
      if (/QHala_AUTHORED_LIFE_v01|AUTHORED_LIFE|AUTHORED_idle|AUTHORED_step|PondStep|STUDY_v5_bvh/i.test(n) && usable(clips[k])) return clips[k];
      if (/Dance_Loop__retarget_ual|Idle_Loop__retarget_ual|Walk_Loop__retarget_ual/i.test(n) && usable(clips[k])) return clips[k];
    }
    for (var m = 0; m < clips.length; m++) if (usable(clips[m])) return clips[m];
    return null;
  }
  function placeFeatured(root, THREE) {
    if (!root || !THREE) return;
    try {
      var box = new THREE.Box3().setFromObject(root);
      var size = new THREE.Vector3(); box.getSize(size);
      var center = new THREE.Vector3(); box.getCenter(center);
      var tall = Math.max(size.y, 0.001);
      var scale = 1.7 / tall;
      root.scale.setScalar(scale);
      box.setFromObject(root); box.getCenter(center); box.getSize(size);
      root.position.set(2.2 - center.x, -box.min.y, 1.5 - center.z);
    } catch (e) {
      root.position.set(2.2, 0, 1.5);
    }
  }
  function loadFeaturedEntry(entry, token) {
    if (!labCtx || !labCtx.THREE || !entry) return;
    var THREE = labCtx.THREE;
    var Loader = THREE.GLTFLoader;
    if (!Loader) {
      world.lifeCycle.loading = false;
      world.lifeCycle.nextAtMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + lifeRandomDelayMs();
      return;
    }
    world.lifeCycle.loading = true;
    var loader = new Loader();
    /* LIVE-FIX 2026-11-05 (P0-2): Kiriko's served GLB uses
     * EXT_meshopt_compression — without a decoder her featured load
     * fails forever. model-viewer.js sets the same decoder; the
     * world loader must too. */
    try { if (root.MeshoptDecoder) loader.setMeshoptDecoder(root.MeshoptDecoder); } catch (eM) {}
    loader.load(entry.file, function (gltf) {
      if (token !== featuredLoadToken) return;
      disposeFeatured();
      var root = gltf.scene || (gltf.scenes && gltf.scenes[0]);
      if (!root) { world.lifeCycle.loading = false; return; }
      placeFeatured(root, THREE);
      root.userData.v6Featured = true;
      root.userData.v6FeaturedName = entry.name;
      if (worldGroup) worldGroup.add(root);
      else if (labCtx.scene) labCtx.scene.add(root);
      featuredRoot = root;
      /* noClip entries (Adri/Kiriko until their real clips land):
       * the real model stands in the town, but NO clip is claimed.
       * currentClip stays null and the life label says so plainly. */
      var clip = entry.noClip ? null : pickFeaturedClip(gltf.animations || [], entry.clip);
      if (clip && THREE.AnimationMixer) {
        featuredMixer = new THREE.AnimationMixer(root);
        var action = featuredMixer.clipAction(clip);
        action.reset(); action.setLoop(THREE.LoopRepeat, Infinity); action.play();
        /* Layer UAL Dance under STUDY when both exist — GTA5-like fluidity without ripping */
        var dance = null;
        for (var di = 0; di < (gltf.animations || []).length; di++) {
          if (/Dance_Loop__retarget_ual/i.test(gltf.animations[di].name || '')) { dance = gltf.animations[di]; break; }
        }
        if (dance && dance !== clip) {
          var dAct = featuredMixer.clipAction(dance);
          dAct.reset(); dAct.setLoop(THREE.LoopRepeat, Infinity); dAct.setEffectiveWeight(0.35); dAct.play();
          try { action.setEffectiveWeight(1.0); } catch (eW) {}
        }
        world.lifeCycle.currentClip = clip.name;
      } else {
        world.lifeCycle.currentClip = null;
      }
      /* Real Verlet jiggle on deform bones — not mesh.scale */
      try {
        var JE = root.JiggleEngine;
        if (JE && typeof JE.create === 'function') {
          root.userData.v6Jiggle = JE.create(THREE, root, { stiffness: 60, damping: 1.4, gravity: 1.0 });
        }
      } catch (eJig) { root.userData.v6Jiggle = null; }
      world.lifeCycle.currentName = entry.name;
      world.lifeCycle.currentFile = entry.file;
      world.lifeCycle.swaps += 1;
      world.lifeCycle.loading = false;
      featuredFailStreak = 0;
      world.lifeCycle.loadError = null;
      world.lifeCycle.nextAtMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + lifeRandomDelayMs();
      if (labCtx.setHint) labCtx.setHint('Living in town: ' + entry.name + (world.lifeCycle.currentClip ? (' · ' + world.lifeCycle.currentClip) : ' (no motion clip yet)') + '.');
      if (api._refreshHud) { try { api._refreshHud(); } catch (e) {} }
      if (world.activeWindow === 'boot' || world.activeWindow === 'main') {
        try { api.openWindow(world.activeWindow); } catch (e) {}
      }
    }, undefined, function () {
      if (token !== featuredLoadToken) return;
      world.lifeCycle.loading = false;
      featuredFailStreak += 1;
      /* LIVE-FIX 2026-11-05 (P0-2): the old 2 s retry spun forever
       * through missing files. After 3 straight failures, pause the
       * cycle 30 s and say so in the life label instead of spinning. */
      if (featuredFailStreak >= 3) {
        featuredFailStreak = 0;
        world.lifeCycle.loadError = 'Featured character files would not load — showing the town without a featured model.';
        world.lifeCycle.nextAtMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + 30000;
      } else {
        world.lifeCycle.nextAtMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + 2000;
      }
    });
  }
  function advanceLifeCycle(force) {
    if (!LIFE_ROSTER.length) return;
    if (world.lifeCycle.loading && !force) return;
    var now = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    if (!force && world.lifeCycle.nextAtMs && now < world.lifeCycle.nextAtMs) return;
    world.lifeCycle.index = (world.lifeCycle.index + 1) % LIFE_ROSTER.length;
    var entry = LIFE_ROSTER[world.lifeCycle.index];
    featuredLoadToken += 1;
    loadFeaturedEntry(entry, featuredLoadToken);
  }
  function startLifeCycle() {
    world.lifeCycle.index = -1;
    world.lifeCycle.nextAtMs = 0;
    world.lifeCycle.loading = false;
    advanceLifeCycle(true);
  }
  function stopLifeCycle() {
    featuredLoadToken += 1;
    disposeFeatured();
    world.lifeCycle.currentName = null;
    world.lifeCycle.currentFile = null;
    world.lifeCycle.currentClip = null;
    world.lifeCycle.loading = false;
  }
  api.advanceLifeCycle = advanceLifeCycle;
  api.startLifeCycle = startLifeCycle;
  api.stopLifeCycle = stopLifeCycle;
  api.getFeaturedLife = function () {
    return { name: world.lifeCycle.currentName, file: world.lifeCycle.currentFile, clip: world.lifeCycle.currentClip, swaps: world.lifeCycle.swaps, index: world.lifeCycle.index };
  };

  var labCtx = null, worldGroup = null, npcFigures = [], playerFigure = null, appliedMode = null;
  function mat(THREE, color) { return new THREE.MeshStandardMaterial({ color: color, roughness: 0.9, metalness: 0 }); }
  function box(THREE, w, h, d, color, x, y, z) {
    var m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(THREE, color));
    m.position.set(x, y, z); return m;
  }
  function figure(THREE, color, x, z) {
    var fig = new THREE.Group();
    var body = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.34, 1.0, 10), mat(THREE, color));
    body.position.y = 0.9; fig.add(body);
    var head = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 10), mat(THREE, 0xe8c8a0));
    head.position.y = 1.65; fig.add(head);
    var armL = box(THREE, 0.14, 0.8, 0.14, 0x333333, -0.42, 1.0, 0);
    var armR = box(THREE, 0.14, 0.8, 0.14, 0x333333, 0.42, 1.0, 0);
    var legL = box(THREE, 0.16, 0.6, 0.16, 0x222244, -0.15, 0.3, 0);
    var legR = box(THREE, 0.16, 0.6, 0.16, 0x222244, 0.15, 0.3, 0);
    fig.add(armL); fig.add(armR); fig.add(legL); fig.add(legR);
    fig.position.set(x, 0, z);
    fig.userData = { armL: armL, armR: armR, legL: legL, legR: legR, body: body, head: head };
    return fig;
  }
  /* On-disk furniture / env pieces / toys to land into lots (t38).
   * Files already in content/props, content/scenes/pieces, examples/toys|props.
   * Patterns only — no commercial rips. */
  var LOT_DRESSING = [
    { lot: 'house-1', file: 'content/props/bedDouble.glb', kind: 'furniture', y: 0, scale: 1.0, ox: 0, oz: -0.4 },
    { lot: 'house-1', file: 'content/props/lampRoundTable.glb', kind: 'furniture', y: 0, scale: 1.0, ox: 1.2, oz: 0.8 },
    { lot: 'house-1', file: 'content/props/chair.glb', kind: 'furniture', y: 0, scale: 1.0, ox: -1.1, oz: 0.6 },
    { lot: 'house-2', file: 'content/props/Sofa_01.glb', kind: 'furniture', y: 0, scale: 1.0, ox: 0, oz: 0.5 },
    { lot: 'house-2', file: 'content/props/bookcaseOpen.glb', kind: 'furniture', y: 0, scale: 1.0, ox: -1.2, oz: -0.6 },
    { lot: 'house-3', file: 'content/props/GothicBed_01.glb', kind: 'furniture', y: 0, scale: 0.9, ox: 0, oz: -0.3 },
    { lot: 'house-4', file: 'content/props/ArmChair_01.glb', kind: 'furniture', y: 0, scale: 1.0, ox: 0.6, oz: 0.4 },
    { lot: 'house-4', file: 'content/props/bookcaseOpen.glb', kind: 'furniture', y: 0, scale: 1.0, ox: -1.0, oz: -0.5 },
    { lot: 'cafe', file: 'content/props/dining_table.glb', kind: 'furniture', y: 0, scale: 0.85, ox: 0, oz: 2.2 },
    { lot: 'cafe', file: 'content/props/dining_chair_02.glb', kind: 'furniture', y: 0, scale: 1.0, ox: -0.9, oz: 2.2 },
    { lot: 'cafe', file: 'content/props/dining_chair_02.glb', kind: 'furniture', y: 0, scale: 1.0, ox: 0.9, oz: 2.2 },
    { lot: 'cafe', file: 'content/scenes/pieces/outdoor_table_chair_set_01.glb', kind: 'piece', y: 0, scale: 0.7, ox: 3.5, oz: 1.5 },
    { lot: 'park', file: 'content/scenes/pieces/outdoor_table_chair_set_01.glb', kind: 'piece', y: 0, scale: 0.8, ox: 2, oz: 2 },
    { lot: 'park', file: 'content/props/Rockingchair_01.glb', kind: 'furniture', y: 0, scale: 1.0, ox: -1.5, oz: 1 },
    { lot: 'stage', file: 'content/scenes/pieces/large_castle_door.glb', kind: 'piece', y: 0, scale: 0.5, ox: 0, oz: -2.5 },
    { lot: 'ring', file: 'content/scenes/pieces/modular_chainlink_fence.glb', kind: 'piece', y: 0, scale: 0.6, ox: 0, oz: -3.2 },
    { lot: 'town-square', file: 'content/props/brass_vase_01.glb', kind: 'furniture', y: 0, scale: 1.0, ox: 2.5, oz: 2.5 },
    { lot: 'town-square', file: 'content/props/ceramic_vase_01.glb', kind: 'furniture', y: 0, scale: 1.0, ox: -2.5, oz: 2.5 },
    /* Studio / stage toy props already on disk — visible USE targets. */
    { lot: 'stage', file: 'examples/toys/MagicWand_phone.glb', kind: 'toy', toyId: 'MagicWand', y: 0.6, scale: 0.04, ox: 1.4, oz: 0.6 },
    { lot: 'stage', file: 'examples/toys/FloorDildo_phone.glb', kind: 'toy', toyId: 'FloorDildo', y: 0.2, scale: 0.04, ox: -1.4, oz: 0.6 },
    { lot: 'house-1', file: 'examples/props/AnalHook_phone.glb', kind: 'toy', toyId: 'AnalHook', y: 0.4, scale: 0.04, ox: 1.0, oz: -1.0 },
    { lot: 'house-1', file: 'examples/toys/BenWa_phone.glb', kind: 'toy', toyId: 'BenWa', y: 0.3, scale: 0.04, ox: -0.8, oz: -1.0 }
  ];
  var TOWN_HDRI = 'content/environments/autumn_park_1k.hdr';
  var dressedRoots = [];
  var viewerCam = null;
  var viewerDispose = null;

  function lotCoords(lotId) {
    var lot = lotById(lotId);
    return lot ? { x: lot.x, z: lot.z } : { x: 0, z: 0 };
  }

  function dressLots(THREE, parent) {
    if (!THREE || !parent || !THREE.GLTFLoader) return { ok: false, reason: 'no-loader' };
    var loader = new THREE.GLTFLoader();
    var planned = LOT_DRESSING.length, loaded = 0, failed = 0;
    LOT_DRESSING.forEach(function (entry) {
      var lc = lotCoords(entry.lot);
      loader.load(entry.file, function (gltf) {
        var root = gltf.scene || (gltf.scenes && gltf.scenes[0]);
        if (!root) { failed += 1; return; }
        try {
          if (window.ModelPrep && window.ModelPrep.fixMaterials) window.ModelPrep.fixMaterials(root);
        } catch (eFix) {}
        try {
          var box = new THREE.Box3().setFromObject(root);
          var size = new THREE.Vector3(); box.getSize(size);
          var tall = Math.max(size.y, 0.001);
          var sc = entry.scale != null ? entry.scale : 1;
          if (entry.kind === 'toy') {
            /* Phone toys are often authored large; keep them hand-scale. */
            sc = (size.y > 2 ? (0.35 / tall) : sc);
          } else if (tall > 4) {
            sc = Math.min(sc, 2.2 / tall);
          }
          root.scale.setScalar(sc);
          box.setFromObject(root);
          root.position.set(lc.x + (entry.ox || 0), (entry.y || 0) - box.min.y, lc.z + (entry.oz || 0));
        } catch (ePlace) {
          root.position.set(lc.x + (entry.ox || 0), entry.y || 0, lc.z + (entry.oz || 0));
        }
        root.userData.v6Dressing = entry;
        parent.add(root);
        dressedRoots.push(root);
        loaded += 1;
      }, undefined, function () { failed += 1; });
    });
    return { ok: true, planned: planned, loaded: loaded, failed: failed };
  }

  function ensureViewerCam() {
    if (viewerCam) return viewerCam;
    var VC = root.ViewerCamera;
    if (!VC || typeof VC.create !== 'function') return null;
    viewerCam = VC.create({ pivotY: 1.0, distance: 3.6 });
    return viewerCam;
  }

  function disposeViewerCam() {
    if (viewerDispose) { try { viewerDispose(); } catch (e) {} viewerDispose = null; }
    viewerCam = null;
  }

  function viewerSubjectPos() {
    if (labCtx && labCtx.model && labCtx.model.position) {
      return { x: labCtx.model.position.x, y: 0, z: labCtx.model.position.z };
    }
    return { x: world.player.x, y: 0, z: world.player.z };
  }

  function applyTownHdri(ctx) {
    if (!ctx || !ctx.renderer || !root.ModelPrep || !root.ModelPrep.envHDRI) return;
    try {
      root.ModelPrep.envHDRI(ctx.renderer, TOWN_HDRI).then(function (tex) {
        if (!tex || !labCtx || labCtx !== ctx) return;
        try {
          ctx.scene.environment = tex;
          ctx.scene.userData.v6EnvTex = tex;
        } catch (e) {}
      });
    } catch (e2) {}
  }

  function buildTown(THREE) {

    var group = new THREE.Group();
    var gsz = TOWN.groundSize || 560;
    var ground = new THREE.Mesh(new THREE.PlaneGeometry(gsz, gsz), mat(THREE, 0x7fb069));
    ground.rotation.x = -Math.PI / 2; group.add(ground);
    /* District roads — downtown cross + spur toward residential / recreation. */
    group.add(box(THREE, 6, 0.1, 220, 0x555555, 0, 0.05, 0));
    group.add(box(THREE, 280, 0.1, 6, 0x555555, -40, 0.05, 0));
    group.add(box(THREE, 6, 0.1, 160, 0x555555, -160, 0.05, 0));
    group.add(box(THREE, 160, 0.1, 6, 0x555555, 80, 0.05, 40));
    WORLD_LOTS.forEach(function (lot) {
      var pad = box(THREE, 8, 0.2, 8, 0xd8cfa8, lot.x, 0.1, lot.z); group.add(pad);
      if (lot.id === 'town-square') {
        var fountain = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 0.8, 16), mat(THREE, 0xb8c8d8));
        fountain.position.set(lot.x, 0.5, lot.z); group.add(fountain);
      } else if (lot.kind === 'house') {
        group.add(box(THREE, 3, 2.4, 3, 0xe8e0d0, lot.x, 1.3, lot.z));
        var roof = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(THREE, 0x8a4a3a));
        roof.position.set(lot.x, 3.2, lot.z); roof.rotation.y = Math.PI / 4; group.add(roof);
        group.add(box(THREE, 1.6, 0.3, 0.9, 0x4a6a8a, lot.x - 0.6, 0.35, lot.z + 1.9));
        group.add(box(THREE, 0.9, 0.7, 0.9, 0x8a6a4a, lot.x + 0.8, 0.45, lot.z + 1.9));
      } else if (lot.id === 'cafe') {
        group.add(box(THREE, 3, 2.4, 3, 0xf2d8a0, lot.x, 1.3, lot.z));
        var roof2 = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(THREE, 0x8a4a3a));
        roof2.position.set(lot.x, 3.2, lot.z); roof2.rotation.y = Math.PI / 4; group.add(roof2);
        group.add(box(THREE, 3.4, 0.15, 1.2, 0xd84a4a, lot.x, 2.1, lot.z + 1.8));
        group.add(box(THREE, 2.2, 0.9, 0.6, 0x6a4a2a, lot.x, 0.55, lot.z + 1.9));
        group.add(box(THREE, 0.8, 0.7, 0.8, 0xd8d0c0, lot.x - 1.2, 0.45, lot.z + 1.2));
        group.add(box(THREE, 0.8, 0.7, 0.8, 0xd8d0c0, lot.x + 1.2, 0.45, lot.z + 1.2));
      } else if (lot.id === 'park') {
        for (var t = 0; t < 5; t++) {
          var tx = lot.x - 1.5 + (t % 3) * 1.5, tz = lot.z - 1 + Math.floor(t / 3) * 2;
          var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.2, 1.2, 8), mat(THREE, 0x6a4a2a));
          trunk.position.set(tx, 0.7, tz); group.add(trunk);
          var leaves = new THREE.Mesh(new THREE.SphereGeometry(0.9, 10, 8), mat(THREE, 0x2e7d32));
          leaves.position.set(tx, 1.8, tz); group.add(leaves);
        }
      } else if (lot.id === 'beach') {
        group.add(box(THREE, 5, 0.15, 5, 0xe8d8a0, lot.x, 0.12, lot.z));
        var water = new THREE.Mesh(new THREE.PlaneGeometry(5, 2), mat(THREE, 0x4aa8d8));
        water.rotation.x = -Math.PI / 2; water.position.set(lot.x + 4, 0.2, lot.z); group.add(water);
      } else if (lot.id === 'ring') {
        group.add(box(THREE, 4, 0.3, 4, 0xc8c8c8, lot.x, 0.25, lot.z));
        [[-1.8, -1.8], [1.8, -1.8], [-1.8, 1.8], [1.8, 1.8]].forEach(function (p) {
          group.add(box(THREE, 0.15, 1.2, 0.15, 0x333333, lot.x + p[0], 0.8, lot.z + p[1]));
        });
        group.add(box(THREE, 3.8, 0.08, 0.08, 0xd84a4a, lot.x, 1.1, lot.z - 1.8));
        group.add(box(THREE, 3.8, 0.08, 0.08, 0xd84a4a, lot.x, 1.1, lot.z + 1.8));
      } else if (lot.id === 'stage') {
        group.add(box(THREE, 5, 0.6, 3, 0x3a3a4a, lot.x, 0.4, lot.z));
        group.add(box(THREE, 1, 1.5, 1, 0x222233, lot.x - 2, 1.2, lot.z));
        group.add(box(THREE, 1, 1.5, 1, 0x222233, lot.x + 2, 1.2, lot.z));
      }
    });
    npcFigures = world.npcs.map(function (npc, i) {
      var fig = figure(THREE, [0xc0392b, 0x2980b9, 0x8e44ad, 0xd35400, 0x16a085][i % 5], npc.x, npc.z);
      group.add(fig); return fig;
    });
    playerFigure = figure(THREE, 0xf2c14e, world.player.x, world.player.z);
    group.add(playerFigure);
    return group;
  }
  function applyCameraMode(ctx) {
    if (!ctx || !ctx.camera) return;
    var mode = world.cameraMode;
    if (mode === appliedMode) return;
    appliedMode = mode;
    if (mode !== 'viewInspect') {
      disposeViewerCam();
    }
    if (mode === 'invisibleGod' || mode === 'lifeSim') {
      if (ctx.controls) ctx.controls.enabled = true;
      ctx.camera.position.set(0, mode === 'lifeSim' ? TOWN.cameraLifeY : TOWN.cameraGodY, mode === 'lifeSim' ? 40 : TOWN.cameraGodZ);
      if (ctx.controls && ctx.controls.target) ctx.controls.target.set(0, 0, 0);
    } else if (mode === 'firstPerson') {
      if (ctx.controls) ctx.controls.enabled = false;
      ctx.camera.position.set(world.player.x, 1.6, world.player.z);
    } else if (mode === 'viewInspect') {
      if (ctx.controls) ctx.controls.enabled = false;
      var vc = ensureViewerCam();
      if (vc) {
        vc.setSubject(viewerSubjectPos());
        vc.applyPreset('full');
        vc.applyToThree(ctx.camera, ctx.controls);
        if (!viewerDispose && ctx.renderer && ctx.renderer.domElement) {
          viewerDispose = vc.bindInput(ctx.renderer.domElement, { preventDefault: true });
        }
      }
    }
  }
  (function register() {
    var PL = root.PhysicsLab;
    if (!PL) { PL = { labs: {}, titles: {}, order: [] }; root.PhysicsLab = PL; }
    if (!PL.labs) PL.labs = {};
    PL.labs.menusv6 = {
      title: 'Live World v6',
      hint: 'Live world under a left glass rail. Invisible God by default. Featured characters live with real clips every 15 to 30 seconds. Choose a body, start as them, or create your own.',
      enter: function (ctx) {
        labCtx = ctx;
        /* RE-ENTRY FIX: restore the saved position for this same
         * world before the town and the player model are built,
         * so both stand where the player left them, not at spawn. */
        restorePlayerPosition();
        try {
          if (ctx && ctx.scene) {
            var hemi = new ctx.THREE.HemisphereLight(0xbfd4ff, 0x8a9a6a, 1.0);
            ctx.scene.add(hemi); ctx.scene.userData.v6Hemi = hemi;
            var sun = new ctx.THREE.DirectionalLight(0xffffff, 1.2);
            sun.position.set(5, 10, 4); ctx.scene.add(sun); ctx.scene.userData.v6Sun = sun;
            if (ctx.THREE && ctx.THREE.Color) { try { ctx.scene.background = new ctx.THREE.Color(0xbfd4ff); } catch (e) {} }
          }
          if (ctx && ctx.scene && ctx.THREE) {
            worldGroup = buildTown(ctx.THREE);
            ctx.scene.add(worldGroup);
            try { dressLots(ctx.THREE, worldGroup); } catch (eDress) {}
            try { applyTownHdri(ctx); } catch (eHdri) {}
          }
          setRenderState('ready');
        } catch (e) {
          setRenderState('webgl-unavailable', String(e && e.message ? e.message : e));
        }
        if (ctx && ctx.model) {
          ctx.model.visible = true;
          /* CHAIN: the loaded character IS the player. The gold capsule
           * was a stand-in; when a real model is present it stands where
           * the player stands, and the D-pad moves it (see update). */
          try { ctx.model.position.x = world.player.x; ctx.model.position.z = world.player.z; } catch (e) {}
          if (ctx.modelEntry && ctx.modelEntry.name) world.selectedCharacter = ctx.modelEntry.name;
        }
        appliedMode = null; applyCameraMode(ctx);
        /* Living lobby: start the featured real-GLB life cycle under
         * Invisible God so the first screen shows characters + world. */
        try { startLifeCycle(); } catch (e) {}
        try { advanceAllSchedules(); } catch (e2) {}
        if (!root.__v6GodPointer && doc) {
          root.__v6GodPointer = true;
          doc.addEventListener('pointermove', function (ev) {
            var lab = root.PhysicsLab && root.PhysicsLab.labs && root.PhysicsLab.labs.menusv6;
            if (lab && typeof lab.onPointerMove === 'function' && labCtx) lab.onPointerMove(ev);
          });
          doc.addEventListener('pointerup', function (ev) {
            var lab = root.PhysicsLab && root.PhysicsLab.labs && root.PhysicsLab.labs.menusv6;
            if (lab && typeof lab.onPointerUp === 'function' && labCtx) lab.onPointerUp(ev);
          });
        }
        if (ctx && ctx.setHint) ctx.setHint('Invisible God over the live town. Schedules run on an accelerated clock. Open People in this world to browse who is living here — focus flies the camera; Switch embodies. Drag to pick up, release to drop.');
      },
      exit: function (ctx) {
        savePlayerPosition();
        /* LIVE-FIX 2026-11-05: hide the dialogue strip and the
         * Act/Gift panel when leaving the world. */
        try { var d = doc.getElementById('v6Dialogue'); if (d) d.style.display = 'none'; var p = doc.getElementById('v6ActGift'); if (p) p.style.display = 'none'; } catch (eDlg) {}
        try { stopLifeCycle(); } catch (e) {}
        try { disposeViewerCam(); } catch (eV) {}
        dressedRoots = [];
        if (ctx && ctx.scene && worldGroup) ctx.scene.remove(worldGroup);
        if (ctx && ctx.scene && ctx.scene.userData.v6Hemi) ctx.scene.remove(ctx.scene.userData.v6Hemi);
        if (ctx && ctx.scene && ctx.scene.userData.v6Sun) ctx.scene.remove(ctx.scene.userData.v6Sun);
        worldGroup = null; npcFigures = []; playerFigure = null; labCtx = null;
        if (ctx && ctx.controls) ctx.controls.enabled = true;
      },
      update: function (dt) {
        world.tick(dt);
        if (featuredMixer) { try { featuredMixer.update(dt); } catch (e) {} }
        try {
          if (featuredRoot && featuredRoot.userData.v6Jiggle) {
            var jig = featuredRoot.userData.v6Jiggle;
            var lifeF = world.lifeCycle.currentName ? ensureLife(world.lifeCycle.currentName) : null;
            if (lifeF && lifeF.body && lifeF.body.jiggle && lifeF.body.jiggle.energy > 0.05) {
              try { jig.impulse(); } catch (eImp) {}
              lifeF.body.jiggle.energy *= 0.92;
            }
            jig.step(dt);
          }
        } catch (eJStep) {}
        try {
          var BLTick = root.PhysicsLabBodyLoop;
          if (BLTick && BLTick.tickActiveItem) {
            Object.keys(world.lives || {}).forEach(function (nm) {
              var L = world.lives[nm];
              if (L && L.activeItem) {
                BLTick.tickActiveItem(L, dt);
                try {
                  var DL = root.PhysicsLabDriveLoop;
                  if (DL) DL.bodyInfluencesMind(L, dt);
                } catch (eD) {}
              }
            });
          }
        } catch (eItemTick) {}
        try { advanceLifeCycle(false); } catch (e) {}
        /* LIVE-FIX 2026-11-05 (P1-6/P1-7): the HUD only refreshed on
         * button taps and key presses, so the clock and the "Loading
         * world…" line sat stale for minutes while the world ran.
         * Refresh it from the frame loop, throttled to ~2/s. */
        if (world.frameCount % 30 === 0 && api._refreshHud) { try { api._refreshHud(); } catch (eHud) {} }
        if (world.camera.flying && world.flyPlan && labCtx && labCtx.camera) {
          world.flyElapsedMs += dt * 1000;
          var dur = world.flyPlan.camera.durationMs || 900;
          var t = dur ? Math.min(world.flyElapsedMs / dur, 1) : 1;
          var pos = flyStep(world.flyPlan, t);
          labCtx.camera.position.set(pos.x, pos.y, pos.z);
          if (labCtx.controls) labCtx.controls.enabled = false;
          if (t >= 1) {
            world.camera.flying = false; world.flyPlan = null;
            if (labCtx.controls) labCtx.controls.enabled = (world.cameraMode !== 'firstPerson' && world.cameraMode !== 'viewInspect');
          }
        } else {
          applyCameraMode(labCtx);
        }
        npcFigures.forEach(function (fig, i) {
          var npc = world.npcs[i]; if (!npc) return;
          var lifeN = ensureLife(npc.name);
          var yLift = lifeN.held ? (lifeN.y || 2.4) : (lifeN.stumbleLeft > 0 ? 0.12 * Math.sin(lifeN.stumbleLeft * 12) : 0);
          fig.position.set(npc.x, yLift, npc.z);
          /* t44/t46: no mesh.scale bust punch — breath/poke go through Verlet jiggle on skinned roots */
          if (!fig.userData.baseScale) fig.userData.baseScale = fig.scale.clone ? fig.scale.clone() : { x: 1, y: 1, z: 1 };
          fig.scale.set(1, 1, 1);
          if (fig.userData.armL) fig.userData.armL.rotation.x = Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.armR) fig.userData.armR.rotation.x = -Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.legL) fig.userData.legL.rotation.x = npc.state === 'walk' ? Math.sin(npc.armSwing) * 0.4 : 0;
          if (fig.userData.legR) fig.userData.legR.rotation.x = npc.state === 'walk' ? -Math.sin(npc.armSwing) * 0.4 : 0;
          if (fig.userData.head) fig.userData.head.rotation.y = npc.headYaw;
        });
        if (playerFigure) {
          playerFigure.position.set(world.player.x, 0, world.player.z);
          /* no whole-figure scale punch */
          if (playerFigure.userData.baseScale) {
            playerFigure.scale.set(playerFigure.userData.baseScale.x || 1, playerFigure.userData.baseScale.y || 1, playerFigure.userData.baseScale.z || 1);
          }
          /* Invisible God = no body. Otherwise a real loaded model
           * replaces the gold capsule visually. */
          var god = (world.cameraMode === 'invisibleGod' || world.cameraMode === 'lifeSim');
          playerFigure.visible = !god && !(labCtx && labCtx.model);
        }
        if (labCtx && labCtx.model) {
          labCtx.model.position.x = world.player.x;
          labCtx.model.position.z = world.player.z;
          /* pokePulse kicks Verlet jiggle instead of scaling the mesh */
          if (labCtx.model.userData.v6Jiggle && world.player.pokePulse > 0.05) {
            try { labCtx.model.userData.v6Jiggle.impulse(); } catch (eJ) {}
            world.player.pokePulse *= 0.5;
          }
        }
        if (world.cameraMode === 'firstPerson' && labCtx && labCtx.camera && !world.camera.flying) {
          labCtx.camera.position.set(world.player.x, 1.6, world.player.z);
          try { labCtx.camera.lookAt(world.player.x, 1.6, world.player.z - 1); } catch (e) {}
        }
        if (world.cameraMode === 'viewInspect' && labCtx && labCtx.camera && !world.camera.flying) {
          var vcU = ensureViewerCam();
          if (vcU) {
            vcU.setSubject(viewerSubjectPos());
            vcU.step(dt);
            vcU.applyToThree(labCtx.camera, labCtx.controls);
          }
        }
        /* CHAIN: walking up to a neighbour says so, once per neighbour,
         * so the world is not silent about who is near. Tap still pokes. */
        if (labCtx && labCtx.setHint) {
          var near = null, nd = 3;
          for (var ni = 0; ni < world.npcs.length; ni++) {
            var ddx = world.npcs[ni].x - world.player.x, ddz = world.npcs[ni].z - world.player.z;
            var dd = Math.sqrt(ddx * ddx + ddz * ddz);
            if (dd < nd) { nd = dd; near = world.npcs[ni].name; }
          }
          if (near && near !== world._lastNear) {
            world._lastNear = near;
            labCtx.setHint('Near ' + near + ' — tap them in the world to poke, then use Switch to ' + near + ' in the switch bar.');
          } else if (!near) { world._lastNear = null; }
        }
        /* breath scale removed — life body breath drives jiggle energy / bone secondary */
      },
      onPointerDown: function (e, ndc, raycaster) {
        /* Touch grammar (god + first-person share one path):
         * tap = touch/poke, drag = grab (Invisible God), flick = throw
         * or pull-to-hand, hold (~450ms without move) = freeze/pose.
         * Character choose stays a glass WINDOW (People in this world),
         * never a hold-to-open radial. */
        if (!raycaster || (!npcFigures.length && !playerFigure && !(labCtx && labCtx.model))) return false;
        var targets = npcFigures.slice();
        if (playerFigure && !(labCtx && labCtx.model)) targets.push(playerFigure);
        if (labCtx && labCtx.model) targets.push(labCtx.model);
        var hits = [];
        try { hits = raycaster.intersectObjects(targets, true); } catch (err) { return false; }
        if (!hits.length) {
          /* Click outside closes the people choose-window. */
          if (peopleWindowOpen) { closePeopleWindow(); if (api._renderPeopleWindow) api._renderPeopleWindow(); }
          return false;
        }
        var obj = hits[0].object, name = null, hitModel = false;
        while (obj) {
          var pi = npcFigures.indexOf(obj);
          if (pi >= 0) { name = world.npcs[pi] ? world.npcs[pi].name : null; break; }
          if (obj === playerFigure) { name = 'player'; break; }
          if (labCtx && labCtx.model && obj === labCtx.model) { hitModel = true; name = 'player'; break; }
          obj = obj.parent;
        }
        if (!name) return false;
        if (name !== 'player') { world.tappedNeighbour = name; world._lastNear = name; world.selectedCharacter = name; }
        GOD_HAND.pointerDownAt = Date.now();
        GOD_HAND.pointerDownName = name;
        GOD_HAND.dragStart = { x: (e && e.clientX) || 0, y: (e && e.clientY) || 0 };
        GOD_HAND.lastPointer = { x: (e && e.clientX) || 0, y: (e && e.clientY) || 0 };
        GOD_HAND._moved = false;
        GOD_HAND._didGrab = false;
        GOD_HAND._lastMove = { x: (e && e.clientX) || 0, y: (e && e.clientY) || 0 };
        GOD_HAND.lastDelta = { x: 0, y: 0 };
        var res = pokeFigure(name);
        if (hitModel && world.selectedCharacter && world.selectedCharacter !== 'player') {
          var npcRes = pokeFigure(world.selectedCharacter);
          if (npcRes.ok) res = npcRes;
          if (labCtx && labCtx.setHint) labCtx.setHint('Poked ' + world.selectedCharacter + ' — ' + res.pokeCount + ' poke' + (res.pokeCount === 1 ? '' : 's') + ' · Affection ' + res.affection + ' · Trust ' + res.trust + '.');
          if (world.activeWindow && api.openWindow) { try { api.openWindow(world.activeWindow); } catch (e) {} }
          return true;
        }
        if (labCtx && labCtx.setHint && res.ok) {
          var hint = 'Poked ' + name + ' — ' + res.pokeCount + ' poke' + (res.pokeCount === 1 ? '' : 's') + '.';
          if (res.affection !== undefined) hint = 'Poked ' + name + ' — ' + res.pokeCount + ' poke' + (res.pokeCount === 1 ? '' : 's') + ' · Affection ' + res.affection + ' · Trust ' + res.trust + '.';
          if (name !== 'player') hint += ' Switch bar: Switch to ' + name + '. Or open People in this world.';
          labCtx.setHint(hint);
        }
        if (world.activeWindow && api.openWindow) { try { api.openWindow(world.activeWindow); } catch (e) {} }
        return true;
      },
      onPointerMove: function (e) {
        if (!GOD_HAND.pointerDownName || GOD_HAND.pointerDownName === 'player') return false;
        var x = (e && e.clientX) || 0, y = (e && e.clientY) || 0;
        var dx = x - (GOD_HAND.dragStart ? GOD_HAND.dragStart.x : x);
        var dy = y - (GOD_HAND.dragStart ? GOD_HAND.dragStart.y : y);
        GOD_HAND.lastPointer = { x: x, y: y };
        if (Math.abs(dx) + Math.abs(dy) > 18) GOD_HAND._moved = true;
        var god = (world.cameraMode === 'invisibleGod' || world.cameraMode === 'lifeSim');
        if (god && GOD_HAND._moved && !GOD_HAND._didGrab) {
          pickUpPerson(GOD_HAND.pointerDownName);
          GOD_HAND._didGrab = true;
          GOD_HAND.grabOrigin = { x: (GOD_HAND.dragStart && GOD_HAND.dragStart.x) || x, y: (GOD_HAND.dragStart && GOD_HAND.dragStart.y) || y };
          GOD_HAND.lastDelta = { x: 0, y: 0 };
          if (labCtx && labCtx.setHint) labCtx.setHint('Grabbed ' + GOD_HAND.pointerDownName + ' — release to drop, flick to throw.');
          return true;
        }
        if (GOD_HAND.heldName && GOD_HAND._didGrab) {
          /* Drag moves the held person across the ground plane roughly. */
          var npc = findNpcByName(GOD_HAND.heldName);
          var prev = GOD_HAND._lastMove || { x: x, y: y };
          GOD_HAND.lastDelta = { x: x - prev.x, y: y - prev.y };
          GOD_HAND._lastMove = { x: x, y: y };
          if (npc) {
            npc.x = clamp(npc.x + (x - prev.x) * 0.02, -21, 21);
            npc.z = clamp(npc.z + (y - prev.y) * 0.02, -21, 21);
          }
          return true;
        }
        return !!GOD_HAND._didGrab;
      },
      onPointerUp: function (e) {
        var name = GOD_HAND.pointerDownName;
        var held = GOD_HAND.heldName;
        var moved = GOD_HAND._moved;
        var downAt = GOD_HAND.pointerDownAt || 0;
        var last = GOD_HAND.lastPointer || { x: 0, y: 0 };
        var start = GOD_HAND.dragStart || last;
        var delta = GOD_HAND.lastDelta || { x: 0, y: 0 };
        var flickX = delta.x, flickY = delta.y;
        var heldMs = Date.now() - downAt;
        GOD_HAND.pointerDownName = null; GOD_HAND.pointerDownAt = 0;
        if (held && GOD_HAND._didGrab) {
          var speed = Math.sqrt(flickX * flickX + flickY * flickY);
          if (speed > 14) {
            throwHeldPerson(flickX / 8, flickY / 8);
            if (labCtx && labCtx.setHint) labCtx.setHint('Threw ' + held + '.');
          } else {
            dropPerson();
            if (labCtx && labCtx.setHint) labCtx.setHint('Dropped ' + held + ' — they resume their schedule.');
          }
          GOD_HAND._didGrab = false; GOD_HAND._moved = false;
          return true;
        }
        /* Hold without moving ≈ freeze/pose (Garry's Mod physics-gun pattern). */
        if (name && name !== 'player' && !moved && heldMs >= 450) {
          freezePose(name);
          if (labCtx && labCtx.setHint) labCtx.setHint('Froze ' + name + ' in pose. Unfreeze from god hand or pick them up.');
          GOD_HAND._moved = false;
          return true;
        }
        GOD_HAND._didGrab = false; GOD_HAND._moved = false;
        return false;
      },
      buildControls: function (container, ctx) {
        if (!doc || !container) return;
        api.mount(container);
      },
      _state: function () {
        return { frameCount: world.frameCount, lastFrameAt: world.lastFrameAt,
          cameraMode: world.cameraMode, selectedCharacter: world.selectedCharacter,
          activeWindow: world.activeWindow || null, renderState: world.renderState.state,
          player: { x: world.player.x, z: world.player.z },
          relationships: world.relationships,
          npcs: world.npcs.map(function (n) { return { name: n.name, x: n.x, z: n.z, lot: n.lot, state: n.state }; }) };
      }
    };
    if (PL.titles) PL.titles.menusv6 = 'Live World v6';
  })();

  /* Arrow-key movement (HEADED FIX): the header promised keys
   * but no key handler existed anywhere, so arrow keys did
   * nothing. Keys move the player whenever the world is entered
   * (labCtx set), regardless of which window is open, and key
   * repeat gives hold-to-move. Typing in a text field is left
   * alone, and the HUD refreshes on every move. */
  if (doc && typeof doc.addEventListener === 'function' && !root.__v6KeyHandler) {
    root.__v6KeyHandler = true;
    doc.addEventListener('keydown', function (e) {
      if (!labCtx) return;
      var tag = doc.activeElement && doc.activeElement.tagName;
      if (/INPUT|TEXTAREA|SELECT/.test(tag || '')) return;
      if (e.key === 'Escape') {
        if (peopleWindowOpen) {
          closePeopleWindow();
          if (api._renderPeopleWindow) api._renderPeopleWindow();
          try { e.preventDefault(); } catch (err) {}
          return;
        }
        var dig = doc.getElementById('v6Digest');
        if (dig && dig.classList && dig.classList.contains('is-open')) {
          dig.classList.remove('is-open');
          try { e.preventDefault(); } catch (err) {}
          return;
        }
      }
      /* P = People choose-window (tap once to open/close — never hold). */
      if (e.key === 'p' || e.key === 'P') {
        if (e.repeat) return;
        togglePeopleWindow();
        if (api._renderPeopleWindow) api._renderPeopleWindow();
        if (api._refreshHud) { try { api._refreshHud(); } catch (err) {} }
        try { e.preventDefault(); } catch (err) {}
        return;
      }
      var dx = 0, dz = 0;
      if (e.key === 'ArrowUp') dz = -1;
      else if (e.key === 'ArrowDown') dz = 1;
      else if (e.key === 'ArrowLeft') dx = -1;
      else if (e.key === 'ArrowRight') dx = 1;
      else return;
      try { e.preventDefault(); } catch (err) {}
      movePlayer(dx, dz);
      if (api._refreshHud) { try { api._refreshHud(); } catch (err) {} }
    });
  }

  root.PhysicsLabMenusV6 = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
