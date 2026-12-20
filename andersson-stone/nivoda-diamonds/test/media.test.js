import test from 'node:test';
import assert from 'node:assert/strict';
import { searchShown, setProbe, withMedia } from '../src/media.js';

// 50 stones on the supplier; every 3rd has no picture, every 5th has only a still photo
const all = Array.from({ length: 50 }, (_, i) => ({ id: 's' + i,
  spin: { base: 'https://img/' + i, top: 0 }, still: i % 5 === 0 ? 'https://img/still' + i + '.jpg' : null }));
setProbe(async u => {
  const m = u.match(/img\/(\d+)\/0\.webp/);
  if (m) return Number(m[1]) % 3 !== 0 && Number(m[1]) % 5 !== 0;
  return /still/.test(u);
});
const search = async f => ({ total: 50, items: all.slice(f.offset, f.offset + f.limit) });

test('only stones whose picture loads; paging continues where it stopped', async () => {
  const p1 = await searchShown(search, { limit: 20, offset: 0 });
  assert.equal(p1.items.length, 20);
  assert.ok(p1.items.every(s => s.spin || s.image));
  assert.ok(!p1.items.some(s => Number(s.id.slice(1)) % 3 === 0 && Number(s.id.slice(1)) % 5 !== 0)); // no-picture stones gone
  const still = p1.items.find(s => s.id === 's5');
  assert.equal(still.spin, null); assert.equal(still.image, 'https://img/still5.jpg');
  assert.equal(p1.done, false);
  const p2 = await searchShown(search, { limit: 20, offset: p1.next_offset });
  const ids = new Set([...p1.items, ...p2.items].map(s => s.id));
  assert.equal(ids.size, p1.items.length + p2.items.length); // no repeats
  assert.equal(p2.done, true);
  const shown = all.filter(s => { const i = Number(s.id.slice(1)); return i % 3 !== 0 || i % 5 === 0; }).length;
  assert.equal(ids.size, shown); // nothing skipped
});

test('a stone with neither picture is left out', async () => {
  assert.equal(await withMedia({ id: 'x', spin: { base: 'https://img/3', top: 0 }, still: null }), null);
});
