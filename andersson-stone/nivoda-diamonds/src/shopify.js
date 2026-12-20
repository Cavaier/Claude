import crypto from 'node:crypto';
import { config } from './config.js';
import { log } from './log.js';

const S = config.shopify;
let token = { value: null, at: 0 };

async function getToken() {
  if (token.value && Date.now() - token.at < 12 * 3600 * 1000) return token.value;
  const r = await fetch(`${S.baseUrl}/admin/oauth/access_token`, {
    method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ grant_type: 'client_credentials', client_id: S.clientId, client_secret: S.clientSecret }),
  });
  if (!r.ok) throw new Error(`Shopify token: HTTP ${r.status}`);
  token = { value: (await r.json()).access_token, at: Date.now() };
  return token.value;
}

export async function gql(query, variables = {}) {
  for (let i = 0; i < 4; i++) {
    const r = await fetch(`${S.baseUrl}/admin/api/${S.apiVersion}/graphql.json`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': await getToken() },
      body: JSON.stringify({ query, variables }),
    });
    if (r.status === 401) { token.value = null; continue; }
    const body = await r.json();
    if (body.errors?.some(e => e.extensions?.code === 'THROTTLED')) { await new Promise(s => setTimeout(s, 2000)); continue; }
    if (body.errors) throw new Error('Shopify: ' + JSON.stringify(body.errors).slice(0, 500));
    return body.data;
  }
  throw new Error('Shopify: gave up after retries');
}

function userErrors(payload, what) {
  const errs = payload?.userErrors || [];
  if (errs.length) throw new Error(`${what}: ${errs.map(e => e.message).join('; ')}`);
}

// ---------- the one hidden "Centre diamond" product ----------
const HANDLE = 'centre-diamond';
// Neutral on purpose: SKUs show in the storefront's cart JSON, and the supplier's name must never appear there.
export const SKU_PREFIX = 'AS-STONE-';
let productId = null;

async function onlineStorePublication() {
  const d = await gql(`{ publications(first: 20) { nodes { id name } } }`);
  return d.publications.nodes.find(p => p.name === 'Online Store')?.id;
}

async function findProduct() {
  if (productId) return productId;
  const d = await gql(`query($h:String!){ productByHandle(handle:$h){ id } }`, { h: HANDLE });
  productId = d.productByHandle?.id || null;
  return productId;
}

// Creates the product with its first stone as the first variant.
async function createProduct(v) {
  const d = await gql(`mutation($p:ProductCreateInput!){ productCreate(product:$p){ product { id variants(first:1){ nodes { id } } } userErrors { message } } }`, {
    p: {
      title: 'Centre diamond', handle: HANDLE, productType: 'diamond', vendor: 'Andersson Stone',
      status: 'ACTIVE', tags: ['centre-stone'],
      descriptionHtml: '<p>The centre diamond for your ring.</p>',
      productOptions: [{ name: 'Stone', values: [{ name: v.title }] }],
      metafields: [{ namespace: 'seo', key: 'hidden', type: 'number_integer', value: '1' }],
    },
  });
  userErrors(d.productCreate, 'productCreate');
  const p = d.productCreate.product;
  productId = p.id;
  const pub = await onlineStorePublication();
  if (pub) {
    const r = await gql(`mutation($id:ID!,$pub:ID!){ publishablePublish(id:$id, input:[{publicationId:$pub}]){ userErrors { message } } }`, { id: p.id, pub });
    userErrors(r.publishablePublish, 'publish');
  } else log('warn', 'Online Store publication not found; product not published');
  const vid = p.variants.nodes[0].id;
  const u = await gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){ userErrors { message } } }`, {
    p: p.id, v: [{ id: vid, price: v.price, taxable: true, inventoryPolicy: 'CONTINUE', inventoryItem: { sku: v.sku, tracked: false, requiresShipping: true } }],
  });
  userErrors(u.productVariantsBulkUpdate, 'first variant');
  log('info', 'created Centre diamond product', { productId: p.id });
  return vid;
}

async function findVariant(sku) {
  const d = await gql(`query($q:String!){ productVariants(first:1, query:$q){ nodes { id price product { id } } } }`, { q: `sku:${sku}` });
  return d.productVariants.nodes[0] || null;
}

export function variantTitle(s) {
  const shape = s.shape ? s.shape[0] + s.shape.slice(1).toLowerCase() : '';
  const parts = [`${s.carat} ct ${shape}`.trim(), s.color, s.clarity, s.lab ? 'Lab grown' : 'Natural'];
  if (s.certificate?.lab && s.certificate.lab !== 'NONE') parts.push(`${s.certificate.lab} ${s.certificate.number || ''}`.trim());
  return `${parts.filter(Boolean).join(' · ')} (#${s.id.slice(0, 8)})`;
}

