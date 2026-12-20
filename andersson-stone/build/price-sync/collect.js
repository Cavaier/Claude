// Reads, per market, what the ring page itself uses to build its "from" price:
// Shopify's currency rate, the diamond app's currency factor, the money format,
// and (once) the cheapest in-stock lab diamond per shape. Writes collect.json.
// Usage: node collect.js <out.json> <ring-handles.json>
const { chromium } = require('playwright');
const MARKETS = { SE:'SEK', DE:'EUR', DK:'DKK', CH:'CHF', NO:'NOK', GB:'GBP', US:'USD', CA:'CAD', AU:'AUD', NZ:'NZD' };
const SHAPES = ['Round','Princess','Cushion','Oval','Pear','Emerald','Heart','Radiant','Asscher','Marquise'];
const HANDLES = JSON.parse(require('fs').readFileSync(process.argv[3], 'utf8'));
const URL = c => `https://anderssonstone.com/products/solitaire-ring-1?country=${c}`;
async function open(ctx, url) {
  const p = await ctx.newPage();
  for (let i = 0; i < 4; i++) {
    await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await p.waitForTimeout(4000);
    if (await p.$('script[id^="AsRingData-"]')) return p;
    await p.waitForTimeout(10000 * (i + 1));            // bot check page: wait and retry
  }
  throw new Error('ring page did not load: ' + url);
}
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ locale: 'en-GB' });
  const out = { at: new Date().toISOString(), markets: {}, mins: {} };
  for (const [c, cur] of Object.entries(MARKETS)) {
    const p = await open(ctx, URL(c));
    const m = await p.evaluate(async () => {
      const cfg = JSON.parse(document.querySelector('script[id^="AsRingData-"]').textContent);
      const rate = (window.Shopify && Shopify.currency && Number(Shopify.currency.rate)) || 1;
      const active = window.Shopify && Shopify.currency && Shopify.currency.active;
      let pf = 1;
      try { const r = await (await fetch('/apps/diamond-proxy/api/currency-factor?currencyCode=' + encodeURIComponent(cfg.currency) + (cfg.country ? '&country=' + encodeURIComponent(cfg.country) : ''))).json(); if (r && r.factor) pf = Number(r.factor) || 1; } catch (e) { pf = null; }
      const fmt = (window.theme && theme.settings && theme.settings.money_with_currency_format) || cfg.moneyFormat;
      return { currency: cfg.currency, active, country: cfg.country, rate, proxyFactor: pf, moneyFormat: fmt,
               colours: cfg.colours, clarities: cfg.clarities, labsLab: cfg.labsLab };
    });
    if (m.currency !== cur || m.proxyFactor == null) throw new Error(c + ' unexpected market data ' + JSON.stringify(m));
    // setting prices exactly as the storefront serves them in this market (product .js = presentment currency)
    m.variants = await p.evaluate(async (handles) => {
      const res = {};
      for (const h of handles) {
        let r; for (let i = 0; i < 8; i++) { r = await fetch('/products/' + h + '.js'); if (r.ok) break; await new Promise(z => setTimeout(z, 5000 * (i + 1))); }   // 429 = storefront rate limit: back off
        await new Promise(z => setTimeout(z, 400));
        if (!r.ok) throw new Error('product ' + h + ' ' + r.status);
        const j = await r.json();
        for (const v of j.variants) res[v.id] = { handle: h, price: v.price, available: v.available, options: v.options };
      }
      return res;
    }, HANDLES);
    out.markets[c] = m;
    if (c === 'DE') {   // diamond minimums are in shop currency and do not depend on the market
      out.mins = await p.evaluate(async ({ SHAPES, m }) => {
        const res = {};
        for (const s of SHAPES) {
          const q = { labgrown: true, shapes: [s.toUpperCase()], sizes: [{ from: 0.5, to: 5 }], color: m.colours, clarity: m.clarities, certificate_lab: m.labsLab };
          const r = await fetch('/apps/diamond-proxy/api/v2/feed', { method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ callFrom: 'ring_builder_sws', query: q, offset: 0, order: { type: 'price', direction: 'ASC' }, showTarrifFreeFeeds: false }) });
          if (!r.ok) throw new Error('feed ' + s + ' ' + r.status);
          const list = await r.json();
          const first = (Array.isArray(list) ? list : []).find(x => x.topImage);   // the page skips diamonds without an image
          res[s] = first ? { price: Number(first.price) || 0, id: first.id, title: first.detailPageTitle || first.title } : null;
        }
        return res;
      }, { SHAPES, m });
    }
    await p.close();
    console.error(c, JSON.stringify(m).slice(0, 160));
  }
  require('fs').writeFileSync(process.argv[2] || 'collect.json', JSON.stringify(out, null, 1));
  await b.close();
})().catch(e => { console.error('FAILED', e.message); process.exit(1); });
