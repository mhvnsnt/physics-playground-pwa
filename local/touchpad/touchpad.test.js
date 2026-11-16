// Node tests for touchpad.js — run: node touchpad.test.js
// No DOM, no browser, no phone needed. Each test prints PASS/FAIL.
import { Touchpad } from './touchpad.js';

let pass = 0, fail = 0;
function check(name, cond, detail = '') {
  if (cond) { pass++; console.log('PASS', name); }
  else { fail++; console.log('FAIL', name, detail); }
}
const eq = (a, b) => Math.abs(a - b) < 1e-9;

// 1. Joystick vector: right push -> x positive, up push -> y positive
{
  const p = new Touchpad();
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 160, 100); // full right (radius 60)
  const s = p.getState();
  check('joystick right = (1, 0)', s.move.x === 1 && s.move.y === 0, JSON.stringify(s.move));
  p.joystickEnd(1);
  check('joystick release = (0, 0)', p.getState().move.x === 0 && p.getState().move.y === 0);
}
// 2. Joystick up = y positive (screen y is down-positive, converted)
{
  const p = new Touchpad();
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 100, 40); // full up
  check('joystick up = y 1', p.getState().move.y === 1, JSON.stringify(p.getState().move));
}
// 3. Deadzones: small push ignored, x deadzone 0.25
{
  const p = new Touchpad();
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 105, 100); // 5/60 = 0.083 < 0.2 magnitude
  check('tiny push ignored', p.getState().move.x === 0 && p.getState().move.y === 0);
  p.joystickMove(1, 112, 100); // 12/60 = 0.2 magnitude, x 0.2 < 0.25 deadzone
  check('x below 0.25 deadzone = 0', p.getState().move.x === 0, JSON.stringify(p.getState().move));
}
// 4. Vertical snap + horizontal dominant: sideways push does not crouch
{
  const p = new Touchpad();
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 150, 110); // dx 0.833, yUp -0.167 (snapped to 0)
  const s = p.getState();
  check('sideways push y = 0 (no accidental crouch)', s.move.y === 0, JSON.stringify(s.move));
  check('sideways push x > 0', s.move.x > 0.5, JSON.stringify(s.move));
}
// 5. Dynamic centre: second thumb landing elsewhere becomes centre, not offset
{
  const p = new Touchpad();
  p.joystickStart(1, 300, 300);
  p.joystickMove(1, 300, 300);
  check('touch at centre = neutral (no fixed-centre offset)', p.getState().move.x === 0 && p.getState().move.y === 0);
}
// 6. Camera drag accumulates delta, drains on getState
{
  const p = new Touchpad();
  p.cameraStart(2, 500, 200);
  p.cameraMove(2, 600, 200);
  const s = p.getState();
  check('camera delta x = 0.5 (100px * 0.005)', eq(s.cameraDelta.x, 0.5), JSON.stringify(s.cameraDelta));
  check('camera delta drains after getState', p.getState().cameraDelta.x === 0);
}
// 7. Button press/release + one-shot queue drains
{
  const p = new Touchpad();
  p.buttonPress('jump', 3);
  check('button jump held', p.getState().held.jump === true);
  const s2 = p.getState();
  check('one-shot queue drains after getState', s2.pressed.length === 0, JSON.stringify(s2.pressed));
  p.buttonRelease('jump', 3);
  check('button jump released', p.getState().held.jump === undefined);
}
// 8. All four required actions exist
{
  const p = new Touchpad();
  for (const a of ['jump', 'interact', 'switch', 'menu']) p.buttonPress(a);
  const s = p.getState();
  check('all 4 actions press', ['jump', 'interact', 'switch', 'menu'].every((a) => s.pressed.includes(a)), JSON.stringify(s.pressed));
}
// 9. Hide/show toggle: all three modes
{
  const p = new Touchpad();
  check('default mode both', p.mode === 'both' && p.touchpadVisible && p.buttonsVisible);
  p.setMode('touchpad');
  check('touchpad-only: touchpad on, buttons off', p.touchpadVisible && !p.buttonsVisible);
  p.setMode('buttons');
  check('buttons-only: touchpad off, buttons on', !p.touchpadVisible && p.buttonsVisible);
  p.setMode('both');
  check('back to both', p.touchpadVisible && p.buttonsVisible);
  check('cycle both->touchpad', p.cycleMode() === 'touchpad');
  check('cycle touchpad->buttons', p.cycleMode() === 'buttons');
  check('cycle buttons->both', p.cycleMode() === 'both');
}
// 10. Hiding touchpad releases a held joystick (no latched stick)
{
  const p = new Touchpad();
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 160, 100);
  p.setMode('buttons');
  check('hide touchpad releases stick', p.getState().move.x === 0);
}
// 11. BOTH INPUTS AT ONCE: joystick + button + camera in the same frame
{
  const p = new Touchpad();
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 160, 100);
  p.cameraStart(2, 500, 200);
  p.cameraMove(2, 550, 200);
  p.buttonPress('jump', 3);
  const s = p.getState();
  check('both-at-once: move x=1', s.move.x === 1, JSON.stringify(s.move));
  check('both-at-once: camera delta > 0', s.cameraDelta.x > 0, JSON.stringify(s.cameraDelta));
  check('both-at-once: jump pressed', s.pressed.includes('jump'), JSON.stringify(s.pressed));
  check('both-at-once: jump held while stick held', s.held.jump === true);
}
// 12. Buttons work while touchpad is hidden (mode buttons), touchpad ignored
{
  const p = new Touchpad();
  p.setMode('buttons');
  check('joystick ignored when touchpad hidden', p.joystickStart(1, 100, 100) === false);
  p.buttonPress('switch', 4);
  check('button works when touchpad hidden', p.getState().pressed.includes('switch'));
}
// 13. Touchpad works while buttons are hidden (mode touchpad)
{
  const p = new Touchpad();
  p.setMode('touchpad');
  p.joystickStart(1, 100, 100);
  p.joystickMove(1, 160, 100);
  check('joystick works when buttons hidden', p.getState().move.x === 1);
}

console.log(`\n${pass} PASS, ${fail} FAIL`);
process.exit(fail ? 1 : 0);
