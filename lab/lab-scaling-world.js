(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  var LOTS = [
    { id: 'home', name: 'Home', district: 'Home District' },
    { id: 'shop', name: 'Corner Shop', district: 'Downtown' },
    { id: 'cafe', name: 'Corner Cafe', district: 'Downtown' },
    { id: 'studio', name: 'Photo Studio', district: 'Downtown' },
    { id: 'park', name: 'Sunny Park', district: 'Green Side' },
    { id: 'club', name: 'Night Club', district: 'Night Row' }
  ];

  var QUESTS = {
    welcome: {
      id: 'welcome', title: 'Welcome Walk',
      stages: ['Say hello at the park', 'Visit the shop', 'Take a group photo'],
      rewardLabel: 'Park Day outfit'
    },
    party: {
      id: 'party', title: 'First Party',
      stages: ['Invite 2 people', 'Dance together', 'Take a group photo'],
      rewardLabel: 'Group dance pose'
    },
    studio: {
      id: 'studio', title: 'Studio Visit',
      stages: ['Visit the studio', 'Take a photo', 'Show your friends'],
      rewardLabel: 'Photo Studio back room'
    }
  };

  function findLot(lotId) {
    for (var i = 0; i < LOTS.length; i++) {
      if (LOTS[i].id === lotId) return LOTS[i];
    }
    return null;
  }

  function lotName(lotId) {
    var lot = findLot(lotId);
    return lot ? lot.name : lotId;
  }

  function ensureState(state) {
    if (!state || typeof state !== 'object') state = {};
    if (!Array.isArray(state.discovered)) state.discovered = [];
    if (!state.currentLot) state.currentLot = 'home';
    if (!state.quests || typeof state.quests !== 'object') state.quests = {};
    if (!Array.isArray(state.unlocks)) state.unlocks = [];
    if (!Array.isArray(state.party)) state.party = [];
    if (typeof state.attention !== 'number' || isNaN(state.attention)) state.attention = 25;
    if (typeof state.lastActivity !== 'string') state.lastActivity = '';
    if (typeof state.message !== 'string') state.message = '';
    return state;
  }

  function clamp(value, min, max) {
    if (value < min) return min;
    if (value > max) return max;
    return value;
  }

  var Logic = {
    lots: LOTS,
    quests: QUESTS,

    discoverLot: function (state, lotId) {
      state = ensureState(state);
      if (!findLot(lotId)) return false;
      if (state.discovered.indexOf(lotId) === -1) state.discovered.push(lotId);
      return true;
    },

    canFastTravel: function (state, lotId) {
      state = ensureState(state);
      return state.discovered.indexOf(lotId) !== -1;
    },

    fastTravel: function (state, lotId) {
      state = ensureState(state);
      if (!this.canFastTravel(state, lotId)) return false;
      state.currentLot = lotId;
      state.message = 'You fast-travelled to ' + lotName(lotId) + '.';
      return true;
    },

    gpsRoute: function (from, to) {
      if (!findLot(from) || !findLot(to)) return [];
      if (from === to) return [from];
      return [from, to];
    },

    compassFor: function (headingDeg) {
      var norm = ((Number(headingDeg) % 360) + 360) % 360;
      var dirs = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
      return dirs[Math.round(norm / 45) % 8];
    },

    questAdvance: function (state, questId) {
      state = ensureState(state);
      var quest = QUESTS[questId];
      if (!quest) return -1;
      var stage = state.quests[questId] || 0;
      if (stage >= quest.stages.length) return stage;
      stage += 1;
      state.quests[questId] = stage;
      if (stage >= quest.stages.length) this.unlockForQuest(state, questId);
      return stage;
    },

    unlockForQuest: function (state, questId) {
      state = ensureState(state);
      var quest = QUESTS[questId];
      if (!quest) return null;
      var stage = state.quests[questId] || 0;
      if (stage < quest.stages.length) return null;
      if (state.unlocks.indexOf(quest.rewardLabel) === -1) {
        state.unlocks.push(quest.rewardLabel);
      }
      return quest.rewardLabel;
    },

    partyAdd: function (state, name) {
      state = ensureState(state);
      if (state.party.length >= 6) return false;
      if (!name) name = 'Friend ' + (state.party.length + 1);
      if (state.party.indexOf(name) !== -1) return false;
      state.party.push(name);
      return true;
    },

    partyRemove: function (state, nameOrIndex) {
      state = ensureState(state);
      var index = -1;
      if (typeof nameOrIndex === 'number') {
        index = nameOrIndex;
      } else {
        index = state.party.indexOf(nameOrIndex);
      }
      if (index < 0 || index >= state.party.length) return false;
      state.party.splice(index, 1);
      return true;
    },

    groupActivity: function (state, kind) {
      state = ensureState(state);
      if (state.party.length < 2) {
        return { ok: false, kind: kind, message: 'Add at least 2 people first.' };
      }
      var text = 'Everyone does something together.';
      if (kind === 'dance') text = 'Everyone dances together.';
      if (kind === 'eat') text = 'Everyone eats together.';
      if (kind === 'photo') text = 'Everyone poses for a group photo.';
      state.lastActivity = kind;
      return { ok: true, kind: kind, message: text };
    },

    attentionTick: function (attention, dt, loud) {
      var value = Number(attention) || 0;
      var step = Number(dt) || 0;
      if (loud) value += 20 * step;
      else value -= 10 * step;
      return clamp(Math.round(value), 0, 100);
    }
  };

  window.PhysicsLab.ScalingWorldLogic = Logic;

  function make(tag, text) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) {
      try { node.textContent = text; } catch (e) {}
    }
    return node;
  }

  function clearEl(node) {
    try { node.innerHTML = ''; } catch (e) {}
    try {
      if (node.children && Array.isArray(node.children)) node.children.length = 0;
    } catch (e) {}
  }

  function addClass(node, name) {
    try {
      if (node.classList && node.classList.add) node.classList.add(name);
    } catch (e) {}
  }

  function makeButton(label, onClick) {
    try {
      if (Lab.ui && typeof Lab.ui.button === 'function') {
        var made = Lab.ui.button(label, onClick);
        if (made && typeof made.addEventListener === 'function') return made;
      }
    } catch (e) {}
    var button = make('button', label);
    button.addEventListener('click', onClick);
    return button;
  }

  function makeSlider(label, min, max, value, onChange) {
    try {
      if (Lab.ui && typeof Lab.ui.slider === 'function') {
        var made = Lab.ui.slider(label, min, max, value, onChange);
        if (made && typeof made.addEventListener === 'function') return made;
      }
    } catch (e) {}
    var input = document.createElement('input');
    try { input.setAttribute('type', 'range'); } catch (e) {}
    input.min = min;
    input.max = max;
    input.value = value;
    input.addEventListener('input', function () { onChange(Number(input.value)); });
    input.addEventListener('change', function () { onChange(Number(input.value)); });
    return input;
  }

  function makeRow() {
    try {
      if (Lab.ui && typeof Lab.ui.row === 'function') {
        var made = Lab.ui.row();
        if (made && typeof made.appendChild === 'function') return made;
      }
    } catch (e) {}
    return make('div');
  }

  function makeChip(text) {
    try {
      if (Lab.ui && typeof Lab.ui.chip === 'function') {
        var made = Lab.ui.chip(text);
        if (made && typeof made.appendChild === 'function') return made;
      }
    } catch (e) {}
    return make('span', text);
  }

  function attentionWord(value) {
    if (value < 30) return 'Calm';
    if (value < 70) return 'Noticed';
    return 'Busy crowd';
  }

  Lab.labs.scalingworld = {
    title: 'Town & Quests',
    hint: 'Walk around town, visit places, follow quests, and hang out with friends.',

    buildControls: function (el, ctx) {
      if (!el || !document) return;
      var state = ensureState({});
      state.discovered = ['home'];
      state.currentLot = 'home';
      state.heading = 0;

      function render() {
        clearEl(el);

        el.appendChild(make('h2', 'Town & Quests'));
        el.appendChild(make('p', 'Walk around town. Fast travel only works for places you have already found.'));

        var where = make('p', 'You are at: ' + lotName(state.currentLot));
        el.appendChild(where);
        if (state.message) el.appendChild(make('p', state.message));

        el.appendChild(make('h3', 'Places in town'));
        LOTS.forEach(function (lot) {
          var row = makeRow();
          row.appendChild(makeChip(lot.name + ' - ' + lot.district));
          var found = state.discovered.indexOf(lot.id) !== -1;
          row.appendChild(make('span', found ? ' Found' : ' Not found yet'));
          row.appendChild(makeButton('Enter', function () {
            Logic.discoverLot(state, lot.id);
            state.currentLot = lot.id;
            state.message = 'You walked into ' + lot.name + '.';
            render();
          }));
          row.appendChild(makeButton('Find this place', function () {
            Logic.discoverLot(state, lot.id);
            state.message = 'You found ' + lot.name + '. You can fast-travel here now.';
            render();
          }));
          var travel = makeButton(found ? 'Fast travel' : 'Fast travel - not found yet', function () {
            if (!Logic.fastTravel(state, lot.id)) {
              state.message = lot.name + ' is not found yet. Walk there first.';
            }
            render();
          });
          try { travel.disabled = !found; } catch (e) {}
          row.appendChild(travel);
          el.appendChild(row);
        });

        el.appendChild(make('h3', 'World map'));
        el.appendChild(make('p', 'A simple map of town. No picture, just the places listed.'));
        var grid = make('div');
        try { grid.style.display = 'grid'; } catch (e) {}
        LOTS.forEach(function (lot) {
          var found = state.discovered.indexOf(lot.id) !== -1;
          var here = state.currentLot === lot.id ? ' - You are here' : '';
          var cell = make('div', lot.name + ' (' + lot.district + ') - ' + (found ? 'Found' : 'Not found yet') + here);
          addClass(cell, 'map-cell');
          grid.appendChild(cell);
        });
        el.appendChild(grid);

        el.appendChild(make('h3', 'Find your way'));
        var compassText = make('p', 'Facing: ' + Logic.compassFor(state.heading) + ' (' + state.heading + ' degrees)');
        el.appendChild(compassText);
        el.appendChild(make('p', 'N - NE - E - SE - S - SW - W - NW'));
        el.appendChild(makeSlider('Turn', 0, 360, state.heading, function (value) {
          state.heading = value;
          render();
        }));
        var routeText = make('p', 'Pick a place below to see the route from where you are.');
        el.appendChild(routeText);
        LOTS.forEach(function (lot) {
          el.appendChild(makeButton('Route to ' + lot.name, function () {
            var route = Logic.gpsRoute(state.currentLot, lot.id);
            if (!route.length) {
              state.message = 'No route yet.';
            } else if (route.length === 1) {
              state.message = 'You are already at ' + lot.name + '.';
            } else {
              state.message = 'Route: ' + lotName(route[0]) + ' to ' + lotName(route[1]) + '.';
            }
            render();
          }));
        });

        el.appendChild(make('h3', 'Quests and journal'));
        Object.keys(QUESTS).forEach(function (questId) {
          var quest = QUESTS[questId];
          var stage = state.quests[questId] || 0;
          var done = stage >= quest.stages.length;
          var row = makeRow();
          row.appendChild(makeChip(quest.title));
          var stageText = done ? 'Done! Reward: ' + quest.rewardLabel : 'Step ' + (stage + 1) + ' of ' + quest.stages.length + ': ' + quest.stages[stage];
          row.appendChild(make('span', ' ' + stageText));
          var advance = makeButton(done ? 'Done' : 'Next step', function () {
            Logic.questAdvance(state, questId);
            state.message = quest.title + ' moved to the next step.';
            render();
          });
          try { advance.disabled = done; } catch (e) {}
          row.appendChild(advance);
          el.appendChild(row);
        });
        var journalLines = [];
        Object.keys(QUESTS).forEach(function (questId) {
          var quest = QUESTS[questId];
          var stage = state.quests[questId] || 0;
          journalLines.push(quest.title + ': ' + stage + ' of ' + quest.stages.length + ' steps done.');
        });
        journalLines.push(state.unlocks.length ? 'Unlocked: ' + state.unlocks.join(', ') : 'No unlocks yet.');
        journalLines.push('Unlocks here are just labels and records. They do not claim a model file exists.');
        el.appendChild(make('p', 'Journal: ' + journalLines.join(' ')));

        el.appendChild(make('h3', 'Party'));
        el.appendChild(make('p', state.party.length ? 'In your party: ' + state.party.join(', ') : 'No one in your party yet.'));
        el.appendChild(makeButton('Add a friend', function () {
          if (Logic.partyAdd(state)) state.message = 'A friend joined your party.';
          else state.message = 'Your party is full.';
          render();
        }));
        state.party.forEach(function (name) {
          var row = makeRow();
          row.appendChild(makeChip(name));
          row.appendChild(makeButton('Remove', function () {
            Logic.partyRemove(state, name);
            state.message = name + ' left the party.';
            render();
          }));
          el.appendChild(row);
        });
        var activityText = make('p', state.lastActivity ? 'Last group activity: ' + state.lastActivity : 'No group activity yet.');
        el.appendChild(activityText);
        ['dance', 'eat', 'photo'].forEach(function (kind) {
          var label = kind === 'dance' ? 'Dance together' : kind === 'eat' ? 'Eat together' : 'Group photo';
          el.appendChild(makeButton(label, function () {
            var result = Logic.groupActivity(state, kind);
            state.message = result.message;
            render();
          }));
        });

        el.appendChild(make('h3', 'Attention'));
        el.appendChild(make('p', 'Attention: ' + state.attention + ' - ' + attentionWord(state.attention)));
        el.appendChild(make('p', 'This is just how much attention you are getting. It is not a police system.'));
        el.appendChild(makeSlider('Attention', 0, 100, state.attention, function (value) {
          state.attention = value;
          render();
        }));
        el.appendChild(makeButton('Make some noise', function () {
          state.attention = Logic.attentionTick(state.attention, 1, true);
          state.message = 'Things got louder. Attention went up.';
          render();
        }));
        el.appendChild(makeButton('Quiet time', function () {
          state.attention = Logic.attentionTick(state.attention, 1, false);
          state.message = 'Things calmed down. Attention went down.';
          render();
        }));

        el.appendChild(make('p', 'Travel here is walking and fast travel to places you found. Vehicles are held for now and are not in this lab.'));
      }

      render();
    },

    onPointerDown: function () { return false; }
  };
})();
