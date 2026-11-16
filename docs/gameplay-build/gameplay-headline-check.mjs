// Headed gameplay proof — SKELETON for the parent browser task.
// NOT RUN in the gameplay-build job (no live browser in a generic
// subagent). The parent runs this with Playwright, phone viewport,
// fresh context, and attaches JSON + screenshots. Any failed step
// must exit non-zero; a partial pass is not a pass.
const STEPS = [
  'cache-version', 'world-renders', 'neighbour-switch', 'building-pushout',
  'poke-haptic', 'idle-alive', 'select-preview', 'save-load',
  'world-life', 'senses-off-switch',
];
console.log(JSON.stringify({ status: 'NOT-RUN', reason: 'no-live-browser-in-subagent',
  steps: STEPS, viewport: 'Pixel 7 412x915 or iPhone 14 390x844, fresh context',
  note: 'Parent browser task: implement each step against the live site, screenshot/video per step, exit non-zero on any failure.' }, null, 1));
