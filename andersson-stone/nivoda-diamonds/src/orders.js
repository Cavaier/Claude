import { config } from './config.js';
import { log, alert } from './log.js';
import * as nivoda from './nivoda.js';
import * as shopify from './shopify.js';

const inFlight = new Set(); // order gids being processed right now

// Handles each supplier stone in a paid Shopify order exactly once.
// Mode 'hold' (default): the stone is put on hold; the owner reviews the order and buys it on the supplier portal.
// Mode 'buy': the stone is bought directly, delivered to the Hong Kong office.
// State lives on the Shopify order: metafield nivoda.orders = { <diamond uuid>: <order id> | { hold, until } }.
// lines: [{ sku, quantity }]
const fmt = ms => new Date(ms).toLocaleString('en-GB', { timeZone: 'Europe/Stockholm', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) + ' (Swedish time)';

function describe(s) {
  if (!s) return '';
  const cert = s.certificate ? `${s.certificate.lab || ''} ${s.certificate.number || ''}`.trim() : '';
  return [s.carat && s.carat + ' ct', s.shape, s.color, s.clarity, s.lab ? 'lab grown' : 'natural', cert && 'cert ' + cert].filter(Boolean).join(' · ');
}

export async function processPaidOrder(orderGid, lines) {
  const stones = lines.filter(l => l.sku?.startsWith(shopify.SKU_PREFIX));
  if (!stones.length) return { skipped: 'no stones' };
  if (inFlight.has(orderGid)) return { skipped: 'already running' };
  inFlight.add(orderGid);
  const hold = config.nivoda.orderMode === 'hold';
  const OK = hold ? 'diamond-on-hold' : 'nivoda-ordered', BAD = hold ? 'diamond-hold-failed' : 'nivoda-failed';
  try {
    const state = await shopify.getOrderState(orderGid);
    if (!state) throw new Error('order not found');
    if (state.displayFinancialStatus !== 'PAID') return { skipped: `not paid (${state.displayFinancialStatus})` };
    const placed = { ...state.placed };
    const results = [], notes = [];
    let note = state.note;
    for (const line of stones) {
      const id = line.sku.slice(shopify.SKU_PREFIX.length);
      if (placed[id]) { results.push({ id, status: 'already done', ref: placed[id] }); continue; }
      if (line.quantity > 1) await alert(`Order ${state.name}: stone ${id} has quantity ${line.quantity}; handling one only.`);
      if (!config.nivoda.orderingEnabled) { results.push({ id, status: 'ordering disabled' }); continue; }
      if (hold) {
        let stone = null;
        try { stone = await nivoda.getDiamond(id); } catch {}
        try {
          const h = await nivoda.createHold(id);
          placed[id] = { hold: h.id, until: h.until };
          await shopify.saveOrderState(orderGid, placed, []); // save after each stone, so a crash never double-holds
          const line1 = `Diamond ON HOLD until ${fmt(h.until)}: ${describe(stone) || id}. Review, then buy it on the supplier portal (Holds) with delivery to the Hong Kong office. Stone id ${id}, hold id ${h.id}.`;
          note = [note, line1].filter(Boolean).join('\n'); notes.push(line1);
          log('info', 'stone on hold', { order: state.name, stone: id, hold: h.id, until: h.until });
          results.push({ id, status: 'on hold', hold: h.id, until: h.until });
        } catch (e) {
          if (/does not accept hold/i.test(e.message)) { // seller never allows holds: stone is still for sale
            placed[id] = { hold: null, no_hold: true, at: Date.now() };
            await shopify.saveOrderState(orderGid, placed, []);
            const line1 = `Diamond NOT ON HOLD (this seller does not allow holds) but still available: ${describe(stone) || id}. Buy it soon on the supplier portal with delivery to the Hong Kong office. Stone id ${id}.`;
            note = [note, line1].filter(Boolean).join('\n'); notes.push(line1);
            await alert(`Order ${state.name}: stone ${id} cannot be held (seller does not allow holds). Buy it soon on the supplier portal.`);
            results.push({ id, status: 'buy now' });
            continue;
          }
          const line1 = `Diamond hold FAILED (${e.message}): ${describe(stone) || id}. It may have just been sold. Check the supplier portal or pick a replacement with the customer. Stone id ${id}.`;
          note = [note, line1].filter(Boolean).join('\n'); notes.push(line1);
          await alert(`Order ${state.name}: could not hold stone ${id}. Pick a replacement with the customer.`, { error: e.message });
          results.push({ id, status: 'failed', error: e.message });
        }
        continue;
      }
      if (config.nivoda.env === 'production' && !config.nivoda.destinationId) {
        await alert(`Order ${state.name}: NOT ordered. NIVODA_DESTINATION_ID (Hong Kong office) is not set.`, { stone: id });
        results.push({ id, status: 'failed', error: 'no destination' });
        continue;
      }
      try {
        const orderId = await nivoda.createOrder({ offerId: 'DIAMOND/' + id, orderNumber: state.name, comment: `Andersson Stone ${state.name}` });
        placed[id] = orderId;
        await shopify.saveOrderState(orderGid, placed, []);
        log('info', 'supplier order placed', { order: state.name, stone: id, orderId });
        results.push({ id, status: 'ordered', ref: orderId });
      } catch (e) {
        await alert(`Order ${state.name}: the supplier could not fill stone ${id}. Pick a replacement with the customer.`, { error: e.message });
        results.push({ id, status: 'failed', error: e.message });
      }
    }
    if (notes.length) await shopify.appendOrderNote(orderGid, state.note, notes);
    const all = stones.every(l => placed[l.sku.slice(shopify.SKU_PREFIX.length)]);
    const failed = results.some(r => r.status === 'failed');
    const buyNow = stones.some(l => placed[l.sku.slice(shopify.SKU_PREFIX.length)]?.no_hold);
    const tags = (all ? [buyNow ? 'diamond-buy-now' : OK] : failed ? [BAD] : []);
    await shopify.saveOrderState(orderGid, placed, tags);
    if (all && state.tags.includes(BAD)) await shopify.removeOrderTag(orderGid, BAD);
    return { order: state.name, mode: config.nivoda.orderMode, results };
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
