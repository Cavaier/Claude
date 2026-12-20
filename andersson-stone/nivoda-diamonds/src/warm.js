// Keeps ring-page searches ready so customers never wait on the supplier.
//
// - Every search answer is kept. A request is answered at once from what we have
//   (up to MAX_AGE old) and, if it is older than FRESH, refreshed in the background.
//   Slightly old lists are safe: /cart-line re-checks the stone live before it goes in the bag.
// - The searches the ring pages make by default (each shape x lab/natural x carat button)
//   are prepared at startup and refreshed every FRESH, plus any other search a customer
//   made in the last LEARN_FOR (e.g. "load more" pages, other settings).
import { log } from './log.js';

export const FRESH = 10 * 60 * 1000;          // refresh after 10 min
const MAX_AGE = 24 * 3600 * 1000;             // never serve older than this
const LEARN_FOR = 3 * 24 * 3600 * 1000;       // keep refreshing customer searches for 3 days
const MAX_KEYS = 600;
const CONCURRENCY = 2;

const store = new Map();     // key -> { at, value }
const inflight = new Map();  // key -> promise
const watch = new Map();     // key -> { f, asked, seed }
let fetcher = null;

export function setFetcher(fn) { fetcher = fn; }

function refresh(key, f) {
  if (inflight.has(key)) return inflight.get(key);
  const p = fetcher(f)
    .then(value => { store.set(key, { at: Date.now(), value }); return value; })
    .finally(() => inflight.delete(key));
  inflight.set(key, p);
  return p;
}

export async function search(f) {
  const key = JSON.stringify(f);
  const w = watch.get(key);
  if (w) w.asked = Date.now();
  else if (watch.size < MAX_KEYS) watch.set(key, { f, asked: Date.now(), seed: false });
  const hit = store.get(key);
  const age = hit ? Date.now() - hit.at : Infinity;
  if (age < MAX_AGE) {
    if (age > FRESH) refresh(key, f).catch(e => log('warn', 'background refresh failed', { error: e.message }));
    return hit.value;
  }
  return refresh(key, f);
}

export function seed(filters) {
  for (const f of filters) watch.set(JSON.stringify(f), { f, asked: Date.now(), seed: true });
}

let running = false;
export async function tick() {
  if (running || !fetcher) return;
  running = true;
  try {
    const now = Date.now();
    for (const [k, w] of watch) if (!w.seed && now - w.asked > LEARN_FOR) { watch.delete(k); store.delete(k); }
    const due = [...watch.entries()]
      .filter(([k]) => !inflight.has(k) && now - (store.get(k)?.at || 0) > FRESH - 60_000)
      .sort((a, b) => (store.get(a[0])?.at || 0) - (store.get(b[0])?.at || 0));
    let i = 0, ok = 0, bad = 0;
    await Promise.all(Array.from({ length: CONCURRENCY }, async () => {
      while (i < due.length) {
        const [k, w] = due[i++];
        try { await refresh(k, w.f); ok++; } catch { bad++; }
      }
    }));
    if (due.length) log('info', 'warm refresh', { refreshed: ok, failed: bad, watched: watch.size });
  } finally { running = false; }
}

export function stats() {
  const now = Date.now();
  let ready = 0;
  for (const k of watch.keys()) if (now - (store.get(k)?.at || 0) < MAX_AGE) ready++;
  return { watched: watch.size, ready, seeds: [...watch.values()].filter(w => w.seed).length };
}
