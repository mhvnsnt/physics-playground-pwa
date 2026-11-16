/* Physique Lab — LAB: Anatomy Layers (AnatomyTOOL expansion).
 * Plain words, clean view: pick a body layer, see what sits in it,
 * and which bone it follows. It does NOT load the 340 MB atlas,
 * and it does NOT change the normal view. Credit is shown always.
 * Sources: AnatomyTOOL / Z-Anatomy / BodyParts3D (CC BY-SA),
 * Open Anatomy Atlas (MIT app, same atlas data),
 * Visible Human Female lower-extremity geometry (NIH, public data),
 * HuBMAP/NIH Human Reference Atlas female organ set (CC BY 4.0, via EasyAnatomyLab).
 * Female pelvic organs are Lab proxies anchored to the pelvis, labelled as such —
 * they are NOT measured from a female mesh in the Z-Anatomy file (0 uterus, 0 ovary there).
 */
(function () {
'use strict';
var Lab = window.PhysicsLab || {};
Lab.labs = Lab.labs || {};
var LAYERS = {
  skeleton: { title: 'Skeleton', bone: 'pelvis / spine / chest / head / limbs', rows: [
    ['Ribs', '24 named meshes, left + right'],
    ['Vertebra discs', '27 named discs, C2-C3 through lumbar'],
    ['Sacrum', '1 mesh, pelvis bone, height 0.904'],
    ['Bone collections', '349 bone-named collection entries'],
    ['Joints', '455 joint collection entries']
  ]},
  muscle: { title: 'Muscles', bone: 'arms, shoulders, legs, spine, pelvis', rows: [
    ['Gluteus', '16 named meshes (maximus / medius / minimus)'],
    ['Pectoralis', '20 named meshes'],
    ['Biceps', '28 named meshes + insertions'],
    ['Triceps', '12 named meshes + insertions'],
    ['Muscle collections', '1,025 muscle collection entries (incl. insertions)'],
    ['Jiggle check', 'pectoralis, gluteus maximus, rectus abdominis, biceps, triceps']
  ]},
  organs: { title: 'Organs', bone: 'chestUpper / chestLower / abdomenUpper / abdomenLower / pelvis', rows: [
    ['Heart', 'chestUpper, height 1.291'],
    ['Lungs', '6 named lobes / bronchi, chestLower'],
    ['Liver', '8 named segments, abdomenUpper'],
    ['Stomach / pancreas / spleen', 'abdomenUpper, heights 1.173 / 1.116 / 1.161'],
    ['Kidneys', '6 named meshes + vessels'],
    ['Bladder', 'pelvis, height 0.885']
  ]},
  vascular: { title: 'Blood vessels', bone: 'chestUpper / abdomenUpper / pelvis / limbs', rows: [
    ['Cardiovascular collection', '434 entries'],
    ['Aorta', '4 named meshes (ascending, thoracic, abdominal)'],
    ['Artery / vein collections', '29 named artery/vein collection entries'],
    ['Heart vessels', 'circumflex artery of heart, coronary artery']
  ]},
  nervous: { title: 'Nerves & brain', bone: 'head / neckLower / spine', rows: [
    ['Cerebrum', '75 collection entries'],
    ['Note', 'Z-Anatomy adds brain nuclei and nerves by description (Open Anatomy Atlas); no separate nerve count was measured in this file'],
    ['Follows', 'head for brain, neckLower for trachea / cervical nerves, spine for cord path']
  ]},
  lymphatic: { title: 'Lymphatic & skin / fat', bone: 'pelvis / limbs', rows: [
    ['Lymphatics', 'Added in Z-Anatomy by description; no separate count measured in this file'],
    ['Fat (female lower limb)', '2 fat geometries per subject, pelvis to ankle, Visible Human Female'],
    ['Skin', 'Surface layer in the atlas; phone lab uses the character skin mesh, not the atlas skin']
  ]},
  female: { title: 'Female pelvis (proxies)', bone: 'pelvis', rows: [
    ['Uterus', 'PROXY — pelvis, between bladder (0.885) and sacrum (0.904), above pelvic floor (0.844)'],
    ['Ovaries', 'PROXY — pelvis, lateral to uterus'],
    ['Uterine tubes', 'PROXY — pelvis'],
    ['Vagina', 'PROXY — pelvis, below uterus'],
    ['Breasts', 'PROXY — chestUpper, jiggle chains, not atlas meshes'],
    ['Source for the list', 'HuBMAP / NIH Human Reference Atlas, Visible Human Female organ set, CC BY 4.0'],
    ['Female lower limb (measured)', '76 muscles, 28 bones, 16 cartilages, 8 ligaments, pelvis to ankle, per subject']
  ]}
};
Lab.labs.anatomylayers = {
  title: 'Anatomy Layers',
  hint: 'Pick a body layer. Female pelvic organs are proxies, labelled as such.',
  enter: function (ctx) { if (ctx && ctx.setHint) ctx.setHint(this.hint); },
  exit: function () {},
  update: function () {},
  onPointerDown: function () { return false; },
  buildControls: function (el, ctx) {
    var wrap = document.createElement('div');
    var credit = document.createElement('p');
    credit.textContent = 'Credit: AnatomyTOOL / Z-Anatomy / BodyParts3D, CC BY-SA; Open Anatomy Atlas app, MIT; Visible Human Female, NIH public data; HuBMAP female organ set, CC BY 4.0. No atlas mesh is loaded here.';
    wrap.appendChild(credit);
    var buttons = document.createElement('div');
    buttons.className = 'control-row';
    var tableWrap = document.createElement('div');
    function show(key) {
      var layer = LAYERS[key];
      tableWrap.innerHTML = '';
      var h = document.createElement('h3');
      h.textContent = layer.title + ' — follows: ' + layer.bone;
      tableWrap.appendChild(h);
      var table = document.createElement('table');
      var head = document.createElement('tr');
      ['Structure', 'Measured / labelled'].forEach(function (t) {
        var th = document.createElement('th'); th.textContent = t; head.appendChild(th);
      });
      table.appendChild(head);
      layer.rows.forEach(function (row) {
        var tr = document.createElement('tr');
        row.forEach(function (cell) {
          var td = document.createElement('td'); td.textContent = cell; tr.appendChild(td);
        });
        table.appendChild(tr);
      });
      tableWrap.appendChild(table);
    }
    Object.keys(LAYERS).forEach(function (key) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'btn lab-btn'; b.textContent = LAYERS[key].title;
      b.addEventListener('click', function () { show(key); });
      buttons.appendChild(b);
    });
    wrap.appendChild(buttons);
    wrap.appendChild(tableWrap);
    el.appendChild(wrap);
    show('skeleton');
  }
};
})();
