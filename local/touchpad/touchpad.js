// Physique Lab — Touchpad Controls (own build, no game code copied)
// Pattern source, NOT a copy:
//   Western Heart game/js/input.js (Input Manager, SHA 99d3d35f, read
//   2026-11-02): nipplejs DYNAMIC joystick (stick appears at the touch
//   point, fixing the static-centre "any touch = down" bug), vector x
//   right-positive / y up-positive, axis deadzone 0.25, magnitude
//   deadzone 0.2, vertical snap |y| < 0.25 -> 0, horizontal-dominant
//   rule (|x| > |y| * 1.2 keeps a sideways push from crouching), and
//   .act-btn action buttons bound by touchstart/touchend + mouse.
//   This module re-implements those PATTERNS in vanilla Pointer Events
//   with no nipplejs dependency and no Western Heart code pasted in.
//   Western Heart's fighting-specific semantics (Tekken 1/2/3/4 limbs,
//   50 ms chords, tap-vs-hold sidestep/jump/crouch, Tekken-derived
//   fighter bodies) are deliberately NOT carried over: this touchpad
//   uses generic Physique Lab actions (jump / interact / switch /
//   menu) so it works for every model, not just a fighter.
// Industry-standard patterns used: twin-stick (left move, right
//   camera), nipplejs-style dynamic joystick, tap/press/hold buttons.
// No Prisma 3D code, no paid-game code, no commercial game assets.
//
// Layout (phone-first):
//   Left zone  = virtual joystick (move). Dynamic centre: wherever
//                the thumb lands in the left zone becomes the centre.
//   Right zone = camera / orbit drag. Drag right side = orbit camera.
//   Buttons    = bottom-right cluster: jump, interact, switch
//                character, menu. Buttons are separate pointer targets.
// Visibility (Jay's requirement):
//   (a) both:          buttons visible + touchpad active
//   (b) touchpad-only: buttons hidden  + touchpad active
//   (c) buttons-only:  touchpad hidden + buttons active
//   Both inputs are active AT ONCE in mode (a): joystick, camera and
//   buttons each track their own pointerId, so holding the joystick
//   while pressing a button works in the same frame. There is no mode
//   lockout: hiding the buttons does NOT disable the touchpad, and
//   hiding the touchpad does NOT disable the buttons (buttons still
//   work in mode (c); joystick/camera are simply not shown/tracked).
//   The toggle itself is a small always-visible UI button, so the user
//   can never hide everything with no way back.
//
// This core class is DOM-free so it can be Node-tested. attachTouchpad()
// at the bottom is the optional DOM binding for a real page.

export const JOYSTICK_RADIUS = 60; // px, nipplejs size 120 / 2
export const AXIS_DEADZONE = 0.25; // WH pattern
export const MAGNITUDE_DEADZONE = 0.2; // WH pattern
export const VERTICAL_SNAP = 0.25; // WH pattern: |y| < 0.25 -> 0
export const HORIZONTAL_FACTOR = 1.2; // WH pattern
export const CAMERA_SENSITIVITY = 0.005; // radians per px, own value

export const ACTIONS = ['jump', 'interact', 'switch', 'menu'];

export class Touchpad {
  constructor() {
    this.mode = 'both'; // 'both' | 'touchpad' | 'buttons'
    this.touchpadVisible = true;
    this.buttonsVisible = true;
    // Joystick state
    this.joyPointerId = null;
    this.joyCenter = { x: 0, y: 0 };
    this.move = { x: 0, y: 0 };
    // Camera state (accumulated per frame, consumed by getState)
    this.camPointerId = null;
    this.camLast = { x: 0, y: 0 };
    this.cameraDelta = { x: 0, y: 0 };
    // Buttons: held set + one-shot queue
    this.held = {}; // action -> true while held
    this._queue = []; // one-shot presses, drained by consume()
    this._buttonPointers = new Map(); // pointerId -> action
  }