const known = new Map();   // sku -> variant gid (search index can lag a few seconds)
const locks = new Map();   // sku -> pending promise, so two quick presses make one variant

// Returns the variant for this stone at this price (shop currency, e.g. "137.00"), creating/updating as needed.
export function ensureDiamondVariant(stone, price) {
  const sku = SKU_PREFIX + stone.id;
  if (locks.has(sku)) return locks.get(sku);
  const p = (async () => {
    const v = { sku, price, title: variantTitle(stone) };
    let existing = known.get(sku) ? { id: known.get(sku) } : await findVariant(sku);
    if (existing) {
      if (existing.price == null || Number(existing.price) !== Number(price)) {
        const pid = existing.product?.id || await findProduct();
        const u = await gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){ userErrors { message } } }`,
          { p: pid, v: [{ id: existing.id, price }] });
        userErrors(u.productVariantsBulkUpdate, 'price update');
      }
      known.set(sku, existing.id);
      return existing.id;
    }
    const pid = await findProduct();
    let id;
    if (!pid) id = await createProduct(v);
    else {
      const d = await gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkCreate(productId:$p, variants:$v){ productVariants { id } userErrors { message } } }`, {
        p: pid,
        v: [{ optionValues: [{ optionName: 'Stone', name: v.title }], price, taxable: true, inventoryPolicy: 'CONTINUE',
              inventoryItem: { sku, tracked: false, requiresShipping: true } }],
      });
      userErrors(d.productVariantsBulkCreate, 'variant create');
      id = d.productVariantsBulkCreate.productVariants[0].id;
    }
    known.set(sku, id);
    log('info', 'diamond variant ready', { sku, id, price });
    return id;
  })().finally(() => locks.delete(sku));
  locks.set(sku, p);
  return p;
}

// Weekly-ish: delete stone variants older than `days` that are in no order.
export async function cleanupVariants(days = 30, dryRun = false) {
  const pid = await findProduct();
  if (!pid) return { checked: 0, deleted: [] };
  const cutoff = Date.now() - days * 86400000;
  let after = null, all = [];
  do {
    const d = await gql(`query($id:ID!,$a:String){ product(id:$id){ variants(first:100, after:$a){ pageInfo { hasNextPage endCursor } nodes { id sku createdAt } } } }`, { id: pid, a: after });
    const page = d.product.variants;
    all.push(...page.nodes);
    after = page.pageInfo.hasNextPage ? page.pageInfo.endCursor : null;
  } while (after);
  const old = all.filter(v => Date.parse(v.createdAt) < cutoff);
  const del = [];
  for (const v of old) {
    if (all.length - del.length <= 1) break; // a product must keep one variant
    const o = await gql(`query($q:String!){ orders(first:1, query:$q){ nodes { id } } }`, { q: `sku:${v.sku}` });
    if (!o.orders.nodes.length) del.push(v);
  }
  if (!dryRun && del.length) {
    for (let i = 0; i < del.length; i += 100) {
      const r = await gql(`mutation($p:ID!,$v:[ID!]!){ productVariantsBulkDelete(productId:$p, variantsIds:$v){ userErrors { message } } }`,
        { p: pid, v: del.slice(i, i + 100).map(x => x.id) });
      userErrors(r.productVariantsBulkDelete, 'variant delete');
    }
    for (const v of del) known.delete(v.sku);
  }
  log('info', 'variant cleanup', { checked: all.length, deleted: del.length, dryRun });
  return { checked: all.length, deleted: del.map(v => v.sku) };
}

