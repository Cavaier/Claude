import { config } from './config.js';
import { log } from './log.js';

let token = { value: null, at: 0 };
let pending = null; // one login at a time

async function post(query, variables, auth = true) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) headers.Authorization = 'Bearer ' + await getToken();
  const r = await fetch(config.nivoda.url, { method: 'POST', headers, body: JSON.stringify({ query, variables }) });
  const body = await r.json().catch(() => ({}));
  if (!r.ok || body.errors) {
    const msg = (body.errors || []).map(e => e.message).join('; ') || `HTTP ${r.status}`;
    const err = new Error('Nivoda: ' + msg);
    err.status = r.status;
    throw err;
  }
  return body.data;
}

async function getToken() {
  // Tokens last 24 h; renew after 6 h.
  if (token.value && Date.now() - token.at < 6 * 3600 * 1000) return token.value;
  if (pending) return pending;
  pending = login().finally(() => { pending = null; });
  return pending;
}

async function login() {
  const d = await post(
    `query($u:String!,$p:String!){ authenticate { username_and_password(username:$u, password:$p) { token } } }`,
    { u: config.nivoda.username, p: config.nivoda.password }, false);
  token = { value: d.authenticate.username_and_password.token, at: Date.now() };
  log('info', 'nivoda token renewed', { env: config.nivoda.env });
  return token.value;
}

export async function call(query, variables) {
  try { return await post(query, variables); }
  catch (e) {
    if (e.status === 401 || /auth|token/i.test(e.message)) { token.value = null; return post(query, variables); }
    throw e;
  }
}

const ITEM = `id price diamond {
  id availability image video
  v360 { frame_count url top_index }
  delivery_time { min_business_days max_business_days }
  certificate { lab certNumber shape carats color f_color f_intensity f_overtone clarity cut polish symmetry floInt labgrown
    length width depth depthPercentage table pdfUrl v360 { frame_count url top_index } }
}`;

// 360° frames: the same image host the Nivoda Shopify app uses (frames at <base>/<n>.webp)
const pct = v => (v == null || v === '' || isNaN(parseFloat(v)) ? null : `${Math.round(parseFloat(v) * 10) / 10}%`);
const FRAMES_HOST = 'https://assets-images.pixorac.com/';
function v360(d, c) {
  const v = d.v360 || c.v360;
  if (!v || !v.url || !v.frame_count) return null;
  const key = String(v.url).split('?')[0].split('/').filter(Boolean).pop();
  if (!key) return null;
  return { frames: v.frame_count, top: Number(v.top_index) || 0, base: FRAMES_HOST + key };
}

// Nothing that names the supplier may reach the storefront: their own image/PDF hosts are dropped.
const SUPPLIER_HOST = /nivoda/i;
const safe = u => (u && !SUPPLIER_HOST.test(u) ? u : null);

export function normalize(item) {
  const d = item.diamond, c = d.certificate || {};
  const spin = v360(d, c);
  const fancy = c.f_color ? [c.f_intensity, c.f_overtone, c.f_color].filter(Boolean).join(' ') : null;
  const L = parseFloat(c.length), W = parseFloat(c.width);
  return {
    id: d.id,                 // Nivoda diamond id (uuid)
    offer_id: item.id,        // what create_order needs ("DIAMOND/<uuid>")
    cost_cents: item.price,   // Nivoda price to us, USD cents
    available: d.availability === 'AVAILABLE',
    lab: !!c.labgrown,
    shape: c.shape, carat: c.carats, color: fancy || c.color, clarity: c.clarity,
    cut: c.cut, polish: c.polish, symmetry: c.symmetry, fluorescence: c.floInt,
    certificate: { lab: c.lab, number: c.certNumber, pdf: safe(c.pdfUrl) },
    measurements: [c.length, c.width, c.depth].filter(Boolean).join(' x '),
    ratio: L > 0 && W > 0 ? (Math.max(L, W) / Math.min(L, W)).toFixed(2) : null,
    table: pct(c.table), depth: pct(c.depthPercentage),
    spin,                       // { frames, top, base } or null
    image: spin ? `${spin.base}/${spin.top}.webp` : safe(d.image),
    still: safe(d.image), video: safe(d.video),
    delivery_days: d.delivery_time ? [d.delivery_time.min_business_days, d.delivery_time.max_business_days] : null,
  };
}