  // --- Visibility -------------------------------------------------
  setMode(mode) {
    if (!['both', 'touchpad', 'buttons'].includes(mode)) {
      throw new Error('unknown touchpad mode: ' + mode);
    }
    this.mode = mode;
    if (mode === 'both') {
      this.touchpadVisible = true; this.buttonsVisible = true;
    } else if (mode === 'touchpad') {
      this.touchpadVisible = true; this.buttonsVisible = false;
    } else {
      this.touchpadVisible = false; this.buttonsVisible = true;
    }
    // Hiding the touchpad releases a held joystick (no latched stick).
    if (!this.touchpadVisible) this._releaseJoystick();
    return this.mode;
  }
  cycleMode() {
    const order = ['both', 'touchpad', 'buttons'];
    return this.setMode(order[(order.indexOf(this.mode) + 1) % order.length]);
  }
  setVisibility({ touchpad, buttons }) {
    if (typeof touchpad === 'boolean') this.touchpadVisible = touchpad;
    if (typeof buttons === 'boolean') this.buttonsVisible = buttons;
    if (!this.touchpadVisible) this._releaseJoystick();
    this.mode = this.touchpadVisible && this.buttonsVisible ? 'both'
      : this.touchpadVisible ? 'touchpad' : 'buttons';
    return { touchpad: this.touchpadVisible, buttons: this.buttonsVisible };
  }

  // --- Joystick (left zone, dynamic centre) -----------------------
  joystickStart(pointerId, x, y) {
    if (!this.touchpadVisible) return false;
    if (this.joyPointerId !== null) return false; // one stick at a time
    this.joyPointerId = pointerId;
    this.joyCenter = { x, y }; // dynamic centre = touch point (WH fix)
    this.move = { x: 0, y: 0 };
    return true;
  }
  joystickMove(pointerId, x, y) {
    if (pointerId !== this.joyPointerId) return false;
    let dx = (x - this.joyCenter.x) / JOYSTICK_RADIUS;
    let dy = (y - this.joyCenter.y) / JOYSTICK_RADIUS;
    const dist = Math.hypot(dx, dy);
    if (dist > 1) { dx /= dist; dy /= dist; } // clamp to unit circle
    // Screen y is down-positive; convert to up-positive like WH/nipplejs.
    const yUp = -dy;
    const magnitude = Math.hypot(dx, yUp);
    if (magnitude < MAGNITUDE_DEADZONE) { this.move = { x: 0, y: 0 }; return true; }
    const snappedY = Math.abs(yUp) < VERTICAL_SNAP ? 0 : yUp;
    const horizontalDominant = Math.abs(dx) > Math.abs(snappedY) * HORIZONTAL_FACTOR;
    const outY = horizontalDominant ? 0 : snappedY;
    this.move = {
      x: Math.abs(dx) > AXIS_DEADZONE ? Math.max(-1, Math.min(1, dx)) : 0,
      y: outY,
    };
    return true;
  }
  joystickEnd(pointerId) {
    if (pointerId !== this.joyPointerId) return false;
    this._releaseJoystick();
    return true;
  }
  _releaseJoystick() {
    this.joyPointerId = null;
    this.move = { x: 0, y: 0 };
  }

  // --- Camera / orbit (right zone drag) ---------------------------
  cameraStart(pointerId, x, y) {
    if (!this.touchpadVisible) return false;
    if (this.camPointerId !== null) return false;
    this.camPointerId = pointerId;
    this.camLast = { x, y };
    return true;
  }
  cameraMove(pointerId, x, y) {
    if (pointerId !== this.camPointerId) return false;
    this.cameraDelta.x += (x - this.camLast.x) * CAMERA_SENSITIVITY;
    this.cameraDelta.y += (y - this.camLast.y) * CAMERA_SENSITIVITY;
    this.camLast = { x, y };
    return true;
  }
  cameraEnd(pointerId) {
    if (pointerId !== this.camPointerId) return false;
    this.camPointerId = null;
    return true;
  }