// ---------- webhooks ----------
export function verifyWebhook(rawBody, hmacHeader) {
  if (!hmacHeader || !S.clientSecret) return false;
  const digest = crypto.createHmac('sha256', S.clientSecret).update(rawBody).digest();
  const given = Buffer.from(String(hmacHeader), 'base64');
  return given.length === digest.length && crypto.timingSafeEqual(given, digest);
}

// ---------- order state (kept on the Shopify order itself) ----------
export async function getOrderState(orderGid) {
  const d = await gql(`query($id:ID!){ order(id:$id){ id name tags note displayFinancialStatus metafield(namespace:"nivoda", key:"orders"){ value } } }`, { id: orderGid });
  const o = d.order;
  return o && { ...o, placed: o.metafield ? JSON.parse(o.metafield.value) : {} };
}

export async function saveOrderState(orderGid, placed, tags) {
  const r = await gql(`mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ userErrors { message } } }`, {
    m: [{ ownerId: orderGid, namespace: 'nivoda', key: 'orders', type: 'json', value: JSON.stringify(placed) }],
  });
  userErrors(r.metafieldsSet, 'order metafield');
  if (tags?.length) {
    const t = await gql(`mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id, tags:$t){ userErrors { message } } }`, { id: orderGid, t: tags });
    userErrors(t.tagsAdd, 'order tags');
  }
}

// Adds lines to the order's internal note (shown on the order page in Shopify admin).
export async function appendOrderNote(orderGid, current, lines) {
  const note = [current || '', ...lines].filter(Boolean).join('\n');
  const r = await gql(`mutation($i:OrderInput!){ orderUpdate(input:$i){ userErrors { message } } }`, { i: { id: orderGid, note } });
  userErrors(r.orderUpdate, 'order note');
}

export async function removeOrderTag(orderGid, tag) {
  await gql(`mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id, tags:$t){ userErrors { message } } }`, { id: orderGid, t: [tag] });
}

// Paid orders in the last `days` days that contain a Nivoda stone.
export async function recentPaidStoneOrders(days = 14) {
  const since = new Date(Date.now() - days * 86400000).toISOString();
  const out = [];
  let after = null;
  do {
    const d = await gql(`query($q:String!,$a:String){ orders(first:50, after:$a, query:$q){ pageInfo { hasNextPage endCursor }
      nodes { id name lineItems(first:50){ nodes { sku quantity } } } } }`, { q: `financial_status:paid created_at:>=${since}`, a: after });
    for (const o of d.orders.nodes) if (o.lineItems.nodes.some(l => l.sku?.startsWith(SKU_PREFIX))) out.push(o);
    after = d.orders.pageInfo.hasNextPage ? d.orders.pageInfo.endCursor : null;
  } while (after);
  return out;
}

export async function accessScopes() {
  const d = await gql(`{ currentAppInstallation { accessScopes { handle } } }`);
  return d.currentAppInstallation.accessScopes.map(s => s.handle);
}

// Shop-currency prices of a setting product's variants (the page needs them to convert the stone exactly
// like Shopify converts cart lines). Cached 5 minutes.
const priceCache = new Map();
export async function settingPrices(productId) {
  const hit = priceCache.get(productId);
  if (hit && Date.now() - hit.at < 5 * 60 * 1000) return hit.value;
  const d = await gql(`query($id:ID!){ product(id:$id){ variants(first:250){ nodes { legacyResourceId price } } } }`, { id: `gid://shopify/Product/${productId}` });
  if (!d.product) return null;
  const value = Object.fromEntries(d.product.variants.nodes.map(v => [v.legacyResourceId, Number(v.price)]));
  priceCache.set(productId, { at: Date.now(), value });
  return value;
}
