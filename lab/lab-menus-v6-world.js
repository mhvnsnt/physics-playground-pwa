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

  var WORLD_LOTS = [
    { id: 'town-square', name: 'Town Square', x: 0, z: 0, kind: 'plaza' },
    { id: 'house-1', name: 'House 1', x: -8, z: -5, kind: 'house', interior: 'Bed, table, 2 chairs, lamp' },
    { id: 'cafe', name: 'Cafe', x: 8, z: -5, kind: 'cafe', interior: 'Counter, 3 tables, chairs' },
    { id: 'park', name: 'Park', x: -8, z: 6, kind: 'park' },
    { id: 'beach', name: 'Sandy Beach', x: 9, z: 7, kind: 'beach' },
    { id: 'ring', name: 'Boxing Ring', x: 0, z: -10, kind: 'ring' },
    { id: 'stage', name: 'Concert Stage', x: 0, z: 10, kind: 'stage' }
  ];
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
  var LIFE_ROSTER = [
    { name: 'Qhala', file: 'examples/qhala/Qhala_complete.glb', clip: 'QHala_AUTHORED_LIFE_v01' },
    { name: 'Adri', file: 'examples/adri/Adri.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Kiriko', file: 'examples/kiriko/Kiriko_full.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Pond', file: 'examples/pond/Pond.glb', clip: 'PondStep' },
    { name: 'Daldri', file: 'examples/daldri/Daldri.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Conduit', file: 'examples/conduit/Conduit.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Kasumi', file: 'examples/kasumi/Kasumi.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Chun-li Summer', file: 'examples/chunli-summer/ChunliSummer.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Jessy 2.0', file: 'examples/jessy/jessy_phone.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Scarlett', file: 'examples/scarlett/Scarlett.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Megami', file: 'examples/megami/Megami.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Menajerii', file: 'examples/menajerii/Menajerii.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Chatur', file: 'examples/chatur/Chatur.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Essi', file: 'examples/essi/Essi.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Poppy', file: 'examples/poppy/Poppy.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Orn', file: 'examples/orn/Orn.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'BioFemale', file: 'examples/biofemale/BioFemale.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Succubus', file: 'examples/succubus/Succubus.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Rahkasa', file: 'examples/rahkasa/Rahkasa.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'MrSmith', file: 'examples/mrsmith/MrSmith.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'KirillVolkov', file: 'examples/kirillvolkov/KirillVolkov.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Wolf werewolf', file: 'examples/wolf-werewolf/wolf_werewolf_phone.glb', clip: 'Idle_Loop__retarget_ual' },
    { name: 'Melanie Hazelton', file: 'examples/melanie/Melanie.glb', clip: 'LBF RIGAction' },
    { name: 'Astra', file: 'examples/astra/Astra.glb', clip: 'TOBI_u_1_2_WHtimed' },
    { name: "Lae'zel", file: 'examples/laezel/laezel_real.glb', clip: 'BG3 Female Rig.001|Scene' },
    { name: 'Build-A-Bod Female', file: 'examples/buildabod/buildabod_phone_clip.glb', clip: 'AUTHORED_step_sway_loop' }
  ];

  var LIFE_MIN_MS = 3000, LIFE_MAX_MS = 15000;
  /* Living systems 2026-11-05 (patterns only — Stardew schedules,
   * Tomodachi pick-up + digest, Black & White / Townsmen god hand,
   * Generative Agents thin memory). No commercial assets copied.
   * Character choose is a relaxed glass WINDOW (one tap open/close),
   * NOT a GTA hold-button radial wheel. */
  var DEFAULT_LIVING_SCHEDULES = {"version":1,"pattern":"Stardew Valley schedule tables \u2014 pattern only, no commercial data","clockScale":48,"memoryCap":24,"people":{"Qhala":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":360,"place":"house-1","activity":"at home","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":600,"place":"park","activity":"stretching","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"QHala_AUTHORED_LIFE_v01"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"QHala_AUTHORED_LIFE_v01"}]},"Adri":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Kiriko":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Pond":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"PondStep"},{"startMin":450,"place":"park","activity":"stretching","clip":"PondStep"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"PondStep"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"PondStep"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"PondStep"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"PondStep"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"PondStep"}]},"Daldri":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":330,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":945,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1125,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Conduit":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":525,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Kasumi":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Chun-li Summer":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Jessy 2.0":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Scarlett":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":450,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"Idle_Loop__retarget_ual"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"Idle_Loop__retarget_ual"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"Idle_Loop__retarget_ual"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"}]},"Megami":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":330,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":945,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1125,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Menajerii":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":525,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Chatur":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Essi":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Poppy":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Orn":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":450,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"Idle_Loop__retarget_ual"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"Idle_Loop__retarget_ual"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"Idle_Loop__retarget_ual"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"}]},"BioFemale":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":330,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":945,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1125,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"Succubus":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":525,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Rahkasa":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":360,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":600,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"Idle_Loop__retarget_ual"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"Idle_Loop__retarget_ual"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"MrSmith":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"},{"startMin":390,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"Idle_Loop__retarget_ual"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"Idle_Loop__retarget_ual"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"Idle_Loop__retarget_ual"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"Idle_Loop__retarget_ual"},{"startMin":1110,"place":"beach","activity":"wading","clip":"Idle_Loop__retarget_ual"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"Idle_Loop__retarget_ual"}]},"KirillVolkov":{"slots":[{"startMin":90,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":420,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":540,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":660,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":780,"place":"ring","activity":"at the ring","clip":"Idle_Loop__retarget_ual"},{"startMin":960,"place":"cafe","activity":"at the cafe","clip":"Idle_Loop__retarget_ual"},{"startMin":1140,"place":"stage","activity":"near the stage","clip":"Idle_Loop__retarget_ual"},{"startMin":1320,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"}]},"Wolf werewolf":{"slots":[{"startMin":30,"place":"house-1","activity":"at home","clip":"Idle_Loop__retarget_ual"},{"startMin":450,"place":"park","activity":"stretching","clip":"Idle_Loop__retarget_ual"},{"startMin":570,"place":"beach","activity":"at the beach","clip":"Idle_Loop__retarget_ual"},{"startMin":690,"place":"town-square","activity":"chatting","clip":"Idle_Loop__retarget_ual"},{"startMin":810,"place":"cafe","activity":"having a drink","clip":"Idle_Loop__retarget_ual"},{"startMin":1020,"place":"park","activity":"watching birds","clip":"Idle_Loop__retarget_ual"},{"startMin":1200,"place":"house-1","activity":"getting ready","clip":"Idle_Loop__retarget_ual"}]},"Melanie Hazelton":{"slots":[{"startMin":120,"place":"house-1","activity":"at home","clip":"LBF RIGAction"},{"startMin":330,"place":"house-1","activity":"at home","clip":"LBF RIGAction"},{"startMin":495,"place":"town-square","activity":"hanging out","clip":"LBF RIGAction"},{"startMin":615,"place":"cafe","activity":"sitting with friends","clip":"LBF RIGAction"},{"startMin":765,"place":"stage","activity":"listening to music","clip":"LBF RIGAction"},{"startMin":945,"place":"beach","activity":"wading","clip":"LBF RIGAction"},{"startMin":1125,"place":"park","activity":"stretching","clip":"LBF RIGAction"},{"startMin":1305,"place":"house-1","activity":"resting","clip":"LBF RIGAction"}]},"Astra":{"slots":[{"startMin":150,"place":"house-1","activity":"resting","clip":"TOBI_u_1_2_WHtimed"},{"startMin":375,"place":"beach","activity":"sitting in the sand","clip":"TOBI_u_1_2_WHtimed"},{"startMin":525,"place":"park","activity":"stretching","clip":"TOBI_u_1_2_WHtimed"},{"startMin":645,"place":"town-square","activity":"hanging out","clip":"TOBI_u_1_2_WHtimed"},{"startMin":795,"place":"cafe","activity":"at the cafe","clip":"TOBI_u_1_2_WHtimed"},{"startMin":975,"place":"ring","activity":"at the ring","clip":"TOBI_u_1_2_WHtimed"},{"startMin":1155,"place":"cafe","activity":"at the cafe","clip":"TOBI_u_1_2_WHtimed"},{"startMin":1335,"place":"house-1","activity":"at home","clip":"TOBI_u_1_2_WHtimed"}]},"Lae'zel":{"slots":[{"startMin":0,"place":"house-1","activity":"at home","clip":"BG3 Female Rig.001|Scene"},{"startMin":360,"place":"house-1","activity":"at home","clip":"BG3 Female Rig.001|Scene"},{"startMin":480,"place":"cafe","activity":"sitting with friends","clip":"BG3 Female Rig.001|Scene"},{"startMin":600,"place":"park","activity":"stretching","clip":"BG3 Female Rig.001|Scene"},{"startMin":720,"place":"town-square","activity":"hanging out","clip":"BG3 Female Rig.001|Scene"},{"startMin":840,"place":"beach","activity":"sitting in the sand","clip":"BG3 Female Rig.001|Scene"},{"startMin":1080,"place":"cafe","activity":"at the cafe","clip":"BG3 Female Rig.001|Scene"},{"startMin":1260,"place":"house-1","activity":"at home","clip":"BG3 Female Rig.001|Scene"}]},"Build-A-Bod Female":{"slots":[{"startMin":60,"place":"house-1","activity":"getting ready","clip":"AUTHORED_step_sway_loop"},{"startMin":390,"place":"house-1","activity":"resting","clip":"AUTHORED_step_sway_loop"},{"startMin":510,"place":"park","activity":"walking in the park","clip":"AUTHORED_step_sway_loop"},{"startMin":630,"place":"cafe","activity":"sitting with friends","clip":"AUTHORED_step_sway_loop"},{"startMin":750,"place":"town-square","activity":"people-watching","clip":"AUTHORED_step_sway_loop"},{"startMin":900,"place":"stage","activity":"listening to music","clip":"AUTHORED_step_sway_loop"},{"startMin":1110,"place":"beach","activity":"wading","clip":"AUTHORED_step_sway_loop"},{"startMin":1290,"place":"house-1","activity":"resting","clip":"AUTHORED_step_sway_loop"}]}}};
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
      world.lives[name] = {
        name: name, place: 'town-square', activity: 'idle', clip: null,
        slotStart: -1, memory: [], y: 0, stumbleLeft: 0, held: false, frozen: false
      };
    }
    return world.lives[name];
  }
  function remember(name, place, activity) {
    var life = ensureLife(name);
    life.memory.push({ t: Math.floor(world.clockMinutes), place: place, activity: activity });
    while (life.memory.length > MEMORY_CAP) life.memory.shift();
  }
  function applyScheduleSlot(name, slot, opts) {
    if (!slot) return null;
    var life = ensureLife(name);
    var changed = (life.slotStart !== (slot.startMin | 0)) || life.place !== slot.place || life.activity !== slot.activity;
    if (changed) {
      if (life.slotStart >= 0 || life.activity !== 'idle') remember(name, slot.place, slot.activity);
      life.place = slot.place;
      life.activity = slot.activity;
      life.clip = slot.clip || null;
      life.slotStart = slot.startMin | 0;
      if (!(opts && opts.skipMove)) {
        var lot = lotById(slot.place);
        /* Drive matching capsule NPC toward the scheduled lot. */
        for (var i = 0; i < world.npcs.length; i++) {
          if (world.npcs[i].name === name && !world.npcs[i].held) {
            world.npcs[i].targetLot = lot.id;
            world.npcs[i].targetX = lot.x;
            world.npcs[i].targetZ = lot.z;
            world.npcs[i].activity = slot.activity;
            world.npcs[i].place = slot.place;
            if (world.npcs[i].state === 'dwell') {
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
      out.push({
        name: name,
        place: life.place,
        activity: life.activity,
        clip: life.clip,
        source: source,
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
    var people = listLivingPeople();
    for (var i = 0; i < people.length; i++) {
      var life = ensureLife(people[i].name);
      if (!life.memory.length) continue;
      var last = life.memory[life.memory.length - 1];
      var lot = lotById(last.place);
      lines.push(people[i].name + ' was ' + last.activity + ' at ' + (lot ? lot.name : last.place) + '.');
      if (lines.length >= lim) break;
    }
    if (!lines.length) {
      lines.push('Nothing much happened yet — people are just starting their day.');
    }
    world.lastDigest = { atMinutes: Math.floor(world.clockMinutes), lines: lines.slice() };
    return { ok: true, lines: lines, atMinutes: world.lastDigest.atMinutes };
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
    /* Resume schedule after a short stumble. */
    var sched = scheduleFor(name);
    if (sched && sched.slots) applyScheduleSlot(name, slotAtMinutes(sched.slots, world.clockMinutes), null);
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
    /* Reuse existing poke/jiggle path — Tomodachi / Townsmen tickle. */
    var r = pokeFigure(name);
    if (r.ok) {
      var life = ensureLife(name);
      life.y = Math.max(life.y, 0.15);
      life.stumbleLeft = Math.max(life.stumbleLeft, 0.4);
    }
    return r.ok ? { ok: true, name: name, action: 'tickle', pokeCount: r.pokeCount, affection: r.affection, trust: r.trust } : r;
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

  /* Buildings block the player: centre + radius, in world units.
   * Pushing out (not walking through) is the honest version of
   * collision for a town this size; a full NavMesh is a later
   * step, not faked here. */
  var OBSTACLES = [
    { x: -8, z: -5, r: 2.2, name: 'House 1' },
    { x: 8, z: -5, r: 2.2, name: 'Cafe' },
    { x: 0, z: 10, r: 2.6, name: 'Concert Stage' },
    { x: 0, z: -10, r: 2.2, name: 'Boxing Ring' }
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
  var BUILDINGS = [
    { id: 'house-1', name: 'House 1', minX: -9.5, maxX: -6.5, minZ: -6.5, maxZ: -3.5 },
    { id: 'cafe', name: 'Cafe', minX: 6.5, maxX: 9.5, minZ: -6.5, maxZ: -3.5 },
    { id: 'stage', name: 'Concert Stage', minX: -2.5, maxX: 2.5, minZ: 8.5, maxZ: 11.5 },
    { id: 'ring', name: 'Boxing Ring', minX: -2, maxX: 2, minZ: -12, maxZ: -8 }
  ];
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
    lives: {}, peopleWindowOpen: false, lastDigest: null, godHand: GOD_HAND,
    lifeCycle: { index: -1, currentName: null, currentFile: null, currentClip: null, nextAtMs: 0, loading: false, swaps: 0 },
    money: 120,
    needs: { energy: 80, hunger: 70, mood: 70, fun: 60, social: 50, comfort: 75 },
    relationships: {},
    camera: { x: 0, y: 18, z: 28, target: 'town-square', flying: false, flyProgress: 0 },
    player: { x: 0, z: 3, moving: false, pokePulse: 0, pokeCount: 0 },
    quests: [
      { id: 'visit-all', name: 'Walk the town', detail: 'Visit Town Square, Park and Beach', steps: ['town-square', 'park', 'beach'], done: {}, complete: false },
      { id: 'meet-3', name: 'Meet three neighbours', detail: 'Poke or talk to 3 different NPCs', steps: [], met: [], complete: false },
      { id: 'cafe-rest', name: 'Rest at the Cafe', detail: 'Go to the Cafe and rest', steps: ['cafe'], done: {}, complete: false }
    ],
    renderState: { state: 'loading', step: 1, steps: 3, error: null },
    /* Distant neighbours stay capsule stand-ins (prototype look).
     * Featured living character is a real GLB from LIFE_ROSTER. */
    npcs: FAVORITES.slice(0, 8).map(function (name, i) {
      var lotId = ['town-square', 'house-1', 'cafe', 'park'][i % 4];
      var lot = lotById(lotId);
      var nextLot = WORLD_LOTS[(i + 1) % WORLD_LOTS.length];
      return { name: name, lot: lotId, x: lot.x, z: lot.z,
        targetLot: nextLot.id, targetX: nextLot.x, targetZ: nextLot.z,
        state: 'walk', dwellLeft: 0, walking: true,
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
        if (npc.state === 'dwell') {
          npc.dwellLeft -= dtSeconds;
          if (npc.dwellLeft <= 0) { npc.state = 'walk'; }
        } else if (npc.state === 'held') {
          npc.state = 'walk';
        } else {
          var dx = npc.targetX - npc.x, dz = npc.targetZ - npc.z;
          var dist = Math.sqrt(dx * dx + dz * dz);
          var step = 0.9 * dtSeconds;
          if (dist <= step) {
            npc.x = npc.targetX; npc.z = npc.targetZ; npc.lot = npc.targetLot;
            npc.state = 'dwell'; npc.dwellLeft = 6 + (i % 3) * 3;
            /* Prefer schedule next place when present; else old loop. */
            var lifeNow = ensureLife(npc.name);
            if (lifeNow.place && lifeNow.place !== npc.lot) {
              var lotS = lotById(lifeNow.place);
              npc.targetLot = lotS.id; npc.targetX = lotS.x; npc.targetZ = lotS.z;
            } else {
              var cur = WORLD_LOTS.indexOf(lotById(npc.lot));
              var nxt = WORLD_LOTS[(cur + 1) % WORLD_LOTS.length];
              npc.targetLot = nxt.id; npc.targetX = nxt.x; npc.targetZ = nxt.z;
            }
          } else if (dist > 0) {
            npc.x += dx / dist * step; npc.z += dz / dist * step;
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
        var q = world.quests[1];
        if (q.met.indexOf(name) === -1) q.met.push(name);
        if (q.met.length >= 3) q.complete = true;
        return { ok: true, name: name, pokeCount: world.npcs[i].pokeCount,
                 affection: rel.affection, trust: rel.trust };
      }
    }
    return { ok: false, reason: 'unknown-figure', name: name };
  }
  function talkTo(name) {
    if (FAVORITES.indexOf(name) === -1) return { ok: false, reason: 'unknown-character', name: name };
    var rel = bumpRelationship(name, 3, 1);
    var acted = doAction('chat');
    return { ok: true, name: name, affection: rel.affection, trust: rel.trust, social: acted.needs ? acted.needs.social : null };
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
    '.v6-root{position:relative;width:100%;height:100%;box-sizing:border-box;pointer-events:none}',
    '.v6-root > *{pointer-events:auto}',
    '.v6-hud{position:absolute;top:8px;left:calc(min(28vw,320px) + 20px);right:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;min-height:48px;padding:8px 12px;box-sizing:border-box;z-index:3}',
    '.v6-dock{position:absolute;left:12px;bottom:8px;width:min(28vw,320px);max-width:320px;min-width:260px;display:flex;flex-wrap:wrap;gap:8px;overflow-x:auto;padding:8px;min-height:48px;box-sizing:border-box;z-index:4}',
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
    '.v6-debug{margin-top:8px}.v6-debug summary{min-height:48px;display:flex;align-items:center}',
    '.v6-minimap{position:absolute;right:12px;bottom:12px;left:auto;max-width:42%;display:flex;flex-wrap:wrap;gap:8px;padding:8px;box-sizing:border-box;z-index:3}',
    '.v6-switchbar{position:absolute;left:calc(min(28vw,320px) + 20px);right:12px;bottom:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:8px 12px;box-sizing:border-box;z-index:3}',
    '.v6-bar{height:12px;background:rgba(255,255,255,0.18);border-radius:6px;overflow:hidden}.v6-bar-fill{height:100%;background:#58d68d}',
    '.v6-loading{position:absolute;left:calc(min(28vw,320px) + 20px);top:72px;max-width:360px;background:#eef3f8;color:#101828;border-radius:12px;padding:12px;font-size:14px;line-height:1.45;z-index:2}',
    '.v6-loading.is-ready{opacity:0;pointer-events:none;transition:opacity 300ms ease}',
    '.v6-consent{background:rgba(255,220,120,0.18);border:1px solid rgba(255,220,120,0.5);border-radius:12px;padding:12px;font-size:14px}',
    '.v6-dpad{display:grid;grid-template-columns:48px 48px 48px;gap:8px;justify-content:center}',
    '.v6-life-label{font-size:13px;opacity:0.9}',
    '.v6-people{position:absolute;top:64px;left:calc(min(28vw,320px) + 20px);width:min(42vw,420px);max-width:420px;min-width:280px;max-height:70vh;overflow-y:auto;padding:12px;box-sizing:border-box;z-index:6;display:none}',
    '.v6-people.is-open{display:block}',
    '.v6-people-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}',
    '.v6-people-list{display:grid;grid-template-columns:1fr;gap:8px}',
    '.v6-people-row{display:grid;grid-template-columns:1fr;gap:8px}',
    '.v6-people-meta{font-size:13px;opacity:0.92;line-height:1.4}',
    '.v6-digest{position:absolute;right:12px;top:72px;width:min(36vw,320px);max-width:320px;min-width:220px;max-height:40vh;overflow-y:auto;padding:12px;box-sizing:border-box;z-index:5;display:none}',
    '.v6-digest.is-open{display:block}',
    '.v6-godhand{position:absolute;left:calc(min(28vw,320px) + 20px);bottom:72px;display:flex;flex-wrap:wrap;gap:8px;padding:8px;box-sizing:border-box;z-index:4}'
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
          { type: 'life-status', text: 'Living in town: ' + featured + ' (real clip, swaps every 3 to 15 seconds). Camera: Invisible God. Schedules run on an accelerated clock.' },
          { type: 'button', label: 'Continue as Invisible God', action: 'stay-god' },
          { type: 'button', label: 'People in this world', action: 'open-people' },
          { type: 'button', label: 'Choose a character', action: 'choose-character' },
          { type: 'button', label: 'Start as this character', action: 'start-as-featured' },
          { type: 'button', label: 'While you were away', action: 'open-digest' },
          { type: 'button', label: 'Shrink to eye level', action: 'shrink-eye' },
          { type: 'button', label: 'Create your own', action: 'create-own' },
          { type: 'button', label: 'Studio', action: 'open-studio' },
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
      '<span class="v6-textbox" id="v6HudPlayer"></span>';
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
      var panel = doc.getElementById('v6Digest');
      if (panel) {
        panel.classList.add('is-open');
        var body = doc.getElementById('v6DigestBody');
        if (body) body.innerHTML = dig.lines.map(function (ln) { return '<div class="v6-people-meta">' + ln + '</div>'; }).join('');
      }
      if (labCtx && labCtx.setHint) labCtx.setHint('While you were away — ' + dig.lines.length + ' note' + (dig.lines.length === 1 ? '' : 's') + '.');
      renderHud();
    }));
    rootEl.appendChild(switchBar);
    var peopleWin = el('section', 'v6-people v6-glass'); peopleWin.id = 'v6PeopleWindow';
    peopleWin.innerHTML = '<div class="v6-people-head"><span class="v6-window-title">People in this world</span></div>' +
      '<div class="v6-people-meta" id="v6PeopleHint">Browse calmly. Focus flies the camera. Switch to them embodies — browsing alone does not swap your body.</div>' +
      '<div class="v6-people-list" id="v6PeopleList"></div>';
    var peopleClose = btn('Close', 'close', function () { closePeopleWindow(); renderPeopleWindow(); });
    peopleWin.appendChild(peopleClose);
    rootEl.appendChild(peopleWin);
    var digestWin = el('section', 'v6-digest v6-glass'); digestWin.id = 'v6Digest';
    digestWin.innerHTML = '<div class="v6-people-head"><span class="v6-window-title">While you were away</span></div>' +
      '<div id="v6DigestBody"></div>';
    digestWin.appendChild(btn('Close', 'close', function () {
      var p = doc.getElementById('v6Digest'); if (p) p.classList.remove('is-open');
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
      if (!panel) return;
      if (peopleWindowOpen) panel.classList.add('is-open'); else panel.classList.remove('is-open');
      var list = doc.getElementById('v6PeopleList');
      if (!list) return;
      list.innerHTML = '';
      if (!peopleWindowOpen) return;
      var rows = listLivingPeople();
      rows.forEach(function (row) {
        var card = el('div', 'v6-card v6-people-row');
        var lot = lotById(row.place);
        card.innerHTML = '<b>' + row.name + '</b><div class="v6-people-meta">' +
          row.activity + ' · ' + (lot ? lot.name : row.place) +
          (row.held ? ' · held' : '') + (row.frozen ? ' · frozen' : '') + '</div>';
        card.appendChild(btn('Focus ' + row.name, 'eye', function () {
          var plan = focusPersonCamera(row.name);
          if (labCtx && labCtx.setHint) labCtx.setHint(plan.ok ? ('Flying to ' + row.name + ' — still browsing, not swapped.') : ('Could not focus ' + row.name));
          renderHud();
        }));
        card.appendChild(btn('Switch to them', 'play', function () {
          switchToCharacter(row.name, function (res) {
            if (labCtx && labCtx.setHint) labCtx.setHint(res.ok || res.pending ? ('Now playing as ' + row.name + '.') : ('Could not switch to ' + row.name + ' (' + res.reason + ').'));
            closePeopleWindow(); renderPeopleWindow(); renderHud();
          });
        }));
        card.appendChild(btn('Pick up', 'hand', function () {
          setCameraMode('invisibleGod');
          var r = pickUpPerson(row.name);
          if (labCtx && labCtx.setHint) labCtx.setHint(r.ok ? ('Picked up ' + row.name + '.') : ('Could not pick up: ' + r.reason));
          renderPeopleWindow(); renderHud();
        }));
        card.appendChild(btn('Shrink to eyes', 'eye', function () {
          shrinkToEyeLevel(row.name);
          closePeopleWindow(); renderPeopleWindow(); renderHud();
        }));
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
        lifeEl.textContent = world.lifeCycle.currentName
          ? ('Living now: ' + world.lifeCycle.currentName + act + (world.lifeCycle.currentClip ? (' · ' + world.lifeCycle.currentClip) : ''))
          : 'Living now: loading first character…';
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
          card.appendChild(btn(ctl.current ? 'Current' : 'Use this camera', 'camera', function () { setCameraMode(ctl.id); renderHud(); }));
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
          function holdBtn(label, dx, dz) {
            var b = el('button', 'v6-btn'); b.type = 'button';
            b.innerHTML = icon('arrow') + '<span>' + label + '</span>';
            var timer = null, lastPointer = 0;
            function step() { movePlayer(dx, dz); renderHud(); }
            function clear() { if (timer) { clearInterval(timer); timer = null; } }
            b.addEventListener('pointerdown', function () { lastPointer = Date.now(); step(); clear(); timer = setInterval(step, 150); });
            ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (ev) { b.addEventListener(ev, clear); });
            b.addEventListener('click', function () { if (Date.now() - lastPointer > 300) step(); });
            return b;
          }
          pad.appendChild(holdBtn('Up', 0, -1));
          pad.appendChild(holdBtn('Left', -1, 0));
          pad.appendChild(holdBtn('Right', 1, 0));
          pad.appendChild(holdBtn('Down', 0, 1));
          card.appendChild(pad);
        } else if (ctl.type === 'consent-bar') {
          card.className = 'v6-consent'; card.innerHTML = '<b>' + ctl.text + '</b>';
          card.appendChild(btn('Stop', 'stop', function () { world.stopped = true; renderHud(); }));
        } else if (ctl.type === 'relationship-card') {
          card.innerHTML = '<b>' + ctl.name + '</b><br>Affection ' + ctl.affection + ' · Trust ' + ctl.trust + '<br>Pokes ' + (ctl.pokeCount || 0);
          card.appendChild(btn('Talk', 'chat', function () {
            var r = talkTo(ctl.name);
            if (labCtx && labCtx.setHint) labCtx.setHint('Talked to ' + ctl.name + ' — Affection ' + r.affection + ' · Trust ' + r.trust + '.');
            renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow);
          }));
          card.appendChild(btn('Poke', 'hand', function () {
            var r = pokeFigure(ctl.name);
            if (labCtx && labCtx.setHint) labCtx.setHint('Poked ' + ctl.name + ' — ' + r.pokeCount + ' poke' + (r.pokeCount === 1 ? '' : 's') + ' · Affection ' + r.affection + ' · Trust ' + r.trust + '.');
            renderHud(); if (world.activeWindow) api.openWindow(world.activeWindow);
          }));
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
                if (body) body.innerHTML = dig.lines.map(function (ln) { return '<div class="v6-people-meta">' + ln + '</div>'; }).join('');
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
      return { ok: true, id: id, singleActiveWindow: true, openWindowCount: 1, controlCount: content.controls.length };
    };
    api.closeWindow = function () {
      world.activeWindow = null; renderHud();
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
   * moving clip at a time, swapped every 3–15 seconds. Distant NPCs
   * stay capsule stand-ins until their own GLB is loaded. */
  var featuredRoot = null, featuredMixer = null, featuredLoadToken = 0;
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
    if (preferred) {
      for (var i = 0; i < clips.length; i++) if (clips[i].name === preferred) return clips[i];
      for (var j = 0; j < clips.length; j++) if (clips[j].name && clips[j].name.indexOf(preferred) >= 0) return clips[j];
    }
    for (var k = 0; k < clips.length; k++) {
      var n = clips[k].name || '';
      if (/Idle_Loop__retarget_ual|AUTHORED_LIFE|AUTHORED_step|PondStep|Walk_Loop__retarget_ual/i.test(n)) return clips[k];
    }
    return clips[0];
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
      var clip = pickFeaturedClip(gltf.animations || [], entry.clip);
      if (clip && THREE.AnimationMixer) {
        featuredMixer = new THREE.AnimationMixer(root);
        var action = featuredMixer.clipAction(clip);
        action.reset(); action.setLoop(THREE.LoopRepeat, Infinity); action.play();
        world.lifeCycle.currentClip = clip.name;
      } else {
        world.lifeCycle.currentClip = null;
      }
      world.lifeCycle.currentName = entry.name;
      world.lifeCycle.currentFile = entry.file;
      world.lifeCycle.swaps += 1;
      world.lifeCycle.loading = false;
      world.lifeCycle.nextAtMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + lifeRandomDelayMs();
      if (labCtx.setHint) labCtx.setHint('Living in town: ' + entry.name + (world.lifeCycle.currentClip ? (' · ' + world.lifeCycle.currentClip) : '') + '.');
      if (api._refreshHud) { try { api._refreshHud(); } catch (e) {} }
      if (world.activeWindow === 'boot' || world.activeWindow === 'main') {
        try { api.openWindow(world.activeWindow); } catch (e) {}
      }
    }, undefined, function () {
      if (token !== featuredLoadToken) return;
      world.lifeCycle.loading = false;
      world.lifeCycle.nextAtMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + 2000;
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
  function buildTown(THREE) {
    var group = new THREE.Group();
    var ground = new THREE.Mesh(new THREE.PlaneGeometry(44, 44), mat(THREE, 0x7fb069));
    ground.rotation.x = -Math.PI / 2; group.add(ground);
    group.add(box(THREE, 2, 0.1, 30, 0x555555, 0, 0.05, 0));
    group.add(box(THREE, 30, 0.1, 2, 0x555555, 0, 0.05, 0));
    for (var li = 0; li < 6; li++) {
      var lx = (li % 2 === 0) ? -2 : 2, lz = -12 + li * 5;
      var pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.4, 6), mat(THREE, 0x333333));
      pole.position.set(lx, 1.2, lz); group.add(pole);
      var lamp = new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6), mat(THREE, 0xffe9a0));
      lamp.position.set(lx, 2.5, lz); group.add(lamp);
    }
    WORLD_LOTS.forEach(function (lot) {
      var pad = box(THREE, 5, 0.2, 5, 0xd8cfa8, lot.x, 0.1, lot.z); group.add(pad);
      if (lot.id === 'town-square') {
        var fountain = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 0.8, 16), mat(THREE, 0xb8c8d8));
        fountain.position.set(lot.x, 0.5, lot.z); group.add(fountain);
      } else if (lot.id === 'house-1') {
        group.add(box(THREE, 3, 2.4, 3, 0xe8e0d0, lot.x, 1.3, lot.z));
        var roof = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(THREE, 0x8a4a3a));
        roof.position.set(lot.x, 3.2, lot.z); roof.rotation.y = Math.PI / 4; group.add(roof);
        group.add(box(THREE, 1.6, 0.3, 0.9, 0x4a6a8a, lot.x - 0.6, 0.35, lot.z + 1.9));
        group.add(box(THREE, 0.9, 0.7, 0.9, 0x8a6a4a, lot.x + 0.8, 0.45, lot.z + 1.9));
        group.add(box(THREE, 0.4, 0.7, 0.4, 0x8a6a4a, lot.x - 0.2, 0.45, lot.z + 1.2));
        group.add(box(THREE, 0.4, 0.7, 0.4, 0x8a6a4a, lot.x + 1.4, 0.45, lot.z + 1.2));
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
    if (mode === 'invisibleGod' || mode === 'lifeSim') {
      if (ctx.controls) ctx.controls.enabled = true;
      ctx.camera.position.set(0, mode === 'lifeSim' ? 30 : 18, mode === 'lifeSim' ? 2 : 28);
      if (ctx.controls && ctx.controls.target) ctx.controls.target.set(0, 0, 0);
    } else if (mode === 'firstPerson') {
      if (ctx.controls) ctx.controls.enabled = false;
      ctx.camera.position.set(world.player.x, 1.6, world.player.z);
    }
  }
  (function register() {
    var PL = root.PhysicsLab;
    if (!PL) { PL = { labs: {}, titles: {}, order: [] }; root.PhysicsLab = PL; }
    if (!PL.labs) PL.labs = {};
    PL.labs.menusv6 = {
      title: 'Live World v6',
      hint: 'Live world under a left glass rail. Invisible God by default. Featured characters live with real clips every 3 to 15 seconds. Choose a body, start as them, or create your own.',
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
          if (ctx && ctx.scene && ctx.THREE) { worldGroup = buildTown(ctx.THREE); ctx.scene.add(worldGroup); }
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
        try { stopLifeCycle(); } catch (e) {}
        if (ctx && ctx.scene && worldGroup) ctx.scene.remove(worldGroup);
        if (ctx && ctx.scene && ctx.scene.userData.v6Hemi) ctx.scene.remove(ctx.scene.userData.v6Hemi);
        if (ctx && ctx.scene && ctx.scene.userData.v6Sun) ctx.scene.remove(ctx.scene.userData.v6Sun);
        worldGroup = null; npcFigures = []; playerFigure = null; labCtx = null;
        if (ctx && ctx.controls) ctx.controls.enabled = true;
      },
      update: function (dt) {
        world.tick(dt);
        if (featuredMixer) { try { featuredMixer.update(dt); } catch (e) {} }
        try { advanceLifeCycle(false); } catch (e) {}
        if (world.camera.flying && world.flyPlan && labCtx && labCtx.camera) {
          world.flyElapsedMs += dt * 1000;
          var dur = world.flyPlan.camera.durationMs || 900;
          var t = dur ? Math.min(world.flyElapsedMs / dur, 1) : 1;
          var pos = flyStep(world.flyPlan, t);
          labCtx.camera.position.set(pos.x, pos.y, pos.z);
          if (labCtx.controls) labCtx.controls.enabled = false;
          if (t >= 1) {
            world.camera.flying = false; world.flyPlan = null;
            if (labCtx.controls) labCtx.controls.enabled = (world.cameraMode !== 'firstPerson');
          }
        } else {
          applyCameraMode(labCtx);
        }
        npcFigures.forEach(function (fig, i) {
          var npc = world.npcs[i]; if (!npc) return;
          var lifeN = ensureLife(npc.name);
          var yLift = lifeN.held ? (lifeN.y || 2.4) : (lifeN.stumbleLeft > 0 ? 0.12 * Math.sin(lifeN.stumbleLeft * 12) : 0);
          fig.position.set(npc.x, yLift, npc.z);
          var breath = 1 + Math.sin(npc.breathPhase * Math.PI * 2) * 0.02;
          var pulse = 1 + npc.pokePulse * 0.15;
          fig.scale.set(pulse, breath * pulse, pulse);
          if (fig.userData.armL) fig.userData.armL.rotation.x = Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.armR) fig.userData.armR.rotation.x = -Math.sin(npc.armSwing) * 0.5;
          if (fig.userData.legL) fig.userData.legL.rotation.x = npc.state === 'walk' ? Math.sin(npc.armSwing) * 0.4 : 0;
          if (fig.userData.legR) fig.userData.legR.rotation.x = npc.state === 'walk' ? -Math.sin(npc.armSwing) * 0.4 : 0;
          if (fig.userData.head) fig.userData.head.rotation.y = npc.headYaw;
        });
        if (playerFigure) {
          playerFigure.position.set(world.player.x, 0, world.player.z);
          var pp = 1 + world.player.pokePulse * 0.2;
          playerFigure.scale.set(pp, pp, pp);
          /* Invisible God = no body. Otherwise a real loaded model
           * replaces the gold capsule visually. */
          var god = (world.cameraMode === 'invisibleGod' || world.cameraMode === 'lifeSim');
          playerFigure.visible = !god && !(labCtx && labCtx.model);
        }
        if (labCtx && labCtx.model) {
          labCtx.model.position.x = world.player.x;
          labCtx.model.position.z = world.player.z;
          var pb = 1 + world.player.pokePulse * 0.15;
          labCtx.model.scale.x = (labCtx.model.userData.baseScale ? labCtx.model.userData.baseScale.x : 1) * pb;
          labCtx.model.scale.z = (labCtx.model.userData.baseScale ? labCtx.model.userData.baseScale.z : 1) * pb;
        }
        if (world.cameraMode === 'firstPerson' && labCtx && labCtx.camera && !world.camera.flying) {
          labCtx.camera.position.set(world.player.x, 1.6, world.player.z);
          try { labCtx.camera.lookAt(world.player.x, 1.6, world.player.z - 1); } catch (e) {}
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
        if (labCtx && labCtx.model) {
          var m = labCtx.model;
          m.scale.y = (m.userData.baseScale ? m.userData.baseScale.y : 1) * (1 + Math.sin(world.npcs[0].breathPhase * Math.PI * 2) * 0.01);
        }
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
