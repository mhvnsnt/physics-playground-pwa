import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const C = createRequire(import.meta.url)('../lab/core/capture.js');
test('degrades cleanly without MediaRecorder', () => {
  assert.equal(C.pickType(), null);
  assert.throws(() => C.start({}), /not supported/);
});
