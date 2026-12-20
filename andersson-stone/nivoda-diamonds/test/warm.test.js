import test from 'node:test';
import assert from 'node:assert/strict';
import * as warm from '../src/warm.js';

test('prepared searches: answer at once, refresh in background, one supplier call at a time', async () => {
  let calls = 0, slow = null;
  warm.setFetcher(f => { calls++; return slow ? slow.then(() => ({ items: [calls] })) : Promise.resolve({ items: [calls] }); });
  const f = { shape: 'ROUND', n: Math.random() };
  warm.seed([f]);
  await warm.tick();                       // prepares the seed
  assert.equal(calls, 1);
  const t0 = Date.now();
  assert.deepEqual(await warm.search(f), { items: [1] }); // served from store, no new call
  assert.equal(calls, 1);
  assert.ok(Date.now() - t0 < 20);
  // two customers at once on a new search -> one supplier call
  const g = { shape: 'OVAL', n: Math.random() };
  let release; slow = new Promise(r => (release = r));
  const a = warm.search(g), b = warm.search(g);
  release();
  await Promise.all([a, b]);
  assert.equal(calls, 2);
  assert.ok(warm.stats().watched >= 2);
});
