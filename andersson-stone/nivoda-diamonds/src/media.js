// Only diamonds whose 360 video or photo actually loads are shown.
// Each stone's picture is checked once (HEAD request) and the answer remembered.
import { log } from './log.js';

const OK_FOR = 7 * 24 * 3600 * 1000;      // a working picture stays working
const MISSING_FOR = 12 * 3600 * 1000;     // pictures are sometimes added later
const ERROR_FOR = 10 * 60 * 1000;         // timeouts etc.: try again soon
const known = new Map();                  // url -> { ok, until }

let probe = async url => {
  const r = await fetch(url, { method: 'HEAD', signal: AbortSignal.timeout(5000) });
  return r.ok && /^image\//.test(r.headers.get('content-type') || 'image/');
};
export function setProbe(fn) { probe = fn; } // tests

async function works(url) {
  if (!url) return false;
  const k = known.get(url);
  if (k && k.until > Date.now()) return k.ok;
  let ok, ttl;
  try { ok = await probe(url); ttl = ok ? OK_FOR : MISSING_FOR; } catch { ok = false; ttl = ERROR_FOR; }
  known.set(url, { ok, until: Date.now() + ttl });
  if (known.size > 50000) known.delete(known.keys().next().value);
  return ok;
}

// Returns the stone ready to show (spin kept if its frames load, else the still photo), or null.
export async function withMedia(s) {
  if (s.spin && s.spin.base && await works(`${s.spin.base}/${s.spin.top || 0}.webp`)) return s;
  if (s.still && await works(s.still)) return { ...s, spin: null, image: s.still };
  return null;
}

// Pages through the supplier until `limit` stones with working pictures are found.
// Returns { items, next_offset, done }: next_offset is the supplier position to continue from.
export async function searchShown(search, f) {
  // Looks through up to MAX_SCAN stones, BATCH at a time (the supplier's maximum), to fill the list.
  const want = f.limit || 24, start = f.offset || 0, MAX_SCAN = 600, BATCH = 50;
  const items = [];
  let off = start, done = false, total = null, dropped = 0;
  for (let page = 0; off - start < MAX_SCAN && items.length < want && !done; page++) {
    const r = await search({ ...f, offset: off, limit: BATCH, count: page === 0 ? f.count : false });
    if (page === 0) total = r.total;
    const checked = await Promise.all(r.items.map(withMedia));
    let used = 0;
    for (const s of checked) {
      used++;
      if (s) items.push(s); else dropped++;
      if (items.length >= want) break;
    }
    off += used;
    if (r.items.length < BATCH && used >= r.items.length) done = true;
  }
  if (dropped) log('info', 'stones without pictures left out', { dropped, shown: items.length });
  return { total, items, next_offset: off, done };
}