  // --- Action buttons ---------------------------------------------
  buttonPress(action, pointerId = null) {
    if (!ACTIONS.includes(action)) throw new Error('unknown action: ' + action);
    // Buttons work even when hidden? No: hidden buttons cannot be
    // pressed on screen, but a physical/keyboard equivalent still can.
    // In this core, press is honoured regardless of visibility so the
    // DOM layer decides what is shown; the DOM layer never binds a
    // hidden button. The both-inputs-at-once rule is what matters here:
    // a button press never cancels the joystick or camera.
    this.held[action] = true;
    this._queue.push(action);
    if (pointerId !== null) this._buttonPointers.set(pointerId, action);
    return true;
  }
  buttonRelease(action, pointerId = null) {
    if (pointerId !== null) {
      const mapped = this._buttonPointers.get(pointerId);
      if (mapped) { delete this.held[mapped]; this._buttonPointers.delete(pointerId); }
    }
    if (action) delete this.held[action];
    return true;
  }

  // --- Frame state --------------------------------------------------
  // Returns a snapshot and drains the one-shot queue + camera delta,
  // like WH InputManager.consume(). Joystick + held buttons persist.
  getState() {
    const state = {
      mode: this.mode,
      touchpadVisible: this.touchpadVisible,
      buttonsVisible: this.buttonsVisible,
      move: { ...this.move },
      cameraDelta: { ...this.cameraDelta },
      pressed: this._queue.slice(),
      held: { ...this.held },
    };
    this._queue.length = 0;
    this.cameraDelta = { x: 0, y: 0 };
    return state;
  }
  consume() { return this.getState(); }
  reset() {
    this.joyPointerId = null; this.camPointerId = null;
    this.move = { x: 0, y: 0 }; this.cameraDelta = { x: 0, y: 0 };
    this.held = {}; this._queue.length = 0; this._buttonPointers.clear();
  }
}

// --- Optional DOM binding (browser only, not used by Node tests) ---
// root must contain: [data-zone="left"], [data-zone="right"],
// [data-btn="jump|interact|switch|menu"], [data-toggle="touchpad"].
// Visibility toggles add/remove a .hidden class; the toggle button
// itself is never hidden. Pointer Events (not nipplejs) are used.
export function attachTouchpad(root, pad = new Touchpad()) {
  if (typeof document === 'undefined') return pad;
  const left = root.querySelector('[data-zone="left"]');
  const right = root.querySelector('[data-zone="right"]');
  const applyVisibility = () => {
    root.querySelectorAll('[data-zone], [data-btn]').forEach((el) => {
      const isBtn = el.hasAttribute('data-btn');
      const show = isBtn ? pad.buttonsVisible : pad.touchpadVisible;
      el.classList.toggle('hidden', !show);
    });
  };
  if (left) {
    left.addEventListener('pointerdown', (e) => {
      if (pad.joystickStart(e.pointerId, e.clientX, e.clientY)) left.setPointerCapture(e.pointerId);
    });
    left.addEventListener('pointermove', (e) => pad.joystickMove(e.pointerId, e.clientX, e.clientY));
    left.addEventListener('pointerup', (e) => pad.joystickEnd(e.pointerId));
    left.addEventListener('pointercancel', (e) => pad.joystickEnd(e.pointerId));
  }
  if (right) {
    right.addEventListener('pointerdown', (e) => {
      if (pad.cameraStart(e.pointerId, e.clientX, e.clientY)) right.setPointerCapture(e.pointerId);
    });
    right.addEventListener('pointermove', (e) => pad.cameraMove(e.pointerId, e.clientX, e.clientY));
    right.addEventListener('pointerup', (e) => pad.cameraEnd(e.pointerId));
    right.addEventListener('pointercancel', (e) => pad.cameraEnd(e.pointerId));
  }
  root.querySelectorAll('[data-btn]').forEach((btn) => {
    const action = btn.dataset.btn;
    btn.addEventListener('pointerdown', (e) => { e.preventDefault(); pad.buttonPress(action, e.pointerId); });
    const rel = (e) => pad.buttonRelease(action, e.pointerId);
    btn.addEventListener('pointerup', rel);
    btn.addEventListener('pointercancel', rel);
    btn.addEventListener('pointerleave', rel);
  });
  root.querySelectorAll('[data-toggle="touchpad"]').forEach((btn) => {
    btn.addEventListener('click', () => { pad.cycleMode(); applyVisibility(); });
  });
  // Safety: a lost pointer (tab switch) must never leave a latched stick.
  if (typeof window !== 'undefined') {
    window.addEventListener('blur', () => pad.reset());
  }
  applyVisibility();
  return pad;
}
