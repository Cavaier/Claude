// End-to-end check against the Nivoda STAGING system with a fake Shopify (no real shop touched).
// Run: node scripts/e2e-staging.mjs   (places one hold on the supplier's TEST system, then cancels it)
import http from 'node:http';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';

// ---- fake Shopify Admin API ----
const shop = { product: null, variants: [], orders: {}, calls: [] };
const fake = http.createServer((req, res) => {
  let b = ''; req.on('data', c => b += c); req.on('end', () => {
    const json = x => { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(x)); };
    if (req.url.includes('oauth')) return json({ access_token: 'fake' });
    const { query: q, variables: v } = JSON.parse(b);
    const op = (q.match(/\{\s*(\w+)/) || [])[1]; shop.calls.push(op);
    if (q.includes('productByHandle')) return json({ data: { productByHandle: shop.product } });
    if (q.includes('productCreate')) {
      shop.product = { id: 'gid://shopify/Product/1' };
      shop.variants.push({ id: 'gid://shopify/ProductVariant/100', sku: '', price: '0', title: v.p.productOptions[0].values[0].name });
      return json({ data: { productCreate: { product: { id: shop.product.id, variants: { nodes: [{ id: 'gid://shopify/ProductVariant/100' }] } }, userErrors: [] } } });
    }
    if (q.includes('publications')) return json({ data: { publications: { nodes: [{ id: 'gid://shopify/Publication/9', name: 'Online Store' }] } } });
    if (q.includes('publishablePublish')) return json({ data: { publishablePublish: { userErrors: [] } } });
    if (q.includes('productVariantsBulkUpdate')) {
      for (const u of v.v) { const x = shop.variants.find(y => y.id === u.id); if (u.price) x.price = u.price; if (u.inventoryItem) x.sku = u.inventoryItem.sku; }
      return json({ data: { productVariantsBulkUpdate: { userErrors: [] } } });
    }
    if (q.includes('productVariantsBulkCreate')) {
      const id = 'gid://shopify/ProductVariant/' + (100 + shop.variants.length);
      shop.variants.push({ id, sku: v.v[0].inventoryItem.sku, price: v.v[0].price, title: v.v[0].optionValues[0].name });
      return json({ data: { productVariantsBulkCreate: { productVariants: [{ id }], userErrors: [] } } });
    }
    if (q.includes('productVariants(')) {
      const sku = v.q.replace('sku:', '');
      const x = shop.variants.find(y => y.sku === sku);
      return json({ data: { productVariants: { nodes: x ? [{ ...x, product: shop.product }] : [] } } });
    }
    if (q.includes('order(id')) {
      const o = shop.orders[v.id];
      return json({ data: { order: o && { id: v.id, name: o.name, tags: o.tags, note: o.note || null, displayFinancialStatus: o.status, metafield: o.meta ? { value: o.meta } : null } } });
    }
    if (q.includes('metafieldsSet')) { shop.orders[v.m[0].ownerId].meta = v.m[0].value; return json({ data: { metafieldsSet: { userErrors: [] } } }); }
    if (q.includes('tagsAdd')) { shop.orders[v.id].tags.push(...v.t); return json({ data: { tagsAdd: { userErrors: [] } } }); }
    if (q.includes('orderUpdate')) { shop.orders[v.i.id].note = v.i.note; return json({ data: { orderUpdate: { userErrors: [] } } }); }
    if (q.includes('tagsRemove')) { const o = shop.orders[v.id]; o.tags = o.tags.filter(t => !v.t.includes(t)); return json({ data: { tagsRemove: { userErrors: [] } } }); }
    json({ errors: [{ message: 'fake: unhandled ' + op }] });
  });
});
await new Promise(r => fake.listen(4001, r));

Object.assign(process.env, {
  PORT: '4002', SHOPIFY_BASE_URL: 'http://localhost:4001', SHOPIFY_CLIENT_ID: 'x', SHOPIFY_CLIENT_SECRET: 'secret',
  NIVODA_USERNAME: 'testaccount@sample.com', NIVODA_PASSWORD: 'staging-nivoda-22', NIVODA_ORDERING_ENABLED: 'true', ADMIN_KEY: 'k',
});
await import('../src/server.js');
await new Promise(r => setTimeout(r, 300));
const B = 'http://localhost:4002';
const get = p => fetch(B + p).then(r => r.json());
const post = (p, body, h = {}) => fetch(B + p, { method: 'POST', headers: { 'Content-Type': 'application/json', ...h }, body }).then(async r => ({ status: r.status, body: await r.json() }));