const SORTS = new Set(['price', 'size', 'color', 'clarity', 'cut', 'createdAt']);

export async function search(f = {}) {
  const query = { labgrown: !!f.lab };
  if (f.shapes?.length) query.shapes = f.shapes.map(s => String(s).toUpperCase());
  if (f.caratMin != null || f.caratMax != null) query.sizes = [{ from: f.caratMin ?? 0, to: f.caratMax ?? 100 }];
  if (f.colors?.length) query.color = f.colors;
  if (f.clarities?.length) query.clarity = f.clarities;
  if (f.cuts?.length) query.cut = f.cuts;
  if (f.labs?.length) query.certificate_lab = f.labs;
  if (f.hasImage) query.has_image = true;
  if (f.hasVideo) query.has_v360 = true;
  if (f.hasMedia) query.has_image = true;
  const order = { type: SORTS.has(f.sort) ? f.sort : 'price', direction: f.dir === 'desc' ? 'DESC' : 'ASC' };
  const limit = Math.min(Math.max(Number(f.limit) || 24, 1), 50);
  const offset = Math.max(Number(f.offset) || 0, 0);
  const [list, count] = await Promise.all([
    call(`query($q:DiamondQuery,$o:DiamondOrder,$l:Int,$off:Int){ diamonds_by_query(query:$q, order:$o, limit:$l, offset:$off){ items { ${ITEM} } } }`,
      { q: query, o: order, l: limit, off: offset }),
    f.count === false ? null : call(`query($q:DiamondQuery){ diamonds_by_query_count(query:$q) }`, { q: query }),
  ]);
  return { total: count ? count.diamonds_by_query_count : null, items: list.diamonds_by_query.items.map(normalize) };
}

export async function getDiamond(id) {
  const d = await call(`query($id:ID!){ get_diamond_by_id(diamond_id:$id){ ${ITEM} } }`, { id });
  return d.get_diamond_by_id ? normalize(d.get_diamond_by_id) : null;
}

// Places the order. Returns Nivoda's order id.
export async function createOrder({ offerId, orderNumber, comment }) {
  const item = { offerId, customer_order_number: orderNumber, customer_comment: comment, return_option: false };
  if (config.nivoda.destinationId) item.destinationId = config.nivoda.destinationId;
  const d = await call(`mutation($items:[OrderItemInput!]!){ create_order(items:$items) }`, { items: [item] });
  return d.create_order;
}

// Reserves a stone without buying it. Returns { id, until (ms) }; throws if the supplier refuses.
export async function createHold(diamondId) {
  const d = await call(`mutation($id:ID!){ create_hold(ProductId:$id, ProductType:Diamond){ id denied until } }`, { id: diamondId });
  const h = d.create_hold;
  if (!h || !h.id || h.denied) throw new Error('hold refused' + (h && h.denied ? ' (denied)' : ''));
  const u = Number(h.until);
  return { id: h.id, until: u > 1e12 ? u : u * 1000 };
}

export async function cancelHold(holdId) {
  const d = await call(`mutation($id:ID!){ cancel_hold(hold_id:$id){ id } }`, { id: holdId });
  return d.cancel_hold;
}

export async function getOrder(id) {
  const d = await call(`query($id:ID!){ order_by_id(id:$id){ id order_date items { id order_number status customer_price diamond { id } destination { name city country } } } }`, { id });
  return d.order_by_id;
}

// The account's delivery addresses (to find the Hong Kong office id).
export async function locations() {
  const d = await post(
    `query($u:String!,$p:String!){ authenticate { username_and_password(username:$u, password:$p) { user { default_location { location { id name city country } } company { locations { id name address1 city country } } } } } }`,
    { u: config.nivoda.username, p: config.nivoda.password }, false);
  const u = d.authenticate.username_and_password.user;
  return { default: u.default_location?.location || null, all: u.company?.locations || [] };
}
