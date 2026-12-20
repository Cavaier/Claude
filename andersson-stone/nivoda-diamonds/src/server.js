import http from 'node:http';
import fs from 'node:fs';
import { config } from './config.js';
import { log, alert } from './log.js';
import * as nivoda from './nivoda.js';
import * as shopify from './shopify.js';
import { getRates } from './rates.js';
import { retailUsd, toShopCurrency } from './pricing.js';
import { processPaidOrder, reconcile } from './orders.js';
import * as warm from './warm.js';
import { searchShown } from './media.js';

// ---------- helpers ----------
function send(res, status, body, headers = {}) {
  res.writeHead(status, { 'Content-Type': 'application/json', ...headers });
  res.end(JSON.stringify(body));
}
function cors(req) {
  const o = req.headers.origin;
  if (!o || !config.allowedOrigins.includes(o)) return {};
  return { 'Access-Control-Allow-Origin': o, 'Vary': 'Origin', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' };
}
function readBody(req, max = 2_000_000) {
  return new Promise((resolve, reject) => {
    const chunks = []; let n = 0;
    req.on('data', c => { n += c.length; if (n > max) { reject(new Error('too large')); req.destroy(); } else chunks.push(c); });
    req.on('end', () => resolve(Buffer.concat(chunks)));
    req.on('error', reject);
  });
}
const list = v => (v ? String(v).split(',').map(s => s.trim()).filter(Boolean) : undefined);
const num = v => (v == null || v === '' || isNaN(Number(v)) ? undefined : Number(v));
function isAdmin(req) { return config.adminKey && req.headers['x-admin-key'] === config.adminKey; }

// Public view of a stone: retail prices only, never our cost.
async function publicStone(s) {
  const rates = await getRates();
  const usd = retailUsd(s.cost_cents, s.lab);
  const { cost_cents, offer_id, ...rest } = s;
  return { ...rest, price_usd: usd, price: toShopCurrency(usd, rates, config.shopify.shopCurrency), currency: config.shopify.shopCurrency };
}

function filters(p) {
  return {
    lab: p.get('lab') !== '0', shapes: list(p.get('shape')), caratMin: num(p.get('carat_min')), caratMax: num(p.get('carat_max')),
    colors: list(p.get('color')), clarities: list(p.get('clarity')), cuts: list(p.get('cut')), labs: list(p.get('cert')),
    hasImage: p.get('image') === '1', hasVideo: p.get('video') === '1', hasMedia: p.get('media') === '1',
    sort: p.get('sort'), dir: p.get('dir'), limit: num(p.get('limit')), offset: num(p.get('offset')), count: p.get('count') !== '0',
  };
}

// The searches a ring page sends by default, built exactly as the theme's as-ring.js query() does
// (carat range 0.5-5 on all rings; default colour/clarity/certificate settings).
function ringPageQueries() {
  const shapes = ['ROUND', 'OVAL', 'PEAR', 'EMERALD', 'MARQUISE', 'PRINCESS', 'CUSHION', 'RADIANT', 'ASSCHER', 'HEART'];
  const steps = [0.5, 1, 1.5, 2, 3, 5], out = [];
  for (const shape of shapes) for (const lab of [1, 0]) for (const ct of ['all', 0.5, 1, 1.5, 2, 3]) {
    let from = 0.5, to = 5;
    if (ct !== 'all') { const b = steps.filter(x => x > ct)[0] || to; from = Math.max(from, ct); to = Math.min(to, b - 0.01); }
    const q = { lab, shape, carat_min: from, carat_max: to, color: 'D,E,F,G,H', clarity: 'FL,IF,VVS1,VVS2,VS1,VS2',
      cert: lab ? 'IGI' : 'GIA,IGI', video: 1, sort: 'price', dir: 'asc', limit: 20, count: 0, offset: 0 };
    out.push(new URLSearchParams(Object.entries(q).map(([k, v]) => [k, String(v)])));
  }
  return out.map(filters);
}

warm.setFetcher(f => searchShown(nivoda.search, f)); // only stones whose video/photo loads
if (process.env.WARM !== '0') warm.seed(ringPageQueries());


// ---------- routes ----------
async function route(req, res, url) {
  const h = cors(req);
  if (req.method === 'OPTIONS') return send(res, 204, {}, h);

  // internal test page: admin key in the link (?key=...)
  if (req.method === 'GET' && url.pathname === '/try' && config.adminKey && url.searchParams.get('key') === config.adminKey) {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    return res.end(fs.readFileSync(new URL('../public/try.html', import.meta.url)));
  }

  if (url.pathname === '/health') {
    if (!isAdmin(req) && url.searchParams.get('key') !== config.adminKey) return send(res, 200, { ok: true });
    return send(res, 200, { ok: true, supplier_env: config.nivoda.env, shop_connected: config.shopify.configured,
      ordering_enabled: config.nivoda.orderingEnabled, destination_set: !!config.nivoda.destinationId, searches: warm.stats() });
  }

  // GET /diamonds?lab=1&shape=ROUND,OVAL&carat_min=1&carat_max=1.5&color=D,E&clarity=VS1&cut=EX&cert=IGI,GIA&sort=price&dir=asc&limit=24&offset=0
  if (req.method === 'GET' && url.pathname === '/diamonds') {
    const r = await warm.search(filters(url.searchParams));
    const items = await Promise.all(r.items.map(publicStone));
    return send(res, 200, { total: r.total, items, next_offset: r.next_offset, done: r.done }, { ...h, 'Cache-Control': 'public, max-age=60' });
  }

  // GET /diamonds/<uuid>: live, includes availability
  const m = url.pathname.match(/^\/diamonds\/([0-9a-f-]{36})$/);
  if (req.method === 'GET' && m) {
    const s = await nivoda.getDiamond(m[1]);
    if (!s) return send(res, 404, { error: 'not found' }, h);
    return send(res, 200, await publicStone(s), h);
  }

  // GET /setting-prices/<product id> -> { currency, prices: { <variant id>: <shop-currency price> } }
  const sp = url.pathname.match(/^\/setting-prices\/(\d+)$/);
  if (req.method === 'GET' && sp) {
    if (!config.shopify.configured) return send(res, 503, { error: 'shop not connected' }, h);
    const prices = await shopify.settingPrices(sp[1]);
    if (!prices) return send(res, 404, { error: 'not found' }, h);
    return send(res, 200, { currency: config.shopify.shopCurrency, prices }, { ...h, 'Cache-Control': 'public, max-age=300' });
  }

  // POST /cart-line {diamond_id} -> { variant_id, price } to add to the Shopify cart next to the setting
  if (req.method === 'POST' && url.pathname === '/cart-line') {
    if (!config.shopify.configured) return send(res, 503, { error: 'shop not connected' }, h);
    const body = JSON.parse((await readBody(req, 10_000)).toString() || '{}');
    if (!/^[0-9a-f-]{36}$/.test(body.diamond_id || '')) return send(res, 400, { error: 'diamond_id required' }, h);
    const s = await nivoda.getDiamond(body.diamond_id);
    if (!s || !s.available) return send(res, 409, { error: 'unavailable' }, h);
    const pub = await publicStone(s);
    const gid = await shopify.ensureDiamondVariant(s, pub.price.toFixed(2));
    return send(res, 200, { variant_id: Number(gid.split('/').pop()), price: pub.price, currency: pub.currency, stone: pub }, h);
  }

  // Shopify webhook: orders/paid
  if (req.method === 'POST' && url.pathname === '/webhooks/orders-paid') {
    const raw = await readBody(req);
    if (!shopify.verifyWebhook(raw, req.headers['x-shopify-hmac-sha256'])) return send(res, 401, { error: 'bad signature' });
    const order = JSON.parse(raw.toString());
    send(res, 200, { received: true }); // answer fast; Shopify retries on slow/failed responses
    const lines = (order.line_items || []).map(l => ({ sku: l.sku, quantity: l.quantity }));
    processPaidOrder(order.admin_graphql_api_id, lines)
      .then(r => log('info', 'orders/paid handled', r))
      .catch(e => alert(`orders/paid failed for ${order.name}`, { error: e.message }));
    return;
  }

  // ---------- admin (header x-admin-key) ----------
  if (url.pathname.startsWith('/admin/')) {
    if (!isAdmin(req)) return send(res, 401, { error: 'admin key required' });
    if (url.pathname === '/admin/locations') return send(res, 200, await nivoda.locations());
    if (url.pathname === '/admin/scopes') return send(res, 200, await shopify.accessScopes());
    if (url.pathname === '/admin/reconcile' && req.method === 'POST') return send(res, 200, await reconcile(num(url.searchParams.get('days')) || 14));
    if (url.pathname === '/admin/cleanup' && req.method === 'POST')
      return send(res, 200, await shopify.cleanupVariants(num(url.searchParams.get('days')) || 30, url.searchParams.get('dry') === '1'));
    const om = url.pathname.match(/^\/admin\/nivoda-order\/([0-9a-f-]{36})$/);
    if (om) return send(res, 200, await nivoda.getOrder(om[1]));
  }

  send(res, 404, { error: 'not found' }, h);
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  try { await route(req, res, url); }
  catch (e) {
    log('error', 'request failed', { path: url.pathname, error: e.message });
    if (!res.headersSent) send(res, 502, { error: 'upstream error' }, cors(req));
  }
});

server.listen(config.port, () => log('info', 'listening', { port: config.port, nivoda_env: config.nivoda.env, shopify: config.shopify.configured }));

// ---------- background safety nets (only once the shop is connected) ----------
// keep ring-page searches ready (first round right after start, then every minute checks what is due)
if (process.env.WARM !== '0') {
  setTimeout(() => warm.tick().catch(() => {}), 2000);
  setInterval(() => warm.tick().catch(e => log('warn', 'warm tick failed', { error: e.message })), 60_000);
}

if (config.shopify.configured) {
  const every = (ms, fn) => setInterval(() => fn().catch(e => alert('background job failed', { error: e.message })), ms);
  every(6 * 3600 * 1000, () => reconcile(14));             // missed webhooks
  every(24 * 3600 * 1000, () => shopify.cleanupVariants(30)); // unbought stones
}
