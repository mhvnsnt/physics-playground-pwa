(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  function clamp(v, lo, hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
  }
  function copy(obj) {
    var out = {};
    var k;
    for (k in obj) { if (Object.prototype.hasOwnProperty.call(obj, k)) out[k] = obj[k]; }
    return out;
  }

  // ---- Pure logic: numbers and state only, no screen work here ----
  function needsDecay(needs, dtHours) {
    var rates = { hunger: 4, energy: 3, hygiene: 2, fun: 2, social: 2, comfort: 1.5 };
    var out = copy(needs);
    var k;
    for (k in rates) {
      if (typeof out[k] === 'number') out[k] = clamp(Math.round((out[k] - rates[k] * dtHours) * 10) / 10, 0, 100);
    }
    return out;
  }
  function needStatus(value) {
    if (value <= 10) return 'critical';
    if (value <= 25) return 'warn';
    return 'ok';
  }
  function statusFor(needs) {
    var warn = [], critical = [];
    var k;
    for (k in needs) {
      if (typeof needs[k] !== 'number') continue;
      if (needs[k] <= 10) critical.push(k);
      else if (needs[k] <= 25) warn.push(k);
    }
    return { warn: warn, critical: critical };
  }
  function applyObjectUse(needs, kind) {
    var gains = {
      food: { hunger: 30 }, meal: { hunger: 30 },
      bed: { energy: 40 }, sleep: { energy: 40 },
      shower: { hygiene: 35 }, bath: { hygiene: 35 },
      game: { fun: 30 }, toy: { fun: 25 },
      chat: { social: 25 }, phone: { social: 20 },
      sofa: { comfort: 25 }, chair: { comfort: 15 }
    };
    var out = copy(needs);
    var g = gains[kind] || {};
    var k;
    for (k in g) { if (typeof out[k] === 'number') out[k] = clamp(out[k] + g[k], 0, 100); }
    return out;
  }

  var routineQueue = {
    add: function (queue, item) {
      var q = queue.slice();
      var next = copy(item);
      if (next.id === undefined) next.id = Date.now() + '_' + q.length + '_' + Math.floor(Math.random() * 100000);
      q.push(next);
      return q;
    },
    cancel: function (queue, id) {
      return queue.filter(function (it) { return it.id !== id; });
    },
    next: function (queue) {
      if (!queue.length) return { item: null, rest: [] };
      return { item: queue[0], rest: queue.slice(1) };
    }
  };

  function jobShift(state, skill) {
    var s = copy(state);
    var sk = (typeof skill === 'number') ? skill : (s.skill || 0);
    var pay = 15 + sk * 5;
    s.money = (s.money || 0) + pay;
    s.shifts = (s.shifts || 0) + 1;
    s.lastPay = pay;
    if (sk >= 5 && !s.promoted) s.promoted = true;
    return s;
  }
  function selfWork(state, kind) {
    var s = copy(state);
    var pay = kind === 'photo' ? 30 : (kind === 'dance' ? 25 : 20);
    s.money = (s.money || 0) + pay;
    s.lastPay = pay;
    return s;
  }
  function billCycle(state) {
    var s = copy(state);
    var total = (s.rent || 100) + (s.bills || 50);
    s.money = (s.money || 0) - total;
    s.lastBills = total;
    s.bills = 0;
    return s;
  }
  function roomScore(objects) {
    var total = 0, i;
    for (i = 0; i < objects.length; i++) total += (objects[i].comfort || 0);
    return total;
  }
  function careTick(care, dt) {
    var out = copy(care);
    var keys = ['feed', 'clean', 'play', 'rest'];
    var i;
    for (i = 0; i < keys.length; i++) {
      if (typeof out[keys[i]] === 'number') out[keys[i]] = clamp(Math.round((out[keys[i]] - 3 * dt) * 10) / 10, 0, 100);
    }
    var sum = 0, n = 0;
    for (i = 0; i < keys.length; i++) { if (typeof out[keys[i]] === 'number') { sum += out[keys[i]]; n++; } }
    out.mood = n ? Math.round(sum / n) : (out.mood || 50);
    return out;
  }
  function careAction(care, kind) {
    var out = copy(care);
    var map = { feed: 'feed', clean: 'clean', play: 'play', rest: 'rest' };
    var key = map[kind];
    if (key && typeof out[key] === 'number') out[key] = clamp(out[key] + 30, 0, 100);
    var keys = ['feed', 'clean', 'play', 'rest'], sum = 0, n = 0, i;
    for (i = 0; i < keys.length; i++) { if (typeof out[keys[i]] === 'number') { sum += out[keys[i]]; n++; } }
    out.mood = n ? Math.round(sum / n) : (out.mood || 50);
    return out;
  }
  function clockTick(clock, dtHours) {
    var c = copy(clock);
    var speed = c.speed || 0;
    if (speed === 0 || !dtHours) return c;
    var totalMinutes = (c.hour || 0) * 60 + (c.minute || 0) + dtHours * 60 * speed;
    var days = Math.floor(totalMinutes / 1440);
    var rem = totalMinutes % 1440;
    c.hour = Math.floor(rem / 60);
    c.minute = rem % 60;
    c.day = (c.day || 1) + days;
    c.dayOfYear = ((c.dayOfYear || 1) + days - 1) % 365 + 1;
    return c;
  }
  function seasonFor(dayOfYear) {
    var d = dayOfYear || 1;
    if (d < 79) return 'Winter';
    if (d < 172) return 'Spring';
    if (d < 265) return 'Summer';
    if (d < 356) return 'Autumn';
    return 'Winter';
  }
  function eventFor(clock) {
    if ((clock.day || 1) % 50 === 0) return 'Birthday today';
    return seasonFor(clock.dayOfYear || 1) + ' Festival';
  }

  var Logic = {
    needsDecay: needsDecay, needStatus: needStatus, statusFor: statusFor,
    applyObjectUse: applyObjectUse, routineQueue: routineQueue,
    jobShift: jobShift, selfWork: selfWork, billCycle: billCycle,
    roomScore: roomScore, careTick: careTick, careAction: careAction,
    clockTick: clockTick, seasonFor: seasonFor, eventFor: eventFor
  };
  Lab.ScalingLifeLogic = Logic;

  // ---- Screen controls ----
  function el(tag, text) {
    var n = document.createElement(tag);
    if (text !== undefined && text !== null) n.textContent = text;
    return n;
  }
  function btn(label, fn) {
    var b;
    if (Lab.ui && Lab.ui.button) { b = Lab.ui.button(label, fn); }
    else { b = el('button', label); b.addEventListener('click', fn); }
    return b;
  }
  function sliderRow(labelText, value, onChange) {
    var wrap = el('div');
    var lab = el('span', labelText + ': ' + value);
    var inp;
    if (Lab.ui && Lab.ui.slider) {
      inp = Lab.ui.slider(0, 100, value, function (v) { lab.textContent = labelText + ': ' + v; onChange(v); });
    } else {
      inp = el('input');
      inp.type = 'range'; inp.min = '0'; inp.max = '100'; inp.value = String(value);
      inp.addEventListener('input', function () { lab.textContent = labelText + ': ' + inp.value; onChange(Number(inp.value)); });
    }
    wrap.appendChild(lab);
    wrap.appendChild(inp);
    return { wrap: wrap, label: lab, input: inp };
  }

  Lab.labs.scalinglife = {
    title: 'Daily Life',
    hint: 'Look after daily needs, work, home, pets and the calendar. Numbers only, no model needed.',
    buildControls: function (container, ctx) {
      var state = {
        needs: { hunger: 80, energy: 80, hygiene: 80, fun: 70, social: 70, comfort: 75 },
        queue: [],
        job: { money: 200, skill: 2, shifts: 0, rent: 100, bills: 50, promoted: false, lastPay: 0, lastBills: 0 },
        lot: 'Small lot',
        objects: [],
        savedLots: [],
        careTarget: 'Pet',
        care: { feed: 80, clean: 80, play: 80, rest: 80, mood: 80 },
        clock: { day: 1, hour: 9, minute: 0, speed: 1, dayOfYear: 100 }
      };
      var readouts = {};
      function line(key, text) {
        var p = el('p', text);
        container.appendChild(p);
        readouts[key] = p;
        return p;
      }
      function heading(text) { container.appendChild(el('h3', text)); }

      heading('Daily needs');
      var needRows = {};
      var needKeys = ['hunger', 'energy', 'hygiene', 'fun', 'social', 'comfort'];
      needKeys.forEach(function (k) {
        var r = sliderRow(k, state.needs[k], function (v) { state.needs[k] = v; update(); });
        needRows[k] = r;
        container.appendChild(r.wrap);
      });
      line('needs', '');
      container.appendChild(btn('Pass 1 hour', function () {
        state.needs = needsDecay(state.needs, 1);
        state.clock = clockTick(state.clock, 1);
        state.care = careTick(state.care, 1);
        syncNeedRows(); update();
      }));
      var useBtns = [
        ['Eat food', 'food'], ['Sleep in bed', 'bed'], ['Take a shower', 'shower'],
        ['Play a game', 'game'], ['Chat with a friend', 'chat'], ['Relax on sofa', 'sofa']
      ];
      useBtns.forEach(function (pair) {
        container.appendChild(btn(pair[0], function () { state.needs = applyObjectUse(state.needs, pair[1]); syncNeedRows(); update(); }));
      });
      function syncNeedRows() {
        needKeys.forEach(function (k) {
          if (needRows[k].input) needRows[k].input.value = String(state.needs[k]);
          if (needRows[k].label) needRows[k].label.textContent = k + ': ' + state.needs[k];
        });
      }

      heading('Routine queue');
      line('queue', '');
      [['Morning routine', [{ name: 'Eat food', kind: 'food' }, { name: 'Take a shower', kind: 'shower' }]],
       ['Work day', [{ name: 'Eat food', kind: 'food' }, { name: 'Chat with a friend', kind: 'chat' }]],
       ['Relax evening', [{ name: 'Play a game', kind: 'game' }, { name: 'Relax on sofa', kind: 'sofa' }]]
      ].forEach(function (pair) {
        container.appendChild(btn('Add ' + pair[0], function () {
          pair[1].forEach(function (step) { state.queue = routineQueue.add(state.queue, step); });
          update();
        }));
      });
      container.appendChild(btn('Do next step', function () {
        var res = routineQueue.next(state.queue);
        if (res.item) { state.needs = applyObjectUse(state.needs, res.item.kind); state.queue = res.rest; syncNeedRows(); }
        update();
      }));
      var queueBox = el('div');
      container.appendChild(queueBox);

      heading('Work and money');
      var skillRow = sliderRow('Work skill', state.job.skill, function (v) { state.job.skill = v; update(); });
      container.appendChild(skillRow.wrap);
      line('money', '');
      container.appendChild(btn('Work a shift', function () { state.job = jobShift(state.job, state.job.skill); update(); }));
      container.appendChild(btn('Photo studio work', function () { state.job = selfWork(state.job, 'photo'); update(); }));
      container.appendChild(btn('Dance studio work', function () { state.job = selfWork(state.job, 'dance'); update(); }));
      container.appendChild(btn('Pay rent and bills', function () { state.job = billCycle(state.job); update(); }));

      heading('Home and lot');
      var lotSel = el('select');
      ['Small lot', 'Medium lot', 'Big lot'].forEach(function (name) {
        var o = el('option', name); o.value = name; lotSel.appendChild(o);
      });
      lotSel.value = state.lot;
      lotSel.addEventListener('change', function () { state.lot = lotSel.value; update(); });
      container.appendChild(lotSel);
      line('room', '');
      [['Bed', 20], ['Sofa', 15], ['Table', 10], ['Plant', 8], ['Lamp', 5]].forEach(function (pair) {
        container.appendChild(btn('Place ' + pair[0], function () {
          state.objects.push({ name: pair[0], comfort: pair[1] });
          update();
        }));
      });
      container.appendChild(btn('Save this lot', function () {
        state.savedLots.push({ lot: state.lot, objects: state.objects.slice(), score: roomScore(state.objects) });
        update();
      }));
      line('saved', '');

      heading('Care');
      var careSel = el('select');
      ['Pet', 'Plant', 'Second character'].forEach(function (name) {
        var o = el('option', name); o.value = name; careSel.appendChild(o);
      });
      careSel.value = state.careTarget;
      careSel.addEventListener('change', function () { state.careTarget = careSel.value; update(); });
      container.appendChild(careSel);
      line('care', '');
      [['Feed', 'feed'], ['Clean', 'clean'], ['Play', 'play'], ['Rest', 'rest']].forEach(function (pair) {
        container.appendChild(btn(pair[0], function () { state.care = careAction(state.care, pair[1]); update(); }));
      });
      container.appendChild(btn('Care: pass 1 hour', function () { state.care = careTick(state.care, 1); update(); }));

      heading('Clock and calendar');
      line('clock', '');
      [['Pause', 0], ['Normal speed', 1], ['Double speed', 2], ['Triple speed', 3]].forEach(function (pair) {
        container.appendChild(btn(pair[0], function () { state.clock.speed = pair[1]; update(); }));
      });
      container.appendChild(btn('Move clock 1 hour', function () { state.clock = clockTick(state.clock, 1); update(); }));

      function update() {
        var st = statusFor(state.needs);
        readouts.needs.textContent = 'Needs — hunger ' + state.needs.hunger + ', energy ' + state.needs.energy +
          ', hygiene ' + state.needs.hygiene + ', fun ' + state.needs.fun + ', social ' + state.needs.social +
          ', comfort ' + state.needs.comfort + '. Low (25 or less): ' + (st.warn.join(', ') || 'none') +
          '. Critical (10 or less): ' + (st.critical.join(', ') || 'none') + '.';
        var qText = state.queue.length ? state.queue.map(function (it, i) { return (i + 1) + '. ' + it.name; }).join(' | ') : 'Queue is empty.';
        readouts.queue.textContent = 'Routine queue: ' + qText;
        // Rebuild cancel buttons inside queueBox without touching other controls.
        queueBox.textContent = '';
        state.queue.forEach(function (it) {
          queueBox.appendChild(btn('Cancel: ' + it.name, function () { state.queue = routineQueue.cancel(state.queue, it.id); update(); }));
        });
        readouts.money.textContent = 'Money: ' + state.job.money + '. Shifts worked: ' + state.job.shifts +
          '. Last pay: ' + state.job.lastPay + '. Last bills paid: ' + state.job.lastBills +
          '. Promoted: ' + (state.job.promoted ? 'yes' : 'not yet — reach skill 5') + '.';
        readouts.room.textContent = 'Lot: ' + state.lot + '. Home comfort score: ' + roomScore(state.objects) +
          '. Objects placed: ' + (state.objects.map(function (o) { return o.name; }).join(', ') || 'none') + '.';
        readouts.saved.textContent = 'Saved lots: ' + state.savedLots.length +
          (state.savedLots.length ? ' — ' + state.savedLots.map(function (s) { return s.lot + ' (score ' + s.score + ')'; }).join('; ') : '');
        readouts.care.textContent = 'Caring for: ' + state.careTarget + '. Feed ' + state.care.feed + ', clean ' + state.care.clean +
          ', play ' + state.care.play + ', rest ' + state.care.rest + ', mood ' + state.care.mood + '.';
        readouts.clock.textContent = 'Day ' + state.clock.day + ', time ' +
          (state.clock.hour < 10 ? '0' + state.clock.hour : state.clock.hour) + ':' +
          (state.clock.minute < 10 ? '0' + state.clock.minute : state.clock.minute) +
          ', speed ' + state.clock.speed + 'x, season: ' + seasonFor(state.clock.dayOfYear) +
          ', event: ' + eventFor(state.clock) + '.';
      }
      update();
    },
    onPointerDown: function () { return false; }
  };
})();
