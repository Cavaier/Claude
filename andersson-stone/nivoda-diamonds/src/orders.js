import { config } from './config.js';
import { log, alert } from './log.js';
import * as nivoda from './nivoda.js';
import * as shopify from './shopify.js';

const inFlight = new Set(); // order gids being processed right now

// Orders each Nivoda stone in a paid Shopify order exactly once.
// State lives on the Shopify order: metafield nivoda.orders = { <diamond uuid>: <nivoda order id> }.
// lines: [{ sku, quantity }]
export async function processPaidOrder(orderGid, lines) {
  const stones = lines.filter(l => l.sku?.startsWith(shopify.SKU_PREFIX));
  if (!stones.length) return { skipped: 'no stones' };
  if (inFlight.has(orderGid)) return { skipped: 'already running' };
  inFlight.add(orderGid);
  try {
    const state = await shopify.getOrderState(orderGid);
    if (!state) throw new Error('order not found');
    if (state.displayFinancialStatus !== 'PAID') return { skipped: `not paid (${state.displayFinancialStatus})` };
    const placed = { ...state.placed };
    const results = [];
    for (const line of stones) {
      const id = line.sku.slice(shopify.SKU_PREFIX.length);
      if (placed[id]) { results.push({ id, status: 'already ordered', nivoda_order: placed[id] }); continue; }
      if (line.quantity > 1) await alert(`Order ${state.name}: stone ${id} has quantity ${line.quantity}; ordering one only.`);
      if (!config.nivoda.orderingEnabled) { results.push({ id, status: 'ordering disabled' }); continue; }
      if (config.nivoda.env === 'production' && !config.nivoda.destinationId) {
        await alert(`Order ${state.name}: NOT ordered. NIVODA_DESTINATION_ID (Hong Kong office) is not set.`, { stone: id });
        results.push({ id, status: 'no destination' });
        continue;
      }
      try {
        const nivodaOrderId = await nivoda.createOrder({
          offerId: 'DIAMOND/' + id,
          orderNumber: state.name,
          comment: `Andersson Stone ${state.name}`,
        });
        placed[id] = nivodaOrderId;
        await shopify.saveOrderState(orderGid, placed, []); // save after each stone, so a crash never double-orders
        log('info', 'nivoda order placed', { order: state.name, stone: id, nivodaOrderId });
        results.push({ id, status: 'ordered', nivoda_order: nivodaOrderId });
      } catch (e) {
        await alert(`Order ${state.name}: Nivoda could not fill stone ${id}. Pick a replacement with the customer.`, { error: e.message });
        results.push({ id, status: 'failed', error: e.message });
      }
    }
    const all = stones.every(l => placed[l.sku.slice(shopify.SKU_PREFIX.length)]);
    const failed = results.some(r => r.status === 'failed' || r.status === 'no destination');
    await shopify.saveOrderState(orderGid, placed, all ? ['nivoda-ordered'] : failed ? ['nivoda-failed'] : []);
    if (all && state.tags.includes('nivoda-failed')) await shopify.removeOrderTag(orderGid, 'nivoda-failed');
    return { order: state.name, results };
  } finally {
    inFlight.delete(orderGid);
  }
}

// Safety net for missed webhooks: re-check recent paid orders.
export async function reconcile(days = 14) {
  const orders = await shopify.recentPaidStoneOrders(days);
  const out = [];
  for (const o of orders) {
    try { out.push(await processPaidOrder(o.id, o.lineItems.nodes)); }
    catch (e) { await alert(`Reconcile failed for ${o.name}`, { error: e.message }); }
  }
  log('info', 'reconcile done', { orders: orders.length });
  return out;
}
