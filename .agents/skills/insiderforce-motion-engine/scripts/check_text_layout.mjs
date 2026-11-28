/** Geometry regressions; no dependencies beyond the Node runtime bundled with this project. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {stripTypeScriptTypes} from 'node:module';
import assert from 'node:assert/strict';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..');
const source = stripTypeScriptTypes(fs.readFileSync(path.join(root, 'remotion-test-v2/src/TextLayout.ts'), 'utf8'));
const {layoutWords} = await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}`);
// Inject diverse deterministic metrics to isolate geometry from Chromium/font availability.
// Encoded-render QA must independently verify actual loaded-font measurements and appearance.
const measure = (word, size) => word.text.length * size * .6;
const words = [
  {text: 'Large', startFrame: 0, size: 210},
  {text: 'mixed', startFrame: 10, size: 55, highlightPill: true},
  {text: 'emphasis', startFrame: 20, size: 110, highlightSweep: true},
  {text: 'later', startFrame: 35, size: 90, lineBreakAfter: true},
  {text: 'unbreakable'.repeat(10), startFrame: 45, size: 220},
];
for (const mode of ['reflow', 'reserved']) for (let frame = -1; frame <= 80; frame++) {
  const options = {frame, maxWidth: 890, baseSize: 64, mode, measure};
  const result = layoutWords(words, options);
  assert(Number.isFinite(result.totalHeight) && result.totalHeight >= 0);
  for (const row of result.rows) {
    assert(row.width <= 890.00001 && row.scale > 0 && row.scale <= 1);
    for (const slot of row.slots) {
      assert(slot.width >= 0 && slot.gap >= 0);
      if (slot.word.highlightPill || slot.word.highlightSweep) assert.equal(slot.rawWidth, measure(slot.word, slot.size) + 28);
    }
  }
  assert.deepEqual(result, layoutWords(words, options));
}
const before = layoutWords(words, {frame: -1, maxWidth: 890, baseSize: 64, mode: 'reflow', measure});
assert.equal(before.totalHeight, 0);
assert(before.rows.every((row) => row.width === 0));
const grow = (frame) => layoutWords([{text: 'one', startFrame: 0}, {text: 'two', startFrame: 10}],
  {frame, maxWidth: 890, baseSize: 100, mode: 'reflow', measure}).rows[0].width;
assert.equal(grow(9), 180);
assert(grow(10) < grow(11) && grow(11) < grow(15));
assert.throws(() => layoutWords(words, {frame: 1, maxWidth: 0, baseSize: 64, measure}));
console.log('PASS: 164 layouts; mixed sizes/pills, wrapping, oversized tokens, deterministic seek, smooth phrase growth.');
