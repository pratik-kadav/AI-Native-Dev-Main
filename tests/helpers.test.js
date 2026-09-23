import assert from 'assert';
import { escapeHTML, computeOccurrences, makeId } from '../static/helpers.js';

// escapeHTML tests
assert.strictEqual(escapeHTML('<script>'), '&lt;script&gt;');
assert.strictEqual(escapeHTML('&"\''), '&amp;&quot;&#039;');
assert.strictEqual(escapeHTML(123), '123');

// computeOccurrences tests
let dates = computeOccurrences('2026-06-20', 'daily', 3);
assert.deepStrictEqual(dates, ['2026-06-20', '2026-06-21', '2026-06-22']);

dates = computeOccurrences('2026-06-20', 'weekly', 2);
assert.deepStrictEqual(dates, ['2026-06-20', '2026-06-27']);

dates = computeOccurrences('', 'weekly', 2);
assert.deepStrictEqual(dates, []);

dates = computeOccurrences('invalid-date', 'weekly', 2);
assert.deepStrictEqual(dates, []);

// makeId test - pattern
const id = makeId();
assert.ok(/^demo_\d+_\d+$/.test(id));

console.log('helpers.test.js passed');