// 1. pick two available stones
const s = await get('/diamonds?lab=1&shape=ROUND&carat_min=1&carat_max=1.2&limit=2');
assert.ok(s.items.length === 2, 'two stones'); assert.ok(!('cost_cents' in s.items[0]) && !('offer_id' in s.items[0]), 'cost hidden');
const [a, b2] = s.items;
console.log('stones', a.id, a.price, b2.id, b2.price);

// 2. cart line: first creates the product, two parallel presses -> one variant, second stone -> new variant
const [c1, c1b] = await Promise.all([post('/cart-line', JSON.stringify({ diamond_id: a.id })), post('/cart-line', JSON.stringify({ diamond_id: a.id }))]);
assert.equal(c1.status, 200); assert.equal(c1.body.variant_id, c1b.body.variant_id);
const c2 = await post('/cart-line', JSON.stringify({ diamond_id: b2.id }));
assert.notEqual(c2.body.variant_id, c1.body.variant_id);
const c3 = await post('/cart-line', JSON.stringify({ diamond_id: a.id }));
assert.equal(c3.body.variant_id, c1.body.variant_id);
assert.equal(shop.variants.length, 2, 'exactly 2 variants');
assert.equal(shop.variants[0].price, a.price.toFixed(2));
console.log('variants', shop.variants.map(v => `${v.title} = ${v.price}`));

// 3. paid order webhook -> one Nivoda order; repeated webhook does nothing
const gid = 'gid://shopify/Order/555';
shop.orders[gid] = { name: '#TEST-E2E', tags: [], status: 'PAID' };
const payload = JSON.stringify({ name: '#TEST-E2E', admin_graphql_api_id: gid, line_items: [
  { sku: 'RING-SETTING-1', quantity: 1 }, { sku: 'AS-STONE-' + a.id, quantity: 1 } ] });
const sig = crypto.createHmac('sha256', 'secret').update(payload).digest('base64');
assert.equal((await post('/webhooks/orders-paid', payload, { 'x-shopify-hmac-sha256': 'bad' })).status, 401);
assert.equal((await post('/webhooks/orders-paid', payload, { 'x-shopify-hmac-sha256': sig })).status, 200);
for (let i = 0; i < 40 && !shop.orders[gid].tags.includes('diamond-on-hold'); i++) await new Promise(r => setTimeout(r, 500));
const placed = JSON.parse(shop.orders[gid].meta);
assert.ok(placed[a.id] && placed[a.id].hold, 'hold id saved on the Shopify order');
assert.ok(placed[a.id].until > Date.now(), 'hold end time saved');
assert.deepEqual(shop.orders[gid].tags, ['diamond-on-hold']);
assert.match(shop.orders[gid].note, /Diamond ON HOLD until .*Hong Kong office/);
console.log('order note:', shop.orders[gid].note);
await post('/webhooks/orders-paid', payload, { 'x-shopify-hmac-sha256': sig });
await post('/webhooks/orders-paid', payload, { 'x-shopify-hmac-sha256': sig });
await new Promise(r => setTimeout(r, 2500));
assert.deepEqual(JSON.parse(shop.orders[gid].meta), placed, 'no second hold');
assert.equal(shop.orders[gid].note.split('ON HOLD').length, 2, 'note written once');

// 4. clean up: cancel the test hold
const nv = await import('../src/nivoda.js');
await nv.cancelHold(placed[a.id].hold);
console.log('test hold cancelled', placed[a.id].hold);

// 4b. a stone from a seller that does not allow holds -> tagged diamond-buy-now
{
  // a stone from a seller known (20 Dec) to refuse holds on the test system; skipped if it is gone
  const nid = (await nv.getDiamond('d587ab13-cd21-47bb-964c-db3d4132259e').catch(() => null))?.id;
  if (nid) {
    const g2 = 'gid://shopify/Order/557';
    shop.orders[g2] = { name: '#TEST-NOHOLD', tags: [], status: 'PAID' };
    const { processPaidOrder } = await import('../src/orders.js');
    const r2 = await processPaidOrder(g2, [{ sku: 'AS-STONE-' + nid, quantity: 1 }]);
    console.log('no-hold seller:', JSON.stringify(r2.results));
    assert.deepEqual(shop.orders[g2].tags, ['diamond-buy-now']);
    assert.match(shop.orders[g2].note, /NOT ON HOLD .*still available/);
  } else console.log('no-hold seller: (no such stone found on staging, skipped)');
}

// 5. unpaid order is ignored
shop.orders['gid://shopify/Order/556'] = { name: '#TEST-UNPAID', tags: [], status: 'PENDING' };
const { processPaidOrder } = await import('../src/orders.js');
const r = await processPaidOrder('gid://shopify/Order/556', [{ sku: 'AS-STONE-' + b2.id, quantity: 1 }]);
assert.match(r.skipped, /not paid/);

console.log('\nALL E2E CHECKS PASSED');
process.exit(0);
