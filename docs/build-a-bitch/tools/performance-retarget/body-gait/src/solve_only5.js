// solve_only5.js — pose-stage only (no raster): warm-up + all frames,
// writes solve_log5.json for delta5 scoring + gate decisions.
'use strict';
const fs = require('fs'), path = require('path');
const { loadGLB } = require('./glb.js');
const { createPose5 } = require('./pose5.js');
const WORK = '/home/hatch/workspace/_adri-waddle-v5-20261109';
const G = loadGLB(path.join(WORK, 'src', 'Adri_small.glb'));
const anim = JSON.parse(fs.readFileSync(path.join(WORK, 'anim5.json'), 'utf8'));
const pose = createPose5(G, anim);
pose.warmUp();
for (let i = 0; i < anim.frames.length; i++) pose.poseFrame(i);
fs.writeFileSync(path.join(WORK, 'solve_log5.json'), JSON.stringify(pose.log));
console.log('solve_log5.json written,', pose.log.length, 'frames');
