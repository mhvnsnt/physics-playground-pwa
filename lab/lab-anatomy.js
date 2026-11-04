/* Physique Lab — LAB: Anatomy Reference (AnatomyTOOL).
 * Plain words, clean view: a table of where organs sit inside a body,
 * and which bone they follow when a loaded model moves.
 * It does NOT load the 340 MB anatomy atlas, and it does NOT change
 * the normal view. Credit is shown in the panel, always.
 * Source: AnatomyTOOL Open 3D Model / Z-Anatomy / BodyParts3D, CC BY-SA.
 * The measured file is a male model first; female pelvic organs stay
 * as the Lab's own proxies, anchored to the pelvis, labelled as such.
 */
(function () {
'use strict';
var Lab = window.PhysicsLab || {};
Lab.labs = Lab.labs || {};
var ANCHORS = [
  ['Heart', 'chestUpper', '1.291'],
  ['Trachea', 'neckLower', '1.416'],
  ['Diaphragm', 'chestLower', '1.151'],
  ['Spleen', 'abdomenUpper', '1.161'],
  ['Pancreas', 'abdomenUpper', '1.116'],
  ['Stomach', 'abdomenUpper', '1.173'],
  ['Liver (segment)', 'abdomenUpper', '1.144'],
  ['Sacrum', 'pelvis', '0.904'],
  ['Urinary bladder', 'pelvis', '0.885'],
  ['Pelvic floor', 'pelvis', '0.844'],
  ['Rectus abdominis', 'abdomenLower', '1.054'],
  ['Gluteus maximus', 'ThighBend', '0.844']
];
Lab.labs.anatomy = {
  title: 'Anatomy Reference',
  hint: 'Where organs sit, and which bone they follow. Load a model first to see it follow that bone.',
  enter: function (ctx) { if (ctx && ctx.setHint) ctx.setHint(this.hint); },
  exit: function () {},
  update: function () {},
  onPointerDown: function () { return false; },
  buildControls: function (el, ctx) {
    var wrap = document.createElement('div');
    var credit = document.createElement('p');
    credit.textContent = 'Credit: AnatomyTOOL Open 3D Model / Z-Anatomy / BodyParts3D, CC BY-SA. Male model first; female pelvic organs are Lab proxies, not from this file.';
    wrap.appendChild(credit);
    var table = document.createElement('table');
    var head = document.createElement('tr');
    ['Organ', 'Follows bone', 'Height'].forEach(function (h) {
      var th = document.createElement('th'); th.textContent = h; head.appendChild(th);
    });
    table.appendChild(head);
    ANCHORS.forEach(function (row) {
      var tr = document.createElement('tr');
      row.forEach(function (cell) {
        var td = document.createElement('td'); td.textContent = cell; tr.appendChild(td);
      });
      table.appendChild(tr);
    });
    wrap.appendChild(table);
    var note = document.createElement('p');
    note.textContent = ctx && ctx.model ? 'A model is loaded: organs follow the bones above when it moves.' : 'No model loaded yet: pick a model in the Lab tab first, then come back here.';
    wrap.appendChild(note);
    el.appendChild(wrap);
  }
};
})();
